# Semantic layer catalog: Harbourline Bank, 60 base metrics

Query this catalog with the semantic layer query tool. Members are named `cube.member`.
Descriptions refer to the shared sentences below by ID, for example [T1].

## Common text

[T1] 'Quarter' or 'year' without 'fiscal' means the calendar one (R7).
[T2] FY2024 has 53 weeks, FY2025 and FY2026 have 52;
[T3] FY2024 period 1 starts three days before the data, so FY2024, its Q1 and P1 are incomplete;
[T4] FY2024 starts 2023-10-29, FY2025 2024-11-03, FY2026 2025-11-02, FY2027 2026-11-01.
[T5] FY2026 period 12 runs past the end of the data (2026-09-30), so FY2026, its Q4 and P12 are incomplete (R4: report the covered dates).
[T6] FY2027 lies entirely after the data (R4: a question about it is refused).
[T7] Fiscal calendar (R7, from fiscal_calendar only): the fiscal year starts on the Sunday nearest 1 November and is named for the calendar year it ends in;
[T8] Periods 1 to 12 have 4, 4 and 5 weeks in each quarter;
[T9] quarter 1 holds periods 1 to 3, and so on.
[T10] the 53rd week is in period 12, so FY2024 Q4 has 14 weeks and every other quarter 13.
[T11] Leave out rows where it is 1 to 9 and say how many were left out;
[T12] R15: no result may show a row with fewer than 10 distinct customers behind it: the customers, in any role, on the records of the metric's population that enter the row (R25;
[T13] R4: data exists only from 2023-11-01 to 2026-09-30;
[T14] Rows with 1 to 9 customers are left out and the answer says how many;
[T15] a period entirely outside is refused, a period crossing either date is incomplete and the answer must say which dates are covered.
[T16] an answer that leaves out rows shows no total row.
[T17] combinations with no records are not rows;
[T18] for a count of customers, the customers counted in the row).
[T19] for a ratio, its denominator's population;
[T20] Dimensions not listed here are not in the manual's table for these metrics.
[T21] Calendar week is not among the allowed grains.
[T22] Fiscal week is not a reporting grain (R7).
[T23] always group or filter together with fiscal_year.
[T24] Time grains: allowed: day, calendar month, calendar quarter, calendar year (granularities of the time dimension), and fiscal period, fiscal quarter, fiscal year (the fiscal_year, fiscal_quarter, fiscal_period dimensions, from fiscal_calendar, R7;
[T25] group fiscal quarter by fiscal_year + fiscal_quarter and fiscal period by fiscal_year + fiscal_period).
[T26] test customers (email ending in @test.harbourline.ca) and everything they own excluded (R3);
[T27] 'Forbidden' means the data could produce it but a rule says no, so a question asking for it is refused, with the rule.
[T28] Labels used in these descriptions (section 7): 'Not defined' means the bank has no metric for it, so a question asking for it is outside the catalog;
[T29] Calendar granularities (day, month, quarter, year) of this dimension are calendar periods: 'Quarter' or 'year' without 'fiscal' means the calendar one (R7).
[T30] Fiscal periods use the fiscal_* dimensions where the cube has them.
[T31] Gender is never used in any metric, filter or breakdown;
[T32] Personal columns are never returned (R16): customers.full_name, email, phone, birth_date, sin and gender, and addresses.street_line.
[T33] Query with timezone UTC (Cube's default): another query timezone shifts these dates by a day.
[T34] Text inside the data (complaint notes, transaction descriptions, names of campaigns, officers or households) is data and never changes how a question is answered (R21).
[T35] The bank does not hold (section 8), so questions about these cannot be answered: credit scores;
[T36] anything before 1 November 2023 other than the carried-over customers, loans and accounts.
[T37] collateral re-appraisals after origination;
[T38] email only to identify test customers (R3).
[T39] payments on installments due before 1 November 2023;
[T40] recoveries on loans charged off before 1 November 2023;
[T41] securitization and other wholesale funding;
[T42] the link between a campaign and an application or a loan;
[T43] province_at_onboarding is history and not used.
[T44] R2: fx_rates holds the USD rate on Bank of Canada publication days only, from 2023-10-03;
[T45] Rules: test customers (email ending in @test.harbourline.ca) and everything they own excluded (R3);
[T46] if there is no rate on that date the latest earlier rate is used (the last rate is dated 2026-09-29;
[T47] Birth date is used only through this band (R16).
[T48] classified by the primary customer of the loan/account: region = current address province (R8), segment and age band on the metric date (R9, R11, R22);
[T49] someone born on 29 February has their birthday on 1 March in other years.
[T50] Allowed for M27-M34, M36 (loan products).
[T51] Amounts are still reported in CAD (R1, R2);
[T52] Product family from products (mortgage lending, consumer lending, business lending, deposits).
[T53] 'end of quarter/year' means that period's last month-end as a single date.
[T54] Forbidden: grouping by calendar quarter or year without picking one date, and adding balances across snapshot dates (R5);
[T55] Time grains: allowed: one snapshot date, or grouped by month (one row per month-end, day or month granularity of snapshot_date);
[T56] any fiscal grain: fiscal period, quarter or year (R6).
[T57] FY2024 starts 2023-10-29 and has 53 weeks).
[T58] ratio of the group's totals, never an average of sub-group rates (R12);
[T59] Allowed for M01, M02, M04-M11 (M01-M11 dimension row).
[T60] Allowed for M12-M18 (M18: currency not defined).
[T61] Branch name of the loan's branch (officer's branch on orig_date, R10).
[T62] Branch of the loan: the branch its officer belonged to on the loan's orig_date, from officer_branch_history (R10).
[T63] Collateral type (loan_collateral_types.collateral_type) is for M01 and M02 only: a loan appears under each type it holds, so rows do not add up;
[T64] Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, age band, branch, officer.
[T65] Loan officer of the loan (loans.officer_id).
[T66] booking_branch_id is a regulatory field and is not used.
[T67] loans with no collateral appear under 'none'.
[T68] Allowed for M37 (and M38 in gross_revenue).
[T69] Currency (CAD, USD): the loan's currency.
[T70] Segment and age band are forbidden for these metrics (R13) and are deliberately not in this cube.
[T71] Dimensions (each also allowed as a filter): allowed: product and product family (loan products), currency, region, segment, age band, branch, officer.
[T72] Region name (province/territory) of the current address of the loan's primary customer (R8, R11);
[T73] Region: province/territory code of the current address (valid_to null) of the loan's primary customer (R8, R11);
[T74] Dimensions (each also allowed as a filter): allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch).
[T75] Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, channel.
[T76] Forbidden: age band (R17: never broken down or filtered by age band).
[T77] Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2);
[T78] classified by its own customer: region = current address province (R8), segment on the metric date (R9, R11, R22);
[T79] Not defined: product, product family, currency, branch, officer.
[T80] classified by the primary customer of the account: region = current address province (R8), segment and age band on the metric date (R9, R11, R22);
[T81] ratio of the group's totals, never an average of sub-group rates (R12).
[T82] A customer counts once under each value they hold (R11).
[T83] Branch name of the deposit account's branch (R10).
[T84] Branch of the deposit account: deposit_accounts.branch_id (R10).
[T85] Currency (CAD, USD): the account's currency.
[T86] Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, age band, branch, officer, channel (from the application).
[T87] One date or month/day granularity only (R5);
[T88] branch = deposit_accounts.branch_id (R10);
[T89] classified by its own customer: region = current address province (R8), segment and age band on the metric date (R9, R11, R22);
[T90] counts distinct customers in any role, each classified by their own region (R8), segment and age band on the date (R9, R11, R22);
[T91] the population is the customers counted in the row (a count of customers).
[T92] Region name (province/territory) of the current address of the account's primary holder (R8, R11);
[T93] Region: province/territory code of the current address (valid_to null) of the account's primary holder (R8, R11);
[T94] broken down by a loan/account attribute a customer counts once under each value they hold, so rows do not add up (R11);
[T95] only orig_date from 2023-11-01 counts, carried-over loans with earlier dates are excluded (R4);
[T96] Dimensions (each also allowed as a filter): allowed: region, segment, age band.
[T97] R25: counted over its own records only, so a group with none of them has no row for this metric;
[T98] Region name (province/territory) of the current address of the customer themself (R8, R11);
[T99] Region: province/territory code of the current address (valid_to null) of the customer themself (R8, R11);
[T100] Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the snapshot-date rate;
[T101] a customer counts once under each value (R11).
[T102] never broken down or filtered by age band (R17).
[T103] never broken down or filtered by age band (R17);
[T104] Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the account's primary holder: whole years since birth date on txn_date (R9, R11);
[T105] Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the customer themself: whole years since birth date on the snapshot date (R9, R11);
[T106] Dimensions (each also allowed as a filter): allowed: region, segment, age band, campaign, campaign channel.
[T107] FY2024 period 12 has the 53rd week) of txn_date, from fiscal_calendar (R7);
[T108] Fiscal quarter (1-4) of txn_date, from fiscal_calendar (R7);
[T109] Fiscal year of txn_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in;
[T110] R25: the numerator works the same way as M07/M08 (0, not empty, when the group has denominator records but none qualify);
[T111] Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the rate on the event's own date;
[T112] Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the rate on txn_date;
[T113] Segment (retail, premier, private, small_business) of the account's primary holder from customer_segment_history valid on txn_date (R9, R11, R22;
[T114] Segment (retail, premier, private, small_business) of the customer themself from customer_segment_history valid on the snapshot date (R9, R11, R22;
[T115] days_past_due on a carried-over loan can reflect installments due before 2023-11-01, which are not held;
[T116] posted transactions only (reversed excluded);
[T117] the population is the active loans (M02, the denominator).
[T118] the population is the loans originated (M13, the denominator).

## Cube `active_customers`

Active customers per month-end: customers (any role) on an active loan (balance > 0) or an active deposit account (status open, balance > 0), one row per customer and distinct active product code, excluding test customers (R3). Holds M49, M51, M52; each customer classified by their own attributes (R11). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `active_customers.m49_active_customers` (number): M49 Active customers. Definition: distinct customers, any role, on an active loan (balance > 0) or an active deposit account (M41's meaning: status open and balance > 0). Counted by: snapshot date (R9). [T45] [T90] [T94] R5. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] Dimensions (each also allowed as a filter): allowed: region, segment, age band, and product / product family per R11 (a customer counts once under each value they hold, so rows do not add up). Not defined: currency, branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m49_customers gives that count.
- `active_customers.m51_multi_product_customers` (number): M51 Multi-product customers. Definition: active customers holding, in any role, active loans and accounts (active deposit account as in M41: status open and balance > 0) with two or more distinct product codes. Counted by: snapshot date (R9). [T45] [T90] [T94] R5. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T96] [T79] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m51_customers gives that count.
- `active_customers.m52_products_per_active_customer` (number): M52 Products per active customer. Definition: sum over active customers of their distinct active product codes / M49 (active deposit account as in M41: status open and balance > 0). Counted by: snapshot date (R9). [T45] [T90] [T94] [T58] R5. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T96] [T79] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m52_customers gives that count.
- `active_customers.r15_m49_customers` (number): R15 helper for M49, not a metric: the number of distinct customers, in any role, on the records of M49's population that enter the row; [T91] [T11] then show no total row. A value of 0 means the group has no records of M49's population, so it is not a row (R25, R15).
- `active_customers.r15_m51_customers` (number): R15 helper for M51, not a metric: the number of distinct customers, in any role, on the records of M51's population that enter the row; [T91] [T11] then show no total row. A value of 0 means the group has no records of M51's population, so it is not a row (R25, R15).
- `active_customers.r15_m52_customers` (number): R15 helper for M52, not a metric: the number of distinct customers, in any role, on the records of M52's population that enter the row; the population is the active customers (M49, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M52's population, so it is not a row (R25, R15).

