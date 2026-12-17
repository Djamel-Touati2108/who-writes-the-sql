# Model check, round 2: revised Cube model vs independent SQL

Round 1 is kept as `modelcheck_report_round1.md` (with `results_round1.json`, `probe_rows_round1.csv`, `meta_round1.json`).

Checker: independent SQL written from the revised `business_manual.md` (R1 to R25, M01 to M60), `schema.sql` and `value_domains.md` only. No model YAML, Cube-generated SQL or other agent output was read. `meta.json` was refreshed from `/cubejs-api/v1/meta` (31 cubes). Cube was queried through `/cubejs-api/v1/load` with the default timezone (UTC); my SQL ran on Postgres `world2` as `w2_reader`.

Changes to my SQL for round 2, each decided by the revised manual:

- R25: every metric gets its population as a row filter (M02, M04 to M08, M10, M41, M43: active records; M20 to M25: the decided, approved or withdrawn applications; M32 charge-offs; M33 recoveries; M45 posted credits; M46 posted debits; M58, M59 consented contacts; M60 contacts without consent). M07, M08 and the numerators of M09, M11, M18 stay 0 when nothing qualifies. M26, M30 and M31 keep the rows of their wider population so the R14 and M26 cut-off rows still show null.
- R15: the customers behind a row come from the metric's population, the denominator's population for a ratio (M26 judged approvals, M30 and M31 judged installments, M35 and M39 month-end balances, M48 deposits, M52 active customers, M55 active customers), and the counted customers for a count of customers (M03, M17, M42, M49, M50, M51).
- R13 (every month-end counts, including those where the group has no balance): my formula already did this; no change.
- Age band: explicit whole-years formula with the 29 February birthday on 1 March (gives the same results as Postgres age(), which I used in round 1).
- M17 returning customers, M41 meaning reused, fee currency: my round 1 SQL already followed these readings; no change.
- Member names: M32 `charge_offs`, M33 `recoveries`, M45 `deposit_inflows`, M46 `deposit_outflows` (time dimension `event_date` / `txn_date`).

Scoring: money within 0.01% relative or $1; counts exactly; percentages within 0.01 points; other numbers (M16, M25, M52, M55) within 0.01% relative. A row of zeros equals a missing row; null never equals 0 or a missing row. Each probe also runs the metric's `r15_mNN_customers` helper with the same query and compares it, row by row, with my own count of the customers behind the row (exact).

## Totals

