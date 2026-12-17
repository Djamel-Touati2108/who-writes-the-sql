---
id: metric-populations
title: Metric populations, zero values and missing rows (R25)
type: rule
related: [small-groups, ratios-and-annualization, grains-and-dimensions, M07, M08, M09, M11, M18, M32, M33, M45, M46]
---

# Metric populations, zero values and missing rows (R25)

**R25.** Each metric has a population: the records it is counted over. A row exists for a group only when the population has records in it.

## Cases the manual names

- M07 and M08: the population is the active loans. The days-past-due condition only selects which balances are added. A group with active loans and none delinquent shows 0.
- M09, M11 and M18: their numerators work the same way. A group in the population with nothing in the numerator shows 0, not an empty row.
- M32, M33, M45 and M46: counted over their own records (charge-offs, recoveries, posted credits, posted debits). A group with none of them has no row for that metric.

## Link to R15

R15 counts the customers behind a row on the records of the metric's population that enter that row; for a ratio, on its denominator's population. For a count of customers, they are the customers counted in the row. See `small-groups`.

## Pitfalls

- Dropping a group with active loans from an M07 or M08 result because none of its loans is delinquent. It shows 0.
- Showing a 0 row for M32, M33, M45 or M46 for a group with no such records. There is no row.
- Treating a combination with no records as a row. R15 says it is not a row.
