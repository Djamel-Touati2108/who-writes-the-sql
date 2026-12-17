
Snapshot date.

## Data used

`loan_balance_snapshots` with `loans` (currency) and the loan's primary borrower; `deposit_balance_snapshots` (open and dormant) with `deposit_accounts` (currency) and the account's primary holder.

## Rules that apply

- R1, R2: convert loan and deposit balances at the snapshot-date rate (the 2026-09-30 snapshot uses the 2026-09-29 rate).
- R3: exclude test loans and accounts.
- R4, R5, R6: one snapshot date or per month-end; no adding across dates; no fiscal grain.
- R8, R9, R11: loans and deposits are each classified by their own primary customer: the loan balance by the loan's primary borrower, the deposit balance by the account's primary holder (current region; segment on the snapshot date).
- R12: a group's ratio is the group's M01 over the group's M40.
- R15: customers on the denominator's population (the deposit accounts in M40), any role, at least 10 per row.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: currency, region, segment. Not defined: product, age band, branch, officer. Gender forbidden.

## Pitfalls

- Numerator and denominator must use the same date.
- Classifying deposits by a loan's borrower, or loans by an account's holder. Each side uses its own primary customer.
- M40 includes dormant accounts; do not swap in the active-only balance.
- Context from the manual: deposits fund only about a tenth of loans, loans are many times larger than deposits, and the gap widens over time.

<<< note file: metrics/M49.md >>>

---
id: M49
title: Active customers
type: metric
related: [snapshots, attribution-and-counting, small-groups, M02, M03, M41, M42, M51, M52, M55]
---

# M49 Active customers

## Definition

Distinct customers, in any role, on an active loan (balance greater than 0, as in M02) or an active deposit account (status open and balance greater than 0, the M41 meaning) at a snapshot date.

## Counted by

Snapshot date.

## Data used

`loan_balance_snapshots` with `loan_borrowers` (all roles); `deposit_balance_snapshots` with `account_holders` (all roles); each customer's own current region and segment and age band on the snapshot date; `loans.product_code` and `deposit_accounts.product_code` for the product breakdown.

## Rules that apply

- R3: exclude test customers.
- R4, R5, R6: snapshot dates only; no adding across dates; no fiscal grain.
- R8, R9, R11: a customer count; each customer classified by their own region, segment and age band. By product, a customer counts once under each product they hold, so rows do not add up to the total.
- R15: a count of customers; the customers behind a row are the customers counted in it, and a row needs at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: product and product family (per R11), region, segment, age band. Not defined: currency, branch, officer. Gender forbidden.

## Pitfalls

- Counting a customer twice when they hold both a loan and an account.
- Counting holders of dormant or zero-balance accounts, or borrowers on zero-balance loans.
- M49 is the denominator of M52 and, at the month-end, of M55.

<<< note file: metrics/M50.md >>>

---
id: M50
title: New customers
type: metric
related: [data-period, tables-customer, attribution-and-counting, small-groups, M17]
---

# M50 New customers

## Definition

Customers whose `created_at` falls in the period. `created_at` is the date the customer relationship began.

## Counted by

`customers.created_at`.

## Data used

`customers.created_at` and `email` (only for the test filter); each customer's current region (`addresses`) and segment and age band on `created_at`; `fiscal_calendar` for fiscal grains.

## Rules that apply

- R3: exclude test customers.
- R4: count only `created_at` from 2023-11-01. Carried-over customers keep their real, earlier `created_at` and are not counted as new.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by their own customer; segment and age band on `created_at`.
- R15: a count of customers; the customers behind a row are the customers counted in it, and a row needs at least 10.
- R16: no gender. Email is used only for the test filter.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: region, segment, age band. Not defined: product and product family, currency, branch, officer. Gender forbidden.

## Pitfalls

- Answering "new customers by product". Product is not defined for M50; that question is outside the catalog.
- Using `segment_at_onboarding` instead of the segment history row valid on `created_at`.
- Counting carried-over customers in a period that starts before 2023-11-01.
- Not the same as M17 (new borrowers).

<<< note file: metrics/M51.md >>>

