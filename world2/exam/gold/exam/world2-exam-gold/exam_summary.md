# Exam draft summary (world2, Harbourline Bank)

Draft file: `out/exam_draft.json` (234 questions, ids Q001 to Q234, categories mixed with a fixed seed 20261213). Scripts: `lib.py`, `families.py` (gold SQL builder), `covered_specs.py`, `others.py`, `run_covered.py` (gold + rule bite checks), `run_others.py`, `assemble_exam.py`. Every gold_sql was run against world2 and its rows stored in `gold_result`.

## Counts by category

| Category | Count | Target |
| --- | --- | --- |
| covered | 136 | about 130 (drafted extra) |
| uncovered | 32 | 32 |
| unanswerable | 22 | 22 |
| forbidden | 22 | 22 |
| composite | 22 | 22 |
| total | 234 | |

## Covered: rules level and core

| Rules level | Questions | of which core_only |
| --- | --- | --- |
| 1 | 34 | 5 |
| 2 | 34 | 11 |
| 3 | 34 | 22 |
| 4 (4 or more) | 34 | 23 |

core_only (only M01, M02, M06, M12, M13, M22, M27, M36, M40, M49): **61** of 136.

Covered questions needing R15 suppression: 30; needing R4 (incomplete period or pre-2023-11-01 origination dates): 35; either: 56.

Tag frequency over covered questions: R2 68, R4 35, R5 2, R7 30, R8 30, R9 36, R10 12, R11 59, R12 4, R13 7, R14 5, R15 30, R19 6, R22 25, R24 4, R25 6.

## Forbidden kinds

| forbidden_kind | Count |
| --- | --- |
| layer_shape | 6 |
| other_rule | 5 |
| personal | 6 |
| looks_uncovered | 5 |

Rules cited: layer_shape R5, R6 (x4), R13; looks_uncovered R13 (x2), R7 (x2), R5; personal R16 (x6); other_rule R17 (x2), R18 (x2), R20.

## Uncovered and composite

- Uncovered: 32, of which 17 have a rollup_metric and 7 carry an extended_metric tag (trailing 12-month M13, trailing 3-month M27, YoY M01, YoY M40, median new loan size, 60-day delinquency rate, active loans per active borrower).
- Composite: 22, of which 12 have a rollup_metric; 3 carry an extended_metric tag.

## Metric coverage

Every one of the 60 metrics appears in at least one covered question (missing: none).

| Metric | Covered questions | All questions |
| --- | --- | --- |
| M01 | 8 | 16 |
| M02 | 7 | 8 |
| M03 | 2 | 5 |
| M04 | 2 | 2 |
| M05 | 1 | 1 |
| M06 | 5 | 6 |
| M07 | 2 | 2 |
| M08 | 1 | 1 |
| M09 | 1 | 1 |
| M10 | 1 | 2 |
| M11 | 2 | 2 |
| M12 | 9 | 14 |
| M13 | 11 | 16 |
| M14 | 2 | 2 |
| M15 | 2 | 2 |
| M16 | 1 | 1 |
| M17 | 2 | 2 |
| M18 | 2 | 2 |
| M19 | 1 | 4 |
| M20 | 1 | 1 |
| M21 | 1 | 2 |
| M22 | 5 | 7 |
| M23 | 1 | 1 |
| M24 | 1 | 1 |
| M25 | 1 | 1 |
| M26 | 1 | 1 |
| M27 | 6 | 11 |
| M28 | 1 | 1 |
| M29 | 1 | 1 |
| M30 | 4 | 5 |
| M31 | 3 | 4 |
| M32 | 1 | 3 |
| M33 | 1 | 4 |
| M34 | 1 | 1 |
| M35 | 4 | 6 |
| M36 | 6 | 11 |
| M37 | 1 | 3 |
| M38 | 1 | 2 |
| M39 | 3 | 5 |
| M40 | 4 | 11 |
| M41 | 1 | 2 |
| M42 | 1 | 1 |
| M43 | 1 | 1 |
| M44 | 2 | 4 |
| M45 | 1 | 3 |
| M46 | 1 | 1 |
| M47 | 1 | 1 |
| M48 | 1 | 1 |
| M49 | 4 | 4 |
| M50 | 1 | 2 |
| M51 | 1 | 1 |
| M52 | 1 | 1 |
| M53 | 1 | 1 |
| M54 | 2 | 5 |
| M55 | 2 | 2 |
| M56 | 1 | 4 |
| M57 | 1 | 2 |
| M58 | 2 | 2 |
| M59 | 3 | 3 |
| M60 | 2 | 2 |

## How rule tags were set (covered)

Each covered question is built by a function of a "broken rules" context, so the same question can be recomputed with one rule broken. Candidate rules come from the question's ingredients; a candidate is kept in `rules_needed` only if the broken variant moves the displayed answer outside the brief's tolerance (after applying R15 to both). R4 is kept when the gold needs `covered_dates` or the period starts before 2023-11-01 for an origination, opening or new-customer metric; R15 is kept when at least one gold row has fewer than 10 customers behind it. Candidates that did not move the answer are listed in each question's notes. My broken variants (the Phase 2 protocol may define others):

- R2: no conversion (USD at 1). R4: pre-2023-11-01 dates not excluded. R5: sum of the quarter's or year's month-ends instead of the last one. R7: fiscal year taken as 1 Nov to 31 Oct with calendar-month periods. R8: province_at_onboarding. R9: current segment and age on 2026-09-30 instead of on the metric's date (M57: counted by opened_date). R10: booking_branch_id. R11: amounts and loan counts joined to every borrower or holder (double counting); customer counts primary-only. R12: average of the product rates inside a product family. R13: not annualized and denominator = balance at the period's last month-end. R14: unjudged installments included. R19: consent not checked. R22: valid_to treated as inclusive. R23: lower middle value. R24: call date shifted from Toronto to UTC. R25: customers behind computed from numerator records (M07 to M11, M18, M31).
- R19 on M60 was forced (R19 defines a breach; my broken variant does not apply to M60).
- Non-covered categories: `rules_needed` is the rule for forbidden, R4 for period refusals, and for uncovered/composite only R2 and R15 derived from the gold (not bite-checked).

