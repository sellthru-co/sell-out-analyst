#!/usr/bin/env python3
"""Weekly sell-out report from a CSV or TSV file. Standard library only.

Usage: python3 sellout.py data.csv [--week W] [--over 8] [--under 2]
                          [--cover-weeks 1] [--target 6 --lead 2]
                          [--map field=Column]
"""
import argparse
import csv
import io
import math
import re
import sys
from collections import defaultdict

FIELDS = {
    "week": ["week", "week no", "week number", "wk", "period", "date", "week ending", "week start"],
    "account": ["account", "store", "retailer", "customer", "outlet", "channel", "partner", "dealer"],
    "sku": ["sku", "product", "item", "article", "style", "product name", "sku name", "item name"],
    "opening": ["opening stock", "opening", "open stock", "beginning stock", "start stock",
                "opening inventory", "beginning inventory", "opening units"],
    "sell_in": ["sell in units", "sell in", "sellin", "units in", "received", "receipts",
                "deliveries", "shipped", "sell in qty"],
    "sell_out": ["sell out units", "sell out", "sellout", "units sold", "qty sold", "sold",
                 "sales units", "sell out qty", "sales qty"],
    "price": ["average selling price", "avg selling price", "asp", "avg price", "selling price", "price"],
}
REQUIRED = ["week", "account", "sku", "opening", "sell_in", "sell_out"]


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()


def number(text, units=False):
    """Parse 1,250 / 1.250 / 1.250.000 / 19.90 / 1.234,50 / (12). Returns None if blank or not a number."""
    raw = str(text or "").strip()
    negative = raw.startswith("(") and raw.endswith(")")
    s = re.sub(r"[^0-9.,\-]", "", raw).strip(".,")
    if not re.search(r"\d", s):
        return None
    if "." in s and "," in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif re.fullmatch(r"-?\d{1,3}(,\d{3})+", s):
        s = s.replace(",", "")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3}){2,}", s) or (units and re.fullmatch(r"-?\d{1,3}\.\d{3}", s)):
        s = s.replace(".", "")
    else:
        s = s.replace(",", ".")
    try:
        value = float(s)
    except ValueError:
        return None
    return -abs(value) if negative else value


def week_key(label):
    """Sort W9 before W10, and ISO weeks or dates in order."""
    return [int(p) if p.isdigit() else p.lower() for p in re.findall(r"\d+|[A-Za-z]+", label)]


def read_rows(path, mapping):
    with open(path, encoding="utf-8-sig", newline="") as f:
        text = f.read()
    first = text.splitlines()[0] if text.strip() else ""
    delimiter = max(",;\t", key=first.count)
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    headers = [h for h in (reader.fieldnames or []) if h is not None]
    columns = {}
    for field, names in FIELDS.items():
        if field in mapping:
            hit = [h for h in headers if norm(h) == norm(mapping[field])]
            if not hit:
                sys.exit(f"Column '{mapping[field]}' is not in the file. Columns found: {', '.join(headers)}")
            columns[field] = hit[0]
            continue
        for name in names:
            hit = [h for h in headers if norm(h) == name and h not in columns.values()]
            if hit:
                columns[field] = hit[0]
                break
    missing = [f for f in REQUIRED if f not in columns]
    if missing:
        sys.exit("Missing columns: " + ", ".join(missing) + ". Columns found: " + ", ".join(headers)
                 + '. Point to them with --map, for example --map "sell_out=Qty Sold".')

    rows, checks, seen, order = [], [], set(), []
    for line, r in enumerate(reader, start=2):
        if not any(str(v or "").strip() for v in r.values()):
            continue
        row = {f: str(r.get(columns[f]) or "").strip() for f in ("week", "account", "sku")}
        where = f"line {line} ({row['week']}, {row['account']}, {row['sku']})"
        if not all(row.values()):
            checks.append(f"Skipped {where}: week, account or SKU is blank.")
            continue
        bad = False
        for f in ("opening", "sell_in", "sell_out"):
            row[f] = number(r.get(columns[f]), units=True)
            if row[f] is None:
                checks.append(f"Skipped {where}: no number in '{columns[f]}'.")
                bad = True
        if bad:
            continue
        row["price"] = number(r.get(columns["price"])) if "price" in columns else None
        key = (row["week"], row["account"], row["sku"])
        if key in seen:
            checks.append(f"Skipped {where}: same week, account and SKU as an earlier line.")
            continue
        seen.add(key)
        for f, label in (("opening", "opening stock"), ("sell_in", "sell-in"), ("sell_out", "sell-out")):
            if row[f] < 0:
                checks.append(f"Negative {label} on {where}.")
        row["closing"] = row["opening"] + row["sell_in"] - row["sell_out"]
        if row["closing"] < 0:
            checks.append(f"Closing stock is {fmt(row['closing'])} on {where}: more units sold than were available.")
        if row["week"] not in order:
            order.append(row["week"])
        rows.append(row)
    if not rows:
        sys.exit("No usable rows found.\n" + "\n".join(checks))
    if any("/" in w for w in order):
        checks.append("Weeks are written with slashes, so they were kept in file order. Check that the oldest week comes first.")
        weeks = order
    else:
        try:
            weeks = sorted(order, key=week_key)
        except TypeError:
            checks.append("Week labels are mixed, so they were kept in file order.")
            weeks = order
    return rows, weeks, columns, checks


