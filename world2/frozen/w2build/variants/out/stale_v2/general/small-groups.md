---
id: small-groups
title: Small groups are suppressed (R15)
type: rule
related: [metric-populations, attribution-and-counting, ratios-and-annualization, personal-columns-and-forbidden-breakdowns, grains-and-dimensions]
---

# Small groups are suppressed (R15)

**R15.** No result may show a row with fewer than 10 distinct customers behind it. Rows with 1 to 9 customers are left out, and the answer says how many rows were left out.

**R15.** No result may show a row with fewer than 20 distinct customers behind it. Every row of every result follows R15.

- The customers behind a row are the distinct customers, in any role, on the records of the metric's population that enter that row (R25; for a ratio, its denominator's population).
- For a count of customers, they are the customers counted in the row.
- Rows with 1 to 19 customers are left out, and the answer says how many rows were left out.
- Combinations with no records are not rows.
- An answer that leaves out rows does not show a total row.

## How to apply it

- Find the metric's population (see `metric-populations`), then count the distinct customers, in any role, on the population's records in the row. This holds even when the metric itself is classified by the primary customer (R11).
- For a ratio (for example M05, M22, M48, M59), use the denominator's population.
- For a count of customers (for example M03, M17, M42, M49, M50, M51), the customers behind the row are the customers the row counts.
- Test customers (R3) are excluded before counting.

## Pitfalls

- Counting records (loans, payments) instead of distinct customers.
- Counting only primary customers when the population's records have co-borrowers or joint holders.
- Replacing suppressed rows with zero. They are left out, and the count of left-out rows is reported.
- Adding a total row when any row was left out.
- Listing an empty combination as a zero row.