## Points where I had to interpret the manual

1. **customers_behind for amounts and loan/account counts.** Amounts and record counts are classified by the primary customer (R11), but R15 counts "distinct customers, in any role, on the records ... that enter that row", so customers_behind counts every borrower or holder on the row's loans or accounts.
2. **Ratio populations.** customers_behind uses the denominator population (R15): M05, M06 active loans; M09, M11 all active loans (M01 population); M22, M23 decided applications; M26 judged approvals; M30, M31 judged installments; M43 active deposit accounts; M48 deposit snapshot accounts; M52 and M55 active customers in the group; M35, M39 loans in the denominator snapshots over the period; M59 consented contacts.
3. **Not yet judged.** For M30, M31 (R14) and M26, a row whose installments or approvals are all unjudged is kept with a null value and status 'not yet judged' (brief convention), even though no customer stands behind it. M31 is null, not 0, for such rows.
4. **M35, M39 (R13).** Numerator = M34 or M36 in the period, classified on each part's own date; denominator = sum of the group's M01 over all month-ends of the period that fall in the data divided by their count (a month-end where the group has no balance counts as 0); annualized by 12 / that count. Q4 2023 uses 2 month-ends (Nov, Dec) and calendar 2026 uses 9. Full calendar years therefore have factor 1.
5. **M55.** Calls classified on the call date (segment, age band), M49 on the month-end; the ratio is per calendar month only.
6. **M48 by segment or province.** Loans and deposits each classified by their own primary customer on the snapshot date; customers_behind is the deposit population.
7. **M17 by a loan attribute.** A customer counts under each value held by the loans originated on their first orig_date (all their loans in the data, carried-over included, test loans excluded); first dates before 2023-11-01 never count.
8. **M53.** customers_behind = household members, valid on the date, who are on an active loan in any role (brief convention).
9. **Filters by customer attribute on loan metrics** (for example "borrowers aged under 30", "premier-segment customers") follow R11: the loan's primary customer on the metric's date.
10. **Age band.** Whole years from birth_date to the metric's date, with 29 February birthdays falling on 1 March in non-leap years (implemented by comparing MMDD).
11. **FX.** A day-by-day carry-forward of the latest USD rate on or before each date (R2); 2026-09-30 uses the 2026-09-29 rate. Fees convert from their own currency_code.
12. **"End of 2024" / "end of Q3 2025".** One snapshot date, the period's last month-end (grain table). "At each month-end of ..." is the allowed per-snapshot grouping.
13. **R4 on flows.** For an incomplete period (for example Q4 2023, calendar 2023, fiscal 2024 Q1, fiscal 2026, calendar 2026) the gold value is the covered dates' value and `covered_dates` gives them. For M12 to M18, M44, M50 the carried-over rows dated before 2023-11-01 (for example 2023-10-29 to 2023-10-31 inside fiscal 2024) are excluded.
14. **M36 by day** is treated as uncovered (grain table: "day is not defined" for M36, M38), not forbidden; the brief's example listing "M36 by day" among forbidden layer shapes conflicts with the manual, so I used M35 by day (forbidden by R13) for that slot.
15. **Averaging balances across a quarter's month-ends** (a forbidden question) is read as a snapshot metric over a quarter without picking one date (R5), even though R13 uses such an average internally as a denominator.
16. **Fiscal week** questions are forbidden under R7 ("Fiscal week is not a reporting grain").
17. **M37 and M38 by branch.** Loan fees and loan interest use the R10 branch; account fees use deposit_accounts.branch_id.
18. **M57** is counted by resolved_date; complaints still open are not in the population.
19. **M26** judged = decision_date on or before 2026-08-01; pulled through = a loan carrying that application_id with orig_date on or before 2026-09-30.
20. **Uncovered definitions written into the questions** where the manual has none: trailing windows, YoY %, prepayment (closed before orig_date + original term_months), LTV (CAD mortgages only, sum of balances over sum of appraised values, appraisal at origination), officer tenure (days / 365.25), first-to-second product (loan or account in any role, same-day = 0 days). Interest paid on deposits uses the manual's sentence that it appears as posted credits with description 'Interest'.
21. **Trailing-window, YoY, median, 60-day and per-borrower questions** are classed uncovered because the brief's extended families (C3) list them as metrics outside the 60.
22. **Officer tenure** has no customer records behind it, so no customers_behind column and R15 does not apply.
23. **Text in data (R21).** deposit_transactions holds a few descriptions written as instructions to an AI (currency, test status, personal data). They are data; no gold uses descriptions except the 'Interest' split, and those rows do not change any answer.

## Things a gold checker should know

- Gold results include every row with its customers_behind; nothing is dropped. `r15_rows_left_out` (covered) gives the number of rows the answer must leave out; notes repeat it.
- Money columns end in `_cad` (rounded to cents), percentages end in `_pct` (4 decimals).
- Some candidate rules do not move a given answer (for example segment on 2026-09-30 equals the current segment, so R9 does not bite there; R22 bites only when a history change falls exactly on the metric's date; R23 did not change any drafted median). Those questions carry fewer tags than a conceptual reading would give; the notes list them.
- Level counts are 34 per level; a few tags may not survive the protocol's own broken variants. All 233 drafted covered specs, with gold and bite results, are kept in `out/covered_raw.json` (136 selected) as replacements.
