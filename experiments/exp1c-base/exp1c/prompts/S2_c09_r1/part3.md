Sum of balance of active loans (balance greater than 0) with `days_past_due` of 30 or more, in CAD.

## Counted by

Snapshot date.

## Data used

`loan_balance_snapshots.balance` and `days_past_due`; `loans.currency_code` for conversion; `loans` and `loan_borrowers` (primary) for classification.

## Rules that apply

- R1, R2: convert each balance at the snapshot-date rate (latest earlier if none), then add.
- R3: exclude test loans.
- R4, R5, R6: snapshot dates only; never add across dates; no fiscal grain.
- R8, R9, R11: classify each loan by its primary customer.
- R10: branch is the officer's branch on `orig_date`.
- R25: the population is the active loans. The days-past-due condition only selects which balances are added, so a group with active loans and none delinquent shows 0.
- R15: the customers behind a row are those, in any role, on the active loans in the row (the population); at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer. Collateral type is listed only for M01 and M02. Gender forbidden.

## Pitfalls

- Dropping a group whose active loans are all current. It shows 0.
- Counting R15 customers only on the delinquent loans. The population is all active loans in the row.
- `days_past_due` on carried-over loans can reflect installments due before 2023-11-01 that are not held.
- Summing across month-ends is not allowed.

<<< note file: metrics/M08.md >>>

---
id: M08
title: 90-day delinquent balance
type: metric
related: [snapshots, money-and-fx, metric-populations, M01, M06, M07, M09]
---

# M08 90-day delinquent balance

## Definition

Same as M07 with a 90-day threshold: sum of balance of active loans with `days_past_due` of 90 or more, in CAD.

## Counted by

Snapshot date.

## Data used

`loan_balance_snapshots.balance` and `days_past_due`; `loans.currency_code`; classification through `loans` and the primary borrower.

## Rules that apply

- R1, R2: convert each balance at the snapshot-date rate, then add.
- R3: exclude test loans.
- R4, R5, R6: snapshot dates only; never add across dates; no fiscal grain.
- R8, R9, R11: classify by the primary customer.
- R10: branch is the officer's branch on `orig_date`.
- R25: the population is the active loans; a group with active loans and none 90 or more days past due shows 0.
- R15: customers, in any role, on the active loans in the row; at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer. Collateral type is listed only for M01 and M02. Gender forbidden.

## Pitfalls

- Dropping a group with no 90-plus loans instead of showing 0.
- Numerator of M09.
- `days_past_due` on carried-over loans can reflect installments due before 2023-11-01 that are not held.

<<< note file: metrics/M09.md >>>

---
id: M09
title: 90-day delinquent balance share
type: metric
related: [snapshots, ratios-and-annualization, metric-populations, money-and-fx, M01, M06, M08]
---

# M09 90-day delinquent balance share

## Definition

M08 divided by M01, as a percentage. Balance-based: the CAD balance of active loans with `days_past_due` of 90 or more, over the total outstanding CAD balance, on the same snapshot date.

## Counted by

Snapshot date.

## Data used

`loan_balance_snapshots.balance` and `days_past_due`; `loans.currency_code`; classification through `loans` and the primary borrower.

## Rules that apply

- R1, R2: convert each balance at the snapshot-date rate before adding, for both numerator and denominator.
- R3: exclude test loans.
- R4, R5, R6: one snapshot date or per month-end; no fiscal grain.
- R8, R9, R11: classify by the primary customer.
- R10: branch is the officer's branch on `orig_date`.
- R12: a group's share is its M08 over its M01; never average sub-group shares.
- R25: a group with loans in M01 and nothing 90 or more days past due shows 0, not an empty row.
- R15: customers on the denominator's population (the loans in M01 for the row), any role, at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer. Collateral type is listed only for M01 and M02. Gender forbidden.

## Pitfalls

- Do not confuse with M06, which is count-based.
- Numerator and denominator must use the same date and the same group.
- Leaving a group empty when its share is 0.

<<< note file: metrics/M10.md >>>

---
id: M10
title: Modified active loans
type: metric
related: [snapshots, metric-populations, tables-lending, data-period, M02]
---

# M10 Modified active loans

## Definition

Count of active loans (balance greater than 0) with at least one modification whose `mod_date` is on or before the snapshot date.

## Counted by

Snapshot date.

## Data used

- `loan_balance_snapshots` (balance greater than 0 on the date).
- `loan_modifications.mod_date` (any `mod_type`: rate_reduction, term_extension, payment_holiday).
- `loans` and `loan_borrowers` (primary) for classification.

