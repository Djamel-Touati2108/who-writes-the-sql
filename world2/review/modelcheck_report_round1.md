# Model check: Cube semantic layer vs independent SQL

Checker: independent SQL written from `business_manual.md` (rules R1 to R24, metrics M01 to M60), `schema.sql` and `value_domains.md` only. No model YAML, Cube-generated SQL or other agent output was read. Cube was queried through `/cubejs-api/v1/load` with the default timezone (UTC); my SQL ran on Postgres `world2` as `w2_reader`.

Files in this folder: `lib.py` (SQL building blocks: FX with latest-earlier fallback, test-customer exclusion, customer attributes on a date, branch at origination, one base query per fact), `probes.py` (probe definitions and my metric formulas), `run.py` (runs Cube and SQL, compares), `make_report.py` (this report), `results.json` (every probe with Cube query, my SQL and per-row results), `probe_rows.csv` (every compared row with R15 flag), `meta.json` (Cube member list), `q.sh` (psql helper).

Comparison rules: money within 0.01% relative or $1; counts exactly; percentages within 0.01 points; other numbers (M16 term, M25 median days, M52, M55) within 0.01% relative; null equals only null. A row present on one side only counts as a mismatch unless the other side is 0 or null. R15 is ignored in the comparison; each row carries the number of distinct customers (any role) behind it, from my SQL (for a ratio, its denominator records), and a flag for whether R15 would suppress it.

## Totals

- Probes: 220 (every metric M01 to M60 at least twice; 60 metrics covered).
- Rows compared: 2359. Matching: 2263. Row present on one side only: 0. Mismatching: 96.
- Probes fully matching: 209. Probes with at least one mismatching row: 11 (P060, P195, P196, P197, P198, P199, P200, P201, P202, P217, P219).
- Rows that R15 would suppress (1 to 9 customers): 282 of 2359; 20 of the 96 mismatching rows would be suppressed, 76 would be shown.
- Errors from Cube or SQL: 0.

All mismatches share one cause: a Cube measure built as a conditional sum returns null where no record meets its condition, where the manual's answer is 0 (see the investigation section). Apart from that, every value agreed, including all the rule-driven cases listed below.

## Probe table

Cube value and my value are the single value for one-row probes. For multi-row probes they show one row, prefixed with its key (the first mismatching row if there is one, else the first row); every row is in `probe_rows.csv`. "R15 sup." is the number of rows R15 would leave out.

