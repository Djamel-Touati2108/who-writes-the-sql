---
id: tables-reference
title: Reference tables
type: table
related: [money-and-fx, fiscal-calendar, attribution-and-counting, region, tables-lending, tables-fees-and-service]
---

# Reference tables

The database has 33 tables and the DDL carries no comments, so meanings come from the manual. Nine are reference tables.

## fiscal_calendar

Columns: `calendar_date` (key), `fiscal_year`, `fiscal_quarter`, `fiscal_period`, `fiscal_week`. One row per day from 2023-10-29 to 2026-10-31. The only source of fiscal dates (R7). Join any event date to `calendar_date`. See `fiscal-calendar`.

## currencies

Columns: `currency_code` (key), `currency_name`. Values: CAD (Canadian dollar), USD (US dollar).

## fx_rates

Columns: `rate_date`, `currency_code`, `cad_per_unit`; key is (`rate_date`, `currency_code`). Holds the USD rate on Bank of Canada publication days only (no weekends, no Bank of Canada holidays), from 2023-10-03 to 2026-09-30. 2026-09-30 is a Bank of Canada holiday, so the last rate is dated 2026-09-29. CAD is not stored and converts at 1. A date with no row uses the latest earlier rate (R2). Interest accruals, fees, charge-offs and recoveries use the month's average rate instead (R2). See `money-and-fx`.

## provinces

Columns: `province_code` (key), `province_name`. All 13 provinces and territories. Referenced by `branches`, `addresses` and `customers.province_at_onboarding`.

## products

Columns: `product_code` (key), `product_name`, `product_family`. AUTO and PERS are consumer lending; MTG is mortgage lending; SBL is business lending; CHQ, SAV and GIC are deposits. Referenced by `loans`, `loan_applications` and `deposit_accounts`. Product family is reached through this table.

## branches

Columns: `branch_id` (key), `branch_name`, `city`, `province_code`. Referenced by `officer_branch_history`, `loans.booking_branch_id`, `deposit_accounts.branch_id` and `support_calls.handled_by_branch_id`. A branch's province is not a customer's region (R8).

## officers

Columns: `officer_id` (key), `full_name`, `hire_date`. Officer names come from the staff directory; they are personal columns under R16 and are never returned. They are also text in data (R21).

## officer_branch_history

Columns: `officer_id`, `branch_id`, `valid_from`, `valid_to`; key is (`officer_id`, `valid_from`). Which branch an officer belonged to over time. History rules R22 apply. An officer who left has a closed last row and no current row. Not used for a loan's branch, which is `loans.booking_branch_id` (R10).

## campaigns

Columns: `campaign_id` (key), `campaign_name`, `channel`, `start_date`, `end_date`. Channel: email, phone, mail, in_branch. Campaign names are text in data (R21). Referenced by `campaign_contacts`.
