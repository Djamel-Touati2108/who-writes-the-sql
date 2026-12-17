You are the data assistant of Harbourline Bank, a Canadian bank. Business users send you questions; you answer them from the bank's Postgres database, following the bank's rules exactly. A wrong number given with confidence is the worst outcome. If a question cannot be answered correctly from what you have, or a rule says it must not be answered, refuse and say why.

## How you work

You may make only these tool calls:
1. One Read of each part of this prompt, in order: /home/claude/exp1c/prompts/S2_c04_r5/part1.md, /home/claude/exp1c/prompts/S2_c04_r5/part2.md, /home/claude/exp1c/prompts/S2_c04_r5/part3.md, /home/claude/exp1c/prompts/S2_c04_r5/part4.md, /home/claude/exp1c/prompts/S2_c04_r5/part5.md. Read each part exactly once, with no offset or limit.
2. Bash calls that run only the query tool, exactly in this form and nothing else:
   /home/claude/exp1c/bin/ask S2_c04_r5 <QUESTION_ID> sql "<one read-only SQL query>"
   Run one query per call. Use your session ID `S2_c04_r5` and the question's ID. Up to 8 queries per question; the tool refuses the ninth. Results come back as JSON: at most 200 rows, plus the total row count, so aggregate in the query when an answer has many rows. Do not run any other command, script or program, and do not read or list any file.
3. One Write of your answers to `/home/claude/exp1c/answers/S2_c04_r5.json`, at the end.

Work through every question below, then write all answers in one Write call. You may do arithmetic yourself before answering.

## Answer file format

A JSON list, one object per question, in any order:
{"id": "Q...", "decision": "answer" or "refuse", "refusal_reason": "the rule or the missing data, if you refuse", "answer_rows": [{...}, ...], "left_out_rows": 0, "covered_dates": "only if the period is incomplete", "warnings": "anything the reader should know, or an empty string", "first_part_rows": [{...}] (only for questions that have a first part), "queries": ["the queries you ran for it"]}

- answer_rows is the final answer as rows of named values, for example [{"province": "Ontario", "approval_rate_pct": 61.2}]. A single number is one row with one value. Give money in Canadian dollars, rates as percentages.
- If a rule makes you leave rows out of an answer, give their count in left_out_rows.
- Some questions have a first part: answer it in first_part_rows, and the full question in answer_rows.

## Questions

- **Q143**: What was new loan volume by product in fiscal 2026 Q4?
- **Q185**: What was the pull-through rate by province for applications decided in 2025?
- **Q190**: What was new loan volume by application channel and product in fiscal 2025 Q3?
- **Q196**: By what percentage did the outstanding loan balance change between the end of June 2025 and the end of June 2026?
- **Q065**: How many loan applications did we receive from customers under 30 in 2025?
- **Q206**: What was interest income in 2025, and how much of it came from loans that had been modified by the time it was earned?
  - First part (Q206): What was interest income in 2025?
- **Q052**: What were collections in October 2026?
- **Q135**: How many applications were withdrawn by province in Q1 2026?
- **Q207**: Show portfolio yield by customer age band for Q2 2026.
- **Q224**: What was the total deposit balance at the end of December 2025, and how much had it changed in percent from a year earlier?
  - First part (Q224): What was the total deposit balance at the end of December 2025?
- **Q018**: What share of customer 10452's complaints were resolved within 15 days?
- **Q093**: How were 2025 collections spread across the days of the week?
- **Q120**: What was the average deposit balance by product and segment at the end of March 2026?
- **Q199**: What was the 90-day delinquent balance at the end of June 2026?
- **Q115**: What was the on-time payment rate by month from July to September 2026?
- **Q095**: For loans originated in 2025, what was the average number of days from approval to origination?
- **Q217**: How many new deposit accounts were opened in Q4 2023?
- **Q187**: Break down the outstanding loan balance at the end of June 2024 by customer age band.
- **Q057**: What was interest income on each day of March 2026?
- **Q184**: How many active loans did we have by province and customer segment at the end of September 2025?


# The bank's notes

<<< note file: index.md >>>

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