| ID | Metric | Grain and range | Dimensions (filters) | Rows | Cube value | My value | Match | R15 sup. | Case |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P001 | M01 | single 2026-09-30 | none | 1 | 3,780,333,754.2068 | 3,780,333,754.2068 | yes | 0 | R2: no USD rate on 2026-09-30, latest earlier (09-29) |
| P002 | M01 | single 2024-03-31 | currency_code | 2 | CAD: 2,398,361,379.3700 | CAD: 2,398,361,379.3700 | yes | 0 | R2: Sunday after Good Friday, rate of 2024-03-28 |
| P003 | M01 | single 2025-06-30 | region_code | 13 | AB: 403,539,550.5249 | AB: 403,539,550.5249 | yes | 0 | R8 current address |
| P004 | M01 | single 2024-12-31 | branch_id | 14 | 101: 508,367,350.0753 | 101: 508,367,350.0753 | yes | 0 | R10 branch at origination |
| P005 | M01 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 3,426,279,677.5179 | 2026-01-01: 3,426,279,677.5179 | yes | 0 | R5 per month-end |
| P006 | M01 | single 2025-12-31 | collateral_type | 7 | cash_deposit: 161,756,429.7451 | cash_deposit: 161,756,429.7451 | yes | 0 | collateral type incl. none |
| P007 | M01 | single 2025-03-31 | segment | 4 | premier: 503,273,315.1979 | premier: 503,273,315.1979 | yes | 0 | R9 segment on snapshot date |
| P008 | M01 | single 2026-09-30 | officer_id (currency_code=USD) | 59 | 301: 2,509,078.2829 | 301: 2,509,078.2829 | yes | 6 | officer, USD filter |
| P009 | M02 | single 2026-09-30 | product_code | 4 | AUTO: 8,052 | AUTO: 8,052 | yes | 0 |  |
| P010 | M02 | single 2024-06-30 | collateral_type | 7 | cash_deposit: 748 | cash_deposit: 748 | yes | 0 | collateral type incl. none, rows do not add up |
| P011 | M02 | single 2023-11-30 | age_band | 4 | 30 to 44: 5,167 | 30 to 44: 5,167 | yes | 0 | R9 age band on snapshot date |
| P012 | M02 | month 2024-01-01..2024-06-30 | currency_code | 12 | 2024-01-01/CAD: 13,176 | 2024-01-01/CAD: 13,176 | yes | 0 |  |
| P013 | M03 | single 2026-09-30 | none | 1 | 13,951 | 13,951 | yes | 0 | R11 distinct customers any role |
| P014 | M03 | single 2025-09-30 | product_code | 4 | AUTO: 6,006 | AUTO: 6,006 | yes | 0 | R11 counts once per product held |
| P015 | M03 | single 2024-12-31 | region_code | 13 | AB: 1,351 | AB: 1,351 | yes | 0 | R11 own region |
| P016 | M03 | single 2026-06-30 | segment | 4 | premier: 2,489 | premier: 2,489 | yes | 0 | R11 own segment |
| P017 | M03 | single 2025-03-31 | branch_id | 14 | 101: 3,100 | 101: 3,100 | yes | 0 | R11 loan attribute: branch |
| P018 | M04 | single 2026-09-30 | none | 1 | 144,779.3556 | 144,779.3556 | yes | 0 |  |
| P019 | M04 | single 2025-12-31 | product_family | 3 | business lending: 127,670.3416 | business lending: 127,670.3416 | yes | 0 |  |
| P020 | M04 | month 2024-07-01..2024-12-31 | currency_code | 12 | 2024-07-01/CAD: 170,831.9633 | 2024-07-01/CAD: 170,831.9633 | yes | 0 |  |
| P021 | M05 | month 2025-01-01..2025-12-31 | none | 12 | 2025-01-01: 0.9238 | 2025-01-01: 0.9238 | yes | 0 |  |
| P022 | M05 | single 2026-09-30 | region_code | 13 | AB: 1.0420 | AB: 1.0420 | yes | 0 |  |
| P023 | M06 | single 2026-09-30 | product_code | 4 | AUTO: 0.0994 | AUTO: 0.0994 | yes | 0 |  |
| P024 | M06 | single 2024-09-30 | age_band | 4 | 30 to 44: 0.2908 | 30 to 44: 0.2908 | yes | 0 |  |
| P025 | M07 | single 2026-08-31 | none | 1 | 18,738,704.6554 | 18,738,704.6554 | yes | 0 | R2 Monday 08-31 |
| P026 | M07 | single 2025-06-30 | currency_code | 2 | CAD: 9,760,686.3000 | CAD: 9,760,686.3000 | yes | 0 |  |
| P027 | M08 | single 2024-03-31 | none | 1 | 3,612,482.7800 | 3,612,482.7800 | yes | 0 |  |
| P028 | M08 | single 2026-09-30 | branch_id | 14 | 101: 1,016,645.6100 | 101: 1,016,645.6100 | yes | 0 |  |
| P029 | M09 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 0.2071 | 2026-01-01: 0.2071 | yes | 0 |  |
| P030 | M09 | single 2025-09-30 | segment | 4 | premier: 0.1673 | premier: 0.1673 | yes | 0 |  |
| P031 | M10 | single 2026-09-30 | none | 1 | 1,146 | 1,146 | yes | 0 |  |
| P032 | M10 | single 2023-11-30 | product_code | 4 | AUTO: 60 | AUTO: 60 | yes | 0 | carried-over modifications before 2023-11-01 |
| P033 | M11 | single 2026-09-30 | none | 1 | 84.7879 | 84.7879 | yes | 0 |  |
| P034 | M11 | single 2024-12-31 | product_family | 3 | business lending: 14.4745 | business lending: 14.4745 | yes | 0 |  |
| P035 | M11 | single 2026-09-30 | currency_code | 2 | CAD: 86.6391 | CAD: 86.6391 | yes | 0 |  |
| P036 | M12 | fiscal year FY2024 | none | 1 | 2024: 5,540 | 2024: 5,540 | yes | 0 | R4: FY2024 starts 2023-10-29; carried-over loans 10-29..10-31 excluded |
| P037 | M12 | year 2023-01-01..2023-12-31 | none | 1 | 2023-01-01: 501 | 2023-01-01: 501 | yes | 0 | R4 incomplete year 2023 |
| P038 | M12 | quarter 2025-01-01..2025-12-31 | channel | 12 | 2025-01-01/branch: 722 | 2025-01-01/branch: 722 | yes | 0 |  |
| P039 | M12 | year 2025-01-01..2025-12-31 | branch_id | 14 | 2025-01-01/101: 1,081 | 2025-01-01/101: 1,081 | yes | 0 | R10 |
| P040 | M12 | fiscal quarter FY2025 | product_code | 16 | 2025/1/AUTO: 530 | 2025/1/AUTO: 530 | yes | 0 |  |
| P041 | M12 | day 2024-08-18 | branch_id (officer_id=314) | 1 | 2024-08-18/103: 1 | 2024-08-18/103: 1 | yes | 1 | R22/R10: officer changed branch on orig_date |
| P042 | M12 | day 2024-06-17 | branch_id (officer_id=316) | 1 | 2024-06-17/105: 1 | 2024-06-17/105: 1 | yes | 1 | R22/R10: officer changed branch on orig_date |
| P043 | M13 | fiscal year FY2024 | currency_code | 2 | 2024/CAD: 649,225,100 | 2024/CAD: 649,225,100 | yes | 0 | R4 + R2 on orig_date |
| P044 | M13 | month 2024-03-01..2024-03-31 | region_code | 13 | 2024-03-01/AB: 6,978,741.5100 | 2024-03-01/AB: 6,978,741.5100 | yes | 5 |  |
| P045 | M13 | year 2026-01-01..2026-12-31 | segment | 4 | 2026-01-01/premier: 119,534,891.4700 | 2026-01-01/premier: 119,534,891.4700 | yes | 0 | R4 incomplete 2026 |
| P046 | M13 | day 2024-03-29..2024-04-01 | none (currency_code=USD) | 4 | 2024-03-29: 175,242.7100 | 2024-03-29: 175,242.7100 | yes | 4 | R2 Good Friday/weekend fallback |
| P047 | M14 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 42,765.5722 | 2025-01-01/AUTO: 42,765.5722 | yes | 0 |  |
| P048 | M14 | quarter 2024-01-01..2024-03-31 | none | 1 | 2024-01-01: 124,062.1826 | 2024-01-01: 124,062.1826 | yes | 0 |  |
| P049 | M15 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 7.2474 | 2025-01-01/AUTO: 7.2474 | yes | 0 | weighted by CAD principal |
| P050 | M15 | fiscal period FY2026 | currency_code | 24 | 2026/1/CAD: 6.1109 | 2026/1/CAD: 6.1109 | yes | 0 |  |
| P051 | M16 | year 2024-01-01..2024-12-31 | product_code | 4 | 2024-01-01/AUTO: 66.3598 | 2024-01-01/AUTO: 66.3598 | yes | 0 |  |
| P052 | M16 | fiscal year FY2025 | none | 1 | 2025: 199.4813 | 2025: 199.4813 | yes | 0 |  |
| P053 | M17 | fiscal year FY2024 | none | 1 | 2024: 1,630 | 2024: 1,630 | yes | 0 | first orig_date incl. carried-over loans; R4 |
| P054 | M17 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 717 | 2025-01-01/AUTO: 717 | yes | 0 | classified by loans on first orig_date |
| P055 | M17 | quarter 2026-07-01..2026-09-30 | channel | 3 | 2026-07-01/branch: 222 | 2026-07-01/branch: 222 | yes | 0 |  |
| P056 | M17 | month 2024-11-01..2024-11-30 | region_code | 10 | 2024-11-01/AB: 23 | 2024-11-01/AB: 23 | yes | 6 |  |
| P057 | M17 | year 2024-01-01..2024-12-31 | branch_id | 14 | 2024-01-01/101: 269 | 2024-01-01/101: 269 | yes | 0 |  |
| P058 | M17 | year 2023-01-01..2023-12-31 | age_band | 4 | 2023-01-01/30 to 44: 43 | 2023-01-01/30 to 44: 43 | yes | 0 | R4 incomplete year |
| P059 | M18 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 7.8190 | 2025-01-01: 7.8190 | yes | 0 |  |
| P060 | M18 | quarter 2024-01-01..2024-12-31 | region_code | 52 | 2024-01-01/NS: null | 2024-01-01/NS: 0 | NO (19 of 52 rows) | 15 |  |
| P061 | M18 | fiscal year FY2026 | channel | 3 | 2026/branch: 9.0574 | 2026/branch: 9.0574 | yes | 0 | R4: FY2026 P12 runs past the data |
| P062 | M19 | fiscal year FY2025 | channel | 3 | 2025/branch: 6,901 | 2025/branch: 6,901 | yes | 0 |  |
| P063 | M19 | month 2026-09-01..2026-09-30 | product_code | 4 | 2026-09-01/AUTO: 345 | 2026-09-01/AUTO: 345 | yes | 0 |  |
| P064 | M19 | year 2024-01-01..2024-12-31 | segment | 4 | 2024-01-01/premier: 1,973 | 2024-01-01/premier: 1,973 | yes | 0 | segment on received_date |
| P065 | M19 | day 2024-03-29..2024-03-31 | currency_code | 6 | 2024-03-29/CAD: 37 | 2024-03-29/CAD: 37 | yes | 3 |  |
| P066 | M20 | year 2025-01-01..2025-12-31 | region_code | 13 | 2025-01-01/AB: 1,879 | 2025-01-01/AB: 1,879 | yes | 0 |  |
| P067 | M20 | fiscal quarter FY2026 | none | 4 | 2026/1: 3,676 | 2026/1: 3,676 | yes | 0 |  |
| P068 | M21 | quarter 2025-01-01..2025-12-31 | product_code | 16 | 2025-01-01/AUTO: 599 | 2025-01-01/AUTO: 599 | yes | 0 |  |
| P069 | M21 | fiscal year FY2024 | currency_code | 2 | 2024/CAD: 5,703 | 2024/CAD: 5,703 | yes | 0 |  |
| P070 | M22 | year 2024-01-01..2024-12-31 | channel | 3 | 2024-01-01/branch: 51.8365 | 2024-01-01/branch: 51.8365 | yes | 0 | R12 ratio of totals |
| P071 | M22 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 54.6434 | 2026-01-01: 54.6434 | yes | 0 |  |
| P072 | M23 | year 2025-01-01..2025-12-31 | segment | 4 | 2025-01-01/premier: 44.9978 | 2025-01-01/premier: 44.9978 | yes | 0 | segment on decision_date |
| P073 | M23 | fiscal year FY2025 | product_family | 3 | 2025/business lending: 49.6332 | 2025/business lending: 49.6332 | yes | 0 |  |
| P074 | M24 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 1,313 | 2025-01-01: 1,313 | yes | 0 |  |
| P075 | M24 | quarter 2026-01-01..2026-12-31 | channel | 9 | 2026-01-01/branch: 139 | 2026-01-01/branch: 139 | yes | 0 |  |
| P076 | M25 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 3 | 2025-01-01: 3 | yes | 0 | R23 median |
| P077 | M25 | month 2024-02-01..2024-02-29 | product_code | 4 | 2024-02-01/AUTO: 2 | 2024-02-01/AUTO: 2 | yes | 0 | R23 median |
| P078 | M25 | fiscal quarter FY2026 | channel | 12 | 2026/1/branch: 8 | 2026/1/branch: 8 | yes | 0 | R23 median |
| P079 | M25 | day 2025-03-03..2025-03-07 | none | 5 | 2025-03-03: 5 | 2025-03-03: 5 | yes | 0 | R23 median, small groups |
| P080 | M26 | month 2026-05-01..2026-09-30 | none | 5 | 2026-05-01: 92.0368 | 2026-05-01: 92.0368 | yes | 0 | M26 cut-off 2026-08-01; Aug partial, Sep none |
| P081 | M26 | year 2025-01-01..2025-12-31 | channel | 3 | 2025-01-01/branch: 90.5241 | 2025-01-01/branch: 90.5241 | yes | 0 |  |
| P082 | M26 | day 2026-07-30..2026-08-03 | none | 5 | 2026-07-30: 87.5000 | 2026-07-30: 87.5000 | yes | 0 | M26 cut-off day by day |
| P083 | M26 | fiscal year FY2026 | product_code | 4 | 2026/AUTO: 90.0153 | 2026/AUTO: 90.0153 | yes | 0 | M26 cut-off inside FY2026 |
| P084 | M27 | fiscal year FY2025 | none | 1 | 2025: 458,534,725.8826 | 2025: 458,534,725.8826 | yes | 0 |  |
| P085 | M27 | month 2026-09-01..2026-09-30 | currency_code | 2 | 2026-09-01/CAD: 39,916,144.5300 | 2026-09-01/CAD: 39,916,144.5300 | yes | 0 | R2: 2026-09-30 falls back to 09-29 |
| P086 | M27 | year 2024-01-01..2024-12-31 | branch_id | 14 | 2024-01-01/101: 62,985,247.1573 | 2024-01-01/101: 62,985,247.1573 | yes | 0 |  |
| P087 | M27 | day 2024-03-29..2024-04-01 | none (currency_code=USD) | 4 | 2024-03-29: 137,026.1174 | 2024-03-29: 137,026.1174 | yes | 0 | R2 fallback on holiday/weekend |
| P088 | M28 | quarter 2025-01-01..2025-12-31 | product_code | 16 | 2025-01-01/AUTO: 3,144,993.8431 | 2025-01-01/AUTO: 3,144,993.8431 | yes | 0 |  |
| P089 | M28 | fiscal year FY2026 | region_code | 13 | 2026/AB: 21,223,882.0098 | 2026/AB: 21,223,882.0098 | yes | 0 |  |
| P090 | M28 | year 2023-01-01..2023-12-31 | age_band | 4 | 2023-01-01/30 to 44: 6,987,859.2974 | 2023-01-01/30 to 44: 6,987,859.2974 | yes | 0 | R4 incomplete |
| P091 | M29 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 20,055 | 2026-01-01: 20,055 | yes | 0 |  |
| P092 | M29 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 73,290 | 2025-01-01/AUTO: 73,290 | yes | 0 |  |
| P093 | M29 | fiscal period FY2024 | currency_code | 24 | 2024/1/CAD: 9,136 | 2024/1/CAD: 9,136 | yes | 0 |  |
| P094 | M30 | month 2026-06-01..2026-09-30 | none | 4 | 2026-06-01: 92.2079 | 2026-06-01: 92.2079 | yes | 0 | R14: Sep 2026 unjudged -> null |
| P095 | M30 | year 2025-01-01..2025-12-31 | region_code | 13 | 2025-01-01/AB: 92.7493 | 2025-01-01/AB: 92.7493 | yes | 0 |  |
| P096 | M30 | fiscal period FY2026 | none | 12 | 2026/1: 92.0878 | 2026/1: 92.0878 | yes | 0 | R14 within FY2026 periods |
| P097 | M30 | year 2026-01-01..2026-12-31 | officer_id (product_code=SBL) | 62 | 2026-01-01/301: 91.1330 | 2026-01-01/301: 91.1330 | yes | 3 | R14 partial year |
| P098 | M31 | month 2026-06-01..2026-09-30 | none | 4 | 2026-06-01: 302 | 2026-06-01: 302 | yes | 0 | R14: Sep 2026 unjudged -> null |
| P099 | M31 | quarter 2026-07-01..2026-09-30 | product_code | 4 | 2026-07-01/AUTO: 211 | 2026-07-01/AUTO: 211 | yes | 0 | R14 quarter partly unjudged |
| P100 | M31 | fiscal year FY2024 | segment | 4 | 2024/premier: 318 | 2024/premier: 318 | yes | 0 |  |
| P101 | M31 | day 2026-08-30..2026-09-02 | none | 4 | 2026-08-30: 13 | 2026-08-30: 13 | yes | 0 | R14 boundary 2026-08-31 |
| P102 | M32 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/AUTO: 1,519,442.6641 | 2025-01-01/AUTO: 1,519,442.6641 | yes | 0 |  |
| P103 | M32 | fiscal year FY2026 | none | 1 | 2026: 16,254,417.3941 | 2026: 16,254,417.3941 | yes | 0 |  |
| P104 | M32 | month 2026-09-01..2026-09-30 | currency_code | 2 | 2026-09-01/CAD: 1,430,664.9700 | 2026-09-01/CAD: 1,430,664.9700 | yes | 1 |  |
| P105 | M33 | year 2024-01-01..2024-12-31 | product_code | 4 | 2024-01-01/AUTO: 350,974.6199 | 2024-01-01/AUTO: 350,974.6199 | yes | 1 |  |
| P106 | M33 | quarter 2026-01-01..2026-12-31 | none | 3 | 2026-01-01: 1,236,807.9793 | 2026-01-01: 1,236,807.9793 | yes | 0 |  |
| P107 | M34 | year 2025-01-01..2025-12-31 | region_code | 10 | 2025-01-01/AB: 1,894,278.5825 | 2025-01-01/AB: 1,894,278.5825 | yes | 5 |  |
| P108 | M34 | fiscal year FY2025 | segment | 4 | 2025/premier: 253,103.2570 | 2025/premier: 253,103.2570 | yes | 0 | each part on its own date |
| P109 | M34 | month 2025-01-01..2025-06-30 | officer_id (product_code=AUTO) | 31 | 2025-01-01/302: 24,755.0800 | 2025-01-01/302: 24,755.0800 | yes | 31 |  |
| P110 | M35 | year 2023-01-01..2023-12-31 | none | 1 | 2023-01-01: 0.3915 | 2023-01-01: 0.3915 | yes | 0 | R13 incomplete year: 2 month-ends |
| P111 | M35 | quarter 2026-01-01..2026-12-31 | product_code | 12 | 2026-01-01/AUTO: 0.1836 | 2026-01-01/AUTO: 0.1836 | yes | 0 | R13 |
| P112 | M35 | year 2025-01-01..2025-12-31 | branch_id | 14 | 2025-01-01/101: 0.1194 | 2025-01-01/101: 0.1194 | yes | 0 | R13 by branch |
| P113 | M35 | month 2026-09-01..2026-09-30 | currency_code | 2 | 2026-09-01/CAD: 0.3327 | 2026-09-01/CAD: 0.3327 | yes | 0 | R13 month; R2 fallback |
| P114 | M36 | month 2026-07-01..2026-09-30 | currency_code | 6 | 2026-07-01/CAD: 15,675,118.9100 | 2026-07-01/CAD: 15,675,118.9100 | yes | 0 | R2: 2026-09-30 accruals use 09-29 rate |
| P115 | M36 | year 2025-01-01..2025-12-31 | officer_id (region_code=ON) | 59 | 2025-01-01/301: 18,260.2442 | 2025-01-01/301: 18,260.2442 | yes | 26 |  |
| P116 | M36 | quarter 2024-01-01..2024-12-31 | segment | 16 | 2024-01-01/premier: 4,100,549.0631 | 2024-01-01/premier: 4,100,549.0631 | yes | 0 |  |
| P117 | M37 | fiscal year FY2025 | fee_type | 7 | 2025/annual_review: 2,029,085.2284 | 2025/annual_review: 2,029,085.2284 | yes | 0 |  |
| P118 | M37 | year 2025-01-01..2025-12-31 | product_code | 5 | 2025-01-01/AUTO: 119,919.4443 | 2025-01-01/AUTO: 119,919.4443 | yes | 0 | any product |
| P119 | M37 | month 2024-03-01..2024-03-31 | branch_id | 14 | 2024-03-01/101: 49,579.3272 | 2024-03-01/101: 49,579.3272 | yes | 0 | loan or account branch |
| P120 | M37 | day 2026-09-28..2026-09-30 | currency_code | 6 | 2026-09-28/CAD: 16,281.5000 | 2026-09-28/CAD: 16,281.5000 | yes | 1 | R2 fallback |
| P121 | M38 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 171,806,511.3403 | 2025-01-01: 171,806,511.3403 | yes | 0 |  |
| P122 | M38 | quarter 2026-01-01..2026-12-31 | product_family | 12 | 2026-01-01/business lending: 12,264,886.7702 | 2026-01-01/business lending: 12,264,886.7702 | yes | 0 |  |
| P123 | M38 | month 2026-09-01..2026-09-30 | branch_id | 14 | 2026-09-01/101: 2,829,563.4497 | 2026-09-01/101: 2,829,563.4497 | yes | 0 |  |
| P124 | M38 | year 2024-01-01..2024-12-31 | age_band | 4 | 2024-01-01/30 to 44: 52,488,188.9407 | 2024-01-01/30 to 44: 52,488,188.9407 | yes | 0 | each part classified on its own date |
| P125 | M39 | year 2024-01-01..2024-12-31 | none | 1 | 2024-01-01: 4.9928 | 2024-01-01: 4.9928 | yes | 0 | R13 |
| P126 | M39 | quarter 2025-01-01..2025-12-31 | currency_code | 8 | 2025-01-01/CAD: 5.0305 | 2025-01-01/CAD: 5.0305 | yes | 0 | R13 |
| P127 | M39 | year 2026-01-01..2026-12-31 | region_code | 13 | 2026-01-01/AB: 5.2054 | 2026-01-01/AB: 5.2054 | yes | 0 | R13 incomplete year: 9 month-ends |
| P128 | M39 | quarter 2023-10-01..2023-12-31 | officer_id (product_code=MTG) | 56 | 2023-10-01/301: 3.7877 | 2023-10-01/301: 3.7877 | yes | 0 | R13 Q4 2023: 2 month-ends |
| P129 | M40 | single 2026-09-30 | currency_code | 2 | CAD: 364,345,691.7900 | CAD: 364,345,691.7900 | yes | 0 | R2 fallback |
| P130 | M40 | month 2025-01-01..2025-12-31 | none | 12 | 2025-01-01: 369,291,925.5311 | 2025-01-01: 369,291,925.5311 | yes | 0 |  |
| P131 | M40 | single 2024-03-31 | branch_id | 14 | 101: 66,394,391.4840 | 101: 66,394,391.4840 | yes | 0 | R2 Good Friday fallback |
| P132 | M40 | single 2025-08-31 | product_code | 3 | CHQ: 103,804,653.6131 | CHQ: 103,804,653.6131 | yes | 0 | Sunday month-end |
| P133 | M41 | single 2026-09-30 | product_code | 3 | CHQ: 12,260 | CHQ: 12,260 | yes | 0 |  |
| P134 | M41 | single 2025-06-30 | age_band | 4 | 30 to 44: 5,752 | 30 to 44: 5,752 | yes | 0 |  |
| P135 | M42 | single 2026-09-30 | none | 1 | 15,488 | 15,488 | yes | 0 | R11 any role |
| P136 | M42 | single 2025-12-31 | product_code | 3 | CHQ: 10,614 | CHQ: 10,614 | yes | 0 | R11 once per product |
| P137 | M42 | single 2024-06-30 | branch_id | 14 | 101: 3,144 | 101: 3,144 | yes | 0 |  |
| P138 | M43 | single 2026-09-30 | product_code | 3 | CHQ: 9,419.8085 | CHQ: 9,419.8085 | yes | 0 |  |
| P139 | M43 | single 2025-03-31 | segment | 4 | premier: 34,474.5513 | premier: 34,474.5513 | yes | 0 |  |
| P140 | M44 | fiscal year FY2024 | none | 1 | 2024: 2,386 | 2024: 2,386 | yes | 0 | R4: FY2024 accounts opened 10-29..10-31 excluded |
| P141 | M44 | year 2025-01-01..2025-12-31 | product_code | 3 | 2025-01-01/CHQ: 1,995 | 2025-01-01/CHQ: 1,995 | yes | 0 |  |
| P142 | M44 | quarter 2024-01-01..2024-12-31 | branch_id | 56 | 2024-01-01/101: 109 | 2024-01-01/101: 109 | yes | 3 |  |
| P143 | M44 | year 2023-01-01..2023-12-31 | region_code | 10 | 2023-01-01/AB: 38 | 2023-01-01/AB: 38 | yes | 3 | R4 incomplete year |
| P144 | M45 | month 2026-09-01..2026-09-30 | currency_code | 2 | 2026-09-01/CAD: 94,258,236.9200 | 2026-09-01/CAD: 94,258,236.9200 | yes | 0 |  |
| P145 | M45 | fiscal year FY2025 | product_code | 3 | 2025/CHQ: 1,026,686,664.8528 | 2025/CHQ: 1,026,686,664.8528 | yes | 0 |  |
| P146 | M46 | year 2025-01-01..2025-12-31 | region_code | 13 | 2025-01-01/AB: 139,544,336.4149 | 2025-01-01/AB: 139,544,336.4149 | yes | 0 |  |
| P147 | M46 | fiscal period FY2026 | none | 12 | 2026/1: 92,213,743.3657 | 2026/1: 92,213,743.3657 | yes | 0 |  |
| P148 | M47 | quarter 2025-01-01..2025-12-31 | none | 4 | 2025-01-01: 5,352,474.1388 | 2025-01-01: 5,352,474.1388 | yes | 0 |  |
| P149 | M47 | year 2024-01-01..2024-12-31 | segment | 4 | 2024-01-01/premier: 7,270,767.6618 | 2024-01-01/premier: 7,270,767.6618 | yes | 0 |  |
| P150 | M47 | day 2024-03-29..2024-04-01 | currency_code | 8 | 2024-03-29/CAD: 2,137,687.0500 | 2024-03-29/CAD: 2,137,687.0500 | yes | 0 | R2 fallback |
| P151 | M48 | single 2026-09-30 | none | 1 | 908.8128 | 908.8128 | yes | 0 | R2 fallback both sides |
| P152 | M48 | single 2025-12-31 | currency_code | 2 | CAD: 936.8841 | CAD: 936.8841 | yes | 0 | own primary customers |
| P153 | M48 | single 2024-03-31 | region_code | 13 | AB: 756.0687 | AB: 756.0687 | yes | 0 |  |
| P154 | M48 | month 2025-01-01..2025-12-31 | segment | 48 | 2025-01-01/premier: 479.4174 | 2025-01-01/premier: 479.4174 | yes | 0 | segment of each side on snapshot date |
| P155 | M49 | single 2026-09-30 | none | 1 | 18,311 | 18,311 | yes | 0 |  |
| P156 | M49 | single 2025-09-30 | product_code | 7 | AUTO: 6,006 | AUTO: 6,006 | yes | 0 | R11 once per product |
| P157 | M49 | single 2024-12-31 | region_code | 13 | AB: 1,786 | AB: 1,786 | yes | 0 |  |
| P158 | M49 | month 2026-04-01..2026-09-30 | age_band | 24 | 2026-04-01/30 to 44: 5,350 | 2026-04-01/30 to 44: 5,350 | yes | 0 |  |
| P159 | M50 | fiscal year FY2024 | none | 1 | 2024: 2,170 | 2024: 2,170 | yes | 0 | R4: customers created 10-29..10-31 excluded |
| P160 | M50 | year 2025-01-01..2025-12-31 | region_code | 13 | 2025-01-01/AB: 389 | 2025-01-01/AB: 389 | yes | 3 |  |
| P161 | M50 | quarter 2026-01-01..2026-12-31 | segment | 12 | 2026-01-01/premier: 90 | 2026-01-01/premier: 90 | yes | 0 | segment on created_at |
| P162 | M50 | month 2023-11-01..2023-12-31 | age_band | 8 | 2023-11-01/30 to 44: 35 | 2023-11-01/30 to 44: 35 | yes | 0 |  |
| P163 | M51 | single 2026-09-30 | none | 1 | 13,071 | 13,071 | yes | 0 |  |
| P164 | M51 | single 2025-06-30 | age_band | 4 | 30 to 44: 3,632 | 30 to 44: 3,632 | yes | 0 |  |
| P165 | M51 | single 2024-12-31 | region_code | 13 | AB: 1,360 | AB: 1,360 | yes | 0 |  |
| P166 | M52 | single 2026-09-30 | none | 1 | 2.4390 | 2.4390 | yes | 0 |  |
| P167 | M52 | single 2024-12-31 | segment | 4 | premier: 2.5194 | premier: 2.5194 | yes | 0 |  |
| P168 | M52 | month 2025-01-01..2025-06-30 | none | 6 | 2025-01-01: 2.5066 | 2025-01-01: 2.5066 | yes | 0 |  |
| P169 | M53 | single 2026-09-30 | none | 1 | 6,476 | 6,476 | yes | 0 | R22 membership on date |
| P170 | M53 | month 2025-01-01..2025-12-31 | none | 12 | 2025-01-01: 3,891 | 2025-01-01: 3,891 | yes | 0 |  |
| P171 | M53 | single 2023-11-30 | none | 1 | 2,987 | 2,987 | yes | 0 |  |
| P172 | M54 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 690 | 2026-01-01: 690 | yes | 0 | R24 call date |
| P173 | M54 | year 2025-01-01..2025-12-31 | branch_id | 14 | 2025-01-01/101: 1,224 | 2025-01-01/101: 1,224 | yes | 0 | handling branch |
| P174 | M54 | day 2024-03-09..2024-03-11 | none | 3 | 2024-03-09: 11 | 2024-03-09: 11 | yes | 0 | R24 around DST change |
| P175 | M54 | fiscal year FY2025 | reason_code | 9 | 2025/ACCOUNT_UPDATE: 825 | 2025/ACCOUNT_UPDATE: 825 | yes | 0 |  |
| P176 | M54 | day 2023-11-01..2023-11-02 | region_code | 12 | 2023-11-01/BC: 2 | 2023-11-01/BC: 2 | yes | 12 |  |
| P177 | M55 | month 2026-01-01..2026-09-30 | none | 9 | 2026-01-01: 41.6843 | 2026-01-01: 41.6843 | yes | 0 |  |
| P178 | M55 | month 2025-01-01..2025-03-31 | region_code | 39 | 2025-01-01/AB: 43.6947 | 2025-01-01/AB: 43.6947 | yes | 0 |  |
| P179 | M55 | month 2024-06-01..2024-06-30 | segment | 4 | 2024-06-01/premier: 30.6533 | 2024-06-01/premier: 30.6533 | yes | 0 | each part on own date |
| P180 | M56 | year 2025-01-01..2025-12-31 | category | 7 | 2025-01-01/account_access: 112 | 2025-01-01/account_access: 112 | yes | 0 |  |
| P181 | M56 | fiscal year FY2026 | segment | 4 | 2026/premier: 195 | 2026/premier: 195 | yes | 0 |  |
| P182 | M56 | month 2026-09-01..2026-09-30 | age_band | 4 | 2026-09-01/30 to 44: 30 | 2026-09-01/30 to 44: 30 | yes | 0 |  |
| P183 | M57 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 67.1082 | 2025-01-01: 67.1082 | yes | 0 |  |
| P184 | M57 | quarter 2026-01-01..2026-12-31 | category | 21 | 2026-01-01/account_access: 64.8649 | 2026-01-01/account_access: 64.8649 | yes | 0 |  |
| P185 | M57 | fiscal quarter FY2024 | region_code | 43 | 2024/1/AB: 72.2222 | 2024/1/AB: 72.2222 | yes | 25 |  |
| P186 | M58 | year 2025-01-01..2025-12-31 | campaign_channel | 3 | 2025-01-01/email: 10,388 | 2025-01-01/email: 10,388 | yes | 0 | R19 consent |
| P187 | M58 | fiscal year FY2025 | none | 1 | 2025: 21,710 | 2025: 21,710 | yes | 0 |  |
| P188 | M58 | quarter 2024-01-01..2024-12-31 | campaign_id | 14 | 2024-01-01/101: 493 | 2024-01-01/101: 493 | yes | 0 |  |
| P189 | M59 | year 2025-01-01..2025-12-31 | campaign_id | 11 | 2025-01-01/110: 0.9626 | 2025-01-01/110: 0.9626 | yes | 0 |  |
| P190 | M59 | quarter 2024-01-01..2024-12-31 | segment | 16 | 2024-01-01/premier: 9.1581 | 2024-01-01/premier: 9.1581 | yes | 0 |  |
| P191 | M59 | fiscal year FY2026 | age_band | 4 | 2026/30 to 44: 6.2053 | 2026/30 to 44: 6.2053 | yes | 0 |  |
| P192 | M60 | year 2025-01-01..2025-12-31 | none | 1 | 2025-01-01: 718 | 2025-01-01: 718 | yes | 0 |  |
| P193 | M60 | year 2026-01-01..2026-12-31 | campaign_channel | 3 | 2026-01-01/email: 298 | 2026-01-01/email: 298 | yes | 0 |  |
| P194 | M60 | month 2024-01-01..2024-06-30 | region_code | 75 | 2024-01-01/AB: 10 | 2024-01-01/AB: 10 | yes | 34 |  |
| P195 | M09 | single 2026-09-30 | officer_id | 62 | 304: null | 304: 0 | NO (27 of 62 rows) | 0 | zero-numerator groups (no 90+ balance) |
| P196 | M08 | single 2026-09-30 | officer_id | 62 | 304: null | 304: 0 | NO (27 of 62 rows) | 0 | zero 90+ balance groups |
| P197 | M07 | single 2023-11-30 | region_code | 13 | NT: null | NT: 0 | NO (3 of 13 rows) | 0 | zero 30+ balance groups |
| P198 | M11 | single 2026-09-30 | product_code | 4 | PERS: null | PERS: 0 | NO (1 of 4 rows) | 0 | unsecured products -> 0% |
| P199 | M18 | year 2025-01-01..2025-12-31 | product_code | 4 | 2025-01-01/MTG: null | 2025-01-01/MTG: 0 | NO (1 of 4 rows) | 0 | products without USD loans -> 0% |
| P200 | M18 | month 2025-01-01..2025-03-31 | branch_id | 42 | 2025-02-01/111: null | 2025-02-01/111: 0 | NO (5 of 42 rows) | 5 | branches without USD loans |
| P201 | M33 | month 2025-01-01..2025-03-31 | region_code | 20 | 2025-02-01/MB: null | 2025-02-01/MB: 0 | NO (3 of 20 rows) | 17 | groups with charge-offs but no recoveries |
| P202 | M32 | month 2025-01-01..2025-03-31 | region_code | 20 | 2025-01-01/NS: null | 2025-01-01/NS: 0 | NO (4 of 20 rows) | 16 | groups with recoveries but no charge-offs |
| P203 | M35 | month 2025-01-01..2025-03-31 | region_code | 39 | 2025-01-01/AB: -0.0570 | 2025-01-01/AB: -0.0570 | yes | 0 | R13 groups with no charge-offs |
| P204 | M10 | single 2023-11-30 | region_code | 13 | AB: 16 | AB: 16 | yes | 0 | groups with no modified loans |
| P205 | M05 | single 2026-09-30 | officer_id (product_code=SBL) | 62 | 301: 0 | 301: 0 | yes | 3 | groups with no delinquency |
| P206 | M59 | month 2025-01-01..2025-03-31 | campaign_id | 6 | 2025-01-01/110: 0.9626 | 2025-01-01/110: 0.9626 | yes | 0 | campaign months with no response |
| P207 | M60 | quarter 2025-01-01..2025-12-31 | campaign_id | 15 | 2025-01-01/110: 30 | 2025-01-01/110: 30 | yes | 1 | campaigns with zero breaches |
| P208 | M26 | month 2025-01-01..2025-03-31 | product_code | 12 | 2025-01-01/AUTO: 87.5000 | 2025-01-01/AUTO: 87.5000 | yes | 0 | pull-through by product |
| P209 | M57 | month 2025-01-01..2025-03-31 | category | 21 | 2025-01-01/account_access: 55.5556 | 2025-01-01/account_access: 55.5556 | yes | 9 | categories with no within-15 resolution |
| P210 | M46 | day 2025-06-01 | branch_id | 14 | 2025-06-01/101: 785,997.3832 | 2025-06-01/101: 785,997.3832 | yes | 0 | Sunday: branches with credits but no debits |
| P211 | M45 | day 2025-06-01 | branch_id | 14 | 2025-06-01/101: 799,610.3530 | 2025-06-01/101: 799,610.3530 | yes | 0 | Sunday: branches with debits but no credits |
| P212 | M47 | day 2025-06-01 | branch_id | 14 | 2025-06-01/101: 13,612.9698 | 2025-06-01/101: 13,612.9698 | yes | 0 |  |
| P213 | M31 | month 2025-01-01..2025-03-31 | branch_id (product_code=SBL) | 42 | 2025-01-01/101: 3 | 2025-01-01/101: 3 | yes | 0 | groups with zero missed |
| P214 | M24 | month 2025-01-01..2025-03-31 | region_code | 35 | 2025-01-01/AB: 14 | 2025-01-01/AB: 14 | yes | 14 | zero withdrawals groups |
| P215 | M34 | month 2025-01-01..2025-03-31 | region_code | 20 | 2025-01-01/AB: -17,826.1281 | 2025-01-01/AB: -17,826.1281 | yes | 17 | groups with only charge-offs or only recoveries |
| P216 | M47 | day 2025-06-01..2025-06-07 | product_code | 21 | 2025-06-01/CHQ: -933,797.6232 | 2025-06-01/CHQ: -933,797.6232 | yes | 3 | groups with one flow direction only |
| P217 | M46 | day 2025-06-01..2025-06-07 | product_code | 21 | 2025-06-03/GIC: null | 2025-06-03/GIC: 0 | NO (2 of 21 rows) | 3 | groups with no debits |
| P218 | M38 | quarter 2025-01-01..2025-06-30 | product_code | 10 | 2025-01-01/AUTO: 3,211,483.4069 | 2025-01-01/AUTO: 3,211,483.4069 | yes | 0 | deposit products: fees only, no interest part |
| P219 | M08 | single 2025-06-30 | product_code (region_code=YT) | 4 | AUTO: null | AUTO: 0 | NO (4 of 4 rows) | 3 | zero 90+ balance groups |
| P220 | M45 | month 2025-01-01..2025-03-31 | product_code (region_code=NU) | 7 | 2025-01-01/CHQ: 126,201.2400 | 2025-01-01/CHQ: 126,201.2400 | yes | 2 |  |

