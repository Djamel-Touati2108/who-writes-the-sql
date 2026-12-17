---
type: Metric
title: New loan volume
description: Sum of principal, in dollars, of loans whose orig_date falls in the period, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: loans.new_loan_volume
dimensions: [loans.orig_date, loans.orig_fiscal_year, loans.orig_fiscal_quarter, loans.product_code, loans.product_name, loans.term_months, customers.region, customers.segment, officers.branch_city]
status: stable
---

# New loan volume (for a period)

The sum of `principal`, in dollars, over loans with `orig_date` in the period.

## SQL (Postgres)
```sql
SELECT SUM(l.principal) / 100.0 AS new_loan_volume
FROM loans l
JOIN customers c ON c.customer_id = l.customer_id
WHERE l.orig_date >= DATE '2026-07-01' AND l.orig_date < DATE '2026-10-01'   -- calendar Q3 2026
  AND c.email NOT LIKE '%@test.northbank.ca';
```

## Cube
```json
{"measures": ["loans.new_loan_volume"],
 "dimensions": ["customers.region"],
 "timeDimensions": [{"dimension": "loans.orig_date",
                     "dateRange": ["2026-07-01", "2026-09-30"]}]}
```

## Caveats
- Filter on `loans.orig_date` only.
- Do not join collateral to loans when you sum principal. It would repeat loans.
