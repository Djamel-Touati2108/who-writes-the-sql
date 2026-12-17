---
type: metric
title: Outstanding balance (as of a date)
description: Total balance owed on our loans on one snapshot date, in dollars.
---

# Outstanding balance (as of a date)

## What it means

How much money customers owed us on their loans at the end of a given month-end. It is a stock measured at a point in time, not a flow over a period.

## Definition

Take the rows in loan_balance_snapshots for that one snapshot date. Add up their balance. Divide by 100 to get dollars.

The manual defines it as the sum over the snapshot rows for the date. It does not limit the sum to active loans. Rows with a zero balance add nothing, so for zero balances the two readings agree. They would differ only if a balance were negative, and the manual does not say whether that can happen.

## Date it is filtered on

snapshot_date, set to exactly one date. Not orig_date and not closed_date.

## Unit

Dollars (stored in cents, divide by 100).

## Rules from conventions that apply

- Money: balance is in cents.
- Test accounts: drop snapshot rows for loans whose customer is a test account. Snapshot rows carry no customer, so this needs the link from the snapshot to its loan and from the loan to its customer.
- Snapshots: use only the rows for the one date. Never add balances across dates.
- Region: for a breakdown by region, use the province of the customer's current address (valid_to empty), not customers.province_code.
- Products: break down by the loan's product_code and report product names.
- Data coverage: the latest snapshot is 2026-09-30.

## Traps

- Adding balances across several snapshot dates, for example to get a "quarterly balance". That counts the same money once per month. The manual defines no total or average balance over a period.
- Forgetting the test-account exclusion because the query starts from the snapshot table.
- Joining to loan_collateral, which repeats a loan's balance once per collateral item, or to payments, which repeats it once per installment.
- Joining customers to all their addresses instead of the current one, which repeats balances once per address.
- Using principal from loans instead of the snapshot balance. Principal is the amount at origination, not what is owed now.
- Using loans.status to decide which loans to include. The definition rests on the snapshot rows alone.
- Asking for a date that is not a month-end. Only month-ends have rows, and the manual does not say which snapshot to use instead.

## What the manual does not define

Which snapshot to use for a date that is not a month-end. Which snapshot stands for a whole period. Treatment of negative balances. Rounding.
