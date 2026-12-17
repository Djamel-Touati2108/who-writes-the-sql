---
type: metric
title: Active loans (as of a date)
description: Number of loans with a positive balance on one snapshot date.
---

# Active loans (as of a date)

## What it means

How many loans were still open with money owed on them at a given month-end.

## Definition

Count the loans that are active on that snapshot date. A loan is active on a snapshot date if it has a row in loan_balance_snapshots for that date with a balance greater than 0. There is one row per loan per date, so each active loan is counted once.

## Date it is filtered on

snapshot_date, set to exactly one date.

## Unit

A count of loans.

## Rules from conventions that apply

- Test accounts: leave out loans that belong to a test-account customer, traced from the snapshot row to its loan and from the loan to its customer.
- Snapshots and active: activity comes only from the snapshot row on that date. A balance of exactly 0 is not active. A loan with no row on that date is not active.
- Region: by the customer's current address (valid_to empty), not customers.province_code.
- Products: by the loan's product_code, reported with product names.
- Data coverage: the latest snapshot is 2026-09-30.

## Traps

- Deciding activity from loans.status or from an empty closed_date. The manual defines active only through the snapshot balance.
- Counting rows across several snapshot dates, which counts a loan once per month. "Loans active during Q3" is not defined by the manual. Only "active on a snapshot date" is.
- Counting every row on the date, including zero-balance rows.
- Counting loans after joining to loan_collateral or payments, which repeats each loan.
- Counting loans that originated in a period ("new loans") when the question is about active loans, or the other way round.
- Forgetting the test-account exclusion.

## What the manual does not define

Which snapshot to use for a date that is not a month-end. How to measure active loans over a period rather than on a date.