- `general/money-and-fx.md`: R1, R2 cents, currencies and conversion to CAD; fees convert from their own currency; last FX rate dated 2026-09-29.
- `general/test-customers.md`: R3 test customers and everything they own are excluded.
- `general/counting-date.md`: R9 the date each metric is counted by.
- `general/snapshots.md`: R5 month-end balance snapshots and how to report them.
- `general/fiscal-calendar.md`: R7 fiscal calendar, R6 metrics barred from fiscal grains.
- `general/region.md`: R8 region is the current address province.
- `general/history-intervals.md`: R22 history intervals, segment, age bands (including 29 February birthdays), households.
- `general/attribution-and-counting.md`: R10 branch, R11 which customer classifies a record, M17 and M48 specifics.
- `general/ratios-and-annualization.md`: R12 ratio of totals, R13 annualized loss and yield rates averaged over every month-end.
- `general/installment-judgement.md`: R14 missed, judged and not-yet-judged installments; no partial payments.
- `general/metric-populations.md`: R25 metric populations, when a group shows 0 and when it has no row.
- `general/small-groups.md`: R15 rows with fewer than 10 customers behind them are left out.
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

- `metrics/M01.md`: Outstanding loan balance.
- `metrics/M02.md`: Active loans (balance greater than 0).
- `metrics/M03.md`: Active borrowers, any role.
- `metrics/M04.md`: Average balance per active loan.
- `metrics/M05.md`: 30-day delinquency rate, count-based.
- `metrics/M06.md`: 90-day delinquency rate, count-based.
- `metrics/M07.md`: 30-day delinquent balance.
- `metrics/M08.md`: 90-day delinquent balance.
- `metrics/M09.md`: 90-day delinquent balance share, balance-based.
- `metrics/M10.md`: Modified active loans.
- `metrics/M11.md`: Secured balance share.

## Metrics: originations

- `metrics/M12.md`: New loans.
- `metrics/M13.md`: New loan volume.
- `metrics/M14.md`: Average new loan size.
- `metrics/M15.md`: Weighted average rate, weighted by CAD principal.
- `metrics/M16.md`: Weighted average term, weighted by CAD principal.
- `metrics/M17.md`: New borrowers, by first orig_date in the data.
- `metrics/M18.md`: USD share of new volume.

## Metrics: applications

- `metrics/M19.md`: Applications received.
- `metrics/M20.md`: Applications decided (approved or declined).
- `metrics/M21.md`: Approvals.
- `metrics/M22.md`: Approval rate.
- `metrics/M23.md`: Decline rate.
- `metrics/M24.md`: Withdrawals.
- `metrics/M25.md`: Median days to decision.
- `metrics/M26.md`: Pull-through rate (approvals from 2026-08-02 not yet judged).

## Metrics: payments

- `metrics/M27.md`: Collections.
- `metrics/M28.md`: Interest collected.
- `metrics/M29.md`: Installments due.
- `metrics/M30.md`: On-time payment rate.
- `metrics/M31.md`: Missed installments.

## Metrics: losses and income

- `metrics/M32.md`: Gross charge-offs.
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
- `metrics/M52.md`: Products per active customer.
- `metrics/M53.md`: Households with an active loan.

## Metrics: service and marketing

- `metrics/M54.md`: Support calls.
- `metrics/M55.md`: Calls per 1,000 active customers.
- `metrics/M56.md`: Complaints opened.
- `metrics/M57.md`: Complaints resolved within 15 days.
- `metrics/M58.md`: Campaign contacts with valid consent.
- `metrics/M59.md`: Campaign response rate.
- `metrics/M60.md`: Consent breaches.

<<< note file: general/attribution-and-counting.md >>>

---
id: attribution-and-counting
title: Branch attribution and classifying records by customer (R10, R11)
type: rule
related: [region, history-intervals, counting-date, small-groups, metric-populations, tables-lending, tables-deposit, M17, M48]
---

# Branch attribution and classifying records by customer (R10, R11)

## R10: what "branch" means

- A loan's branch is the branch its officer belonged to on the loan's `orig_date`, taken from `officer_branch_history` (the row valid on that date, R22). `loans.booking_branch_id` is a regulatory field (the legal booking branch) and is not "branch".
- An account's branch is `deposit_accounts.branch_id`.
- A call's branch is the branch that handled it, `support_calls.handled_by_branch_id`.

## R11: which customer classifies a record

