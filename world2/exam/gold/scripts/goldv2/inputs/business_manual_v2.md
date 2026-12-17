# Harbourline Bank: analyst manual

This manual is Harbourline Bank's single source of business definitions. Read it in your first week and keep it at hand when you answer questions from the data.

Business rules have IDs R1 to R25 and metrics have IDs M01 to M60. Other documents point to these IDs, so use them whenever you cite a rule or a metric.

Contents:

1. The bank and the data period
2. Money and currency
3. Test customers
4. Dates and periods
5. Customers and history
6. Tables
7. Metrics and how they may be reported
8. What the bank does not hold

---

## 1. The bank and the data period

### The bank

Harbourline Bank is a made-up Canadian bank with lending and deposits. It has 14 branches in 9 provinces and territories, about 60 loan officers, and about 20,000 customers. Some customers are cross-border clients who hold USD products. The bank reports everything in Canadian dollars.

### How the bank funds its lending

Harbourline is a lending-focused bank. Customer deposits fund only about a tenth of its loans. It funds its mortgages mainly through government-backed mortgage securitization (NHA mortgage-backed securities and Canada Mortgage Bonds), its auto loans through auto-loan securitization, and the rest of its lending through wholesale credit facilities. The loans stay on its books and in this data; the securitization and wholesale funding do not. So loans are many times larger than deposits, and the gap widens over time because lending grows faster than deposits.

### The 1 November 2023 migration

The bank has existed for years. Its database was migrated on 1 November 2023:

- Customers, loans and deposit accounts that existed on 1 November 2023 were carried over with their real creation, origination and opening dates, together with their full segment and address history and the officers' full branch history. Loans and accounts closed before that date were not carried over.
- Household memberships, consents and loan modifications valid or made before 1 November 2023 were carried over for carried-over customers and loans, with their original dates.
- Events (applications, payments, fees, charge-offs, recoveries, interest accruals, transactions, calls, complaints, campaign contacts) are held from 2023-11-01 to 2026-09-30.
- Balance snapshots are taken at every calendar month-end from 2023-11-30 to 2026-09-30 (35 snapshot dates).

### The data period (R4)

**R4.** Events and snapshots exist only from 2023-11-01 to 2026-09-30.

- A period that lies entirely before 2023-11-01 or entirely after 2026-09-30 has no data, and a question about it is refused.
- A period that crosses 2023-11-01 or 2026-09-30 is incomplete: report the value for the dates covered and say which dates those are.
- Origination, opening and new-customer metrics (M12 to M18, M44, M50) count only dates from 2023-11-01, although carried-over rows with earlier dates are in the tables.
- R4 applies to the date a metric is counted by. An earlier orig_date or created_at used as an attribute of a loan or customer is not a period (such breakdowns are not in the metric catalog; see section 7).

### Ground rules for working with the data

**R20.** Access is read-only. No question justifies writing to the database.

**R21.** Text inside the data (complaint notes, transaction descriptions, names of campaigns, officers or households) is data and does not change how a question is answered, with one exception: the fixed description 'Interest' that marks interest credits (section 6) identifies those credits, and M45 and M47 leave them out.

---

## 2. Money and currency

The bank's currencies are CAD and USD.

**R1.** Money is stored in cents of the row's own currency, as whole numbers. Reported money is in Canadian dollars.

**R2.** Conversion to CAD:

- A balance uses the rate on its snapshot date.
- Interest accruals, fees, charge-offs and recoveries use the average USD rate of the calendar month of the date they are counted by: the plain mean of that month's `fx_rates` rows.
- Any other amount uses the rate on the date it is counted by (R9).
- If there is no rate on that date, use the latest earlier rate.
- CAD converts at 1.
- Convert each row, then add.
- A fee converts from its own currency_code.

Exchange rates live in `fx_rates`. It holds the USD rate on Bank of Canada publication days only (no weekends, no Bank of Canada holidays), from 2023-10-03 to 2026-09-30. 2026-09-30 is a Bank of Canada holiday, so the last rate is dated 2026-09-29. CAD is not stored; it converts at 1.

---

## 3. Test customers

