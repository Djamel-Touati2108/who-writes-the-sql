---
id: history-intervals
title: History intervals, segment, age band and households (R22)
type: rule
related: [counting-date, region, consent, tables-customer, tables-reference, M53]
---

# History intervals, segment, age band and households (R22)

## R22: how history rows work

History rows are valid from `valid_from` up to but not including `valid_to`. A null `valid_to` means still valid. Rows for one key never overlap. On a change date, the new row applies.

So a row is valid on a date when `valid_from` is on or before the date and `valid_to` is either null or after the date.

Coverage differs by table:

- `customer_segment_history`: every customer has exactly one current segment row, with no gaps from `created_at`.
- `addresses`: every customer has exactly one current address, with no gaps from `created_at`.
- `household_members`: can have gaps. A customer can be in no household. A customer is in at most one household at a time.
- `marketing_consents`: can have gaps. A customer can have no consent row (see `consent`).
- `officer_branch_history`: an officer who left has no current branch row (their last row is closed).

Carried-over customers and officers have their full history, with their original dates.

## Segment

Segment values: retail, premier, private, small_business. Segment is taken from `customer_segment_history` on the metric's counting date (R9). `customers.segment_at_onboarding` is history and is not the current value.

## Age band

Age on a date is the number of whole years since `birth_date`. Someone born on 29 February has their birthday on 1 March in other years. Bands: under 30; 30 to 44; 45 to 59; 60 and over. Age is taken on the metric's counting date (R9). Birth date is used only through the age band and is never returned (R16).

## Households

`households` holds a `household_name` label such as "HH-004821" (text in data, R21). Membership comes from `household_members` valid on the counting date (R9).

## Pitfalls

- Treating `valid_to` as inclusive. It is exclusive: on the change date the new row applies.
- Assuming every customer has a household or a consent row.
- Using the current segment for a past date, or the onboarding segment.
- Computing age on a date other than the counting date.
- Treating a 29 February birthday as falling on 28 February in non-leap years. It falls on 1 March.
