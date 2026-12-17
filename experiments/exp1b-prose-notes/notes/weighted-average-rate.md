---
type: metric
title: Weighted average rate (for a period)
description: Principal-weighted average annual interest rate of loans originated in a period, as a percentage.
---

# Weighted average rate (for a period)

## What it means

The typical interest rate on the loans we made in a period. Bigger loans count for more, in proportion to their principal.

## Definition

Take the loans whose orig_date falls in the period. For each loan, multiply its annual_rate_bps by its principal. Add those products up, then divide by the total principal of the same loans. That gives the weighted average in basis points. Divide by 100 to express it as a percentage (100 basis points = 1%).

The weights can be in cents or in dollars. The unit cancels out, as long as numerator and denominator use the same unit.

## Date it is filtered on

orig_date on loans. The rate describes loans made in the period, not the loans on the book at some date.

## Unit

Percent per year. For example, 725 basis points is 7.25%.

## Rules from conventions that apply

- Test accounts: leave test-account loans out of both the weighted sum and the total principal.
- Dates and periods: calendar by default, fiscal only when the question says so. Fiscal years start on 1 November. Data ends on 30 September 2026.
- Region: the customer's current address (valid_to empty).
- Products: by product_code, reported with product names. Each product's rate is weighted within that product only.
- Joins that repeat rows: work from loans alone.

## Traps

- Using a simple average of annual_rate_bps. The manual asks for a principal-weighted average.
- Weighting by snapshot balance instead of principal.
- Using a different set of loans in the numerator and the denominator, for example dropping test loans from one side only.
- Joining to loan_collateral or payments. That repeats loans and skews the weights toward loans with more collateral items or more installments.
- Mixing up units. annual_rate_bps is basis points, not cents and not a percentage. 650 means 6.5%, not 650% and not $6.50.
- Averaging per-product rates to get an overall rate. The overall rate has to be weighted across all loans in the period at once.
- Applying the rate to loans active on a date. The manual defines it only for loans originated in a period.

## What the manual does not define

A weighted rate for the outstanding book at a date. Whether the rate is fixed or variable. Rounding (how many decimals to show).