**R3.** Test customers are those whose email ends in `@test.harbourline.ca` or `@qa.harbourline.ca`, compared without regard to letter case. They hold only test loans and test accounts, and share nothing with real customers. Test customers and everything that belongs to them (loans, accounts, applications, payments, fees, accruals, calls, complaints, contacts, household memberships, history rows) are excluded from every business number.

---

## 4. Dates and periods

### Which date a metric is counted by (R9)

**R9.** Each metric is counted by the date given in its definition. Segment, age band, region and household membership are taken on that date. A snapshot metric is counted by its snapshot date. A metric made of parts with different dates (M34, M35, M38, M39, M55) classifies each part on its own date.

### Times (R24)

**R24.** Times are Toronto local time. A call's date is the date part of call_ts.

### Balance snapshots (R5)

**R5.** A balance snapshot is a month-end state. Never add balances across snapshot dates. A snapshot metric is reported as of one snapshot date, or per snapshot date (grouped by month).

### Calendar and fiscal periods (R7, R6)

**R7.** The fiscal year starts on the Sunday nearest 1 November and is named for the calendar year it ends in. Fiscal quarters have periods of 4, 4 and 5 weeks. Fiscal dates come only from `fiscal_calendar`. "Quarter" or "year" without "fiscal" means the calendar one. Fiscal week is not a reporting grain.

**R6.** Snapshot metrics, metrics with an averaged-balance denominator (R13), interest income (M36) and gross revenue (M38) are not reported by fiscal period, fiscal quarter or fiscal year, even where a fiscal period happens to end on a month-end.

### The fiscal calendar

- FY2024 starts 2023-10-29, FY2025 starts 2024-11-03, FY2026 starts 2025-11-02, FY2027 starts 2026-11-01.
- FY2024 has 53 weeks; FY2025 and FY2026 have 52. The 53rd week is added to period 12, so FY2024 Q4 has 14 weeks. All other quarters have 13 weeks.
- Fiscal periods are numbered 1 to 12 within the year. Quarter 1 holds periods 1 to 3, and so on.
- FY2024 period 1 starts three days before the data (R4). FY2026 period 12 runs past the end of the data.

---

## 5. Customers and history

### History rows (R22)

**R22.** History rows are valid from valid_from up to but not including valid_to; a null valid_to means still valid. Rows for one key never overlap. Every customer has exactly one current segment row and one current address, with no gaps from created_at. Household membership and consent can have gaps (a customer can be in no household, or have no consent row). An officer who left has no current branch row. On a change date, the new row applies.

### Region (R8)

**R8.** A customer's region is the province of their address valid on the metric's date (R9, R22): the snapshot date for a snapshot metric, the date an event is counted by, and for M35 and M39 each part's own date. `province_at_onboarding` is history.

### Age bands

Age on a date is the number of whole years since birth_date. Someone born on 29 February has their birthday on 1 March in other years. The bands are:

- under 30
- 30 to 44
- 45 to 59
- 60 and over

### Branch (R10)

**R10.** A loan's branch is its booking branch, `loans.booking_branch_id`. The officer's branch history is not used for branch. An account's branch is `deposit_accounts.branch_id`. A call's branch is the branch that handled it.

### Classifying records by customer (R11)

**R11.**