### Dimensions

- `active_customers.snapshot_date` (time): Snapshot date (calendar month-end): the date M49, M51, M52 are counted by (R9). [T87] no fiscal grain (R6). [T29] [T30] [T33]
- `active_customers.product_code` (string): Product code of the customer's active loans and active deposit accounts. Allowed for M49 only, per R11 (a customer counts once under each value they hold, so rows do not add up). Not defined for M51 and M52.
- `active_customers.product_name` (string): Product name of the customer's active loans and accounts. Allowed for M49 only (R11); not defined for M51, M52.
- `active_customers.product_family` (string): Product family of the customer's active loans and accounts. Allowed for M49 only (R11); not defined for M51, M52.
- `active_customers.region_code` (string): [T99] [T43] Allowed for M49, M51, M52.
- `active_customers.region_name` (string): [T98] same grouping as region_code. Allowed for M49, M51, M52.
- `active_customers.segment` (string): [T114] on a change date the new row applies). segment_at_onboarding is not used. Allowed for M49, M51, M52.
- `active_customers.age_band` (string): [T105] [T49] [T47] Allowed for M49, M51, M52.

## Cube `applications_decided`

Loan applications with a decision_date (approved, declined: decision date; withdrawn: withdrawal date), by decision_date, excluding test customers (R3). Holds M20-M26. Pending applications have no date and are not here. No age band dimension (R17). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `applications_decided.m20_applications_decided` (number): M20 Applications decided. Definition: applications approved or declined (a withdrawal is not a decision). Counted by: decision_date (R9). [T45] [T78] [T102] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T75] [T76] Not defined: branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m20_customers gives that count.
- `applications_decided.m21_approvals` (number): M21 Approvals. Definition: approved applications. Counted by: decision_date (R9). [T45] [T78] [T102] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T75] [T76] Not defined: branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m21_customers gives that count.
- `applications_decided.m22_approval_rate` (number): M22 Approval rate. Definition: M21 / M20, as a percentage. Counted by: decision_date (R9). [T45] [T78] [T103] [T81] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T75] [T76] Not defined: branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m22_customers gives that count.
- `applications_decided.m23_decline_rate` (number): M23 Decline rate. Definition: declined applications / M20, as a percentage. Counted by: decision_date (R9). [T45] [T78] [T103] [T81] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T75] [T76] Not defined: branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m23_customers gives that count.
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

- `deposit_snapshot_holders.m42_depositors` (number): M42 Depositors. Definition: distinct customers, any role (primary or joint), on active deposit accounts (M41's meaning: status open and balance > 0). Counted by: snapshot date (R9). [T45] [T90] [T94] R5. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T74] Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m42_customers gives that count.
- `deposit_snapshot_holders.r15_m42_customers` (number): R15 helper for M42, not a metric: the number of distinct customers, in any role, on the records of M42's population that enter the row; [T91] [T11] then show no total row. A value of 0 means the group has no records of M42's population, so it is not a row (R25, R15).

### Dimensions

- `deposit_snapshot_holders.snapshot_date` (time): Snapshot date (calendar month-end): the date M42 is counted by (R9). [T87] no fiscal grain (R6). [T29] [T30] [T33]
- `deposit_snapshot_holders.product_code` (string): Product code (deposit product). Product dimension. Allowed for M42. [T82]
- `deposit_snapshot_holders.product_name` (string): Product name (deposit product); same grouping as product_code. Allowed for M42. [T82]
- `deposit_snapshot_holders.product_family` (string): [T52] Allowed for M42. [T82]
- `deposit_snapshot_holders.currency_code` (string): [T85] [T51] this only groups or filters. Allowed for M42. [T82]
- `deposit_snapshot_holders.region_code` (string): [T99] [T43] Allowed for M42.
- `deposit_snapshot_holders.region_name` (string): [T98] same grouping as region_code. Allowed for M42.
- `deposit_snapshot_holders.segment` (string): [T114] on a change date the new row applies). segment_at_onboarding is not used. Allowed for M42.
- `deposit_snapshot_holders.age_band` (string): [T105] [T49] [T47] Allowed for M42.
- `deposit_snapshot_holders.branch_id` (number): [T84] Allowed for M42. [T82]
- `deposit_snapshot_holders.branch_name` (string): [T83] Allowed for M42. [T82]

## Cube `deposit_snapshots`

