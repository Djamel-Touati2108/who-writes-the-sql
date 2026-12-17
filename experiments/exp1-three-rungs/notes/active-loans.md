---
type: Metric
title: Active loans
description: Number of loans with a snapshot row on the date and balance greater than 0, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: balance_snapshots.active_loans
dimensions: [balance_snapshots.snapshot_date, balance_snapshots.snapshot_fiscal_year, balance_snapshots.snapshot_fiscal_quarter, balance_snapshots.is_fiscal_quarter_end, balance_snapshots.is_calendar_quarter_end, customers.region, customers.segment, loans.product_code, loans.product_name, officers.branch_city]
status: stable
---

# Active loans (as of a date)

The number of loans active on a snapshot date: loans with a row on that date where `balance > 0`.

## SQL (Postgres)
```sql
SELECT COUNT(DISTINCT s.loan_id) AS active_loans
FROM loan_balance_snapshots s
JOIN loans l     ON l.loan_id = s.loan_id
JOIN customers c ON c.customer_id = l.customer_id
WHERE s.snapshot_date = DATE '2026-09-30'
  AND s.balance > 0
  AND c.email NOT LIKE '%@test.northbank.ca';
```
For a region breakdown, add `LEFT JOIN addresses a ON a.customer_id = c.customer_id AND a.valid_to IS NULL` and `GROUP BY a.province_code`.

## Cube
```json
{"measures": ["balance_snapshots.active_loans"],
 "dimensions": ["loans.product_name"],
 "timeDimensions": [{"dimension": "balance_snapshots.snapshot_date",
                     "dateRange": ["2026-09-30", "2026-09-30"]}]}
```

## Caveats
- Do not use `loans.status = 'active'` (Cube `loans.status`). "Active" is defined by the snapshot.
- Pin one snapshot date, or group by month.