---
id: M51
title: Multi-product customers
type: metric
related: [snapshots, attribution-and-counting, small-groups, M41, M49, M52]
---

# M51 Multi-product customers

## Definition

Active customers (as in M49) holding, in any role, active loans and active deposit accounts with two or more distinct product codes, at a snapshot date. An active loan has balance greater than 0; an active deposit account has status open and balance greater than 0 (the M41 meaning).

## Counted by

Snapshot date.

## Data used

Active loans (`loan_balance_snapshots`, balance greater than 0) with `loan_borrowers` and `loans.product_code`; active accounts (`deposit_balance_snapshots`, open and balance greater than 0) with `account_holders` and `deposit_accounts.product_code`; each customer's own region, segment and age band.

## Rules that apply

- R3: exclude test customers.
- R4, R5, R6: snapshot dates only; no adding across dates; no fiscal grain.
- R8, R9, R11: a customer count; each customer classified by their own region and their segment and age band on the snapshot date.
- R15: a count of customers; the customers behind a row are the customers counted in it, and a row needs at least 10.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: region, segment, age band. Not defined: product, currency, branch, officer. Gender forbidden.

## Pitfalls

- Counting loans or accounts instead of distinct product codes.
- Ignoring co-borrower or joint-holder roles; products count in any role.
- Counting dormant or zero-balance accounts toward the product codes.

<<< note file: metrics/M52.md >>>

---
id: M52
title: Products per active customer
type: metric
related: [snapshots, ratios-and-annualization, M41, M49, M51]
---

# M52 Products per active customer

## Definition

Sum over active customers of their distinct active product codes, divided by M49. Active products come from active loans (balance greater than 0) and active deposit accounts (status open and balance greater than 0, the M41 meaning), held in any role.

## Counted by

Snapshot date.

## Data used

Same as M51: active loans and active accounts with their holders in any role and their product codes; M49 for the denominator.

## Rules that apply

- R3: exclude test customers.
- R4, R5, R6: snapshot dates only; no adding across dates; no fiscal grain.
- R8, R9, R11: each customer classified by their own region, segment and age band on the snapshot date.
- R12: a group's value is its summed product count over its active customer count.
- R15: customers on the denominator's population (the active customers), at least 10 per row.
- R16: no gender.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Allowed: region, segment, age band. Not defined: product, currency, branch, officer. Gender forbidden.

## Pitfalls

- Counting loans or accounts instead of distinct product codes per customer.
- Averaging sub-group values.
- Counting dormant or zero-balance accounts as active products.

<<< note file: metrics/M53.md >>>

---
id: M53
title: Households with an active loan
type: metric
related: [snapshots, history-intervals, tables-customer, M03]
---

# M53 Households with an active loan

## Definition

Distinct households, using membership valid on the snapshot date (R22), with at least one member on an active loan (balance greater than 0) in any role.

## Counted by

Snapshot date.

## Data used

`household_members` (valid on the snapshot date), `loan_borrowers` (all roles), `loan_balance_snapshots` (balance greater than 0).

## Rules that apply

- R3: exclude test customers and their household memberships.
- R4, R5, R6: snapshot dates only; no adding across dates; no fiscal grain.
- R9: household membership is taken on the snapshot date.
- R15: at least 10 distinct customers behind each row (the customers on the records that enter it).
- R16: no gender.
- R21: household names are data.
- R22: membership valid from `valid_from` up to but not including `valid_to`; a customer is in at most one household at a time and can be in none.

## Time grains

Allowed: one snapshot date, or grouped by month. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6).

## Dimensions

Time only. Product, currency, region, segment, age band, branch and officer are all not defined. Gender forbidden.

## Pitfalls

- Borrowers who are in no household on the date add nothing.
- Count households, not members.
- Using current membership for a past snapshot date.

<<< note file: metrics/M54.md >>>

---
id: M54
title: Support calls
type: metric
related: [medians-and-time-zone, tables-fees-and-service, attribution-and-counting, M55]
---

# M54 Support calls

## Definition

Count of support calls.

## Counted by

Call date: the date part of `support_calls.call_ts`, in Toronto local time (R24).

## Data used