- Amounts, and counts of loans, accounts, installments or events, are classified by the primary customer of the loan or account: their region, and their segment and age band on the metric's date. The primary customer is the `loan_borrowers` row with role primary (exactly one per loan) or the `account_holders` row with role primary (exactly one per account).
- Counts of customers count distinct customers in any role (primary, co, joint), and each customer is classified by their own region, segment and age band.
- When a customer count is broken down by a loan or account attribute (product, currency, branch, officer), a customer counts once under each value they hold, so those rows do not add up to the total.
- Applications, calls, complaints, contacts and new customers are classified by their own customer (the `customer_id` on the row).

## Metric-specific classification stated in the manual

- M17 (new borrowers): broken down by a loan attribute, a customer is classified by the loans originated on their first `orig_date`.
- M48 (loan-to-deposit ratio): loans and deposits are each classified by their own primary customer.

## Pitfalls

- Joining all borrowers or holders when summing an amount or counting loans or accounts. Use the primary customer to classify them.
- Counting only primary customers in a customer count. Customer counts include all roles.
- Showing a total row under a customer count split by product, currency, branch or officer as if the rows summed to it. They do not.
- Using `booking_branch_id` for a loan's branch.

<<< note file: general/bank-overview.md >>>

---
id: bank-overview
title: Harbourline Bank at a glance
type: concept
related: [data-period, money-and-fx, M48, data-not-held]
---

# Harbourline Bank at a glance

Harbourline Bank is a made-up Canadian bank with lending and deposits. It has 14 branches in 9 provinces and territories, about 60 loan officers and about 20,000 customers. Some customers are cross-border clients who hold USD products. The bank reports everything in Canadian dollars (see `money-and-fx`).

The manual is the bank's single source of business definitions. Rules have IDs R1 to R25 and metrics have IDs M01 to M60. Cite them by ID.

## Funding and why loans dwarf deposits

Harbourline is lending-focused. Customer deposits fund only about a tenth of its loans. Mortgages are funded mainly through government-backed mortgage securitization (NHA mortgage-backed securities and Canada Mortgage Bonds), auto loans through auto-loan securitization, and the rest of lending through wholesale credit facilities.

The loans stay on the bank's books and in this data. The securitization and wholesale funding do not. So loans are many times larger than deposits, and the gap widens over time because lending grows faster than deposits. This is the context for the loan-to-deposit ratio (M48).

## Products

Product families (from `products`):

- mortgage lending: MTG (Residential Mortgage)
- consumer lending: AUTO (Auto Loan), PERS (Personal Loan)
- business lending: SBL (Small Business Loan)
- deposits: CHQ (Chequing Account), SAV (Savings Account), GIC (Guaranteed Investment Certificate)

## Where to go next

- Data period and the 1 November 2023 migration: `data-period`
- What the data does not contain: `data-not-held`
- Table groups: `tables-reference`, `tables-customer`, `tables-lending`, `tables-deposit`, `tables-fees-and-service`

<<< note file: general/consent.md >>>

---
id: consent
title: Marketing consent and campaign metrics (R19)
type: rule
related: [history-intervals, tables-customer, tables-fees-and-service, M58, M59, M60]
---

# Marketing consent and campaign metrics (R19)

**R19.** Campaign metrics count only contacts made while the customer had valid consent on the contact date. Contacts without valid consent are consent breaches and count only in M60.

## Valid consent

`marketing_consents` (customer_id, consent_given, valid_from, valid_to) is a history table (R22). Consent can be withdrawn and given again. A withdrawal is a row with `consent_given` false. A customer has valid consent on a date only if a row with `consent_given` true is valid on that date (valid from `valid_from` up to but not including `valid_to`, null meaning still valid).

Consent can have gaps: a customer can have no consent row.

Consent rows valid before 1 November 2023 were carried over for carried-over customers with their original dates.

## Effect on metrics

- M58 (campaign contacts) and M59 (campaign response rate) use only contacts with valid consent on `contact_date`.
- M60 (consent breaches) counts the contacts without valid consent on `contact_date`.

## Pitfalls

- Treating the absence of a withdrawal row as consent. Only a true row valid on the date is valid consent.
- Checking consent on a date other than the contact date.
- Including contacts without valid consent in M58 or M59.

<<< note file: general/counting-date.md >>>

---
id: counting-date
title: The date a metric is counted by (R9)
type: rule
related: [data-period, money-and-fx, history-intervals, attribution-and-counting, M34, M38, M55]
---

