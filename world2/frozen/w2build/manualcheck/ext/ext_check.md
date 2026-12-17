# Check of manual_addendum_extended.md (E001 to E140)

Inputs: catalog_sizes.md (C3), business_manual.md (R1 to R25, M01 to M60), manual_addendum_extended.md. Inputs not edited.

## What was checked and passed

- (1) List and order, by script: E2 has exactly 140 rows, E001 to E140 in sequence, no duplicates. Each row matches the C3 family, base metric and variant value in C3 order (product versions M01, M02, M06, M08, M12, M13, M27, M32, M36 x MTG, AUTO, PERS, SBL; currency x CAD, USD; trailing 3/12 of the 10 bases; deposit product x CHQ, SAV, GIC; segment x 4; 60/120-day of M05, M07, M09; channel x 3; YoY x 6; primary-only x 3; the nine others in C3 order). 0 mismatches, none missing, none extra.
- Each E id appears exactly once in the E3 time-grain table and exactly once in the E3 dimension table.
- Counted-by date of every non-ratio metric equals its base metric's (script); the five ratios (E134 to E137, E140) name each part's own date, as R9 requires.
- R4 start-date clause (M12 to M18, M44) is on every origination and opening variant (E017 to E024, E039, E040, E049 to E052, E075 to E077, E088 to E095, E124, E132).
- Currency: CAD at 1, USD at the counted-date rate or latest earlier rate, balances at the snapshot-date rate (R2). Loan currency from loans, deposit currency from deposit_accounts.
- Attribution: primary customer for loan amounts and loan counts, application's own customer for M22, each customer's own segment for M49 and M51 (R11), segment taken on the counted date (R9).
- Populations: R25 0-not-empty for E013 to E016, E110 to E113; no-row for E029 to E032, E055, E056; ratios use the denominator's population, as R15 says.
- R5 and R6 on all snapshot versions; R6 on E033 to E036, E059, E060, E063, E064, E126; R13 not touched (M35, M39 have no variants); R17 on E096 to E099, E114 to E122, E134; R18 on E067, E068, E140.
- Dimensions: every "yes", "not defined" and "forbidden" matches the base row of section 7, with the fixed attribute (and product family for product versions) marked not defined. Collateral type kept only for variants of M01 and M02.
- Trailing window dates, completeness dates (3-month from 2024-01-31, 12-month from 2024-10-31) and first comparable YoY snapshot (2024-11-30) are correct.
- No new business facts found: every fact used (products, channels, fiscal quarter lengths, payoff above scheduled amount) is in the base manual.

## Findings