def fmt(x, digits=0):
    return f"{x:,.{digits}f}"


def change(now, before):
    if not before:
        return "n/a"
    return f"{(now - before) / before * 100:+.1f}%"


def main():
    p = argparse.ArgumentParser(description="Weekly sell-out report from a CSV or TSV file.")
    p.add_argument("file")
    p.add_argument("--week", help="week to report, default the latest")
    p.add_argument("--over", type=float, default=8, help="overstock above this many weeks of cover")
    p.add_argument("--under", type=float, default=2, help="restock below this many weeks of cover")
    p.add_argument("--cover-weeks", type=int, default=1, help="weeks to average for the weekly rate")
    p.add_argument("--target", type=float, help="target weeks of cover for the reorder plan")
    p.add_argument("--lead", type=float, help="lead time in weeks for the reorder plan")
    p.add_argument("--map", action="append", default=[], metavar="FIELD=COLUMN",
                   help="fields: " + ", ".join(FIELDS))
    a = p.parse_args()
    if a.cover_weeks < 1:
        p.error("--cover-weeks must be 1 or more")
    if (a.target is None) != (a.lead is None):
        p.error("the reorder plan needs both --target and --lead, in weeks")
    mapping = {}
    for m in a.map:
        field, _, col = m.partition("=")
        if field.strip() not in FIELDS or not col.strip():
            p.error(f"--map {m}: use FIELD=COLUMN with one of these fields: {', '.join(FIELDS)}")
        mapping[field.strip()] = col.strip()

    rows, weeks, columns, checks = read_rows(a.file, mapping)
    week = a.week or weeks[-1]
    if week not in weeks:
        sys.exit(f"Week '{week}' is not in the data. Weeks found: {', '.join(weeks)}")
    i = weeks.index(week)
    prev = weeks[i - 1] if i else None
    window = weeks[max(0, i - a.cover_weeks + 1): i + 1]
    by = {(r["week"], r["account"], r["sku"]): r for r in rows}
    now = [r for r in rows if r["week"] == week]
    before = [r for r in rows if r["week"] == prev]

    if prev:
        have = {(r["account"], r["sku"]) for r in now}
        for r in before:
            if (r["account"], r["sku"]) not in have:
                checks.append(f"{r['account']}, {r['sku']} was in {prev} but is missing in {week}.")
        for r in now:
            old = by.get((prev, r["account"], r["sku"]))
            if old and abs(old["closing"] - r["opening"]) > 0.5:
                checks.append(f"{r['account']}, {r['sku']}: opening stock is {fmt(r['opening'])}, but {prev} closed at "
                              f"{fmt(old['closing'])} (difference {r['opening'] - old['closing']:+,.0f}).")

    for r in now:
        hist = [by[(w, r["account"], r["sku"])]["sell_out"] for w in window if (w, r["account"], r["sku"]) in by]
        r["rate"] = sum(hist) / len(hist)
        avail = r["opening"] + r["sell_in"]
        r["through"] = r["sell_out"] / avail if avail > 0 else None
        if r["rate"] <= 0:
            r["cover"], r["flag"] = None, "No sales" if r["closing"] > 0 else "Out of stock"
        else:
            r["cover"] = r["closing"] / r["rate"]
            r["flag"] = "Overstock" if r["cover"] > a.over else "Restock" if r["cover"] < a.under else ""

    out = [f"# Sell-out report, {week}", "", "## Data checks", ""]
    out += [f"- {c}" for c in checks] or ["No problems found."]

    total, total_prev = sum(r["sell_out"] for r in now), sum(r["sell_out"] for r in before)
    out += ["", "## Totals", ""]
    out.append(f"- Sell-out: {fmt(total)} units" + (f", {change(total, total_prev)} against {prev} ({fmt(total_prev)})"
               if prev else ". There is no earlier week to compare with."))
    out.append(f"- Sell-in: {fmt(sum(r['sell_in'] for r in now))} units")
    out.append(f"- Closing stock: {fmt(sum(r['closing'] for r in now))} units")
    if now and all(r["price"] is not None for r in now):
        out.append(f"- Sell-out value: {fmt(sum(r['price'] * r['sell_out'] for r in now), 2)}")
    elif "price" in columns:
        out.append("- Sell-out value: not shown, because some prices are missing")

    for title, f in (("account", "account"), ("SKU", "sku")):
        t, tp = defaultdict(float), defaultdict(float)
        for r in now:
            t[r[f]] += r["sell_out"]
        for r in before:
            tp[r[f]] += r["sell_out"]
        out += ["", f"## Sell-out by {title}", "", f"| {title[0].upper() + title[1:]} | {week} | {prev or 'Last week'} | Change |",
                "|---|---:|---:|---:|"]
        for name in sorted(t, key=lambda n: -t[n]):
            out.append(f"| {name} | {fmt(t[name])} | {fmt(tp[name]) if name in tp else 'n/a'} | {change(t[name], tp.get(name))} |")

    basis = f"the average of {len(window)} weeks" if len(window) > 1 else "this week's sell-out"
    out += ["", "## Stock health", "",
            f"Weeks of cover uses {basis}. Overstock is above {a.over:g} weeks, restock is below {a.under:g}.", "",
            "| Account | SKU | Opening | Sell-in | Sell-out | Closing | Sell-through | Weeks of cover | Flag |",
            "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for r in sorted(now, key=lambda r: (r["account"], r["sku"])):
        through = f"{r['through'] * 100:.1f}%" if r["through"] is not None else "n/a"
        cover = f"{r['cover']:.1f}" if r["cover"] is not None else "No sales"
        out.append(f"| {r['account']} | {r['sku']} | {fmt(r['opening'])} | {fmt(r['sell_in'])} | {fmt(r['sell_out'])} | "
                   f"{fmt(r['closing'])} | {through} | {cover} | {r['flag']} |")

    if a.target is not None:
        out += ["", "## Reorder plan", "",
                f"Target {a.target:g} weeks of cover, lead time {a.lead:g} weeks.", "",
                "| Account | SKU | Weekly rate | Closing | Order |", "|---|---|---:|---:|---:|"]
        orders = []
        for r in now:
            rate = max(r["rate"], 0)
            qty = max(0, math.ceil(round((a.target + a.lead) * rate - r["closing"], 6)))
            orders.append((qty, r))
        for qty, r in sorted(orders, key=lambda x: (-x[0], x[1]["account"], x[1]["sku"])):
            out.append(f"| {r['account']} | {r['sku']} | {fmt(r['rate'], 1)} | {fmt(r['closing'])} | {fmt(qty)} |")
        out.append(f"| **Total** | | | | **{fmt(sum(q for q, _ in orders))}** |")
    print("\n".join(out))


if __name__ == "__main__":
    main()