## Rules that apply

- R3: exclude test loans.
- R4, R5, R6: snapshot dates only; no adding across dates; no fiscal grain. R4 applies to the snapshot date, not to `mod_date`: modifications made before 2023-11-01 were carried over with their original dates and count.
- R8, R9, R11: classify by the primary customer.
- R10: branch is the officer's branch on `orig_date`.
- R25: the population is the active loans. The modification condition only selects which loans are counted, so a group with active loans and none modified shows 0. A group with no active loans has no row.
- R15: the customers behind a row are those, in any role, on all the active loans in the row (the population), not only the modified ones; at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer. Collateral type is listed only for M01 and M02. A breakdown by modification type is not listed in the catalog. Gender forbidden.

## Pitfalls

- Dropping a group whose active loans have no modifications. It shows 0.
- Counting R15 customers only on the modified loans.
- A loan with several modifications counts once.
- Modifications dated after the snapshot date do not count for that date.
- `loans.annual_rate_bps` and `term_months` are origination values; modifications live only in `loan_modifications`.

<<< note file: metrics/M11.md >>>

---
id: M11
title: Secured balance share
type: metric
related: [snapshots, ratios-and-annualization, metric-populations, money-and-fx, tables-lending, M01]
---

# M11 Secured balance share

## Definition

CAD balance of active loans (balance greater than 0) with at least one collateral item, divided by M01, as a percentage. A loan counts once.

## Counted by

Snapshot date.

## Data used

`loan_balance_snapshots.balance`; existence of a row in `loan_collateral` for the loan; `loans.currency_code`; classification through `loans` and the primary borrower.

## Rules that apply

- R1, R2: convert each balance at the snapshot-date rate.
- R3: exclude test loans.
- R4, R5, R6: one snapshot date or per month-end; no fiscal grain.
- R8, R9, R11: classify by the primary customer.
- R10: branch is the officer's branch on `orig_date`.
- R12: a group's share is its secured balance over its M01.
- R25: a group with loans in M01 and no secured balance shows 0, not an empty row.
- R15: customers on the denominator's population, any role, at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer. Collateral type is listed only for M01 and M02, not for M11. Gender forbidden.

## Pitfalls

- A loan with several collateral items must not have its balance counted more than once.
- The numerator is the loan balance, not `appraised_value`. Collateral is as pledged at origination; re-appraisals are not held.
- Leaving a group empty when its share is 0.

<<< note file: metrics/M12.md >>>

---
id: M12
title: New loans
type: metric
related: [data-period, attribution-and-counting, fiscal-calendar, tables-lending, M13, M14, M17]
---

# M12 New loans

## Definition

Count of loans originated in the period.

## Counted by

`loans.orig_date`.

## Data used

- `loans` (`orig_date`, `product_code`, `currency_code`, `officer_id`).
- `loan_borrowers` (primary) for classification.
- `officer_branch_history` for branch on `orig_date`.
- `loan_applications.channel` through `loans.application_id` for the channel breakdown.
- `fiscal_calendar` for fiscal grains.

## Rules that apply

- R3: exclude test loans.
- R4: count only `orig_date` from 2023-11-01 to 2026-09-30. Carried-over loans with earlier `orig_date` are in the table but are never new loans. A period crossing a data boundary is incomplete and reported for the covered dates.
- R7: fiscal grains come from `fiscal_calendar`; fiscal week is not a grain.
- R8, R9, R11: classify each loan by its primary customer (current region; segment and age band on `orig_date`).
- R10: branch is the officer's branch on `orig_date`, not `booking_branch_id`.
- R15: at least 10 distinct customers, any role, per row.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer, and channel (from the application). Gender forbidden.

## Pitfalls

- Counting carried-over loans whose `orig_date` falls inside a requested period that starts before 2023-11-01.
- The manual does not restrict M12 by `loans.status`; a loan originated in the period counts whether or not it is still active.
- Every loan originated on or after 2023-11-01 has an application, so the channel join does not drop loans in scope.

<<< note file: metrics/M13.md >>>

---
id: M13
title: New loan volume
type: metric
related: [data-period, money-and-fx, attribution-and-counting, M12, M14, M18]
---

# M13 New loan volume

## Definition

Sum of `principal` of loans originated in the period, in CAD.

## Counted by

`loans.orig_date`.

## Data used

