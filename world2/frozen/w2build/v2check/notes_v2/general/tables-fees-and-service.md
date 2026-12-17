---
id: tables-fees-and-service
title: Fee and service tables
type: table
related: [attribution-and-counting, consent, medians-and-time-zone, money-and-fx, read-only-and-text-in-data, personal-columns-and-forbidden-breakdowns, tables-reference]
---

# Fee and service tables

Four tables cover fees, support calls, complaints and campaign contacts.

## fees

Columns: `fee_id` (key), `fee_type`, `source_type`, `source_id`, `fee_date`, `amount`, `currency_code`, `waived`, `status`.

- `source_type`: loan or deposit_account. `source_id` identifies the loan or deposit account of that type; the DDL has no foreign key for it.
- status: charged, reversed. `waived` is a true or false flag.
- Fee types: annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer.
- A fee converts to CAD from its own `currency_code` (R2), at the average USD rate of the month of `fee_date`.
- A fee is an amount, so it is classified by the primary customer of its loan or account (R11), and its branch is the loan's branch (`booking_branch_id`) or the account's branch (R10).

## support_calls

Columns: `call_id` (key), `customer_id`, `call_ts`, `reason_code`, `handled_by_branch_id`. `call_ts` is in Toronto local time; the call date is its date part (R24). A call's branch is the handling branch (R10). Reason codes: ACCOUNT_UPDATE, BALANCE, CARD, COMPLAINT, FRAUD, LOAN, ONLINE_ACCESS, OTHER, PAYMENT. Classified by its own customer (R11).

## complaints

Columns: `complaint_id` (key), `customer_id`, `officer_id`, `category`, `opened_date`, `resolved_date`, `notes`. `officer_id` may be null; `resolved_date` is null while open; `notes` is free text (R21). Categories: account_access, branch_experience, fees, fraud_dispute, loan_servicing, other, service_quality. Complaint metrics are never broken down or filtered by officer or individual customer (R18). Classified by its own customer.

## campaign_contacts

Columns: `contact_id` (key), `campaign_id`, `customer_id`, `contact_date`, `responded`. Joins to `campaigns` on `campaign_id` for name and channel. Classified by its own customer. For email and phone campaigns, consent on the contact date decides whether a contact counts in M58 and M59 or is a breach in M60; mail and in_branch contacts need no consent and always count in M58 and M59 (R19). The link between a campaign and an application or a loan is not held.

## Joins

- `support_calls.customer_id`, `complaints.customer_id`, `campaign_contacts.customer_id` to `customers`.
- `support_calls.handled_by_branch_id` to `branches`.
- `complaints.officer_id` to `officers` (nullable).
- `fees` to `loans` or `deposit_accounts` through `source_type` and `source_id`.

## How the data behaves

All four are event tables held from 2023-11-01 to 2026-09-30 (R4). Profiled ranges: `contact_date` from 2023-11-18 to 2026-09-12; `call_ts` from 2023-11-01 to 2026-09-30.
