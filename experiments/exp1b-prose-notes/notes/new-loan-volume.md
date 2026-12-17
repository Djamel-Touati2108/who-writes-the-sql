---
type: metric
title: New loan volume (for a period)
description: Total principal of loans originated in a period, in dollars.
---

# New loan volume (for a period)

## What it means

How much money we lent out, measured at origination, on the loans we made in a period.

## Definition

Take the loans whose orig_date falls in the period, the same set as the new loans count. Add up their principal and divide by 100 to get dollars. No status filter applies.

## Date it is filtered on

orig_date on loans.

## Unit

Dollars (principal is stored in cents, divide by 100).

## Rules from conventions that apply

- Money: principal is in cents.
- Test accounts: leave out loans whose customer is a test account.
- Dates and periods: calendar by default, fiscal only when the question says "fiscal". The fiscal year starts on 1 November. Data ends on 30 September 2026, so FY2026 and fiscal Q4 of FY2026 are incomplete.
- Region: the customer's current address (valid_to empty), not customers.province_code.
- Products: by product_code, reported with product names.
- Joins that repeat rows: sum from loans alone.

## Traps

- Summing principal after joining to loan_collateral. A loan with three collateral items has its principal counted three times. The same happens with payments or snapshots.
- Using snapshot balances instead of principal. Balances show what is owed later, not what was lent.
- Treating principal as dollars. It is in cents.
- Mixing up calendar and fiscal periods.
- Leaving out loans that were later charged off or closed.
- Forgetting the test-account exclusion.

## What the manual does not define

The average loan size, though anyone who wants it would most likely divide volume by count. Treatment of refinanced loans. Rounding.