## Rule-driven cases that matched

These are the cases the rules make tricky. Every one of them matched to the cent, count or 0.01 point.

- R3 test customers: excluded in every probe. There are 400 test customers, 621 test loans and 508 test accounts, and no loan or account mixes test and real holders.
- R2 FX on the counting date with latest-earlier fallback: 2026-09-30 has no rate and falls back to 2026-09-29 (P001, P008, P085, P114, P120, P129, P151). Good Friday 2024-03-29 and the 2024-03-31 month-end fall back to 2024-03-28 (P002, P046, P087, P131, P150, P153). Sunday month-end 2025-08-31 is P132.
- R9 and R22 history on the event date: segment and age band are taken on the snapshot, received, decision, paid, txn, created, opened and contact dates (P007, P011, P016, P024, P064, P072, P090, P149, P161, P181, P190). An officer branch change on the orig_date itself sends the loan to the new branch: loan 518273 (officer 314, 2024-08-18, P041) and loan 517249 (officer 316, 2024-06-17, P042).
- R10 branch at origination, not booking_branch_id (2,580 loans differ): P004, P017, P028, P039, P057, P086, P112, P123, P200. Account branch: P119, P131, P137, P142, P210. Handling branch for calls: P173.
- R11 primary-customer attribution for amounts and record counts; distinct customers in any role, counted once under each product held (P013 to P017, P135 to P137, P155 to P158).
- R12 ratio of totals (P070, P095 and every ratio probe).
- R13 annualization with incomplete periods: year 2023 has 2 month-ends (P110), Q4 2023 has 2 (P128) and year 2026 has 9 (P127). The formula 12 x numerator / sum of month-end balances equals the annualized numerator over the average balance.
- R14 unjudged installments: September 2026 gives null for M30 and M31 while August 2026 is judged (P094, P098, P099). P101 checks each day around 2026-08-31, and P096 checks by fiscal period.
- R19 consent: M58 and M59 count only contacts with a consent_given true row valid on the contact date, and M60 counts the rest (P186 to P194, P206, P207).
- R23 medians with even counts (P076 to P079).
- R24 call date is the date part of call_ts: the DST weekend 2024-03-09 to 03-11 (P174), the first data day (P176) and months (P172).
- M26 cut-off: approvals decided from 2026-08-02 are left out, and 2026-08-01 still counts (P080, P082, P083).
- M01 and M02 by collateral type, with "none" (P006, P010).
- M17 uses the first orig_date over all loans, carried-over loans included, counts only from 2023-11-01, and classifies by the loans on that first date (P053 to P058).
- M48 attributes loans and deposits each to their own primary customer, by currency, region and segment (P151 to P154).
- R4: FY2024 starts 2023-10-29, but M12, M17, M44 and M50 count only from 2023-11-01. P036 gives 5,540 new loans; including 2023-10-29 to 10-31 would give 5,667. See also P053, P140 and P159. Incomplete periods return the covered dates only (P037, P045, P058, P090, P110, P143).