`loans.principal`, `currency_code`, `orig_date`, `product_code`, `officer_id`; `fx_rates`; primary borrower for classification; `officer_branch_history` for branch; `loan_applications.channel` for channel.

## Rules that apply

- R1, R2: principal is in cents of the loan's currency; convert each loan at the rate on its `orig_date` (latest earlier rate if none), then add.
- R3: exclude test loans.
- R4: only `orig_date` from 2023-11-01; incomplete periods reported for covered dates.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the primary customer on `orig_date`.
- R10: branch is the officer's branch on `orig_date`.
- R15, R16: at least 10 customers per row; no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer, channel (from the application). Gender forbidden.

## Pitfalls

- Using `loan_applications.requested_amount` instead of `principal`.
- Converting USD at a period-end or average rate instead of the `orig_date` rate.
- Including carried-over loans.

<<< note file: metrics/M14.md >>>

---
id: M14
title: Average new loan size
type: metric
related: [ratios-and-annualization, M12, M13]
---

# M14 Average new loan size

## Definition

M13 divided by M12: CAD principal of loans originated in the period divided by their number.

## Counted by

`loans.orig_date`.

## Data used

Same as M12 and M13: `loans`, `fx_rates`, primary borrower, `officer_branch_history`, `loan_applications.channel`.

## Rules that apply

- R1, R2: convert each principal at its `orig_date` rate before adding.
- R3: exclude test loans.
- R4: only `orig_date` from 2023-11-01.
- R7: fiscal grains from `fiscal_calendar`.
- R8 to R11: classification and branch as for M12.
- R12: a group's average is its total volume over its total count; never average sub-group averages.
- R15: customers on the denominator's records (the new loans), any role.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer, channel (from the application). Gender forbidden.

## Pitfalls

- Averaging monthly averages for a quarter or year.
- Including carried-over loans.

<<< note file: metrics/M15.md >>>

---
id: M15
title: Weighted average rate
type: metric
related: [money-and-fx, ratios-and-annualization, tables-lending, M13, M16]
---

# M15 Weighted average rate

## Definition

Average of `annual_rate_bps` of loans originated in the period, weighted by CAD principal, expressed as a percentage.

## Counted by

`loans.orig_date`.

## Data used

`loans.annual_rate_bps`, `principal`, `currency_code`, `orig_date`; `fx_rates`; classification joins as for M12.

## Rules that apply

- R1, R2: the weight is principal converted to CAD at the `orig_date` rate.
- R3: exclude test loans.
- R4: only `orig_date` from 2023-11-01.
- R7: fiscal grains from `fiscal_calendar`.
- R8 to R11: classify by the primary customer on `orig_date`; branch is the officer's branch on `orig_date`.
- R12: compute from the group's totals, never by averaging sub-group rates.
- R15, R16: at least 10 customers on the denominator's population; no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer, channel (from the application). Gender forbidden.

## Pitfalls

- `annual_rate_bps` is the rate at origination. Changes are recorded only in `loan_modifications` and are not part of this metric.
- Weighting by principal in its original currency instead of CAD.
- Reporting the result in the stored unit instead of as a percentage.

<<< note file: metrics/M16.md >>>

---
id: M16
title: Weighted average term
type: metric
related: [money-and-fx, ratios-and-annualization, tables-lending, M13, M15]
---

# M16 Weighted average term

## Definition

Average of `term_months` of loans originated in the period, weighted by CAD principal.

## Counted by

`loans.orig_date`.

## Data used

`loans.term_months`, `principal`, `currency_code`, `orig_date`; `fx_rates`; classification joins as for M12.

## Rules that apply

- R1, R2: the weight is principal converted to CAD at the `orig_date` rate.
- R3: exclude test loans.
- R4: only `orig_date` from 2023-11-01.
- R7: fiscal grains from `fiscal_calendar`.
- R8 to R11: classify by the primary customer on `orig_date`; branch is the officer's branch on `orig_date`.
- R12: compute from the group's totals, never by averaging sub-group averages.
- R15, R16: at least 10 customers per row; no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer, channel (from the application). Gender forbidden.

## Pitfalls

- It is the term at origination; term extensions are in `loan_modifications` and are not part of this metric.
- The result is in months.
- Weighting by original-currency principal instead of CAD.

<<< note file: metrics/M17.md >>>

---
id: M17
title: New borrowers
type: metric
related: [data-period, attribution-and-counting, counting-date, small-groups, M03, M12, M50]
---

# M17 New borrowers

## Definition

