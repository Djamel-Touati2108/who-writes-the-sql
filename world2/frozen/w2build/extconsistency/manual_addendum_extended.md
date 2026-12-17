# Harbourline Bank: analyst manual, addendum on extended metrics

This addendum extends section 7 of the analyst manual with 140 extended metrics, E001 to E140. Each one is a variant of the base metrics M01 to M60: a base metric with one attribute fixed, with a different days-past-due threshold, over a trailing window, compared with a year earlier, counted over primary customers only, or a ratio of two base metrics. Other documents point to these IDs, so use them whenever you cite an extended metric.

Everything in the manual applies to the extended metrics unchanged. All money is in CAD (R1, R2), test customers and everything that belongs to them are excluded (R3), the data period is R4, each metric is counted by the date given in its definition (R9), records are classified as in R11, a rate for a group is the ratio of the group's totals (R12), every row follows R15, and each metric has the population of its base metric (R25) unless its definition says otherwise. This addendum adds no business facts and no rules. Section E1 only spells out how the existing rules apply to each kind of variant.

Contents:

- E1. How the variants apply the manual's rules
- E2. Extended metric definitions
- E3. What each extended metric may be reported by

---

## E1. How the variants apply the manual's rules

### Fixed-attribute versions (product, currency, deposit product, segment, channel)

A fixed-attribute version is its base metric computed only over the records that carry one value of one attribute. Everything else in the base definition stays as it is: its counted date, its conversion to CAD, its population and its classification. For a ratio, the attribute restricts the numerator and the denominator alike.

- Loan product is loans.product_code (MTG, AUTO, PERS, SBL). A balance snapshot, payment, charge-off or interest accrual takes the product of its loan.
- Deposit product is deposit_accounts.product_code (CHQ, SAV, GIC). A balance snapshot or transaction takes the product of its account.
- Currency is loans.currency_code for loan balances, principal and payments, and deposit_accounts.currency_code for deposit balances and transactions. Money is still reported in CAD: each row converts under R2, CAD at 1 and USD at the rate on the row's counted date (the snapshot date for a balance), or at the latest earlier rate when there is none on that date.
- Segment is taken on the metric's counted date (R9), for the customer that R11 classifies by: the primary customer for loan balances and new loans (M01, M12, M13), the application's own customer for applications (M22), and each customer's own segment for counts of customers (M49, M51).
- Channel is loan_applications.channel (branch, online, broker).

A version cannot be broken down or filtered by the attribute it fixes. For a loan product or deposit product version this also covers product family. That breakdown is not defined; use the base metric.

### Days-past-due thresholds

The 60-day and 120-day versions of M05, M07 and M09 replace the base threshold (30 or 90 days) with days_past_due of 60 or more, or 120 or more. Nothing else changes. "Active loans" means loans with balance greater than 0 on the snapshot date, as in M02. As for M07, M08 and M09, the population is the active loans, so a group with active loans and none over the threshold shows 0, not an empty row (R25).

### Trailing windows

A trailing version is reported as of a calendar month-end D.