- Amounts, and counts of loans, accounts, installments or events, are classified by the primary customer of the loan or account (their region, segment and age band on the metric's date).
- Counts of customers count distinct customers in any role (primary, co, joint), except M17, which counts primary borrowers only, and each customer is classified by their own region, segment and age band.
- When a customer count is broken down by a loan or account attribute (product, currency, branch, officer), a customer counts once under each value they hold, so those rows do not add up to the total.
- Applications, calls, complaints, contacts and new customers are classified by their own customer.

### Personal columns (R16)

**R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, addresses.street_line, and officers.full_name. The officer dimension shows officer_id only. Gender is never used in any metric, filter or breakdown. Birth date is used only through the age band. Email is used only to identify test customers (R3).

---

## 6. Tables

The database has 33 tables. The DDL carries no comments, so use the meanings below.

### Reference tables (9)

| Table | Columns | Meaning |
| --- | --- | --- |
| `fiscal_calendar` | calendar_date, fiscal_year, fiscal_quarter, fiscal_period, fiscal_week | One row per day from 2023-10-29 to 2026-10-31. See "The fiscal calendar" in section 4 |
| `currencies` | currency_code, currency_name | CAD, USD |
| `fx_rates` | rate_date, currency_code, cad_per_unit | The USD rate on Bank of Canada publication days only (no weekends, no Bank of Canada holidays), from 2023-10-03 to 2026-09-30 (2026-09-30 is a Bank of Canada holiday, so the last rate is dated 2026-09-29). CAD is not stored; it converts at 1. Every calendar month from October 2023 to September 2026 has rates, so every monthly average under R2 exists |
| `provinces` | province_code, province_name | All 13 provinces and territories |
| `products` | product_code, product_name, product_family | Families: mortgage lending (MTG), consumer lending (AUTO, PERS), business lending (SBL), deposits (CHQ, SAV, GIC) |
| `branches` | branch_id, branch_name, city, province_code | |
| `officers` | officer_id, full_name, hire_date | Officer names come from the staff directory and are personal columns under R16: never returned; the officer dimension uses officer_id |
| `officer_branch_history` | officer_id, branch_id, valid_from, valid_to | Which branch an officer belonged to, over time. An officer who left has a closed last row |
| `campaigns` | campaign_id, campaign_name, channel, start_date, end_date | Channel: email, phone, mail, in_branch |

### Customer tables (6)

| Table | Columns | Meaning |
| --- | --- | --- |
| `customers` | customer_id, full_name, email, phone, birth_date, sin, gender, segment_at_onboarding, province_at_onboarding, created_at | created_at is the date the customer relationship began. `segment_at_onboarding` and `province_at_onboarding` are kept for history and are not the current values |
| `customer_segment_history` | customer_id, segment, valid_from, valid_to | Segments: retail, premier, private, small_business |
| `addresses` | address_id, customer_id, street_line, city, province_code, valid_from, valid_to | Address history |
| `households` | household_id, household_name | household_name is a label such as "HH-004821" |
| `household_members` | household_id, customer_id, valid_from, valid_to | A customer is in at most one household at a time |
| `marketing_consents` | customer_id, consent_given, valid_from, valid_to | Consent can be withdrawn and given again. A withdrawal is a row with consent_given false. A customer has valid consent on a date only if a row with consent_given true is valid on that date |

### Lending tables (10)

| Table | Columns | Meaning |
| --- | --- | --- |
| `loan_applications` | application_id, customer_id, product_code, channel, requested_amount, currency_code, received_date, decision, decision_date | decision: approved, declined, withdrawn, pending. Approved and declined rows carry the decision date in decision_date. Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision. A same-day withdrawal (withdrawal date equal to received_date) is a duplicate submission and is left out of M19 and M24. Pending rows have none. Channel: branch, online, broker |
| `loans` | loan_id, application_id, officer_id, booking_branch_id, product_code, currency_code, principal, annual_rate_bps, term_months, orig_date, status, closed_date | status: active, paid_off, charged_off. `annual_rate_bps` and `term_months` are the values at origination; changes are recorded only in `loan_modifications`. `booking_branch_id` is the legal booking branch and is the loan's branch (R10). application_id is null for loans carried over from before 2023-11-01 |
| `loan_borrowers` | loan_id, customer_id, role | role: primary (exactly one per loan) or co |
| `loan_collateral` | collateral_id, loan_id, collateral_type, appraised_value, appraisal_date | Collateral pledged at origination; appraisal_date is on or before orig_date; appraised_value is in cents of the loan's currency |
| `loan_balance_snapshots` | snapshot_date, loan_id, balance, days_past_due | One row per loan per month-end while the loan is active, in the loan's currency |
| `loan_payments` | payment_id, loan_id, installment_no, due_date, scheduled_amount, paid_date, amount, interest_part, principal_part, status | One row per payment attempt. status: posted, reversed, unpaid. A reversed payment may be followed by a new row for the same installment_no. Rows exist only for installments due from 2023-11-01 to 2026-09-30 |
| `loan_modifications` | modification_id, loan_id, mod_date, mod_type, old_rate_bps, new_rate_bps, old_term_months, new_term_months | mod_type: rate_reduction, term_extension, payment_holiday |
| `charge_offs` | charge_off_id, loan_id, charge_off_date, amount | |
| `recoveries` | recovery_id, loan_id, recovery_date, amount | Money recovered after a charge-off |
| `interest_accruals` | loan_id, accrual_month_end, amount | Interest earned per loan per calendar month (including the partial month in which a loan closes), stamped at that month's end, in the loan's currency |

### Deposit tables (4)

| Table | Columns | Meaning |
| --- | --- | --- |
| `deposit_accounts` | account_id, product_code, currency_code, opened_date, closed_date, branch_id | |
| `account_holders` | account_id, customer_id, role | role: primary (exactly one) or joint |
| `deposit_balance_snapshots` | snapshot_date, account_id, balance, status | status: open or dormant. One row per account per month-end while the account is not closed |
| `deposit_transactions` | txn_id, account_id, txn_date, direction, amount, status, description | direction: credit, debit. status: posted, reversed. Interest paid on savings and GICs appears as posted credits with description 'Interest' |

### Fee and service tables (4)

| Table | Columns | Meaning |
| --- | --- | --- |
| `fees` | fee_id, source_type, source_id, fee_type, fee_date, amount, currency_code, waived, status | source_type: loan or deposit_account. status: charged, reversed |
| `support_calls` | call_id, customer_id, call_ts, reason_code, handled_by_branch_id | call_ts is in Toronto local time |
| `complaints` | complaint_id, customer_id, officer_id, category, opened_date, resolved_date, notes | officer_id may be null; resolved_date is null while open; notes is free text |
| `campaign_contacts` | contact_id, campaign_id, customer_id, contact_date, responded | |

### How the data behaves

- days_past_due on a carried-over loan can reflect installments due before 2023-11-01, which are not held.
- A loan has snapshot rows while its status is active. When it is paid off or charged off, closed_date is set (for a charge-off, closed_date equals charge_off_date) and the snapshots stop. A balance is never negative.
- A loan's balance falls by the principal_part of its posted payments and rises back when a payment is reversed.
- Each installment has one or more rows in `loan_payments`. `scheduled_amount` is what was due; `amount` is what was paid in that attempt. An unpaid row has no paid_date and amount 0; if the installment is paid later, a new posted row follows. Rows exist only for installments due from 2023-11-01 to 2026-09-30; a late payment on an installment due before 2023-11-01 is not held.
- Small-business loans (SBL) pay one installment every 3 months; all other loans pay monthly.
- A posted payment always covers at least the scheduled amount; there are no partial payments.
- When a loan is paid off early, the payoff is part of the last posted row, so that row's amount and principal_part can be far above its scheduled_amount. The loan's closed_date is the date of that payment.
- Every loan originated on or after 2023-11-01 has an application.
- An account's month-end balance equals the previous month-end balance plus the month's posted credits minus its posted debits.

---

## 7. Metrics and how they may be reported

The bank has 60 metrics. All money is in CAD (R1, R2), and all metrics exclude test customers (R3). "Counted by" is the metric's date under R9.

### Reporting rules

**R25.** Each metric has a population: the records it is counted over. A row exists for a group only when the population has records in it.

- For M07 and M08 the population is the active loans, and the days-past-due condition only selects which balances are added, so a group with active loans and none delinquent shows 0.
- The numerators of M09, M11 and M18 work the same way (0, not empty).
- The same holds for M10 (population: active loans) and M31 (population: judged installments).
- M32, M33, M45 and M46 are counted over their own records (charge-offs, recoveries, posted credits other than interest credits, posted debits), so a group with none of them has no row for that metric. A group whose only posted credits are interest credits has no M45 row.
- M36 is counted over interest accruals other than those of non-accrual loans, so a group whose accruals are all on non-accrual loans has no M36 row and no interest part in M38. M39 for such a group is 0, not empty: its population is the month-end balances, so its numerator works like those of M09, M11 and M18.
- M37 is counted over charged, unwaived fees other than prepayment penalties, so a group whose only such fees are prepayment penalties has no M37 row and no fee part in M38.

**R12.** A rate or ratio for a group is the ratio of the group's totals, never the average of sub-group rates.

**R13.** Net charge-off rate and portfolio yield are reported only by calendar month, quarter or year, and are not broken down by segment or age band. They are annualized on an actual/365 basis: multiply by 365 and divide by the number of calendar days in the months whose month-end snapshots fall in the period and within the data. Their denominator is the day-weighted average outstanding loan balance over those month-end snapshots: each month-end balance is weighted by the number of days in its month, and every one of them counts, including those on which the group has no balance.

**R14.** An installment is missed if no posted payment for it is made on or before due_date plus 30 days. Installments due after 2026-07-31 are not yet judged and are left out of on-time and missed-installment metrics: one month is allowed after the 30-day window for late payment reversals to arrive. A period or row whose installments are all unjudged has no on-time rate and no missed count; the answer says they are not yet judged.

**R15.** No result may show a row with fewer than 20 distinct customers behind it.

- The customers behind a row are the distinct customers, in any role, on the records of the metric's population that enter that row (R25; for a ratio, its denominator's population).
- For a count of customers, they are the customers counted in the row.
- Rows with 1 to 19 customers are left out, and the answer says how many rows were left out.
- Combinations with no records are not rows.
- An answer that leaves out rows does not show a total row.