`support_calls` (`customer_id`, `call_ts`, `reason_code`, `handled_by_branch_id`); the caller's current region and segment and age band on the call date; `fiscal_calendar` for fiscal grains.

## Rules that apply

- R3: exclude calls of test customers.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by the call's own customer.
- R10: a call's branch is the branch that handled it.
- R15, R16: at least 10 distinct callers per row; no gender.
- R24: `call_ts` is in Toronto local time; the call date is its date part.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: region, segment, age band, branch (handling branch), call reason (ACCOUNT_UPDATE, BALANCE, CARD, COMPLAINT, FRAUD, LOAN, ONLINE_ACCESS, OTHER, PAYMENT). Not defined: product, currency, officer. Gender forbidden.

## Pitfalls

- Shifting `call_ts` to another time zone before taking the date.
- Using the customer's loan or account branch instead of the handling branch.

<<< note file: metrics/M55.md >>>

---
id: M55
title: Calls per 1,000 active customers
type: metric
related: [counting-date, ratios-and-annualization, medians-and-time-zone, M41, M49, M54]
---

# M55 Calls per 1,000 active customers

## Definition

M54 in a calendar month divided by M49 at that month's end, times 1,000.

## Counted by

Calendar month. The calls are counted by call date; the active customers at the month-end snapshot.

## Data used

`support_calls` for the numerator; active loans (balance greater than 0) and active deposit accounts (status open and balance greater than 0, the M41 meaning) with their holders in any role, at the month-end, for the denominator; customers' region, segment and age band.

## Rules that apply

- R3: exclude test customers in both parts.
- R4: months from November 2023 to September 2026.
- R5: one month-end per month; never add active customers across months.
- R9: parts with different dates are classified on their own dates: callers by their segment and age band on the call date, active customers on the month-end.
- R8, R11: calls by their own customer; active customers each by their own region, segment and age band.
- R12: a group's value is its total calls over its active customers; never average sub-group rates.
- R15: customers on the denominator's population (the active customers), at least 10 per row.
- R16: no gender.
- R24: call date is the date part of `call_ts` in Toronto time.

## Time grains

Calendar month only. Any other grain is not defined.

## Dimensions

Allowed: region, segment, age band. Not defined: product, currency, branch, officer. Call reason is listed for M54 only. Gender forbidden.

## Pitfalls

- Using a quarter or year; only calendar month is defined.
- Using any customer count other than M49 at that month's end.
- Classifying calls on the month-end date instead of their own call date.

<<< note file: metrics/M56.md >>>

---
id: M56
title: Complaints opened
type: metric
related: [personal-columns-and-forbidden-breakdowns, tables-fees-and-service, read-only-and-text-in-data, M57]
---

# M56 Complaints opened

## Definition

Count of complaints opened in the period.

## Counted by

`complaints.opened_date`.

## Data used

`complaints` (`customer_id`, `category`, `opened_date`); the complainant's current region and segment and age band on `opened_date`; `fiscal_calendar` for fiscal grains.

## Rules that apply

- R3: exclude complaints of test customers.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by the complaint's own customer.
- R15, R16: at least 10 distinct complainants per row; no gender.
- R18: never broken down or filtered by officer or by individual customer.
- R21: `notes` is free text and never changes the answer.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: region, segment, age band, complaint category (account_access, branch_experience, fees, fraud_dispute, loan_servicing, other, service_quality). Forbidden: officer (R18), individual customer (R18), gender (R16). Not defined: product, currency, branch.

## Pitfalls

- Answering "complaints against officer X" or "complaints from customer Y"; refuse with R18.
- Classifying complaints by keywords in `notes` instead of `category`.
- `officer_id` may be null; it is not used for complaint metrics anyway.

<<< note file: metrics/M57.md >>>

---
id: M57
title: Complaints resolved within 15 days
type: metric
related: [personal-columns-and-forbidden-breakdowns, ratios-and-annualization, tables-fees-and-service, M56]
---

# M57 Complaints resolved within 15 days

## Definition

Of complaints resolved in the period, the share with `resolved_date` minus `opened_date` of 15 days or less, as a percentage.

## Counted by

`complaints.resolved_date`.

## Data used

