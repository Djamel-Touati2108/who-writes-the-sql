---
type: metric
title: Active customers (as of a date)
description: Number of distinct customers holding at least one active loan on one snapshot date.
---

# Active customers (as of a date)

## What it means

How many customers had at least one open loan with money owed at a given month-end.

## Definition

Count the distinct customers who have at least one loan active on that snapshot date. A loan is active on the date if its row in loan_balance_snapshots for that date has a balance greater than 0. Go from each active snapshot row to its loan, take the loan's customer_id, and count each customer once.

## Date it is filtered on

snapshot_date, set to exactly one date.

## Unit

A count of customers.

## Rules from conventions that apply

- Test accounts: test-account customers are never counted.
- Snapshots and active: activity comes only from the snapshot row on that date, with a balance greater than 0.
- Joins that repeat rows: a customer with several active loans shows up on several rows. Count distinct customers.
- Region: by the province of the customer's current address (valid_to empty), not customers.province_code.
- Data coverage: the latest snapshot is 2026-09-30.

## Traps

- Counting loans instead of distinct customers. That gives active loans, a different metric.
- Counting everyone in the customers table, or everyone who has ever had a loan. A customer is active only through an active loan on that date.
- Breakdowns by product do not add up to the total. A customer with an active mortgage and an active auto loan is one active customer overall, but counts once under Mortgage and once under Auto loan. Breakdowns by region do add up, as long as each customer has exactly one current address.
- Joining customers to all their addresses, which repeats a customer once per address. Counting distinct customers hides that repetition in the total, but a region breakdown would then put the customer in old regions too.
- Using customers.created_at or customers.province_code. Neither has a part in this metric.
- Forgetting the test-account exclusion.

## What the manual does not define

Which snapshot to use for a date that is not a month-end. Any count of active customers over a period. What to do with a customer who has no current address, or more than one, in a regional breakdown.