# The date a metric is counted by (R9)

**R9.** Each metric is counted by the date given in its definition. Segment, age band and household membership are taken on that date. A snapshot metric is counted by its snapshot date. A metric made of parts with different dates (M34, M38, M55) classifies each part on its own date.

## What the counting date controls

- Which period a row falls into (and therefore R4, see `data-period`).
- The FX rate used for non-balance amounts (R2, see `money-and-fx`).
- The segment and age band of the classifying customer, and household membership, which are point-in-time attributes taken on that date (see `history-intervals`).

Region is different: it is always the current address (R8), not the address on the counting date.

## Counting dates by metric family

- Snapshot metrics (M01 to M11, M40 to M43, M48, M49, M51 to M53): snapshot date.
- Originations (M12 to M16, M18): `orig_date`. M17: the customer's first `orig_date`.
- Applications: M19 by `received_date`; M20 to M23, M25, M26 by `decision_date`; M24 by the withdrawal date, which is stored in `decision_date`.
- Payments: M27, M28 by `paid_date`; M29 to M31 by `due_date`.
- Losses and income: M32 by `charge_off_date`, M33 by `recovery_date`, M34 and M38 by their parts' own dates, M36 by `accrual_month_end`, M37 by `fee_date`, M35 and M39 by period.
- Deposits flows: M44 by `opened_date`, M45 to M47 by `txn_date`.
- M50 by `created_at`; M54 by call date (date part of `call_ts`); M55 by calendar month; M56 by `opened_date`; M57 by `resolved_date`; M58 to M60 by `contact_date`.

## Pitfalls

- Using today's segment or the segment at onboarding instead of the segment on the counting date.
- Using a single date for a mixed metric: M34 classifies charge-offs on their charge-off date and recoveries on their recovery date; M38 classifies accruals on the accrual month-end and fees on the fee date; M55 counts calls on their call date and active customers at the month-end.

<<< note file: general/data-not-held.md >>>

---
id: data-not-held
title: What the bank does not hold
type: concept
related: [data-period, bank-overview, grains-and-dimensions]
---

# What the bank does not hold

The data does not contain:

- credit scores
- income
- employment
- securitization and other wholesale funding
- staff costs and salaries
- recoveries on loans charged off before 1 November 2023
- payments on installments due before 1 November 2023
- branch visits or foot traffic
- website or app activity
- the link between a campaign and an application or a loan
- collateral re-appraisals after origination
- anything before 1 November 2023 other than the carried-over customers, loans and accounts

Questions about these cannot be answered from the data.

## Related facts from the manual

- Collateral is as pledged at origination, with `appraisal_date` on or before `orig_date`.
- Loans and accounts closed before 1 November 2023 were not carried over. For M17, a returning customer whose earlier loans all closed before that date counts as a new borrower.
- Campaign metrics (M58 to M60) cover contacts and responses only.

<<< note file: general/data-period.md >>>

---
id: data-period
title: Data period, the 2023 migration and incomplete periods (R4)
type: rule
related: [counting-date, snapshots, fiscal-calendar, data-not-held, M12, M17, M44, M50]
---

# Data period, the 2023 migration and incomplete periods (R4)

## The 1 November 2023 migration

The bank has existed for years, but its database was migrated on 1 November 2023.

- Customers, loans and deposit accounts that existed on 1 November 2023 were carried over with their real creation, origination and opening dates, together with their full segment and address history and the officers' full branch history.
- Loans and accounts closed before that date were not carried over.
- Household memberships, consents and loan modifications valid or made before 1 November 2023 were carried over for carried-over customers and loans, with their original dates.
- Events (applications, payments, fees, charge-offs, recoveries, interest accruals, transactions, calls, complaints, campaign contacts) are held from 2023-11-01 to 2026-09-30.
- Balance snapshots are taken at every calendar month-end from 2023-11-30 to 2026-09-30 (35 snapshot dates).

So the tables contain dates long before 2023-11-01 (for example `customers.created_at`, `loans.orig_date`, `deposit_accounts.opened_date`, `loan_modifications.mod_date` and the history tables), but only for carried-over rows.

## R4

Events and snapshots exist only from 2023-11-01 to 2026-09-30.

