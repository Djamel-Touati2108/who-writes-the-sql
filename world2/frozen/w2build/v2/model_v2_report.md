# Version-2 Cube model: build report

The 31 files in `cube/model/cubes/` now implement `inputs/business_manual_v2.md`. They were produced by applying every model edit in `inputs/history.json`, in date order, to the version-1 files.

## Counts

- Changes applied: 40 of 40 (30 metric edits E1-E30, 10 rule changes C1-C10).
- Model edits in the change list: 729 (686 literal find/replace, 43 structural: 2 rename, 1 add, 29 restructure, 11 remove). All 686 literal edits matched exactly once (or every occurrence where `all` was set); none needed an intent fallback, because the C8 restructure was written so that it touches none of the text later edits look for.
- Extra edits beyond the list: 3 from the build (intent of a change), plus 36 from the consistency review (31 cube descriptions, 3 fee_income descriptions, 2 SQL predicates). All are listed below.
- Measures: 148 public measures, every one compiles and returns a non-null value over the whole data period; 28 non-public components (used through the public measures).
- Spot checks against my own SQL from the v2 manual: 40 of 40 changes pass (one or more checks each, 452 values compared).
- v1 vs v2 on metrics whose numbers must not move: 25 of 25 queries equal (covering 36 metrics: 34 with only cosmetic edits or none, plus M19 and M24, whose change has no effect in this data). Changed metrics: 23 of 23 queries move as expected.
- Names: unchanged except the E3 rename (`m57_complaints_resolved_within_56_days`, `resolved_within_56_days`) and the 11 removed `officer_name` dimensions. Measures whose labels changed in the manual keep their v1 names, as asked (for example `m01_outstanding_loan_balance`, `m25_median_days_to_decision`, `m29_installments_due`, `m32_gross_charge_offs`).
- No database objects were created; all SQL ran as w2_reader, read-only.

## How it was built

Scripts are in `build/` (all inside `/home/claude/w2build/v2/`):

- `build/v1_cubes/`: untouched copy of the version-1 files (identical to the 31 base cubes in `/home/claude/w2build/model/cube/model/cubes/`).
- `build/apply_history.py`: loads the v1 YAML, applies each model edit of each item in date order (E9 before E10 on 2026-02-03, as listed), and writes the YAML with the v1 generator's dumper settings. A member is addressed as in the change list (`cube.sql`, `measure:<name>.<field>`, `.filters` as one filter per line). Each edit is logged in `build/apply_log.json`.
- `build/structural.py`: rename, add, remove, and the extra edits; `build/c8_region.py`: the C8 restructure.
- Tests: `build/t_all_measures.py`, `build/t_spot_checks.py`, `build/t_v1_v2.py` (results in the matching `.json` files).

As a cross-check, applying the manual edits of the change list to `business_manual_v1.md` reproduces `business_manual_v2.md` byte for byte.

## Per change

