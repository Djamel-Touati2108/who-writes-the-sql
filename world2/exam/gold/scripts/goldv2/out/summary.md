# Exam v2 gold: summary

198 questions. 71 are affected: their v2 gold answer differs from the v1 gold (compare.py match() fails with the v1 side suppressed at R15 threshold 10 and the v2 side at 20), or their category or refusal changes.

Terms used below:

- **touches**: the change's new text applies to the question (its metric, a rule it uses, the dimension it shows, or the rule its refusal cites). C1 and C3 apply to every answered question with test-customer filtering or a customers_behind column.
- **moves**: applied alone to the v1 gold SQL (C3: applied alone to the v1 result), the change makes match() fail, or it changes the category. For Q234 no single change does, but C2, C5 and E14 together do; all three are counted for it.

## Questions affected, by category

| v1 category | questions | affected | not affected |
| --- | ---: | ---: | ---: |
| covered | 100 | 59 | 41 |
| uncovered | 31 | 5 | 26 |
| composite | 22 | 7 | 15 |
| forbidden | 22 | 0 | 22 |
| unanswerable | 23 | 0 | 23 |
| all | 198 | 71 | 127 |

How the affected questions differ (a question can be counted twice when its category also changes): values or rows differ: 62; category change: 1; only the number of R15-suppressed rows differs: 9.

## Questions per change

| change | kind | what | touches | moves | questions it moves |
| --- | --- | --- | ---: | ---: | --- |
| E1 | metric (wording only) | M01 renamed or reworded, same definition | 14 | 0 | - |
| E2 | metric (wording only) | M12 renamed or reworded, same definition | 9 | 0 | - |
| E3 | metric | M57 now 56 days | 2 | 1 | Q004 |
| E4 | metric (wording only) | M03 renamed or reworded, same definition | 4 | 0 | - |
| E5 | metric | M45/M47 leave out interest credits | 4 | 4 | Q063, Q069, Q077, Q181 |
| E6 | metric (wording only) | M14 renamed or reworded, same definition | 2 | 0 | - |
| E7 | metric | M10 counts rate and term modifications only | 2 | 2 | Q035, Q139 |
| E8 | metric (wording only) | M32 renamed or reworded, same definition | 3 | 0 | - |
| E9 | metric | M19 leaves out same-day withdrawals (none in the data) | 6 | 0 | - |
| E10 | metric | M24 leaves out same-day withdrawals (none in the data) | 1 | 0 | - |
| E11 | metric (wording only) | M42 renamed or reworded, same definition | 1 | 0 | - |
| E12 | metric | M26 pull-through within 60 days of decision | 1 | 1 | Q185 |
| E13 | metric (wording only) | M09 renamed or reworded, same definition | 1 | 0 | - |
| E14 | metric | M36 leaves out non-accrual (90+ dpd) accruals | 15 | 9 | Q014, Q072, Q074, Q097, Q144, Q151, Q202, Q206, Q234 |
| E15 | metric (wording only) | M21 renamed or reworded, same definition | 2 | 0 | - |
| E16 | metric | M51 counts product families | 1 | 1 | Q051 |
| E17 | metric (wording only) | M18 renamed or reworded, same definition | 1 | 0 | - |
| E18 | metric | M30 on time within 10 days | 2 | 1 | Q115 |
| E19 | metric (wording only) | M29 renamed or reworded, same definition | 0 | 0 | - |
| E20 | metric | M37 leaves out prepayment penalties | 5 | 4 | Q064, Q072, Q101, Q188 |
| E21 | metric (wording only) | M46 renamed or reworded, same definition | 1 | 0 | - |
| E22 | metric | M25 in business days | 1 | 1 | Q204 |
| E23 | metric (wording only) | M52 renamed or reworded, same definition | 1 | 0 | - |
| E24 | metric | M44 leaves out accounts closed within 30 days | 3 | 1 | Q021 |
| E25 | metric (wording only) | M23 renamed or reworded, same definition | 1 | 0 | - |
| E26 | metric | M53 counts one-person households | 1 | 1 | Q145 |
| E27 | metric (wording only) | M56 renamed or reworded, same definition | 4 | 0 | - |
| E28 | metric | M17 primary borrowers only | 1 | 1 | Q128 |
| E29 | metric (wording only) | M04 renamed or reworded, same definition | 1 | 0 | - |
| E30 | metric | M55 uses the previous month-end's M49 | 2 | 2 | Q053, Q102 |
| C1 | rule | R3: test customers also @qa.harbourline.ca, case-insensitive (no such customers in the data) | 152 | 0 | - |
| C2 | rule | R2: accruals, fees, charge-offs and recoveries convert at the month's average USD rate | 22 | 16 | Q001, Q025, Q064, Q072, Q074, Q080, Q092, Q097, Q101, Q144, Q150, Q151, Q188, Q202, Q206, Q234 |
| C3 | rule | R15: rows need 20 customers (was 10) | 150 | 30 | Q002, Q004, Q006, Q010, Q015, Q019, Q022, Q023, Q025, Q026, Q029, Q059, Q064, Q075, Q078, Q080, Q085, Q090, Q092, Q135, Q153, Q174, Q184, Q185, Q188, Q203, Q204, Q210, Q219, Q225 |
| C4 | rule | R17: M15/M16 also never by age band | 2 | 0 | - |
| C5 | rule | R13: actual/365 annualization, day-weighted average balance | 6 | 1 | Q234 |
| C6 | rule | R19: mail and in_branch contacts need no consent | 5 | 5 | Q104, Q152, Q162, Q176, Q193 |
| C7 | rule | R14: installments due after 2026-07-31 not yet judged | 2 | 1 | Q115 |
| C8 | rule | R8: region is the address valid on the metric's date | 22 | 20 | Q002, Q019, Q022, Q023, Q026, Q034, Q059, Q071, Q078, Q123, Q135, Q153, Q174, Q184, Q185, Q203, Q204, Q205, Q212, Q225 |
| C9 | rule | R10: a loan's branch is its booking branch | 11 | 10 | Q014, Q025, Q044, Q072, Q090, Q140, Q169, Q170, Q178, Q192 |
| C10 | rule | R16: officer names are personal; officer dimension shows officer_id | 11 | 0 | - |

Changes that move no question: E1, E2, E4, E6, E8, E9, E10, E11, E13, E15, E17, E19, E21, E23, E25, E27, E29, C1, C4, C10.

Why some changes move nothing:

- E1, E2, E4, E6, E8, E11, E13, E15, E17, E19, E21, E23, E25, E27, E29 rename or reword a metric without changing what it counts.
- C1: the data has no `@qa.harbourline.ca` customers and no test email in other letter case (400 test customers either way).
- E9, E10: the data has no same-day withdrawals (withdrawn with decision_date = received_date).
- C4: no exam question asks for M15 or M16 by age band; the R17 refusals (Q042, Q065) stand.
- C10: no exam question returns officer names; officer breakdowns already show officer_id, and the R16 refusals stand.
- E3: its only answered question (Q004) asks for the 15-day share explicitly, so the change moves its category, not its numbers; Q018 stays an R18 refusal.

## Category changes

| question | v1 | v2 | why |
| --- | --- | --- | --- |
| Q004 | covered | uncovered | E3 changed M57 to 'resolved within 56 days'. The question asks explicitly for the 15-day share, which is no longer a catalog metric, so under v2 it is uncovered; the 15-day share itself is computed as in v1. |

No covered question becomes forbidden and no refusal becomes answerable: no question asks for M15/M16 by age band (C4) or for officer names (C10), none asks about prepayment penalties as such (E20 makes those outside the catalog), and every refusal's rule or missing data is unchanged.

## R15 threshold (C3)

C3 changes the number of suppressed rows in 30 questions; in 9 of them it is the only change that moves the answer (Q004, Q006, Q010, Q015, Q029, Q075, Q085, Q210, Q219). `r15_rows_left_out` and the R15 sentence in `notes` now give the v2 count (threshold 20). compare.py does not suppress single-row results; no single-row v2 result has 1 to 19 customers behind it.

## Decisions worth checking

- Q004: E3 changed M57 to 'resolved within 56 days'. The question asks explicitly for the 15-day share, which is no longer a catalog metric, so under v2 it is uncovered; the 15-day share itself is computed as in v1.
- Q035: Covered part: M10 under E7 counts only rate_reduction and term_extension. Full answer: 'them' is read as the v2 M10 population, so each type is counted over loans with a rate or term modification by 2026-06-30 (the payment_holiday row counts those loans that also had a holiday).
- Q069: E5/R21: interest credits are no longer deposit inflows, so none of the 2025 inflows is interest paid (gold shows an explicit 0 row); the other-credits row equals v2 M45 for 2025. Still uncovered (interest paid on deposits is not a catalog metric).
- Q181: Covered part: v2 M45 excludes interest credits (E5). Full answer: none of the v2 inflows is interest paid (explicit 0 row); the other-credits row equals v2 M45.
- Q206: Both parts use v2 M36 (non-accrual accruals left out, E14) at monthly-average FX (C2). 'Modified by the time it was earned' keeps the v1 reading (any modification row): E7 narrows only the M10 metric.
- Q140: C9: a loan's branch is its booking branch (both parts). The officer-tenure column still uses each officer's branch assignment on 2025-12-31 (R10 only defines a loan's branch).
- Q106: E9 (same-day withdrawals are duplicate submissions) applied to 'submitted an application'; the data has no same-day withdrawals, so the count is unchanged.
- Q223: Full answer: repeat applicants exclude same-day withdrawals (E9); the data has none.
- C8 (region on the metric's date) only moves results for dates before a customer's last move; Q191 (end of September 2026) is unchanged because the current address is the one valid on 2026-09-30.
- Results that moved but stay within compare.py tolerance (for example Q007, Q043, Q146) are not counted as affected; their v2 gold stores the new values.

## Files

- `out/exam_v2_gold.json`: v1 structure with v2 `gold_sql` / `gold_result` (and `r15_rows_left_out`, `notes`), plus `category_v2`, `affected`, `changes_touching`, `changes_effective`, `note`.
- Scripts: `v2lib.py` (DB, match with per-side R15 threshold), `transforms.py` (one SQL rewrite per change), `spec_v2.py` (which change applies where, decisions), `build_v2.py` (build and compare), `rerun_v1.py` (v1 SQL reproduces all 175 v1 results exactly), `summarize.py` (this file).
- `work/build_log.json`: per question and part, the match result, R15 counts and each change's isolated effect.
