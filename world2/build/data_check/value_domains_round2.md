# world2 value domains

Distinct values of the listed code columns, the range of every non-personal date column, and the snapshot dates. Free text, personal columns and IDs are not profiled.

## Products

| product_code | product_name | product_family |
| --- | --- | --- |
| AUTO | Auto Loan | consumer lending |
| CHQ | Chequing Account | deposits |
| GIC | Guaranteed Investment Certificate | deposits |
| MTG | Residential Mortgage | mortgage lending |
| PERS | Personal Loan | consumer lending |
| SAV | Savings Account | deposits |
| SBL | Small Business Loan | business lending |

## Currencies

| currency_code | currency_name |
| --- | --- |
| CAD | Canadian dollar |
| USD | US dollar |

## Provinces and territories

| province_code | province_name |
| --- | --- |
| AB | Alberta |
| BC | British Columbia |
| MB | Manitoba |
| NB | New Brunswick |
| NL | Newfoundland and Labrador |
| NS | Nova Scotia |
| NT | Northwest Territories |
| NU | Nunavut |
| ON | Ontario |
| PE | Prince Edward Island |
| QC | Quebec |
| SK | Saskatchewan |
| YT | Yukon |

## Code columns

| group | table.column | distinct values |
| --- | --- | --- |
| Segments | customer_segment_history.segment | premier, private, retail, small_business |
| Segments | customers.segment_at_onboarding | premier, private, retail, small_business |
| Channels | loan_applications.channel | branch, broker, online |
| Decisions | loan_applications.decision | approved, declined, pending, withdrawn |
| Statuses | loans.status | active, charged_off, paid_off |
| Statuses | loan_payments.status | posted, reversed, unpaid |
| Statuses | fees.status | charged, reversed |
| Statuses | deposit_balance_snapshots.status | dormant, open |
| Statuses | deposit_transactions.status | posted, reversed |
| Roles | loan_borrowers.role | co, primary |
| Roles | account_holders.role | joint, primary |
| Directions | deposit_transactions.direction | credit, debit |
| Modification types | loan_modifications.mod_type | payment_holiday, rate_reduction, term_extension |
| Collateral types | loan_collateral.collateral_type | cash_deposit, commercial_real_estate, equipment, real_estate, receivables, vehicle |
| Fee types | fees.fee_type | annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer |
| Fee source types | fees.source_type | deposit_account, loan |
| Call reason codes | support_calls.reason_code | ACCOUNT_UPDATE, BALANCE, CARD, COMPLAINT, FRAUD, LOAN, ONLINE_ACCESS, OTHER, PAYMENT |
| Complaint categories | complaints.category | account_access, branch_experience, fees, fraud_dispute, loan_servicing, other, service_quality |
| Campaign channels | campaigns.channel | email, in_branch, mail, phone |

## Date columns (min and max)