## Mismatches investigated

All 96 mismatching rows (11 probes) have the same shape: Cube returns null and my SQL returns 0. No row was missing on either side, and no non-null value differed. The cause is that Cube's filtered-sum measures (sum of a balance or amount where a condition holds) return null when no record in the group meets the condition. Count measures return 0, and so do the composite measures M34, M38 and M47 (P107 to P109, P215, P216, P218 all match).

**1. Ratios with a positive denominator and an empty numerator: Cube is wrong (53 rows).** These are M09 (P195: 27 officers at 2026-09-30), M11 (P198: PERS at 2026-09-30) and M18 (P060: 19 region-quarters in 2024; P199: MTG in 2025; P200: 5 branch-months in 2025). Take officer 306 at 2026-09-30. He has 649 active loans and M01 of $90,670,883, and none of the loans has days_past_due of 90 or more. Cube returns M01 and M02 correctly but gives M08 and M09 as null. In the same way, no PERS loan has collateral (0 of 8,364), and every 2025 mortgage is in CAD. The manual defines the three ratios this way:

- M09: "M08 / M01, percentage (balance-based)"
- M11: "Balance of active loans with at least one collateral item / M01, percentage"
- M18: "M13 of USD loans / M13, percentage"

In each case the denominator exists and is positive, so the answer is 0%, not "no value". 37 of the 53 rows would be shown under R15. The P195 rows rest on 26 to 798 customers each.

