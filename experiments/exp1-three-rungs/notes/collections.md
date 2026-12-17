---
type: Metric
title: Collections
description: Sum of payment amount, in dollars, for posted payments with paid_date in the period, test accounts excluded.
semantic_model: /cube/model.yml
semantic_model_version: sha256:0996b84b2a62c99f791b6a2c5190ad99f6dd4b6da82bdffb279aca7638df070f
metric: payments.collections
dimensions: [payments.paid_date, payments.paid_fiscal_year, payments.paid_fiscal_quarter, loans.product_code, loans.product_name, customers.region, customers.segment, officers.branch_city]
status: stable
---

# Collections (for a period)

The sum of `amount`, in dollars, for payments with `status = 'posted'` and `paid_date` in the period. Reversed payments bounced and are never collections. Payments with null `paid_date` are unpaid.

## SQL (Postgres)
```sql
SELECT SUM(p.amount) / 100.0 AS collections
FROM payments p
JOIN loans l     ON l.loan_id = p.loan_id
JOIN customers c ON c.customer_id = l.customer_id
WHERE p.status = 'posted'
  AND p.paid_date >= DATE '2026-08-01' AND p.paid_date < DATE '2026-11-01'   -- FY2026 Q4 (data only to 2026-09-30)
  AND c.email NOT LIKE '%@test.northbank.ca';
```

## Cube
```json
{"measures": ["payments.collections"],
 "dimensions": ["loans.product_name"],
 "timeDimensions": [{"dimension": "payments.paid_date",
                     "dateRange": ["2026-08-01", "2026-10-31"]}]}
```
The measure already applies `status = 'posted'` and `paid_date IS NOT NULL`.

## Caveats
- Filter the period on `payments.paid_date`, never on `payments.due_date`.
- The manual defines no metric for amounts due, overdue installments or collection rate. Say so if you are asked for them.