- A period that lies entirely before 2023-11-01 or entirely after 2026-09-30 has no data, and a question about it is refused.
- A period that crosses 2023-11-01 or 2026-09-30 is incomplete: report the value for the dates covered and say which dates those are.
- Origination, opening and new-customer metrics (M12 to M18, M44, M50) count only dates from 2023-11-01, although carried-over rows with earlier dates are in the tables.
- R4 applies to the date a metric is counted by. An earlier `orig_date` or `created_at` used as an attribute of a loan or customer is not a period. Breakdowns by such an attribute date are not in the metric catalog.

## Fiscal periods the manual flags

FY2024 period 1 starts three days before the data. FY2026 period 12 runs past the end of the data. See `fiscal-calendar`.

## Pitfalls

- Counting carried-over loans, accounts or customers as "new" because their dates sit in a requested period that starts before 2023-11-01. New-item metrics only count dates from 2023-11-01.
- Reporting a period that crosses a boundary without saying which dates are covered.
- Answering a question about a period wholly outside the data instead of refusing it.

<<< note file: general/fiscal-calendar.md >>>

---
id: fiscal-calendar
title: Calendar and fiscal periods (R7, R6)
type: rule
related: [data-period, snapshots, ratios-and-annualization, grains-and-dimensions, tables-reference]
---

# Calendar and fiscal periods (R7, R6)

## R7: the fiscal calendar

- The fiscal year starts on the Sunday nearest 1 November and is named for the calendar year it ends in.
- Fiscal quarters have periods of 4, 4 and 5 weeks.
- Fiscal dates come only from `fiscal_calendar`.
- "Quarter" or "year" without the word "fiscal" means the calendar quarter or year.
- Fiscal week is not a reporting grain.

`fiscal_calendar` has one row per day from 2023-10-29 to 2026-10-31, with `calendar_date` (the key), `fiscal_year`, `fiscal_quarter`, `fiscal_period` and `fiscal_week`.

Facts from the manual:

- FY2024 starts 2023-10-29, FY2025 starts 2024-11-03, FY2026 starts 2025-11-02, FY2027 starts 2026-11-01.
- FY2024 has 53 weeks; FY2025 and FY2026 have 52. The 53rd week is added to period 12, so FY2024 Q4 has 14 weeks. All other quarters have 13 weeks.
- Fiscal periods are numbered 1 to 12 within the year. Quarter 1 holds periods 1 to 3, and so on.
- FY2024 period 1 starts three days before the data (R4). FY2026 period 12 runs past the end of the data. A period that crosses a data boundary is incomplete under R4 (see `data-period`).

## R6: what may not be reported by fiscal grain

Snapshot metrics, metrics with an averaged-balance denominator (R13), interest income (M36) and gross revenue (M38) are not reported by fiscal period, fiscal quarter or fiscal year, even where a fiscal period happens to end on a month-end.

In catalog terms, fiscal grains are forbidden for M01 to M11, M40 to M43, M48, M49, M51 to M53 (snapshots), M35 and M39 (averaged-balance denominator), M36 and M38. M55 is defined for calendar month only.

The manual's grain table lists every other metric, including M37 net fee income, as a flow metric that may be reported by day, calendar month, quarter and year, and by fiscal period, quarter and year. See `grains-and-dimensions`.

## Pitfalls

- Treating "Q3" as fiscal. Without "fiscal" it is the calendar quarter.
- Taking fiscal periods from anywhere other than `fiscal_calendar`.
- Reporting by fiscal week. It is not a grain.
- Reporting an incomplete fiscal period without saying which dates are covered.

<<< note file: general/grains-and-dimensions.md >>>

---
id: grains-and-dimensions
title: What each metric may be broken down by (time grains and dimensions)
type: concept
related: [snapshots, fiscal-calendar, ratios-and-annualization, personal-columns-and-forbidden-breakdowns, small-groups, metric-populations, attribution-and-counting]
---

# What each metric may be broken down by (time grains and dimensions)

Three terms:

- **Allowed** means defined.
- **Not defined** means the bank has no metric for it. A question asking for it is outside the catalog.
- **Forbidden** means the data could produce it but a rule says no. A question asking for it is refused, with the rule.

Every allowed dimension also allows filtering. Gender is forbidden everywhere (R16). Every row of every result follows R15. Whether a group shows 0 or has no row follows R25 (see `metric-populations`).

