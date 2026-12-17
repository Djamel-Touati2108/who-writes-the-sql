---
type: Metric
title: Charge-offs
description: Sum of charged_off_amount, in dollars, for loans with status charged_off and closed_date in the period, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: loans.charge_offs
dimensions: [loans.closed_date, loans.closed_fiscal_year, loans.closed_fiscal_quarter, loans.product_code, loans.product_name, customers.region, customers.segment, officers.branch_city]
status: stable
---

# Charge-offs (for a period)

The sum of `charged_off_amount`, in dollars, over loans with `status = 'charged_off'` and `closed_date` in the period.

## SQL (Postgres)
```sql
SELECT SUM(l.charged_off_amount) / 100.0 AS charge_offs
FROM loans l
JOIN customers c ON c.customer_id = l.customer_id
WHERE l.status = 'charged_off'
  AND l.closed_date >= DATE '2026-01-01' AND l.closed_date < DATE '2027-01-01'   -- calendar 2026
  AND c.email NOT LIKE '%@test.northbank.ca';
```

## Cube
```json
{"measures": ["loans.charge_offs"],
 "dimensions": ["customers.region"],
 "timeDimensions": [{"dimension": "loans.closed_date",
                     "dateRange": ["2026-01-01", "2026-12-31"]}]}
```

## Caveats
- Filter the period on `loans.closed_date`, never on `loans.orig_date`.
- The manual defines no charge-off rate and no count of charged-off loans. Say so if you are asked for them.
