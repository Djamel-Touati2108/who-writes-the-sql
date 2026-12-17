---
id: tables-lending
title: Lending tables
type: table
related: [attribution-and-counting, snapshots, installment-judgement, money-and-fx, data-period, tables-reference, tables-customer]
---

# Lending tables

Ten tables cover applications, loans and everything that happens to a loan. Money is in cents of the loan's currency (`loans.currency_code`) unless the table has its own currency column.

## loan_applications

Columns: `application_id` (key), `customer_id`, `product_code`, `channel`, `requested_amount`, `currency_code`, `received_date`, `decision`, `decision_date`.

- decision: approved, declined, withdrawn, pending.
- Approved and declined rows carry the decision date in `decision_date`. Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision. Pending rows have no `decision_date`.
- A same-day withdrawal (withdrawn, with `decision_date` equal to `received_date`) is a duplicate submission; M19 and M24 leave it out.
- Channel: branch, online, broker.
- Classified by its own customer (R11).

## loans

Columns: `loan_id` (key), `application_id`, `officer_id`, `booking_branch_id`, `product_code`, `currency_code`, `principal`, `annual_rate_bps`, `term_months`, `orig_date`, `status`, `closed_date`.

- status: active, paid_off, charged_off.
- `annual_rate_bps` and `term_months` are the values at origination; changes are recorded only in `loan_modifications`.
- `booking_branch_id` is the legal booking branch and the loan's branch (R10).
- `application_id` is null for loans carried over from before 2023-11-01. Every loan originated on or after 2023-11-01 has an application. A unique index on `application_id` means one loan at most per application.

## loan_borrowers

Columns: `loan_id`, `customer_id`, `role`; key is (`loan_id`, `customer_id`). role: primary (exactly one per loan) or co.

## loan_collateral

Columns: `collateral_id` (key), `loan_id`, `collateral_type`, `appraised_value`, `appraisal_date`. Collateral pledged at origination; `appraisal_date` is on or before `orig_date`; `appraised_value` is in cents of the loan's currency. A loan can have several items, or none. Types: cash_deposit, commercial_real_estate, equipment, real_estate, receivables, vehicle. In a collateral-type breakdown (M01, M02 only), loans with no collateral appear under "none", a reporting label that is not a stored `collateral_type` value. No re-appraisals are held.

## loan_balance_snapshots

Columns: `snapshot_date`, `loan_id`, `balance`, `days_past_due`; key is (`loan_id`, `snapshot_date`). One row per loan per month-end while the loan is active, in the loan's currency. See `snapshots`.

## loan_payments

Columns: `payment_id` (key), `loan_id`, `installment_no`, `due_date`, `scheduled_amount`, `paid_date`, `amount`, `interest_part`, `principal_part`, `status`.

- One row per payment attempt. status: posted, reversed, unpaid.
- A reversed payment may be followed by a new row for the same `installment_no`.
- `scheduled_amount` is what was due; `amount` is what was paid in that attempt. An unpaid row has no `paid_date` and `amount` 0; if paid later, a new posted row follows.
- A posted payment always covers at least the scheduled amount; there are no partial payments.
- Rows exist only for installments due from 2023-11-01 to 2026-09-30.
- An installment is (`loan_id`, `installment_no`).

## loan_modifications

Columns: `modification_id` (key), `loan_id`, `mod_date`, `mod_type`, `old_rate_bps`, `new_rate_bps`, `old_term_months`, `new_term_months`. mod_type: rate_reduction, term_extension, payment_holiday. Modifications made before 2023-11-01 were carried over with their original dates for carried-over loans.

## charge_offs

Columns: `charge_off_id` (key), `loan_id`, `charge_off_date`, `amount`. A unique index on `loan_id` means at most one charge-off per loan.

## recoveries

Columns: `recovery_id` (key), `loan_id`, `recovery_date`, `amount`. Money recovered after a charge-off. A loan can have several. Recoveries on loans charged off before 1 November 2023 are not held.

## interest_accruals

Columns: `loan_id`, `accrual_month_end`, `amount`; key is (`loan_id`, `accrual_month_end`). Interest earned per loan per calendar month (including the partial month in which a loan closes), stamped at that month's end, in the loan's currency.

## Joins

- `loans.application_id` to `loan_applications.application_id`.
- `loans.officer_id` to `officers`.
- `loans.booking_branch_id` to `branches` for the loan's branch (R10).
- Every child table (`loan_borrowers`, `loan_collateral`, `loan_balance_snapshots`, `loan_payments`, `loan_modifications`, `charge_offs`, `recoveries`, `interest_accruals`) joins to `loans` on `loan_id`.
- Customers via `loan_borrowers`; the primary row classifies amounts and counts (R11).
- Loan fees: `fees` rows with `source_type` loan and `source_id` equal to the loan.

## How the data behaves

- A loan has snapshot rows while active. When paid off or charged off, `closed_date` is set (for a charge-off, `closed_date` equals `charge_off_date`) and the snapshots stop. A balance is never negative.
- A loan's balance falls by the `principal_part` of its posted payments and rises back when a payment is reversed.
- Small-business loans (SBL) pay one installment every 3 months; all other loans pay monthly.
- When a loan is paid off early, the payoff is part of the last posted row, so that row's `amount` and `principal_part` can be far above its `scheduled_amount`. The loan's `closed_date` is the date of that payment.
- `days_past_due` on a carried-over loan can reflect installments due before 2023-11-01, which are not held.
- Loans closed before 2023-11-01 were not carried over.