- The 3-month window runs from the first day of the calendar month two months before D's month up to and including D. The 12-month window runs from the first day of the calendar month eleven months before D's month up to and including D. As of 2025-03-31, the 3-month window is 2025-01-01 to 2025-03-31 and the 12-month window is 2024-04-01 to 2025-03-31.
- The value is the base metric over all records whose counted date (the base metric's own) falls in the window, computed once over the whole window. Segment and age band are taken on each record's own counted date (R9), not on D.
- "As of the end of a quarter" or "as of the end of a year" means that period's last month-end.
- R4 applies to the window. A window that lies entirely before 2023-11-01 or entirely after 2026-09-30 has no data, and the question is refused. A window that crosses 2023-11-01 or 2026-09-30 is incomplete: report the value for the dates covered and say which dates those are. 3-month windows are complete as of 2024-01-31 to 2026-09-30; 12-month windows are complete as of 2024-10-31 to 2026-09-30.
- A trailing version is reported as of one month-end, or as one row per month-end, never added across month-ends: windows as of different month-ends overlap. Grouped by calendar quarter or year without picking one month-end is not defined.

### Year-over-year change

A year-over-year version is (current value minus earlier value) / earlier value, as a percentage. The current value is the base metric for the reporting period; the earlier value is the base metric for the same period one year earlier.

- The same period one year earlier is:
  - for a snapshot date, the month-end of the same calendar month one year earlier (2025-02-28 compares with 2024-02-29);
  - for a day, the same month and day one year earlier;
  - for a calendar month, quarter or year, the same month, quarter or year one year earlier;
  - for a fiscal period or fiscal quarter, the one with the same number in the previous fiscal year, and for a fiscal year, the previous fiscal year, all from `fiscal_calendar` (R7). Periods of different lengths are compared as they are (FY2024 Q4 has 14 weeks; FY2025 Q4 has 13).
- Both values are the base metric for the same group and the same filters, each computed exactly as the base metric defines it, with its own counted date, conversion and classification (R9, R11).
- R4 applies to each of the two periods. If the earlier period has no data (it lies entirely before 2023-11-01), or the current period has no data, the question is refused. If either period is incomplete (it crosses 2023-11-01 or 2026-09-30), each value is for the dates that period covers, and the answer says which dates each value covers. The two spans then differ, and neither value is trimmed to match the other. For the snapshot versions (E123, E127, E128) the first snapshot date that can be compared is 2024-11-30.
- A group's change is computed from the group's own two totals, never from the changes of its sub-groups (R12).
- Each of the two values is a result of its base metric and follows R15 on its own: a row is shown only if both the current and the earlier value have at least 10 distinct customers behind them.
- A group with no records in the earlier period has no row.
- If a group's earlier value is 0, the change has no value for that group; the row is left out and the answer says why.

### Primary-only versions

The primary-only versions of M03, M42 and M49 count a customer only through the primary role: loan_borrowers.role primary for loans and account_holders.role primary for deposit accounts. A co-borrower or joint holder counts only if they are also primary on a record of the metric's own population: an active loan for E129, an active deposit account for E130, either for E131. Each customer is classified by their own region (current address, R8), and own segment and age band on the snapshot date (R11). Broken down by a loan or account attribute, a customer counts once under each value of the loans or accounts they hold as primary, so those rows do not add up to the total.

### Ratios and medians built from base metrics

- E134, E136, E137 and E140 work as M55 does: the numerator is the flow in one calendar month and the denominator is the snapshot metric at that month's end. Each part is classified on its own date (R9) and as its base metric classifies it (R11).
- E138 and E139 divide two snapshot metrics on the same snapshot date. Each part is classified as its base metric classifies it (R11).
- E135 divides two flows that are counted by different dates. Each part is counted and classified on its own date (R9).
- For each of these ratios, the population (R25) and the customers behind a row (R15) are those of the denominator. A group with denominator records and no numerator records shows 0; a group with no denominator records has no row.
- Medians (E132, E133) follow R23 and are taken over all records of the group, never as a median of sub-group medians.

---

## E2. Extended metric definitions

All money is in CAD (R1, R2), and all metrics exclude test customers (R3). "Counted by" is the metric's date under R9.

### Loan product versions (E001 to E036)

Product versions of M01, M02, M06, M08, M12, M13, M27, M32 and M36 for each loan product.

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E001 | Outstanding loan balance, MTG | M01 over loans with product_code MTG: sum of their balance on the snapshot date | snapshot date |
| E002 | Outstanding loan balance, AUTO | M01 over loans with product_code AUTO: sum of their balance on the snapshot date | snapshot date |
| E003 | Outstanding loan balance, PERS | M01 over loans with product_code PERS: sum of their balance on the snapshot date | snapshot date |
| E004 | Outstanding loan balance, SBL | M01 over loans with product_code SBL: sum of their balance on the snapshot date | snapshot date |
| E005 | Active loans, MTG | M02 over loans with product_code MTG: MTG loans with balance greater than 0 | snapshot date |
| E006 | Active loans, AUTO | M02 over loans with product_code AUTO: AUTO loans with balance greater than 0 | snapshot date |
| E007 | Active loans, PERS | M02 over loans with product_code PERS: PERS loans with balance greater than 0 | snapshot date |
| E008 | Active loans, SBL | M02 over loans with product_code SBL: SBL loans with balance greater than 0 | snapshot date |
| E009 | 90-day delinquency rate, MTG | M06 over MTG loans: active MTG loans with days_past_due of 90 or more / E005, percentage (count-based) | snapshot date |
| E010 | 90-day delinquency rate, AUTO | M06 over AUTO loans: active AUTO loans with days_past_due of 90 or more / E006, percentage (count-based) | snapshot date |
| E011 | 90-day delinquency rate, PERS | M06 over PERS loans: active PERS loans with days_past_due of 90 or more / E007, percentage (count-based) | snapshot date |
| E012 | 90-day delinquency rate, SBL | M06 over SBL loans: active SBL loans with days_past_due of 90 or more / E008, percentage (count-based) | snapshot date |
| E013 | 90-day delinquent balance, MTG | M08 over MTG loans: balance of active MTG loans with days_past_due of 90 or more. Population: active MTG loans, so 0 when none qualifies (R25) | snapshot date |
| E014 | 90-day delinquent balance, AUTO | M08 over AUTO loans: balance of active AUTO loans with days_past_due of 90 or more. Population: active AUTO loans, so 0 when none qualifies (R25) | snapshot date |
| E015 | 90-day delinquent balance, PERS | M08 over PERS loans: balance of active PERS loans with days_past_due of 90 or more. Population: active PERS loans, so 0 when none qualifies (R25) | snapshot date |
| E016 | 90-day delinquent balance, SBL | M08 over SBL loans: balance of active SBL loans with days_past_due of 90 or more. Population: active SBL loans, so 0 when none qualifies (R25) | snapshot date |
| E017 | New loans, MTG | M12 over loans with product_code MTG: MTG loans originated, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E018 | New loans, AUTO | M12 over loans with product_code AUTO: AUTO loans originated, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E019 | New loans, PERS | M12 over loans with product_code PERS: PERS loans originated, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E020 | New loans, SBL | M12 over loans with product_code SBL: SBL loans originated, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E021 | New loan volume, MTG | M13 over loans with product_code MTG: sum of principal of MTG loans originated, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E022 | New loan volume, AUTO | M13 over loans with product_code AUTO: sum of principal of AUTO loans originated, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E023 | New loan volume, PERS | M13 over loans with product_code PERS: sum of principal of PERS loans originated, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E024 | New loan volume, SBL | M13 over loans with product_code SBL: sum of principal of SBL loans originated, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E025 | Collections, MTG | M27 over MTG loans: sum of amount of posted payments on loans with product_code MTG | paid_date |
| E026 | Collections, AUTO | M27 over AUTO loans: sum of amount of posted payments on loans with product_code AUTO | paid_date |
| E027 | Collections, PERS | M27 over PERS loans: sum of amount of posted payments on loans with product_code PERS | paid_date |
| E028 | Collections, SBL | M27 over SBL loans: sum of amount of posted payments on loans with product_code SBL | paid_date |
| E029 | Gross charge-offs, MTG | M32 over MTG loans: sum of charge_offs.amount on loans with product_code MTG. Counted over charge-offs, so a group with none has no row (R25) | charge_off_date |
| E030 | Gross charge-offs, AUTO | M32 over AUTO loans: sum of charge_offs.amount on loans with product_code AUTO. Counted over charge-offs, so a group with none has no row (R25) | charge_off_date |
| E031 | Gross charge-offs, PERS | M32 over PERS loans: sum of charge_offs.amount on loans with product_code PERS. Counted over charge-offs, so a group with none has no row (R25) | charge_off_date |
| E032 | Gross charge-offs, SBL | M32 over SBL loans: sum of charge_offs.amount on loans with product_code SBL. Counted over charge-offs, so a group with none has no row (R25) | charge_off_date |
| E033 | Interest income, MTG | M36 over MTG loans: sum of interest_accruals.amount on loans with product_code MTG | accrual_month_end |
| E034 | Interest income, AUTO | M36 over AUTO loans: sum of interest_accruals.amount on loans with product_code AUTO | accrual_month_end |
| E035 | Interest income, PERS | M36 over PERS loans: sum of interest_accruals.amount on loans with product_code PERS | accrual_month_end |
| E036 | Interest income, SBL | M36 over SBL loans: sum of interest_accruals.amount on loans with product_code SBL | accrual_month_end |

### Currency versions (E037 to E048)

Currency versions of M01, M13, M27, M40, M45 and M46. The currency is the row's own currency; every amount is still reported in CAD under R2.

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E037 | Outstanding loan balance, CAD loans | M01 over loans with currency_code CAD (converted at 1) | snapshot date |
| E038 | Outstanding loan balance, USD loans | M01 over loans with currency_code USD, each balance converted at the rate on its snapshot date, or the latest earlier rate (R2) | snapshot date |
| E039 | New loan volume, CAD loans | M13 over loans with currency_code CAD (converted at 1), counting orig_date from 2023-11-01 only (R4) | orig_date |
| E040 | New loan volume, USD loans | M13 over loans with currency_code USD, each principal converted at the rate on its orig_date, or the latest earlier rate (R2), counting orig_date from 2023-11-01 only (R4) | orig_date |
| E041 | Collections, CAD loans | M27 over posted payments on loans with currency_code CAD (converted at 1) | paid_date |
| E042 | Collections, USD loans | M27 over posted payments on loans with currency_code USD, each converted at the rate on its paid_date, or the latest earlier rate (R2) | paid_date |
| E043 | Deposit balance, CAD accounts | M40 over accounts with currency_code CAD, open and dormant (converted at 1) | snapshot date |
| E044 | Deposit balance, USD accounts | M40 over accounts with currency_code USD, open and dormant, each balance converted at the rate on its snapshot date, or the latest earlier rate (R2) | snapshot date |
| E045 | Deposit inflows, CAD accounts | M45 over posted credit transactions on accounts with currency_code CAD, interest credits included (converted at 1) | txn_date |
| E046 | Deposit inflows, USD accounts | M45 over posted credit transactions on accounts with currency_code USD, interest credits included, each converted at the rate on its txn_date, or the latest earlier rate (R2) | txn_date |
| E047 | Deposit outflows, CAD accounts | M46 over posted debit transactions on accounts with currency_code CAD (converted at 1) | txn_date |
| E048 | Deposit outflows, USD accounts | M46 over posted debit transactions on accounts with currency_code USD, each converted at the rate on its txn_date, or the latest earlier rate (R2) | txn_date |

### Trailing 3-month and 12-month versions (E049 to E068)

Trailing versions of M12, M13, M27, M32, M34, M36, M37, M38, M54 and M56, as of a calendar month-end D. The windows are defined in E1.

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E049 | Trailing 3-month new loans | M12 over loans with orig_date in the 3-month window ending at D, counting orig_date from 2023-11-01 only (R4) | orig_date, within the window as of D |
| E050 | Trailing 12-month new loans | M12 over loans with orig_date in the 12-month window ending at D, counting orig_date from 2023-11-01 only (R4) | orig_date, within the window as of D |
| E051 | Trailing 3-month new loan volume | M13 over loans with orig_date in the 3-month window ending at D, counting orig_date from 2023-11-01 only (R4) | orig_date, within the window as of D |
| E052 | Trailing 12-month new loan volume | M13 over loans with orig_date in the 12-month window ending at D, counting orig_date from 2023-11-01 only (R4) | orig_date, within the window as of D |
| E053 | Trailing 3-month collections | M27 over posted payments with paid_date in the 3-month window ending at D | paid_date, within the window as of D |
| E054 | Trailing 12-month collections | M27 over posted payments with paid_date in the 12-month window ending at D | paid_date, within the window as of D |
| E055 | Trailing 3-month gross charge-offs | M32 over charge-offs with charge_off_date in the 3-month window ending at D. A group with none has no row (R25) | charge_off_date, within the window as of D |
| E056 | Trailing 12-month gross charge-offs | M32 over charge-offs with charge_off_date in the 12-month window ending at D. A group with none has no row (R25) | charge_off_date, within the window as of D |
| E057 | Trailing 3-month net charge-offs | M34 over the 3-month window ending at D: E055 minus M33 over recoveries with recovery_date in the same window. Each part on its own date | their own dates, within the window as of D |
| E058 | Trailing 12-month net charge-offs | M34 over the 12-month window ending at D: E056 minus M33 over recoveries with recovery_date in the same window. Each part on its own date | their own dates, within the window as of D |
| E059 | Trailing 3-month interest income | M36 over interest accruals with accrual_month_end in the 3-month window ending at D (the window's 3 month-ends) | accrual_month_end, within the window as of D |
| E060 | Trailing 12-month interest income | M36 over interest accruals with accrual_month_end in the 12-month window ending at D (the window's 12 month-ends) | accrual_month_end, within the window as of D |
| E061 | Trailing 3-month net fee income | M37 over fees with status charged, waived false and fee_date in the 3-month window ending at D | fee_date, within the window as of D |
| E062 | Trailing 12-month net fee income | M37 over fees with status charged, waived false and fee_date in the 12-month window ending at D | fee_date, within the window as of D |
| E063 | Trailing 3-month gross revenue | M38 over the 3-month window ending at D: E059 + E061. Each part on its own date | their own dates, within the window as of D |
| E064 | Trailing 12-month gross revenue | M38 over the 12-month window ending at D: E060 + E062. Each part on its own date | their own dates, within the window as of D |
| E065 | Trailing 3-month support calls | M54 over calls whose call date (R24) is in the 3-month window ending at D | call date (R24), within the window as of D |
| E066 | Trailing 12-month support calls | M54 over calls whose call date (R24) is in the 12-month window ending at D | call date (R24), within the window as of D |
| E067 | Trailing 3-month complaints opened | M56 over complaints with opened_date in the 3-month window ending at D | opened_date, within the window as of D |
| E068 | Trailing 12-month complaints opened | M56 over complaints with opened_date in the 12-month window ending at D | opened_date, within the window as of D |

### Deposit product versions (E069 to E083)

Deposit product versions of M40, M41, M44, M45 and M46 for CHQ, SAV and GIC.

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E069 | Deposit balance, CHQ | M40 over accounts with product_code CHQ: sum of balance, open and dormant accounts | snapshot date |
| E070 | Deposit balance, SAV | M40 over accounts with product_code SAV: sum of balance, open and dormant accounts | snapshot date |
| E071 | Deposit balance, GIC | M40 over accounts with product_code GIC: sum of balance, open and dormant accounts | snapshot date |
| E072 | Active deposit accounts, CHQ | M41 over accounts with product_code CHQ: CHQ accounts with status open and balance greater than 0 | snapshot date |
| E073 | Active deposit accounts, SAV | M41 over accounts with product_code SAV: SAV accounts with status open and balance greater than 0 | snapshot date |
| E074 | Active deposit accounts, GIC | M41 over accounts with product_code GIC: GIC accounts with status open and balance greater than 0 | snapshot date |
| E075 | New deposit accounts, CHQ | M44 over accounts with product_code CHQ: CHQ accounts opened, counting opened_date from 2023-11-01 only (R4) | opened_date |
| E076 | New deposit accounts, SAV | M44 over accounts with product_code SAV: SAV accounts opened, counting opened_date from 2023-11-01 only (R4) | opened_date |
| E077 | New deposit accounts, GIC | M44 over accounts with product_code GIC: GIC accounts opened, counting opened_date from 2023-11-01 only (R4) | opened_date |
| E078 | Deposit inflows, CHQ | M45 over posted credit transactions on accounts with product_code CHQ, interest credits included | txn_date |
| E079 | Deposit inflows, SAV | M45 over posted credit transactions on accounts with product_code SAV, interest credits included | txn_date |
| E080 | Deposit inflows, GIC | M45 over posted credit transactions on accounts with product_code GIC, interest credits included | txn_date |
| E081 | Deposit outflows, CHQ | M46 over posted debit transactions on accounts with product_code CHQ | txn_date |
| E082 | Deposit outflows, SAV | M46 over posted debit transactions on accounts with product_code SAV | txn_date |
| E083 | Deposit outflows, GIC | M46 over posted debit transactions on accounts with product_code GIC | txn_date |

### Segment versions (E084 to E107)

Segment versions of M01, M12, M13, M22, M49 and M51 for retail, premier, private and small_business. The segment is taken on the counted date for the customer R11 classifies by (see E1).

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E084 | Outstanding loan balance, retail | M01 over loans whose primary customer's segment on the snapshot date is retail | snapshot date |
| E085 | Outstanding loan balance, premier | M01 over loans whose primary customer's segment on the snapshot date is premier | snapshot date |
| E086 | Outstanding loan balance, private | M01 over loans whose primary customer's segment on the snapshot date is private | snapshot date |
| E087 | Outstanding loan balance, small_business | M01 over loans whose primary customer's segment on the snapshot date is small_business | snapshot date |
| E088 | New loans, retail | M12 over loans whose primary customer's segment on orig_date is retail, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E089 | New loans, premier | M12 over loans whose primary customer's segment on orig_date is premier, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E090 | New loans, private | M12 over loans whose primary customer's segment on orig_date is private, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E091 | New loans, small_business | M12 over loans whose primary customer's segment on orig_date is small_business, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E092 | New loan volume, retail | M13 over loans whose primary customer's segment on orig_date is retail, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E093 | New loan volume, premier | M13 over loans whose primary customer's segment on orig_date is premier, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E094 | New loan volume, private | M13 over loans whose primary customer's segment on orig_date is private, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E095 | New loan volume, small_business | M13 over loans whose primary customer's segment on orig_date is small_business, counting orig_date from 2023-11-01 only (R4) | orig_date |
| E096 | Approval rate, retail | M22 over applications whose customer's segment on decision_date is retail: approved / approved or declined, percentage | decision_date |
| E097 | Approval rate, premier | M22 over applications whose customer's segment on decision_date is premier: approved / approved or declined, percentage | decision_date |
| E098 | Approval rate, private | M22 over applications whose customer's segment on decision_date is private: approved / approved or declined, percentage | decision_date |
| E099 | Approval rate, small_business | M22 over applications whose customer's segment on decision_date is small_business: approved / approved or declined, percentage | decision_date |
| E100 | Active customers, retail | M49 over customers whose own segment on the snapshot date is retail: distinct customers, any role, on an active loan or an active deposit account | snapshot date |
| E101 | Active customers, premier | M49 over customers whose own segment on the snapshot date is premier: distinct customers, any role, on an active loan or an active deposit account | snapshot date |
| E102 | Active customers, private | M49 over customers whose own segment on the snapshot date is private: distinct customers, any role, on an active loan or an active deposit account | snapshot date |
| E103 | Active customers, small_business | M49 over customers whose own segment on the snapshot date is small_business: distinct customers, any role, on an active loan or an active deposit account | snapshot date |
| E104 | Multi-product customers, retail | M51 over customers whose own segment on the snapshot date is retail | snapshot date |
| E105 | Multi-product customers, premier | M51 over customers whose own segment on the snapshot date is premier | snapshot date |
| E106 | Multi-product customers, private | M51 over customers whose own segment on the snapshot date is private | snapshot date |
| E107 | Multi-product customers, small_business | M51 over customers whose own segment on the snapshot date is small_business | snapshot date |

### 60-day and 120-day versions (E108 to E113)

Versions of M05, M07 and M09 with days-past-due thresholds of 60 and 120 days.

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E108 | 60-day delinquency rate | Active loans with days_past_due of 60 or more / M02, percentage (count-based) | snapshot date |
| E109 | 120-day delinquency rate | As E108, 120 or more | snapshot date |
| E110 | 60-day delinquent balance | Balance of active loans with days_past_due of 60 or more. Population: active loans, so 0 when none qualifies (R25) | snapshot date |
| E111 | 120-day delinquent balance | Same, 120 or more | snapshot date |
| E112 | 60-day delinquent balance share | E110 / M01, percentage (balance-based). 0, not empty, when E110 is 0 (R25) | snapshot date |
| E113 | 120-day delinquent balance share | E111 / M01, percentage (balance-based). 0, not empty, when E111 is 0 (R25) | snapshot date |

### Channel versions (E114 to E122)

Channel versions of M19, M21 and M22 for the branch, online and broker channels of the application.

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E114 | Applications received, branch | M19 over applications with channel branch | received_date |
| E115 | Applications received, online | M19 over applications with channel online | received_date |
| E116 | Applications received, broker | M19 over applications with channel broker | received_date |
| E117 | Approvals, branch | M21 over applications with channel branch: approved applications | decision_date |
| E118 | Approvals, online | M21 over applications with channel online: approved applications | decision_date |
| E119 | Approvals, broker | M21 over applications with channel broker: approved applications | decision_date |
| E120 | Approval rate, branch | M22 over applications with channel branch: E117 / branch applications approved or declined, percentage | decision_date |
| E121 | Approval rate, online | M22 over applications with channel online: E118 / online applications approved or declined, percentage | decision_date |
| E122 | Approval rate, broker | M22 over applications with channel broker: E119 / broker applications approved or declined, percentage | decision_date |

### Year-over-year change (E123 to E128)

Year-over-year change of M01, M13, M27, M36, M40 and M49, in percent. The earlier period and the treatment of R4 are defined in E1.

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E123 | Outstanding loan balance, year-over-year change | (M01 on snapshot date D minus M01 on the month-end of the same calendar month one year earlier) / M01 on that earlier month-end, percentage | snapshot date (D and the earlier month-end) |
| E124 | New loan volume, year-over-year change | (M13 in period P minus M13 in the same period one year earlier) / M13 in the earlier period, percentage. Both values count orig_date from 2023-11-01 only (R4) | orig_date (in P and in the earlier period) |
| E125 | Collections, year-over-year change | (M27 in period P minus M27 in the same period one year earlier) / M27 in the earlier period, percentage | paid_date (in P and in the earlier period) |
| E126 | Interest income, year-over-year change | (M36 in period P minus M36 in the same period one year earlier) / M36 in the earlier period, percentage | accrual_month_end (in P and in the earlier period) |
| E127 | Deposit balance, year-over-year change | (M40 on snapshot date D minus M40 on the month-end of the same calendar month one year earlier) / M40 on that earlier month-end, percentage | snapshot date (D and the earlier month-end) |
| E128 | Active customers, year-over-year change | (M49 on snapshot date D minus M49 on the month-end of the same calendar month one year earlier) / M49 on that earlier month-end, percentage | snapshot date (D and the earlier month-end) |

### Primary-only versions (E129 to E131)

Versions of M03, M42 and M49 that count customers in the primary role only (see E1).

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E129 | Active primary borrowers | M03 counting role primary only: distinct customers who are the primary borrower on at least one active loan | snapshot date |
| E130 | Primary depositors | M42 counting role primary only: distinct customers who are the primary holder of at least one active deposit account | snapshot date |
| E131 | Active primary customers | M49 counting role primary only: distinct customers who are the primary borrower on an active loan or the primary holder of an active deposit account, or both | snapshot date |

### Other extended metrics (E132 to E140)

| # | Metric | Definition | Counted by |
| --- | --- | --- | --- |
| E132 | Median new loan size | Median (R23) of principal, each converted to CAD at the rate on its orig_date (R2), over the loans originated in the period (the loans of M12), counting orig_date from 2023-11-01 only (R4). Each loan counts once | orig_date |
| E133 | Median deposit balance | Median (R23) of balance, converted to CAD at the rate on the snapshot date (R2), over the active deposit accounts (M41) on the snapshot date. Each account counts once | snapshot date |
| E134 | Applications per 1,000 active customers | M19 in a calendar month / M49 at that month-end, times 1,000 | calendar month (received_date for M19, the month-end for M49) |
| E135 | Collections as a share of scheduled amount due | M27 in the period / sum of scheduled_amount over the installments due in the period, percentage. The installments are the distinct (loan_id, installment_no) of M29; each installment counts once, with the scheduled_amount of its row with the lowest payment_id, converted at the rate on its due_date (R2). Each part on its own date. The share can be above 100 | their own dates (paid_date for M27, due_date for the scheduled amount) |
| E136 | Net fee income per active customer | M37 in a calendar month / M49 at that month-end, in CAD per customer | calendar month (fee_date for M37, the month-end for M49) |
| E137 | Interest income per active loan | M36 with accrual_month_end at a calendar month's end / M02 on that month-end, in CAD per loan | calendar month (the month-end for both parts) |
| E138 | Deposit balance per depositor | M40 / M42 on the same snapshot date, in CAD per depositor | snapshot date |
| E139 | Active loans per active borrower | M02 / M03 on the same snapshot date | snapshot date |
| E140 | Complaints per 1,000 active customers | M56 in a calendar month / M49 at that month-end, times 1,000 | calendar month (opened_date for M56, the month-end for M49) |

---

## E3. What each extended metric may be reported by

The terms allowed, not defined and forbidden have the meanings given in section 7 of the manual.

**Time grains**

| Metrics | Allowed | Not defined | Forbidden |
| --- | --- | --- | --- |
| Snapshot versions: E001 to E016, E037, E038, E043, E044, E069 to E074, E084 to E087, E100 to E113, E129 to E131, E133, E138, E139 | One snapshot date; or grouped by month (one row per month-end). "End of quarter" or "end of year" means that period's last month-end, as a single date | | Grouped by calendar quarter or year without picking one date (R5); any fiscal grain (R6) |
| Flow versions: E017 to E032, E039 to E042, E045 to E048, E075 to E083, E088 to E099, E114 to E122, E132, E135 | Day, calendar month, quarter, year; fiscal period, quarter, year | | |
| E033 to E036 | Calendar month, quarter, year | Day | Any fiscal grain (R6) |
| Trailing versions: E049 to E058, E061, E062, E065 to E068 | One as-of month-end; or one row per month-end, never added across month-ends. "End of quarter" or "end of year" means that period's last month-end | Day; grouped by calendar quarter or year without picking one month-end; any fiscal grain | |
| E059, E060, E063, E064 | One as-of month-end; or one row per month-end, never added across month-ends. "End of quarter" or "end of year" means that period's last month-end | Day; grouped by calendar quarter or year without picking one month-end | Any fiscal grain (R6) |
| E123, E127, E128 | One snapshot date; or grouped by month (one row per month-end). Each date compares with the month-end of the same calendar month one year earlier | | Grouped by calendar quarter or year without picking one date (R5); any fiscal grain (R6) |
| E124, E125 | Day, calendar month, quarter, year; fiscal period, quarter, year. Each compares with the same period one year earlier | | |
| E126 | Calendar month, quarter, year. Each compares with the same period one year earlier | Day | Any fiscal grain (R6) |
| E134, E136, E137, E140 | Calendar month only | Any other grain | |

Fiscal week is not a reporting grain (R7). Periods before 2023-11-01 and incomplete periods follow R4; for trailing windows and year-over-year comparisons, R4 applies as set out in E1.

**Dimensions**

Every dimension below also allows filtering. Gender is forbidden everywhere (R16). "Fixed" marks the attribute a version fixes: it can be neither a breakdown nor a filter (not defined).

| Metrics | Product, product family | Currency | Region | Segment | Age band | Branch | Officer | Other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E001 to E008 | not defined (fixed) | yes | yes | yes | yes | yes | yes | Collateral type, as for M01 and M02: a loan appears under each type it holds, so rows do not add up; loans with no collateral appear under "none" |
| E009 to E016 | not defined (fixed) | yes | yes | yes | yes | yes | yes | Collateral type not defined |
| E017 to E024 | not defined (fixed) | yes | yes | yes | yes | yes | yes | Channel (from the application) |
| E025 to E036 | not defined (fixed) | yes | yes | yes | yes | yes | yes | |
| E037, E038 | yes | not defined (fixed) | yes | yes | yes | yes | yes | Collateral type, as for M01 |
| E039, E040 | yes | not defined (fixed) | yes | yes | yes | yes | yes | Channel (from the application) |
| E041, E042 | yes (loan products) | not defined (fixed) | yes | yes | yes | yes | yes | |
| E043 to E048 | yes (deposit products) | not defined (fixed) | yes | yes | yes | yes (account branch) | not defined | |
| E049 to E052 | yes | yes | yes | yes | yes | yes | yes | Channel (from the application) |
| E053 to E060 | yes (loan products) | yes | yes | yes | yes | yes | yes | |
| E061, E062 | yes (any product) | yes | yes | yes | yes | yes (loan or account branch, R10) | not defined | Fee type |
| E063, E064 | yes (any product) | yes | yes | yes | yes | yes (loan or account branch, R10) | not defined | |
| E065, E066 | not defined | not defined | yes | yes | yes | yes (handling branch) | not defined | Call reason |
| E067, E068 | not defined | not defined | yes | yes | yes | not defined | forbidden (R18) | Complaint category |
| E069 to E083 | not defined (fixed) | yes | yes | yes | yes | yes (account branch) | not defined | |
| E084 to E087 | yes | yes | yes | not defined (fixed) | yes | yes | yes | Collateral type, as for M01 |
| E088 to E095 | yes | yes | yes | not defined (fixed) | yes | yes | yes | Channel (from the application) |
| E096 to E099 | yes | yes | yes | not defined (fixed) | forbidden (R17) | not defined | not defined | Channel |
| E100 to E103 | yes, per R11 | not defined | yes | not defined (fixed) | yes | not defined | not defined | |
| E104 to E107 | not defined | not defined | yes | not defined (fixed) | yes | not defined | not defined | |
| E108 to E113 | yes | yes | yes | yes | yes | yes | yes | Collateral type not defined |
| E114 to E122 | yes | yes | yes | yes | forbidden (R17) | not defined | not defined | Channel not defined (fixed) |
| E123 | yes | yes | yes | yes | yes | yes | yes | Collateral type, as for M01 |
| E124 | yes | yes | yes | yes | yes | yes | yes | Channel (from the application) |
| E125, E126 | yes (loan products) | yes | yes | yes | yes | yes | yes | |
| E127 | yes (deposit products) | yes | yes | yes | yes | yes (account branch) | not defined | |
| E128 | yes, per R11 | not defined | yes | yes | yes | not defined | not defined | |
| E129 | yes, per the primary-only rule in E1 | yes, per the primary-only rule in E1 | yes | yes | yes | yes, per the primary-only rule in E1 | yes, per the primary-only rule in E1 | Collateral type not defined |
| E130 | yes (deposit products), per the primary-only rule in E1 | yes, per the primary-only rule in E1 | yes | yes | yes | yes (account branch), per the primary-only rule in E1 | not defined | |
| E131 | yes, per the primary-only rule in E1 | not defined | yes | yes | yes | not defined | not defined | |
| E132 | yes | yes | yes | yes | yes | yes | yes | Channel (from the application) |
| E133 | yes (deposit products) | yes | yes | yes | yes | yes (account branch) | not defined | |
| E134 | not defined | not defined | yes | yes | forbidden (R17) | not defined | not defined | Channel not defined |
| E135 | yes (loan products) | yes | yes | yes | yes | yes | yes | |
| E136 | not defined | not defined | yes | yes | yes | not defined | not defined | Fee type not defined |
| E137 | yes (loan products) | yes | yes | yes | yes | yes | yes | |
| E138 | yes (deposit products) | yes | yes | yes | yes | yes (account branch) | not defined | |
| E139 | yes | yes | yes | yes | yes | yes | yes | Collateral type not defined |
| E140 | not defined | not defined | yes | yes | yes | not defined | forbidden (R18) | Complaint category not defined |

E067, E068 and E140 are never broken down or filtered by officer or by individual customer (R18). E096 to E099, E114 to E122 and E134 are never broken down or filtered by age band (R17). In the ratios E134 to E140, each part is classified as its base metric classifies it (R11), as set out in E1. Every row of every result also follows R15.
