# Sample answer

This is the kind of answer the skill is written to produce from [`weekly-sell-out.csv`](weekly-sell-out.csv). The accounts, products and numbers are made up.

**Prompt:** "Here are the last four weeks of sales by account. What should I do this week?"

---

**Data checks:** no problems found. Opening stock matches the previous week's closing stock on every line.

## Summary, week 4 of 2027

- Sell-out was 558 units, up 4.3% on last week (535).
- Best account: Northside Grocers, 259 units, up 9.7%.
- Weakest account: Online Store, 165 units, down 5.2%. It is the only account that fell.
- Best SKU: Cold Brew 250ml, 379 units, up 16.6%. It is 68% of everything sold.
- Biggest worry: Kiosk Group has 78 units of Cold Brew left, which is 0.8 weeks of cover.

## Stock health

Weeks of cover uses the 4-week average.

| Account | SKU | Closing | Sell-through | Weeks of cover | Flag |
|---|---|---:|---:|---:|---|
| Kiosk Group | Cold Brew 250ml | 78 | 57.8% | 0.8 | Restock |
| Kiosk Group | Granola Bar 6-pack | 140 | 16.2% | 5.3 | |
| Kiosk Group | Oat Latte 250ml | 203 | 0.0% | 21.9 | Overstock |
| Northside Grocers | Cold Brew 250ml | 289 | 39.4% | 1.9 | Restock |
| Northside Grocers | Granola Bar 6-pack | 154 | 12.5% | 5.8 | |
| Northside Grocers | Oat Latte 250ml | 428 | 10.3% | 7.4 | |
| Online Store | Cold Brew 250ml | 244 | 25.6% | 3.2 | |
| Online Store | Granola Bar 6-pack | 26 | 48.0% | 0.8 | Restock |
| Online Store | Oat Latte 250ml | 140 | 28.9% | 2.9 | |

## Actions for this week

1. **Kiosk Group, Cold Brew: raise the weekly delivery from 48 to at least 98 units.** It sells about 98 a week, so stock shrinks every week at the current rate.
2. **Online Store, Granola Bar: send stock now.** There are 26 units left, sales average 34 a week, and nothing arrived this week.
3. **Northside Grocers, Cold Brew: add stock, but confirm the jump first.** Sales went from 150 to 188 in one week. At the 4-week average of 153, the current 120-unit delivery is already too small.
4. **Move 150 units of Oat Latte from Kiosk Group to Online Store.** Kiosk sold none this week. Online sells about 48 a week, so it would go from 2.9 to 6.0 weeks of cover. Kiosk keeps 53 units, about 5.7 weeks at its own average.
5. **Northside Grocers, Oat Latte: take the delivery back from 120 to 60 units.** Deliveries doubled two weeks ago while sales slipped from 61 to 49.

## Questions to ask

- Kiosk Group: is Oat Latte still on the shelf? Sales went 18, 12, 7, 0.
- Northside Grocers: was there a promo or a display behind the Cold Brew jump?
- Online Store: did Granola Bar show as unavailable on any day this week?

Want a reorder plan? Give me your target weeks of cover and lead time.
