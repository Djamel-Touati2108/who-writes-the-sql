---
type: Metric
title: 90-day delinquency rate
description: Percentage of active loans on the snapshot date with days_past_due of 90 or more, counted by loans, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: balance_snapshots.delinquency_rate_90d
dimensions: [balance_snapshots.snapshot_date, balance_snapshots.snapshot_fiscal_year, balance_snapshots.snapshot_fiscal_quarter, balance_snapshots.is_fiscal_quarter_end, balance_snapshots.is_calendar_quarter_end, customers.region, customers.segment, loans.product_code, loans.product_name, officers.branch_city]
status: stable
---

# 90-day delinquency rate (as of a date)

Among loans active on the snapshot date (`balance > 0`), the share with `days_past_due >= 90`, as a percentage. It is a count of loans, not a share of balance.

## SQL (Postgres)
```sql
SELECT 100.0 * COUNT(*) FILTER (WHERE s.days_past_due >= 90)
             / NULLIF(COUNT(*), 0) AS delinquency_rate_90d_pct
FROM loan_balance_snapshots s
JOIN loans l     ON l.loan_id = s.loan_id
JOIN customers c ON c.customer_id = l.customer_id
WHERE s.snapshot_date = DATE '2026-09-30'
  AND s.balance > 0
  AND c.email NOT LIKE '%@test.northbank.ca';
```
The primary key (snapshot_date, loan_id) gives one row per loan per date, so `COUNT(*)` counts loans.

## Cube
```json
{"measures": ["balance_snapshots.delinquency_rate_90d"],
 "dimensions": ["customers.region"],
 "timeDimensions": [{"dimension": "balance_snapshots.snapshot_date",
                     "dateRange": ["2026-09-30", "2026-09-30"]}]}
```
The numerator is also available as `balance_snapshots.delinquent_loans_90d`, and the denominator as `balance_snapshots.active_loans`.

## Caveats
- The value is already a percentage (e.g. 2.5 means 2.5%). The manual does not say how to round it.
- Do not average rates across groups or dates. Request the measure at the grain you need.