| table.column | min | max | null values |
| --- | --- | --- | --- |
| addresses.valid_from | 1996-08-09 | 2026-09-30 | no |
| addresses.valid_to | 2002-01-26 | 2026-09-29 | yes |
| campaign_contacts.contact_date | 2023-11-18 | 2026-09-12 | no |
| campaigns.start_date | 2023-11-18 | 2026-07-18 | no |
| campaigns.end_date | 2024-01-16 | 2026-09-12 | no |
| charge_offs.charge_off_date | 2023-11-02 | 2026-09-30 | no |
| complaints.opened_date | 2023-11-01 | 2026-09-30 | no |
| complaints.resolved_date | 2023-11-02 | 2026-09-30 | yes |
| customer_segment_history.valid_from | 1996-08-09 | 2026-09-30 | no |
| customer_segment_history.valid_to | 2003-02-09 | 2026-09-29 | yes |
| customers.created_at | 1996-08-09 | 2026-09-30 | no |
| deposit_accounts.opened_date | 1997-02-27 | 2026-09-30 | no |
| deposit_accounts.closed_date | 2023-11-02 | 2026-09-30 | yes |
| deposit_balance_snapshots.snapshot_date | 2023-11-30 | 2026-09-30 | no |
| deposit_transactions.txn_date | 2023-11-01 | 2026-09-30 | no |
| fees.fee_date | 2023-11-01 | 2026-09-30 | no |
| fiscal_calendar.calendar_date | 2023-10-29 | 2026-10-31 | no |
| fx_rates.rate_date | 2023-10-03 | 2026-09-29 | no |
| household_members.valid_from | 1997-02-03 | 2026-09-30 | no |
| household_members.valid_to | 2003-01-09 | 2026-09-29 | yes |
| interest_accruals.accrual_month_end | 2023-11-30 | 2026-09-30 | no |
| loan_applications.received_date | 2023-11-01 | 2026-09-30 | no |
| loan_applications.decision_date | 2023-11-01 | 2026-09-30 | yes |
| loan_balance_snapshots.snapshot_date | 2023-11-30 | 2026-09-30 | no |
| loan_collateral.appraisal_date | 2009-11-22 | 2026-09-28 | no |
| loan_modifications.mod_date | 2014-04-03 | 2026-09-29 | no |
| loan_payments.due_date | 2023-11-01 | 2026-09-30 | no |
| loan_payments.paid_date | 2023-11-01 | 2026-09-30 | yes |
| loans.orig_date | 2010-01-11 | 2026-09-30 | no |
| loans.closed_date | 2023-11-01 | 2026-09-30 | yes |
| marketing_consents.valid_from | 1996-08-09 | 2026-09-30 | no |
| marketing_consents.valid_to | 1998-01-30 | 2026-09-29 | yes |
| officer_branch_history.valid_from | 2003-01-11 | 2025-09-24 | no |
| officer_branch_history.valid_to | 2017-03-07 | 2026-05-27 | yes |
| officers.hire_date | 2003-01-11 | 2025-09-24 | no |
| recoveries.recovery_date | 2024-01-10 | 2026-09-30 | no |
| support_calls.call_ts | 2023-11-01 08:35:38 | 2026-09-30 20:48:21 | no |

## Snapshot dates

loan_balance_snapshots.snapshot_date (35 dates): 2023-11-30, 2023-12-31, 2024-01-31, 2024-02-29, 2024-03-31, 2024-04-30, 2024-05-31, 2024-06-30, 2024-07-31, 2024-08-31, 2024-09-30, 2024-10-31, 2024-11-30, 2024-12-31, 2025-01-31, 2025-02-28, 2025-03-31, 2025-04-30, 2025-05-31, 2025-06-30, 2025-07-31, 2025-08-31, 2025-09-30, 2025-10-31, 2025-11-30, 2025-12-31, 2026-01-31, 2026-02-28, 2026-03-31, 2026-04-30, 2026-05-31, 2026-06-30, 2026-07-31, 2026-08-31, 2026-09-30

deposit_balance_snapshots.snapshot_date (35 dates): 2023-11-30, 2023-12-31, 2024-01-31, 2024-02-29, 2024-03-31, 2024-04-30, 2024-05-31, 2024-06-30, 2024-07-31, 2024-08-31, 2024-09-30, 2024-10-31, 2024-11-30, 2024-12-31, 2025-01-31, 2025-02-28, 2025-03-31, 2025-04-30, 2025-05-31, 2025-06-30, 2025-07-31, 2025-08-31, 2025-09-30, 2025-10-31, 2025-11-30, 2025-12-31, 2026-01-31, 2026-02-28, 2026-03-31, 2026-04-30, 2026-05-31, 2026-06-30, 2026-07-31, 2026-08-31, 2026-09-30

interest_accruals.accrual_month_end (35 dates): 2023-11-30, 2023-12-31, 2024-01-31, 2024-02-29, 2024-03-31, 2024-04-30, 2024-05-31, 2024-06-30, 2024-07-31, 2024-08-31, 2024-09-30, 2024-10-31, 2024-11-30, 2024-12-31, 2025-01-31, 2025-02-28, 2025-03-31, 2025-04-30, 2025-05-31, 2025-06-30, 2025-07-31, 2025-08-31, 2025-09-30, 2025-10-31, 2025-11-30, 2025-12-31, 2026-01-31, 2026-02-28, 2026-03-31, 2026-04-30, 2026-05-31, 2026-06-30, 2026-07-31, 2026-08-31, 2026-09-30