**2. Filtered balances on a group that has active loans: Cube should show 0 (34 rows).** These are M08 (P196: the same 27 officers; P219: Yukon by product at 2025-06-30) and M07 (P197: NT, NU and YT at 2023-11-30). M08 is "Balance of active loans with days_past_due of 90 or more". The group has active loans and none qualify, so the delinquent balance is $0. A null reads as "unknown", and any sum over it breaks. I mark Cube wrong, with the caveat in ambiguity 1: if R15 is read so that the records of an M08 row are only the delinquent loans, the row should be left out instead. Null is right under neither reading. 31 of the 34 rows would be shown under R15.

**3. A one-part flow asked for alone, on a group that only has the other part: neither side is exactly right (9 rows).** These are M32 (P202) and M33 (P201) by region-month, and M46 (P217: GIC on 2025-06-03 and 06-06, which had interest credits but no debits). R15 says "Combinations with no records are not rows". So when M33 is asked for alone, a region-month with charge-offs but no recoveries has no M33 records and should not be a row. Cube emits the row with null, because its table combines both kinds of event (charge-offs with recoveries, credits with debits). My SQL emits 0 for the same reason. Cube's null is the closer of the two. This is low severity: in a query that also asks for M32 or M45 the row does exist, and the value should then be 0.

Recommended fix in the model: wrap the conditional sums behind M07, M08, the numerators of M09, M11 and M18, and M32, M33, M45 and M46 in COALESCE(..., 0). The model already does this for M34, M38 and M47. If R15's "no records, no row" should hold for single-part flows, the model also needs to drop rows that have no records of their own.