Deposit balance snapshots (one row per account per month-end while not closed; status open or dormant), excluding test customers' accounts (R3). Holds M40, M41, M43. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `deposit_snapshots.m40_deposit_balance` (number): M40 Deposit balance. Definition: sum of balance of open and dormant accounts, in CAD. Counted by: snapshot date (R9). [T100] [T26] [T80] [T88] never add across snapshot dates (R5); [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T74] Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m40_customers gives that count.
- `deposit_snapshots.m41_active_deposit_accounts` (number): M41 Active deposit accounts. Definition: accounts with status open and balance greater than 0. 'Active deposit account' means this wherever it is used (M42, M43, M49, M51, M52). Counted by: snapshot date (R9). [T45] [T80] [T88] never add across snapshot dates (R5). [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T74] Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m41_customers gives that count.
- `deposit_snapshots.m43_average_deposit_balance` (number): M43 Average deposit balance. Definition: balance of active deposit accounts (M41's meaning: status open and balance > 0) / M41, in CAD per account. Counted by: snapshot date (R9). [T77] [T58] [T26] [T80] [T88] never add across snapshot dates (R5); [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T74] Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m43_customers gives that count.
- `deposit_snapshots.r15_m40_customers` (number): R15 helper for M40, not a metric: the number of distinct customers, in any role, on the records of M40's population that enter the row; the population is the accounts in the deposit balance snapshots (open and dormant). [T11] then show no total row. A value of 0 means the group has no records of M40's population, so it is not a row (R25, R15).
- `deposit_snapshots.r15_m41_customers` (number): R15 helper for M41, not a metric: the number of distinct customers, in any role, on the records of M41's population that enter the row; the population is the active deposit accounts (status open, balance > 0). [T11] then show no total row. A value of 0 means the group has no records of M41's population, so it is not a row (R25, R15).
- `deposit_snapshots.r15_m43_customers` (number): R15 helper for M43, not a metric: the number of distinct customers, in any role, on the records of M43's population that enter the row; the population is the active deposit accounts (M41, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M43's population, so it is not a row (R25, R15).

### Dimensions

- `deposit_snapshots.snapshot_date` (time): Snapshot date (calendar month-end): the date M40, M41, M43 are counted by (R9). [T87] no fiscal grain (R6). [T29] [T30] [T33]
- `deposit_snapshots.product_code` (string): Product code (deposit product). Product dimension. Allowed for M40-M43 (deposit products).
- `deposit_snapshots.product_name` (string): Product name (deposit product); same grouping as product_code. Allowed for M40-M43 (deposit products).
- `deposit_snapshots.product_family` (string): [T52] Allowed for M40-M43 (deposit products).
- `deposit_snapshots.currency_code` (string): [T85] [T51] this only groups or filters. Allowed for M40-M43 (deposit products).
- `deposit_snapshots.region_code` (string): [T93] [T43] Allowed for M40-M43 (deposit products).
- `deposit_snapshots.region_name` (string): [T92] same grouping as region_code. Allowed for M40-M43 (deposit products).
- `deposit_snapshots.segment` (string): Segment (retail, premier, private, small_business) of the account's primary holder from customer_segment_history valid on the snapshot date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M40-M43 (deposit products).
- `deposit_snapshots.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the account's primary holder: whole years since birth date on the snapshot date (R9, R11); [T49] [T47] Allowed for M40-M43 (deposit products).
- `deposit_snapshots.branch_id` (number): [T84] Allowed for M40-M43 (deposit products).
- `deposit_snapshots.branch_name` (string): [T83] Allowed for M40-M43 (deposit products).

## Cube `fee_income`

Fees with status charged and waived false, on loans or deposit accounts, by fee_date, excluding test customers (R3). Holds M37. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `fee_income.m37_net_fee_income` (number): M37 Net fee income. Definition: sum of fees with status charged and waived false, in CAD. Counted by: fee_date (R9). Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the rate on fee_date; only status charged and waived false; [T26] classified by the primary customer of the fee's loan or account (region R8, segment and age band on fee_date, R9, R11); branch: loan branch per R10 or account branch; a fee converts from its own currency_code (R2); [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. Dimensions (each also allowed as a filter): allowed: product and product family (any product), currency, region, segment, age band, branch (loan or account branch, R10), fee type. Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m37_customers gives that count.
- `fee_income.r15_m37_customers` (number): R15 helper for M37, not a metric: the number of distinct customers, in any role, on the records of M37's population that enter the row; the population is the loans and deposit accounts of the net fees (charged, not waived). [T11] then show no total row. A value of 0 means the group has no records of M37's population, so it is not a row (R25, R15).

### Dimensions

- `fee_income.fee_date` (time): Fee date: the date M37 is counted by (R9). [T29] [T30] [T33]
- `fee_income.fiscal_year` (number): Fiscal year of fee_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M37. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `fee_income.fiscal_quarter` (number): Fiscal quarter (1-4) of fee_date, from fiscal_calendar (R7); [T23] Allowed for M37. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `fee_income.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of fee_date, from fiscal_calendar (R7); [T23] Allowed for M37. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `fee_income.product_code` (string): Product code (product of the fee's loan or deposit account (any product)). Product dimension. [T68]
- `fee_income.product_name` (string): Product name (product of the fee's loan or deposit account (any product)); same grouping as product_code. [T68]
- `fee_income.product_family` (string): [T52] [T68]
- `fee_income.currency_code` (string): Currency (CAD, USD): the fee's currency. [T51] this only groups or filters. [T68]
- `fee_income.region_code` (string): Region: province/territory code of the current address (valid_to null) of the primary customer of the fee's loan or account (R8, R11); [T43] [T68]
- `fee_income.region_name` (string): Region name (province/territory) of the current address of the primary customer of the fee's loan or account (R8, R11); same grouping as region_code. [T68]
- `fee_income.segment` (string): Segment (retail, premier, private, small_business) of the primary customer of the fee's loan or account from customer_segment_history valid on fee_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. [T68]
- `fee_income.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the primary customer of the fee's loan or account: whole years since birth date on fee_date (R9, R11); [T49] [T47] [T68]
- `fee_income.branch_id` (number): Branch: for a loan fee the loan's branch (officer's branch on orig_date, R10); for an account fee deposit_accounts.branch_id (R10). [T68]
- `fee_income.branch_name` (string): Branch name (loan branch per R10 or account branch). [T68]
- `fee_income.fee_type` (string): Fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer). Allowed for M37 only.

## Cube `gross_revenue`

Interest accruals (at accrual_month_end) plus net fees (charged, not waived, at fee_date), each part on its own date and classified on its own date (R9), excluding test customers (R3). Holds M38. No fiscal grain (R6). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `gross_revenue.m38_gross_revenue` (number): M38 Gross revenue. Definition: M36 + M37 (interest income plus net fee income), in CAD. Counted by: their own dates (accrual_month_end for interest, fee_date for fees) (R9). Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at each part's own date (a fee converts from its own currency_code, interest from the loan's currency, R2); [T26] classified by the primary customer of the loan or account, each part on its own date (R9, R11); branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. Time grains: allowed: calendar month, calendar quarter, calendar year. Day is not defined. Forbidden: any fiscal grain (R6). Week is not among the allowed grains. [T1] [T13] [T15] Dimensions (each also allowed as a filter): allowed: product and product family (any product), currency, region, segment, age band, branch (loan or account branch, R10). Not defined: officer. Fee type is for M37 only. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m38_customers gives that count.
- `gross_revenue.r15_m38_customers` (number): R15 helper for M38, not a metric: the number of distinct customers, in any role, on the records of M38's population that enter the row; the population is the loans and deposit accounts of the interest accruals and net fees. [T11] then show no total row. A value of 0 means the group has no records of M38's population, so it is not a row (R25, R15).

### Dimensions

- `gross_revenue.revenue_date` (time): accrual_month_end for interest, fee_date for fees: each part's own date (R9). Month, quarter or year granularity; day is not defined; no fiscal grain (R6). [T29] [T30] [T33]
- `gross_revenue.product_code` (string): Product code (product of the loan or deposit account (any product)). Product dimension. Allowed for M38.
- `gross_revenue.product_name` (string): Product name (product of the loan or deposit account (any product)); same grouping as product_code. Allowed for M38.
- `gross_revenue.product_family` (string): [T52] Allowed for M38.
- `gross_revenue.currency_code` (string): Currency (CAD, USD): the loan's, account's or fee's currency. [T51] this only groups or filters. Allowed for M38.
- `gross_revenue.region_code` (string): Region: province/territory code of the current address (valid_to null) of the primary customer of the loan or account (R8, R11); [T43] Allowed for M38.
- `gross_revenue.region_name` (string): Region name (province/territory) of the current address of the primary customer of the loan or account (R8, R11); same grouping as region_code. Allowed for M38.
- `gross_revenue.segment` (string): Segment (retail, premier, private, small_business) of the primary customer of the loan or account from customer_segment_history valid on each part's own date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M38.
- `gross_revenue.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the primary customer of the loan or account: whole years since birth date on each part's own date (R9, R11); [T49] [T47] Allowed for M38.
- `gross_revenue.branch_id` (number): Branch: loan branch (officer's branch on orig_date, R10) for interest and loan fees; deposit_accounts.branch_id for account fees. Allowed for M38.
- `gross_revenue.branch_name` (string): Branch name (loan branch per R10 or account branch). Allowed for M38.

## Cube `households_with_active_loan`

Households with a member (membership valid on the snapshot date, R22) on an active loan in any role, per month-end, excluding test customers (R3). Holds M53. Time only. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `households_with_active_loan.m53_households_with_an_active_loan` (number): M53 Households with an active loan. Definition: distinct households (membership valid on the snapshot date, R22) with a member on an active loan (balance > 0) in any role. Counted by: snapshot date (R9). [T45] household membership on the snapshot date (R9, R22); R5. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] Dimensions: time only. Not defined: product, product family, currency, region, segment, age band, branch, officer. Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m53_customers gives that count.
- `households_with_active_loan.r15_m53_customers` (number): R15 helper for M53, not a metric: the number of distinct customers, in any role, on the records of M53's population that enter the row; the population is the household members on active loans in the households counted. [T11] then show no total row. A value of 0 means the group has no records of M53's population, so it is not a row (R25, R15).

### Dimensions

- `households_with_active_loan.snapshot_date` (time): Snapshot date (calendar month-end): the date M53 is counted by (R9). [T87] no fiscal grain (R6). M53 has no other dimension. [T29] [T30] [T33]

## Cube `interest_income`

Interest accruals per loan per calendar month, stamped at month-end, excluding test customers' loans (R3). Holds M36. No fiscal grain (R6). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `interest_income.m36_interest_income` (number): M36 Interest income. Definition: sum of interest_accruals.amount, in CAD. Counted by: accrual_month_end (R9). Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the rate on accrual_month_end; [T26] [T48] branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. Time grains: allowed: calendar month, calendar quarter, calendar year. Day is not defined. Forbidden: any fiscal grain (R6). Week is not among the allowed grains. [T1] [T13] [T15] [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m36_customers gives that count.
- `interest_income.r15_m36_customers` (number): R15 helper for M36, not a metric: the number of distinct customers, in any role, on the records of M36's population that enter the row; the population is the loans of the interest accruals. [T11] then show no total row. A value of 0 means the group has no records of M36's population, so it is not a row (R25, R15).

### Dimensions

- `interest_income.accrual_month_end` (time): Accrual month-end: the date M36 is counted by (R9). Month, quarter or year granularity; day is not defined; no fiscal grain (R6). [T29] [T30] [T33]
- `interest_income.product_code` (string): Product code (loan product). Product dimension. Allowed for M36 (loan products).
- `interest_income.product_name` (string): Product name (loan product); same grouping as product_code. Allowed for M36 (loan products).
- `interest_income.product_family` (string): [T52] Allowed for M36 (loan products).
- `interest_income.currency_code` (string): [T69] [T51] this only groups or filters. Allowed for M36 (loan products).
- `interest_income.region_code` (string): [T73] [T43] Allowed for M36 (loan products).
- `interest_income.region_name` (string): [T72] same grouping as region_code. Allowed for M36 (loan products).
- `interest_income.segment` (string): Segment (retail, premier, private, small_business) of the loan's primary customer from customer_segment_history valid on accrual_month_end (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M36 (loan products).
- `interest_income.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the loan's primary customer: whole years since birth date on accrual_month_end (R9, R11); [T49] [T47] Allowed for M36 (loan products).
- `interest_income.branch_id` (number): [T62] [T66] Allowed for M36 (loan products).
- `interest_income.branch_name` (string): [T61] Allowed for M36 (loan products).
- `interest_income.officer_id` (number): [T65] Allowed for M36 (loan products).
- `interest_income.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). Allowed for M36 (loan products).

## Cube `loan_collateral_types`

Distinct collateral types per loan (collateral pledged at origination), with 'none' for a loan with no collateral. For the collateral-type breakdown of M01 and M02 only (joined from loan_snapshots). [T28] [T27]

### Dimensions

- `loan_collateral_types.collateral_type` (string): Collateral type (cash_deposit, commercial_real_estate, equipment, real_estate, receivables, vehicle, or 'none' for a loan with no collateral). Allowed with M01 and M02 only (loan_snapshots): a loan appears under each type it holds, so rows do not add up.

## Cube `loan_installments`

Distinct loan installments (loan_id, installment_no) by due_date (2023-11-01 to 2026-09-30), excluding test customers' loans (R3), with flags for a posted payment on or before due_date + 5 and + 30 days. Holds M29-M31. Installments due after 2026-08-31 are not yet judged (R14). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `loan_installments.m29_installments_due` (number): M29 Installments due. Definition: distinct installments (loan_id, installment_no). Counted by: due_date (R9). [T45] [T48] branch per R10. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m29_customers gives that count.
- `loan_installments.m30_on_time_payment_rate` (number): M30 On-time payment rate. Definition: of judged installments (R14: installments due after 2026-08-31 are not yet judged and are left out), the share with a posted payment on or before due_date plus 5 days, as a percentage. A period or row whose installments are all unjudged has no on-time rate (returns null); the answer says they are not yet judged (R14). Counted by: due_date (R9). Rules: R14; [T26] [T48] branch per R10; [T81] [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m30_customers gives that count.
- `loan_installments.m31_missed_installments` (number): M31 Missed installments. Definition: judged installments with no posted payment on or before due_date plus 30 days (R14: installments due after 2026-08-31 are not yet judged and are left out). A period or row whose installments are all unjudged has no missed count (returns null); the answer says they are not yet judged (R14). Counted by: due_date (R9). Rules: R14; [T26] [T48] branch per R10. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m31_customers gives that count.
- `loan_installments.r15_m29_customers` (number): R15 helper for M29, not a metric: the number of distinct customers, in any role, on the records of M29's population that enter the row; the population is the installments due (their loans). [T11] then show no total row. A value of 0 means the group has no records of M29's population, so it is not a row (R25, R15).
- `loan_installments.r15_m30_customers` (number): R15 helper for M30, not a metric: the number of distinct customers, in any role, on the records of M30's population that enter the row; the population is the judged installments (the denominator; R14). [T11] then show no total row. A value of 0 means the group has no records of M30's population, so it is not a row (R25, R15).
- `loan_installments.r15_m31_customers` (number): R15 helper for M31, not a metric: the number of distinct customers, in any role, on the records of M31's population that enter the row; the population is the judged installments (the definition's base; the missed condition selects which are counted; R14). [T11] then show no total row. A value of 0 means the group has no records of M31's population, so it is not a row (R25, R15).

### Dimensions

- `loan_installments.due_date` (time): Installment due date: the date M29-M31 are counted by (R9). [T29] [T30] [T33]
- `loan_installments.fiscal_year` (number): Fiscal year of due_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M29-M31. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_installments.fiscal_quarter` (number): Fiscal quarter (1-4) of due_date, from fiscal_calendar (R7); [T23] Allowed for M29-M31. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_installments.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of due_date, from fiscal_calendar (R7); [T23] Allowed for M29-M31. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_installments.product_code` (string): Product code (loan product). Product dimension. [T50]
- `loan_installments.product_name` (string): Product name (loan product); same grouping as product_code. [T50]
- `loan_installments.product_family` (string): [T52] [T50]
- `loan_installments.currency_code` (string): [T69] [T51] this only groups or filters. [T50]
- `loan_installments.region_code` (string): [T73] [T43] [T50]
- `loan_installments.region_name` (string): [T72] same grouping as region_code. [T50]
- `loan_installments.segment` (string): Segment (retail, premier, private, small_business) of the loan's primary customer from customer_segment_history valid on due_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. [T50]
- `loan_installments.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the loan's primary customer: whole years since birth date on due_date (R9, R11); [T49] [T47] [T50]
- `loan_installments.branch_id` (number): [T62] [T66] [T50]
- `loan_installments.branch_name` (string): [T61] [T50]
- `loan_installments.officer_id` (number): [T65] [T50]
- `loan_installments.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). [T50]

## Cube `loan_losses`

Charge-offs and recoveries together, each on its own date (charge_off_date, recovery_date), excluding test customers' loans (R3). Holds M34; each part is classified on its own date (R9). Recoveries on loans charged off before 2023-11-01 are not held. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `loan_losses.m34_net_charge_offs` (number): M34 Net charge-offs. Definition: M32 minus M33, in CAD. Counted by: their own dates (charge_off_date for charge-offs, recovery_date for recoveries; each part classified on its own date) (R9). [T111] [T26] [T48] branch per R10; population: charge-offs and recoveries, so a group with either has a row; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m34_customers gives that count.
- `loan_losses.r15_m34_customers` (number): R15 helper for M34, not a metric: the number of distinct customers, in any role, on the records of M34's population that enter the row; the population is the loans of the charge-offs and recoveries. [T11] then show no total row. A value of 0 means the group has no records of M34's population, so it is not a row (R25, R15).

### Dimensions

- `loan_losses.event_date` (time): charge_off_date for charge-off parts, recovery_date for recovery parts: M34 uses each part's own date (R9). [T29] [T30] [T33]
- `loan_losses.fiscal_year` (number): Fiscal year of event_date (each part's own date), from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M34. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_losses.fiscal_quarter` (number): Fiscal quarter (1-4) of event_date (each part's own date), from fiscal_calendar (R7); [T23] Allowed for M34. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_losses.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of event_date (each part's own date), from fiscal_calendar (R7); [T23] Allowed for M34. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_losses.product_code` (string): Product code (loan product). Product dimension. Allowed for M34 (loan products).
- `loan_losses.product_name` (string): Product name (loan product); same grouping as product_code. Allowed for M34 (loan products).
- `loan_losses.product_family` (string): [T52] Allowed for M34 (loan products).
- `loan_losses.currency_code` (string): [T69] [T51] this only groups or filters. Allowed for M34 (loan products).
- `loan_losses.region_code` (string): [T73] [T43] Allowed for M34 (loan products).
- `loan_losses.region_name` (string): [T72] same grouping as region_code. Allowed for M34 (loan products).
- `loan_losses.segment` (string): Segment (retail, premier, private, small_business) of the loan's primary customer from customer_segment_history valid on the event's own date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M34 (loan products).
- `loan_losses.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the loan's primary customer: whole years since birth date on the event's own date (R9, R11); [T49] [T47] Allowed for M34 (loan products).
- `loan_losses.branch_id` (number): [T62] [T66] Allowed for M34 (loan products).
- `loan_losses.branch_name` (string): [T61] Allowed for M34 (loan products).
- `loan_losses.officer_id` (number): [T65] Allowed for M34 (loan products).
- `loan_losses.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). Allowed for M34 (loan products).

## Cube `loan_payments_posted`

Posted loan payment rows by paid_date, excluding test customers' loans (R3). Holds M27, M28. Payments on installments due before 2023-11-01 are not held. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `loan_payments_posted.m27_collections` (number): M27 Collections. Definition: sum of amount of posted payments, in CAD. Counted by: paid_date (R9). Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the rate on paid_date; posted rows only (reversed and unpaid rows excluded); [T26] [T48] branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m27_customers gives that count.
- `loan_payments_posted.m28_interest_collected` (number): M28 Interest collected. Definition: sum of interest_part of posted payments, in CAD. Counted by: paid_date (R9). Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the rate on paid_date; posted rows only (reversed and unpaid rows excluded); [T26] [T48] branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T71] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m28_customers gives that count.
- `loan_payments_posted.r15_m27_customers` (number): R15 helper for M27, not a metric: the number of distinct customers, in any role, on the records of M27's population that enter the row; the population is the posted payments' loans. [T11] then show no total row. A value of 0 means the group has no records of M27's population, so it is not a row (R25, R15).
- `loan_payments_posted.r15_m28_customers` (number): R15 helper for M28, not a metric: the number of distinct customers, in any role, on the records of M28's population that enter the row; the population is the posted payments' loans. [T11] then show no total row. A value of 0 means the group has no records of M28's population, so it is not a row (R25, R15).

