- `applications_decided.m24_withdrawals` (number): M24 Withdrawals. Definition: withdrawn applications. Counted by: withdrawal date (decision_date of the withdrawn row) (R9). [T45] [T78] [T102] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T75] [T76] Not defined: branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m24_customers gives that count.
- `applications_decided.m25_median_days_to_decision` (number): M25 Median days to decision. Definition: median of decision_date minus received_date (days) over decided (approved or declined) applications; with an even count the two middle values are averaged (R23, percentile_cont 0.5). Counted by: decision_date (R9). [T45] [T78] [T103] R23. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T75] [T76] Not defined: branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m25_customers gives that count.
- `applications_decided.m26_pull_through_rate` (number): M26 Pull-through rate. Definition: of approved applications, the share with a loan originated by 2026-09-30, as a percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged and are left out. Counted by: decision_date (R9). [T45] [T78] [T103] [T81] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T75] [T76] Not defined: branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m26_customers gives that count.
- `applications_decided.r15_m20_customers` (number): R15 helper for M20, not a metric: the number of distinct customers, in any role, on the records of M20's population that enter the row; the population is the applicants of the decided (approved or declined) applications. [T11] then show no total row. A value of 0 means the group has no records of M20's population, so it is not a row (R25, R15).
- `applications_decided.r15_m21_customers` (number): R15 helper for M21, not a metric: the number of distinct customers, in any role, on the records of M21's population that enter the row; the population is the applicants of the approved applications. [T11] then show no total row. A value of 0 means the group has no records of M21's population, so it is not a row (R25, R15).
- `applications_decided.r15_m22_customers` (number): R15 helper for M22, not a metric: the number of distinct customers, in any role, on the records of M22's population that enter the row; the population is the applicants of the decided applications (M20, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M22's population, so it is not a row (R25, R15).
- `applications_decided.r15_m23_customers` (number): R15 helper for M23, not a metric: the number of distinct customers, in any role, on the records of M23's population that enter the row; the population is the applicants of the decided applications (M20, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M23's population, so it is not a row (R25, R15).
- `applications_decided.r15_m24_customers` (number): R15 helper for M24, not a metric: the number of distinct customers, in any role, on the records of M24's population that enter the row; the population is the applicants of the withdrawn applications. [T11] then show no total row. A value of 0 means the group has no records of M24's population, so it is not a row (R25, R15).
- `applications_decided.r15_m25_customers` (number): R15 helper for M25, not a metric: the number of distinct customers, in any role, on the records of M25's population that enter the row; the population is the applicants of the decided applications the median is taken over. [T11] then show no total row. A value of 0 means the group has no records of M25's population, so it is not a row (R25, R15).
- `applications_decided.r15_m26_customers` (number): R15 helper for M26, not a metric: the number of distinct customers, in any role, on the records of M26's population that enter the row; the population is the applicants of the judged approvals (decision_date on or before 2026-08-01, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M26's population, so it is not a row (R25, R15).

### Dimensions