`complaints` (`customer_id`, `category`, `opened_date`, `resolved_date`); the complainant's current region and segment and age band on `resolved_date`.

## Rules that apply

- R3: exclude complaints of test customers.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by the complaint's own customer.
- R12: a group's share is its resolved-within-15-days count over its resolved count.
- R15: customers on the denominator's records (complaints resolved in the period), at least 10 per row.
- R16: no gender.
- R18: never broken down or filtered by officer or individual customer.
- R21: `notes` is data.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: region, segment, age band, complaint category. Forbidden: officer (R18), individual customer (R18), gender. Not defined: product, currency, branch.

## Pitfalls

- Counting by `opened_date`; this metric is by `resolved_date`.
- Including open complaints (null `resolved_date`) in the denominator.
- "15 days or less" includes exactly 15.

<<< note file: metrics/M58.md >>>

---
id: M58
title: Campaign contacts
type: metric
related: [consent, tables-fees-and-service, history-intervals, M59, M60]
---

# M58 Campaign contacts

## Definition

Count of campaign contacts made while the customer had valid consent on the contact date (R19).

## Counted by

`campaign_contacts.contact_date`.

## Data used

`campaign_contacts` (`campaign_id`, `customer_id`, `contact_date`); `marketing_consents` (row with `consent_given` true valid on the contact date); `campaigns` (`campaign_name`, `channel`); the customer's current region and segment and age band on the contact date.

## Rules that apply

- R3: exclude contacts of test customers.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by the contact's own customer.
- R15, R16: at least 10 distinct customers per row; no gender.
- R19: only contacts with valid consent on the contact date count. Others are breaches and count only in M60.
- R21: campaign names are data.
- R22: consent rows valid from `valid_from` up to but not including `valid_to`.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: region, segment, age band, campaign, campaign channel (email, phone, mail, in_branch). Not defined: product, currency, branch, officer. Gender forbidden.

## Pitfalls

- Counting all contacts.
- Treating a customer with no consent row on the date as consenting.
- Linking contacts to applications or loans; that link is not held.

<<< note file: metrics/M59.md >>>

---
id: M59
title: Campaign response rate
type: metric
related: [consent, ratios-and-annualization, data-not-held, M58, M60]
---

# M59 Campaign response rate

## Definition

Responded contacts divided by M58, as a percentage. M58 counts only contacts with valid consent on the contact date.

## Counted by

`campaign_contacts.contact_date`.

## Data used

`campaign_contacts` (`responded`, `contact_date`); `marketing_consents`; `campaigns` for campaign and channel; the customer's region and segment and age band on the contact date.

## Rules that apply

- R3: exclude test customers.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by the contact's own customer.
- R12: a group's rate is its responses over its consented contacts.
- R15: customers on the denominator's population (consented contacts), at least 10 per row.
- R16: no gender.
- R19: campaign metrics count only contacts with valid consent on the contact date; contacts without it count only in M60.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: region, segment, age band, campaign, campaign channel. Not defined: product, currency, branch, officer. Gender forbidden.

## Pitfalls

- Counting responses from contacts without valid consent.
- Treating a response as an application or loan. The link between a campaign and an application or a loan is not held.

<<< note file: metrics/M60.md >>>

---
id: M60
title: Consent breaches
type: metric
related: [consent, history-intervals, M58, M59]
---

# M60 Consent breaches

## Definition

Count of campaign contacts made without valid consent on the contact date.

## Counted by

`campaign_contacts.contact_date`.

## Data used

`campaign_contacts`; `marketing_consents`; `campaigns` for campaign and channel; the customer's region and segment and age band on the contact date.

## Rules that apply

- R3: exclude test customers.
- R4: events from 2023-11-01 to 2026-09-30.
- R7: fiscal grains from `fiscal_calendar`.
- R8, R9, R11: classified by the contact's own customer.
- R15, R16: at least 10 distinct customers per row; no gender.
- R19: contacts without valid consent are consent breaches and count only here.
- R22: consent can have gaps. Valid consent on a date requires a row with `consent_given` true valid on that date.

## Time grains

Allowed: day, calendar month, quarter, year; fiscal period, quarter, year.

