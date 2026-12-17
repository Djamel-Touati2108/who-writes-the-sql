# Independent check of the extended metrics E001 to E140

Checker scope: only the files in this folder (business_manual.md, manual_addendum_extended.md, schema.sql, value_domains.md), the world2 database (read-only user) and the Cube API (meta and load). I did not open the model's YAML or any other agent's work. Every SQL query was written from the manual and the addendum; Cube's generated SQL was never requested or copied.

## Totals

- Probes run: 262
- Matching: 261
- Mismatching: 1 (investigated below)
- Errors: 0
- Extended metrics covered: 140 of 140. Every trailing, year-over-year and ratio metric has at least two probes.
- Rows compared: 7185 returned by Cube, 7033 by my SQL.
- Rows where one side gave a null metric and the other gave no row: 151 (treated as equal, listed per probe).
- Probes in strict mode (0 and "no row" compared exactly, not treated as equal): 34

## How the comparison works

- Scripts are in `scripts/`: `common.py` (Cube client, read-only Postgres connection, base CTEs for test-customer exclusion, the daily USD rate with fallback to the latest earlier rate, current-address region, primary customer, branch on orig_date), `facts.py` (one fact set per base metric family, each with its own counted date and classification), `build.py` (turns one probe spec into a Cube query plus an independent SQL query), `probes_a.py` to `probes_g.py` (the probes), `runner.py` (runs and compares), `make_report.py` (builds this report from `report_head.md`, the results and `report_tail.md`). `meta.json` and `meta_summary.txt` are the Cube member list used to name measures. Raw results are in `results_a.json` to `results_g.json`, run logs in `log_a.txt` to `log_g.txt`.
- Tolerances: money within 0.01% relative or $1; counts exact; percentages within 0.01 points; other ratios (per 1,000, loans per borrower) within 0.01% relative. Null equals only null.
- A row of zeros on one side equals a missing row on the other, except in the strict probes (group F and G), where 0 versus no row is compared exactly to test R25 and the addendum's ratio rule.
- A row whose metric is null on one side equals a missing row on the other. Cube cannot drop a group, so it shows "no value" as null (the model's own descriptions say a null metric with an R15 helper of 0 is not a row). I counted these separately so they stay visible.
- For year-over-year probes the metric is the change; current_value and earlier_value are compared too where both sides have the row.

## What my SQL does (from the manual and the addendum)

- R3: a loan or account is excluded if any of its borrowers or holders has an email ending in @test.harbourline.ca; calls, complaints and applications of test customers are excluded.
- R2: each row converts on its counted date (snapshot date, orig_date, paid_date, due_date, txn_date, fee_date, accrual month-end) using the USD rate on that date or the latest earlier one; CAD at 1; fees from their own currency_code.
- R8, R9, R11, R22: region is the current address; segment and age band are taken on each record's counted date (new row applies on a change date); amounts and record counts by the primary customer; customer counts by each customer's own attributes, once under each product, currency, branch or officer they hold.
- Age is whole years with a 29 February birthday falling on 1 March in other years (customers born 1980-02-29 and 1996-02-29 are in the data and were probed on 2025-02-28 and 2026-02-28).
- R10: loan branch is the officer's branch on orig_date; account branch is deposit_accounts.branch_id; call branch is the handling branch.
- R4: new loans and new accounts count only dates from 2023-11-01; trailing windows and year-over-year periods keep whatever dates they cover, untrimmed.
- Trailing windows: first day of the month two (or eleven) months before D's month up to D, one computation over the whole window.
- Year-over-year: snapshot D against the month-end of the same month a year earlier; day against the same month and day; calendar month, quarter, year against the same one a year earlier; fiscal year, quarter, period against the same number in the previous fiscal year from fiscal_calendar. A group with no records in either period has no row; an earlier value of 0 gives no value.
- Ratios E134 to E140: the population is the denominator's; groups with a denominator and no numerator show 0; groups without a denominator have no row. E135's denominator is each distinct (loan_id, installment_no) once, with the scheduled_amount of its lowest payment_id row, converted on its due_date.
- Medians use percentile_cont(0.5), which averages the two middle values (R23).


## Every probe

Columns: probe, metrics, what it asks, rows returned by Cube / by my SQL, rows that differ, result. 
"null=no row" counts rows where one side returns the metric as null and the other returns no row (both mean no value).


### A. Loan product and currency versions (E001-E048)

| Probe | Metrics | What it asks | Cube rows | SQL rows | Differing | null=no row | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | E001, E005, E009, E013 | MTG snapshot versions: one snapshot date 2025-02-28, total | 1 | 1 | 0 | 0 | MATCH |
| A02 | E001, E005, E009, E013 | MTG snapshot versions: last snapshot 2026-09-30 (fx 09-29) by region | 13 | 13 | 0 | 0 | MATCH |
| A03 | E002, E006, E010, E014 | AUTO snapshot versions: per month-end Jan-Jun 2024 | 6 | 6 | 0 | 0 | MATCH |
| A04 | E002, E006, E010, E014 | AUTO snapshot versions: leap-day snapshot 2024-02-29 by currency | 2 | 2 | 0 | 0 | MATCH |
| A05 | E003, E007, E011, E015 | PERS snapshot versions: 2025-06-30 by segment (primary on snapshot date) | 4 | 4 | 0 | 0 | MATCH |
| A06 | E003, E007, E011, E015 | PERS snapshot versions: first snapshot 2023-11-30 by age band | 4 | 4 | 0 | 0 | MATCH |
| A07 | E004, E008, E012, E016 | SBL snapshot versions: 2025-12-31 by branch (R10) | 14 | 14 | 0 | 0 | MATCH |
| A08 | E004, E008, E012, E016 | SBL snapshot versions: 2026-03-31 by region x age band (R25 zeros) | 46 | 46 | 0 | 0 | MATCH |
| A09 | E001, E005, E009, E013 | MTG snapshot versions: per month-end by officer (R25 zeros) | 248 | 248 | 0 | 0 | MATCH |
| A10 | E004, E008, E012, E016 | SBL snapshot versions: per month by currency x segment | 32 | 32 | 0 | 0 | MATCH |
| A11 | E017, E021 | MTG new loans and volume: by month Oct 2023-Mar 2024 (Oct 2023 before data: carried-over loans must not count, R4) | 5 | 5 | 0 | 0 | MATCH |
| A12 | E018, E022 | AUTO new loans and volume: by fiscal year and quarter (FY2024 Q1 incomplete) | 12 | 12 | 0 | 0 | MATCH |
| A13 | E019, E023 | PERS new loans and volume: year 2025 by application channel | 3 | 3 | 0 | 0 | MATCH |
| A14 | E020, E024 | SBL new loans and volume: by day around leap day 2024-02-29 | 6 | 6 | 0 | 0 | MATCH |
| A15 | E018, E022 | AUTO new loans and volume: FY2024 by fiscal period x currency (USD at orig_date rate) | 24 | 24 | 0 | 0 | MATCH |
| A16 | E017, E021 | MTG new loans and volume: by quarter 2026 (Q3 ends at data end, Q4 none) x segment | 12 | 12 | 0 | 0 | MATCH |
| A17 | E019, E023 | PERS new loans and volume: 2024 by age band x region | 45 | 45 | 0 | 0 | MATCH |
| A18 | E020, E024 | SBL new loans and volume: by year x branch | 54 | 54 | 0 | 0 | MATCH |
| A19 | E025 | Collections MTG: by calendar quarter | 12 | 12 | 0 | 0 | MATCH |
| A20 | E026 | Collections AUTO: Mar 2025 by segment on paid_date | 4 | 4 | 0 | 0 | MATCH |
| A21 | E027 | Collections PERS: by fiscal year x branch | 42 | 42 | 0 | 0 | MATCH |
| A22 | E028 | Collections SBL: by day around leap day x currency | 9 | 9 | 0 | 0 | MATCH |
| A23 | E029 | Gross charge-offs MTG: by year | 4 | 4 | 0 | 0 | MATCH |
| A24 | E030 | Gross charge-offs AUTO: 2025 by region (no row where none, R25) | 8 | 8 | 0 | 0 | MATCH |
| A25 | E031 | Gross charge-offs PERS: by month 2024 | 12 | 12 | 0 | 0 | MATCH |
| A26 | E032 | Gross charge-offs SBL: by fiscal quarter | 12 | 12 | 0 | 0 | MATCH |
| A27 | E033 | Interest income MTG: by month H1 2024 | 6 | 6 | 0 | 0 | MATCH |
| A28 | E034 | Interest income AUTO: by quarter 2025 x currency | 8 | 8 | 0 | 0 | MATCH |
| A29 | E035 | Interest income PERS: by year x age band (2023 and 2026 incomplete) | 16 | 16 | 0 | 0 | MATCH |
| A30 | E036 | Interest income SBL: 2026 Q3 by branch | 14 | 14 | 0 | 0 | MATCH |
| A31 | E037 | CAD loan balance 2025-02-28 by product | 4 | 4 | 0 | 0 | MATCH |
| A32 | E038 | USD loan balance 2026-09-30 (no rate that day: 2026-09-29 rate) by region | 11 | 11 | 0 | 0 | MATCH |
| A33 | E038 | USD loan balance per month-end 2024 (weekend month-ends use earlier rate) | 12 | 12 | 0 | 0 | MATCH |
| A34 | E039 | CAD new loan volume by quarter | 12 | 12 | 0 | 0 | MATCH |
| A35 | E040 | USD new loan volume by day Sep 26-30 2026 (09-30 holiday) | 5 | 5 | 0 | 0 | MATCH |
| A36 | E040 | USD new loan volume by fiscal year x product | 9 | 9 | 0 | 0 | MATCH |
| A37 | E041 | CAD collections by year x product family | 12 | 12 | 0 | 0 | MATCH |
| A38 | E042 | USD collections by day 2025-06-27..07-02 (weekend + Canada Day) | 6 | 6 | 0 | 0 | MATCH |
| A39 | E043 | CAD deposit balance 2025-12-31 by product | 3 | 3 | 0 | 0 | MATCH |
| A40 | E044 | USD deposit balance per month-end 2026 | 9 | 9 | 0 | 0 | MATCH |
| A41 | E044 | USD deposit balance 2026-09-30 by account branch | 14 | 14 | 0 | 0 | MATCH |
| A42 | E045 | CAD deposit inflows by month Q1 2024 | 3 | 3 | 0 | 0 | MATCH |
| A43 | E046 | USD deposit inflows by fiscal year x product | 9 | 9 | 0 | 0 | MATCH |
| A44 | E047 | CAD deposit outflows 2025 by segment | 4 | 4 | 0 | 0 | MATCH |
| A45 | E048 | USD deposit outflows by day 2024-12-23..12-28 (holidays) | 6 | 6 | 0 | 0 | MATCH |
| A46 | E041 | CAD collections FY2026 P12 (runs past data end) by age band | 48 | 48 | 0 | 0 | MATCH |

### B. Trailing 3- and 12-month windows (E049-E068)

| Probe | Metrics | What it asks | Cube rows | SQL rows | Differing | null=no row | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B01 | E049 | E049 as of 2025-03-31 (complete) | 1 | 1 | 0 | 0 | MATCH |
| B02 | E049 | E049 as of 2023-12-31: window from 2023-10-01, covered 2023-11-01..12-31 (R4 incomplete; carried-over loans excluded) | 1 | 1 | 0 | 0 | MATCH |
| B03 | E049 | E049 per month-end Jul-Dec 2026 x channel (windows past data end) | 15 | 15 | 0 | 0 | MATCH |
| B04 | E050 | E050 as of 2024-06-30 (incomplete 12m) x product | 4 | 4 | 0 | 0 | MATCH |
| B05 | E050 | E050 as of 2025-09-30 x segment on orig_date | 4 | 4 | 0 | 0 | MATCH |
| B06 | E050 | E050 as of 2027-08-31: only Sep 2026 covered | 1 | 1 | 0 | 0 | MATCH |
| B07 | E051 | E051 per month-end Nov 2023-Mar 2024 | 5 | 5 | 0 | 0 | MATCH |
| B08 | E051 | E051 as of leap day 2024-02-29 x currency | 2 | 2 | 0 | 0 | MATCH |
| B09 | E052 | E052 as of 2024-10-31 (first complete 12m) | 1 | 1 | 0 | 0 | MATCH |
| B10 | E052 | E052 as of 2026-09-30 x region | 13 | 13 | 0 | 0 | MATCH |
| B11 | E052 | E052 as of 2023-10-31: window lies partly before data (Nov 2022-Oct 2023) -> entirely before 2023-11-01, refused/no row | 1 | 1 | 0 | 0 | MATCH |
| B12 | E053 | E053 as of 2025-03-31 | 1 | 1 | 0 | 0 | MATCH |
| B13 | E053 | E053 per month-end x age band on paid_date | 16 | 16 | 0 | 0 | MATCH |
| B14 | E054 | E054 as of 2025-12-31 x product family | 3 | 3 | 0 | 0 | MATCH |
| B15 | E054 | E054 as of 2024-03-31 (incomplete) filtered USD | 1 | 1 | 0 | 0 | MATCH |
| B16 | E055 | E055 as of 2025-06-30 x product | 4 | 4 | 0 | 0 | MATCH |
| B17 | E055 | E055 per month-end Aug-Nov 2026 (past data end) | 4 | 4 | 0 | 0 | MATCH |
| B18 | E056 | E056 as of 2024-12-31 x region (no row where none, R25) | 10 | 10 | 0 | 0 | MATCH |
| B19 | E056 | E056 as of 2026-09-30 x branch | 14 | 14 | 0 | 0 | MATCH |
| B20 | E057 | E057 as of 2025-03-31 | 1 | 1 | 0 | 0 | MATCH |
| B21 | E057 | E057 per month-end x product (recoveries without charge-offs in window) | 24 | 24 | 0 | 0 | MATCH |
| B22 | E058 | E058 as of 2025-09-30 x segment (each part on own date) | 4 | 4 | 0 | 0 | MATCH |
| B23 | E058 | E058 as of 2024-06-30 (incomplete) | 1 | 1 | 0 | 0 | MATCH |
| B24 | E059 | E059 as of 2024-02-29 (3 month-ends Dec-Feb) | 1 | 1 | 0 | 0 | MATCH |
| B25 | E059 | E059 as of 2023-11-30: one month-end covered x currency | 2 | 2 | 0 | 0 | MATCH |
| B26 | E060 | E060 as of 2025-10-31 x product | 4 | 4 | 0 | 0 | MATCH |
| B27 | E060 | E060 per month-end Sep 2026-Jan 2027 (past data end) | 5 | 5 | 0 | 0 | MATCH |
| B28 | E061 | E061 as of 2025-03-31 x fee type | 7 | 7 | 0 | 0 | MATCH |
| B29 | E061 | E061 as of 2024-01-31 (first complete 3m) x any product | 5 | 5 | 0 | 0 | MATCH |
| B30 | E062 | E062 as of 2026-06-30 x loan-or-account branch | 14 | 14 | 0 | 0 | MATCH |
| B31 | E062 | E062 as of 2024-09-30 (incomplete 12m) | 1 | 1 | 0 | 0 | MATCH |
| B32 | E063 | E063 as of 2025-06-30 x product (deposit products: fees only) | 5 | 5 | 0 | 0 | MATCH |
| B33 | E063 | E063 per month-end Nov 2023-Feb 2024 | 4 | 4 | 0 | 0 | MATCH |
| B34 | E064 | E064 as of 2025-12-31 x segment | 4 | 4 | 0 | 0 | MATCH |
| B35 | E064 | E064 as of 2026-12-31 (covered 2026-01-01..09-30) x currency | 2 | 2 | 0 | 0 | MATCH |
| B36 | E065 | E065 as of 2025-03-31 x reason | 9 | 9 | 0 | 0 | MATCH |
| B37 | E065 | E065 per month-end x handling branch | 56 | 56 | 0 | 0 | MATCH |
| B38 | E066 | E066 as of 2025-10-31 x age band on call date | 4 | 4 | 0 | 0 | MATCH |
| B39 | E066 | E066 as of 2026-09-30 x region | 13 | 13 | 0 | 0 | MATCH |
| B40 | E067 | E067 as of 2026-09-30 x category | 7 | 7 | 0 | 0 | MATCH |
| B41 | E067 | E067 per month-end x segment | 24 | 24 | 0 | 0 | MATCH |
| B42 | E068 | E068 as of 2024-10-31 | 1 | 1 | 0 | 0 | MATCH |
| B43 | E068 | E068 as of 2025-05-31 x region | 13 | 13 | 0 | 0 | MATCH |

### C. Deposit product, segment, 60/120-day and channel versions (E069-E122)

| Probe | Metrics | What it asks | Cube rows | SQL rows | Differing | null=no row | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C01 | E069, E072 | CHQ deposit balance and active accounts: 2025-02-28 by segment | 4 | 4 | 0 | 0 | MATCH |
| C02 | E070, E073 | SAV deposit balance and active accounts: per month-end Jan-Apr 2024 (incl. leap day) | 4 | 4 | 0 | 0 | MATCH |
| C03 | E071, E074 | GIC deposit balance and active accounts: 2026-09-30 by currency | 2 | 2 | 0 | 0 | MATCH |
| C04 | E069, E072 | CHQ deposit balance and active accounts: 2023-11-30 by account branch | 14 | 14 | 0 | 0 | MATCH |
| C05 | E070, E073 | SAV deposit balance and active accounts: 2025-08-31 by region x age band | 51 | 51 | 0 | 0 | MATCH |
| C06 | E071, E074 | GIC deposit balance and active accounts: per month-end x segment | 16 | 16 | 0 | 0 | MATCH |
| C07 | E075 | New CHQ accounts: by month Sep 2023-Feb 2024 (pre-data opened_dates excluded, R4) | 4 | 4 | 0 | 0 | MATCH |
| C08 | E076 | New SAV accounts: by fiscal quarter x currency | 24 | 24 | 0 | 0 | MATCH |
| C09 | E077 | New GIC accounts: 2025 by segment x age band on opened_date | 14 | 14 | 0 | 0 | MATCH |
| C10 | E075 | New CHQ accounts: by day around leap day x branch | 5 | 5 | 0 | 0 | MATCH |
| C11 | E078 | Deposit inflows CHQ: by month Q4 2024 | 3 | 3 | 0 | 0 | MATCH |
| C12 | E079 | Deposit inflows SAV: by fiscal year x segment (interest credits included) | 12 | 12 | 0 | 0 | MATCH |
| C13 | E080 | Deposit inflows GIC: 2026 YTD by region | 13 | 13 | 0 | 0 | MATCH |
| C14 | E081 | Deposit outflows CHQ: by quarter 2025 x currency | 8 | 8 | 0 | 0 | MATCH |
| C15 | E082 | Deposit outflows SAV: by day around leap day | 3 | 3 | 0 | 0 | MATCH |
| C16 | E083 | Deposit outflows GIC: by year x branch | 54 | 54 | 0 | 0 | MATCH |
| C17 | E084 | Loan balance, retail: 2025-02-28 by product | 4 | 4 | 0 | 0 | MATCH |
| C18 | E085 | Loan balance, premier: per month-end x currency | 6 | 6 | 0 | 0 | MATCH |
| C19 | E086 | Loan balance, private: 2026-09-30 by region | 12 | 12 | 0 | 0 | MATCH |
| C20 | E087 | Loan balance, small_business: 2024-12-31 by age band x branch | 55 | 55 | 0 | 0 | MATCH |
| C21 | E088, E092 | New loans and volume, retail: by month Oct 2023-Jan 2024 | 3 | 3 | 0 | 0 | MATCH |
| C22 | E089, E093 | New loans and volume, premier: by fiscal year x channel | 9 | 9 | 0 | 0 | MATCH |
| C23 | E090, E094 | New loans and volume, private: 2025 by product | 4 | 4 | 0 | 0 | MATCH |
| C24 | E091, E095 | New loans and volume, small_business: by quarter 2024 x currency | 8 | 8 | 0 | 0 | MATCH |
| C25 | E088, E092 | New loans and volume, retail: 2026 Q3 by officer | 55 | 55 | 0 | 0 | MATCH |
| C26 | E096 | Approval rate, retail (segment on decision_date): by month H1 2025 | 6 | 6 | 0 | 0 | MATCH |
| C27 | E097 | Approval rate, premier (segment on decision_date): by fiscal quarter | 12 | 12 | 0 | 0 | MATCH |
| C28 | E098 | Approval rate, private (segment on decision_date): 2024 by channel | 3 | 3 | 0 | 0 | MATCH |
| C29 | E099 | Approval rate, small_business (segment on decision_date): by year x product | 16 | 16 | 0 | 0 | MATCH |
| C30 | E100, E104 | Active / multi-product customers, retail: 2025-02-28 total | 1 | 1 | 0 | 0 | MATCH |
| C31 | E101, E105 | Active / multi-product customers, premier: per month-end x region | 52 | 52 | 0 | 0 | MATCH |
| C32 | E102, E106 | Active / multi-product customers, private: 2026-09-30 by age band | 4 | 4 | 0 | 0 | MATCH |
| C33 | E103, E107 | Active / multi-product customers, small_business: 2024-12-31 total | 1 | 1 | 0 | 0 | MATCH |
| C34 | E100 | Active / multi-product customers, retail: 2025-06-30 by product (customer counts under each product held, R11) | 7 | 7 | 0 | 0 | MATCH |
| C35 | E103, E107 | Active / multi-product customers, small_business: per month-end x region x age band | 182 | 182 | 0 | 0 | MATCH |
| C36 | E101 | Active / multi-product customers, premier: 2023-11-30 by product family | 4 | 4 | 0 | 0 | MATCH |
| C37 | E102, E106 | Active / multi-product customers, private: leap-day snapshot x region | 11 | 11 | 0 | 0 | MATCH |
| C38 | E108, E109, E110, E111, E112, E113 | 60/120-day delinquency: 2025-02-28 total | 1 | 1 | 0 | 0 | MATCH |
| C39 | E108, E109, E110, E111, E112, E113 | 60/120-day delinquency: per month-end x product | 20 | 20 | 0 | 0 | MATCH |
| C40 | E108, E109, E110, E111, E112, E113 | 60/120-day delinquency: 2026-09-30 by officer (0 not empty when none over threshold, R25) | 62 | 62 | 0 | 0 | MATCH |
| C41 | E108, E109, E110, E111, E112, E113 | 60/120-day delinquency: 2024-06-30 by region x segment | 49 | 49 | 0 | 0 | MATCH |
| C42 | E108, E109, E110, E111, E112, E113 | 60/120-day delinquency: 2025-11-30 by currency x age band | 8 | 8 | 0 | 0 | MATCH |
| C43 | E108, E109, E110, E111, E112, E113 | 60/120-day delinquency: leap-day snapshot by branch | 14 | 14 | 0 | 0 | MATCH |
| C44 | E114 | Applications received, branch: by month | 4 | 4 | 0 | 0 | MATCH |
| C45 | E115 | Applications received, online: FY2025 by fiscal period | 12 | 12 | 0 | 0 | MATCH |
| C46 | E116 | Applications received, broker: 2025 by segment (on received_date) x product | 16 | 16 | 0 | 0 | MATCH |
| C47 | E115 | Applications received, online: by day around leap day x region | 13 | 13 | 0 | 0 | MATCH |
| C48 | E117, E120 | Approvals and approval rate, branch: by quarter | 11 | 11 | 0 | 0 | MATCH |
| C49 | E118, E121 | Approvals and approval rate, online: 2025 Q3 by segment on decision_date | 4 | 4 | 0 | 0 | MATCH |
| C50 | E119, E122 | Approvals and approval rate, broker: by fiscal year x currency | 6 | 6 | 0 | 0 | MATCH |
| C51 | E117, E120 | Approvals and approval rate, branch: by month x product family x region | 88 | 87 | 1 | 0 | MISMATCH |
| C52 | E119, E122 | Approvals and approval rate, broker: by day | 7 | 7 | 0 | 0 | MATCH |
| C53 | E096 | Approval rate, retail (segment on decision_date): by fiscal year x region | 39 | 39 | 0 | 0 | MATCH |
| C54 | E097 | Approval rate, premier (segment on decision_date): by day around leap day | 4 | 4 | 0 | 0 | MATCH |
| C55 | E098 | Approval rate, private (segment on decision_date): by quarter 2026 x currency | 6 | 6 | 0 | 0 | MATCH |
| C56 | E099 | Approval rate, small_business (segment on decision_date): 2025 by channel x product family | 9 | 9 | 0 | 0 | MATCH |
| C57 | E118, E121 | Approvals and approval rate, online: by fiscal quarter x product | 48 | 48 | 0 | 0 | MATCH |
| C58 | E117, E120 | Approvals and approval rate, branch: 2024 by segment x region | 47 | 47 | 0 | 0 | MATCH |
| C59 | E037 | CAD loan balance per month-end Q3 2026 by segment | 12 | 12 | 0 | 0 | MATCH |
| C60 | E043 | CAD deposit balance per month-end Nov 2023-Feb 2024 by age band | 16 | 16 | 0 | 0 | MATCH |

### D. Year-over-year (E123-E128)

| Probe | Metrics | What it asks | Cube rows | SQL rows | Differing | null=no row | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D01 | E123 | E123 2025-02-28 vs leap day 2024-02-29 | 1 | 1 | 0 | 0 | MATCH |
| D02 | E123 | E123 per month-end Sep 2024-Jan 2025 (first comparable 2024-11-30; earlier dates refused) | 5 | 3 | 0 | 2 | MATCH |
| D03 | E123 | E123 2026-09-30 vs 2025-09-30 by product | 4 | 4 | 0 | 0 | MATCH |
| D04 | E123 | E123 2025-12-31 by segment (each date own segment) x currency | 8 | 8 | 0 | 0 | MATCH |
| D05 | E123 | E123 2026-02-28 by officer (officers absent a year earlier -> no row) | 62 | 61 | 0 | 1 | MATCH |
| D06 | E124 | E124 calendar years (2024 vs Nov-Dec 2023 only; 2026 Jan-Sep vs full 2025, untrimmed) | 3 | 3 | 0 | 0 | MATCH |
| D07 | E124 | E124 by month x channel (Oct 2024 vs Oct 2023: earlier has no data -> no row) | 18 | 15 | 0 | 3 | MATCH |
| D08 | E124 | E124 fiscal years (FY2025 vs FY2024 from 2023-11-01; FY2026 incomplete) | 4 | 2 | 0 | 2 | MATCH |
| D09 | E124 | E124 FY2025 quarters vs FY2024 quarters (Q4 14 vs 13 weeks) x product | 16 | 16 | 0 | 0 | MATCH |
| D10 | E124 | E124 by day around 2025-02-28 / 03-01 vs 2024 (2024-02-29 not compared) | 5 | 5 | 0 | 0 | MATCH |
| D11 | E124 | E124 by quarter x region | 104 | 99 | 0 | 5 | MATCH |
| D12 | E125 | E125 by month (Feb 2025 vs Feb 2024 incl. leap day) | 4 | 4 | 0 | 0 | MATCH |
| D13 | E125 | E125 fiscal periods FY2025-26 vs previous year (P1 FY2024 incomplete, P12 FY2026 incomplete) | 24 | 24 | 0 | 0 | MATCH |
| D14 | E125 | E125 by day x currency (rate on each date) | 8 | 8 | 0 | 0 | MATCH |
| D15 | E125 | E125 by year x age band x segment (classified on each record date) | 32 | 32 | 0 | 0 | MATCH |
| D16 | E125 | E125 fiscal quarters x branch | 224 | 112 | 0 | 112 | MATCH |
| D17 | E126 | E126 by month (first comparable Nov 2024) | 5 | 5 | 0 | 0 | MATCH |
| D18 | E126 | E126 by quarter x product (Q4 2024 vs Q4 2023 Nov-Dec only) | 48 | 32 | 0 | 16 | MATCH |
| D19 | E126 | E126 by year x currency | 6 | 6 | 0 | 0 | MATCH |
| D20 | E127 | E127 2025-02-28 vs 2024-02-29 | 1 | 1 | 0 | 0 | MATCH |
| D21 | E127 | E127 per month-end Oct 2024-Sep 2026 | 24 | 23 | 0 | 1 | MATCH |
| D22 | E127 | E127 2026-06-30 by account branch x product | 42 | 42 | 0 | 0 | MATCH |
| D23 | E127 | E127 2025-09-30 by region x age band | 52 | 50 | 0 | 2 | MATCH |
| D24 | E128 | E128 2025-02-28 vs 2024-02-29 | 1 | 1 | 0 | 0 | MATCH |
| D25 | E128 | E128 per month-end x segment on each date | 24 | 20 | 0 | 4 | MATCH |
| D26 | E128 | E128 2026-09-30 by product (per R11, each product held) | 7 | 7 | 0 | 0 | MATCH |
| D27 | E128 | E128 2025-11-30 by region x age band | 52 | 50 | 0 | 2 | MATCH |

### E. Primary-only, medians and ratios (E129-E140)

| Probe | Metrics | What it asks | Cube rows | SQL rows | Differing | null=no row | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E01 | E129 | E129 2025-02-28 total (co-borrowers excluded unless primary on an active loan) | 1 | 1 | 0 | 0 | MATCH |
| E02 | E129 | E129 2025-02-28 by own age band | 4 | 4 | 0 | 0 | MATCH |
| E03 | E129 | E129 2026-09-30 by product of loans held as primary | 4 | 4 | 0 | 0 | MATCH |
| E04 | E129 | E129 per month-end x own region x segment | 147 | 147 | 0 | 0 | MATCH |
| E05 | E129 | E129 leap day by officer of loans held as primary | 58 | 58 | 0 | 0 | MATCH |
| E06 | E129 | E129 2025-06-30 by currency x branch | 28 | 28 | 0 | 0 | MATCH |
| E07 | E130 | E130 2025-02-28 total (joint holders excluded unless primary) | 1 | 1 | 0 | 0 | MATCH |
| E08 | E130 | E130 2026-09-30 by deposit product held as primary | 3 | 3 | 0 | 0 | MATCH |
| E09 | E130 | E130 per month-end x currency | 8 | 8 | 0 | 0 | MATCH |
| E10 | E130 | E130 2025-12-31 by account branch x segment | 56 | 56 | 0 | 0 | MATCH |
| E11 | E131 | E131 2025-02-28 total (primary on active loan or active deposit account) | 1 | 1 | 0 | 0 | MATCH |
| E12 | E131 | E131 2025-02-28 by segment x age band | 16 | 16 | 0 | 0 | MATCH |
| E13 | E131 | E131 per month-end by product held as primary | 28 | 28 | 0 | 0 | MATCH |
| E14 | E131 | E131 2023-11-30 by region x product family | 52 | 52 | 0 | 0 | MATCH |
| E15 | E132 | E132 median new loan size: 2025 total | 1 | 1 | 0 | 0 | MATCH |
| E16 | E132 | E132 median new loan size: by month x currency (USD at orig_date rate; even counts average two middle values) | 10 | 10 | 0 | 0 | MATCH |
| E17 | E132 | E132 median new loan size: by fiscal year x product | 12 | 12 | 0 | 0 | MATCH |
| E18 | E132 | E132 median new loan size: by day around leap day x channel | 9 | 9 | 0 | 0 | MATCH |
| E19 | E132 | E132 median new loan size: by quarter 2026 x segment x age band | 48 | 48 | 0 | 0 | MATCH |
| E20 | E133 | E133 median deposit balance (active accounts): 2025-02-28 total | 1 | 1 | 0 | 0 | MATCH |
| E21 | E133 | E133 median deposit balance (active accounts): per month-end x product | 9 | 9 | 0 | 0 | MATCH |
| E22 | E133 | E133 median deposit balance (active accounts): 2026-09-30 x currency x segment | 8 | 8 | 0 | 0 | MATCH |
| E23 | E133 | E133 median deposit balance (active accounts): 2025-07-31 by account branch | 14 | 14 | 0 | 0 | MATCH |
| E24 | E133 | E133 median deposit balance (active accounts): 2023-11-30 by region x age band | 51 | 51 | 0 | 0 | MATCH |
| E25 | E134 | E134 by month H1 2024 | 6 | 6 | 0 | 0 | MATCH |
| E26 | E134 | E134 by month x region (applicant region vs customer region) | 39 | 39 | 0 | 0 | MATCH |
| E27 | E134 | E134 by month x segment (received_date vs month-end segment) | 12 | 12 | 0 | 0 | MATCH |
| E28 | E134 | E134 by month x region x segment (0 where no applications) | 98 | 98 | 0 | 0 | MATCH |
| E29 | E136 | E136 by month | 4 | 4 | 0 | 0 | MATCH |
| E30 | E136 | E136 by month x segment (fee via primary of source, on fee_date) | 12 | 12 | 0 | 0 | MATCH |
| E31 | E136 | E136 Sep 2026 x region x age band | 52 | 52 | 0 | 0 | MATCH |
| E32 | E140 | E140 by month 2024 | 12 | 12 | 0 | 0 | MATCH |
| E33 | E140 | E140 by month x age band | 12 | 12 | 0 | 0 | MATCH |
| E34 | E140 | E140 by month x region x segment (0 where no complaints) | 102 | 102 | 0 | 0 | MATCH |
| E35 | E137 | E137 by month H1 2024 | 6 | 6 | 0 | 0 | MATCH |
| E36 | E137 | E137 by month x product x currency | 21 | 21 | 0 | 0 | MATCH |
| E37 | E137 | E137 Sep 2026 by officer (loans closed in month accrue but are not active) | 62 | 62 | 0 | 0 | MATCH |
| E38 | E137 | E137 Nov-Dec 2023 x segment x age band | 32 | 32 | 0 | 0 | MATCH |
| E39 | E135 | E135 by month H1 2024 | 6 | 6 | 0 | 0 | MATCH |
| E40 | E135 | E135 2025 by product | 4 | 4 | 0 | 0 | MATCH |
| E41 | E135 | E135 by fiscal quarter | 12 | 12 | 0 | 0 | MATCH |
| E42 | E135 | E135 by day (days with payments but no installments due have no row) | 10 | 10 | 0 | 0 | MATCH |
| E43 | E135 | E135 Nov-Dec 2023 x currency x segment (each part on own date) | 16 | 16 | 0 | 0 | MATCH |
| E44 | E135 | E135 by quarter 2026 x branch | 42 | 42 | 0 | 0 | MATCH |
| E45 | E138 | E138 2025-02-28 total (balance incl. dormant / depositors on active accounts) | 1 | 1 | 0 | 0 | MATCH |
| E46 | E138 | E138 per month-end x product | 9 | 9 | 0 | 0 | MATCH |
| E47 | E138 | E138 2026-09-30 x region x segment (num by primary holder, den by own) | 51 | 51 | 0 | 0 | MATCH |
| E48 | E138 | E138 2025-05-31 x branch x currency | 28 | 28 | 0 | 0 | MATCH |
| E49 | E139 | E139 2025-02-28 total | 1 | 1 | 0 | 0 | MATCH |
| E50 | E139 | E139 per month-end x product | 12 | 12 | 0 | 0 | MATCH |
| E51 | E139 | E139 2026-09-30 x age band (num by primary, den by own) | 4 | 4 | 0 | 0 | MATCH |
| E52 | E139 | E139 2025-08-31 by officer | 61 | 61 | 0 | 0 | MATCH |

### F. Strict R25 (0 versus no row) and 29 February birthdays

| Probe | Metrics | What it asks | Cube rows | SQL rows | Differing | null=no row | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F01 | E013, E016, E009, E012 | STRICT R25: E016/E012 SBL by officer 2026-09-30: officers with active SBL loans and none 90+ show 0 | 62 | 62 | 0 | 0 | MATCH |
| F02 | E013, E009 | STRICT R25: E013/E009 MTG per month-end x region x age band | 141 | 141 | 0 | 0 | MATCH |
| F03 | E014, E010 | STRICT R25: E014 AUTO leap day x branch x segment | 56 | 56 | 0 | 0 | MATCH |
| F04 | E015 | STRICT R25: E015 PERS by officer | 59 | 59 | 0 | 0 | MATCH |
| F05 | E110, E111, E112, E113 | STRICT R25: E110-E113 by officer x currency: 0 not empty | 121 | 121 | 0 | 0 | MATCH |
| F06 | E108, E109 | STRICT R25: E108/E109 per month-end x branch x product | 112 | 112 | 0 | 0 | MATCH |
| F07 | E029 | STRICT R25: E029 MTG by month x region: no row where none | 26 | 26 | 0 | 0 | MATCH |
| F08 | E032 | STRICT R25: E032 SBL by quarter x officer | 148 | 148 | 0 | 0 | MATCH |
| F09 | E046 | STRICT R25: E046 USD inflows by day x branch over holidays | 64 | 64 | 0 | 0 | MATCH |
| F10 | E055 | STRICT R25: E055 per month-end x product x region: no row without charge-offs | 107 | 107 | 0 | 0 | MATCH |
| F11 | E057 | STRICT R25: E057 per month-end x product x region: recovery-only groups are rows | 123 | 123 | 0 | 0 | MATCH |
| F12 | E058 | STRICT R25: E058 as of 2026-09-30 x officer | 58 | 58 | 0 | 0 | MATCH |
| F13 | E067 | STRICT R25: E067 as of 2024-01-31 x region x category | 46 | 46 | 0 | 0 | MATCH |
| F14 | E134 | STRICT R25: E134 x region x segment | 102 | 102 | 0 | 0 | MATCH |
| F15 | E140 | STRICT R25: E140 x region x age band | 153 | 153 | 0 | 0 | MATCH |
| F16 | E136 | STRICT R25: E136 x region x segment x age band | 337 | 337 | 0 | 0 | MATCH |
| F17 | E137 | STRICT R25: E137 x officer x currency | 242 | 242 | 0 | 0 | MATCH |
| F18 | E135 | STRICT R25: E135 by day x officer (payments without dues: no row; dues without payments: 0) | 180 | 179 | 0 | 1 | MATCH |
| F19 | E135 | STRICT R25: E135 Sep 2026 x branch x segment | 56 | 56 | 0 | 0 | MATCH |
| F20 | E135 | STRICT R25: E135 FY2026 periods x region (P12 past data end) | 156 | 156 | 0 | 0 | MATCH |
| F21 | E138 | STRICT R25: E138 x branch x age band (dormant-only groups: no row) | 56 | 56 | 0 | 0 | MATCH |
| F22 | E139 | STRICT R25: E139 leap day x officer x segment | 226 | 226 | 0 | 0 | MATCH |
| F23 | E130 | E130 primary depositors by age band on 2026-02-28 (1996-02-29 births still under 30) | 4 | 4 | 0 | 0 | MATCH |
| F24 | E131 | E131 active primary customers by age band on 2025-02-28 (1980-02-29 birth still 44) | 4 | 4 | 0 | 0 | MATCH |
| F25 | E069, E072 | E069/E072 CHQ by age band on 2026-02-28 and 2026-03-31 | 8 | 8 | 0 | 0 | MATCH |
| F26 | E070, E073 | E070/E073 SAV by age band on 2025-02-28 and 2026-02-28 | 4 | 4 | 0 | 0 | MATCH |
| F27 | E001, E005 | E001/E005 MTG by age band on 2025-02-28 | 4 | 4 | 0 | 0 | MATCH |
| F28 | E100 | E100-E103 via E101..: active customers small_business/retail by age band 2026-02-28 | 4 | 4 | 0 | 0 | MATCH |

### G. R15 helper spot checks

| Probe | Metrics | What it asks | Cube rows | SQL rows | Differing | null=no row | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G01 | E025 | R15 helper for E025 MTG collections by month x region: customers any role on the loans of the payments | 39 | 39 | 0 | 0 | MATCH |
| G02 | E133 | R15 helper for E133 median deposit balance by product on 2025-02-28: customers any role on the active accounts | 3 | 3 | 0 | 0 | MATCH |
| G03 | E125 | R15 helper for E125 by month x region: smaller of the two customer counts (E1) | 26 | 26 | 0 | 0 | MATCH |
| G04 | E134 | R15 helper for E134 by month x region: the denominator's customers (active customers) | 26 | 26 | 0 | 0 | MATCH |
| G05 | E057 | R15 helper for E057 as of 2025-06-30 x product: customers any role on loans of charge-offs and recoveries in the window | 4 | 4 | 0 | 0 | MATCH |
| G06 | E135 | R15 helper for E135 by month x product: customers any role on the loans of the installments due (denominator) | 8 | 8 | 0 | 0 | MATCH |

## Coverage per metric (number of probes)

E001 4, E002 2, E003 2, E004 3, E005 4, E006 2, E007 2, E008 3, E009 5, E010 3, E011 2, E012 4, E013 5, E014 3, E015 3, E016 4, E017 2, E018 2, E019 2, E020 2, E021 2, E022 2, E023 2, E024 2, E025 2, E026 1, E027 1, E028 1, E029 2, E030 1, E031 1, E032 2, E033 1, E034 1, E035 1, E036 1, E037 2, E038 2, E039 1, E040 2, E041 2, E042 1, E043 2, E044 2, E045 1, E046 2, E047 1, E048 1, E049 3, E050 3, E051 2, E052 3, E053 2, E054 2, E055 3, E056 2, E057 4, E058 3, E059 2, E060 2, E061 2, E062 2, E063 2, E064 2, E065 2, E066 2, E067 3, E068 2, E069 3, E070 3, E071 2, E072 3, E073 3, E074 2, E075 2, E076 1, E077 1, E078 1, E079 1, E080 1, E081 1, E082 1, E083 1, E084 1, E085 1, E086 1, E087 1, E088 2, E089 1, E090 1, E091 1, E092 2, E093 1, E094 1, E095 1, E096 2, E097 2, E098 2, E099 2, E100 3, E101 2, E102 2, E103 2, E104 1, E105 1, E106 2, E107 2, E108 7, E109 7, E110 7, E111 7, E112 7, E113 7, E114 1, E115 2, E116 1, E117 3, E118 2, E119 2, E120 3, E121 2, E122 2, E123 5, E124 6, E125 6, E126 3, E127 4, E128 4, E129 6, E130 5, E131 5, E132 5, E133 6, E134 6, E135 10, E136 4, E137 5, E138 5, E139 5, E140 4

## Mismatches investigated

### C51: E117 / E120 (approvals and approval rate, branch channel) by month x product family x region

- What differs: for 2026-08, consumer lending, PE, Cube returns a row with E117 = 0 and E120 = null. My SQL returns no row.
- What is behind it: the only branch-channel application in that group is one withdrawn PERS application whose decision_date is 2026-08-30. Cube's helper columns for that row are decided_applications = 0, r15_e117_customers = 0 and r15_e120_customers = 0.
- What the manual says: "Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision" (section 6, loan_applications). M21 is "Approved applications" and M20 is "Applications approved or declined". R25 says "A row exists for a group only when the population has records in it", and the 0-not-empty exceptions it lists (M07 to M11, M18, M31) do not include M21 or M22. The addendum keeps the base population for fixed-attribute versions: "Everything else in the base definition stays as it is: its counted date, its conversion to CAD, its population and its classification" (E1).
- Verdict: no number is wrong. Every approval count and approval rate that exists on both sides matches. The defect is presentational: the ext_applications_decided_* cubes are built over all applications with a decision_date, so withdrawn-only groups surface as phantom rows (0 approvals, blank rate). The model marks them with an R15 helper of 0, which its own descriptions define as "not a row", so an agent that applies the helper drops them. One that reads only the metric would show "0 approvals" for a group that has no row under R25. At day x product x region grain this happens in 631 (branch), 496 (online), 367 (broker) and 639 (retail segment) rows. Severity: low. Fix: restrict these cubes to decision in (approved, declined), or have E117 to E119 return null when decided_applications is 0.

## Ambiguities found

1. Year-over-year when a group has records in the earlier period but none in the current one. E1 says "A group with no records in the earlier period has no row" but says nothing about the reverse case. It could be read as a change of -100% or as no row (the current value of the base metric does not exist under R25). Cube returns the change as null (seen in D11, for example 2025 Q1, NU, where only the earlier quarter has records), and my SQL returns no row, so they agree. The addendum should say which reading is intended.
2. Year-over-year rows for periods that only exist as the "earlier" part. If the date range or fiscal year is left open, Cube emits rows such as calendar year 2027 or FY2027 with only an earlier value and a null change. The change is correctly empty, but R4 says such a period has no data and the question is refused. An agent should bound the reporting range.
3. Withdrawn-only groups in the decided-application versions (E096 to E099, E117 to E122): see C51. The manual is clear that a withdrawal is not a decision, but neither the manual nor the addendum says whether E117 to E119 follow M21's own records (no row) or the decided population (0). R25's list of 0-not-empty metrics suggests no row.
4. Currency for fee-based metrics (E061 to E064 by currency). E1 defines currency for loan balances, principal, payments and deposit balances and transactions only. The manual says a fee "converts from its own currency_code", but the breakdown could mean the fee's currency or the source loan's or account's currency. In this data every fee's currency_code equals its source's currency, so the numbers are unaffected.
5. E135 groups with payments but no installments due. E1 says a group with no denominator records has no row, and M27 is counted by paid_date while installments are counted by due_date, so at fine grains (day x officer in F18) a group can have collections and nothing due. Cube returns a null share and my SQL returns no row. That agrees with E1, but it means an officer's collections on that day simply vanish from E135, and the addendum does not mention it.
6. E138 mixes populations. The numerator (M40) counts open and dormant accounts, but the denominator (M42) only counts holders of active accounts. A group (say branch x age band) whose balance sits only in dormant or zero-balance accounts has no row, because the population is the denominator's. Both sides behave like this, but it is not obvious to a reader.
7. R15 for year-over-year. "A row is shown only if both the current and the earlier value have at least 10 distinct customers" is implemented in the model as one helper holding the smaller of the two counts. That is equivalent, and my spot check (G03) agrees.
8. Trailing windows as of month-ends after 2026-09-30. The model accepts as-of dates up to the last window that still overlaps the data (for example 2027-08-31 covering only September 2026) and reports the covered dates. This follows E1's "incomplete" rule, but E3 does not say how far past the data an as-of date may go. A window lying wholly before the data (as of 2023-10-31) correctly returns no row.

## Things checked that showed no problem

- Incomplete trailing windows at both ends (as of 2023-11-30, 2023-12-31, 2024-06-30 for 12 months, 2026-10-31 to 2027-08-31), windows wholly before the data, and per-month-end series. Carried-over loans with orig_date before 2023-11-01 never enter a window.
- Year-over-year with an incomplete earlier period (2024 against November and December 2023, FY2025 against FY2024 from 2023-11-01, FY2024 Q4 with 14 weeks against FY2025 Q4 with 13) and an incomplete current period (2026, FY2026), with neither value trimmed. Also checked: 2025-02-28 against 2024-02-29 for snapshots, day grain around 29 February, and the first comparable snapshot date 2024-11-30.
- Fiscal grains for flows (FY2024 P1 starts three days before the data, FY2026 P12 runs past it).
- Primary-only counting (E129 to E131), including breakdowns by the product, currency, branch and officer of records held as primary, and the union for E131.
- R25: 0 (not empty) for 90-, 60- and 120-day balances, rates and shares on groups with active loans; no row for charge-off, inflow and complaint groups without records; recovery-only groups present in net charge-offs; 0 numerators and missing denominators in E134 to E140.
- USD conversion on weekends and holidays (2024-12-25/26, 2025-07-01, 2026-09-30 using the 2026-09-29 rate).
- Medians with even and odd counts, by every allowed dimension.
- R15 helpers for a flow, a median, a year-over-year change, a ratio, a trailing net figure and E135 (G01 to G06).