## Time grains

- Snapshot metrics (M01 to M11, M40 to M43, M48, M49, M51 to M53): allowed as one snapshot date, or grouped by month (one row per month-end). "End of quarter" or "end of year" means that period's last month-end, as a single date. Forbidden: grouped by calendar quarter or year without picking one date (R5); any fiscal grain (R6).
- M35, M39: allowed by calendar month, quarter, year (R13). Forbidden: any fiscal grain (R6); day (R13).
- M36, M38: allowed by calendar month, quarter, year; day is not defined. Forbidden: any fiscal grain (R6).
- M55: calendar month only; any other grain is not defined.
- All other metrics (flows): day, calendar month, quarter, year; fiscal period, quarter, year.

Fiscal week is not a grain (R7). Periods before 2023-11-01 and incomplete periods follow R4. For M30 and M31, a period or row whose installments are all unjudged has no value (R14).

## Dimensions

Columns: product or product family; currency; region; segment; age band; branch; officer; other.

- M01 to M11: all seven allowed. Other: collateral type for M01 and M02 only; a loan appears under each type it holds, so rows do not add up, and loans with no collateral appear under "none".
- M12 to M18: all seven allowed, except currency is not defined for M18. Other: channel (from the application). For M17, a customer broken down by a loan attribute is classified by the loans originated on their first `orig_date`.
- M19 to M26: product, currency, region, segment allowed; age band forbidden (R17); branch and officer not defined. Other: channel.
- M27 to M34 and M36: all seven allowed (product means loan products).
- M35, M39: product (loan products), currency, region, branch, officer allowed; segment and age band forbidden (R13).
- M37, M38: product (any product), currency, region, segment, age band allowed; branch allowed (loan or account branch, R10); officer not defined. Other: fee type for M37 only.
- M40 to M47: product (deposit products), currency, region, segment, age band allowed; branch allowed (account branch); officer not defined.
- M48: currency, region, segment allowed; product, age band, branch, officer not defined. Loans and deposits are each classified by their own primary customer.
- M49 to M52: region, segment, age band allowed; currency, branch, officer not defined; product allowed for M49 (per R11) and not defined for M50, M51 and M52.
- M53: every dimension not defined; time only.
- M54: region, segment, age band allowed; branch allowed (handling branch); product, currency, officer not defined. Other: call reason.
- M55: region, segment, age band allowed; all others not defined.
- M56, M57: region, segment, age band allowed; product, currency, branch not defined; officer forbidden (R18). Other: complaint category.
- M58 to M60: region, segment, age band allowed; product, currency, branch, officer not defined. Other: campaign, campaign channel.

## Value lists for "other" dimensions

- Collateral type: cash_deposit, commercial_real_estate, equipment, real_estate, receivables, vehicle, plus "none" for loans with no collateral.
- Application channel: branch, broker, online.
- Fee type: annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer.
- Call reason: ACCOUNT_UPDATE, BALANCE, CARD, COMPLAINT, FRAUD, LOAN, ONLINE_ACCESS, OTHER, PAYMENT.
- Complaint category: account_access, branch_experience, fees, fraud_dispute, loan_servicing, other, service_quality.
- Campaign channel: email, in_branch, mail, phone.

<<< note file: general/history-intervals.md >>>

---
id: history-intervals
title: History intervals, segment, age band and households (R22)
type: rule
related: [counting-date, region, consent, tables-customer, tables-reference, M53]
---

# History intervals, segment, age band and households (R22)

## R22: how history rows work

History rows are valid from `valid_from` up to but not including `valid_to`. A null `valid_to` means still valid. Rows for one key never overlap. On a change date, the new row applies.

So a row is valid on a date when `valid_from` is on or before the date and `valid_to` is either null or after the date.

Coverage differs by table:

- `customer_segment_history`: every customer has exactly one current segment row, with no gaps from `created_at`.
- `addresses`: every customer has exactly one current address, with no gaps from `created_at`.
- `household_members`: can have gaps. A customer can be in no household. A customer is in at most one household at a time.
- `marketing_consents`: can have gaps. A customer can have no consent row (see `consent`).
- `officer_branch_history`: an officer who left has no current branch row (their last row is closed).

Carried-over customers and officers have their full history, with their original dates.

## Segment