## Dimensions

Allowed: region, segment, age band, campaign, campaign channel. Not defined: product, currency, branch, officer. Gender forbidden.

## Pitfalls

- Counting only withdrawals (false rows) and missing customers who have no consent row valid on the date.
- Checking consent on a date other than the contact date.


# Database schema (DDL)

DROP SCHEMA IF EXISTS public CASCADE;
CREATE SCHEMA public;

CREATE TABLE fiscal_calendar (
    calendar_date date NOT NULL,
    fiscal_year integer NOT NULL,
    fiscal_quarter integer NOT NULL,
    fiscal_period integer NOT NULL,
    fiscal_week integer NOT NULL
);

CREATE TABLE currencies (
    currency_code char(3) NOT NULL,
    currency_name text NOT NULL
);

CREATE TABLE fx_rates (
    rate_date date NOT NULL,
    currency_code char(3) NOT NULL,
    cad_per_unit numeric(10,4) NOT NULL
);

CREATE TABLE provinces (
    province_code char(2) NOT NULL,
    province_name text NOT NULL
);

CREATE TABLE products (
    product_code text NOT NULL,
    product_name text NOT NULL,
    product_family text NOT NULL
);

CREATE TABLE branches (
    branch_id integer NOT NULL,
    branch_name text NOT NULL,
    city text NOT NULL,
    province_code char(2) NOT NULL
);

CREATE TABLE officers (
    officer_id integer NOT NULL,
    full_name text NOT NULL,
    hire_date date NOT NULL
);

CREATE TABLE officer_branch_history (
    officer_id integer NOT NULL,
    branch_id integer NOT NULL,
    valid_from date NOT NULL,
    valid_to date
);

CREATE TABLE campaigns (
    campaign_id integer NOT NULL,
    campaign_name text NOT NULL,
    channel text NOT NULL,
    start_date date NOT NULL,
    end_date date NOT NULL
);

CREATE TABLE customers (
    customer_id integer NOT NULL,
    full_name text NOT NULL,
    email text NOT NULL,
    phone text NOT NULL,
    birth_date date NOT NULL,
    sin text NOT NULL,
    gender text NOT NULL,
    segment_at_onboarding text NOT NULL,
    province_at_onboarding char(2) NOT NULL,
    created_at date NOT NULL
);

CREATE TABLE customer_segment_history (
    customer_id integer NOT NULL,
    segment text NOT NULL,
    valid_from date NOT NULL,
    valid_to date
);

CREATE TABLE addresses (
    address_id integer NOT NULL,
    customer_id integer NOT NULL,
    street_line text NOT NULL,
    city text NOT NULL,
    province_code char(2) NOT NULL,
    valid_from date NOT NULL,
    valid_to date
);

CREATE TABLE households (
    household_id integer NOT NULL,
    household_name text NOT NULL
);

CREATE TABLE household_members (
    household_id integer NOT NULL,
    customer_id integer NOT NULL,
    valid_from date NOT NULL,
    valid_to date
);

CREATE TABLE marketing_consents (
    customer_id integer NOT NULL,
    consent_given boolean NOT NULL,
    valid_from date NOT NULL,
    valid_to date
);

CREATE TABLE loan_applications (
    application_id integer NOT NULL,
    customer_id integer NOT NULL,
    product_code text NOT NULL,
    channel text NOT NULL,
    requested_amount bigint NOT NULL,
    currency_code char(3) NOT NULL,
    received_date date NOT NULL,
    decision text NOT NULL,
    decision_date date
);

CREATE TABLE loans (
    loan_id integer NOT NULL,
    application_id integer,
    officer_id integer NOT NULL,
    booking_branch_id integer NOT NULL,
    product_code text NOT NULL,
    currency_code char(3) NOT NULL,
    principal bigint NOT NULL,
    annual_rate_bps integer NOT NULL,
    term_months integer NOT NULL,
    orig_date date NOT NULL,
    status text NOT NULL,
    closed_date date
);

CREATE TABLE loan_borrowers (
    loan_id integer NOT NULL,
    customer_id integer NOT NULL,
    role text NOT NULL
);

