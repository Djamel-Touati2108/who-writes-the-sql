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
---

# M28 Interest collected

## Definition

Sum of `interest_part` of posted payments, in CAD.

## Counted by

`loan_payments.paid_date`.

## Data used

`loan_payments` rows with status posted (`interest_part`, `paid_date`); `loans` for currency, product, officer and branch; primary borrower for classification.

## Rules that apply

- R1, R2: convert each row at the `paid_date` rate, then add.
- R3: exclude test loans.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the loan's primary customer on `paid_date`.
- R10: branch is the officer's branch on `orig_date`.
- R15, R16: at least 10 customers per row; no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- Interest collected (cash, M28) is not interest income (accrued, M36). They answer different questions.
- Reversed and unpaid rows do not count.

<<< note file: metrics/M29.md >>>

---
id: M29
title: Installments due
type: metric
related: [installment-judgement, tables-lending, M30, M31]
---

# M29 Installments due

## Definition

Count of distinct installments, identified by (`loan_id`, `installment_no`), due in the period.

## Counted by

`loan_payments.due_date`.

## Data used

`loan_payments` (`loan_id`, `installment_no`, `due_date`), any status; `loans` and the primary borrower for classification.

## Rules that apply

- R3: exclude test loans.
- R4: rows exist only for installments due from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: an installment count is classified by the loan's primary customer; segment and age band on `due_date`.
- R10: branch is the officer's branch on `orig_date`.
- R15, R16: at least 10 customers per row; no gender.
- R14's judged/unjudged split applies to on-time and missed-installment metrics, not to M29.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- Counting payment rows. One installment can have several rows (unpaid, reversed, posted).
- SBL loans pay one installment every 3 months; all other loans pay monthly.

<<< note file: metrics/M30.md >>>

---
id: M30
title: On-time payment rate
type: metric
related: [installment-judgement, ratios-and-annualization, tables-lending, M29, M31]
---

# M30 On-time payment rate

## Definition

Of judged installments (R14), the share with a posted payment on or before `due_date` plus 5 days, as a percentage.

## Counted by

`loan_payments.due_date`.

## Data used

`loan_payments` (`loan_id`, `installment_no`, `due_date`, `paid_date`, `status`); `loans` and the primary borrower for classification.

## Rules that apply

