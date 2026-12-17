---
id: ratios-and-annualization
title: Ratios of totals and annualized rates (R12, R13)
type: rule
related: [snapshots, fiscal-calendar, data-period, small-groups, metric-populations, M35, M39]
---

# Ratios of totals and annualized rates (R12, R13)

## R12: ratio of totals

A rate or ratio for a group is the ratio of the group's totals, never the average of sub-group rates. To get a group's rate, compute its numerator total and its denominator total, then divide.

## R13: net charge-off rate and portfolio yield

Applies to M35 (net charge-off rate) and M39 (portfolio yield).

- Reported only by calendar month, quarter or year.
- Not broken down by segment or age band.
- Annualized: multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data.
- The denominator is the average outstanding loan balance (M01) over those month-end snapshots, counting every one of them, including those on which the group has no balance.

R4 still applies to a period that crosses the data boundary: say which dates are covered. R6 forbids fiscal grains for these metrics, and the grain table forbids day.

## Pitfalls

- Averaging monthly rates to get a quarterly rate (breaks R12).
- Dividing by a fixed number of months instead of the number of month-end snapshots in the period within the data.
- Averaging only over the month-ends where the group has a balance. Every month-end in the period within the data counts, with the group's balance on a month-end where it has none taken as zero in the average.
- Summing month-end balances instead of averaging them (R5).
- Breaking M35 or M39 down by segment or age band.
