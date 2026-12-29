# Sell-out Analyst

![Sell-out Analyst: from a weekly sales file to a restock list](assets/preview.png)

A free Claude skill for brand, marketing and trade managers who sell through retail accounts. Give Claude your weekly sales file and get back:

- total sell-out against last week, by account and by SKU
- closing stock, sell-through and weeks of cover for every account and SKU
- overstock and restock flags
- up to five actions for the week, and the questions to ask your accounts
- a reorder plan, if you give it a target and a lead time

A small Python script does the arithmetic, so the totals are calculated and not guessed. It also checks the file first, for example for opening stock that does not match last week's closing stock.

**See it:** [sample data](examples/weekly-sell-out.csv) and [the answer](examples/sample-answer.md)

## Install

**Claude app (web or desktop)**

1. [Download the ZIP](https://github.com/sellthru-co/sell-out-analyst/raw/main/dist/sell-out-analyst.zip). Do not unzip it.
2. In Claude, open [Plugins](https://claude.ai/plugins), select **Add**, then **Upload plugin**, and choose the ZIP.

If your screen looks different, follow [Claude's guide to skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

**Claude Code and other agents that read skills**

```bash
npx skills add sellthru-co/sell-out-analyst
```

Or copy the folder `skills/sell-out-analyst` into `~/.claude/skills/`.

## Use it

Attach your file and ask in plain words:

> Here are last month's sales by store. What should I worry about this week?

> Which SKUs are overstocked? We call it overstock above 10 weeks.

> Make a reorder plan with 6 weeks of cover and a 2-week lead time.

### What your file needs

One row per week, account and SKU, with these columns. The names can differ.

| Column | Example |
|---|---|
| Week | 2027-W04 |
| Account | Kiosk Group |
| SKU | Cold Brew 250ml |
| Opening stock | 137 |
| Sell-in units | 48 |
| Sell-out units | 107 |
| Average selling price (optional) | 3.50 |

The formulas are in [formulas.md](skills/sell-out-analyst/references/formulas.md).

## Run the script without Claude

It needs Python 3 and nothing else.

```bash
python3 skills/sell-out-analyst/scripts/sellout.py examples/weekly-sell-out.csv --cover-weeks 4 --target 6 --lead 2
```

## Good to know

- The script runs offline and sends nothing anywhere. When you use the skill in Claude, your file is handled like any other file you share there, so follow your company's rules.
- Reorder numbers assume future sales look like recent sales. Adjust them for promos, seasons and minimum order quantities.

## More from Sellthru

This skill covers one job. The [Claude Project Pack](https://sellthru.gumroad.com/l/claude-project-pack?utm_source=github&utm_medium=readme&utm_campaign=sell-out-analyst) ($9) has ready-made setups for the others: monthly brand report, pricing and promo advisor, competitor watch, campaign brief builder and retail partner emails, plus a Brand Context Card that all of them read.

## Feedback

Found a wrong number or a file it cannot read? [Open an issue](https://github.com/sellthru-co/sell-out-analyst/issues) with a few made-up rows that show the problem. Please do not post real sales data.

MIT license. Sellthru is independent and not affiliated with Anthropic.