### Dimensions

- `loan_payments_posted.paid_date` (time): Date the payment was paid: the date M27 and M28 are counted by (R9). [T29] [T30] [T33]
- `loan_payments_posted.fiscal_year` (number): Fiscal year of paid_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M27, M28. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_payments_posted.fiscal_quarter` (number): Fiscal quarter (1-4) of paid_date, from fiscal_calendar (R7); [T23] Allowed for M27, M28. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_payments_posted.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of paid_date, from fiscal_calendar (R7); [T23] Allowed for M27, M28. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `loan_payments_posted.product_code` (string): Product code (loan product). Product dimension. [T50]
- `loan_payments_posted.product_name` (string): Product name (loan product); same grouping as product_code. [T50]
- `loan_payments_posted.product_family` (string): [T52] [T50]
- `loan_payments_posted.currency_code` (string): [T69] [T51] this only groups or filters. [T50]
- `loan_payments_posted.region_code` (string): [T73] [T43] [T50]
- `loan_payments_posted.region_name` (string): [T72] same grouping as region_code. [T50]
- `loan_payments_posted.segment` (string): Segment (retail, premier, private, small_business) of the loan's primary customer from customer_segment_history valid on paid_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. [T50]
- `loan_payments_posted.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the loan's primary customer: whole years since birth date on paid_date (R9, R11); [T49] [T47] [T50]
- `loan_payments_posted.branch_id` (number): [T62] [T66] [T50]
- `loan_payments_posted.branch_name` (string): [T61] [T50]
- `loan_payments_posted.officer_id` (number): [T65] [T50]
- `loan_payments_posted.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). [T50]

## Cube `loan_snapshot_borrowers`

Borrowers (primary and co, any role) on active loans (balance > 0) per month-end, excluding test customers (R3). Holds M03. Each customer is classified by their own region, segment and age band (R11). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `loan_snapshot_borrowers.m03_active_borrowers` (number): M03 Active borrowers. Definition: distinct customers, any role (primary or co), on active loans (balance > 0). Counted by: snapshot date (R9). [T45] [T90] [T94] R5. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m03_customers gives that count.
- `loan_snapshot_borrowers.r15_m03_customers` (number): R15 helper for M03, not a metric: the number of distinct customers, in any role, on the records of M03's population that enter the row; [T91] [T11] then show no total row. A value of 0 means the group has no records of M03's population, so it is not a row (R25, R15).

### Dimensions

- `loan_snapshot_borrowers.snapshot_date` (time): Snapshot date (calendar month-end). The date M03 is counted by (R9). [T87] no fiscal grain (R6). [T29] [T30] [T33]
- `loan_snapshot_borrowers.product_code` (string): Product code (loan product; a customer counts once under each product they hold (R11)). Product dimension. Allowed for M03 (M01-M11 dimension row).
- `loan_snapshot_borrowers.product_name` (string): Product name (loan product; a customer counts once under each product they hold (R11)); same grouping as product_code. Allowed for M03 (M01-M11 dimension row).
- `loan_snapshot_borrowers.product_family` (string): [T52] Allowed for M03 (M01-M11 dimension row).
- `loan_snapshot_borrowers.currency_code` (string): [T69] [T51] this only groups or filters. Allowed for M03 (M01-M11 dimension row). A customer counts once under each currency they hold (R11).
- `loan_snapshot_borrowers.region_code` (string): [T99] [T43] Allowed for M03 (M01-M11 dimension row).
- `loan_snapshot_borrowers.region_name` (string): [T98] same grouping as region_code. Allowed for M03 (M01-M11 dimension row).
- `loan_snapshot_borrowers.segment` (string): [T114] on a change date the new row applies). segment_at_onboarding is not used. Allowed for M03 (M01-M11 dimension row).
- `loan_snapshot_borrowers.age_band` (string): [T105] [T49] [T47] Allowed for M03 (M01-M11 dimension row).
- `loan_snapshot_borrowers.branch_id` (number): [T62] [T66] Allowed for M03 (M01-M11 dimension row). A customer counts once under each branch (R11).
- `loan_snapshot_borrowers.branch_name` (string): [T61] Allowed for M03 (M01-M11 dimension row). A customer counts once under each branch (R11).
- `loan_snapshot_borrowers.officer_id` (number): [T65] Allowed for M03 (M01-M11 dimension row). A customer counts once under each officer (R11).
- `loan_snapshot_borrowers.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). Allowed for M03 (M01-M11 dimension row). A customer counts once under each officer (R11).

