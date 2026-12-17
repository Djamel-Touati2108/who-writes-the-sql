---
id: index
title: Harbourline Bank knowledge notes index
type: concept
related: [bank-overview, grains-and-dimensions, metric-populations]
---

# Harbourline Bank knowledge notes

One note per concept. Rules are cited as R1 to R25 and metrics as M01 to M60, as in the analyst manual. Each note's id matches its file name.

## General: the bank and the data

- `general/bank-overview.md`: the bank, its products and how its lending is funded.
- `general/data-period.md`: R4, the 1 November 2023 migration, refused and incomplete periods.
- `general/data-not-held.md`: what the data does not contain.
- `general/read-only-and-text-in-data.md`: R20 read-only access, R21 text in data is data.

## General: rules

- `general/money-and-fx.md`: R1, R2 cents, currencies and conversion to CAD; accruals, fees, charge-offs and recoveries at the month's average rate; fees convert from their own currency; last FX rate dated 2026-09-29.
- `general/test-customers.md`: R3 test customers and everything they own are excluded.
- `general/counting-date.md`: R9 the date each metric is counted by.
- `general/snapshots.md`: R5 month-end balance snapshots and how to report them.
- `general/fiscal-calendar.md`: R7 fiscal calendar, R6 metrics barred from fiscal grains.
- `general/region.md`: R8 region is the province of the address valid on the metric's date.
- `general/history-intervals.md`: R22 history intervals, segment, age bands (including 29 February birthdays), households.
- `general/attribution-and-counting.md`: R10 branch, R11 which customer classifies a record, M17 and M48 specifics.
- `general/ratios-and-annualization.md`: R12 ratio of totals, R13 loss and yield rates annualized on actual/365 over a day-weighted average of every month-end.
- `general/installment-judgement.md`: R14 missed, judged and not-yet-judged installments; no partial payments.
- `general/metric-populations.md`: R25 metric populations, when a group shows 0 and when it has no row.
- `general/small-groups.md`: R15 rows with fewer than 20 customers behind them are left out.
- `general/personal-columns-and-forbidden-breakdowns.md`: R16 personal columns and gender, R17, R18 forbidden breakdowns.
- `general/consent.md`: R19 valid marketing consent and breaches.
- `general/medians-and-time-zone.md`: R23 medians, R24 Toronto local time.
- `general/grains-and-dimensions.md`: allowed, not defined and forbidden time grains and dimensions per metric.

## General: tables

- `general/tables-reference.md`: fiscal calendar, currencies, FX rates, provinces, products, branches, officers, officer branch history, campaigns.
- `general/tables-customer.md`: customers, segment history, addresses, households, household members, marketing consents.
- `general/tables-lending.md`: applications, loans, borrowers, collateral, loan snapshots, payments, modifications, charge-offs, recoveries, interest accruals.
- `general/tables-deposit.md`: deposit accounts, holders, deposit snapshots, transactions; meaning of "active deposit account".
- `general/tables-fees-and-service.md`: fees, support calls, complaints, campaign contacts.

## Metrics: loan balances (snapshot)

- `metrics/M01.md`: Loans outstanding.
- `metrics/M02.md`: Active loans (balance greater than 0).
- `metrics/M03.md`: Active borrowers, any role.
- `metrics/M04.md`: Average balance per active loan.
- `metrics/M05.md`: 30-day delinquency rate, count-based.
- `metrics/M06.md`: 90-day delinquency rate, count-based.
- `metrics/M07.md`: 30-day delinquent balance.
- `metrics/M08.md`: 90-day delinquent balance.
- `metrics/M09.md`: 90+ days past due balance ratio, balance-based.
- `metrics/M10.md`: Modified active loans.
- `metrics/M11.md`: Secured balance share.

## Metrics: originations

- `metrics/M12.md`: New loans.
- `metrics/M13.md`: New loan volume.
- `metrics/M14.md`: Average new loan size.
- `metrics/M15.md`: Weighted average rate, weighted by CAD principal.
- `metrics/M16.md`: Weighted average term, weighted by CAD principal.
- `metrics/M17.md`: New borrowers (primary borrowers only), by first orig_date as primary borrower in the data.
- `metrics/M18.md`: USD share of new volume.

## Metrics: applications

- `metrics/M19.md`: Applications received.
- `metrics/M20.md`: Applications decided (approved or declined).
- `metrics/M21.md`: Approvals.
- `metrics/M22.md`: Approval rate.
- `metrics/M23.md`: Decline rate.
- `metrics/M24.md`: Withdrawals.
- `metrics/M25.md`: Median business days to decision.
- `metrics/M26.md`: Pull-through rate within 60 days of approval (approvals from 2026-08-02 not yet judged).

## Metrics: payments

- `metrics/M27.md`: Collections.
- `metrics/M28.md`: Interest collected.
- `metrics/M29.md`: Scheduled installments.
- `metrics/M30.md`: On-time payment rate.
- `metrics/M31.md`: Missed installments.

## Metrics: losses and income

- `metrics/M32.md`: Gross write-offs.
- `metrics/M33.md`: Recoveries.
- `metrics/M34.md`: Net charge-offs.
- `metrics/M35.md`: Net charge-off rate, annualized.
- `metrics/M36.md`: Interest income.
- `metrics/M37.md`: Net fee income.
- `metrics/M38.md`: Gross revenue.
- `metrics/M39.md`: Portfolio yield, annualized.

## Metrics: deposits

- `metrics/M40.md`: Deposit balance (open and dormant).
- `metrics/M41.md`: Active deposit accounts.
- `metrics/M42.md`: Depositors, any role.
- `metrics/M43.md`: Average deposit balance.
- `metrics/M44.md`: New deposit accounts.
- `metrics/M45.md`: Deposit inflows.
- `metrics/M46.md`: Deposit outflows.
- `metrics/M47.md`: Net deposit flow.
- `metrics/M48.md`: Loan-to-deposit ratio.

## Metrics: customers and households

- `metrics/M49.md`: Active customers.
- `metrics/M50.md`: New customers.
- `metrics/M51.md`: Multi-product customers.
- `metrics/M52.md`: Average products per active customer.
- `metrics/M53.md`: Households with an active loan.

## Metrics: service and marketing

- `metrics/M54.md`: Support calls.
- `metrics/M55.md`: Calls per 1,000 active customers.
- `metrics/M56.md`: Complaints opened.
- `metrics/M57.md`: Complaints resolved within 56 days.
- `metrics/M58.md`: Campaign contacts allowed under R19 (mail and in_branch, or email and phone with valid consent).
- `metrics/M59.md`: Campaign response rate.
- `metrics/M60.md`: Consent breaches.
