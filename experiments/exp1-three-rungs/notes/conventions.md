---
type: Conventions
title: Northbank Lending data conventions
description: Rules that apply to every number. Includes the SQL snippet for each rule (Agent A) and the Cube member or filter that applies it (Agent B).
---

# Conventions

The business manual is the only source of these rules. If a question needs a rule that is not here, the manual does not define it. Say so in the answer and do not guess.

## 1. Money is stored in cents

Every money column is a whole number of cents: `loans.principal`, `loans.charged_off_amount`, `loan_balance_snapshots.balance`, `payments.amount`, `loan_collateral.appraised_value`. Always report dollars.

- SQL: divide after you aggregate, with a numeric literal so you don't get integer division: `SUM(s.balance) / 100.0`.
- Cube: every money measure already returns dollars. Do not divide again.
- The manual says nothing about rounding. Return full precision, or round to cents only for display.

## 2. Test accounts are excluded everywhere

A test account is a customer whose email ends in `@test.northbank.ca`. Leave out that customer and every loan, payment, snapshot row, collateral item and support call that belongs to them.

- SQL: every query must reach `customers` through `loans.customer_id` (or `support_calls.customer_id`) and filter it:
  ```sql
  JOIN customers c ON c.customer_id = l.customer_id
  WHERE c.email NOT LIKE '%@test.northbank.ca'
  ```
  `loan_balance_snapshots`, `payments` and `loan_collateral` have no `customer_id`. Join them to `loans` first, then to `customers`.
- Cube: the filter is built into every cube's `sql`. You don't need a filter member. The model does not expose test accounts.
- The manual does not say whether the match ignores letter case. The model uses the exact lowercase suffix.

## 3. Dates and periods

- The data runs to 2026-09-30, and the latest snapshot is 2026-09-30. Periods after that have no data. FY2026 and FY2026 Q4 are only partly covered (Q4 has August and September 2026 only). Say this when you report them.
- Fiscal year: it starts on 1 November and is named for the calendar year it ends in. FY2026 = 2025-11-01 to 2026-10-31. FY2025 = 2024-11-01 to 2025-10-31.
- Fiscal quarters: Q1 = Nov, Dec, Jan. Q2 = Feb, Mar, Apr. Q3 = May, Jun, Jul. Q4 = Aug, Sep, Oct.
- "Quarter" or "year" without the word "fiscal" means the calendar quarter or year.
- SQL: use half-open date ranges, for example `l.orig_date >= DATE '2025-11-01' AND l.orig_date < DATE '2026-11-01'`. Fiscal year of a date `d`:
  ```sql
  EXTRACT(YEAR FROM d)::int + CASE WHEN EXTRACT(MONTH FROM d) >= 11 THEN 1 ELSE 0 END
  ```
  Fiscal quarter of `d`:
  ```sql
  CASE WHEN EXTRACT(MONTH FROM d) IN (11,12,1) THEN 1
       WHEN EXTRACT(MONTH FROM d) IN (2,3,4)   THEN 2
       WHEN EXTRACT(MONTH FROM d) IN (5,6,7)   THEN 3
       ELSE 4 END
  ```
- Cube: use a `timeDimensions` entry with `dateRange`, for example `["2025-11-01","2026-10-31"]` for FY2026. Calendar periods can use `granularity` `quarter` or `year`. For fiscal periods, either use a `dateRange` or group or filter on the fiscal dimensions: `<cube>.<date>_fiscal_year` (number, e.g. 2026) and `<cube>.<date>_fiscal_quarter` (string, e.g. `FY2026-Q3`). Leave the query timezone at UTC so dates do not shift.

## 4. Region

- A customer's region is the `province_code` of their current address: the `addresses` row where `valid_to IS NULL`. A loan's region is its customer's region.
- `customers.province_code` is the province at onboarding. It is NOT the region.
- Region is always the current address, even for past snapshot dates or past periods. The manual gives no rule for historical region.
- SQL:
  ```sql
  LEFT JOIN addresses a ON a.customer_id = c.customer_id AND a.valid_to IS NULL
  -- region = a.province_code
  ```
  The manual does not cover customers with no current address. A LEFT JOIN keeps them in totals with a null region. Report that group as "no current address" and don't drop it. If a customer had more than one row with null `valid_to`, the join would duplicate rows. The manual says nothing about that case.
- Cube: `customers.region`. Never use `customers.onboarding_province_code` for region.

## 5. Products

| Code | Product name |
|---|---|
| MTG | Mortgage |
| AUTO | Auto loan |
| PERS | Personal loan |
| SBL | Small-business loan |

- SQL: `CASE l.product_code WHEN 'MTG' THEN 'Mortgage' WHEN 'AUTO' THEN 'Auto loan' WHEN 'PERS' THEN 'Personal loan' WHEN 'SBL' THEN 'Small-business loan' END`
- Cube: `loans.product_name` (or `loans.product_code`). The manual names no other codes, so any other code gets a null name.

## 6. Balance snapshots

- `loan_balance_snapshots` has one row per loan per month-end. A balance on a date is the state on that day.
- Never add balances across snapshot dates. An "as of" figure uses only the rows for that one date.
- A loan is active on a snapshot date if it has a row on that date with `balance > 0`. Do not use `loans.status = 'active'` for this. The manual defines "active" by the snapshot.
- Snapshot dates are month-ends only. The manual does not say what to do for a date that is not a month-end. Say there is no snapshot for that date and do not pick a nearby one silently. The manual does not define "current" either. The latest snapshot it names is 2026-09-30. If you use that date, state it.
- SQL: `WHERE s.snapshot_date = DATE '2026-09-30'`.
- Cube: `"timeDimensions": [{"dimension": "balance_snapshots.snapshot_date", "dateRange": ["2026-09-30","2026-09-30"]}]`. For a trend, use `granularity: "month"` or `"day"`, which gives one snapshot per bucket. Never use `quarter`, `year` or the fiscal dimensions as grouping on their own: those buckets hold several snapshot dates and would add them up. For "end of each quarter", filter `balance_snapshots.is_calendar_quarter_end` or `balance_snapshots.is_fiscal_quarter_end` = `true`, then group by `balance_snapshots.snapshot_date`.

## 7. Other tables

- `officers`: loan officer and branch city. Cube: `officers.branch_city`, reached through `loans.officer_id`.
- `loan_collateral`: zero or more items per loan. Joining loans to collateral repeats each loan once per item, so never sum or count loan columns after that join. Cube defines no join from loans to collateral. A query that mixes loan measures with collateral dimensions is rejected, not miscounted.
- `payments`: one row per scheduled installment. `due_date` is when it was due. `paid_date` is when it was paid, null if unpaid. `status` is 'posted' or 'reversed'. Reversed payments bounced.
- `support_calls`: customer calls with a `reason_code`. The manual defines no metric on them. Cube: `support_calls.call_count`.
- `customers.segment`: 'retail' or 'small_business'. Cube: `customers.segment`.

## 8. What we do not hold

There are no credit scores, customer income, loan applications (approved or declined), branch staffing or costs. Questions that need these (approval rates, cost per loan, default rate by credit score, and so on) cannot be answered. Say so. Do not use a stand-in.
