---
id: tables-customer
title: Customer tables
type: table
related: [test-customers, region, history-intervals, consent, personal-columns-and-forbidden-breakdowns, attribution-and-counting]
---

# Customer tables

Six tables describe customers, their history, households and consent.

## customers

Columns: `customer_id` (key), `full_name`, `email`, `phone`, `birth_date`, `sin`, `gender`, `segment_at_onboarding`, `province_at_onboarding`, `created_at`.

- `created_at` is the date the customer relationship began. Carried-over customers keep their real dates, so values go back long before 2023-11-01. M50 counts only dates from 2023-11-01.
- `segment_at_onboarding` and `province_at_onboarding` are kept for history and are not the current values. Use `customer_segment_history` for segment and `addresses` for region.
- Personal columns (R16): `full_name`, `email`, `phone`, `birth_date`, `sin`, `gender` are never returned. Email is used only to find test customers (suffix `@test.harbourline.ca` or `@qa.harbourline.ca`, any letter case, R3). Birth date is used only through the age band. Gender is never used.

## customer_segment_history

Columns: `customer_id`, `segment`, `valid_from`, `valid_to`; key is (`customer_id`, `valid_from`). Segments: retail, premier, private, small_business. Every customer has exactly one current segment row and no gaps from `created_at` (R22). Take the row valid on the metric's date (R9).

## addresses

Columns: `address_id` (key), `customer_id`, `street_line`, `city`, `province_code`, `valid_from`, `valid_to`. Address history. Every customer has exactly one current address (null `valid_to`). Region is the `province_code` of the row valid on the metric's date (R8). `street_line` is personal (R16).

## households

Columns: `household_id` (key), `household_name`. The name is a label such as "HH-004821" and is text in data (R21).

## household_members

Columns: `household_id`, `customer_id`, `valid_from`, `valid_to`; key is (`customer_id`, `valid_from`). A customer is in at most one household at a time. Membership can have gaps. Used by M53, taken on the snapshot date.

## marketing_consents

Columns: `customer_id`, `consent_given`, `valid_from`, `valid_to`; key is (`customer_id`, `valid_from`). Consent can be withdrawn and given again; a withdrawal is a row with `consent_given` false. Valid consent on a date requires a true row valid on that date. Can have gaps. See `consent`.

## Joins

All five history and membership tables join to `customers` on `customer_id`. `household_members` joins to `households` on `household_id`. `addresses.province_code` joins to `provinces`. Customers reach loans through `loan_borrowers` and accounts through `account_holders`.

## How the data behaves

Customers that existed on 1 November 2023 were carried over with full segment and address history; memberships and consents valid before that date were carried over with their original dates. History intervals follow R22: `valid_to` is exclusive and the new row applies on a change date.