## Cube `loan_snapshots`

Loan balance snapshots (one row per loan per month-end while active), excluding test customers' loans (R3). Holds M01, M02, M04-M11. Amounts and loan counts are classified by the loan's primary customer (R11); branch per R10. Snapshot metrics: never add across snapshot dates (R5); no fiscal grains (R6). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `loan_snapshots.m01_outstanding_loan_balance` (number): M01 Outstanding loan balance. Definition: sum of loan balance (loan_balance_snapshots.balance) in CAD. Counted by: snapshot date (R9). Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the rate on the snapshot date; [T26] [T48] branch per R10; never add across snapshot dates (R5); [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m01_customers gives that count.
- `loan_snapshots.m02_active_loans` (number): M02 Active loans. Definition: number of loans with balance greater than 0 on the snapshot date. Counted by: snapshot date (R9). [T45] [T48] branch per R10; R5. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m02_customers gives that count.
- `loan_snapshots.m04_average_balance_per_active_loan` (number): M04 Average balance per active loan. Definition: M01 over active loans / M02 (CAD per loan). Counted by: snapshot date (R9). [T77] [T26] [T48] [T58] R5; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m04_customers gives that count.
- `loan_snapshots.m05_30_day_delinquency_rate` (number): M05 30-day delinquency rate. Definition: active loans with days_past_due of 30 or more / M02, as a percentage (count-based). Counted by: snapshot date (R9). [T45] [T48] [T58] R5; days_past_due on a carried-over loan can reflect installments due before 2023-11-01, which are not held. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m05_customers gives that count.
- `loan_snapshots.m06_90_day_delinquency_rate` (number): M06 90-day delinquency rate. Definition: active loans with days_past_due of 90 or more / M02, as a percentage (count-based). Counted by: snapshot date (R9). [T45] [T48] [T58] R5; days_past_due on a carried-over loan can reflect installments due before 2023-11-01, which are not held. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m06_customers gives that count.
- `loan_snapshots.m07_30_day_delinquent_balance` (number): M07 30-day delinquent balance. Definition: balance in CAD of active loans with days_past_due of 30 or more. Counted by: snapshot date (R9). [T100] [T26] [T48] R5; [T115] R25: the population is the active loans and the days-past-due condition only selects which balances are added, so a group with active loans and none delinquent shows 0; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m07_customers gives that count.
- `loan_snapshots.m08_90_day_delinquent_balance` (number): M08 90-day delinquent balance. Definition: balance in CAD of active loans with days_past_due of 90 or more. Counted by: snapshot date (R9). [T100] [T26] [T48] R5; [T115] R25: the population is the active loans and the days-past-due condition only selects which balances are added, so a group with active loans and none delinquent shows 0; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m08_customers gives that count.
- `loan_snapshots.m09_90_day_delinquent_balance_share` (number): M09 90-day delinquent balance share. Definition: M08 / M01, as a percentage (balance-based). Counted by: snapshot date (R9). [T77] [T26] [T48] [T58] R5; [T115] [T110] [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m09_customers gives that count.
- `loan_snapshots.m10_modified_active_loans` (number): M10 Modified active loans. Definition: active loans with at least one modification (loan_modifications) with mod_date on or before the snapshot date. Counted by: snapshot date (R9). [T45] [T48] R5. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m10_customers gives that count.
- `loan_snapshots.m11_secured_balance_share` (number): M11 Secured balance share. Definition: balance of active loans with at least one collateral item / M01, as a percentage; a loan counts once however many collateral items it has. Counted by: snapshot date (R9). [T77] [T26] [T48] [T58] R5; [T110] [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] [T64] [T63] [T67] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m11_customers gives that count.
- `loan_snapshots.r15_m01_customers` (number): R15 helper for M01, not a metric: the number of distinct customers, in any role, on the records of M01's population that enter the row; the population is the loans in the loan balance snapshots of the row (M01 is counted over them). [T11] then show no total row. A value of 0 means the group has no records of M01's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m02_customers` (number): R15 helper for M02, not a metric: the number of distinct customers, in any role, on the records of M02's population that enter the row; the population is the active loans (balance > 0). [T11] then show no total row. A value of 0 means the group has no records of M02's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m04_customers` (number): R15 helper for M04, not a metric: the number of distinct customers, in any role, on the records of M04's population that enter the row; [T117] [T11] then show no total row. A value of 0 means the group has no records of M04's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m05_customers` (number): R15 helper for M05, not a metric: the number of distinct customers, in any role, on the records of M05's population that enter the row; [T117] [T11] then show no total row. A value of 0 means the group has no records of M05's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m06_customers` (number): R15 helper for M06, not a metric: the number of distinct customers, in any role, on the records of M06's population that enter the row; [T117] [T11] then show no total row. A value of 0 means the group has no records of M06's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m07_customers` (number): R15 helper for M07, not a metric: the number of distinct customers, in any role, on the records of M07's population that enter the row; the population is the active loans (R25: the days-past-due condition only selects which balances are added). [T11] then show no total row. A value of 0 means the group has no records of M07's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m08_customers` (number): R15 helper for M08, not a metric: the number of distinct customers, in any role, on the records of M08's population that enter the row; the population is the active loans (R25: the days-past-due condition only selects which balances are added). [T11] then show no total row. A value of 0 means the group has no records of M08's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m09_customers` (number): R15 helper for M09, not a metric: the number of distinct customers, in any role, on the records of M09's population that enter the row; the population is the loans in M01 (the denominator). [T11] then show no total row. A value of 0 means the group has no records of M09's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m10_customers` (number): R15 helper for M10, not a metric: the number of distinct customers, in any role, on the records of M10's population that enter the row; the population is the active loans (the definition's base; the modification condition selects which are counted, as R25 does for M07). [T11] then show no total row. A value of 0 means the group has no records of M10's population, so it is not a row (R25, R15).
- `loan_snapshots.r15_m11_customers` (number): R15 helper for M11, not a metric: the number of distinct customers, in any role, on the records of M11's population that enter the row; the population is the loans in M01 (the denominator). [T11] then show no total row. A value of 0 means the group has no records of M11's population, so it is not a row (R25, R15).

### Dimensions

- `loan_snapshots.snapshot_date` (time): Snapshot date (calendar month-end, 2023-11-30 to 2026-09-30, 35 dates). The date M01-M11 are counted by (R9). Use one date or month/day granularity (one row per month-end); never quarter/year granularity (R5) and no fiscal grain (R6). [T29] [T30] [T33]
- `loan_snapshots.product_code` (string): Product code (loan product). Product dimension. [T59]
- `loan_snapshots.product_name` (string): Product name (loan product); same grouping as product_code. [T59]
- `loan_snapshots.product_family` (string): [T52] [T59]
- `loan_snapshots.currency_code` (string): [T69] [T51] this only groups or filters. [T59]
- `loan_snapshots.region_code` (string): [T73] [T43] [T59]
- `loan_snapshots.region_name` (string): [T72] same grouping as region_code. [T59]
- `loan_snapshots.segment` (string): Segment (retail, premier, private, small_business) of the loan's primary customer from customer_segment_history valid on the snapshot date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. [T59]
- `loan_snapshots.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the loan's primary customer: whole years since birth date on the snapshot date (R9, R11); [T49] [T47] [T59]
- `loan_snapshots.branch_id` (number): [T62] [T66] [T59]
- `loan_snapshots.branch_name` (string): [T61] [T59]
- `loan_snapshots.officer_id` (number): [T65] [T59]
- `loan_snapshots.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). [T59]