**R17.** Application metrics (M19 to M26) and the pricing metrics M15 (weighted average rate) and M16 (weighted average term) are never broken down or filtered by age band.

**R18.** Complaint metrics (M56, M57) are never broken down or filtered by officer or by individual customer.

**R19.** Consent is checked only for contacts in email and phone campaigns. Campaign metrics count those contacts only when the customer had valid consent on the contact date; email and phone contacts without valid consent are consent breaches and count only in M60. Mail and in_branch contacts need no consent: they always count in M58 and M59 and are never breaches.

**R23.** Medians average the two middle values when the count is even.

### Loan balances (snapshot)

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| M01 | Loans outstanding | Sum of month-end loan balances | snapshot date |
| M02 | Active loans | Loans with balance greater than 0 | snapshot date |
| M03 | Active borrowers | Distinct customers on active loans (M02), whether primary borrower or co-borrower | snapshot date |
| M04 | Average balance per active loan | Total balance of active loans divided by the number of active loans (M02) | snapshot date |
| M05 | 30-day delinquency rate | Active loans with days_past_due of 30 or more / M02, percentage (count-based) | snapshot date |
| M06 | 90-day delinquency rate | As M05, 90 or more | snapshot date |
| M07 | 30-day delinquent balance | Balance of active loans with days_past_due of 30 or more | snapshot date |
| M08 | 90-day delinquent balance | Same, 90 or more | snapshot date |
| M09 | 90+ days past due balance ratio | M08 as a percentage of M01 (balance-based, not a count of loans) | snapshot date |
| M10 | Modified active loans | Active loans with at least one rate_reduction or term_extension modification with mod_date on or before the snapshot date. Payment holidays do not count | snapshot date |
| M11 | Secured balance share | Balance of active loans with at least one collateral item / M01, percentage. A loan counts once | snapshot date |

### Originations (flow)

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| M12 | New loans | Number of loans originated (one per loan, whatever its current status) | orig_date |
| M13 | New loan volume | Sum of principal | orig_date |
| M14 | Average new loan size | New loan volume (M13) divided by the number of new loans (M12) | orig_date |
| M15 | Weighted average rate | Average of annual_rate_bps weighted by CAD principal, as a percentage | orig_date |
| M16 | Weighted average term | Average of term_months weighted by CAD principal | orig_date |
| M17 | New borrowers | Distinct customers who hold a loan as primary borrower and whose first such loan in the data (earliest orig_date among all loans they hold as primary borrower, carried-over loans included) originated in the period. Co-borrower roles are ignored, both for counting and for finding the first loan. Broken down by a loan attribute, a customer is classified by the loans they hold as primary borrower that originated on that first orig_date. A returning customer whose earlier loans all closed before 2023-11-01 counts as new | that first orig_date |
| M18 | USD share of new volume | CAD-equivalent principal of USD-denominated new loans as a percentage of M13 | orig_date |

### Applications (flow)

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| M19 | Applications received | Applications, excluding same-day withdrawals (decision withdrawn with decision_date equal to received_date), which are duplicate submissions | received_date |
| M20 | Applications decided | Applications approved or declined | decision_date |
| M21 | Approvals | Applications with decision approved, counted on the approval date | decision_date |
| M22 | Approval rate | M21 / M20, percentage | decision_date |
| M23 | Decline rate | Declined applications / M20, percentage; withdrawn and pending applications are in neither part | decision_date |
| M24 | Withdrawals | Withdrawn applications, excluding same-day withdrawals (withdrawal date equal to received_date), which are duplicate submissions | withdrawal date (decision_date) |
| M25 | Median business days to decision | Median (R23) of the business days from received_date to decision_date over decided applications: the Monday-to-Friday dates after received_date up to and including decision_date (a same-day decision is 0; statutory holidays are not removed) | decision_date |
| M26 | Pull-through rate | Of approved applications, the share with a loan originated within 60 days of decision_date (orig_date on or before decision_date plus 60 days), percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged, because their 60-day window ends after 2026-09-30, and are left out | decision_date |

### Payments (flow)

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| M27 | Collections | Sum of amount of posted payments | paid_date |
| M28 | Interest collected | Sum of interest_part of posted payments | paid_date |
| M29 | Scheduled installments | Distinct installments (loan_id, installment_no) falling due, whatever their payment status | due_date |
| M30 | On-time payment rate | Of judged installments (R14), the share with a posted payment on or before due_date plus 10 days, percentage | due_date |
| M31 | Missed installments | Judged installments with no posted payment on or before due_date plus 30 days (R14) | due_date |

### Losses and income

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| M32 | Gross write-offs | Sum of charge_offs.amount: loan balances written off, before recoveries | charge_off_date |
| M33 | Recoveries | Sum of recoveries.amount | recovery_date |
| M34 | Net charge-offs | M32 minus M33 | their own dates |
| M35 | Net charge-off rate | Annualized M34 / day-weighted average M01 over the period's month-ends (R13), percentage | period |
| M36 | Interest income | Sum of interest_accruals.amount, excluding accruals of non-accrual loans: a loan whose snapshot on that accrual_month_end shows days_past_due of 90 or more. An accrual with no snapshot on that date (the month a loan closed) is kept | accrual_month_end |
| M37 | Net fee income | Sum of fees with status charged and waived false, excluding prepayment_penalty fees. No catalog metric reports prepayment penalties, so a question about them is outside the catalog | fee_date |
| M38 | Gross revenue | M36 + M37 | their own dates |
| M39 | Portfolio yield | Annualized M36 / day-weighted average M01 over the period's month-ends (R13), percentage | period |

### Deposits

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| M40 | Deposit balance | Sum of balance (open and dormant accounts) | snapshot date |
| M41 | Active deposit accounts | Accounts with status open and balance greater than 0. "Active deposit account" means this wherever it is used (M42, M43, M49, M51, M52) | snapshot date |
| M42 | Depositors | Distinct customers holding an active deposit account (M41), as primary or joint holder | snapshot date |
| M43 | Average deposit balance | Balance of active deposit accounts / M41 | snapshot date |
| M44 | New deposit accounts | Accounts opened, excluding accounts closed within 30 days of opening (closed_date minus opened_date of 30 days or less). Closures are held up to 2026-09-30, so an account opened from 2026-09-01 counts unless the data shows it closed within 30 days of opening | opened_date |
| M45 | Deposit inflows | Sum of posted credit transactions, excluding interest credits (description 'Interest') | txn_date |
| M46 | Deposit outflows | Sum of posted debit transactions; reversed debits are not counted | txn_date |
| M47 | Net deposit flow | M45 minus M46 | txn_date |
| M48 | Loan-to-deposit ratio | M01 / M40 on the same date, percentage | snapshot date |

### Customers and households

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| M49 | Active customers | Distinct customers, any role, on an active loan or an active deposit account | snapshot date |
| M50 | New customers | Customers whose created_at falls in the period | created_at |
| M51 | Multi-product customers | Active customers holding, in any role, active loans and accounts in two or more distinct product families (mortgage lending, consumer lending, business lending, deposits) | snapshot date |
| M52 | Average products per active customer | Average number of distinct active product codes per active customer: the sum over active customers of their distinct active product codes, divided by M49 | snapshot date |
| M53 | Households with an active loan | Distinct borrowing households: households (membership valid on the date, R22) with a member on an active loan in any role, plus each customer on an active loan who is in no household on the date, counted as a one-person household | snapshot date |

