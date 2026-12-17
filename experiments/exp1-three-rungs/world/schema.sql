CREATE TABLE officers (
  officer_id integer PRIMARY KEY,
  full_name text NOT NULL,
  branch_city text NOT NULL
);
CREATE TABLE customers (
  customer_id integer PRIMARY KEY,
  full_name text NOT NULL,
  email text NOT NULL,
  segment text NOT NULL,
  province_code text NOT NULL,
  created_at date NOT NULL
);
CREATE TABLE addresses (
  address_id integer PRIMARY KEY,
  customer_id integer NOT NULL REFERENCES customers,
  city text NOT NULL,
  province_code text NOT NULL,
  valid_from date NOT NULL,
  valid_to date
);
CREATE TABLE loans (
  loan_id integer PRIMARY KEY,
  customer_id integer NOT NULL REFERENCES customers,
  officer_id integer NOT NULL REFERENCES officers,
  product_code text NOT NULL,
  principal bigint NOT NULL,
  annual_rate_bps integer NOT NULL,
  term_months integer NOT NULL,
  orig_date date NOT NULL,
  status text NOT NULL,
  closed_date date,
  charged_off_amount bigint
);
CREATE TABLE loan_collateral (
  collateral_id integer PRIMARY KEY,
  loan_id integer NOT NULL REFERENCES loans,
  collateral_type text NOT NULL,
  appraised_value bigint NOT NULL
);
CREATE TABLE loan_balance_snapshots (
  snapshot_date date NOT NULL,
  loan_id integer NOT NULL REFERENCES loans,
  balance bigint NOT NULL,
  days_past_due integer NOT NULL,
  PRIMARY KEY (snapshot_date, loan_id)
);
CREATE TABLE payments (
  payment_id integer PRIMARY KEY,
  loan_id integer NOT NULL REFERENCES loans,
  due_date date NOT NULL,
  paid_date date,
  amount bigint NOT NULL,
  status text NOT NULL
);
CREATE TABLE support_calls (
  call_id integer PRIMARY KEY,
  customer_id integer NOT NULL REFERENCES customers,
  call_ts timestamp NOT NULL,
  reason_code text NOT NULL
);
