---
type: Metric
title: Weighted average rate
description: Principal-weighted average annual_rate_bps of loans originated in the period, as a percentage, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: loans.weighted_average_rate
dimensions: [loans.orig_date, loans.orig_fiscal_year, loans.orig_fiscal_quarter, loans.product_code, loans.product_name, loans.term_months, customers.region, customers.segment, officers.branch_city]
status: stable
---

# Weighted average rate (for a period)

For loans with `orig_date` in the period: SUM(principal x annual_rate_bps) / SUM(principal), converted from basis points to percent (100 bps = 1%).

## SQL (Postgres)
```sql
SELECT SUM(l.principal::numeric * l.annual_rate_bps)
       / NULLIF(SUM(l.principal), 0) / 100.0 AS weighted_average_rate_pct
FROM loans l
JOIN customers c ON c.customer_id = l.customer_id
WHERE l.orig_date >= DATE '2024-11-01' AND l.orig_date < DATE '2025-11-01'   -- FY2025
  AND c.email NOT LIKE '%@test.northbank.ca';
```
The cents units cancel in the ratio, so there is no /100 for money here. The /100 converts bps to percent.

## Cube
```json
{"measures": ["loans.weighted_average_rate"],
 "dimensions": ["loans.product_name"],
 "timeDimensions": [{"dimension": "loans.orig_date",
                     "dateRange": ["2024-11-01", "2025-10-31"]}]}
```

## Caveats
- The result is already a percentage (e.g. 6.25 means 6.25%). The manual does not say how to round it.
- This is not a simple average of rates and not an average over the current book. It covers only loans originated in the period.
- Do not average group results to get a total. Request the measure without the dimension instead.
