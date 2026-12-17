---
id: money-and-fx
title: Money, cents and conversion to CAD (R1, R2)
type: rule
related: [counting-date, snapshots, tables-reference, tables-fees-and-service, M01, M13, M15, M27, M37, M40]
---

# Money, cents and conversion to CAD (R1, R2)

The bank's currencies are CAD and USD.

## R1: storage and reporting

Money is stored in cents of the row's own currency, as whole numbers. Reported money is in Canadian dollars. Every money metric therefore needs two steps: convert cents to dollars, and convert the row's currency to CAD.

Where the currency lives:

- Loan money (`loans.principal`, `loan_balance_snapshots.balance`, `loan_payments` amounts, `charge_offs.amount`, `recoveries.amount`, `interest_accruals.amount`, `loan_collateral.appraised_value`) is in the loan's currency, `loans.currency_code`.
- Deposit money (`deposit_balance_snapshots.balance`, `deposit_transactions.amount`) is in the account's currency, `deposit_accounts.currency_code`.
- `fees` and `loan_applications` carry their own `currency_code`.

## R2: conversion to CAD

- A balance uses the rate on its snapshot date.
- Any other amount uses the rate on the date it is counted by (R9, see `counting-date`).
- If there is no rate on that date, use the latest earlier rate.
- CAD converts at 1.
- Convert each row, then add.
- A fee converts from its own `currency_code` (not the currency of the loan or account it belongs to).

## The fx_rates table

`fx_rates` (rate_date, currency_code, cad_per_unit) holds the USD rate on Bank of Canada publication days only: no weekends and no Bank of Canada holidays. It covers 2023-10-03 to 2026-09-30. 2026-09-30 is a Bank of Canada holiday, so the last rate is dated 2026-09-29. Under R2, an amount or balance dated 2026-09-30 (including the 2026-09-30 snapshot) uses the 2026-09-29 rate. CAD is not stored; it converts at 1, so there is no CAD row to join to.

## Pitfalls

- Weekends and holidays have no rate; use the latest earlier rate.
- Expecting a rate on 2026-09-30. There is none; use 2026-09-29.
- Adding cents across rows before converting. Convert each row, then add.
- Converting a fee with the loan's or account's currency instead of the fee's own `currency_code`.
- Weighted averages "by CAD principal" (M15, M16) need the principal converted first.
- A metric made of parts with different dates (M34, M38) converts each part at the rate on its own date.
