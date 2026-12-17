---
type: metric
title: Charge-offs (for a period)
description: Total charged-off amount on loans closed as charged off in a period, in dollars.
---

# Charge-offs (for a period)

## What it means

How much we wrote off as lost on loans that were closed as charged off in a period.

## Definition

Take the loans whose status is charged_off and whose closed_date falls in the period. Add up their charged_off_amount and divide by 100 to get dollars.

## Date it is filtered on

closed_date on loans. Not orig_date and not a snapshot date.

## Unit

Dollars (charged_off_amount is stored in cents, divide by 100).

## Rules from conventions that apply

- Money: charged_off_amount is in cents.
- Test accounts: leave out loans whose customer is a test account.
- Dates and periods: calendar by default, fiscal only when the question says so. The fiscal year starts on 1 November. Data runs to 30 September 2026.
- Region: the customer's current address (valid_to empty), not customers.province_code.
- Products: by product_code, reported with product names.
- Joins that repeat rows: sum from loans alone.

## Traps

- Filtering on orig_date. That gives charge-offs among loans made in the period, which is a different question.
- Leaving out the status condition and summing charged_off_amount for any loan closed in the period.
- Using snapshot balances (for example the last balance before closing) instead of charged_off_amount.
- Joining to loan_collateral or payments, which repeats each loan's charged-off amount.
- Netting off recoveries or collateral value. The manual defines no recoveries and no net charge-off.
- Forgetting the test-account exclusion.

## What the manual does not define

What to do with a charged_off loan whose charged_off_amount or closed_date is empty. Recoveries after charge-off and net charge-offs. A charge-off rate (for instance against outstanding balance). The other loan status values.