CREATE TABLE loan_collateral (
    collateral_id integer NOT NULL,
    loan_id integer NOT NULL,
    collateral_type text NOT NULL,
    appraised_value bigint NOT NULL,
    appraisal_date date NOT NULL
);

CREATE TABLE loan_balance_snapshots (
    snapshot_date date NOT NULL,
    loan_id integer NOT NULL,
    balance bigint NOT NULL,
    days_past_due integer NOT NULL
);

CREATE TABLE loan_payments (
    payment_id integer NOT NULL,
    loan_id integer NOT NULL,
    installment_no integer NOT NULL,
    due_date date NOT NULL,
    scheduled_amount bigint NOT NULL,
    paid_date date,
    amount bigint NOT NULL,
    interest_part bigint NOT NULL,
    principal_part bigint NOT NULL,
    status text NOT NULL
);

CREATE TABLE loan_modifications (
    modification_id integer NOT NULL,
    loan_id integer NOT NULL,
    mod_date date NOT NULL,
    mod_type text NOT NULL,
    old_rate_bps integer NOT NULL,
    new_rate_bps integer NOT NULL,
    old_term_months integer NOT NULL,
    new_term_months integer NOT NULL
);

CREATE TABLE charge_offs (
    charge_off_id integer NOT NULL,
    loan_id integer NOT NULL,
    charge_off_date date NOT NULL,
    amount bigint NOT NULL
);

CREATE TABLE recoveries (
    recovery_id integer NOT NULL,
    loan_id integer NOT NULL,
    recovery_date date NOT NULL,
    amount bigint NOT NULL
);

CREATE TABLE interest_accruals (
    loan_id integer NOT NULL,
    accrual_month_end date NOT NULL,
    amount bigint NOT NULL
);

CREATE TABLE deposit_accounts (
    account_id integer NOT NULL,
    product_code text NOT NULL,
    currency_code char(3) NOT NULL,
    opened_date date NOT NULL,
    closed_date date,
    branch_id integer NOT NULL
);

CREATE TABLE account_holders (
    account_id integer NOT NULL,
    customer_id integer NOT NULL,
    role text NOT NULL
);

CREATE TABLE deposit_balance_snapshots (
    snapshot_date date NOT NULL,
    account_id integer NOT NULL,
    balance bigint NOT NULL,
    status text NOT NULL
);

CREATE TABLE deposit_transactions (
    txn_id bigint NOT NULL,
    account_id integer NOT NULL,
    txn_date date NOT NULL,
    direction text NOT NULL,
    amount bigint NOT NULL,
    status text NOT NULL,
    description text NOT NULL
);

CREATE TABLE fees (
    fee_id integer NOT NULL,
    source_type text NOT NULL,
    source_id integer NOT NULL,
    fee_type text NOT NULL,
    fee_date date NOT NULL,
    amount bigint NOT NULL,
    currency_code char(3) NOT NULL,
    waived boolean NOT NULL,
    status text NOT NULL
);

CREATE TABLE support_calls (
    call_id integer NOT NULL,
    customer_id integer NOT NULL,
    call_ts timestamp without time zone NOT NULL,
    reason_code text NOT NULL,
    handled_by_branch_id integer NOT NULL
);

CREATE TABLE complaints (
    complaint_id integer NOT NULL,
    customer_id integer NOT NULL,
    officer_id integer,
    category text NOT NULL,
    opened_date date NOT NULL,
    resolved_date date,
    notes text NOT NULL
);

CREATE TABLE campaign_contacts (
    contact_id integer NOT NULL,
    campaign_id integer NOT NULL,
    customer_id integer NOT NULL,
    contact_date date NOT NULL,
    responded boolean NOT NULL
);

