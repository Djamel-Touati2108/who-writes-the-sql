---
type: metric
title: Collections (for a period)
description: Total of posted payments paid in a period, in dollars; reversed and unpaid payments never count.
---

# Collections (for a period)

## What it means

How much money customers actually paid us in a period.

## Definition

Take the rows in payments whose status is posted and whose paid_date falls in the period. Add up their amount and divide by 100 to get dollars.

- Reversed payments bounced. They are never collections, even when they have a paid_date in the period.
- Payments with no paid_date are unpaid and are never collections.
- The manual names no other status that counts. Only posted payments are included.

## Date it is filtered on

paid_date on payments. Not due_date.

## Unit

Dollars (amount is stored in cents, divide by 100).

## Rules from conventions that apply

- Money: amount is in cents.
- Test accounts: leave out payments on loans whose customer is a test account. Payments carry no customer, so trace them through loan_id to the loan and then to its customer.
- Dates and periods: calendar by default, fiscal only when the question says so. The fiscal year starts on 1 November. Data runs to 30 September 2026, so later periods are incomplete.
- Region: by the current address (valid_to empty) of the loan's customer.
- Products: by the loan's product_code, reported with product names.
- Payments: one row per scheduled installment. paid_date is empty when unpaid.

## Traps

- Filtering on due_date. That answers "what was due", which is a different question, and the manual does not define it.
- Counting reversed payments, or any status other than posted.
- Counting rows with no paid_date.
- Joining to loan_collateral or loan_balance_snapshots, which repeats each payment.
- Treating collections as the drop in snapshot balances. The manual defines collections from payments only.
- Forgetting the test-account exclusion, which is easy to miss because payments carry no customer column.

## What the manual does not define

Payment status values other than posted and reversed. Whether amount on unpaid rows is the scheduled amount. Splitting a payment into principal and interest. Missed, late or on-time payment rates. Collections as a share of amounts due.