Distinct customers, in any role (primary or co), whose first loan in the data originated in the period. A customer's first loan is the earliest `orig_date` among all their loans, carried-over loans included. A returning customer whose earlier loans all closed before 2023-11-01 counts as new.

## Counted by

That first `orig_date`.

## Data used

`loan_borrowers` (all roles) and `loans.orig_date` across all of the customer's loans in the data; each customer's own current region and their segment and age band on the first `orig_date`; for loan-attribute breakdowns, the attributes of the loans originated on that first `orig_date` (`loans.product_code`, `currency_code`, `officer_id`, `officer_branch_history` for branch, `loan_applications.channel` for channel).

## Rules that apply

- R3: exclude test customers.
- R4: count only first `orig_date` values from 2023-11-01. A customer whose earliest loan in the data is carried over with an earlier date is not a new borrower.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: a customer count; each customer is classified by their own region, and segment and age band on the first `orig_date`.
- Loan attributes: broken down by a loan attribute (product, currency, branch, officer, channel), a customer is classified by the loans originated on that first `orig_date`; under R11 a customer counts once under each value they hold, so rows do not add up to the total.
- R10: branch is the officer's branch on `orig_date`.
- R15: a count of customers; the customers behind a row are the customers counted in it, and a row needs at least 10.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, age band, branch, officer, channel (from the application). Gender forbidden.

## Pitfalls

- Taking the first loan only among loans originated since 2023-11-01. The minimum must include carried-over loans.
- Excluding a returning customer because they had loans before 2023-11-01 that all closed before that date. Those loans are not in the data, and the customer counts as new.
- Classifying a new borrower by a later loan's product or officer. Only loans originated on the first `orig_date` count for loan attributes.
- Counting only primary borrowers. Co-borrowers count too.
- Not the same as M50 (new customers by `created_at`).

<<< note file: metrics/M18.md >>>

---
id: M18
title: USD share of new volume
type: metric
related: [money-and-fx, ratios-and-annualization, metric-populations, data-period, M13]
---

# M18 USD share of new volume

## Definition

M13 of USD loans divided by M13 of all loans, as a percentage: the CAD-converted principal of USD loans originated in the period over the CAD principal of all loans originated in the period.

## Counted by

`loans.orig_date`.

## Data used

`loans.principal`, `currency_code`, `orig_date`; `fx_rates`; classification joins as for M12.

## Rules that apply

- R1, R2: both numerator and denominator are CAD, with each loan converted at its `orig_date` rate.
- R3: exclude test loans.
- R4: only `orig_date` from 2023-11-01.
- R7: fiscal grains from `fiscal_calendar`.
- R8 to R11: classify by the primary customer on `orig_date`; branch is the officer's branch on `orig_date`.
- R12: a group's share is its USD volume over its total volume.
- R25: a group with new loans and no USD loans shows 0, not an empty row.
- R15: customers on the denominator's population (all new loans in the row), any role, at least 10.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, region, segment, age band, branch, officer, channel (from the application). Currency is not defined for M18. Gender forbidden.

## Pitfalls

- Comparing USD amounts with CAD amounts without converting.
- Breaking the share down by currency, which is not defined.
- Leaving a group empty when its USD share is 0.

<<< note file: metrics/M19.md >>>

---
id: M19
title: Applications received
type: metric
related: [tables-lending, personal-columns-and-forbidden-breakdowns, attribution-and-counting, M20, M24]
---

# M19 Applications received

## Definition

Count of loan applications received in the period, whatever their decision (approved, declined, withdrawn, pending).

## Counted by

`loan_applications.received_date`.

## Data used

`loan_applications` (`received_date`, `product_code`, `currency_code`, `channel`, `customer_id`); the applicant's current region (`addresses`) and segment on `received_date` (`customer_segment_history`); `fiscal_calendar` for fiscal grains.

## Rules that apply

- R3: exclude applications of test customers.
- R4: events held from 2023-11-01 to 2026-09-30; incomplete periods reported for covered dates.
- R7: fiscal grains from `fiscal_calendar`; no fiscal week.
- R8, R9, R11: classified by its own customer: current region, segment on `received_date`.
- R15: at least 10 distinct applicants per row.
- R16: no gender.
- R17: never broken down or filtered by age band.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, channel (branch, online, broker). Forbidden: age band (R17), gender (R16). Not defined: branch, officer.

## Pitfalls

- Restricting to decided applications; M19 counts all received.
- Answering for an age group, which R17 forbids.
- Applications have no branch or officer dimension; the application `channel` value "branch" is a channel, not a branch.