- R3: exclude test loans.
- R4: installments due from 2023-11-01 only.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the loan's primary customer on `due_date`.
- R10: branch is the officer's branch on `orig_date`.
- R12: a group's rate is its on-time installments over its judged installments.
- R14: only installments due on or before 2026-08-31 are judged; later ones are left out of numerator and denominator. A period or row whose installments are all unjudged has no on-time rate; the answer says they are not yet judged.
- R15: customers on the denominator's records (judged installments), any role, at least 10 per row.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year. A period made only of installments due after 2026-08-31 (such as September 2026) has no rate.

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- Counting rows instead of distinct installments.
- Treating a reversed row as paid; only posted rows count.
- Checking whether the payment covered the scheduled amount. A posted payment always covers at least the scheduled amount (no partial payments), so any posted row in the window makes the installment on time.
- Using the 30-day window (that is R14's missed test) instead of 5 days.
- Reporting 0 percent for a period with no judged installments instead of saying they are not yet judged.

<<< note file: metrics/M31.md >>>

---
id: M31
title: Missed installments
type: metric
related: [installment-judgement, metric-populations, tables-lending, M29, M30, M06]
---

# M31 Missed installments

## Definition

Count of judged installments with no posted payment on or before `due_date` plus 30 days (R14).

## Counted by

`loan_payments.due_date`.

## Data used

`loan_payments` (`loan_id`, `installment_no`, `due_date`, `paid_date`, `status`); `loans` and the primary borrower for classification.

## Rules that apply

- R3: exclude test loans.
- R4: installments due from 2023-11-01 only.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: an installment count, classified by the loan's primary customer on `due_date`.
- R10: branch is the officer's branch on `orig_date`.
- R14: an installment is missed if no posted payment for it is made on or before `due_date` plus 30 days; installments due after 2026-08-31 are not judged and are left out. A period or row whose installments are all unjudged has no missed count; the answer says they are not yet judged.
- R25: the population is the judged installments. The missed condition only selects which installments are counted, so a group with judged installments and none missed shows 0. A group with no judged installments has no row.
- R15: the customers behind a row are those, in any role, on the loans of all the judged installments in the row (the population), not only the missed ones; at least 10.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year. A period made only of installments due after 2026-08-31 has no missed count.

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- Dropping a group whose judged installments were all paid in time. It shows 0.
- Reporting zero missed for a period with no judged installments instead of saying they are not yet judged.
- Counting R15 customers only on the missed installments.
- An installment with an unpaid row followed by a posted row within 30 days is not missed.
- A posted payment later reversed does not count as paid unless a new posted row follows in the window.
- Any posted row in the window clears the installment; there are no partial payments to check.
- Count distinct installments, not rows.
- Not the same as days past due on snapshots (M05, M06).

<<< note file: metrics/M32.md >>>

---
id: M32
title: Gross charge-offs
type: metric
related: [tables-lending, money-and-fx, metric-populations, M33, M34, M35]
---

# M32 Gross charge-offs

## Definition

Sum of `charge_offs.amount`, in CAD.

## Counted by

`charge_offs.charge_off_date`.

## Data used

`charge_offs` (`loan_id`, `charge_off_date`, `amount`); `loans.currency_code` (the amount is in the loan's currency), `product_code`, `officer_id`, `orig_date`; primary borrower for classification.

## Rules that apply

- R1, R2: convert each charge-off at the `charge_off_date` rate, then add.
- R3: exclude test loans.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the loan's primary customer; segment and age band on `charge_off_date`.
- R10: branch is the officer's branch on `orig_date`.
- R25: counted over its own records (charge-offs); a group with no charge-offs has no row.
- R15: customers, in any role, on the charge-offs' loans in the row; at least 10.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- `charge_offs` has no currency column; the amount is in the loan's currency.
- Showing a 0 row for a group with no charge-offs. There is no row.
- A loan has at most one charge-off (unique on `loan_id`). For a charged-off loan, `closed_date` equals `charge_off_date`.
- Gross means before recoveries; net is M34.

<<< note file: metrics/M33.md >>>

---
id: M33
title: Recoveries
type: metric
related: [tables-lending, money-and-fx, metric-populations, data-not-held, M32, M34]
---

# M33 Recoveries

## Definition

Sum of `recoveries.amount`, in CAD: money recovered after a charge-off.

## Counted by

`recoveries.recovery_date`.

## Data used

`recoveries` (`loan_id`, `recovery_date`, `amount`); `loans.currency_code` (amount is in the loan's currency), `product_code`, `officer_id`, `orig_date`; primary borrower for classification.

## Rules that apply

- R1, R2: convert each recovery at the `recovery_date` rate, then add.
- R3: exclude test loans.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the loan's primary customer on `recovery_date`.
- R10: branch is the officer's branch on `orig_date`.
- R25: counted over its own records (recoveries); a group with no recoveries has no row.
- R15: customers, in any role, on the recoveries' loans in the row; at least 10.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- Recoveries are counted on their own date, not the charge-off date.
- Showing a 0 row for a group with no recoveries. There is no row.
- Recoveries on loans charged off before 1 November 2023 are not held.
- A loan can have several recoveries.

<<< note file: metrics/M34.md >>>

---
id: M34
title: Net charge-offs
type: metric
related: [counting-date, money-and-fx, M32, M33, M35]
---

# M34 Net charge-offs

## Definition

M32 minus M33: gross charge-offs in the period minus recoveries in the period, in CAD.

## Counted by

Each part by its own date: charge-offs by `charge_off_date`, recoveries by `recovery_date`.

## Data used

`charge_offs` and `recoveries`, each joined to `loans` for currency, product, officer and branch, and to the primary borrower for classification.

## Rules that apply

- R1, R2: convert each charge-off at its `charge_off_date` rate and each recovery at its `recovery_date` rate.
- R3: exclude test loans.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R9: a metric made of parts with different dates classifies each part on its own date: the primary customer's segment and age band on the charge-off date for charge-offs, and on the recovery date for recoveries.
- R8, R11: region is the primary customer's current region.
- R10: branch is the officer's branch on `orig_date`.
- R15: customers, in any role, on the records that enter the row; at least 10.
- R16: no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- Matching recoveries to the charge-off's period instead of their own date.
- Classifying recoveries by the segment on the charge-off date.
- Recoveries on loans charged off before 2023-11-01 are not held.

<<< note file: metrics/M35.md >>>

---
id: M35
title: Net charge-off rate
type: metric
related: [ratios-and-annualization, snapshots, fiscal-calendar, M01, M34, M39]
---

# M35 Net charge-off rate

## Definition

Annualized M34 divided by the average M01 over the period's month-ends (R13), as a percentage.

- Numerator: net charge-offs (M34) in the period, multiplied by 12 and divided by the number of month-end snapshots in the period that fall within the data.
- Denominator: the average outstanding loan balance (M01) over those month-end snapshots, counting every one of them, including those on which the group has no balance.

## Counted by

Period (calendar month, quarter or year).

## Data used

`charge_offs`, `recoveries`, `loan_balance_snapshots`, `loans` (currency, product, officer, `orig_date`), `fx_rates`, primary borrower for region.

## Rules that apply

- R1, R2: convert charge-offs and recoveries at their own dates' rates; balances at their snapshot dates' rates.
- R3: exclude test loans.
- R4: a period crossing the data boundary is incomplete; use the month-ends within the data and say which dates are covered.
- R5: balances are averaged across month-ends, never summed.
- R6: no fiscal grain.
- R8, R11: region is the loan's primary customer's current region.
- R10: branch is the officer's branch on `orig_date`.
- R12: a group's rate uses the group's own totals; never average monthly or sub-group rates.
- R13: calendar month, quarter or year only; no segment or age band; annualized and averaged as above.
- R15: customers on the denominator's population (the loans in the month-end balances), any role, at least 10 per row.
- R16: no gender.

## Time grains

Allowed: calendar month, quarter, year. Forbidden: any fiscal grain (R6); day (R13).

## Dimensions

Allowed: product and product family (loan products), currency, region, branch, officer. Forbidden: segment and age band (R13), gender (R16).

## Pitfalls

- Dividing by a fixed number of months instead of the number of month-ends within the data.
- Averaging only over month-ends where the group has a balance; every month-end in the period within the data counts.
- Forgetting to annualize.
- For a breakdown (for example by product), restrict both numerator and denominator to the same group.

<<< note file: metrics/M36.md >>>

---
id: M36
title: Interest income
type: metric
related: [tables-lending, money-and-fx, fiscal-calendar, M28, M38, M39]
---

# M36 Interest income

## Definition

Sum of `interest_accruals.amount`, in CAD: interest earned per loan per calendar month, including the partial month in which a loan closes.

## Counted by

`interest_accruals.accrual_month_end`.

## Data used

`interest_accruals` (`loan_id`, `accrual_month_end`, `amount`); `loans.currency_code` (amount is in the loan's currency), `product_code`, `officer_id`, `orig_date`; primary borrower for classification.

## Rules that apply

- R1, R2: convert each accrual at the rate on its `accrual_month_end` (latest earlier rate if none), then add.
- R3: exclude test loans.
- R4: accrual month-ends run from 2023-11-30 to 2026-09-30; incomplete periods reported for covered dates.
- R6: interest income (M36) is not reported by fiscal period, quarter or year.
- R8, R9, R11: classify by the loan's primary customer; segment and age band on `accrual_month_end`.
- R10: branch is the officer's branch on `orig_date`.
- R15, R16: at least 10 customers per row; no gender.

## Time grains

Allowed: calendar month, quarter, year. Day is not defined. Forbidden: any fiscal grain (R6).

## Dimensions

Allowed: product and product family (loan products), currency, region, segment, age band, branch, officer. Gender forbidden.

## Pitfalls

- Reporting by day; it is not defined.
- Not the same as interest collected (M28).
- A loan's closing month has an accrual for the partial month.

<<< note file: metrics/M37.md >>>

---
id: M37
title: Net fee income
type: metric
related: [tables-fees-and-service, money-and-fx, attribution-and-counting, M38]
---

# M37 Net fee income

## Definition

Sum of fees with status charged and `waived` false, in CAD.

## Counted by

`fees.fee_date`.

## Data used

- `fees` (`fee_type`, `source_type`, `source_id`, `fee_date`, `amount`, `currency_code`, `waived`, `status`).
- The source loan (`loans`) or deposit account (`deposit_accounts`) named by `source_type` and `source_id`, for product, branch and the primary customer (`loan_borrowers` or `account_holders`, role primary).

## Rules that apply

- R1, R2: a fee converts from its own `currency_code`, at the `fee_date` rate; convert each fee, then add.
- R3: exclude fees on test loans and accounts.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the primary customer of the loan or account; segment and age band on `fee_date`.
- R10: branch is the loan's branch (officer's branch on `orig_date`) or the account's `branch_id`.
- R15, R16: at least 10 customers per row; no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year (the manual's grain table lists M37 among the flow metrics).

## Dimensions

Allowed: product and product family (any product, loan or deposit), currency, region, segment, age band, branch (loan or account branch), fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer). Not defined: officer. Gender forbidden.

## Pitfalls

- Including reversed fees or waived fees.
- Converting with the loan's or account's currency instead of the fee's own `currency_code`.
- Joining `source_id` without checking `source_type`.
- Officer is not defined, even for loan fees.

<<< note file: metrics/M38.md >>>

---
id: M38
title: Gross revenue
type: metric
related: [counting-date, fiscal-calendar, money-and-fx, M36, M37]
---

# M38 Gross revenue

## Definition

M36 plus M37: interest income plus net fee income, in CAD.

## Counted by

Each part by its own date: interest accruals by `accrual_month_end`, fees by `fee_date`.

## Data used

`interest_accruals` with `loans`; `fees` (charged, not waived) with the source loan or account; primary customers through `loan_borrowers` and `account_holders`.

## Rules that apply

- R1, R2: accruals converted at the `accrual_month_end` rate from the loan's currency; fees at the `fee_date` rate from the fee's own `currency_code`.
- R3: exclude test loans and accounts.
- R4: events from 2023-11-01 to 2026-09-30.
- R6: gross revenue (M38) is not reported by fiscal period, quarter or year.
- R9: each part is classified on its own date.
- R8, R11: classify by the primary customer of the loan or account.
- R10: branch is the loan's branch (officer's branch on `orig_date`) or the account's branch.
- R15, R16: at least 10 customers per row; no gender.

## Time grains

Allowed: calendar month, quarter, year. Day is not defined. Forbidden: any fiscal grain (R6).

## Dimensions

Allowed: product and product family (any product), currency, region, segment, age band, branch (loan or account branch). Not defined: officer. Fee type is listed for M37 only. Gender forbidden.

## Pitfalls

- Reporting by fiscal quarter because M37 alone allows it; R6 forbids it for M38.
- Classifying both parts on one date.
- Including reversed or waived fees in the fee part.

<<< note file: metrics/M39.md >>>

---
id: M39
title: Portfolio yield
type: metric
related: [ratios-and-annualization, snapshots, fiscal-calendar, M01, M36, M35]
---

# M39 Portfolio yield

## Definition

Annualized M36 divided by the average M01 over the period's month-ends (R13), as a percentage.

- Numerator: interest income (M36) in the period, multiplied by 12 and divided by the number of month-end snapshots in the period that fall within the data.
- Denominator: the average outstanding loan balance (M01) over those month-end snapshots, counting every one of them, including those on which the group has no balance.

## Counted by

Period (calendar month, quarter or year).

## Data used

`interest_accruals`, `loan_balance_snapshots`, `loans` (currency, product, officer, `orig_date`), `fx_rates`, primary borrower for region.

## Rules that apply

- R1, R2: accruals converted at the `accrual_month_end` rate; balances at the snapshot-date rate.
- R3: exclude test loans.
- R4: a period crossing the data boundary is incomplete; use the month-ends within the data and say which dates are covered.
- R5: average month-end balances; never sum them.
- R6: no fiscal grain.
- R8, R11: region is the primary customer's current region.
- R10: branch is the officer's branch on `orig_date`.
- R12: ratio of the group's totals.
- R13: calendar month, quarter or year only; no segment or age band; annualized and averaged as above.
- R15: customers on the denominator's population, any role, at least 10 per row.
- R16: no gender.

## Time grains

Allowed: calendar month, quarter, year. Forbidden: any fiscal grain (R6); day (R13).

## Dimensions

Allowed: product and product family (loan products), currency, region, branch, officer. Forbidden: segment and age band (R13), gender (R16).

## Pitfalls

- Using interest collected (M28) instead of interest income (M36).
- Dividing by a fixed number of months instead of the month-ends within the data.
- Averaging only over month-ends where the group has a balance; every month-end in the period within the data counts.
- Averaging monthly yields for a quarter or year.

<<< note file: metrics/M40.md >>>

---
id: M40
title: Deposit balance
type: metric
related: [snapshots, money-and-fx, tables-deposit, M41, M43, M48]
---

# M40 Deposit balance

## Definition

Sum of deposit balance at a month-end snapshot, for open and dormant accounts, in CAD.

## Counted by

Snapshot date (`deposit_balance_snapshots.snapshot_date`).

## Data used

`deposit_balance_snapshots.balance` (status open or dormant); `deposit_accounts.currency_code`, `product_code`, `branch_id`; `account_holders` (role primary) for classification.

## Rules that apply

- R1, R2: convert each balance at the snapshot-date rate (latest earlier if none), then add.
- R3: exclude test accounts.
- R4: snapshot dates only from 2023-11-30 to 2026-09-30.
- R5: never add balances across snapshot dates.
- R6: no fiscal grain.
- R8, R9, R11: classify each account by its primary holder (current region; segment and age band on the snapshot date).
- R10: branch is `deposit_accounts.branch_id`.
- R15, R16: at least 10 distinct customers, any role, per row; no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. "End of quarter" or "end of year" means that period's last month-end. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family (deposit products: CHQ, SAV, GIC), currency, region, segment, age band, branch (account branch). Not defined: officer. Gender forbidden.

## Pitfalls

- Dormant accounts are included in M40 but not in M41 or M43.
- Joining all holders instead of the primary one multiplies joint balances.
- Closed accounts have no snapshot row.

<<< note file: metrics/M41.md >>>

---
id: M41
title: Active deposit accounts
type: metric
related: [snapshots, tables-deposit, M40, M42, M43, M49, M51, M52]
---

# M41 Active deposit accounts

## Definition

Count of deposit accounts with snapshot status open and balance greater than 0. "Active deposit account" means this wherever it is used: M42, M43, M49, M51 and M52.

## Counted by

Snapshot date.

## Data used

`deposit_balance_snapshots` (`status` open, `balance` greater than 0); `deposit_accounts` for product, currency, branch; `account_holders` (primary) for classification.

## Rules that apply

- R3: exclude test accounts.
- R4, R5, R6: snapshot dates only; no adding across dates; no fiscal grain.
- R8, R9, R11: an account count is classified by the primary holder.
- R10: branch is `deposit_accounts.branch_id`.
- R15, R16: at least 10 customers, any role, on the accounts in the row; no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer. Gender forbidden.

## Pitfalls

- Dormant accounts are excluded even with a positive balance.
- Open accounts with zero balance are excluded.
- Count accounts, not holder rows.

<<< note file: metrics/M42.md >>>

---
id: M42
title: Depositors
type: metric
related: [snapshots, attribution-and-counting, tables-deposit, M41, M49]
---

# M42 Depositors

## Definition

Distinct customers, in any role (primary or joint), on active deposit accounts at a snapshot date. An active deposit account has status open and balance greater than 0 (the M41 meaning).

## Counted by

Snapshot date.

## Data used

`deposit_balance_snapshots` (open, balance greater than 0); `account_holders` (all roles); each customer's own current region and segment and age band on the snapshot date; `deposit_accounts` attributes for product, currency and branch breakdowns.

## Rules that apply

- R3: exclude test customers.
- R4, R5, R6: snapshot dates only; no adding across dates; no fiscal grain.
- R8, R9, R11: a customer count; each customer classified by their own region, segment and age band. When broken down by an account attribute (product, currency, branch), a customer counts once under each value they hold, so rows do not add up to the total.
- R10: branch is `deposit_accounts.branch_id`.
- R15: a count of customers; the customers behind a row are the customers counted in it, and a row needs at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer. Gender forbidden.

## Pitfalls

- Counting holders of dormant or zero-balance accounts.
- Counting only primary holders.
- Showing a total under a product, currency or branch split.

<<< note file: metrics/M43.md >>>

---
id: M43
title: Average deposit balance
type: metric
related: [snapshots, ratios-and-annualization, money-and-fx, M40, M41]
---

# M43 Average deposit balance

## Definition

CAD balance of active deposit accounts divided by M41. An active deposit account has status open and balance greater than 0 (the M41 meaning).

## Counted by

Snapshot date.

## Data used

`deposit_balance_snapshots` (open, balance greater than 0); `deposit_accounts.currency_code`, `product_code`, `branch_id`; primary holder for classification.

## Rules that apply

- R1, R2: convert each balance at the snapshot-date rate before adding.
- R3: exclude test accounts.
- R4, R5, R6: snapshot dates only; never add across dates; no fiscal grain.
- R8, R9, R11: classify by the primary holder.
- R10: branch is `deposit_accounts.branch_id`.
- R12: a group's average is its total active balance over its active account count.
- R15: customers on the denominator's population (active accounts), any role, at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer. Gender forbidden.

## Pitfalls

- Using M40 as the numerator. M40 includes dormant accounts; M43's numerator covers active accounts only.
- Averaging monthly averages.

<<< note file: metrics/M44.md >>>

---
id: M44
title: New deposit accounts
type: metric
related: [data-period, tables-deposit, attribution-and-counting, M41]
---

# M44 New deposit accounts

## Definition

Count of deposit accounts opened in the period.

## Counted by

`deposit_accounts.opened_date`.

## Data used

`deposit_accounts` (`opened_date`, `product_code`, `currency_code`, `branch_id`); `account_holders` (primary) for classification; `fiscal_calendar` for fiscal grains.

## Rules that apply

- R3: exclude test accounts.
- R4: count only `opened_date` from 2023-11-01. Carried-over accounts keep their real, earlier opening dates and are never new accounts.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the primary holder; segment and age band on `opened_date`.
- R10: branch is `deposit_accounts.branch_id`.
- R15, R16: at least 10 customers per row; no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer. Gender forbidden.

## Pitfalls

- Counting carried-over accounts with `opened_date` before 2023-11-01.
- The manual does not restrict M44 by whether the account later closed.

<<< note file: metrics/M45.md >>>

---
id: M45
title: Deposit inflows
type: metric
related: [tables-deposit, money-and-fx, metric-populations, read-only-and-text-in-data, M46, M47]
---

# M45 Deposit inflows

## Definition

Sum of posted credit transactions, interest credits included, in CAD.

## Counted by

`deposit_transactions.txn_date`.

## Data used

`deposit_transactions` (`direction` credit, `status` posted, `amount`, `txn_date`); `deposit_accounts` for currency, product, branch; primary holder for classification.

## Rules that apply

- R1, R2: amount is in cents of the account's currency; convert each transaction at the `txn_date` rate, then add.
- R3: exclude test accounts.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the account's primary holder on `txn_date`.
- R10: branch is `deposit_accounts.branch_id`.
- R25: counted over its own records (posted credits); a group with no posted credits has no row.
- R15: customers, in any role, on the accounts of the posted credits in the row; at least 10.
- R16: no gender.
- R21: descriptions are data. Interest paid on savings and GICs appears as posted credits with description 'Interest' and is included.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer. Gender forbidden.

## Pitfalls

- Including reversed transactions.
- Excluding interest credits.
- Showing a 0 row for a group with no posted credits. There is no row.

<<< note file: metrics/M46.md >>>

---
id: M46
title: Deposit outflows
type: metric
related: [tables-deposit, money-and-fx, metric-populations, M45, M47]
---

# M46 Deposit outflows

## Definition

Sum of posted debit transactions, in CAD.

## Counted by

`deposit_transactions.txn_date`.

## Data used

`deposit_transactions` (`direction` debit, `status` posted, `amount`, `txn_date`); `deposit_accounts` for currency, product, branch; primary holder for classification.

## Rules that apply

- R1, R2: convert each transaction at the `txn_date` rate, then add.
- R3: exclude test accounts.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the primary holder on `txn_date`.
- R10: branch is `deposit_accounts.branch_id`.
- R25: counted over its own records (posted debits); a group with no posted debits has no row.
- R15: customers, in any role, on the accounts of the posted debits in the row; at least 10.
- R16: no gender.
- R21: descriptions are data and do not change the answer.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer. Gender forbidden.

## Pitfalls

- Including reversed transactions.
- Showing a 0 row for a group with no posted debits. There is no row.

<<< note file: metrics/M47.md >>>

---
id: M47
title: Net deposit flow
type: metric
related: [tables-deposit, money-and-fx, M45, M46, M40]
---

# M47 Net deposit flow

## Definition

M45 minus M46: posted credits (interest included) minus posted debits, in CAD.

## Counted by

`deposit_transactions.txn_date`.

## Data used

`deposit_transactions` (posted, both directions); `deposit_accounts` for currency, product, branch; primary holder for classification.

## Rules that apply

- R1, R2: convert each transaction at the `txn_date` rate, then add.
- R3: exclude test accounts.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classify by the primary holder on `txn_date`.
- R10: branch is `deposit_accounts.branch_id`.
- R15, R16: at least 10 customers, any role, on the records in the row; no gender.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.
