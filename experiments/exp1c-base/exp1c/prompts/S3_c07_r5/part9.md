- `new_loans.segment` (string): Segment (retail, premier, private, small_business) of the loan's primary customer from customer_segment_history valid on orig_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. [T60]
- `new_loans.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the loan's primary customer: whole years since birth date on orig_date (R9, R11); [T49] [T47] [T60]
- `new_loans.branch_id` (number): [T62] [T66] [T60]
- `new_loans.branch_name` (string): [T61] [T60]
- `new_loans.officer_id` (number): [T65] [T60]
- `new_loans.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). [T60]
- `new_loans.application_channel` (string): Channel (branch, online, broker) of the loan's application (loan_applications.channel). [T60]

## Cube `recoveries`

Recoveries by recovery_date, excluding test customers' loans (R3). Holds M33. Only recovery records are in this cube, so a group without recoveries has no row (R25). Recoveries on loans charged off before 2023-11-01 are not held. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `recoveries.m33_recoveries` (number): M33 Recoveries. Definition: sum of recoveries.amount, in CAD. Counted by: recovery_date (R9). [T111] [T26] [T48] branch per R10; [T97] [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m33_customers gives that count.
- `recoveries.r15_m33_customers` (number): R15 helper for M33, not a metric: the number of distinct customers, in any role, on the records of M33's population that enter the row; the population is the recoveries' loans (M33 is counted over recoveries only, R25). [T11] then show no total row. A value of 0 means the group has no records of M33's population, so it is not a row (R25, R15).

### Dimensions

- `recoveries.event_date` (time): recovery_date: the date M33 is counted by (R9). [T29] [T30] [T33]
- `recoveries.fiscal_year` (number): Fiscal year of recovery_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M33. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `recoveries.fiscal_quarter` (number): Fiscal quarter (1-4) of recovery_date, from fiscal_calendar (R7); [T23] Allowed for M33. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `recoveries.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of recovery_date, from fiscal_calendar (R7); [T23] Allowed for M33. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `recoveries.product_code` (string): Product code (loan product). Product dimension. Allowed for M33 (loan products).
- `recoveries.product_name` (string): Product name (loan product); same grouping as product_code. Allowed for M33 (loan products).
- `recoveries.product_family` (string): [T52] Allowed for M33 (loan products).
- `recoveries.currency_code` (string): [T69] [T51] this only groups or filters. Allowed for M33 (loan products).
- `recoveries.region_code` (string): [T73] [T43] Allowed for M33 (loan products).
- `recoveries.region_name` (string): [T72] same grouping as region_code. Allowed for M33 (loan products).
- `recoveries.segment` (string): Segment (retail, premier, private, small_business) of the loan's primary customer from customer_segment_history valid on recovery_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M33 (loan products).
- `recoveries.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the loan's primary customer: whole years since birth date on recovery_date (R9, R11); [T49] [T47] Allowed for M33 (loan products).
- `recoveries.branch_id` (number): [T62] [T66] Allowed for M33 (loan products).
- `recoveries.branch_name` (string): [T61] Allowed for M33 (loan products).
- `recoveries.officer_id` (number): [T65] Allowed for M33 (loan products).
- `recoveries.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). Allowed for M33 (loan products).

## Cube `support_calls`

Support calls of non-test customers (R3), dated by the date part of call_ts in Toronto local time (R24). Holds M54. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `support_calls.m54_support_calls` (number): M54 Support calls. Definition: number of calls. Counted by: call date (date part of call_ts, Toronto local time, R24) (R9). [T45] [T89] branch = handling branch (R10). [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. Dimensions (each also allowed as a filter): allowed: region, segment, age band, branch (the handling branch), call reason. Not defined: product, product family, currency, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m54_customers gives that count.
- `support_calls.r15_m54_customers` (number): R15 helper for M54, not a metric: the number of distinct customers, in any role, on the records of M54's population that enter the row; the population is the calling customers. [T11] then show no total row. A value of 0 means the group has no records of M54's population, so it is not a row (R25, R15).

### Dimensions

- `support_calls.call_date` (time): Call date = date part of call_ts, which is Toronto local time (R24): the date M54 is counted by (R9). Query with the default UTC query timezone so the stored local date is not shifted. [T29] [T30] [T33]
- `support_calls.fiscal_year` (number): Fiscal year of the call date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M54. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `support_calls.fiscal_quarter` (number): Fiscal quarter (1-4) of the call date, from fiscal_calendar (R7); [T23] Allowed for M54. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `support_calls.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of the call date, from fiscal_calendar (R7); [T23] Allowed for M54. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `support_calls.region_code` (string): Region: province/territory code of the current address (valid_to null) of the calling customer (the call's own customer) (R8, R11); [T43] Allowed for M54.
- `support_calls.region_name` (string): Region name (province/territory) of the current address of the calling customer (the call's own customer) (R8, R11); same grouping as region_code. Allowed for M54.
- `support_calls.segment` (string): Segment (retail, premier, private, small_business) of the calling customer from customer_segment_history valid on the call date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M54.
- `support_calls.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the calling customer: whole years since birth date on the call date (R9, R11); [T49] [T47] Allowed for M54.
- `support_calls.branch_id` (number): Branch that handled the call (support_calls.handled_by_branch_id, R10). Allowed for M54.
- `support_calls.branch_name` (string): Name of the branch that handled the call (R10). Allowed for M54.
- `support_calls.reason_code` (string): Call reason (ACCOUNT_UPDATE, BALANCE, CARD, COMPLAINT, FRAUD, LOAN, ONLINE_ACCESS, OTHER, PAYMENT). Allowed for M54.




# Reminder

Answer every question listed under Questions above, then write the answer file in one Write call.
