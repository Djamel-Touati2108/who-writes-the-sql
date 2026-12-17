---
type: Metric
title: 90-day delinquent balance
description: Balance, in dollars, of active loans with days_past_due of 90 or more on the snapshot date, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: balance_snapshots.delinquent_balance_90d
dimensions: [balance_snapshots.snapshot_date, balance_snapshots.snapshot_fiscal_year, balance_snapshots.snapshot_fiscal_quarter, balance_snapshots.is_fiscal_quarter_end, balance_snapshots.is_calendar_quarter_end, customers.region, customers.segment, loans.product_code, loans.product_name, officers.branch_city]
status: stable
---

# 90-day delinquent balance (as of a date)

The sum of `balance`, in dollars, over loans active on the snapshot date (`balance > 0`) with `days_past_due >= 90`.

## SQL (Postgres)
```sql
SELECT SUM(s.balance) / 100.0 AS delinquent_balance_90d
FROM loan_balance_snapshots s
JOIN loans l     ON l.loan_id = s.loan_id
JOIN customers c ON c.customer_id = l.customer_id
WHERE s.snapshot_date = DATE '2026-09-30'
  AND s.balance > 0
  AND s.days_past_due >= 90
  AND c.email NOT LIKE '%@test.northbank.ca';
```

## Cube
```json
{"measures": ["balance_snapshots.delinquent_balance_90d"],
 "dimensions": ["loans.product_name"],
 "timeDimensions": [{"dimension": "balance_snapshots.snapshot_date",
                     "dateRange": ["2026-09-30", "2026-09-30"]}]}
```

## Caveats
- This is not the input to the delinquency rate, which counts loans. A balance-based delinquency share is not defined in the manual. If asked for one, say it is not a defined metric.
- Pin one snapshot date, or group by month.