<<< note file: metrics/M20.md >>>

---
id: M20
title: Applications decided
type: metric
related: [tables-lending, personal-columns-and-forbidden-breakdowns, M21, M22, M23, M24, M25]
---

# M20 Applications decided

## Definition

Count of applications with decision approved or declined, in the period.

## Counted by

`loan_applications.decision_date`.

## Data used

`loan_applications` (`decision`, `decision_date`, `product_code`, `currency_code`, `channel`, `customer_id`); applicant's current region and segment on `decision_date`.

## Rules that apply

- R3: exclude test customers' applications.
- R4: events from 2023-11-01 to 2026-09-30; incomplete periods reported for covered dates.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by its own customer; segment on `decision_date`.
- R15: at least 10 distinct applicants per row.
- R16: no gender.
- R17: no age band breakdown or filter.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, channel. Forbidden: age band (R17), gender. Not defined: branch, officer.

## Pitfalls

- Withdrawn rows also carry a date in `decision_date`, but a withdrawal is not a decision. Filter on the decision value, not on `decision_date` being present.
- Pending rows have no `decision_date` and are not decided.
- Counted by decision date, not received date.

<<< note file: metrics/M21.md >>>

---
id: M21
title: Approvals
type: metric
related: [tables-lending, personal-columns-and-forbidden-breakdowns, M20, M22, M26]
---

# M21 Approvals

## Definition

Count of approved applications in the period.

## Counted by

`loan_applications.decision_date`.

## Data used

`loan_applications` rows with decision approved; applicant's current region and segment on `decision_date`.

## Rules that apply

- R3: exclude test customers' applications.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by its own customer; segment on `decision_date`.
- R15: at least 10 distinct applicants per row.
- R16: no gender.
- R17: no age band breakdown or filter.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, channel. Forbidden: age band (R17), gender. Not defined: branch, officer.

## Pitfalls

- Counting approvals by `received_date`.
- Counting originated loans instead of approvals; not every approval becomes a loan (see M26).

<<< note file: metrics/M22.md >>>

---
id: M22
title: Approval rate
type: metric
related: [ratios-and-annualization, small-groups, M20, M21, M23]
---

# M22 Approval rate

## Definition

M21 divided by M20, as a percentage: approved applications over applications approved or declined, by decision date.

## Counted by

`loan_applications.decision_date`.

## Data used

`loan_applications` rows with decision approved or declined.

## Rules that apply

- R3: exclude test customers' applications.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by its own customer; segment on `decision_date`.
- R12: a group's rate is its approvals over its decided total; never average sub-group rates.
- R15: customers on the denominator's records (decided applications), at least 10 per row.
- R16: no gender.
- R17: no age band breakdown or filter.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, channel. Forbidden: age band (R17), gender. Not defined: branch, officer.

## Pitfalls

- Including withdrawn or pending applications in the denominator.
- Dividing approvals by applications received (M19).

<<< note file: metrics/M23.md >>>

---
id: M23
title: Decline rate
type: metric
related: [ratios-and-annualization, small-groups, M20, M22]
---

# M23 Decline rate

## Definition

Declined applications divided by M20, as a percentage.

## Counted by

`loan_applications.decision_date`.

## Data used

`loan_applications` rows with decision approved or declined.

## Rules that apply

- R3: exclude test customers' applications.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by its own customer; segment on `decision_date`.
- R12: ratio of the group's totals.
- R15: customers on the denominator's population (decided applications), at least 10 per row.
- R16: no gender.
- R17: no age band breakdown or filter.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, channel. Forbidden: age band (R17), gender. Not defined: branch, officer.

## Pitfalls

- Withdrawals are not declines and not decisions; they stay out of numerator and denominator.
- Pending applications have no decision and stay out.

<<< note file: metrics/M24.md >>>

---
id: M24
title: Withdrawals
type: metric
related: [tables-lending, personal-columns-and-forbidden-breakdowns, M19, M20]
---

# M24 Withdrawals

## Definition

Count of withdrawn applications in the period.

## Counted by

The withdrawal date, which is stored in `loan_applications.decision_date` for withdrawn rows.

## Data used

`loan_applications` rows with decision withdrawn; applicant's current region and segment on the withdrawal date.

## Rules that apply

- R3: exclude test customers' applications.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by its own customer; segment on the withdrawal date.
- R15: at least 10 distinct applicants per row.
- R16: no gender.
- R17: no age band breakdown or filter.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, channel. Forbidden: age band (R17), gender. Not defined: branch, officer.

