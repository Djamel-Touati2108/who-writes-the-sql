---
type: metric
title: New loans (count, for a period)
description: Number of loans originated in a period, by orig_date.
---

# New loans (count, for a period)

## What it means

How many loans we made in a period.

## Definition

Count the loans whose orig_date falls in the period. Each loan is one row in loans, so each is counted once. The manual sets no condition on the loan's current status. A loan made in the period counts whether it is still open, paid off or charged off today.

This metric goes with new loan volume, which sums the principal of the same set of loans. The manual defines the two together.

## Date it is filtered on

orig_date on loans. Not the snapshot date, closed_date, or customers.created_at.

## Unit

A count of loans.

## Rules from conventions that apply

- Test accounts: leave out loans whose customer is a test account.
- Dates and periods: "year" or "quarter" without "fiscal" is the calendar period. Fiscal years start on 1 November and FY2026 is 2025-11-01 to 2026-10-31. Periods past 30 September 2026 are incomplete, which includes FY2026 and fiscal Q4 of FY2026.
- Region: the customer's current address (valid_to empty), even for past periods. Never customers.province_code.
- Products: by product_code, reported with product names.
- Joins that repeat rows: count from loans alone.

## Traps

- Counting rows after joining to loan_collateral, payments or loan_balance_snapshots, which repeats each loan.
- Counting from the snapshot table ("loans that first appear in a snapshot"). The manual defines new loans by orig_date.
- Mixing up calendar and fiscal periods. "Q1 2026" is January to March 2026. "Fiscal Q1 2026" is November 2025 to January 2026.
- Leaving out loans that were later closed or charged off. The definition has no status filter.
- Treating the count as applications or approvals. We hold no application data, so approval rates cannot be worked out.
- Forgetting the test-account exclusion.

## What the manual does not define

Anything about refinanced or renewed loans. Fiscal months. Rounding of averages built on top of this count.
