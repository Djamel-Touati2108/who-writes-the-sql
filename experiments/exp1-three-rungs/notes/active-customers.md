---
type: Metric
title: Active customers
description: Distinct customers with at least one active loan on the snapshot date, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: balance_snapshots.active_customers
dimensions: [balance_snapshots.snapshot_date, balance_snapshots.snapshot_fiscal_year, balance_snapshots.snapshot_fiscal_quarter, balance_snapshots.is_fiscal_quarter_end, balance_snapshots.is_calendar_quarter_end, customers.region, customers.segment, loans.product_code, loans.product_name, officers.branch_city]
status: stable
---

# Active customers (as of a date)

The number of distinct customers with at least one loan active on the snapshot date (snapshot row with `balance > 0`).

## SQL (Postgres)
```sql
SELECT COUNT(DISTINCT l.customer_id) AS active_customers
FROM loan_balance_snapshots s
JOIN loans l     ON l.loan_id = s.loan_id
JOIN customers c ON c.customer_id = l.customer_id
WHERE s.snapshot_date = DATE '2026-09-30'
  AND s.balance > 0
  AND c.email NOT LIKE '%@test.northbank.ca';
```

## Cube
```json
{"measures": ["balance_snapshots.active_customers"],
 "dimensions": ["customers.segment"],
 "timeDimensions": [{"dimension": "balance_snapshots.snapshot_date",
                     "dateRange": ["2026-09-30", "2026-09-30"]}]}
```

## Caveats
- By product or branch city, a customer with active loans in several groups is counted in each one, so the group totals can add up to more than the overall total. Region and segment are per customer, so those groups do not overlap.
- `customers.customer_count` is all non-test customers, not active customers.
