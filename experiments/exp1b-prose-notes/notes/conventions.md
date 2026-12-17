---
type: conventions
title: Conventions that apply to every number
description: Money, test accounts, dates and fiscal periods, region, products, balance snapshots and "active", joins that repeat rows, payments, other tables, and what we do not hold.
---

# Conventions that apply to every number

Every business number we report must follow these rules. The metric notes point back here and never relax any of them. They all come from the business manual. Where the manual leaves a gap, the gap is called out so you can tell the person asking rather than fill it in yourself.

## Money

Every money column in the database holds cents, stored as a whole number. Every money figure we report is in dollars, so divide by 100. Going by their names and the manual's metric definitions, the money columns are principal and charged_off_amount on loans, balance on loan_balance_snapshots, amount on payments, and appraised_value on loan_collateral.

Some numeric columns are not money and must not be divided by 100 as if they were cents:

- annual_rate_bps on loans is an interest rate in basis points. 100 basis points make 1%, so 650 basis points is 6.5%. Converting it to a percentage also means dividing by 100, but the reason is different. See the weighted average rate note.
- term_months is a count of months.
- days_past_due on loan_balance_snapshots is a count of days.

The manual does not say how to round dollar amounts or percentages, or how many decimals to show.

## Test accounts

A test account is any customer whose email ends in `@test.northbank.ca`. Test accounts are excluded from every business number, along with everything that belongs to them: their loans, their payments, their balance snapshot rows and their support calls. The exclusion applies to totals, counts, numerators and denominators alike. A rate or average that includes test loans on either side is wrong.

Only customers and their own rows carry the email, so every other table has to be traced back to its customer before you can tell whether a row is a test row:

- loans link straight to customers through customer_id.
- loan_balance_snapshots, payments and loan_collateral link to loans through loan_id, and through the loan to its customer.
- support_calls and addresses link straight to customers through customer_id.

The usual mistake is to remember the exclusion on queries that start from customers or loans and forget it on queries that start from snapshots or payments, which carry no customer column.

The manual does not say whether the email match ignores upper and lower case, or how to treat addresses that only look similar (another subdomain, say). It only says the email "ends in" that text.

## Dates and periods

**Data coverage.** The data runs to 30 September 2026. The latest balance snapshot is dated 2026-09-30. There is nothing after that date, so any period running past it is incomplete:

- FY2026 runs to 2026-10-31, so it is missing October 2026. Fiscal Q4 of FY2026 (August to October 2026) has only August and September.
- Calendar 2026 has data only up to the end of September. Calendar Q3 2026 (July to September) is complete. Calendar Q4 2026 has no data.

When a question touches an incomplete period, say so with the answer. The manual does not say how far back the data goes. It also does not say what date relative phrases such as "last quarter" or "this year" should be measured from: the end of the data or the day the question is asked.

**Fiscal year.** Our fiscal year starts on 1 November and takes its name from the calendar year in which it ends. FY2026 runs from 2025-11-01 to 2026-10-31. FY2025 runs from 2024-11-01 to 2025-10-31. The fiscal quarters are:

- Q1: November, December, January. For FY2026 that is 2025-11-01 to 2026-01-31.
- Q2: February, March, April. For FY2026, 2026-02-01 to 2026-04-30.
- Q3: May, June, July. For FY2026, 2026-05-01 to 2026-07-31.
- Q4: August, September, October. For FY2026, 2026-08-01 to 2026-10-31.

Note that fiscal Q1 of FY2026 starts in calendar 2025.

**Calendar is the default.** "Quarter" or "year" without the word "fiscal" means the calendar quarter or year. "Q3 2026" is July to September 2026. "Fiscal Q3 2026" is May to July 2026.

**Boundaries.** The manual gives fiscal years as a first day and a last day, both of which belong to the year. It says nothing else about boundaries. It does not mention fiscal months or weeks, and it does not say which time zone support_calls.call_ts (the only timestamp column) is recorded in.

**Which date to filter on.** Each metric is tied to one date column, and using a different one gives a different, wrong answer:

- Balance, active loans, active customers and the two delinquency metrics use snapshot_date on loan_balance_snapshots.
- New loans, new loan volume and the weighted average rate use orig_date on loans.
- Collections use paid_date on payments, not due_date.
- Charge-offs use closed_date on loans.
- customers.created_at is the onboarding date. No metric in the manual uses it.

## Region

A customer's region is the province of their **current** address: the province_code on their row in addresses whose valid_to is empty (null). The addresses table keeps history, with valid_from and valid_to marking when each address applied.

customers.province_code is the province at onboarding. It is kept for history and is **not** the region, even though the column name makes it look like the obvious choice.

A loan's region is its customer's region. Payments, snapshot rows and collateral take their region from their loan, so in the end from the customer's current address.

