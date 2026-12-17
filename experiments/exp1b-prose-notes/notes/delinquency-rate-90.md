---
type: metric
title: 90-day delinquency rate (as of a date)
description: Share of active loans that are 90 or more days past due on one snapshot date, as a percentage of loan count.
---

# 90-day delinquency rate (as of a date)

## What it means

Out of all the loans that were open at a given month-end, the share that were seriously behind: 90 days or more past due.

## Definition

Work only with the loans active on that snapshot date, meaning loans with a row in loan_balance_snapshots for that date and a balance greater than 0.

- The denominator is the number of those active loans.
- The numerator is the number of those active loans whose days_past_due on the same snapshot row is 90 or more.

Divide the numerator by the denominator and multiply by 100 to report a percentage. It is a share of loans by count, not a share of balance.

## Date it is filtered on

snapshot_date, set to exactly one date. days_past_due comes from the same row as the balance.

## Unit

Percent of active loans (a share of loan counts).

## Rules from conventions that apply

- Test accounts: leave test-account loans out of both numerator and denominator.
- Snapshots and active: both counts are limited to active loans on that date.
- Region: by the customer's current address (valid_to empty).
- Products: by product_code, reported with product names.
- Data coverage: the latest snapshot is 2026-09-30.

## Traps

- Weighting by balance. Delinquent balance over total balance is a different figure. The manual defines this rate on counts. If someone wants the balance share, the manual does not define it.
- Using the wrong denominator: all loans, all snapshot rows on the date including zero balances, or every loan ever made. Only active loans count.
- Counting delinquent loans that are not active. A row with days_past_due of 90 or more and a zero balance is outside both counts.
- Using "more than 90" instead of "90 or more". A loan at exactly 90 days is delinquent.
- Working out lateness from the payments table (due_date against paid_date). The manual measures delinquency with days_past_due on the snapshot.
- Mixing snapshot dates, such as the numerator from one month and the denominator from another, or averaging the rate over several months. The manual does not define a rate over a period.
- Forgetting the test-account exclusion on either side.
- Reporting a fraction (0.034) when a percentage (3.4%) is expected.

## What the manual does not define

Any other delinquency threshold (30 or 60 days). The rate when there are no active loans in a slice. Rounding. Which snapshot to use for a date that is not a month-end.
