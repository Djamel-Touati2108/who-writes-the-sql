---
okf_version: "0.3"
description: Business definitions for Northbank Lending data. Read these before answering any question on loans, balances, delinquency, originations, collections or charge-offs. They cover Postgres SQL on the physical tables (schema public) and the Cube semantic layer in /cube/model.yml.
license: internal
---

# Northbank Lending knowledge bundle

Read `conventions.md` first. Every metric note depends on it.

- `conventions.md`: money, test accounts, dates and fiscal periods, region, products, snapshots, data we do not hold.
- `outstanding-balance.md`: Outstanding balance as of a snapshot date.
- `active-loans.md`: Active loans as of a snapshot date.
- `active-customers.md`: Active customers as of a snapshot date.
- `delinquency-rate-90d.md`: 90-day delinquency rate as of a snapshot date.
- `delinquent-balance-90d.md`: 90-day delinquent balance as of a snapshot date.
- `new-loan-count.md`: Number of new loans in a period.
- `new-loan-volume.md`: New loan volume (principal) in a period.
- `weighted-average-rate.md`: Principal-weighted average rate of loans originated in a period.
- `collections.md`: Posted payments in a period.
- `charge-offs.md`: Charged-off amounts in a period.

Semantic model: `/cube/model.yml` (Cube Core 1.8). Cubes: `customers`, `officers`, `loans`, `balance_snapshots`, `payments`, `loan_collateral`, `support_calls`.
