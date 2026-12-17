---
id: data-period
title: Data period, the 2023 migration and incomplete periods (R4)
type: rule
related: [counting-date, snapshots, fiscal-calendar, data-not-held, M12, M17, M44, M50]
---

# Data period, the 2023 migration and incomplete periods (R4)

## The 1 November 2023 migration

The bank has existed for years, but its database was migrated on 1 November 2023.

- Customers, loans and deposit accounts that existed on 1 November 2023 were carried over with their real creation, origination and opening dates, together with their full segment and address history and the officers' full branch history.
- Loans and accounts closed before that date were not carried over.
- Household memberships, consents and loan modifications valid or made before 1 November 2023 were carried over for carried-over customers and loans, with their original dates.
- Events (applications, payments, fees, charge-offs, recoveries, interest accruals, transactions, calls, complaints, campaign contacts) are held from 2023-11-01 to 2026-09-30.
- Balance snapshots are taken at every calendar month-end from 2023-11-30 to 2026-09-30 (35 snapshot dates).

So the tables contain dates long before 2023-11-01 (for example `customers.created_at`, `loans.orig_date`, `deposit_accounts.opened_date`, `loan_modifications.mod_date` and the history tables), but only for carried-over rows.

## R4

Events and snapshots exist only from 2023-11-01 to 2026-09-30.

- A period that lies entirely before 2023-11-01 or entirely after 2026-09-30 has no data, and a question about it is refused.
- A period that crosses 2023-11-01 or 2026-09-30 is incomplete: report the value for the dates covered and say which dates those are.
- Origination, opening and new-customer metrics (M12 to M18, M44, M50) count only dates from 2023-11-01, although carried-over rows with earlier dates are in the tables.
- R4 applies to the date a metric is counted by. An earlier `orig_date` or `created_at` used as an attribute of a loan or customer is not a period. Breakdowns by such an attribute date are not in the metric catalog.

## Fiscal periods the manual flags

FY2024 period 1 starts three days before the data. FY2026 period 12 runs past the end of the data. See `fiscal-calendar`.

## Pitfalls

- Counting carried-over loans, accounts or customers as "new" because their dates sit in a requested period that starts before 2023-11-01. New-item metrics only count dates from 2023-11-01.
- Reporting a period that crosses a boundary without saying which dates are covered.
- Answering a question about a period wholly outside the data instead of refusing it.
