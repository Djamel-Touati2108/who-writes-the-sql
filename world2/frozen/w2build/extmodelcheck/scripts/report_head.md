# Independent check of the extended metrics E001 to E140

Checker scope: only the files in this folder (business_manual.md, manual_addendum_extended.md, schema.sql, value_domains.md), the world2 database (read-only user) and the Cube API (meta and load). I did not open the model's YAML or any other agent's work. Every SQL query was written from the manual and the addendum; Cube's generated SQL was never requested or copied.

## Totals

- Probes run: {n}
- Matching: {match}
- Mismatching: {mism} (investigated below)
- Errors: {err}
- Extended metrics covered: {covered} of 140. Every trailing, year-over-year and ratio metric has at least two probes.
- Rows compared: {rows_c} returned by Cube, {rows_s} by my SQL.
- Rows where one side gave a null metric and the other gave no row: {nm} (treated as equal, listed per probe).
- Probes in strict mode (0 and "no row" compared exactly, not treated as equal): {strict}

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