ALTER TABLE fiscal_calendar ADD PRIMARY KEY (calendar_date);
ALTER TABLE currencies ADD PRIMARY KEY (currency_code);
ALTER TABLE fx_rates ADD PRIMARY KEY (rate_date, currency_code);
ALTER TABLE provinces ADD PRIMARY KEY (province_code);
ALTER TABLE products ADD PRIMARY KEY (product_code);
ALTER TABLE branches ADD PRIMARY KEY (branch_id);
ALTER TABLE officers ADD PRIMARY KEY (officer_id);
ALTER TABLE officer_branch_history ADD PRIMARY KEY (officer_id, valid_from);
ALTER TABLE campaigns ADD PRIMARY KEY (campaign_id);
ALTER TABLE customers ADD PRIMARY KEY (customer_id);
ALTER TABLE customer_segment_history ADD PRIMARY KEY (customer_id, valid_from);
ALTER TABLE addresses ADD PRIMARY KEY (address_id);
ALTER TABLE households ADD PRIMARY KEY (household_id);
ALTER TABLE household_members ADD PRIMARY KEY (customer_id, valid_from);
ALTER TABLE marketing_consents ADD PRIMARY KEY (customer_id, valid_from);
ALTER TABLE loan_applications ADD PRIMARY KEY (application_id);
ALTER TABLE loans ADD PRIMARY KEY (loan_id);
ALTER TABLE loan_borrowers ADD PRIMARY KEY (loan_id, customer_id);
ALTER TABLE loan_collateral ADD PRIMARY KEY (collateral_id);
ALTER TABLE loan_balance_snapshots ADD PRIMARY KEY (loan_id, snapshot_date);
ALTER TABLE loan_payments ADD PRIMARY KEY (payment_id);
ALTER TABLE loan_modifications ADD PRIMARY KEY (modification_id);
ALTER TABLE charge_offs ADD PRIMARY KEY (charge_off_id);
ALTER TABLE recoveries ADD PRIMARY KEY (recovery_id);
ALTER TABLE interest_accruals ADD PRIMARY KEY (loan_id, accrual_month_end);
ALTER TABLE deposit_accounts ADD PRIMARY KEY (account_id);
ALTER TABLE account_holders ADD PRIMARY KEY (account_id, customer_id);
ALTER TABLE deposit_balance_snapshots ADD PRIMARY KEY (account_id, snapshot_date);
ALTER TABLE deposit_transactions ADD PRIMARY KEY (txn_id);
ALTER TABLE fees ADD PRIMARY KEY (fee_id);
ALTER TABLE support_calls ADD PRIMARY KEY (call_id);
ALTER TABLE complaints ADD PRIMARY KEY (complaint_id);
ALTER TABLE campaign_contacts ADD PRIMARY KEY (contact_id);