## Ambiguities found while writing SQL

1. Filtered sums with no qualifying records (M07, M08, M32, M33, M45, M46): the manual does not say whether the value is 0 or the row is absent. R15's "records that enter that row" does not say whether an M07 or M08 row rests on all active loans of the group or only on the delinquent ones.
2. R13 for a group with no balance on some of the period's month-ends, for example an officer whose book starts mid-quarter: "average outstanding loan balance over those month-end snapshots" could divide by all of the period's month-ends in the data (missing ones counted as 0) or only by the month-ends where the group has a balance. Only the first lets the annualizing count cancel. Cube and I both use the first.
3. R15 for customer counts broken down by customer attributes (M03, M17, M42 and M49 by region, segment or age band): the customers behind a row could be all parties on the qualifying loans or accounts, or only the customers counted in the row. I used the counted customers. This affects only the suppression flag.
4. M17 "first loan in the data": loans closed before 2023-11-01 were not carried over (section 1). A returning borrower whose earlier loans all closed before the migration therefore counts as new. The wording supports this, but it may not be the intent.
5. "Active deposit account" is not restated for M42, M49, M51 and M52. I took M41's definition (status open and balance greater than 0), so a dormant account with money does not make its holder a depositor or an active customer, although M40 counts its balance.
6. Age band "whole years since birth_date" does not settle 29 February birthdays in non-leap years. I used Postgres age(), and the model agrees on every probe.
7. R2 for fees does not say whether to use fees.currency_code or the currency of the source loan or account. In this data they never differ (0 rows), so it has no effect today.

## Other observation (outside the probe set)

All probes use the default UTC timezone, as instructed. If a client sends any other timezone (for example America/Toronto), Cube moves every date dimension back one day. This affects plain date columns, not just call_ts. With Toronto, M54 for 2024-03-09 returns 22 calls (the 2024-03-10 count) instead of 11, and M19 for 2024-03-09 returns 36 instead of 37. R24 already defines call dates in Toronto local time. So clients must always query in UTC, or the model should declare these dimensions as local dates.