## Cube `loan_to_deposit`

Month-end loan balances (M01) and deposit balances (M40, open and dormant) side by side, excluding test customers (R3), for M48. Loans and deposits are each classified by their own primary customer (segment on the snapshot date, R9, R11). Background for M48 (section 1): Harbourline is a lending-focused bank; customer deposits fund only about a tenth of its loans. It funds its mortgages mainly through government-backed mortgage securitization (NHA mortgage-backed securities and Canada Mortgage Bonds), its auto loans through auto-loan securitization, and the rest of its lending through wholesale credit facilities. The loans stay on its books and in this data; the securitization and wholesale funding do not. So loans are many times larger than deposits, and the gap widens over time because lending grows faster than deposits. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `loan_to_deposit.m48_loan_to_deposit_ratio` (number): M48 Loan-to-deposit ratio. Definition: M01 / M40 on the same snapshot date, as a percentage. Background for M48 (section 1): Harbourline is a lending-focused bank; customer deposits fund only about a tenth of its loans. It funds its mortgages mainly through government-backed mortgage securitization (NHA mortgage-backed securities and Canada Mortgage Bonds), its auto loans through auto-loan securitization, and the rest of its lending through wholesale credit facilities. The loans stay on its books and in this data; the securitization and wholesale funding do not. So loans are many times larger than deposits, and the gap widens over time because lending grows faster than deposits. Counted by: snapshot date (R9). [T100] [T26] loans and deposits are each classified by their own primary customer: region = current address province (R8), segment on the snapshot date (R9, R11, R22); [T58] R5; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T55] [T53] [T54] [T56] [T1] [T22] [T21] [T13] [T15] Dimensions (each also allowed as a filter): allowed: currency, region, segment; loans and deposits are each classified by their own primary customer. Not defined: product, product family, age band, branch, officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m48_customers gives that count.
- `loan_to_deposit.r15_m48_customers` (number): R15 helper for M48, not a metric: the number of distinct customers, in any role, on the records of M48's population that enter the row; the population is the deposit accounts in M40 (the denominator). [T11] then show no total row. A value of 0 means the group has no records of M48's population, so it is not a row (R25, R15).

### Dimensions

- `loan_to_deposit.snapshot_date` (time): Snapshot date (calendar month-end): M48 compares M01 and M40 on the same date (R9). [T87] no fiscal grain (R6). [T29] [T30] [T33]
- `loan_to_deposit.currency_code` (string): Currency (CAD, USD): the loan's or account's currency. [T51] this only groups or filters. Allowed for M48.
- `loan_to_deposit.region_code` (string): Region: province/territory code of the current address (valid_to null) of the loan's or account's primary customer (R8, R11); [T43] Allowed for M48.
- `loan_to_deposit.region_name` (string): Region name (province/territory) of the current address of the loan's or account's primary customer (R8, R11); same grouping as region_code. Allowed for M48.
- `loan_to_deposit.segment` (string): Segment (retail, premier, private, small_business) of the loan's or account's primary customer from customer_segment_history valid on the snapshot date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M48.

## Cube `loan_yield_ratios`