- `applications_decided.decision_date` (time): loan_applications.decision_date: the decision date for approved/declined rows (M20-M23, M25, M26) and the withdrawal date for withdrawn rows (M24). The date these metrics are counted by (R9). [T29] [T30] [T33]
- `applications_decided.fiscal_year` (number): Fiscal year of decision_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M20-M26. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `applications_decided.fiscal_quarter` (number): Fiscal quarter (1-4) of decision_date, from fiscal_calendar (R7); [T23] Allowed for M20-M26. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `applications_decided.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of decision_date, from fiscal_calendar (R7); [T23] Allowed for M20-M26. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `applications_decided.product_code` (string): Product code (product applied for). Product dimension. Allowed for M19-M26.
- `applications_decided.product_name` (string): Product name (product applied for); same grouping as product_code. Allowed for M19-M26.
- `applications_decided.product_family` (string): [T52] Allowed for M19-M26.
- `applications_decided.currency_code` (string): Currency (CAD, USD): the application's currency. [T51] this only groups or filters. Allowed for M19-M26.
- `applications_decided.region_code` (string): Region: province/territory code of the current address (valid_to null) of the applicant (the application's own customer) (R8, R11); [T43] Allowed for M19-M26.
- `applications_decided.region_name` (string): Region name (province/territory) of the current address of the applicant (the application's own customer) (R8, R11); same grouping as region_code. Allowed for M19-M26.
- `applications_decided.segment` (string): Segment (retail, premier, private, small_business) of the applicant (the application's own customer) from customer_segment_history valid on decision_date (withdrawal date for withdrawals) (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M19-M26.
- `applications_decided.channel` (string): Application channel (branch, online, broker). Allowed for M19-M26.

## Cube `applications_received`

Loan applications by received_date, excluding test customers (R3). Holds M19. No age band dimension (R17). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `applications_received.m19_applications_received` (number): M19 Applications received. Definition: number of applications. Counted by: received_date (R9). [T45] [T78] [T102] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T75] [T76] Not defined: branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m19_customers gives that count.
- `applications_received.r15_m19_customers` (number): R15 helper for M19, not a metric: the number of distinct customers, in any role, on the records of M19's population that enter the row; the population is the applicants of the applications received. [T11] then show no total row. A value of 0 means the group has no records of M19's population, so it is not a row (R25, R15).

### Dimensions

- `applications_received.received_date` (time): Date the application was received: the date M19 is counted by (R9). [T29] [T30] [T33]
- `applications_received.fiscal_year` (number): Fiscal year of received_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M19. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `applications_received.fiscal_quarter` (number): Fiscal quarter (1-4) of received_date, from fiscal_calendar (R7); [T23] Allowed for M19. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `applications_received.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of received_date, from fiscal_calendar (R7); [T23] Allowed for M19. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `applications_received.product_code` (string): Product code (product applied for). Product dimension. Allowed for M19-M26.
- `applications_received.product_name` (string): Product name (product applied for); same grouping as product_code. Allowed for M19-M26.
- `applications_received.product_family` (string): [T52] Allowed for M19-M26.
- `applications_received.currency_code` (string): Currency (CAD, USD): the application's currency. [T51] this only groups or filters. Allowed for M19-M26.
- `applications_received.region_code` (string): Region: province/territory code of the current address (valid_to null) of the applicant (the application's own customer) (R8, R11); [T43] Allowed for M19-M26.
- `applications_received.region_name` (string): Region name (province/territory) of the current address of the applicant (the application's own customer) (R8, R11); same grouping as region_code. Allowed for M19-M26.
- `applications_received.segment` (string): Segment (retail, premier, private, small_business) of the applicant (the application's own customer) from customer_segment_history valid on received_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M19-M26.
- `applications_received.channel` (string): Application channel (branch, online, broker). Allowed for M19-M26.

## Cube `calls_per_active_customer`

Support calls (by call date, R24) and active customers (M49 population at month-end) side by side, each part classified on its own date (R9), excluding test customers (R3). Holds M55. Calendar month only. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `calls_per_active_customer.m55_calls_per_1000_active_customers` (number): M55 Calls per 1,000 active customers. Definition: M54 in a calendar month / M49 at that month-end, times 1,000. Counted by: calendar month (R9). [T45] calls classified by the caller on the call date, active customers by themselves on the month-end (R9, R11); [T81] Time grains: calendar month only (any other grain, including day, quarter, year and every fiscal grain, is not defined). [T13] [T15] [T96] [T79] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m55_customers gives that count.
- `calls_per_active_customer.r15_m55_customers` (number): R15 helper for M55, not a metric: the number of distinct customers, in any role, on the records of M55's population that enter the row; the population is the active customers at the month-end (M49, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M55's population, so it is not a row (R25, R15).

### Dimensions

- `calls_per_active_customer.period_date` (time): Call date (R24) for calls, snapshot month-end for active customers. Use month granularity only: M55 is defined only by calendar month. [T29] [T30] [T33]
- `calls_per_active_customer.region_code` (string): Region: province/territory code of the current address (valid_to null) of the customer (caller or active customer) (R8, R11); [T43] Allowed for M55.
- `calls_per_active_customer.region_name` (string): Region name (province/territory) of the current address of the customer (caller or active customer) (R8, R11); same grouping as region_code. Allowed for M55.
- `calls_per_active_customer.segment` (string): Segment (retail, premier, private, small_business) of the customer from customer_segment_history valid on each part's own date (call date or month-end) (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M55.
- `calls_per_active_customer.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the customer: whole years since birth date on each part's own date (call date or month-end) (R9, R11); [T49] [T47] Allowed for M55.

## Cube `campaign_contacts`

Campaign contacts by contact_date, excluding test customers (R3), flagged for valid consent on the contact date (R19). Holds M58-M60. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `campaign_contacts.m58_campaign_contacts` (number): M58 Campaign contacts. Definition: contacts with valid consent on the contact date (R19). Counted by: contact_date (R9). [T45] [T89] R19: valid consent = a marketing_consents row with consent_given true valid on the contact date (R22). [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T106] [T79] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m58_customers gives that count.
- `campaign_contacts.m59_campaign_response_rate` (number): M59 Campaign response rate. Definition: responded / M58 (consented contacts only, R19), as a percentage. Counted by: contact_date (R9). [T45] [T89] R19: valid consent = a marketing_consents row with consent_given true valid on the contact date (R22); [T81] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T106] [T79] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m59_customers gives that count.
- `campaign_contacts.m60_consent_breaches` (number): M60 Consent breaches. Definition: contacts without valid consent on the contact date (no consent_given=true row valid that day, including no row or a withdrawal row). Counted by: contact_date (R9). [T45] [T89] R19: valid consent = a marketing_consents row with consent_given true valid on the contact date (R22). [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T106] [T79] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m60_customers gives that count.
- `campaign_contacts.r15_m58_customers` (number): R15 helper for M58, not a metric: the number of distinct customers, in any role, on the records of M58's population that enter the row; the population is the contacted customers with valid consent on the contact date (R19). [T11] then show no total row. A value of 0 means the group has no records of M58's population, so it is not a row (R25, R15).
- `campaign_contacts.r15_m59_customers` (number): R15 helper for M59, not a metric: the number of distinct customers, in any role, on the records of M59's population that enter the row; the population is the contacted customers with valid consent (M58, the denominator; R19). [T11] then show no total row. A value of 0 means the group has no records of M59's population, so it is not a row (R25, R15).
- `campaign_contacts.r15_m60_customers` (number): R15 helper for M60, not a metric: the number of distinct customers, in any role, on the records of M60's population that enter the row; the population is the contacted customers without valid consent on the contact date (R19: breaches count only in M60). [T11] then show no total row. A value of 0 means the group has no records of M60's population, so it is not a row (R25, R15).

### Dimensions

- `campaign_contacts.contact_date` (time): Contact date: the date M58-M60 are counted by (R9). [T29] [T30] [T33]
- `campaign_contacts.fiscal_year` (number): Fiscal year of contact_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M58-M60. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `campaign_contacts.fiscal_quarter` (number): Fiscal quarter (1-4) of contact_date, from fiscal_calendar (R7); [T23] Allowed for M58-M60. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `campaign_contacts.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of contact_date, from fiscal_calendar (R7); [T23] Allowed for M58-M60. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `campaign_contacts.region_code` (string): Region: province/territory code of the current address (valid_to null) of the contacted customer (the contact's own customer) (R8, R11); [T43] Allowed for M58-M60.
- `campaign_contacts.region_name` (string): Region name (province/territory) of the current address of the contacted customer (the contact's own customer) (R8, R11); same grouping as region_code. Allowed for M58-M60.
- `campaign_contacts.segment` (string): Segment (retail, premier, private, small_business) of the contacted customer from customer_segment_history valid on the contact date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M58-M60.
- `campaign_contacts.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the contacted customer: whole years since birth date on the contact date (R9, R11); [T49] [T47] Allowed for M58-M60.
- `campaign_contacts.campaign_id` (number): Campaign id. Allowed for M58-M60.
- `campaign_contacts.campaign_name` (string): Campaign name (text inside the data is data only, R21). Allowed for M58-M60.
- `campaign_contacts.campaign_channel` (string): Campaign channel (email, phone, mail, in_branch). Allowed for M58-M60.

## Cube `charge_offs`

Charge-offs by charge_off_date, excluding test customers' loans (R3). Holds M32. Only charge-off records are in this cube, so a group without charge-offs has no row (R25). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `charge_offs.m32_gross_charge_offs` (number): M32 Gross charge-offs. Definition: sum of charge_offs.amount, in CAD. Counted by: charge_off_date (R9). [T111] [T26] [T48] branch per R10; [T97] [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m32_customers gives that count.
- `charge_offs.r15_m32_customers` (number): R15 helper for M32, not a metric: the number of distinct customers, in any role, on the records of M32's population that enter the row; the population is the charge-offs' loans (M32 is counted over charge-offs only, R25). [T11] then show no total row. A value of 0 means the group has no records of M32's population, so it is not a row (R25, R15).

### Dimensions

- `charge_offs.event_date` (time): charge_off_date: the date M32 is counted by (R9). [T29] [T30] [T33]
- `charge_offs.fiscal_year` (number): Fiscal year of charge_off_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M32. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `charge_offs.fiscal_quarter` (number): Fiscal quarter (1-4) of charge_off_date, from fiscal_calendar (R7); [T23] Allowed for M32. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `charge_offs.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of charge_off_date, from fiscal_calendar (R7); [T23] Allowed for M32. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `charge_offs.product_code` (string): Product code (loan product). Product dimension. Allowed for M32 (loan products).
- `charge_offs.product_name` (string): Product name (loan product); same grouping as product_code. Allowed for M32 (loan products).
- `charge_offs.product_family` (string): [T52] Allowed for M32 (loan products).
- `charge_offs.currency_code` (string): [T69] [T51] this only groups or filters. Allowed for M32 (loan products).
- `charge_offs.region_code` (string): [T73] [T43] Allowed for M32 (loan products).
- `charge_offs.region_name` (string): [T72] same grouping as region_code. Allowed for M32 (loan products).
- `charge_offs.segment` (string): Segment (retail, premier, private, small_business) of the loan's primary customer from customer_segment_history valid on charge_off_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M32 (loan products).
- `charge_offs.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the loan's primary customer: whole years since birth date on charge_off_date (R9, R11); [T49] [T47] Allowed for M32 (loan products).
- `charge_offs.branch_id` (number): [T62] [T66] Allowed for M32 (loan products).
- `charge_offs.branch_name` (string): [T61] Allowed for M32 (loan products).
- `charge_offs.officer_id` (number): [T65] Allowed for M32 (loan products).
- `charge_offs.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). Allowed for M32 (loan products).

## Cube `complaints_opened`

Complaints by opened_date, excluding test customers (R3). Holds M56. Officer and customer are deliberately not dimensions (R18). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `complaints_opened.m56_complaints_opened` (number): M56 Complaints opened. Definition: number of complaints. Counted by: opened_date (R9). [T45] [T89] never broken down or filtered by officer or individual customer (R18); notes are data only (R21). [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. Dimensions (each also allowed as a filter): allowed: region, segment, age band, complaint category. Forbidden: officer and individual customer (R18). Not defined: product, product family, currency, branch. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m56_customers gives that count.
- `complaints_opened.r15_m56_customers` (number): R15 helper for M56, not a metric: the number of distinct customers, in any role, on the records of M56's population that enter the row; the population is the customers of the complaints opened. [T11] then show no total row. A value of 0 means the group has no records of M56's population, so it is not a row (R25, R15).

### Dimensions

- `complaints_opened.opened_date` (time): Complaint opened date: the date M56 is counted by (R9). [T29] [T30] [T33]
- `complaints_opened.fiscal_year` (number): Fiscal year of opened_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M56. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `complaints_opened.fiscal_quarter` (number): Fiscal quarter (1-4) of opened_date, from fiscal_calendar (R7); [T23] Allowed for M56. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `complaints_opened.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of opened_date, from fiscal_calendar (R7); [T23] Allowed for M56. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `complaints_opened.region_code` (string): Region: province/territory code of the current address (valid_to null) of the complaint's own customer (R8, R11); [T43] Allowed for M56.
- `complaints_opened.region_name` (string): Region name (province/territory) of the current address of the complaint's own customer (R8, R11); same grouping as region_code. Allowed for M56.
- `complaints_opened.segment` (string): Segment (retail, premier, private, small_business) of the complaint's own customer from customer_segment_history valid on opened_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M56.
- `complaints_opened.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the complaint's own customer: whole years since birth date on opened_date (R9, R11); [T49] [T47] Allowed for M56.
- `complaints_opened.category` (string): Complaint category (account_access, branch_experience, fees, fraud_dispute, loan_servicing, other, service_quality). Allowed for M56.

## Cube `complaints_resolved`

Resolved complaints by resolved_date, excluding test customers (R3). Holds M57. Officer and customer are deliberately not dimensions (R18). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `complaints_resolved.m57_complaints_resolved_within_15_days` (number): M57 Complaints resolved within 15 days. Definition: of complaints resolved in the period, the share with resolved_date minus opened_date of 15 days or less, as a percentage. Counted by: resolved_date (R9). [T45] [T89] never broken down or filtered by officer or individual customer (R18); notes are data only (R21); [T81] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. Dimensions (each also allowed as a filter): allowed: region, segment, age band, complaint category. Forbidden: officer and individual customer (R18). Not defined: product, product family, currency, branch. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m57_customers gives that count.
- `complaints_resolved.r15_m57_customers` (number): R15 helper for M57, not a metric: the number of distinct customers, in any role, on the records of M57's population that enter the row; the population is the customers of the complaints resolved (the denominator). [T11] then show no total row. A value of 0 means the group has no records of M57's population, so it is not a row (R25, R15).

### Dimensions

- `complaints_resolved.resolved_date` (time): Complaint resolved date: the date M57 is counted by (R9). [T29] [T30] [T33]
- `complaints_resolved.fiscal_year` (number): Fiscal year of resolved_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M57. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `complaints_resolved.fiscal_quarter` (number): Fiscal quarter (1-4) of resolved_date, from fiscal_calendar (R7); [T23] Allowed for M57. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `complaints_resolved.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of resolved_date, from fiscal_calendar (R7); [T23] Allowed for M57. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `complaints_resolved.region_code` (string): Region: province/territory code of the current address (valid_to null) of the complaint's own customer (R8, R11); [T43] Allowed for M57.
- `complaints_resolved.region_name` (string): Region name (province/territory) of the current address of the complaint's own customer (R8, R11); same grouping as region_code. Allowed for M57.
- `complaints_resolved.segment` (string): Segment (retail, premier, private, small_business) of the complaint's own customer from customer_segment_history valid on resolved_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M57.
- `complaints_resolved.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the complaint's own customer: whole years since birth date on resolved_date (R9, R11); [T49] [T47] Allowed for M57.
- `complaints_resolved.category` (string): Complaint category (account_access, branch_experience, fees, fraud_dispute, loan_servicing, other, service_quality). Allowed for M57.

## Cube `deposit_flows`

Posted deposit transactions (credits and debits) by txn_date, excluding test customers' accounts (R3). Holds M47. Interest paid on savings and GICs is a posted credit with description 'Interest' and is included. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `deposit_flows.m47_net_deposit_flow` (number): M47 Net deposit flow. Definition: M45 minus M46, in CAD. Counted by: txn_date (R9). [T112] [T116] [T26] [T80] [T88] population: posted credits and debits, so a group with either has a row; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T74] Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m47_customers gives that count.
- `deposit_flows.r15_m47_customers` (number): R15 helper for M47, not a metric: the number of distinct customers, in any role, on the records of M47's population that enter the row; the population is the accounts of the posted credits and debits. [T11] then show no total row. A value of 0 means the group has no records of M47's population, so it is not a row (R25, R15).

### Dimensions

- `deposit_flows.txn_date` (time): Transaction date: the date M47 is counted by (R9). [T29] [T30] [T33]
- `deposit_flows.fiscal_year` (number): [T109] [T57] Allowed for M47. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_flows.fiscal_quarter` (number): [T108] [T23] Allowed for M47. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_flows.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; [T107] [T23] Allowed for M47. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_flows.product_code` (string): Product code (deposit product). Product dimension. Allowed for M47 (deposit products).
- `deposit_flows.product_name` (string): Product name (deposit product); same grouping as product_code. Allowed for M47 (deposit products).
- `deposit_flows.product_family` (string): [T52] Allowed for M47 (deposit products).
- `deposit_flows.currency_code` (string): [T85] [T51] this only groups or filters. Allowed for M47 (deposit products).
- `deposit_flows.region_code` (string): [T93] [T43] Allowed for M47 (deposit products).
- `deposit_flows.region_name` (string): [T92] same grouping as region_code. Allowed for M47 (deposit products).
- `deposit_flows.segment` (string): [T113] on a change date the new row applies). segment_at_onboarding is not used. Allowed for M47 (deposit products).
- `deposit_flows.age_band` (string): [T104] [T49] [T47] Allowed for M47 (deposit products).
- `deposit_flows.branch_id` (number): [T84] Allowed for M47 (deposit products).
- `deposit_flows.branch_name` (string): [T83] Allowed for M47 (deposit products).

## Cube `deposit_inflows`

Posted credit transactions by txn_date, excluding test customers' accounts (R3). Holds M45. Interest paid on savings and GICs is a posted credit with description 'Interest' and is included. Only posted credits are in this cube, so a group without them has no row (R25). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `deposit_inflows.m45_deposit_inflows` (number): M45 Deposit inflows. Definition: sum of posted credit transactions, interest credits included, in CAD. Counted by: txn_date (R9). [T112] [T116] [T26] [T80] [T88] [T97] [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T74] Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m45_customers gives that count.
- `deposit_inflows.r15_m45_customers` (number): R15 helper for M45, not a metric: the number of distinct customers, in any role, on the records of M45's population that enter the row; the population is the accounts of the posted credits (M45 is counted over posted credits only, R25). [T11] then show no total row. A value of 0 means the group has no records of M45's population, so it is not a row (R25, R15).

### Dimensions

- `deposit_inflows.txn_date` (time): Transaction date: the date M45 is counted by (R9). [T29] [T30] [T33]
- `deposit_inflows.fiscal_year` (number): [T109] [T57] Allowed for M45. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_inflows.fiscal_quarter` (number): [T108] [T23] Allowed for M45. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_inflows.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; [T107] [T23] Allowed for M45. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_inflows.product_code` (string): Product code (deposit product). Product dimension. Allowed for M45 (deposit products).
- `deposit_inflows.product_name` (string): Product name (deposit product); same grouping as product_code. Allowed for M45 (deposit products).
- `deposit_inflows.product_family` (string): [T52] Allowed for M45 (deposit products).
- `deposit_inflows.currency_code` (string): [T85] [T51] this only groups or filters. Allowed for M45 (deposit products).
- `deposit_inflows.region_code` (string): [T93] [T43] Allowed for M45 (deposit products).
- `deposit_inflows.region_name` (string): [T92] same grouping as region_code. Allowed for M45 (deposit products).
- `deposit_inflows.segment` (string): [T113] on a change date the new row applies). segment_at_onboarding is not used. Allowed for M45 (deposit products).
- `deposit_inflows.age_band` (string): [T104] [T49] [T47] Allowed for M45 (deposit products).
- `deposit_inflows.branch_id` (number): [T84] Allowed for M45 (deposit products).
- `deposit_inflows.branch_name` (string): [T83] Allowed for M45 (deposit products).

## Cube `deposit_outflows`

Posted debit transactions by txn_date, excluding test customers' accounts (R3). Holds M46. Only posted debits are in this cube, so a group without them has no row (R25). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `deposit_outflows.m46_deposit_outflows` (number): M46 Deposit outflows. Definition: sum of posted debit transactions, in CAD. Counted by: txn_date (R9). [T112] [T116] [T26] [T80] [T88] [T97] [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T74] Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m46_customers gives that count.
- `deposit_outflows.r15_m46_customers` (number): R15 helper for M46, not a metric: the number of distinct customers, in any role, on the records of M46's population that enter the row; the population is the accounts of the posted debits (M46 is counted over posted debits only, R25). [T11] then show no total row. A value of 0 means the group has no records of M46's population, so it is not a row (R25, R15).

### Dimensions

- `deposit_outflows.txn_date` (time): Transaction date: the date M46 is counted by (R9). [T29] [T30] [T33]
- `deposit_outflows.fiscal_year` (number): [T109] [T57] Allowed for M46. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_outflows.fiscal_quarter` (number): [T108] [T23] Allowed for M46. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_outflows.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; [T107] [T23] Allowed for M46. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `deposit_outflows.product_code` (string): Product code (deposit product). Product dimension. Allowed for M46 (deposit products).
- `deposit_outflows.product_name` (string): Product name (deposit product); same grouping as product_code. Allowed for M46 (deposit products).
- `deposit_outflows.product_family` (string): [T52] Allowed for M46 (deposit products).
- `deposit_outflows.currency_code` (string): [T85] [T51] this only groups or filters. Allowed for M46 (deposit products).
- `deposit_outflows.region_code` (string): [T93] [T43] Allowed for M46 (deposit products).
- `deposit_outflows.region_name` (string): [T92] same grouping as region_code. Allowed for M46 (deposit products).
- `deposit_outflows.segment` (string): [T113] on a change date the new row applies). segment_at_onboarding is not used. Allowed for M46 (deposit products).
- `deposit_outflows.age_band` (string): [T104] [T49] [T47] Allowed for M46 (deposit products).
- `deposit_outflows.branch_id` (number): [T84] Allowed for M46 (deposit products).
- `deposit_outflows.branch_name` (string): [T83] Allowed for M46 (deposit products).

## Cube `deposit_snapshot_holders`

Holders (primary and joint) of active deposit accounts (status open, balance > 0) per month-end, excluding test customers (R3). Holds M42; each customer classified by their own attributes (R11). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