- Probes: 238 (the 220 of round 1, rerun, plus 18 new probes P221 to P238 for R25 and the R15 helpers). All 60 metrics are probed at least twice.
- Metric rows compared: 3005. Matching: 3005 (41 of them are a Cube row of 0 against no row on my side). Mismatching: 0.
- Probes fully matching: 238 of 238.
- R15 helpers: 60 distinct helpers (every metric's `r15_mNN_customers`) checked on 3005 rows: 3005 match, 0 mismatch.
- Rows that R15 would suppress (1 to 9 customers, by my count): 592 of 3005.
- Errors from Cube or SQL: 0.

## Probe table

Cube value and my value are the single value for one-row probes. For multi-row probes they show one row, prefixed with its key (the first mismatching row if there is one, else the first row); every row is in `probe_rows.csv`. "R15 helper" is the number of rows where the Cube helper equals my count of customers behind the row. "R15 sup." is the number of rows R15 would leave out.

| ID | Metric | Grain and range | Dimensions (filters) | Rows | Cube value | My value | Match | R15 helper | R15 sup. | Case |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P001 | M01 | single 2026-09-30 | none | 1 | 3,780,333,754.2068 | 3,780,333,754.2068 | yes | 1 of 1 | 0 | R2: no USD rate on 2026-09-30, latest earlier (09-29) |
| P002 | M01 | single 2024-03-31 | currency_code | 2 | CAD: 2,398,361,379.3700 | CAD: 2,398,361,379.3700 | yes | 2 of 2 | 0 | R2: Sunday after Good Friday, rate of 2024-03-28 |
| P003 | M01 | single 2025-06-30 | region_code | 13 | AB: 403,539,550.5249 | AB: 403,539,550.5249 | yes | 13 of 13 | 0 | R8 current address |
| P004 | M01 | single 2024-12-31 | branch_id | 14 | 101: 508,367,350.0753 | 101: 508,367,350.0753 | yes | 14 of 14 | 0 | R10 branch at origination |
| P005 | M01 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 3,426,279,677.5179 | 2026-01-01: 3,426,279,677.5179 | yes | 9 of 9 | 0 | R5 per month-end |
| P006 | M01 | single 2025-12-31 | collateral_type | 7 | cash_deposit: 161,756,429.7451 | cash_deposit: 161,756,429.7451 | yes | 7 of 7 | 0 | collateral type incl. none |
| P007 | M01 | single 2025-03-31 | segment | 4 | premier: 503,273,315.1979 | premier: 503,273,315.1979 | yes | 4 of 4 | 0 | R9 segment on snapshot date |
| P008 | M01 | single 2026-09-30 | officer_id (currency_code=USD) | 59 | 301: 2,509,078.2829 | 301: 2,509,078.2829 | yes | 59 of 59 | 6 | officer, USD filter |
| P009 | M02 | single 2026-09-30 | product_code | 4 | AUTO: 8,052 | AUTO: 8,052 | yes | 4 of 4 | 0 |  |
| P010 | M02 | single 2024-06-30 | collateral_type | 7 | cash_deposit: 748 | cash_deposit: 748 | yes | 7 of 7 | 0 | collateral type incl. none, rows do not add up |
| P011 | M02 | single 2023-11-30 | age_band | 4 | 30 to 44: 5,167 | 30 to 44: 5,167 | yes | 4 of 4 | 0 | R9 age band on snapshot date |
| P012 | M02 | month 2024-01-01..2024-06-30 | currency_code | 12 | 2024-01-01/CAD: 13,176 | 2024-01-01/CAD: 13,176 | yes | 12 of 12 | 0 |  |
| P013 | M03 | single 2026-09-30 | none | 1 | 13,951 | 13,951 | yes | 1 of 1 | 0 | R11 distinct customers any role |
| P014 | M03 | single 2025-09-30 | product_code | 4 | AUTO: 6,006 | AUTO: 6,006 | yes | 4 of 4 | 0 | R11 counts once per product held |
| P015 | M03 | single 2024-12-31 | region_code | 13 | AB: 1,351 | AB: 1,351 | yes | 13 of 13 | 0 | R11 own region |
| P016 | M03 | single 2026-06-30 | segment | 4 | premier: 2,489 | premier: 2,489 | yes | 4 of 4 | 0 | R11 own segment |
| P017 | M03 | single 2025-03-31 | branch_id | 14 | 101: 3,100 | 101: 3,100 | yes | 14 of 14 | 0 | R11 loan attribute: branch |
| P018 | M04 | single 2026-09-30 | none | 1 | 144,779.3556 | 144,779.3556 | yes | 1 of 1 | 0 |  |
| P019 | M04 | single 2025-12-31 | product_family | 3 | business lending: 127,670.3416 | business lending: 127,670.3416 | yes | 3 of 3 | 0 |  |
| P020 | M04 | month 2024-07-01..2024-12-31 | currency_code | 12 | 2024-07-01/CAD: 170,831.9633 | 2024-07-01/CAD: 170,831.9633 | yes | 12 of 12 | 0 |  |
| P021 | M05 | month 2025-01-01..2025-12-31 | none | 12 | 2025-01-01: 0.9238 | 2025-01-01: 0.9238 | yes | 12 of 12 | 0 |  |
| P022 | M05 | single 2026-09-30 | region_code | 13 | AB: 1.0420 | AB: 1.0420 | yes | 13 of 13 | 0 |  |
| P023 | M06 | single 2026-09-30 | product_code | 4 | AUTO: 0.0994 | AUTO: 0.0994 | yes | 4 of 4 | 0 |  |
| P024 | M06 | single 2024-09-30 | age_band | 4 | 30 to 44: 0.2908 | 30 to 44: 0.2908 | yes | 4 of 4 | 0 |  |
| P025 | M07 | single 2026-08-31 | none | 1 | 18,738,704.6554 | 18,738,704.6554 | yes | 1 of 1 | 0 | R2 Monday 08-31 |
| P026 | M07 | single 2025-06-30 | currency_code | 2 | CAD: 9,760,686.3000 | CAD: 9,760,686.3000 | yes | 2 of 2 | 0 |  |
| P027 | M08 | single 2024-03-31 | none | 1 | 3,612,482.7800 | 3,612,482.7800 | yes | 1 of 1 | 0 |  |
| P028 | M08 | single 2026-09-30 | branch_id | 14 | 101: 1,016,645.6100 | 101: 1,016,645.6100 | yes | 14 of 14 | 0 |  |
| P029 | M09 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 0.2071 | 2026-01-01: 0.2071 | yes | 9 of 9 | 0 |  |
| P030 | M09 | single 2025-09-30 | segment | 4 | premier: 0.1673 | premier: 0.1673 | yes | 4 of 4 | 0 |  |
| P031 | M10 | single 2026-09-30 | none | 1 | 1,146 | 1,146 | yes | 1 of 1 | 0 |  |
| P032 | M10 | single 2023-11-30 | product_code | 4 | AUTO: 60 | AUTO: 60 | yes | 4 of 4 | 0 | carried-over modifications before 2023-11-01 |
| P033 | M11 | single 2026-09-30 | none | 1 | 84.7879 | 84.7879 | yes | 1 of 1 | 0 |  |
| P034 | M11 | single 2024-12-31 | product_family | 3 | business lending: 14.4745 | business lending: 14.4745 | yes | 3 of 3 | 0 |  |
| P035 | M11 | single 2026-09-30 | currency_code | 2 | CAD: 86.6391 | CAD: 86.6391 | yes | 2 of 2 | 0 |  |
| P036 | M12 | fiscal year FY2024 | none | 1 | 2024: 5,540 | 2024: 5,540 | yes | 1 of 1 | 0 | R4: FY2024 starts 2023-10-29; carried-over loans 10-29..10-31 excluded |
| P037 | M12 | year 2023-01-01..2023-12-31 | none | 1 | 2023-01-01: 501 | 2023-01-01: 501 | yes | 1 of 1 | 0 | R4 incomplete year 2023 |
| P038 | M12 | quarter 2025-01-01..2025-12-31 | channel | 12 | 2025-01-01/branch: 722 | 2025-01-01/branch: 722 | yes | 12 of 12 | 0 |  |
| P039 | M12 | year 2025-01-01..2025-12-31 | branch_id | 14 | 2025-01-01/101: 1,081 | 2025-01-01/101: 1,081 | yes | 14 of 14 | 0 | R10 |
| P040 | M12 | fiscal quarter FY2025 | product_code | 16 | 2025/1/AUTO: 530 | 2025/1/AUTO: 530 | yes | 16 of 16 | 0 |  |
| P041 | M12 | day 2024-08-18 | branch_id (officer_id=314) | 1 | 2024-08-18/103: 1 | 2024-08-18/103: 1 | yes | 1 of 1 | 1 | R22/R10: officer changed branch on orig_date |
| P042 | M12 | day 2024-06-17 | branch_id (officer_id=316) | 1 | 2024-06-17/105: 1 | 2024-06-17/105: 1 | yes | 1 of 1 | 1 | R22/R10: officer changed branch on orig_date |
| P043 | M13 | fiscal year FY2024 | currency_code | 2 | 2024/CAD: 649,225,100 | 2024/CAD: 649,225,100 | yes | 2 of 2 | 0 | R4 + R2 on orig_date |
| P044 | M13 | month 2024-03-01..2024-03-31 | region_code | 13 | 2024-03-01/AB: 6,978,741.5100 | 2024-03-01/AB: 6,978,741.5100 | yes | 13 of 13 | 5 |  |
| P045 | M13 | year 2026-01-01..2026-12-31 | segment | 4 | 2026-01-01/premier: 119,534,891.4700 | 2026-01-01/premier: 119,534,891.4700 | yes | 4 of 4 | 0 | R4 incomplete 2026 |
| P046 | M13 | day 2024-03-29..2024-04-01 | none (currency_code=USD) | 4 | 2024-03-29: 175,242.7100 | 2024-03-29: 175,242.7100 | yes | 4 of 4 | 4 | R2 Good Friday/weekend fallback |
| P047 | M14 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 42,765.5722 | 2025-01-01/AUTO: 42,765.5722 | yes | 4 of 4 | 0 |  |
| P048 | M14 | quarter 2024-01-01..2024-03-31 | none | 1 | 2024-01-01: 124,062.1826 | 2024-01-01: 124,062.1826 | yes | 1 of 1 | 0 |  |
| P049 | M15 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 7.2474 | 2025-01-01/AUTO: 7.2474 | yes | 4 of 4 | 0 | weighted by CAD principal |
| P050 | M15 | fiscal period FY2026 | currency_code | 24 | 2026/1/CAD: 6.1109 | 2026/1/CAD: 6.1109 | yes | 24 of 24 | 0 |  |
| P051 | M16 | year 2024-01-01..2024-12-31 | product_code | 4 | 2024-01-01/AUTO: 66.3598 | 2024-01-01/AUTO: 66.3598 | yes | 4 of 4 | 0 |  |
| P052 | M16 | fiscal year FY2025 | none | 1 | 2025: 199.4813 | 2025: 199.4813 | yes | 1 of 1 | 0 |  |
| P053 | M17 | fiscal year FY2024 | none | 1 | 2024: 1,630 | 2024: 1,630 | yes | 1 of 1 | 0 | first orig_date incl. carried-over loans; R4 |
| P054 | M17 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 717 | 2025-01-01/AUTO: 717 | yes | 4 of 4 | 0 | classified by loans on first orig_date |
| P055 | M17 | quarter 2026-07-01..2026-09-30 | channel | 3 | 2026-07-01/branch: 222 | 2026-07-01/branch: 222 | yes | 3 of 3 | 0 |  |
| P056 | M17 | month 2024-11-01..2024-11-30 | region_code | 10 | 2024-11-01/AB: 23 | 2024-11-01/AB: 23 | yes | 10 of 10 | 6 |  |
| P057 | M17 | year 2024-01-01..2024-12-31 | branch_id | 14 | 2024-01-01/101: 269 | 2024-01-01/101: 269 | yes | 14 of 14 | 0 |  |
| P058 | M17 | year 2023-01-01..2023-12-31 | age_band | 4 | 2023-01-01/30 to 44: 43 | 2023-01-01/30 to 44: 43 | yes | 4 of 4 | 0 | R4 incomplete year |
| P059 | M18 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 7.8190 | 2025-01-01: 7.8190 | yes | 1 of 1 | 0 |  |
| P060 | M18 | quarter 2024-01-01..2024-12-31 | region_code | 52 | 2024-01-01/AB: 8.6503 | 2024-01-01/AB: 8.6503 | yes | 52 of 52 | 15 |  |
| P061 | M18 | fiscal year FY2026 | channel | 3 | 2026/branch: 9.0574 | 2026/branch: 9.0574 | yes | 3 of 3 | 0 | R4: FY2026 P12 runs past the data |
| P062 | M19 | fiscal year FY2025 | channel | 3 | 2025/branch: 6,901 | 2025/branch: 6,901 | yes | 3 of 3 | 0 |  |
| P063 | M19 | month 2026-09-01..2026-09-30 | product_code | 4 | 2026-09-01/AUTO: 345 | 2026-09-01/AUTO: 345 | yes | 4 of 4 | 0 |  |
| P064 | M19 | year 2024-01-01..2024-12-31 | segment | 4 | 2024-01-01/premier: 1,973 | 2024-01-01/premier: 1,973 | yes | 4 of 4 | 0 | segment on received_date |
| P065 | M19 | day 2024-03-29..2024-03-31 | currency_code | 6 | 2024-03-29/CAD: 37 | 2024-03-29/CAD: 37 | yes | 6 of 6 | 3 |  |
| P066 | M20 | year 2025-01-01..2025-12-31 | region_code | 13 | 2025-01-01/AB: 1,879 | 2025-01-01/AB: 1,879 | yes | 13 of 13 | 0 |  |
| P067 | M20 | fiscal quarter FY2026 | none | 4 | 2026/1: 3,676 | 2026/1: 3,676 | yes | 4 of 4 | 0 |  |
| P068 | M21 | quarter 2025-01-01..2025-12-31 | product_code | 16 | 2025-01-01/AUTO: 599 | 2025-01-01/AUTO: 599 | yes | 16 of 16 | 0 |  |
| P069 | M21 | fiscal year FY2024 | currency_code | 2 | 2024/CAD: 5,703 | 2024/CAD: 5,703 | yes | 2 of 2 | 0 |  |
| P070 | M22 | year 2024-01-01..2024-12-31 | channel | 3 | 2024-01-01/branch: 51.8365 | 2024-01-01/branch: 51.8365 | yes | 3 of 3 | 0 | R12 ratio of totals |
| P071 | M22 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 54.6434 | 2026-01-01: 54.6434 | yes | 9 of 9 | 0 |  |
| P072 | M23 | year 2025-01-01..2025-12-31 | segment | 4 | 2025-01-01/premier: 44.9978 | 2025-01-01/premier: 44.9978 | yes | 4 of 4 | 0 | segment on decision_date |
| P073 | M23 | fiscal year FY2025 | product_family | 3 | 2025/business lending: 49.6332 | 2025/business lending: 49.6332 | yes | 3 of 3 | 0 |  |
| P074 | M24 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 1,313 | 2025-01-01: 1,313 | yes | 1 of 1 | 0 |  |
| P075 | M24 | quarter 2026-01-01..2026-12-31 | channel | 9 | 2026-01-01/branch: 139 | 2026-01-01/branch: 139 | yes | 9 of 9 | 0 |  |
| P076 | M25 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 3 | 2025-01-01: 3 | yes | 1 of 1 | 0 | R23 median |
| P077 | M25 | month 2024-02-01..2024-02-29 | product_code | 4 | 2024-02-01/AUTO: 2 | 2024-02-01/AUTO: 2 | yes | 4 of 4 | 0 | R23 median |
| P078 | M25 | fiscal quarter FY2026 | channel | 12 | 2026/1/branch: 8 | 2026/1/branch: 8 | yes | 12 of 12 | 0 | R23 median |
| P079 | M25 | day 2025-03-03..2025-03-07 | none | 5 | 2025-03-03: 5 | 2025-03-03: 5 | yes | 5 of 5 | 0 | R23 median, small groups |
| P080 | M26 | month 2026-05-01..2026-09-30 | none | 5 | 2026-05-01: 92.0368 | 2026-05-01: 92.0368 | yes | 5 of 5 | 0 | M26 cut-off 2026-08-01; Aug partial, Sep none |
| P081 | M26 | year 2025-01-01..2025-12-31 | channel | 3 | 2025-01-01/branch: 90.5241 | 2025-01-01/branch: 90.5241 | yes | 3 of 3 | 0 |  |
| P082 | M26 | day 2026-07-30..2026-08-03 | none | 5 | 2026-07-30: 87.5000 | 2026-07-30: 87.5000 | yes | 5 of 5 | 0 | M26 cut-off day by day |
| P083 | M26 | fiscal year FY2026 | product_code | 4 | 2026/AUTO: 90.0153 | 2026/AUTO: 90.0153 | yes | 4 of 4 | 0 | M26 cut-off inside FY2026 |
| P084 | M27 | fiscal year FY2025 | none | 1 | 2025: 458,534,725.8826 | 2025: 458,534,725.8826 | yes | 1 of 1 | 0 |  |
| P085 | M27 | month 2026-09-01..2026-09-30 | currency_code | 2 | 2026-09-01/CAD: 39,916,144.5300 | 2026-09-01/CAD: 39,916,144.5300 | yes | 2 of 2 | 0 | R2: 2026-09-30 falls back to 09-29 |
| P086 | M27 | year 2024-01-01..2024-12-31 | branch_id | 14 | 2024-01-01/101: 62,985,247.1573 | 2024-01-01/101: 62,985,247.1573 | yes | 14 of 14 | 0 |  |
| P087 | M27 | day 2024-03-29..2024-04-01 | none (currency_code=USD) | 4 | 2024-03-29: 137,026.1174 | 2024-03-29: 137,026.1174 | yes | 4 of 4 | 0 | R2 fallback on holiday/weekend |
| P088 | M28 | quarter 2025-01-01..2025-12-31 | product_code | 16 | 2025-01-01/AUTO: 3,144,993.8431 | 2025-01-01/AUTO: 3,144,993.8431 | yes | 16 of 16 | 0 |  |
| P089 | M28 | fiscal year FY2026 | region_code | 13 | 2026/AB: 21,223,882.0098 | 2026/AB: 21,223,882.0098 | yes | 13 of 13 | 0 |  |
| P090 | M28 | year 2023-01-01..2023-12-31 | age_band | 4 | 2023-01-01/30 to 44: 6,987,859.2974 | 2023-01-01/30 to 44: 6,987,859.2974 | yes | 4 of 4 | 0 | R4 incomplete |
| P091 | M29 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 20,055 | 2026-01-01: 20,055 | yes | 9 of 9 | 0 |  |
| P092 | M29 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 73,290 | 2025-01-01/AUTO: 73,290 | yes | 4 of 4 | 0 |  |
| P093 | M29 | fiscal period FY2024 | currency_code | 24 | 2024/1/CAD: 9,136 | 2024/1/CAD: 9,136 | yes | 24 of 24 | 0 |  |
| P094 | M30 | month 2026-06-01..2026-09-30 | none | 4 | 2026-06-01: 92.2079 | 2026-06-01: 92.2079 | yes | 4 of 4 | 0 | R14: Sep 2026 unjudged -> null |
| P095 | M30 | year 2025-01-01..2025-12-31 | region_code | 13 | 2025-01-01/AB: 92.7493 | 2025-01-01/AB: 92.7493 | yes | 13 of 13 | 0 |  |
| P096 | M30 | fiscal period FY2026 | none | 12 | 2026/1: 92.0878 | 2026/1: 92.0878 | yes | 12 of 12 | 0 | R14 within FY2026 periods |
| P097 | M30 | year 2026-01-01..2026-12-31 | officer_id (product_code=SBL) | 62 | 2026-01-01/301: 91.1330 | 2026-01-01/301: 91.1330 | yes | 62 of 62 | 3 | R14 partial year |
| P098 | M31 | month 2026-06-01..2026-09-30 | none | 4 | 2026-06-01: 302 | 2026-06-01: 302 | yes | 4 of 4 | 0 | R14: Sep 2026 unjudged -> null |
| P099 | M31 | quarter 2026-07-01..2026-09-30 | product_code | 4 | 2026-07-01/AUTO: 211 | 2026-07-01/AUTO: 211 | yes | 4 of 4 | 0 | R14 quarter partly unjudged |
| P100 | M31 | fiscal year FY2024 | segment | 4 | 2024/premier: 318 | 2024/premier: 318 | yes | 4 of 4 | 0 |  |
| P101 | M31 | day 2026-08-30..2026-09-02 | none | 4 | 2026-08-30: 13 | 2026-08-30: 13 | yes | 4 of 4 | 0 | R14 boundary 2026-08-31 |
| P102 | M32 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 1,519,442.6641 | 2025-01-01/AUTO: 1,519,442.6641 | yes | 4 of 4 | 0 |  |
| P103 | M32 | fiscal year FY2026 | none | 1 | 2026: 16,254,417.3941 | 2026: 16,254,417.3941 | yes | 1 of 1 | 0 |  |
| P104 | M32 | month 2026-09-01..2026-09-30 | currency_code | 2 | 2026-09-01/CAD: 1,430,664.9700 | 2026-09-01/CAD: 1,430,664.9700 | yes | 2 of 2 | 1 |  |
| P105 | M33 | year 2024-01-01..2024-12-31 | product_code | 4 | 2024-01-01/AUTO: 350,974.6199 | 2024-01-01/AUTO: 350,974.6199 | yes | 4 of 4 | 1 |  |
| P106 | M33 | quarter 2026-01-01..2026-12-31 | none | 3 | 2026-01-01: 1,236,807.9793 | 2026-01-01: 1,236,807.9793 | yes | 3 of 3 | 0 |  |
| P107 | M34 | year 2025-01-01..2025-12-31 | region_code | 10 | 2025-01-01/AB: 1,894,278.5825 | 2025-01-01/AB: 1,894,278.5825 | yes | 10 of 10 | 5 |  |
| P108 | M34 | fiscal year FY2025 | segment | 4 | 2025/premier: 253,103.2570 | 2025/premier: 253,103.2570 | yes | 4 of 4 | 0 | each part on its own date |
| P109 | M34 | month 2025-01-01..2025-06-30 | officer_id (product_code=AUTO) | 31 | 2025-01-01/302: 24,755.0800 | 2025-01-01/302: 24,755.0800 | yes | 31 of 31 | 31 |  |
| P110 | M35 | year 2023-01-01..2023-12-31 | none | 1 | 2023-01-01: 0.3915 | 2023-01-01: 0.3915 | yes | 1 of 1 | 0 | R13 incomplete year: 2 month-ends |
| P111 | M35 | quarter 2026-01-01..2026-12-31 | product_code | 12 | 2026-01-01/AUTO: 0.1836 | 2026-01-01/AUTO: 0.1836 | yes | 12 of 12 | 0 | R13 |
| P112 | M35 | year 2025-01-01..2025-12-31 | branch_id | 14 | 2025-01-01/101: 0.1194 | 2025-01-01/101: 0.1194 | yes | 14 of 14 | 0 | R13 by branch |
| P113 | M35 | month 2026-09-01..2026-09-30 | currency_code | 2 | 2026-09-01/CAD: 0.3327 | 2026-09-01/CAD: 0.3327 | yes | 2 of 2 | 0 | R13 month; R2 fallback |
| P114 | M36 | month 2026-07-01..2026-09-30 | currency_code | 6 | 2026-07-01/CAD: 15,675,118.9100 | 2026-07-01/CAD: 15,675,118.9100 | yes | 6 of 6 | 0 | R2: 2026-09-30 accruals use 09-29 rate |
| P115 | M36 | year 2025-01-01..2025-12-31 | officer_id (region_code=ON) | 59 | 2025-01-01/301: 18,260.2442 | 2025-01-01/301: 18,260.2442 | yes | 59 of 59 | 26 |  |
| P116 | M36 | quarter 2024-01-01..2024-12-31 | segment | 16 | 2024-01-01/premier: 4,100,549.0631 | 2024-01-01/premier: 4,100,549.0631 | yes | 16 of 16 | 0 |  |
| P117 | M37 | fiscal year FY2025 | fee_type | 7 | 2025/annual_review: 2,029,085.2284 | 2025/annual_review: 2,029,085.2284 | yes | 7 of 7 | 0 |  |
| P118 | M37 | year 2025-01-01..2025-12-31 | product_code | 5 | 2025-01-01/AUTO: 119,919.4443 | 2025-01-01/AUTO: 119,919.4443 | yes | 5 of 5 | 0 | any product |
| P119 | M37 | month 2024-03-01..2024-03-31 | branch_id | 14 | 2024-03-01/101: 49,579.3272 | 2024-03-01/101: 49,579.3272 | yes | 14 of 14 | 0 | loan or account branch |
| P120 | M37 | day 2026-09-28..2026-09-30 | currency_code | 6 | 2026-09-28/CAD: 16,281.5000 | 2026-09-28/CAD: 16,281.5000 | yes | 6 of 6 | 1 | R2 fallback |
| P121 | M38 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 171,806,511.3403 | 2025-01-01: 171,806,511.3403 | yes | 1 of 1 | 0 |  |
| P122 | M38 | quarter 2026-01-01..2026-12-31 | product_family | 12 | 2026-01-01/business lending: 12,264,886.7702 | 2026-01-01/business lending: 12,264,886.7702 | yes | 12 of 12 | 0 |  |
| P123 | M38 | month 2026-09-01..2026-09-30 | branch_id | 14 | 2026-09-01/101: 2,829,563.4497 | 2026-09-01/101: 2,829,563.4497 | yes | 14 of 14 | 0 |  |
| P124 | M38 | year 2024-01-01..2024-12-31 | age_band | 4 | 2024-01-01/30 to 44: 52,488,188.9407 | 2024-01-01/30 to 44: 52,488,188.9407 | yes | 4 of 4 | 0 | each part classified on its own date |
| P125 | M39 | year 2024-01-01..2024-12-31 | none | 1 | 2024-01-01: 4.9928 | 2024-01-01: 4.9928 | yes | 1 of 1 | 0 | R13 |
| P126 | M39 | quarter 2025-01-01..2025-12-31 | currency_code | 8 | 2025-01-01/CAD: 5.0305 | 2025-01-01/CAD: 5.0305 | yes | 8 of 8 | 0 | R13 |
| P127 | M39 | year 2026-01-01..2026-12-31 | region_code | 13 | 2026-01-01/AB: 5.2054 | 2026-01-01/AB: 5.2054 | yes | 13 of 13 | 0 | R13 incomplete year: 9 month-ends |
| P128 | M39 | quarter 2023-10-01..2023-12-31 | officer_id (product_code=MTG) | 56 | 2023-10-01/301: 3.7877 | 2023-10-01/301: 3.7877 | yes | 56 of 56 | 0 | R13 Q4 2023: 2 month-ends |
| P129 | M40 | single 2026-09-30 | currency_code | 2 | CAD: 364,345,691.7900 | CAD: 364,345,691.7900 | yes | 2 of 2 | 0 | R2 fallback |
| P130 | M40 | month 2025-01-01..2025-12-31 | none | 12 | 2025-01-01: 369,291,925.5311 | 2025-01-01: 369,291,925.5311 | yes | 12 of 12 | 0 |  |
| P131 | M40 | single 2024-03-31 | branch_id | 14 | 101: 66,394,391.4840 | 101: 66,394,391.4840 | yes | 14 of 14 | 0 | R2 Good Friday fallback |
| P132 | M40 | single 2025-08-31 | product_code | 3 | CHQ: 103,804,653.6131 | CHQ: 103,804,653.6131 | yes | 3 of 3 | 0 | Sunday month-end |
| P133 | M41 | single 2026-09-30 | product_code | 3 | CHQ: 12,260 | CHQ: 12,260 | yes | 3 of 3 | 0 |  |
| P134 | M41 | single 2025-06-30 | age_band | 4 | 30 to 44: 5,752 | 30 to 44: 5,752 | yes | 4 of 4 | 0 |  |
| P135 | M42 | single 2026-09-30 | none | 1 | 15,488 | 15,488 | yes | 1 of 1 | 0 | R11 any role |
| P136 | M42 | single 2025-12-31 | product_code | 3 | CHQ: 10,614 | CHQ: 10,614 | yes | 3 of 3 | 0 | R11 once per product |
| P137 | M42 | single 2024-06-30 | branch_id | 14 | 101: 3,144 | 101: 3,144 | yes | 14 of 14 | 0 |  |
| P138 | M43 | single 2026-09-30 | product_code | 3 | CHQ: 9,419.8085 | CHQ: 9,419.8085 | yes | 3 of 3 | 0 |  |
| P139 | M43 | single 2025-03-31 | segment | 4 | premier: 34,474.5513 | premier: 34,474.5513 | yes | 4 of 4 | 0 |  |
| P140 | M44 | fiscal year FY2024 | none | 1 | 2024: 2,386 | 2024: 2,386 | yes | 1 of 1 | 0 | R4: FY2024 accounts opened 10-29..10-31 excluded |
| P141 | M44 | year 2025-01-01..2025-12-31 | product_code | 3 | 2025-01-01/CHQ: 1,995 | 2025-01-01/CHQ: 1,995 | yes | 3 of 3 | 0 |  |
| P142 | M44 | quarter 2024-01-01..2024-12-31 | branch_id | 56 | 2024-01-01/101: 109 | 2024-01-01/101: 109 | yes | 56 of 56 | 3 |  |
| P143 | M44 | year 2023-01-01..2023-12-31 | region_code | 10 | 2023-01-01/AB: 38 | 2023-01-01/AB: 38 | yes | 10 of 10 | 3 | R4 incomplete year |
| P144 | M45 | month 2026-09-01..2026-09-30 | currency_code | 2 | 2026-09-01/CAD: 94,258,236.9200 | 2026-09-01/CAD: 94,258,236.9200 | yes | 2 of 2 | 0 |  |
| P145 | M45 | fiscal year FY2025 | product_code | 3 | 2025/CHQ: 1,026,686,664.8528 | 2025/CHQ: 1,026,686,664.8528 | yes | 3 of 3 | 0 |  |
| P146 | M46 | year 2025-01-01..2025-12-31 | region_code | 13 | 2025-01-01/AB: 139,544,336.4149 | 2025-01-01/AB: 139,544,336.4149 | yes | 13 of 13 | 0 |  |
| P147 | M46 | fiscal period FY2026 | none | 12 | 2026/1: 92,213,743.3657 | 2026/1: 92,213,743.3657 | yes | 12 of 12 | 0 |  |
| P148 | M47 | quarter 2025-01-01..2025-12-31 | none | 4 | 2025-01-01: 5,352,474.1388 | 2025-01-01: 5,352,474.1388 | yes | 4 of 4 | 0 |  |
| P149 | M47 | year 2024-01-01..2024-12-31 | segment | 4 | 2024-01-01/premier: 7,270,767.6618 | 2024-01-01/premier: 7,270,767.6618 | yes | 4 of 4 | 0 |  |
| P150 | M47 | day 2024-03-29..2024-04-01 | currency_code | 8 | 2024-03-29/CAD: 2,137,687.0500 | 2024-03-29/CAD: 2,137,687.0500 | yes | 8 of 8 | 0 | R2 fallback |
| P151 | M48 | single 2026-09-30 | none | 1 | 908.8128 | 908.8128 | yes | 1 of 1 | 0 | R2 fallback both sides |
| P152 | M48 | single 2025-12-31 | currency_code | 2 | CAD: 936.8841 | CAD: 936.8841 | yes | 2 of 2 | 0 | own primary customers |
| P153 | M48 | single 2024-03-31 | region_code | 13 | AB: 756.0687 | AB: 756.0687 | yes | 13 of 13 | 0 |  |
| P154 | M48 | month 2025-01-01..2025-12-31 | segment | 48 | 2025-01-01/premier: 479.4174 | 2025-01-01/premier: 479.4174 | yes | 48 of 48 | 0 | segment of each side on snapshot date |
| P155 | M49 | single 2026-09-30 | none | 1 | 18,311 | 18,311 | yes | 1 of 1 | 0 |  |
| P156 | M49 | single 2025-09-30 | product_code | 7 | AUTO: 6,006 | AUTO: 6,006 | yes | 7 of 7 | 0 | R11 once per product |
| P157 | M49 | single 2024-12-31 | region_code | 13 | AB: 1,786 | AB: 1,786 | yes | 13 of 13 | 0 |  |
| P158 | M49 | month 2026-04-01..2026-09-30 | age_band | 24 | 2026-04-01/30 to 44: 5,350 | 2026-04-01/30 to 44: 5,350 | yes | 24 of 24 | 0 |  |
| P159 | M50 | fiscal year FY2024 | none | 1 | 2024: 2,170 | 2024: 2,170 | yes | 1 of 1 | 0 | R4: customers created 10-29..10-31 excluded |
| P160 | M50 | year 2025-01-01..2025-12-31 | region_code | 13 | 2025-01-01/AB: 389 | 2025-01-01/AB: 389 | yes | 13 of 13 | 3 |  |
| P161 | M50 | quarter 2026-01-01..2026-12-31 | segment | 12 | 2026-01-01/premier: 90 | 2026-01-01/premier: 90 | yes | 12 of 12 | 0 | segment on created_at |
| P162 | M50 | month 2023-11-01..2023-12-31 | age_band | 8 | 2023-11-01/30 to 44: 35 | 2023-11-01/30 to 44: 35 | yes | 8 of 8 | 0 |  |
| P163 | M51 | single 2026-09-30 | none | 1 | 13,071 | 13,071 | yes | 1 of 1 | 0 |  |
| P164 | M51 | single 2025-06-30 | age_band | 4 | 30 to 44: 3,632 | 30 to 44: 3,632 | yes | 4 of 4 | 0 |  |
| P165 | M51 | single 2024-12-31 | region_code | 13 | AB: 1,360 | AB: 1,360 | yes | 13 of 13 | 1 |  |
| P166 | M52 | single 2026-09-30 | none | 1 | 2.4390 | 2.4390 | yes | 1 of 1 | 0 |  |
| P167 | M52 | single 2024-12-31 | segment | 4 | premier: 2.5194 | premier: 2.5194 | yes | 4 of 4 | 0 |  |
| P168 | M52 | month 2025-01-01..2025-06-30 | none | 6 | 2025-01-01: 2.5066 | 2025-01-01: 2.5066 | yes | 6 of 6 | 0 |  |
| P169 | M53 | single 2026-09-30 | none | 1 | 6,476 | 6,476 | yes | 1 of 1 | 0 | R22 membership on date |
| P170 | M53 | month 2025-01-01..2025-12-31 | none | 12 | 2025-01-01: 3,891 | 2025-01-01: 3,891 | yes | 12 of 12 | 0 |  |
| P171 | M53 | single 2023-11-30 | none | 1 | 2,987 | 2,987 | yes | 1 of 1 | 0 |  |
| P172 | M54 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 690 | 2026-01-01: 690 | yes | 9 of 9 | 0 | R24 call date |
| P173 | M54 | year 2025-01-01..2025-12-31 | branch_id | 14 | 2025-01-01/101: 1,224 | 2025-01-01/101: 1,224 | yes | 14 of 14 | 0 | handling branch |
| P174 | M54 | day 2024-03-09..2024-03-11 | none | 3 | 2024-03-09: 11 | 2024-03-09: 11 | yes | 3 of 3 | 0 | R24 around DST change |
| P175 | M54 | fiscal year FY2025 | reason_code | 9 | 2025/ACCOUNT_UPDATE: 825 | 2025/ACCOUNT_UPDATE: 825 | yes | 9 of 9 | 0 |  |
| P176 | M54 | day 2023-11-01..2023-11-02 | region_code | 12 | 2023-11-01/BC: 2 | 2023-11-01/BC: 2 | yes | 12 of 12 | 12 |  |
| P177 | M55 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 41.6843 | 2026-01-01: 41.6843 | yes | 9 of 9 | 0 |  |
| P178 | M55 | month 2025-01-01..2025-03-31 | region_code | 39 | 2025-01-01/AB: 43.6947 | 2025-01-01/AB: 43.6947 | yes | 39 of 39 | 0 |  |
| P179 | M55 | month 2024-06-01..2024-06-30 | segment | 4 | 2024-06-01/premier: 30.6533 | 2024-06-01/premier: 30.6533 | yes | 4 of 4 | 0 | each part on own date |
| P180 | M56 | year 2025-01-01..2025-12-31 | category | 7 | 2025-01-01/account_access: 112 | 2025-01-01/account_access: 112 | yes | 7 of 7 | 0 |  |
| P181 | M56 | fiscal year FY2026 | segment | 4 | 2026/premier: 195 | 2026/premier: 195 | yes | 4 of 4 | 0 |  |
| P182 | M56 | month 2026-09-01..2026-09-30 | age_band | 4 | 2026-09-01/30 to 44: 30 | 2026-09-01/30 to 44: 30 | yes | 4 of 4 | 0 |  |
| P183 | M57 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 67.1082 | 2025-01-01: 67.1082 | yes | 1 of 1 | 0 |  |
| P184 | M57 | quarter 2026-01-01..2026-12-31 | category | 21 | 2026-01-01/account_access: 64.8649 | 2026-01-01/account_access: 64.8649 | yes | 21 of 21 | 0 |  |
| P185 | M57 | fiscal quarter FY2024 | region_code | 43 | 2024/1/AB: 72.2222 | 2024/1/AB: 72.2222 | yes | 43 of 43 | 25 |  |
| P186 | M58 | year 2025-01-01..2025-12-31 | campaign_channel | 3 | 2025-01-01/email: 10,388 | 2025-01-01/email: 10,388 | yes | 3 of 3 | 0 | R19 consent |
| P187 | M58 | fiscal year FY2025 | none | 1 | 2025: 21,710 | 2025: 21,710 | yes | 1 of 1 | 0 |  |
| P188 | M58 | quarter 2024-01-01..2024-12-31 | campaign_id | 14 | 2024-01-01/101: 493 | 2024-01-01/101: 493 | yes | 14 of 14 | 0 |  |
| P189 | M59 | year 2025-01-01..2025-12-31 | campaign_id | 11 | 2025-01-01/110: 0.9626 | 2025-01-01/110: 0.9626 | yes | 11 of 11 | 0 |  |
| P190 | M59 | quarter 2024-01-01..2024-12-31 | segment | 16 | 2024-01-01/premier: 9.1581 | 2024-01-01/premier: 9.1581 | yes | 16 of 16 | 0 |  |
| P191 | M59 | fiscal year FY2026 | age_band | 4 | 2026/30 to 44: 6.2053 | 2026/30 to 44: 6.2053 | yes | 4 of 4 | 0 |  |
| P192 | M60 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 718 | 2025-01-01: 718 | yes | 1 of 1 | 0 |  |
| P193 | M60 | year 2026-01-01..2026-12-31 | campaign_channel | 3 | 2026-01-01/email: 298 | 2026-01-01/email: 298 | yes | 3 of 3 | 0 |  |
| P194 | M60 | month 2024-01-01..2024-06-30 | region_code | 75 | 2024-01-01/AB: 10 | 2024-01-01/AB: 10 | yes | 75 of 75 | 34 |  |
| P195 | M09 | single 2026-09-30 | officer_id | 62 | 301: 0.0153 | 301: 0.0153 | yes | 62 of 62 | 0 | zero-numerator groups (no 90+ balance) |
| P196 | M08 | single 2026-09-30 | officer_id | 62 | 301: 10,740.7200 | 301: 10,740.7200 | yes | 62 of 62 | 0 | zero 90+ balance groups |
| P197 | M07 | single 2023-11-30 | region_code | 13 | AB: 1,079,091.7096 | AB: 1,079,091.7096 | yes | 13 of 13 | 0 | zero 30+ balance groups |
| P198 | M11 | single 2026-09-30 | product_code | 4 | AUTO: 100 | AUTO: 100 | yes | 4 of 4 | 0 | unsecured products -> 0% |
| P199 | M18 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 17.9630 | 2025-01-01/AUTO: 17.9630 | yes | 4 of 4 | 0 | products without USD loans -> 0% |
| P200 | M18 | month 2025-01-01..2025-03-31 | branch_id | 42 | 2025-01-01/101: 6.0912 | 2025-01-01/101: 6.0912 | yes | 42 of 42 | 5 | branches without USD loans |
| P201 | M33 | month 2025-01-01..2025-03-31 | region_code | 17 | 2025-01-01/AB: 31,553.9200 | 2025-01-01/AB: 31,553.9200 | yes | 17 of 17 | 17 | groups with charge-offs but no recoveries |
| P202 | M32 | month 2025-01-01..2025-03-31 | region_code | 16 | 2025-01-01/AB: 13,727.7919 | 2025-01-01/AB: 13,727.7919 | yes | 16 of 16 | 16 | groups with recoveries but no charge-offs |
| P203 | M35 | month 2025-01-01..2025-03-31 | region_code | 39 | 2025-01-01/AB: -0.0570 | 2025-01-01/AB: -0.0570 | yes | 39 of 39 | 0 | R13 groups with no charge-offs |
| P204 | M10 | single 2023-11-30 | region_code | 13 | AB: 16 | AB: 16 | yes | 13 of 13 | 0 | groups with no modified loans |
| P205 | M05 | single 2026-09-30 | officer_id (product_code=SBL) | 62 | 301: 0 | 301: 0 | yes | 62 of 62 | 3 | groups with no delinquency |
| P206 | M59 | month 2025-01-01..2025-03-31 | campaign_id | 6 | 2025-01-01/110: 0.9626 | 2025-01-01/110: 0.9626 | yes | 6 of 6 | 0 | campaign months with no response |
| P207 | M60 | quarter 2025-01-01..2025-12-31 | campaign_id | 15 | 2025-01-01/110: 30 | 2025-01-01/110: 30 | yes | 15 of 15 | 1 | campaigns with zero breaches |
| P208 | M26 | month 2025-01-01..2025-03-31 | product_code | 12 | 2025-01-01/AUTO: 87.5000 | 2025-01-01/AUTO: 87.5000 | yes | 12 of 12 | 0 | pull-through by product |
| P209 | M57 | month 2025-01-01..2025-03-31 | category | 21 | 2025-01-01/account_access: 55.5556 | 2025-01-01/account_access: 55.5556 | yes | 21 of 21 | 9 | categories with no within-15 resolution |
| P210 | M46 | day 2025-06-01 | branch_id | 14 | 2025-06-01/101: 785,997.3832 | 2025-06-01/101: 785,997.3832 | yes | 14 of 14 | 0 | Sunday: branches with credits but no debits |
| P211 | M45 | day 2025-06-01 | branch_id | 14 | 2025-06-01/101: 799,610.3530 | 2025-06-01/101: 799,610.3530 | yes | 14 of 14 | 0 | Sunday: branches with debits but no credits |
| P212 | M47 | day 2025-06-01 | branch_id | 14 | 2025-06-01/101: 13,612.9698 | 2025-06-01/101: 13,612.9698 | yes | 14 of 14 | 0 |  |
| P213 | M31 | month 2025-01-01..2025-03-31 | branch_id (product_code=SBL) | 42 | 2025-01-01/101: 3 | 2025-01-01/101: 3 | yes | 42 of 42 | 0 | groups with zero missed |
| P214 | M24 | month 2025-01-01..2025-03-31 | region_code | 35 | 2025-01-01/AB: 14 | 2025-01-01/AB: 14 | yes | 35 of 35 | 14 | zero withdrawals groups |
| P215 | M34 | month 2025-01-01..2025-03-31 | region_code | 20 | 2025-01-01/AB: -17,826.1281 | 2025-01-01/AB: -17,826.1281 | yes | 20 of 20 | 17 | groups with only charge-offs or only recoveries |
| P216 | M47 | day 2025-06-01..2025-06-07 | product_code | 21 | 2025-06-01/CHQ: -933,797.6232 | 2025-06-01/CHQ: -933,797.6232 | yes | 21 of 21 | 3 | groups with one flow direction only |
| P217 | M46 | day 2025-06-01..2025-06-07 | product_code | 19 | 2025-06-01/CHQ: 3,582,066.7726 | 2025-06-01/CHQ: 3,582,066.7726 | yes | 19 of 19 | 5 | groups with no debits |
| P218 | M38 | quarter 2025-01-01..2025-06-30 | product_code | 10 | 2025-01-01/AUTO: 3,211,483.4069 | 2025-01-01/AUTO: 3,211,483.4069 | yes | 10 of 10 | 0 | deposit products: fees only, no interest part |
| P219 | M08 | single 2025-06-30 | product_code (region_code=YT) | 4 | AUTO: 0 | AUTO: 0 | yes | 4 of 4 | 3 | zero 90+ balance groups |
| P220 | M45 | month 2025-01-01..2025-03-31 | product_code (region_code=NU) | 7 | 2025-01-01/CHQ: 126,201.2400 | 2025-01-01/CHQ: 126,201.2400 | yes | 7 of 7 | 2 |  |
| P221 | M33 | year 2025-01-01..2025-12-31 | officer_id | 53 | 2025-01-01/301: 22,882.3300 | 2025-01-01/301: 22,882.3300 | yes | 53 of 53 | 53 | R25: officers with charge-offs but no recoveries have no M33 row |
| P222 | M32 | month 2026-01-01..2026-09-30 | product_code | 32 | 2026-01-01/AUTO: 23,797.8000 | 2026-01-01/AUTO: 23,797.8000 | yes | 32 of 32 | 21 | R25: groups with recoveries only have no M32 row |
| P223 | M45 | day 2025-06-01..2025-06-07 | product_code | 21 | 2025-06-01/CHQ: 2,648,269.1494 | 2025-06-01/CHQ: 2,648,269.1494 | yes | 21 of 21 | 3 | R25: groups with no credits have no M45 row |
| P224 | M46 | day 2025-06-01..2025-06-07 | branch_id (product_code=GIC) | 9 | 2025-06-01/111: 41,676.7600 | 2025-06-01/111: 41,676.7600 | yes | 9 of 9 | 9 | R25: GIC branch-days with no debits have no M46 row |
| P225 | M07 | single 2026-09-30 | officer_id | 62 | 301: 52,286.3774 | 301: 52,286.3774 | yes | 62 of 62 | 0 | R25: active loans, none 30+ -> 0 |
| P226 | M09 | single 2023-11-30 | region_code | 13 | AB: 0.0101 | AB: 0.0101 | yes | 13 of 13 | 0 | R25: M09 numerator 0, not empty |
| P227 | M11 | single 2025-06-30 | region_code (product_code=PERS) | 13 | AB: 0 | AB: 0 | yes | 13 of 13 | 2 | R25: unsecured product -> 0% |
| P228 | M18 | quarter 2026-01-01..2026-12-31 | product_code | 12 | 2026-01-01/AUTO: 18.3253 | 2026-01-01/AUTO: 18.3253 | yes | 12 of 12 | 0 | R25: products without USD loans -> 0% |
| P229 | M34 | month 2025-01-01..2025-06-30 | officer_id | 134 | 2025-01-01/301: 14,528.5300 | 2025-01-01/301: 14,528.5300 | yes | 134 of 134 | 134 | R25: M34 row exists with one part only |
| P230 | M47 | day 2025-06-01..2025-06-07 | branch_id (product_code=GIC) | 43 | 2025-06-01/101: 204,000 | 2025-06-01/101: 204,000 | yes | 43 of 43 | 43 | R25: M47 row exists with one direction only |
| P231 | M08 | month 2026-01-01..2026-09-30 | segment (region_code=NU) | 34 | 2026-01-01/premier: 0 | 2026-01-01/premier: 0 | yes | 34 of 34 | 25 | R25: 0 rows for 90+ balance |
| P232 | M33 | fiscal quarter FY2026 | region_code | 28 | 2026/1/AB: 283,026.2848 | 2026/1/AB: 283,026.2848 | yes | 28 of 28 | 17 | R25 at fiscal grain |
| P233 | M10 | single 2023-11-30 | officer_id | 56 | 301: 6 | 301: 6 | yes | 56 of 56 | 0 | population of M10 (R15 helper check) |
| P234 | M31 | month 2026-01-01..2026-09-30 | region_code | 117 | 2026-01-01/AB: 30 | 2026-01-01/AB: 30 | yes | 117 of 117 | 0 | population of M31 (R15 helper check), R14 |
| P235 | M53 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 5,181 | 2026-01-01: 5,181 | yes | 9 of 9 | 0 | R15 customers behind M53 |
| P236 | M51 | single 2026-09-30 | segment | 4 | premier: 2,489 | premier: 2,489 | yes | 4 of 4 | 0 | R15: counted customers |
| P237 | M24 | year 2025-01-01..2025-12-31 | channel | 3 | 2025-01-01/branch: 577 | 2025-01-01/branch: 577 | yes | 3 of 3 | 0 | population of M24 |
| P238 | M21 | month 2026-07-01..2026-09-30 | product_code | 12 | 2026-07-01/AUTO: 228 | 2026-07-01/AUTO: 228 | yes | 12 of 12 | 0 | population of M21 |

## Round 1 findings, rechecked

Round 1 found 96 rows (11 probes) where Cube showed null and my SQL showed 0. All 96 are now resolved.

- **Filtered sums and ratio numerators, 87 rows.** M07, M08 and the numerators of M09, M11 and M18 now give 0 for groups that have active loans or new loans but nothing qualifying. This matches the first two R25 bullets. Probes: P060, P195 to P200, P219, and the new P225 to P228 and P231. Cube shows each of these rows with value 0; none is missing.
- **Single-part flows, 9 rows.** M32, M33, M45 and M46 no longer emit a row for a group without their own records (third R25 bullet). Probes: P201, P202, P217, and the new P221 to P224 and P232. Every row on either side is present on both, so Cube emits no row where my population is empty.
- **Composite flows.** M34 and M47 still show a row when only one part is present (P215, P216, P229, P230). That is right, because their populations hold both parts.

The rule-driven cases from round 1 still all match. These are R2 FX fallback, R3, R4 (FY2024 still 5,540 new loans), R9/R22 history and the branch change on orig_date, R10, R11, R12, R13, R14, R19, R23, R24, the M26 cut-off, collateral "none", M17 and M48.

## R15 helpers

All 60 `r15_mNN_customers` helpers were checked on every row of every probe: 3,005 rows, all exact. The helpers agree with my reading of R15 in the cases that could have gone either way:

- **Ratios** use the denominator's population: M26 judged approvals, M30 and M31 judged installments, M35 and M39 month-end balances, M48 deposit accounts only, M52 and M55 active customers.
- **Counts of customers** use the counted customers. M51 counts only customers with two or more products (P163 to P165, P236). M03, M17, M42, M49 and M50 use the customers themselves.
- **M10** uses active loans as its population, not only the modified ones (P233). **M31** uses judged installments, so a September 2026 row has 0 customers behind it (P234).
- **M53** uses household members on an active loan whose membership is valid on the date. For example, 7,228 customers stand behind 5,181 households at 2026-01-31 (P235).

## Mismatches

None. No metric value and no R15 helper value differs.

## Scored as matches but worth a look

41 rows are present in Cube with value 0 and absent on my side. Under the round 2 convention (a row of zeros equals a missing row) they count as matches:

- M60 by region and month, P194: 31 rows. Each is a region-month whose contacts all had valid consent.
- M24 by region and month, P214: 10 rows. Each is a region-month with decided but no withdrawn applications.

R25 says a row exists only when the metric's population has records in the group. The model's own M24 and M60 helpers give 0 customers for exactly these rows, so for R15 the model treats the population as the withdrawals and the breaches. Yet it still emits the rows. Strictly under R25, those rows should not appear. This is cosmetic and does not change any number. The fix is either to drop the rows or to state in R25 that the population of M24 and M60 is wider.

## Remaining ambiguities

1. **Populations of conditional counts.** R25 does not name the population for conditional counts other than those in its bullets (M10, M21, M24, M31, M58, M60). The model takes a wide population for M10 (active loans) and M31 (judged installments), and a narrow one for M24 and M60 in R15, while still showing their zero rows. The manual should list these populations.
2. **Unjudged rows under R15.** An R14 or M26 "not yet judged" row exists, because its installments or approvals exist. But the ratio's R15 population is empty, so 0 customers are behind it. R15 suppresses only rows with 1 to 9 customers, so the null row is shown. The manual does not say whether that is intended. Cube and I both show it.
3. **M53 under R15.** M53 counts households, so R15's "for a count of customers" does not apply. Cube and I both take the household members on an active loan. The manual does not say whether co-borrowers outside the household also stand behind the row.

## Other observation (unchanged from round 1, outside the probe set)

All probes use the default UTC timezone, as instructed. With any other timezone, Cube still moves every date dimension back one day. For example, M54 for 2024-03-09 returns 22 calls with America/Toronto (the 2024-03-10 count) against 11 with UTC. Clients must query in UTC, or the model should declare these dimensions as local dates.