| Item | Date | Metric/rule | Label | Model edits applied | Files | What changed in the model |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | 2025-11-04 | M01 | cosmetic | 1 literal | 1 | M01 relabelled 'Loans outstanding'; measure description only. |
| E2 | 2025-11-18 | M12 | cosmetic | 1 literal | 1 | M12 description says one per loan whatever its status; no logic change. |
| C1 | 2025-11-25 | R3 | rule | 113 literal | 30 | R3: test customers are `lower(email)` ending in @test.harbourline.ca or @qa.harbourline.ca, in every cube's test_cust and cust CTEs; descriptions. |
| E3 | 2025-12-02 | M57 | material | 4 literal, 2 rename | 1 | M57 target 15 -> 56 days: filter `days_to_resolve <= 56`; renamed `resolved_within_15_days` to `resolved_within_56_days` and `m57_complaints_resolved_within_15_days` to `m57_complaints_resolved_within_56_days`; m57's sql now references `{resolved_within_56_days}`; descriptions. |
| E4 | 2025-12-09 | M03 | cosmetic | 1 literal | 1 | M03 wording (primary borrower or co-borrower); description only. |
| E5 | 2025-12-16 | M45 | material | 37 literal, 2 supplement | 30 | M45 drops interest credits: `deposit_inflows` WHERE adds `t.description <> 'Interest'`; `deposit_flows` (M47) drops credits with description 'Interest'; R21 exception added to every cube description. |
| C2 | 2026-01-06 | R2 | rule | 37 literal | 7 | R2: new `fx_month` CTE (plain mean of the month's USD rates); accruals, fees, charge-offs and recoveries convert at it (charge_offs, recoveries, loan_losses, interest_income, fee_income, gross_revenue, loan_yield_ratios except balances). |
| E6 | 2026-01-13 | M14 | cosmetic | 1 literal | 1 | M14 wording; description only. |
| E7 | 2026-01-20 | M10 | material | 2 literal | 1 | M10 counts only rate_reduction and term_extension modifications (`is_modified` EXISTS gets `m.mod_type IN (...)`). |
| E8 | 2026-01-27 | M32 | cosmetic | 1 literal | 1 | M32 relabelled 'Gross write-offs'; description only. |
| E9 | 2026-02-03 | M19 | material | 3 literal | 1 | M19 excludes same-day withdrawals: `WHERE NOT (a.decision = 'withdrawn' AND a.decision_date = a.received_date)`. |
| E10 | 2026-02-03 | M24 | material | 4 literal | 1 | M24 filter and its R15 helper exclude `decision_date = received_date`. |
| C3 | 2026-02-10 | R15 | rule | 180 literal | 30 | R15 threshold 10 -> 20 (rows with 1 to 19 customers left out) in every metric and R15 helper description. |
| E11 | 2026-02-17 | M42 | cosmetic | 1 literal | 1 | M42 wording; description only. |
| E12 | 2026-03-03 | M26 | material | 3 literal | 1 | M26: a loan counts when `orig_date <= decision_date + 60` (was the end of the data). |
| E13 | 2026-03-10 | M09 | cosmetic | 1 literal | 1 | M09 relabelled '90+ days past due balance ratio'; description only. |
| C4 | 2026-03-17 | R17 | rule | 3 literal | 1 | R17 extended to M15 and M16: age band forbidden in their descriptions and the new_loans age_band dimension description. |
| E14 | 2026-03-24 | M36 | material | 7 literal | 3 | M36 excludes accruals of non-accrual loans (snapshot on accrual_month_end with days_past_due >= 90) in `interest_income`, the interest part of `gross_revenue` (M38) and the interest parts of `loan_yield_ratios` (M39). |
| E15 | 2026-04-07 | M21 | cosmetic | 1 literal | 1 | M21 wording; description only. |
| E16 | 2026-04-14 | M51 | material | 6 literal | 1 | M51 counts product families: new `family_counts` CTE and `active_family_count` column; M51 filter and R15 helper use `active_family_count >= 2`. |
| C5 | 2026-04-21 | R13 | rule | 1 add, 7 literal, 2 supplement | 1 | R13 actual/365 with day-weighted denominator: `month_days` column, new component `month_end_balance_day_weighted_cad`, M35/M39 = 100 x 365 x numerator / sum(M01 x days in month); descriptions. |
| E17 | 2026-04-28 | M18 | cosmetic | 1 literal | 1 | M18 wording; description only. |
| E18 | 2026-05-05 | M30 | material | 6 literal | 1 | M30 grace 5 -> 10 days: `paid_within_5` became `paid_within_10` (`due_date + 10`), `on_time_installments` filter follows. |
| E19 | 2026-05-12 | M29 | cosmetic | 1 literal | 1 | M29 relabelled 'Scheduled installments' (measure name kept); description only. |
| C6 | 2026-05-19 | R19 | rule | 14 literal | 1 | R19: new column `consent_exempt` (campaign channel mail or in_branch); M58, M59's numerator and their R15 helpers count exempt contacts or contacts with consent; M60 counts only non-exempt contacts without consent. |
| E20 | 2026-05-26 | M37 | material | 7 literal, 3 supplement | 2 | M37 excludes prepayment_penalty fees in `fee_income` and the fee part of `gross_revenue`. |
| E21 | 2026-06-09 | M46 | cosmetic | 1 literal | 1 | M46 wording; description only. |
| E22 | 2026-06-16 | M25 | material | 3 literal | 1 | M25 uses business days: new column `business_days_to_decision` (Mon-Fri dates after received_date up to decision_date); the median orders by it. Measure name `m25_median_days_to_decision` kept. |
| C7 | 2026-06-23 | R14 | rule | 5 literal | 1 | R14: judged cut-off 2026-08-31 -> 2026-07-31 (`is_judged`); descriptions. |
| E23 | 2026-06-30 | M52 | cosmetic | 1 literal | 1 | M52 relabelled 'Average products per active customer'; description only. |
| E24 | 2026-07-14 | M44 | material | 3 literal | 1 | M44 excludes accounts closed within 30 days of opening (NOT EXISTS on deposit_accounts). |
| E25 | 2026-07-21 | M23 | cosmetic | 1 literal | 1 | M23 wording; description only. |
| C8 | 2026-07-28 | R8 | rule | 112 literal, 29 restructure | 29 | R8: region from the address valid on the metric's date (restructure in 29 cubes, see below); region dimension and measure descriptions. |
| E26 | 2026-08-04 | M53 | material | 6 literal | 1 | M53: household_members joined with LEFT JOIN; new `household_key` = 'H'||household_id, or 'C'||customer_id for a borrower in no household; M53 counts distinct `household_key`; pk updated. |
| E27 | 2026-08-18 | M56 | cosmetic | 1 literal | 1 | M56 wording; description only. |
| C9 | 2026-08-25 | R10 | rule | 58 literal | 17 | R10: loan branch = `loans.booking_branch_id`; officer_branch_history join removed from every loan_attr CTE (17 cubes); descriptions. |
| E28 | 2026-09-01 | M17 | material | 4 literal | 1 | M17: `cust_loans` keeps only `lb.role = 'primary'`, so both the first-loan date and the classification use primary-borrower loans. |
| E29 | 2026-09-15 | M04 | cosmetic | 1 literal | 1 | M04 wording; description only. |
| C10 | 2026-09-22 | R16 | rule | 41 literal, 11 remove | 30 | R16: officer names are personal: the `officer_name` dimension removed from 11 cubes (the column stays in the SQL, not exposed); descriptions. |
| E30 | 2026-09-29 | M55 | material | 6 literal, 1 supplement | 1 | M55 denominator moves to the previous month-end: the active-customer rows are dated `snapshot_date + 1`; descriptions. |

## How the instructions were implemented

**E3 rename (2 members).** Renamed in place when the item was reached; later edits that address the old member name are routed to the new one through a rename map. The reference in m57's sql was updated by the item's own literal edit (`{resolved_within_15_days}` -> `{resolved_within_56_days}`). No other member referenced either name.

**C5 add.** `month_end_balance_day_weighted_cad` was inserted right after `month_end_balance_sum_cad` (kept, as instructed) with type sum, sql `{CUBE}.amount_cad * {CUBE}.month_days`, filter `{CUBE}.kind = 'balance'`, `public: false` and the description given. `month_days` comes from the item's literal cube.sql edit (`EXTRACT(DAY FROM period_date)` on balance rows, which is the number of days in that month because the snapshot is a month-end).

**C8 restructure (29 cubes).** In each cube listed in `region_by_date`:

1. Removed `a.province_code AS region_code, pv.province_name AS region_name` and the two joins `addresses a ... AND a.valid_to IS NULL` and `provinces pv` from the cust CTE.
2. Removed the `cu.region_code, cu.region_name` pass-through from the loan_attr and acct_attr CTEs that read them from cust.
3. In each output SELECT, replaced the region output (`cu./la./aa.region_code, region_name`, or the `COALESCE(la.region_*, aa.region_*)` pair in fee_income and gross_revenue) by `ad.province_code AS region_code, pvd.province_name AS region_name`.
4. Added `LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to)` and `LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code` right after the SELECT's segment join, with the customer and date taken from that segment join. The script asserts that each (customer, date) pair it finds is one of the pairs listed for the cube in `region_by_date`, and that every listed pair got a join: two branches each in calls_per_active_customer and loan_to_deposit, one elsewhere. loan_yield_ratios has no segment join (R13), so the join was appended to its only SELECT with `la.primary_customer_id` and `p.period_date`, which gives each part its own date as R8 asks for M35 and M39.

households_with_active_loan is not in C8's list. Its cust CTE keeps the old current-address columns, but they are not output and M53 has no region, so nothing reads them. The data has no overlapping address rows, so the date join never duplicates a row: every unchanged-metric total matches v1.

**C10 remove (11 cubes).** Deleted the `officer_name` dimension from charge_offs, interest_income, loan_installments, loan_losses, loan_payments_posted, loan_snapshot_borrowers, loan_snapshots, loan_yield_ratios, new_borrowers, new_loans and recoveries. `officer_id` stays in all 11. The `officer_name` column stays in the cube SQL, as allowed, and no dimension exposes it.

## Extra edits (intent of a change, beyond the literal list)

1. **E30, calls_per_active_customer.yml, cube.sql.** The active-customer rows are dated `snapshot_date + 1`, so the 2026-09-30 month-end would create an October 2026 M55 row (0 calls over 18,000 customers), outside the data period (R4). The active-customer branch now reads `FROM (SELECT DISTINCT snapshot_date, customer_id FROM active_holdings WHERE snapshot_date < DATE '2026-09-30') a`. November 2023 still has no denominator and returns null, as the manual says.
2. **C5, loan_yield_ratios.yml, descriptions of r15_m35_customers and r15_m39_customers.** They still called the denominator "average M01"; changed to "day-weighted average M01".

A scan of all descriptions for change wording (formerly, no longer, unchanged, previously, now, v1/v2, used to, instead of, replaced) and for stale v1 terms (15 days, 10 customers, 1 to 9, current address, officer branch history, multiply by 12, 2026-08-31, plus 5 days, product codes for M51, officer names) found nothing else.

## Checks

The v2 server ran with `start_cube_v2.sh` on port 4002. Postgres was queried read-only on port 5433.

**Compile and value.** Every public measure (148) was queried with no dimensions over the whole data. All returned a non-null value and none raised an error. Every non-public component is referenced by a public measure, with three exceptions that are not referenced: `month_end_balance_sum_cad`, kept as C5 instructs, and `gross_revenue.interest_part_cad` / `fee_part_cad`, which are also unreferenced in v1. No measure has a dangling `{member}` reference.

**Spot checks: v2 model = v2 manual.** For each change, the model value from the Cube REST API was compared with a value computed straight from the tables by SQL that I wrote from the v2 manual (test customers excluded under the new R3, CAD conversion per R2, and so on), not copied from the model. Tolerance was 1e-6 relative; every number matched exactly, or to about 15 digits where a float was involved.

| Item | Check | Values compared | Result | Example (model / SQL) |
| --- | --- | --- | --- | --- |
| E1 | M01 loans outstanding, every snapshot date (35 dates) | 35 | pass | 2026-09-30: 3780333754.20683100000000000000 / 3780333754.20683100000000000000 |
| E2 | M12 new loans, calendar 2025 | 1 | pass | 6843 / 6843 |
| C1 | R3 test customers (either domain, any case): M50 new customers 2025 and M49 at 2026-09-30 | 2 | pass | M50: 2855 / 2855 |
| E3 | M57 complaints resolved within 56 days, calendar 2025 | 1 | pass | 94.1501103752759382 / 94.1501103752759382 |
| E4 | M03 active borrowers (primary or co-borrower), 2026-06-30 | 1 | pass | 13460 / 13460 |
| E5 | M45 deposit inflows without interest credits, and M47, calendar 2025 | 2 | pass | M47: 25463559.38407200000000000000 / 25463559.38407200000000000000 |
| C2 | R2 monthly average USD rate for charge-offs and recoveries: M33 and M34, calendar 2025 | 2 | pass | M34: 9009444.36740402829408285500000000000000 / 9009444.367404028294082855000 |
| E6 | M14 average new loan size, calendar 2025 | 1 | pass | 122621.34710214818062253398 / 122621.34710214818062253398 |
| E7 | M10 modified active loans (rate_reduction or term_extension only), every snapshot date | 35 | pass | 2026-09-30: 854 / 854 |
| E8 | M32 gross write-offs (monthly average USD rate), calendar 2025 | 1 | pass | 13622239.7106073606466035360000000000000 / 13622239.7106073606466035360000000000000 |
| E9 | M19 applications received without same-day withdrawals, calendar 2025 | 1 | pass | 15720 / 15720 |
| E10 | M24 withdrawals without same-day withdrawals, calendar 2025 | 1 | pass | 1313 / 1313 |
| C3 | R15 helper: r15_m12_customers by region, 2025 (customers in any role on the new loans), and rows under 20 | 13 | pass | YT: 12 / 12 |
| E11 | M42 depositors, 2026-09-30 | 1 | pass | 15488 / 15488 |
| E12 | M26 pull-through within 60 days; 2025, and Jul-Sep 2026 (only approvals to 2026-08-01 judged) | 2 | pass | 2026Q3: 90.3682719546742210 / 90.3682719546742210 |
| E13 | M09 90+ days past due balance ratio, every snapshot date | 35 | pass | 2026-09-30: 0.217933738717273201610 / 0.217933738717273201610 |
| C4 | R17: M15 weighted average rate and M16 weighted average term, calendar 2025 (age band now forbidden in their descriptions) | 3 | pass | desc: {'m15_weighted_average_rate': True, 'm16 / {'m15_weighted_average_rate': True, 'm16 |
| E14 | M36 interest income without non-accrual loans, M38 and M39, calendar 2025 | 3 | pass | M39: 5.2716773648820905580424557917665033621 / 5.271677364882090558042455792 |
| E15 | M21 approvals, calendar 2025 | 1 | pass | 7575 / 7575 |
| E16 | M51 multi-product customers (two or more product families), every snapshot date | 35 | pass | 2026-09-30: 12150 / 12150 |
| C5 | R13 actual/365 with day-weighted denominator: M35 and M39 for 2025-Q1, February 2024 and calendar 2024 | 3 | pass | 2025Q1: {'M35': '0.22289336977708843397537669448 / {'M35': 0.22289336977708846, 'M39': 5.23 |
| E17 | M18 USD share of new volume, calendar 2025 | 1 | pass | 7.819013719731772437707 / 7.819013719731772437707 |
| E18 | M30 on-time payment rate (10-day grace), calendar 2025 | 1 | pass | 95.0541769424047782 / 95.0541769424047782 |
| E19 | M29 scheduled installments, calendar 2025 | 1 | pass | 215313 / 215313 |
| C6 | R19 consent only for email and phone: M58, M59, M60, calendar 2025, and M60 by campaign channel | 5 | pass | M60_phone: 90 / 90 |
| E20 | M37 net fee income without prepayment penalties (monthly average USD rate), calendar 2025 | 1 | pass | 4981968.07837892555722905000000000000000 / 4981968.07837892555722905000000000000000 |
| E21 | M46 deposit outflows, calendar 2025 | 1 | pass | 1103596215.97637900000000000000 / 1103596215.97637900000000000000 |
| E22 | M25 median business days to decision, calendar 2025 and by month | 13 | pass | 2025-12: 2 / 2.0 |
| C7 | R14 judged up to 2026-07-31: M31 and M30 by month, Jan to Sep 2026 (Aug and Sep have no value) | 9 | pass | 2026-09: [None, None] / [None, None] |
| E23 | M52 average products per active customer, 2026-09-30 and 2024-03-31 | 2 | pass | 2026-09-30: 2.4390257222434602 / 2.4390257222434602 |
| E24 | M44 new deposit accounts without closures within 30 days; 2025 and September 2026 | 2 | pass | 2026-09: 331 / 331 |
| E25 | M23 decline rate, calendar 2025 | 1 | pass | 47.0390827099209956 / 47.0390827099209956 |
| C8 | R8 region from the address valid on the metric date: M02 by region at 2024-06-30, M56 by region 2025, M42 by region at 2026-09-30 | 38 | pass | M56_YT: 2 / 2 |
| E26 | M53 households with an active loan (one-person households included), every snapshot date | 35 | pass | 2026-09-30: 11243 / 11243 |
| E27 | M56 complaints opened, calendar 2025 | 1 | pass | 976 / 976 |
| C9 | R10 loan branch = booking branch: M13 by branch, calendar 2025; M02 by branch at 2026-09-30 | 28 | pass | M13_114: 6956035.81000000000000000000 / 6956035.81000000000000000000 |
| E28 | M17 new borrowers (primary borrowers only), calendar 2025 and by product family | 4 | pass | total: 2043 / 2043 |
| E29 | M04 average balance per active loan, every snapshot date | 35 | pass | 2026-09-30: 144779.35560517908161311325 / 144779.35560517908161311325 |
| C10 | R16 officer dimension is officer_id only: no officer_name dimension in any cube; M12 by officer_id, calendar 2025 | 60 | pass | officer_name_dims: 0 / 0 |
| E30 | M55 calls per 1,000 active customers (previous month-end), every calendar month | 35 | pass | 2026-09: 44.6995198940455825 / 44.6995198940455825 |

Notes on the spot checks:

- C3 (R15 at 20): the helper r15_m12_customers by region in 2025 matches the SQL count of customers in any role, for all 13 regions. Three rows fall under 20 and must be left out (NU 6, NT 12, YT 12); at the old threshold of 10, only NU would have been.
- C6: a campaign channel with no records of M60's population (mail, in_branch) comes back as a row with M60 = 0 and r15_m60_customers = 0. Under the model's R25/R15 convention, an r15 value of 0 means the group is not a row, so the check drops such rows on the model side.
- C7: August and September 2026 return null for M30 and M31 (not yet judged), matching the SQL.
- C10 also checks the served metadata: 0 `officer_name` dimensions and 11 `officer_id` dimensions.
- E22 counts business days arithmetically (whole weeks x 5, plus the weekday remainder) rather than by listing dates as the model does, and takes the median in Python.

**v1 = v2 for unchanged metrics.** The same Cube queries were run against v1 (port 4001, after `start_cube.sh`) and v2 (port 4002). The rule changes that touch every metric (R3, R8, R10, R15, R16) do not move totals in this data, so totals and segment breakdowns of metrics without a material edit must be identical:

| Query | Expected | Outcome | v1 | v2 |
| --- | --- | --- | --- | --- |
| M01 @2026-09-30 | same | as expected | m01_outstanding_loan_balance=3780333754.206 | m01_outstanding_loan_balance=3780333754.206 |
| M02 @2026-09-30 | same | as expected | m02_active_loans=26111 | m02_active_loans=26111 |
| M03 @2026-06-30 | same | as expected | m03_active_borrowers=13460 | m03_active_borrowers=13460 |
| M04 @2026-09-30 | same | as expected | m04_average_balance_per_active_loan=144779.3556051 | m04_average_balance_per_active_loan=144779.3556051 |
| M05,M06 @2025-12-31 | same | as expected | m05_30_day_delinquency_rate=1.009834913944; m06_90_day_delinquency_rate=0.184404636459 | m05_30_day_delinquency_rate=1.009834913944; m06_90_day_delinquency_rate=0.184404636459 |
| M07,M08 @2025-12-31 | same | as expected | m07_30_day_delinquent_balance=14340244.48783; m08_90_day_delinquent_balance=6598222.577694 | m07_30_day_delinquent_balance=14340244.48783; m08_90_day_delinquent_balance=6598222.577694 |
| M09 @2026-09-30 | same | as expected | m09_90_day_delinquent_balance_share=0.217933738717 | m09_90_day_delinquent_balance_share=0.217933738717 |
| M11 @2025-12-31 | same | as expected | m11_secured_balance_share=85.09908687569 | m11_secured_balance_share=85.09908687569 |
| M12,M13,M14 2025 | same | as expected | m12_new_loans=6843; m13_new_loan_volume=839097878.2200; m14_average_new_loan_size=122621.3471021 | m12_new_loans=6843; m13_new_loan_volume=839097878.2200; m14_average_new_loan_size=122621.3471021 |
| M15,M16,M18 2025 | same | as expected | m15_weighted_average_rate=6.362453005741; m16_weighted_average_term=198.5761547258; m18_usd_share_of_new_volume=7.819013719731 | m15_weighted_average_rate=6.362453005741; m16_weighted_average_term=198.5761547258; m18_usd_share_of_new_volume=7.819013719731 |
| M12 by segment 2025 | same | as expected | retail:m12_new_loans=4338; small_business:m12_new_loans=1170; premier:m12_new_loans=1119; private:m12_new_loans=216 | retail:m12_new_loans=4338; small_business:m12_new_loans=1170; premier:m12_new_loans=1119; private:m12_new_loans=216 |
| M20,M21,M22,M23 2025 | same | as expected | m20_applications_decided=14303; m21_approvals=7575; m22_approval_rate=52.96091729007; m23_decline_rate=47.03908270992 | m20_applications_decided=14303; m21_approvals=7575; m22_approval_rate=52.96091729007; m23_decline_rate=47.03908270992 |
| M27,M28 2025 | same | as expected | m27_collections=473311796.5513; m28_interest_collected=162338680.6632 | m27_collections=473311796.5513; m28_interest_collected=162338680.6632 |
| M29 2025 | same | as expected | m29_installments_due=215313 | m29_installments_due=215313 |
| M40,M41,M43 @2026-09-30 | same | as expected | m40_deposit_balance=415963982.7398; m41_active_deposit_accounts=20666; m43_average_deposit_balance=19757.31243600 | m40_deposit_balance=415963982.7398; m41_active_deposit_accounts=20666; m43_average_deposit_balance=19757.31243600 |
| M42 @2026-09-30 | same | as expected | m42_depositors=15488 | m42_depositors=15488 |
| M46 2025 | same | as expected | m46_deposit_outflows=1103596215.976 | m46_deposit_outflows=1103596215.976 |
| M48 @2026-09-30 | same | as expected | m48_loan_to_deposit_ratio=908.8127604959 | m48_loan_to_deposit_ratio=908.8127604959 |
| M49,M52 @2026-09-30 | same | as expected | m49_active_customers=18311; m52_products_per_active_customer=2.439025722243 | m49_active_customers=18311; m52_products_per_active_customer=2.439025722243 |
| M50 2025 | same | as expected | m50_new_customers=2855 | m50_new_customers=2855 |
| M54 2025 | same | as expected | m54_support_calls=7297 | m54_support_calls=7297 |
| M56 2025 | same | as expected | m56_complaints_opened=976 | m56_complaints_opened=976 |
| M54 by segment 2025 | same | as expected | retail:m54_support_calls=4806; premier:m54_support_calls=1373; small_business:m54_support_calls=834; private:m54_support_calls=284 | retail:m54_support_calls=4806; premier:m54_support_calls=1373; small_business:m54_support_calls=834; private:m54_support_calls=284 |
| M10 @2026-09-30 | changed | as expected | m10_modified_active_loans=1146 | m10_modified_active_loans=854 |
| M17 2025 | changed | as expected | m17_new_borrowers=2073 | m17_new_borrowers=2043 |
| M19 2025 (no same-day withdrawals in data) | same | as expected | m19_applications_received=15720 | m19_applications_received=15720 |
| M24 2025 (no same-day withdrawals in data) | same | as expected | m24_withdrawals=1313 | m24_withdrawals=1313 |
| M25 2025 | changed | as expected | m25_median_days_to_decision=3 | m25_median_days_to_decision=2 |
| M26 2025 | changed | as expected | m26_pull_through_rate=89.88778877887 | m26_pull_through_rate=89.86138613861 |
| M30 2025 | changed | as expected | m30_on_time_payment_rate=92.46352983795 | m30_on_time_payment_rate=95.05417694240 |
| M31 2026-08 | changed | as expected | m31_missed_installments=301 | m31_missed_installments=None |
| M32 2025 | changed | as expected | m32_gross_charge_offs=13621562.86404 | m32_gross_charge_offs=13622239.71060 |
| M33 2025 | changed | as expected | m33_recoveries=4613146.200259 | m33_recoveries=4612795.343203 |
| M34 2025 | changed | as expected | m34_net_charge_offs=9008416.663783 | m34_net_charge_offs=9009444.367404 |
| M35,M39 2025 | changed | as expected | m35_net_charge_off_rate=0.285814082946; m39_portfolio_yield=5.282430851942 | m35_net_charge_off_rate=0.285745040825; m39_portfolio_yield=5.271677364882 |
| M36 2025 | changed | as expected | m36_interest_income=166494028.6404 | m36_interest_income=166214202.0191 |
| M37 2025 | changed | as expected | m37_net_fee_income=5312482.699910 | m37_net_fee_income=4981968.078378 |
| M38 2025 | changed | as expected | m38_gross_revenue=171806511.3403 | m38_gross_revenue=171196170.0975 |
| M44 Jan-Sep 2026 | changed | as expected | m44_new_deposit_accounts=2624 | m44_new_deposit_accounts=2619 |
| M45 2025 | changed | as expected | m45_deposit_inflows=1136826054.270 | m45_deposit_inflows=1129059775.360 |
| M47 2025 | changed | as expected | m47_net_deposit_flow=33229838.29362 | m47_net_deposit_flow=25463559.38407 |
| M51 @2026-09-30 | changed | as expected | m51_multi_product_customers=13071 | m51_multi_product_customers=12150 |
| M53 @2026-09-30 | changed | as expected | m53_households_with_an_active_loan=6476 | m53_households_with_an_active_loan=11243 |
| M55 2024-03 | changed | as expected | m55_calls_per_1000_active_customers=43.48539547095 | m55_calls_per_1000_active_customers=44.03090471047 |
| M57 2025 | changed | as expected | m57_complaints_resolved_within_56_days=67.10816777041 | m57_complaints_resolved_within_56_days=94.15011037527 |
| M58,M59,M60 2025 | changed | as expected | m58_campaign_contacts=22803; m59_campaign_response_rate=3.824058237951; m60_consent_breaches=718 | m58_campaign_contacts=23085; m59_campaign_response_rate=3.786008230452; m60_consent_breaches=436 |
| M02 by region @2024-06-30 (R8) | changed | as expected | 13 values | 13 values |
| M13 by branch 2025 (R10) | changed | as expected | 14 values | 14 values |

Changes with no effect in this data (the model implements them and the SQL checks pass, but the numbers equal v1):

- C1 (R3): no customer has an @qa.harbourline.ca email or an upper-case test email (400 test customers, all lower-case @test.harbourline.ca).
- E9 and E10: the data holds no withdrawal dated on its received_date, so M19 and M24 keep their v1 values.
- E24 affects only six accounts (opened 2024-04-24 and in 2026), so M44 for 2025 is unchanged; January to September 2026 falls from 2,624 to 2,619, and April 2024 loses one account.

## Consistency review fixes

An independent consistency check raised three must-fix items. They are applied in `build/structural.py` (the SUPPLEMENTS list and `finish`), so `build/apply_history.py` reproduces the whole model.

1. **Label meanings.** Every one of the 31 cube descriptions now carries one sentence, placed before the section 8 list (or at the end for loan_collateral_types, which has no such list): "Labels used in these descriptions (section 7): 'Not defined' means the bank has no metric for it, so a question asking for it is outside the catalog; 'Forbidden' means the data could produce it but a rule says no, so a question asking for it is refused, with the rule." The same sentence went into version 1 through `/home/claude/w2build/model/generate_model.py`: a new `TERMS` constant, added by `cube()`. In `generate_ext_model.py`, `cube()` adds it only to ext cubes whose members carry a 'Not defined' label. That covers 128 of 134 v1 files: all 31 base cubes and 97 of 103 ext cubes. Six ext cubes carry only 'Forbidden' labels and were left unchanged: ext_collections_vs_scheduled, ext_interest_income_per_active_loan, ext_new_loans_median, ext_yoy_collections, ext_yoy_new_loan_volume, ext_yoy_outstanding_loan_balance. Version-1 proof: a backup of the 134 files was taken before regeneration (`build/v1_model_backup/`). Every diff line is a `description:` line, the parsed YAML is identical apart from the cube description, and each changed cube description equals the old one with exactly this sentence inserted. The 60 base metric measures on port 4001, queried as in `tests/run_all_measures.py` (June 2025), return exactly the strings in `tests/all_measures_2025_06.json`: 0 of 60 differ (`build/t_v1_regress.py`).
2. **M37.** The m37_net_fee_income description now says: "No catalog metric reports prepayment penalties, so a question about them is outside the catalog." For consistency, the `fee_type` dimension description says the same about prepayment_penalty. The r15_m37_customers population now reads "(charged, not waived, other than prepayment penalties)", since it still described the population without the exclusion.
3. **M45 and M47 null-safe.** In deposit_inflows the predicate is `t.description IS DISTINCT FROM 'Interest'`; in deposit_flows it is `NOT (t.direction = 'credit' AND t.description IS NOT DISTINCT FROM 'Interest')`. The data has 0 null descriptions. M45 and M47 for 2025 are string-identical to the values before the change (1129059775.360451 and 25463559.384072). Across all 35 months, both equal an SQL computation that uses the old predicates.

After these fixes, everything was re-run on version 2. All 148 public measures return values. The 40 spot checks pass. The v1/v2 comparison gives 48 of 48 queries as expected (25 of 25 unchanged). The only SQL that differs from the earlier v2 build is the two predicates in item 3.

## Could not implement / open points

- Nothing in the change list was left out.
- Measure names whose manual labels changed (M01, M09, M25, M29, M32, M52) keep their v1 names, because the change list renames only M57's members. Only their descriptions carry the new labels.
- households_with_active_loan still has the unused current-address columns in its cust CTE (see C8 above). They do not affect any output.
- The version-1 server was restored at the end with `/home/claude/w2build/model/start_cube.sh` and is serving on port 4001. The v2 server on 4002 is stopped, because the two share Cube Store ports.