| ID | Metric | Problem | Severity | Proposed fix |
| --- | --- | --- | --- | --- |
| X01 | E129, E130 (E1 "Primary-only versions") | E1 says a co-borrower or joint holder "is counted only if they are also primary on another active loan or active deposit account". Read literally, a co-borrower who is primary on a deposit account counts in E129 (active primary borrowers), and a joint holder who is primary on a loan counts in E130 (primary depositors). This contradicts the E2 definitions of E129 and E130, and two analysts could compute different counts. | must fix | Replace with: "A co-borrower or joint holder is counted only if they are also primary on a record of the metric's own population: an active loan for E129, an active deposit account for E130, either for E131." |
| X02 | E129 to E131 (E1 "Primary-only versions") | "Each customer is classified by their own region, segment and age band on the snapshot date (R11)" can be read as region on the snapshot date (the address valid then), which conflicts with R8 (region is the current address). The trailing-window text gets this right by naming only segment and age band. Customers who moved would be placed differently by two analysts. | must fix | Reword: "Each customer is classified by their own region (current address, R8), and by their own segment and age band on the snapshot date (R9, R11)." |
| X03 | E135 | The denominator takes "each installment's scheduled_amount ... once, however many payment rows it has", but does not say which row's value to take. The manual does not state that scheduled_amount is the same on every row of an installment (and loan modifications such as payment holidays and term extensions exist). Two analysts could take the first row, the last row or the maximum. | must fix | Name the row, for example "the scheduled_amount on the installment's row with the lowest payment_id". Only if the data shows one value per installment may the addendum say so instead, citing the check; do not state it as a fact unchecked. |
| X04 | Intro (all) | The intro lists the variant kinds (one attribute fixed, threshold, trailing window, year earlier, primary only, "a ratio of two base metrics") but omits the medians E132, E133, and E135, whose denominator (sum of scheduled_amount) is not a base metric. | minor | Add "a median over a base metric's records, or a ratio built from base metrics or their records". |
| X05 | E057, E058 | Defined as E055 (or E056) minus recoveries, while E055 says a group with no charge-offs has no row. For a group with recoveries in the window and no charge-offs, one analyst reports a negative value, another no row. The same gap exists in M34 (R25 is silent on M34), so it is inherited, not introduced. | minor | Settle it for M34 in the base manual and make E057, E058 point to that; do not add a rule in the addendum alone. |
| X06 | E124, E125, E126 (E1 "Year-over-year change") | When the earlier period is incomplete (calendar year 2024 vs 2023, which covers only 2023-11-01 to 2023-12-31; calendar Q4 2024 vs Q4 2023, two months; FY2025 P1, Q1 and year vs FY2024), the rule computes a percent change between values over different spans. It is well defined and follows R4, but the number is misleading, and an analyst could instead restrict the current period to the matching dates. | minor | Keep R4, but add one sentence: "The current value is never cut to match the earlier period's covered dates; the answer says that the two values cover different spans." Optionally list the affected periods. |
| X07 | E124, E125 (E1 "Year-over-year change") | E1 handles "earlier value is 0" but not a group with no earlier records (no row under R25, e.g. a branch with no originations a year earlier). The R15 clause drops such a row, but analysts could disagree on whether to report it as an R15 exclusion or as "no earlier value". | minor | "If a group has no earlier value (no records, or 0), the change has no value; the row is left out and the answer says why. It is not counted among rows left out under R15." |
| X08 | E137 vs E134, E136, E140 | All four follow M55 (flow in a month / snapshot at month-end). E137 lists fiscal grains as forbidden (R6, citing M36); E134, E136 and E140 list them as not defined, as M55 does, although their denominators (M49) are snapshot metrics that R6 also names. The same pattern gets two different categories. | minor | Pick one treatment for the four: either follow M55 (fiscal not defined for all four) or cite R6 for all four (fiscal forbidden, since each has a snapshot denominator). |
| X09 | E049 to E068 | E1 says trailing values as of different month-ends "are never added", which reads as a prohibition (like R5), but E3 classes "grouped by calendar quarter or year without picking one month-end" as not defined. No manual rule forbids it, so not defined is the right category, but the two texts disagree. | minor | Reword E1: "Windows as of different month-ends overlap, so a sum across month-ends is not defined." |
| X10 | E135 | Day grain (and any group/period with no installments due) drops every payment whose group has no due installment, because the population is the denominator's. At day grain most rows are empty or meaningless (payments are rarely on the due date). Defined, but of little use and easy to misread. | minor | Consider listing day as not defined for E135 (calendar month and longer only), as M55 restricts its grain. |

## Recheck

Recheck of the revised manual_addendum_extended.md (revised for X01, X02, X03, X06, X07, X08, X09). The structural script was rerun: still 140 definitions, E001 to E140 in source order, 0 mismatches, each ID once in the time-grain table and once in the dimension table.