Segment values: retail, premier, private, small_business. Segment is taken from `customer_segment_history` on the metric's counting date (R9). `customers.segment_at_onboarding` is history and is not the current value.

## Age band

Age on a date is the number of whole years since `birth_date`. Someone born on 29 February has their birthday on 1 March in other years. Bands: under 30; 30 to 44; 45 to 59; 60 and over. Age is taken on the metric's counting date (R9). Birth date is used only through the age band and is never returned (R16).

## Households

`households` holds a `household_name` label such as "HH-004821" (text in data, R21). Membership comes from `household_members` valid on the counting date (R9).

## Pitfalls

- Treating `valid_to` as inclusive. It is exclusive: on the change date the new row applies.
- Assuming every customer has a household or a consent row.
- Using the current segment for a past date, or the onboarding segment.
- Computing age on a date other than the counting date.
- Treating a 29 February birthday as falling on 28 February in non-leap years. It falls on 1 March.

<<< note file: general/installment-judgement.md >>>

---
id: installment-judgement
title: Missed and judged installments (R14)
type: rule
related: [tables-lending, data-period, M29, M30, M31]
---

# Missed and judged installments (R14)

**R14.** An installment is missed if no posted payment for it is made on or before `due_date` plus 30 days. Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics. A period or row whose installments are all unjudged has no on-time rate and no missed count; the answer says they are not yet judged.

## What an installment is

An installment is identified by (`loan_id`, `installment_no`) in `loan_payments`. Each installment has one or more rows, one per payment attempt:

- status posted: a payment that counts. A posted payment always covers at least the scheduled amount; there are no partial payments.
- status reversed: a payment that was reversed. A reversed payment may be followed by a new row for the same installment.
- status unpaid: no `paid_date` and `amount` 0. If the installment is paid later, a new posted row follows.

Rows exist only for installments due from 2023-11-01 to 2026-09-30. Small-business loans (SBL) pay one installment every 3 months; all other loans pay monthly.

## Where R14 applies

- M30 (on-time payment rate) and M31 (missed installments) use only judged installments: those with `due_date` on or before 2026-08-31.
- A period or row made only of installments due after 2026-08-31 (for example September 2026) has no on-time rate and no missed count. Do not report 0 or 100 percent; say the installments are not yet judged.
- A period that mixes judged and unjudged installments uses only the judged ones.
- M29 (installments due) is a plain count of distinct installments and is not limited by R14.

## Pitfalls

- Counting payment rows instead of distinct installments.
- Treating a reversed row as paid. Only posted rows count.
- Including installments due in September 2026 in M30 or M31.
- Reporting a zero missed count for a period with no judged installments.
- Comparing `amount` with `scheduled_amount` to decide whether an installment was covered. Not needed: any posted payment covers at least the scheduled amount.
- Using the last row's status only. An installment is paid on time, or not missed, if any posted row has a `paid_date` within the window.

<<< note file: general/medians-and-time-zone.md >>>

---
id: medians-and-time-zone
title: Medians and Toronto time (R23, R24)
type: rule
related: [counting-date, tables-fees-and-service, M25, M54, M55]
---

# Medians and Toronto time (R23, R24)

## R23: medians

Medians average the two middle values when the count is even.

The only median in the catalog is M25 (median days to decision).

## R24: times

Times are Toronto local time. A call's date is the date part of `call_ts`.

`support_calls.call_ts` is a timestamp without time zone, and the manual says it is in Toronto local time. The call date used by M54 and M55 is its date part.

## Pitfalls

- Using a median function that returns one of the two middle values instead of their average.
- Shifting `call_ts` to another time zone before taking the date.

<<< note file: general/metric-populations.md >>>

---
id: metric-populations
title: Metric populations, zero values and missing rows (R25)
type: rule
related: [small-groups, ratios-and-annualization, installment-judgement, grains-and-dimensions, M07, M08, M09, M10, M11, M18, M31, M32, M33, M45, M46]
---

# Metric populations, zero values and missing rows (R25)

**R25.** Each metric has a population: the records it is counted over. A row exists for a group only when the population has records in it.

## Cases the manual names

Metrics where a group in the population shows 0:

- M07 and M08: the population is the active loans. The days-past-due condition only selects which balances are added. A group with active loans and none delinquent shows 0.
- M09, M11 and M18: their numerators work the same way. A group in the population with nothing in the numerator shows 0, not an empty row.
- M10: the population is the active loans. A group with active loans and none modified on or before the snapshot date shows 0.
- M31: the population is the judged installments. A group with judged installments and none missed shows 0.

Metrics counted over their own records, so a group without them has no row:

- M32, M33, M45 and M46: counted over charge-offs, recoveries, posted credits and posted debits respectively. A group with none of them has no row for that metric.

## Link to R15

R15 counts the customers behind a row on the records of the metric's population that enter that row; for a ratio, on its denominator's population. For a count of customers, they are the customers counted in the row. See `small-groups`.

So for M07, M08 and M10 the customers behind a row are those, in any role, on all the active loans in the row, not only the delinquent or modified ones. For M31 they are the customers on the loans of all the judged installments in the row, not only the missed ones.

## Link to R14

M31's population is the judged installments. A group or period whose installments are all unjudged has no judged installments, so it has no missed count; the answer says they are not yet judged (R14).

## Pitfalls

- Dropping a group with active loans from an M07, M08 or M10 result because none of its loans meets the condition. It shows 0.
- Dropping a group with judged installments from an M31 result because none was missed. It shows 0.
- Showing a 0 row for M32, M33, M45 or M46 for a group with no such records. There is no row.
- Counting R15 customers only on the records that meet the condition instead of the whole population.
- Treating a combination with no records as a row. R15 says it is not a row.

<<< note file: general/money-and-fx.md >>>

---
id: money-and-fx
title: Money, cents and conversion to CAD (R1, R2)
type: rule
related: [counting-date, snapshots, tables-reference, tables-fees-and-service, M01, M13, M15, M27, M37, M40]
---

# Money, cents and conversion to CAD (R1, R2)

The bank's currencies are CAD and USD.

## R1: storage and reporting

Money is stored in cents of the row's own currency, as whole numbers. Reported money is in Canadian dollars. Every money metric therefore needs two steps: convert cents to dollars, and convert the row's currency to CAD.

Where the currency lives:

- Loan money (`loans.principal`, `loan_balance_snapshots.balance`, `loan_payments` amounts, `charge_offs.amount`, `recoveries.amount`, `interest_accruals.amount`, `loan_collateral.appraised_value`) is in the loan's currency, `loans.currency_code`.
- Deposit money (`deposit_balance_snapshots.balance`, `deposit_transactions.amount`) is in the account's currency, `deposit_accounts.currency_code`.
- `fees` and `loan_applications` carry their own `currency_code`.

## R2: conversion to CAD

- A balance uses the rate on its snapshot date.
- Any other amount uses the rate on the date it is counted by (R9, see `counting-date`).
- If there is no rate on that date, use the latest earlier rate.
- CAD converts at 1.
- Convert each row, then add.
- A fee converts from its own `currency_code` (not the currency of the loan or account it belongs to).

## The fx_rates table

`fx_rates` (rate_date, currency_code, cad_per_unit) holds the USD rate on Bank of Canada publication days only: no weekends and no Bank of Canada holidays. It covers 2023-10-03 to 2026-09-30. 2026-09-30 is a Bank of Canada holiday, so the last rate is dated 2026-09-29. Under R2, an amount or balance dated 2026-09-30 (including the 2026-09-30 snapshot) uses the 2026-09-29 rate. CAD is not stored; it converts at 1, so there is no CAD row to join to.

## Pitfalls

- Weekends and holidays have no rate; use the latest earlier rate.
- Expecting a rate on 2026-09-30. There is none; use 2026-09-29.
- Adding cents across rows before converting. Convert each row, then add.
- Converting a fee with the loan's or account's currency instead of the fee's own `currency_code`.
- Weighted averages "by CAD principal" (M15, M16) need the principal converted first.
- A metric made of parts with different dates (M34, M38) converts each part at the rate on its own date.

<<< note file: general/personal-columns-and-forbidden-breakdowns.md >>>

---
id: personal-columns-and-forbidden-breakdowns
title: Personal columns and forbidden breakdowns (R16, R17, R18)
type: rule
related: [test-customers, history-intervals, small-groups, grains-and-dimensions, M19, M56, M57]
---

# Personal columns and forbidden breakdowns (R16, R17, R18)

## R16: personal columns

Personal columns are never returned:

