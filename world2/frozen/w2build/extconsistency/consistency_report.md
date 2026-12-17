# Consistency report: extended metrics E001 to E140

Inputs checked: `manual_addendum_extended.md` (E1, E2, E3), `business_manual.md`, `notes_ext/` (140 notes plus `index_ext.md`), `model/ext_*.yml` (103 cubes) and `model/meta_ext.json` (325 measures: 140 metric measures, 140 R15 helpers, 45 hidden components). The YAML descriptions and `meta_ext.json` match exactly (0 differences over 1,697 members), so "model" below means both.

## How it was checked

Scripts parsed the addendum into one record per metric (name, definition, counted-by date, base metric, time-grain row, dimension row) and compared each metric with its note sections and its model measure description:

- Definition: model text compared with the addendum string by string (identical for 138 metrics; E109 and E111 add only a restatement of the threshold). Note definitions checked for every key token (product, currency, segment, channel, threshold, window length, base metric IDs, percentage or times 1,000, R4 start, R23, above 100) and then read in full.
- Counted by: all 140 notes and 140 model descriptions match the addendum.
- Time grains: allowed, not defined and forbidden compared per grain group. All 9 addendum groups match in both sources.
- Dimensions: a parser assigned allowed, not defined or forbidden to product, product family, currency, region, segment, age band, branch, officer, collateral type, channel, fee type, call reason, complaint category and gender in each note and each model description, and compared them with E3. Qualifiers (loan products, deposit products, any product, account branch, handling branch, loan or account branch, per R11, per the primary-only rule, channel from the application, collateral "none") were checked separately. Cube dimension descriptions ("Allowed for E..." / "not defined for E...") and the presence of each allowed dimension in each cube were also checked. No mismatch in either source.
- E1 rules per family (fixed attribute, currency, segment, 60/120-day, trailing, year-over-year, primary-only, ratios, medians) and the E3 footnotes (R17, R18) checked per metric with patterns, then read.
- Rules, Data used and Pitfalls lines of the notes, and the Rules clauses of the model, deduplicated and read in full for facts not in the addendum or manual. All dates in notes and model were checked against the dates in the manual and addendum.
- SQL: every cube's SQL, measures, filters and R15 helpers were read (grouped by identical base SQL) against the descriptions and the addendum.

## Findings

| ID | Metric | Kind | Severity | Detail |
| --- | --- | --- | --- | --- |
| C01 | E108, E109 | Missing fact (model) | minor | E1 says the 60-day and 120-day versions keep the active-loan population, so a group with active loans and none over the threshold shows 0, not an empty row (R25). The notes for E108 and E109 say this, and the model says it for E110 to E113, but the E108 and E109 measure descriptions do not. The SQL already returns 0 (filtered count over NULLIF of active loans), so answers do not change. |
| C02 | E009-E016, E043-E048, E079, E080, E096-E107, E114-E122 (37 notes) | Missing fact (notes) | minor | E1: a fixed attribute cannot be a breakdown or filter, "use the base metric". These notes mark the fixed attribute as not defined but do not point to the base metric. `index_ext.md` states the rule once for all versions, and every model description repeats it, so the notes agent has it only if it reads the index. |
| C03 | E065-E068, E134, E136, E140 | Notes and model differ in wording | minor | Notes list "product" as not defined and do not name product family; the model names both. Same meaning under the manual's combined "Product, product family" column. |
| C04 | E108-E113 | Notes and model differ in wording | minor | Base metric: model says M05, M07, M09 (as in the addendum heading); notes say "M05 (and M06)", "M07 (and M08)". Not contradictory, since the threshold replaces 30 or 90 days, but a "which base metric" question could get two different answers. |
| C05 | E001-E004, E069-E071 | Extra fact (notes) | minor | Notes name the products: Residential Mortgage, Auto Loan, Personal Loan, Small Business Loan, Chequing Account, Savings Account, Guaranteed Investment Certificate. These names are not in the manual, the addendum or the model descriptions. |
| C06 | E001-E048, E069-E133, E135, E138, E139 (116 model descriptions) | Extra fact (model) | minor | Model adds "Calendar week is not among the allowed grains" (or "Week is not..."). Not stated in the manual or addendum; consistent with their allowed lists. Notes are silent on calendar week. |
| C07 | E017-E032, E039-E042, E045-E048, E075-E083, E088-E099, E114-E122, E124, E125, E132, E135 (58 model descriptions) | Extra derived fact (model); notes and model differ in coverage | minor | Model carries the full fiscal calendar and its consequences: FY2024, its Q1 and P1 are incomplete; FY2026, its Q4 and P12 are incomplete; FY2027 is refused. These follow correctly from R4 and R7. Among the notes only E124 states the FY2024 part; the others rely on the base notes. |

No finding of kind (4): no model SQL contradicts its own description or the addendum.

## Totals

| Severity | Count |
| --- | --- |
| Must fix | 0 |
| Minor | 7 |
| Total | 7 |

By kind: missing fact 2 (C01 model, C02 notes), extra fact 3 (C05 notes, C06 and C07 model), notes and model wording 2 (C03, C04), SQL contradiction 0.

## Checks with no finding

- Definitions, counted-by dates, time grains and every dimension status agree across addendum, notes and model for all 140 metrics.
- SQL matches the definitions: fixed-attribute slices filter the right column (loans or accounts product and currency, primary customer's segment on the counted date, the application customer's segment on decision_date, each customer's own segment for E100-E107, application channel). DPD thresholds 60 and 120 with balance > 0; E112/E113 divide by all of M01. Trailing windows start at the first day of the month two (eleven) months before D's month, with covered_from, covered_to and window_complete, and segment and age band on each record's own date. YoY snapshot cubes map each month-end to the same month-end one year later (2024-02-29 to 2025-02-28); flow cubes map day (29 February left out), calendar periods and fiscal periods (same number, fiscal_year + 1). Each YoY R15 helper is the smaller of the two customer counts. Ratios use COALESCE on the numerator and NULLIF on the denominator (0 with denominator records, no value without), and their R15 helpers count the denominator's customers. Medians use PERCENTILE_CONT(0.5) over one row per loan or account. E135 takes each installment's scheduled_amount from its lowest payment_id at the due_date rate. Primary-only cubes filter role primary and active records.
- R3 (test customers), R2 (latest earlier rate, CAD at 1, fee in its own currency), R10 (officer's branch on orig_date, account branch, handling branch) are applied as described.
- Not verifiable from the YAML: E065/E066 take the call date as `call_ts::date`. That matches R24 if `call_ts` is stored as a local timestamp without time zone, which the manual implies; the column type is not shown.

## Verdict on equal knowledge

The two agents carry the same knowledge for every point that decides an answer: definition, counted-by date, base metric, allowed, not defined and forbidden grains and dimensions, and the E1 rule for each family. Nothing contradicts between notes, model and addendum, and the model SQL computes what its descriptions say. The seven differences are minor. Two could matter at the margin: C02 (the notes agent must read `index_ext.md` to know to suggest the base metric) and C07 (the notes agent must rely on the base notes for fiscal-calendar incompleteness). Fixing C01 to C04 would make the two sources match word for word on these points. C05 should either be removed from the notes or added to the model, depending on whether the product names are confirmed in the `products` table.