Things to keep in mind:

- The manual defines region only as the current address. It gives no "region at the time", so a breakdown of a past period (FY2025 originations by region, for example) still uses each customer's address today. The manual does not offer a historical region.
- addresses.city is not the region. officers.branch_city is not the region either: it is where the officer's branch is, and the manual does not map branch cities to provinces.
- Joining customers to all of their addresses, rather than only the current one, repeats each customer once for every address they have ever had.
- The manual does not say what to do with a customer who has no current address row, or more than one. It does not list the province codes or their names.

## Products

Each loan carries a product_code. The four products are:

| Code | Product name |
| --- | --- |
| MTG | Mortgage |
| AUTO | Auto loan |
| PERS | Personal loan |
| SBL | Small-business loan |

Use the product names when reporting. The manual does not say what to do with a product code outside these four, and it does not group products further (for instance into secured and unsecured).

## Balance snapshots and what "active" means

loan_balance_snapshots holds one row per loan per month-end, with the balance and days_past_due on that day. It is a snapshot table: a balance on 2026-09-30 is the state of the loan on that day, not an amount that flowed during September.

**Never add balances across snapshot dates.** Adding March's balance to April's counts the same money twice. A balance "as of" a date uses only the snapshot rows for that date.

A loan is **active on a snapshot date** if it has a row on that date with a balance greater than 0. Activity comes from the snapshot alone:

- It does not come from loans.status or loans.closed_date. Do not use those to decide whether a loan is active.
- A loan with no row on a date is not active on that date.
- A loan with a row on a date and a zero balance is not active on that date.

What the manual does not say:

- Which snapshot to use when someone asks "as of" a date that is not a month-end (for example 15 August 2026). Snapshot rows exist only for month-ends.
- Which snapshot stands for a period when an as-of metric is asked for a period, such as "outstanding balance in Q2" or "average balance over the year". The manual defines no average balance.
- Whether balances can be negative, or how to treat one if it appears.
- The earliest snapshot date.

## Joins that repeat rows

Several tables have many rows for each row of the table they hang from. Joining them without care repeats the parent row, so sums inflate and counts go up.

- **Loans and loan_collateral.** A loan has zero or more collateral items. Joining loans to collateral repeats the loan once per item, so principal or balance summed after that join is overcounted for any loan with two or more items. Loans with no collateral disappear altogether if only matching rows are kept. The manual defines no collateral metric. It does not define how to total appraised values or describe the collateral_type values.
- **Customers and addresses.** One row per address, past and present. Keep only the current address (valid_to empty) to get one row per customer.
- **Loans and loan_balance_snapshots.** One row per loan per month-end. Restrict to a single snapshot date before summing balances or counting loans.
- **Loans and payments.** One row per scheduled installment, so many per loan. Any loan-level figure (principal, rate, charged-off amount) summed after joining to payments is overcounted.
- **Customers and loans.** A customer can hold several loans. Counting customers from loan or snapshot rows needs a count of distinct customers.
- **Customers and support_calls.** Many calls per customer.

Two of these joins in one query multiply each other. Loans joined to collateral and to payments repeat each loan items times installments.

## Payments

payments holds one row per scheduled installment. due_date is when the installment was due. paid_date is when it was paid, and is empty (null) if it has not been paid. A payment with no paid_date is unpaid.

The manual names two status values. A payment with status posted counts toward collections. A reversed payment bounced and is never a collection, whatever its dates are. The manual does not list any other status values or say what they would mean.

The manual does not define:

- whether amount on an unpaid row is the amount scheduled;
- missed, late or on-time payments, or any rate built on them. Delinquency in the manual comes from days_past_due on the snapshots, not from comparing due_date with paid_date;
- amounts scheduled or due in a period.

## Other tables and columns

- **officers:** loan officers and the city of their branch. Each loan has one officer through officer_id. The manual defines no officer metric. Loans counted per officer still exclude test-account loans.
- **loan_collateral:** see joins above.
- **support_calls:** customer calls to the support line, with a reason code and a call timestamp. Calls from test accounts are excluded. The manual does not explain the reason codes and defines no support metric.
- **customers.segment:** the manual does not explain this column or list its values.
- **loans.status:** the only value the manual names is charged_off (used by charge-offs). It does not list the others or say what they mean.
- **loans.term_months:** the loan term in months. No metric uses it.

## What we do not hold

We do not store:

- credit scores;
- customer income;
- loan applications, approved or declined. That rules out approval rates, decline rates and application volumes;
- branch staffing or branch costs. That rules out cost per loan, headcount, or branch profitability.

Questions about these cannot be answered from our data. Say so. Do not answer with a stand-in, such as treating originated loans as "approved applications". That does not answer the question that was asked.
