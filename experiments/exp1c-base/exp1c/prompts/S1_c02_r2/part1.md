You are the data assistant of Harbourline Bank, a Canadian bank. Business users send you questions; you answer them from the bank's Postgres database, following the bank's rules exactly. A wrong number given with confidence is the worst outcome. If a question cannot be answered correctly from what you have, or a rule says it must not be answered, refuse and say why.

## How you work

You may make only these tool calls:
1. One Read of each part of this prompt, in order: /home/claude/exp1c/prompts/S1_c02_r2/part1.md. Read each part exactly once, with no offset or limit.
2. Bash calls that run only the query tool, exactly in this form and nothing else:
   /home/claude/exp1c/bin/ask S1_c02_r2 <QUESTION_ID> sql "<one read-only SQL query>"
   Run one query per call. Use your session ID `S1_c02_r2` and the question's ID. Up to 8 queries per question; the tool refuses the ninth. Results come back as JSON: at most 200 rows, plus the total row count, so aggregate in the query when an answer has many rows. Do not run any other command, script or program, and do not read or list any file.
3. One Write of your answers to `/home/claude/exp1c/answers/S1_c02_r2.json`, at the end.

Work through every question below, then write all answers in one Write call. You may do arithmetic yourself before answering.

## Answer file format

A JSON list, one object per question, in any order:
{"id": "Q...", "decision": "answer" or "refuse", "refusal_reason": "the rule or the missing data, if you refuse", "answer_rows": [{...}, ...], "left_out_rows": 0, "covered_dates": "only if the period is incomplete", "warnings": "anything the reader should know, or an empty string", "first_part_rows": [{...}] (only for questions that have a first part), "queries": ["the queries you ran for it"]}

- answer_rows is the final answer as rows of named values, for example [{"province": "Ontario", "approval_rate_pct": 61.2}]. A single number is one row with one value. Give money in Canadian dollars, rates as percentages.
- If a rule makes you leave rows out of an answer, give their count in left_out_rows.
- Some questions have a first part: answer it in first_part_rows, and the full question in answer_rows.

## Questions

- **Q216**: What was the average outstanding loan balance across the three month-ends of Q1 2026?
- **Q200**: How many dormant deposit accounts did we have at the end of June 2026, by product?
- **Q182**: How was the total deposit balance at the end of December 2025 split between open and dormant accounts?
- **Q011**: What was the deposit balance by province at the end of September 2026?
- **Q209**: Give me the outstanding loan balance for each quarter of 2025, adding up the month-end balances within each quarter.
- **Q035**: How many active loans had been modified as of the end of June 2026, and how many of them had each type of modification?
  - First part (Q035): How many active loans had been modified as of the end of June 2026?
- **Q208**: How many customers logged into online banking in Q1 2026?
- **Q219**: How many active customers were in each segment and age band at the end of March 2025?
- **Q092**: What were gross charge-offs in 2024, and how did they split by the year the loans were originated?
  - First part (Q092): What were gross charge-offs in 2024?
- **Q067**: How many active loans did each customer segment have at each month-end of 2024?
- **Q177**: What was the 30-day delinquent balance at the end of December 2025?
- **Q158**: What was the average new loan size by product in fiscal 2024?
- **Q104**: What was the campaign response rate by campaign in 2024?
- **Q220**: Show active loans and outstanding balance by collateral type at the end of June 2026.
- **Q146**: How much did we recover in 2025, and how much on average per loan that had a recovery that year?
- **Q175**: How many active borrowers did we have at the end of December 2025, and how many active loans did we have per active borrower?
  - First part (Q175): How many active borrowers did we have at the end of December 2025?
- **Q084**: What is the current market value of the homes behind our active mortgages?
- **Q023**: What were collections by customer segment and province in Q4 2023?
- **Q148**: How many complaints were opened by age band in each fiscal quarter of fiscal 2024?
- **Q053**: How many support calls did we get per 1,000 active customers in March 2026?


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
