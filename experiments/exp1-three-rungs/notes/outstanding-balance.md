---
type: Metric
title: Outstanding balance
description: Sum of loan balances on one snapshot date, in dollars, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: balance_snapshots.outstanding_balance
dimensions: [balance_snapshots.snapshot_date, balance_snapshots.snapshot_fiscal_year, balance_snapshots.snapshot_fiscal_quarter, balance_snapshots.is_fiscal_quarter_end, balance_snapshots.is_calendar_quarter_end, balance_snapshots.days_past_due, customers.region, customers.segment, loans.product_code, loans.product_name, officers.branch_city]
status: stable
---

# Outstanding balance (as of a date)

The sum of `balance` over all snapshot rows for one snapshot date, in dollars. This sums every row for the date, not only active loans.

## SQL (Postgres)
```sql
SELECT a.province_code AS region,                -- optional breakdown
       SUM(s.balance) / 100.0 AS outstanding_balance
FROM loan_balance_snapshots s
JOIN loans l     ON l.loan_id = s.loan_id
JOIN customers c ON c.customer_id = l.customer_id
LEFT JOIN addresses a ON a.customer_id = c.customer_id AND a.valid_to IS NULL
WHERE s.snapshot_date = DATE '2026-09-30'
  AND c.email NOT LIKE '%@test.northbank.ca'
GROUP BY a.province_code;
```

## Cube
```json
{"measures": ["balance_snapshots.outstanding_balance"],
 "dimensions": ["customers.region"],
 "timeDimensions": [{"dimension": "balance_snapshots.snapshot_date",
                     "dateRange": ["2026-09-30", "2026-09-30"]}]}
```
For a monthly trend, add `"granularity": "month"` with a wider range. For balances at fiscal quarter ends, filter `balance_snapshots.is_fiscal_quarter_end` equals `true` and group by `balance_snapshots.snapshot_date`.

## Caveats
- Every query must pin one snapshot date, or group by month or day. Never sum across dates.
- The end of a fiscal year is its 10-31 snapshot (FY2025 end = 2025-10-31). The FY2026 end (2026-10-31) is not in the data.
