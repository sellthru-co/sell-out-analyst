# Formulas

All figures are in units, for one account and one SKU, unless noted.

| Figure | Formula |
|---|---|
| Closing stock | opening stock + sell-in − sell-out |
| Sell-through % | sell-out ÷ (opening stock + sell-in) |
| Weekly rate | sell-out this week, or the average of the last N weeks with `--cover-weeks N` |
| Weeks of cover | closing stock ÷ weekly rate |
| Order quantity | target weeks × weekly rate − closing stock + lead time in weeks × weekly rate, rounded up, never below zero |
| Sell-out value | sell-out × average selling price |

## Flags

| Flag | Rule | Default |
|---|---|---|
| Overstock | weeks of cover above the upper limit | above 8 |
| Restock | weeks of cover below the lower limit | below 2 |
| No sales | there is stock, but the weekly rate is zero | |
| Out of stock | nothing left and the weekly rate is zero | |

Limits depend on the category. Fresh food needs far less cover than furniture, so use the reader's own limits when they have them.

## Worked example

Opening stock 120, sell-in 60, sell-out 45.

- Closing stock: 120 + 60 − 45 = 135
- Sell-through: 45 ÷ 180 = 25%
- Weeks of cover: 135 ÷ 45 = 3.0
- Order for a 6-week target with a 2-week lead time: 6 × 45 − 135 + 2 × 45 = 225
