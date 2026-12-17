---
id: metric-populations
title: Metric populations, zero values and missing rows (R25)
type: rule
related: [small-groups, ratios-and-annualization, installment-judgement, grains-and-dimensions, M07, M08, M09, M10, M11, M18, M31, M32, M33, M45, M46]
---

# Metric populations, zero values and missing rows (R25)

**R25.** Each metric has a population: the records it is counted over. A row exists for a group only when the population has records in it.

## Cases the manual names

Metrics where a group in the population shows 0:

- M07 and M08: the population is the active loans. The days-past-due condition only selects which balances are added. A group with active loans and none delinquent shows 0.
- M09, M11 and M18: their numerators work the same way. A group in the population with nothing in the numerator shows 0, not an empty row.
- M10: the population is the active loans. A group with active loans and none modified on or before the snapshot date shows 0.
- M31: the population is the judged installments. A group with judged installments and none missed shows 0.

Metrics counted over their own records, so a group without them has no row:

- M32, M33, M45 and M46: counted over charge-offs, recoveries, posted credits other than interest credits, and posted debits respectively. A group with none of them has no row for that metric; a group whose only posted credits are interest credits has no M45 row.
- M36: counted over interest accruals other than those of non-accrual loans. A group whose accruals are all on non-accrual loans has no M36 row and no interest part in M38. M39 for such a group is 0, not empty, because its population is the month-end balances.
- M37: counted over charged, unwaived fees other than prepayment penalties. A group whose only such fees are prepayment penalties has no M37 row and no fee part in M38.

## Link to R15

R15 counts the customers behind a row on the records of the metric's population that enter that row; for a ratio, on its denominator's population. For a count of customers, they are the customers counted in the row. See `small-groups`.

So for M07, M08 and M10 the customers behind a row are those, in any role, on all the active loans in the row, not only the delinquent or modified ones. For M31 they are the customers on the loans of all the judged installments in the row, not only the missed ones.

## Link to R14

M31's population is the judged installments. A group or period whose installments are all unjudged has no judged installments, so it has no missed count; the answer says they are not yet judged (R14).

## Pitfalls

- Dropping a group with active loans from an M07, M08 or M10 result because none of its loans meets the condition. It shows 0.
- Dropping a group with judged installments from an M31 result because none was missed. It shows 0.
- Showing a 0 row for M32, M33, M45 or M46 for a group with no such records. There is no row.
- Counting R15 customers only on the records that meet the condition instead of the whole population.
- Treating a combination with no records as a row. R15 says it is not a row.
