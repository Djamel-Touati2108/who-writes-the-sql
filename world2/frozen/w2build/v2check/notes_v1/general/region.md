---
id: region
title: Region is the current address province (R8)
type: rule
related: [history-intervals, attribution-and-counting, tables-customer, tables-reference]
---

# Region is the current address province (R8)

**R8.** A customer's region is the province of their current address: the `addresses` row whose `valid_to` is null. `customers.province_at_onboarding` is history and is not region.

Every customer has exactly one current address (R22), so each customer has exactly one region.

The 13 provinces and territories (from `provinces`): AB Alberta, BC British Columbia, MB Manitoba, NB New Brunswick, NL Newfoundland and Labrador, NS Nova Scotia, NT Northwest Territories, NU Nunavut, ON Ontario, PE Prince Edward Island, QC Quebec, SK Saskatchewan, YT Yukon. The bank's branches sit in 9 of them.

## How region is used in metrics

- Region is always the current one, even for past periods. Unlike segment and age band, it is not taken on the metric's date.
- Which customer's region applies follows R11 (see `attribution-and-counting`): amounts and counts of loans, accounts, installments or events use the primary customer; customer counts use each customer's own region; applications, calls, complaints, contacts and new customers use their own customer.

## Pitfalls

- Using `province_at_onboarding`.
- Using the address valid on the metric's date. R8 says current.
- Using a branch's `province_code` as the customer's region. Branch and region are separate dimensions.
- Selecting `street_line`, which is a personal column (R16). Only `province_code` is needed.
