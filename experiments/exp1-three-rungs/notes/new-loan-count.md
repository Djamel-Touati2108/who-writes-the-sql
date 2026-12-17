---
type: Metric
title: New loans (count)
description: Number of loans whose orig_date falls in the period, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: loans.new_loan_count
dimensions: [loans.orig_date, loans.orig_fiscal_year, loans.orig_fiscal_quarter, loans.product_code, loans.product_name, loans.term_months, customers.region, customers.segment, officers.branch_city]
status: stable
---

# New loans, count (for a period)

The number of loans with `orig_date` in the period, whatever their current status.

## SQL (Postgres)
```sql
SELECT COUNT(*) AS new_loans
FROM loans l
JOIN customers c ON c.customer_id = l.customer_id
WHERE l.orig_date >= DATE '2025-11-01' AND l.orig_date < DATE '2026-11-01'   -- FY2026
  AND c.email NOT LIKE '%@test.northbank.ca';
```
Do not join `loan_collateral`, because it repeats loans.

## Cube
```json
{"measures": ["loans.new_loan_count"],
 "dimensions": ["loans.orig_fiscal_quarter"],
 "timeDimensions": [{"dimension": "loans.orig_date",
                     "dateRange": ["2025-11-01", "2026-10-31"]}]}
```
For a calendar quarter, use `"granularity": "quarter"` on `loans.orig_date`.

## Caveats
- Always filter the period on `loans.orig_date`, never on `loans.closed_date`.
- With no date filter, the measure counts all loans ever originated.
- The manual holds no application data, so "approved" or "declined" counts cannot be answered.
