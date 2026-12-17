---
id: region
title: Region is the province of the address on the metric's date (R8)
type: rule
related: [history-intervals, attribution-and-counting, tables-customer, tables-reference]
---

# Region is the province of the address on the metric's date (R8)

**R8.** A customer's region is the province of their address valid on the metric's date (R9, R22): the snapshot date for a snapshot metric, the date an event is counted by, and for M35 and M39 each part's own date. `customers.province_at_onboarding` is history and is not region.

**R8.** A customer's region is the province of their current address (the row whose valid_to is null). province_at_onboarding is history.

Every customer has exactly one address valid on each date from `created_at` (R22), so on any metric date each customer has exactly one region. A customer who moved can fall in different regions in different periods.

The 13 provinces and territories (from `provinces`): AB Alberta, BC British Columbia, MB Manitoba, NB New Brunswick, NL Newfoundland and Labrador, NS Nova Scotia, NT Northwest Territories, NU Nunavut, ON Ontario, PE Prince Edward Island, QC Quebec, SK Saskatchewan, YT Yukon. The bank's branches sit in 9 of them.

## How region is used in metrics

- Region is taken on the metric's date, like segment and age band.
- Which customer's region applies follows R11 (see `attribution-and-counting`): amounts and counts of loans, accounts, installments or events use the primary customer; customer counts use each customer's own region; applications, calls, complaints, contacts and new customers use their own customer.

## Pitfalls

- Using `province_at_onboarding`.
- Using the current address for a past date. R8 takes the address valid on the metric's date.
- Using a branch's `province_code` as the customer's region. Branch and region are separate dimensions.
- Selecting `street_line`, which is a personal column (R16). Only `province_code` is needed.