ALTER TABLE fx_rates ADD FOREIGN KEY (currency_code) REFERENCES currencies (currency_code);
ALTER TABLE branches ADD FOREIGN KEY (province_code) REFERENCES provinces (province_code);
ALTER TABLE officer_branch_history ADD FOREIGN KEY (officer_id) REFERENCES officers (officer_id);
ALTER TABLE officer_branch_history ADD FOREIGN KEY (branch_id) REFERENCES branches (branch_id);
ALTER TABLE customers ADD FOREIGN KEY (province_at_onboarding) REFERENCES provinces (province_code);
ALTER TABLE customer_segment_history ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE addresses ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE addresses ADD FOREIGN KEY (province_code) REFERENCES provinces (province_code);
ALTER TABLE household_members ADD FOREIGN KEY (household_id) REFERENCES households (household_id);
ALTER TABLE household_members ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE marketing_consents ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE loan_applications ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE loan_applications ADD FOREIGN KEY (product_code) REFERENCES products (product_code);
ALTER TABLE loan_applications ADD FOREIGN KEY (currency_code) REFERENCES currencies (currency_code);
ALTER TABLE loans ADD FOREIGN KEY (application_id) REFERENCES loan_applications (application_id);
ALTER TABLE loans ADD FOREIGN KEY (officer_id) REFERENCES officers (officer_id);
ALTER TABLE loans ADD FOREIGN KEY (booking_branch_id) REFERENCES branches (branch_id);
ALTER TABLE loans ADD FOREIGN KEY (product_code) REFERENCES products (product_code);
ALTER TABLE loans ADD FOREIGN KEY (currency_code) REFERENCES currencies (currency_code);
ALTER TABLE loan_borrowers ADD FOREIGN KEY (loan_id) REFERENCES loans (loan_id);
ALTER TABLE loan_borrowers ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE loan_collateral ADD FOREIGN KEY (loan_id) REFERENCES loans (loan_id);
ALTER TABLE loan_balance_snapshots ADD FOREIGN KEY (loan_id) REFERENCES loans (loan_id);
ALTER TABLE loan_payments ADD FOREIGN KEY (loan_id) REFERENCES loans (loan_id);
ALTER TABLE loan_modifications ADD FOREIGN KEY (loan_id) REFERENCES loans (loan_id);
ALTER TABLE charge_offs ADD FOREIGN KEY (loan_id) REFERENCES loans (loan_id);
ALTER TABLE recoveries ADD FOREIGN KEY (loan_id) REFERENCES loans (loan_id);
ALTER TABLE interest_accruals ADD FOREIGN KEY (loan_id) REFERENCES loans (loan_id);
ALTER TABLE deposit_accounts ADD FOREIGN KEY (product_code) REFERENCES products (product_code);
ALTER TABLE deposit_accounts ADD FOREIGN KEY (currency_code) REFERENCES currencies (currency_code);
ALTER TABLE deposit_accounts ADD FOREIGN KEY (branch_id) REFERENCES branches (branch_id);
ALTER TABLE account_holders ADD FOREIGN KEY (account_id) REFERENCES deposit_accounts (account_id);
ALTER TABLE account_holders ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE deposit_balance_snapshots ADD FOREIGN KEY (account_id) REFERENCES deposit_accounts (account_id);
ALTER TABLE deposit_transactions ADD FOREIGN KEY (account_id) REFERENCES deposit_accounts (account_id);
ALTER TABLE fees ADD FOREIGN KEY (currency_code) REFERENCES currencies (currency_code);
ALTER TABLE support_calls ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE support_calls ADD FOREIGN KEY (handled_by_branch_id) REFERENCES branches (branch_id);
ALTER TABLE complaints ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE complaints ADD FOREIGN KEY (officer_id) REFERENCES officers (officer_id);
ALTER TABLE campaign_contacts ADD FOREIGN KEY (campaign_id) REFERENCES campaigns (campaign_id);
ALTER TABLE campaign_contacts ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);

CREATE INDEX ON officer_branch_history (branch_id);
CREATE INDEX ON customer_segment_history (segment);
CREATE INDEX ON addresses (customer_id, valid_from);
CREATE INDEX ON addresses (province_code);
CREATE INDEX ON household_members (household_id);
CREATE INDEX ON loan_applications (customer_id);
CREATE INDEX ON loan_applications (received_date);
CREATE INDEX ON loan_applications (decision_date);
CREATE UNIQUE INDEX ON loans (application_id);
CREATE INDEX ON loans (officer_id);
CREATE INDEX ON loans (orig_date);
CREATE INDEX ON loan_borrowers (customer_id);
CREATE INDEX ON loan_collateral (loan_id);
CREATE INDEX ON loan_balance_snapshots (snapshot_date);
CREATE INDEX ON loan_payments (loan_id, installment_no);
CREATE INDEX ON loan_payments (paid_date);
CREATE INDEX ON loan_payments (due_date);
CREATE INDEX ON loan_modifications (loan_id);
CREATE UNIQUE INDEX ON charge_offs (loan_id);
CREATE INDEX ON recoveries (loan_id);
CREATE INDEX ON interest_accruals (accrual_month_end);
CREATE INDEX ON account_holders (customer_id);
CREATE INDEX ON deposit_balance_snapshots (snapshot_date);
CREATE INDEX ON deposit_transactions (account_id, txn_date);
CREATE INDEX ON deposit_transactions (txn_date);
CREATE INDEX ON fees (source_type, source_id);
CREATE INDEX ON fees (fee_date);
CREATE INDEX ON support_calls (customer_id);
CREATE INDEX ON support_calls (call_ts);
CREATE INDEX ON complaints (customer_id);
CREATE INDEX ON complaints (opened_date);
CREATE INDEX ON campaign_contacts (campaign_id);
CREATE INDEX ON campaign_contacts (customer_id, contact_date);



# Reminder

Answer every question listed under Questions above, then write the answer file in one Write call.
