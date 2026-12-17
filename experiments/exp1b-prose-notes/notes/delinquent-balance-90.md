---
type: metric
title: 90-day delinquent balance (as of a date)
description: Outstanding balance of active loans 90 or more days past due on one snapshot date, in dollars.
---

# 90-day delinquent balance (as of a date)

## What it means

How much money was owed at a given month-end on loans that were 90 days or more behind.

## Definition

Take the rows in loan_balance_snapshots for that snapshot date where the loan is active (balance greater than 0) and days_past_due is 90 or more. Add up their balance and divide by 100 to get dollars.

## Date it is filtered on

snapshot_date, set to exactly one date.

## Unit

Dollars (stored in cents, divide by 100).

## Rules from conventions that apply

- Money: balance is in cents.
- Test accounts: leave out snapshot rows for loans that belong to test-account customers, traced through the loan to its customer.
- Snapshots and active: one date only, active loans only. Never add balances across dates.
- Region: by the customer's current address (valid_to empty), not customers.province_code.
- Products: by product_code, reported with product names.
- Data coverage: the latest snapshot is 2026-09-30.

## Traps

- Using "more than 90" instead of "90 or more".
- Taking the balance from a different snapshot date than the one days_past_due was read from. Both come from the same row.
- Adding delinquent balances across several month-ends.
- Using principal or charged_off_amount from loans instead of the snapshot balance. Charged-off amounts belong to the charge-offs metric.
- Joining to loan_collateral or payments, which repeats balances.
- Confusing it with the 90-day delinquency rate, which counts loans and does not weigh balances.
- Forgetting the test-account exclusion.

## What the manual does not define

A delinquent balance at any other threshold. A delinquent balance as a share of the outstanding balance. Which snapshot to use for a date that is not a month-end.