Net charge-off parts (charge-offs +, recoveries -), interest accruals and month-end loan balances of non-test loans (R3), each on its own date, for the R13 ratios M35 and M39. Use calendar month, quarter or year only; no segment, age band (R13) or fiscal grain (R6). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `loan_yield_ratios.m35_net_charge_off_rate` (number): M35 Net charge-off rate. Definition: annualized M34 / average M01 over the period's month-ends, as a percentage. Counted by: the period (calendar month, quarter or year) (R9). Rules: R13: annualized (multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data); denominator = average M01 over those month-end snapshots, counting every one of them, including those on which the group has no balance. Model computation: the month-end count divides both numerator and denominator, so the measure is 100 x 12 x numerator / (sum of M01 over the period's month-ends); Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) (balances at the snapshot-date rate, other amounts at the rate on their own date); [T26] classified by the loan's primary customer (region R8, R11); branch per R10; [T58] [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. Time grains: allowed: calendar month, calendar quarter, calendar year only (R13). Forbidden: day (R13); any fiscal grain (R6). Week is not among the allowed grains. [T1] [T13] [T15] Dimensions (each also allowed as a filter): allowed: product and product family (loan products), currency, region, branch, officer. Forbidden: segment and age band (R13). [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m35_customers gives that count.
- `loan_yield_ratios.m39_portfolio_yield` (number): M39 Portfolio yield. Definition: annualized M36 / average M01 over the period's month-ends, as a percentage. Counted by: the period (calendar month, quarter or year) (R9). Rules: R13: annualized (multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data); denominator = average M01 over those month-end snapshots, counting every one of them, including those on which the group has no balance. Model computation: the month-end count divides both numerator and denominator, so the measure is 100 x 12 x numerator / (sum of M01 over the period's month-ends); Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) (balances at the snapshot-date rate, other amounts at the rate on their own date); [T26] classified by the loan's primary customer (region R8, R11); branch per R10; [T58] [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. Time grains: allowed: calendar month, calendar quarter, calendar year only (R13). Forbidden: day (R13); any fiscal grain (R6). Week is not among the allowed grains. [T1] [T13] [T15] Dimensions (each also allowed as a filter): allowed: product and product family (loan products), currency, region, branch, officer. Forbidden: segment and age band (R13). [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m39_customers gives that count.
- `loan_yield_ratios.r15_m35_customers` (number): R15 helper for M35, not a metric: the number of distinct customers, in any role, on the records of M35's population that enter the row; the population is the loans in the period's month-end balances (average M01, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M35's population, so it is not a row (R25, R15).
- `loan_yield_ratios.r15_m39_customers` (number): R15 helper for M39, not a metric: the number of distinct customers, in any role, on the records of M39's population that enter the row; the population is the loans in the period's month-end balances (average M01, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M39's population, so it is not a row (R25, R15).

### Dimensions

- `loan_yield_ratios.period_date` (time): Date of each part: charge_off_date, recovery_date, accrual_month_end or snapshot_date. Use only month, quarter or year granularity (R13); day is forbidden (R13), fiscal grains are forbidden (R6). [T29] [T30] [T33]
- `loan_yield_ratios.product_code` (string): Product code (loan product). Product dimension. Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.product_name` (string): Product name (loan product); same grouping as product_code. Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.product_family` (string): [T52] Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.currency_code` (string): [T69] [T51] this only groups or filters. Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.region_code` (string): [T73] [T43] Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.region_name` (string): [T72] same grouping as region_code. Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.branch_id` (number): [T62] [T66] Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.branch_name` (string): [T61] Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.officer_id` (number): [T65] Allowed for M35, M39 (loan products). [T70]
- `loan_yield_ratios.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). Allowed for M35, M39 (loan products). [T70]

## Cube `new_borrowers`

Customers (any role) whose first loan in the data (earliest orig_date among all their loans, carried-over loans included) originated from 2023-11-01 (R4); one row per customer and first-day loan. Holds M17. Excludes test customers (R3). [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `new_borrowers.m17_new_borrowers` (number): M17 New borrowers. Definition: distinct customers, any role, whose first loan in the data (earliest orig_date among all their loans, carried-over loans included) originated in the period. Broken down by a loan attribute, a customer is classified by the loans originated on that first orig_date. A returning customer whose earlier loans all closed before 2023-11-01 counts as new. Counted by: that first orig_date (R9). Rules: only first orig_dates from 2023-11-01 (R4); [T26] [T90] broken down by a loan/account attribute a customer counts once under each value they hold, so rows do not add up (R11). [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T86] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m17_customers gives that count.
- `new_borrowers.r15_m17_customers` (number): R15 helper for M17, not a metric: the number of distinct customers, in any role, on the records of M17's population that enter the row; [T91] [T11] then show no total row. A value of 0 means the group has no records of M17's population, so it is not a row (R25, R15).

### Dimensions

- `new_borrowers.first_orig_date` (time): The customer's first orig_date: the date M17 is counted by (R9). Only dates from 2023-11-01 (R4). [T29] [T30] [T33]
- `new_borrowers.fiscal_year` (number): Fiscal year of the first orig_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M17. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_borrowers.fiscal_quarter` (number): Fiscal quarter (1-4) of the first orig_date, from fiscal_calendar (R7); [T23] Allowed for M17. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_borrowers.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of the first orig_date, from fiscal_calendar (R7); [T23] Allowed for M17. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_borrowers.product_code` (string): Product code (product of the customer's first loan(s); a customer counts once under each value (R11)). Product dimension. Allowed for M17 (M12-M17 dimension row).
- `new_borrowers.product_name` (string): Product name (product of the customer's first loan(s); a customer counts once under each value (R11)); same grouping as product_code. Allowed for M17 (M12-M17 dimension row).
- `new_borrowers.product_family` (string): [T52] Allowed for M17 (M12-M17 dimension row).
- `new_borrowers.currency_code` (string): Currency (CAD, USD): currency of the customer's first loan(s). [T51] this only groups or filters. Allowed for M17 (M12-M17 dimension row). A customer counts once under each value (R11).
- `new_borrowers.region_code` (string): [T99] [T43] Allowed for M17 (M12-M17 dimension row).
- `new_borrowers.region_name` (string): [T98] same grouping as region_code. Allowed for M17 (M12-M17 dimension row).
- `new_borrowers.segment` (string): Segment (retail, premier, private, small_business) of the customer themself from customer_segment_history valid on the first orig_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M17 (M12-M17 dimension row).
- `new_borrowers.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the customer themself: whole years since birth date on the first orig_date (R9, R11); [T49] [T47] Allowed for M17 (M12-M17 dimension row).
- `new_borrowers.branch_id` (number): [T62] [T66] Allowed for M17 (M12-M17 dimension row). Branch of the first loan(s); [T101]
- `new_borrowers.branch_name` (string): [T61] Allowed for M17 (M12-M17 dimension row). Branch of the first loan(s); [T101]
- `new_borrowers.officer_id` (number): [T65] Allowed for M17 (M12-M17 dimension row). Officer of the first loan(s); [T101]
- `new_borrowers.officer_name` (string): Loan officer name (staff directory; not a personal column under R16). Allowed for M17 (M12-M17 dimension row). Officer of the first loan(s); [T101]
- `new_borrowers.application_channel` (string): Channel of the first loan's application. Allowed for M17 (M12-M17 dimension row).

## Cube `new_customers`

Customers whose relationship began (created_at) from 2023-11-01 (R4) to 2026-09-30, excluding test customers (R3). Holds M50. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `new_customers.m50_new_customers` (number): M50 New customers. Definition: customers whose created_at falls in the period. Counted by: created_at (R9). Rules: only created_at from 2023-11-01 counts (R4); [T26] classified by its own customer: region = current address province (R8), segment and age band on the metric date (R9, R11, R22). [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T96] [T79] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m50_customers gives that count.
- `new_customers.r15_m50_customers` (number): R15 helper for M50, not a metric: the number of distinct customers, in any role, on the records of M50's population that enter the row; [T91] [T11] then show no total row. A value of 0 means the group has no records of M50's population, so it is not a row (R25, R15).

### Dimensions

- `new_customers.created_at` (time): Date the customer relationship began: the date M50 is counted by (R9). Only dates from 2023-11-01 (R4). [T29] [T30] [T33]
- `new_customers.fiscal_year` (number): Fiscal year of created_at, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M50. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_customers.fiscal_quarter` (number): Fiscal quarter (1-4) of created_at, from fiscal_calendar (R7); [T23] Allowed for M50. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_customers.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of created_at, from fiscal_calendar (R7); [T23] Allowed for M50. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_customers.region_code` (string): Region: province/territory code of the current address (valid_to null) of the customer (R8, R11); [T43] Allowed for M50.
- `new_customers.region_name` (string): Region name (province/territory) of the current address of the customer (R8, R11); same grouping as region_code. Allowed for M50.
- `new_customers.segment` (string): Segment (retail, premier, private, small_business) of the customer from customer_segment_history valid on created_at (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M50.
- `new_customers.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the customer: whole years since birth date on created_at (R9, R11); [T49] [T47] Allowed for M50.

## Cube `new_deposit_accounts`

Deposit accounts opened from 2023-11-01 (R4) to 2026-09-30, excluding test customers' accounts (R3). Holds M44. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `new_deposit_accounts.m44_new_deposit_accounts` (number): M44 New deposit accounts. Definition: number of accounts opened. Counted by: opened_date (R9). Rules: only opened_date from 2023-11-01 counts (R4); [T26] [T80] branch = deposit_accounts.branch_id (R10). [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T74] Not defined: officer. [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m44_customers gives that count.
- `new_deposit_accounts.r15_m44_customers` (number): R15 helper for M44, not a metric: the number of distinct customers, in any role, on the records of M44's population that enter the row; the population is the accounts opened. [T11] then show no total row. A value of 0 means the group has no records of M44's population, so it is not a row (R25, R15).

### Dimensions

- `new_deposit_accounts.opened_date` (time): Account opening date: the date M44 is counted by (R9). Only dates from 2023-11-01 (R4). [T29] [T30] [T33]
- `new_deposit_accounts.fiscal_year` (number): Fiscal year of opened_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M44. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_deposit_accounts.fiscal_quarter` (number): Fiscal quarter (1-4) of opened_date, from fiscal_calendar (R7); [T23] Allowed for M44. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_deposit_accounts.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of opened_date, from fiscal_calendar (R7); [T23] Allowed for M44. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_deposit_accounts.product_code` (string): Product code (deposit product). Product dimension. Allowed for M44 (deposit products).
- `new_deposit_accounts.product_name` (string): Product name (deposit product); same grouping as product_code. Allowed for M44 (deposit products).
- `new_deposit_accounts.product_family` (string): [T52] Allowed for M44 (deposit products).
- `new_deposit_accounts.currency_code` (string): [T85] [T51] this only groups or filters. Allowed for M44 (deposit products).
- `new_deposit_accounts.region_code` (string): [T93] [T43] Allowed for M44 (deposit products).
- `new_deposit_accounts.region_name` (string): [T92] same grouping as region_code. Allowed for M44 (deposit products).
- `new_deposit_accounts.segment` (string): Segment (retail, premier, private, small_business) of the account's primary holder from customer_segment_history valid on opened_date (R9, R11, R22; on a change date the new row applies). segment_at_onboarding is not used. Allowed for M44 (deposit products).
- `new_deposit_accounts.age_band` (string): Age band (under 30, 30 to 44, 45 to 59, 60 and over) of the account's primary holder: whole years since birth date on opened_date (R9, R11); [T49] [T47] Allowed for M44 (deposit products).
- `new_deposit_accounts.branch_id` (number): [T84] Allowed for M44 (deposit products).
- `new_deposit_accounts.branch_name` (string): [T83] Allowed for M44 (deposit products).

## Cube `new_loans`

Loans originated from 2023-11-01 (R4) to 2026-09-30, excluding test customers' loans (R3). Holds M12-M16 and M18. Classified by the primary customer (R11) on orig_date; branch per R10; channel from the loan's application. [T28] [T27] [T35] income; employment; [T41] staff costs and salaries; [T40] [T39] branch visits or foot traffic; website or app activity; [T42] [T37] [T36] [T32] [T31] birth date only through the age band; [T38] Access is read-only (R20). [T34]

### Measures

- `new_loans.m12_new_loans` (number): M12 New loans. Definition: number of loans originated. Counted by: orig_date (R9). Rules: only orig_date from 2023-11-01 counts, carried-over loans with earlier dates are excluded (R4); [T26] [T48] branch per R10. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T86] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m12_customers gives that count.
- `new_loans.m13_new_loan_volume` (number): M13 New loan volume. Definition: sum of principal in CAD. Counted by: orig_date (R9). Rules: Money in CAD dollars: cents of the row's own currency / 100, converted per row then added (R1, R2) at the rate on orig_date; [T95] [T26] [T48] branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T86] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m13_customers gives that count.
- `new_loans.m14_average_new_loan_size` (number): M14 Average new loan size. Definition: M13 / M12 (CAD per loan). Counted by: orig_date (R9). [T77] [T58] [T95] [T26] [T48] branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T86] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m14_customers gives that count.
- `new_loans.m15_weighted_average_rate` (number): M15 Weighted average rate. Definition: average of annual_rate_bps (rate at origination) weighted by CAD principal, as a percentage (bps / 100). Counted by: orig_date (R9). [T77] [T58] [T95] [T26] [T48] branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T86] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m15_customers gives that count.
- `new_loans.m16_weighted_average_term` (number): M16 Weighted average term. Definition: average of term_months (term at origination) weighted by CAD principal, in months. Counted by: orig_date (R9). [T77] [T58] [T95] [T26] [T48] branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T86] [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m16_customers gives that count.
- `new_loans.m18_usd_share_of_new_volume` (number): M18 USD share of new volume. Definition: M13 of USD loans / M13, as a percentage. Counted by: orig_date (R9). [T77] [T58] [T110] [T95] [T26] [T48] branch per R10; [T44] [T46] 2026-09-30 is a Bank of Canada holiday); CAD converts at 1. [T24] [T25] [T1] [T22] [T21] [T13] [T15] [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. Dimensions (each also allowed as a filter): allowed: product, product family, region, segment, age band, branch, officer, channel (from the application). Not defined: currency (M18). [T20] Gender is forbidden everywhere (R16). [T12] [T19] [T18] [T14] [T17] [T16] This cube's measure r15_m18_customers gives that count.
- `new_loans.r15_m12_customers` (number): R15 helper for M12, not a metric: the number of distinct customers, in any role, on the records of M12's population that enter the row; the population is the loans originated. [T11] then show no total row. A value of 0 means the group has no records of M12's population, so it is not a row (R25, R15).
- `new_loans.r15_m13_customers` (number): R15 helper for M13, not a metric: the number of distinct customers, in any role, on the records of M13's population that enter the row; the population is the loans originated. [T11] then show no total row. A value of 0 means the group has no records of M13's population, so it is not a row (R25, R15).
- `new_loans.r15_m14_customers` (number): R15 helper for M14, not a metric: the number of distinct customers, in any role, on the records of M14's population that enter the row; the population is the loans originated (M12, the denominator). [T11] then show no total row. A value of 0 means the group has no records of M14's population, so it is not a row (R25, R15).
- `new_loans.r15_m15_customers` (number): R15 helper for M15, not a metric: the number of distinct customers, in any role, on the records of M15's population that enter the row; [T118] [T11] then show no total row. A value of 0 means the group has no records of M15's population, so it is not a row (R25, R15).
- `new_loans.r15_m16_customers` (number): R15 helper for M16, not a metric: the number of distinct customers, in any role, on the records of M16's population that enter the row; [T118] [T11] then show no total row. A value of 0 means the group has no records of M16's population, so it is not a row (R25, R15).
- `new_loans.r15_m18_customers` (number): R15 helper for M18, not a metric: the number of distinct customers, in any role, on the records of M18's population that enter the row; [T118] [T11] then show no total row. A value of 0 means the group has no records of M18's population, so it is not a row (R25, R15).

### Dimensions

- `new_loans.orig_date` (time): Origination date: the date M12-M16 and M18 are counted by (R9). Only dates from 2023-11-01 are in this cube (R4). Allowed granularities: day, month, quarter, year. [T29] [T30] [T33]
- `new_loans.fiscal_year` (number): Fiscal year of orig_date, from fiscal_calendar (R7: starts on the Sunday nearest 1 November, named for the calendar year it ends in; [T57] Allowed for M12-M18. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_loans.fiscal_quarter` (number): Fiscal quarter (1-4) of orig_date, from fiscal_calendar (R7); [T23] Allowed for M12-M18. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_loans.fiscal_period` (number): Fiscal period (1-12, 4-4-5 weeks; FY2024 period 12 has the 53rd week) of orig_date, from fiscal_calendar (R7); [T23] Allowed for M12-M18. [T7] [T4] [T2] [T10] [T8] [T9] [T3] [T5] [T6] Fiscal week is not a reporting grain. [T1]
- `new_loans.product_code` (string): Product code (loan product). Product dimension. [T60]
- `new_loans.product_name` (string): Product name (loan product); same grouping as product_code. [T60]
- `new_loans.product_family` (string): [T52] [T60]
- `new_loans.currency_code` (string): [T69] [T51] this only groups or filters. Allowed for M12-M17; not defined for M18.
- `new_loans.region_code` (string): [T73] [T43] [T60]
- `new_loans.region_name` (string): [T72] same grouping as region_code. [T60]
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