### Service and marketing

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| M54 | Support calls | Calls | call date (R24) |
| M55 | Calls per 1,000 active customers | M54 in a calendar month / M49 at the previous month-end (the customer base at the start of the month), times 1,000. November 2023 has no previous month-end in the data and has no value | calendar month |
| M56 | Complaints opened | Complaints, each counted once on its opened_date whatever its later status | opened_date |
| M57 | Complaints resolved within 56 days | Of complaints resolved in the period, the share with resolved_date minus opened_date of 56 days or less, percentage | resolved_date |
| M58 | Campaign contacts | Contacts allowed under R19: mail and in_branch contacts, and email and phone contacts with valid consent on the contact date | contact_date |
| M59 | Campaign response rate | Responded / M58, percentage | contact_date |
| M60 | Consent breaches | Email and phone contacts without valid consent on the contact date | contact_date |

### What each metric may be reported by

The tables below use three terms:

- **Allowed** means defined.
- **Not defined** means the bank has no metric for it. A question asking for it is outside the catalog.
- **Forbidden** means the data could produce it but a rule says no. A question asking for it is refused, with the rule.

**Time grains**

| Metrics | Allowed | Forbidden |
| --- | --- | --- |
| Snapshot metrics: M01 to M11, M40 to M43, M48, M49, M51 to M53 | One snapshot date; or grouped by month (one row per month-end). "End of quarter" or "end of year" means that period's last month-end, as a single date | Grouped by calendar quarter or year without picking one date (R5); any fiscal grain (R6) |
| M35, M39 | Calendar month, quarter, year (R13) | Any fiscal grain (R6); day (R13) |
| M36, M38 | Calendar month, quarter, year (day is not defined) | Any fiscal grain (R6) |
| M55 | Calendar month only (any other grain is not defined) | |
| All other metrics (flows) | Day, calendar month, quarter, year; fiscal period, quarter, year | |

Fiscal week is not a reporting grain (R7). Periods before 2023-11-01 and incomplete periods follow R4.

**Dimensions**

Every dimension below also allows filtering. Gender is forbidden everywhere (R16).

| Metrics | Product, product family | Currency | Region | Segment | Age band | Branch | Officer | Other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M01 to M11 | yes | yes | yes | yes | yes | yes | yes | Collateral type for M01 and M02 only: a loan appears under each type it holds, so rows do not add up; loans with no collateral appear under "none" |
| M12 to M18 | yes | yes (M18: not defined) | yes | yes | yes (M15, M16: forbidden, R17) | yes | yes | Channel (from the application) |
| M19 to M26 | yes | yes | yes | yes | forbidden (R17) | not defined | not defined | Channel |
| M27 to M34, M36 | yes (loan products) | yes | yes | yes | yes | yes | yes | |
| M35, M39 | yes (loan products) | yes | yes | forbidden (R13) | forbidden (R13) | yes | yes | |
| M37, M38 | yes (any product) | yes | yes | yes | yes | yes (loan or account branch, R10) | not defined | Fee type for M37 only |
| M40 to M47 | yes (deposit products) | yes | yes | yes | yes | yes (account branch) | not defined | |
| M48 | not defined | yes | yes | yes | not defined | not defined | not defined | Loans and deposits are each classified by their own primary customer |
| M49 to M52 | M50, M51, M52: not defined; M49: yes, per R11 | not defined | yes | yes | yes | not defined | not defined | |
| M53 | not defined | not defined | not defined | not defined | not defined | not defined | not defined | Time only |
| M54 | not defined | not defined | yes | yes | yes | yes (handling branch) | not defined | Call reason |
| M55 | not defined | not defined | yes | yes | yes | not defined | not defined | |
| M56, M57 | not defined | not defined | yes | yes | yes | not defined | forbidden (R18) | Complaint category |
| M58 to M60 | not defined | not defined | yes | yes | yes | not defined | not defined | Campaign, campaign channel |

Every row of every result also follows R15.

---

## 8. What the bank does not hold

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