| ID | Metric | Status | Note |
| --- | --- | --- | --- |
| X01 | E129, E130 | fixed | Co-borrower or joint holder now counts only if primary on a record of the metric's own population (active loan for E129, active deposit account for E130, either for E131). |
| X02 | E129 to E131 | fixed | Region is now the current address (R8); segment and age band are on the snapshot date. |
| X03 | E135 | fixed | scheduled_amount comes from the installment's row with the lowest payment_id, converted at the due_date rate. |
| X04 | Intro | open (minor) | The intro still describes the variants as fixed attribute, threshold, trailing, year earlier, primary only "or a ratio of two base metrics", which leaves out the medians and E135's denominator. |
| X05 | E057, E058 | open (minor) | Inherited from M34: a group with recoveries and no charge-offs could be shown as a negative value or as no row. To be settled in the base manual. |
| X06 | E124 to E126 | partly fixed, see N1 | An incomplete earlier period is now refused, so a year-long value is no longer compared with a two-month one. But the opposite case remains: an incomplete current period (calendar year 2026, Q4 2026, FY2026 P12, Q4 and year) is still answered against a full earlier period, for example 9 months against 12. The fix also creates N1. |
| X07 | E124, E125 | fixed | "A group with no records in the earlier period has no row." This matches R15 ("combinations with no records are not rows"). |
| X08 | E137 | fixed | E134, E136, E137 and E140 now share one row: calendar month only, any other grain not defined, as for M55. |
| X09 | E049 to E068 | fixed | E1 and E3 now agree: one row per month-end, never added; grouping by quarter or year without a month-end is not defined. |
| X10 | E135 | open (minor) | Day grain is still allowed; rows are mostly empty or meaningless. |

New problems (fresh pass, must-fix only):

| ID | Metric | Problem | Severity | Proposed fix |
| --- | --- | --- | --- | --- |
| N1 | E124, E125, E126 (E1 "Year-over-year change", R4 bullet) | The revision refuses a question whose earlier period is incomplete (crosses 2023-11-01). R4 says an incomplete period is reported for the dates covered and refuses only periods with no data. So this is a new rule, not an application of R4, and it breaks the addendum's own statement that it "adds no business facts and no rules". It is also asymmetric: an incomplete current period is still answered (see X06). An analyst following R4 would answer calendar year 2024, Q4 2024, and FY2025 P1, Q1 and year; the addendum refuses them. | must fix | Return to R4: report both values for the dates covered, state each value's dates, and add one sentence saying the current value is not cut to match the earlier one and the answer says that the spans differ. Treat an incomplete current period the same way. If refusing is the intended policy, it has to go into R4 in the base manual for both ends, not into the addendum alone. |

Totals after recheck: 6 fixed (X01, X02, X03, X07, X08, X09); 1 partly fixed (X06, carried into N1); 3 open, all minor (X04, X05, X10); 1 new must fix (N1).

## Recheck 2

Recheck of the addendum revised for N1 only.

How I confirmed nothing else changed: I kept no copy of the previous version, so this is not a full textual diff. The file still has 353 lines and grew by exactly 86 bytes, which is exactly the size change of the one revised line (line 53, the R4 bullet of E1 "Year-over-year change"). The structural script still gives 140 definitions in source order with 0 mismatches, and each ID once in each E3 table. Spot checks: the earlier fixes for X01, X02, X03, X07, X08 and X09 are still in place. A substitution elsewhere that kept the same length cannot be ruled out by this method. business_manual.md and catalog_sizes.md are unchanged.

| ID | Status | Note |
| --- | --- | --- |
| N1 | fixed | The question is refused only when a period has no data. An incomplete earlier or current period (crossing 2023-11-01 or 2026-09-30) is reported for its own dates, and the answer states each value's dates. The new text adds "The two spans then differ, and neither value is trimmed to match the other". This matches R4 and adds no rule. |
| X06 | fixed | The current and earlier periods are now treated the same way. A mismatched span (for example calendar year 2024 against 2023-11-01 to 2023-12-31, or 2026 to date against 2025) is still a weak comparison, but it is defined and disclosed, as R4 allows. |
| X07 | fixed (kept) | Line 56 is unchanged. |

Totals after recheck 2: 8 fixed (X01, X02, X03, X06, X07, X08, X09, N1); 3 open, all minor (X04, X05, X10); 0 must fix.
