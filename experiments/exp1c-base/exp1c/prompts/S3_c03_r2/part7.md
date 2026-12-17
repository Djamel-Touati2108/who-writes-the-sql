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