## Pitfalls

- A withdrawal is not a decision; withdrawn rows are excluded from M20 to M23 and M25 even though they carry a date in `decision_date`.

<<< note file: metrics/M25.md >>>

---
id: M25
title: Median days to decision
type: metric
related: [medians-and-time-zone, tables-lending, M20]
---

# M25 Median days to decision

## Definition

Median of `decision_date` minus `received_date`, in days, over decided applications (approved or declined).

## Counted by

`loan_applications.decision_date`.

## Data used

`loan_applications.received_date`, `decision_date`, `decision`; applicant's current region and segment on `decision_date`.

## Rules that apply

- R3: exclude test customers' applications.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by its own customer.
- R15: at least 10 distinct applicants on the decided applications behind each row.
- R16: no gender.
- R17: no age band breakdown or filter.
- R23: with an even count, the median is the average of the two middle values.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family, currency, region, segment, channel. Forbidden: age band (R17), gender. Not defined: branch, officer.

## Pitfalls

- Including withdrawn rows; their `decision_date` is a withdrawal date, and a withdrawal is not a decision.
- Using a median that picks one middle value instead of averaging the two.
- Grouping by `received_date` instead of `decision_date`.

<<< note file: metrics/M26.md >>>

---
id: M26
title: Pull-through rate
type: metric
related: [tables-lending, ratios-and-annualization, data-period, M21, M12]
---

# M26 Pull-through rate

## Definition

Of approved applications, the share with a loan originated by 2026-09-30, as a percentage. Approvals with `decision_date` after 2026-08-01, that is from 2026-08-02 on, are not yet judged and are left out. Approvals decided on 2026-08-01 or earlier are judged.

## Counted by

`loan_applications.decision_date`.

## Data used

`loan_applications` (decision approved, `decision_date`); `loans.application_id` and `loans.orig_date` to find whether a loan was originated. A unique index on `loans.application_id` means at most one loan per application.

## Rules that apply

- R3: exclude test customers' applications.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by the application's own customer; segment on `decision_date`.
- R12: ratio of the group's totals.
- R15: customers on the denominator's records (judged approvals), at least 10 per row.
- R16: no gender.
- R17: no age band breakdown or filter.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year. Approvals decided from 2026-08-02 on are left out, so a period lying wholly from 2026-08-02 on has no judged approvals, and a period crossing that date uses only approvals up to 2026-08-01.

## Dimensions

Allowed: product and product family, currency, region, segment, channel. Forbidden: age band (R17), gender. Not defined: branch, officer.

## Pitfalls

- Leaving recent approvals in the denominator, which makes the rate look low.
- Excluding 2026-08-01 itself. It is judged; the cut-off starts on 2026-08-02.
- Counting by `orig_date` of the loan instead of the approval's `decision_date`.

<<< note file: metrics/M27.md >>>

---
id: M27
title: Collections
type: metric
related: [tables-lending, money-and-fx, attribution-and-counting, data-period, M28]
---

# M27 Collections

## Definition

Sum of `amount` of posted payments, in CAD.

## Counted by

`loan_payments.paid_date`.

## Data used

`loan_payments` rows with status posted (`amount`, `paid_date`); `loans.currency_code`, `product_code`, `officer_id`, `orig_date`; primary borrower for classification; `officer_branch_history` for branch.

## Rules that apply

- R1, R2: amount is in cents of the loan's currency; convert each row at the `paid_date` rate (latest earlier if none; 2026-09-30 uses the 2026-09-29 rate), then add.
- R3: exclude test loans.
- R4: events from 2023-11-01 to 2026-09-30; incomplete periods reported for covered dates.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the loan's primary customer; segment and age band on `paid_date`.
- R10: branch is the officer's branch on the loan's `orig_date`.
- R15, R16: at least 10 customers, any role, per row; no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- Including reversed or unpaid rows. Only posted rows count; unpaid rows have amount 0 and no `paid_date`.
- Using `scheduled_amount` instead of `amount`. A posted payment always covers at least the scheduled amount (there are no partial payments), and an early payoff is part of the last posted row, so that row's `amount` can be far above `scheduled_amount`. It is still a collection.
- Payments on installments due before 2023-11-01 are not held, so collections are only for installments due in the data.

<<< note file: metrics/M28.md >>>

---
id: M28
title: Interest collected
type: metric
related: [tables-lending, money-and-fx, M27, M36]
