# Northbank Lending: how our numbers are defined

This manual is what a new analyst at Northbank Lending is told in their first week. It is the only source of business definitions. The database schema does not repeat any of it.

## Money

- Every money column in the database is stored in **cents**, as a whole number. All reported money figures are in **dollars**. Divide by 100.

## Test accounts

- Some customers are internal test accounts. A test account is any customer whose email ends in `@test.northbank.ca`.
- Test accounts, and every loan, payment, snapshot row and support call that belongs to them, are excluded from **every** business number.

## Dates and periods

- The data runs to 30 September 2026. The latest balance snapshot is 2026-09-30.
- Our **fiscal year starts on 1 November**. Fiscal year 2026 (FY2026) runs from 2025-11-01 to 2026-10-31. FY2025 runs from 2024-11-01 to 2025-10-31. Fiscal quarters: Q1 is November to January, Q2 February to April, Q3 May to July, Q4 August to October.
- "Quarter" or "year" without the word "fiscal" means the calendar quarter or year.

## Region

- A customer's **region** is the province of their **current** address: the row in `addresses` whose `valid_to` is null.
- The `province_code` column on `customers` is the province at onboarding. It is kept for history and is not the region.
- A loan's region is its customer's region.

## Products

| Code | Product name |
| --- | --- |
| MTG | Mortgage |
| AUTO | Auto loan |
| PERS | Personal loan |
| SBL | Small-business loan |

## Balance snapshots

- `loan_balance_snapshots` holds one row per loan per month-end. It is a snapshot table: a balance on 2026-09-30 is the state on that day.
- **Never add balances across snapshot dates.** A balance "as of" a date uses only the snapshot rows for that date.
- A loan is **active on a snapshot date** if it has a row on that date with `balance` greater than 0.

## Metrics

**Outstanding balance (as of a date).** The sum of `balance` over the snapshot rows for that date, in dollars.

**Active loans (as of a date).** The number of loans active on that snapshot date.

**Active customers (as of a date).** The number of distinct customers with at least one active loan on that snapshot date.

**90-day delinquency rate (as of a date).** Among loans active on that snapshot date, the share with `days_past_due` of 90 or more. It is a count of loans, not a share of balance. Reported as a percentage.

**90-day delinquent balance (as of a date).** The outstanding balance of the active loans with `days_past_due` of 90 or more, in dollars.

**New loans (count) and new loan volume (for a period).** Loans whose `orig_date` falls in the period. Volume is the sum of `principal` in dollars.

**Weighted average rate (for a period).** For loans originated in the period, the principal-weighted average of `annual_rate_bps`, reported as a percentage (100 basis points = 1%).

**Collections (for a period).** The sum of payment `amount` for payments with `status` = 'posted' and `paid_date` in the period, in dollars. Reversed payments bounced and are never collections. Payments with no `paid_date` are unpaid.

**Charge-offs (for a period).** The sum of `charged_off_amount` for loans with `status` = 'charged_off' and `closed_date` in the period, in dollars.

## Other tables

- `officers`: loan officers and the city of their branch.
- `loan_collateral`: zero or more collateral items per loan. A loan can have several items, so joining loans to collateral repeats the loan row once per item.
- `support_calls`: calls from customers to the support line, with a reason code.
- `payments`: one row per scheduled installment. `due_date` is when it was due, `paid_date` when it was paid (null if unpaid).

## What we do not hold

We do not store credit scores, customer income, loan applications (approved or declined), branch staffing or costs. Questions about these cannot be answered from our data.
