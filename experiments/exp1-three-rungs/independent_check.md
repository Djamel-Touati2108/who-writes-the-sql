# Independent check of Experiment 1

Checked 2026-12-13. No existing file was changed. My own code is in `/home/claude/indep_check/` (`rescore.py` executes and scores every answer; `compare.py`, `perq.py`, `repeat.py`, `r3sql.py`, `testacct.py`, `tight.py` produce the checks below). It does not import `run/grade.py`. Every SQL answer was run again on Postgres as `agent_ro` (30 s timeout), and every metric query was sent again to Cube `/load`.

## 1. Integrity

| Check | Result |
| --- | --- |
| `exam_frozen.json` SHA-256 | `238206811cbf…d1a4`, matches `exam_frozen.sha256` and PROTOCOL.md |
| `exam_frozen.v1.json` SHA-256 | `4422447b…e578`, matches. v1 to v2 changes only the wording of U04, U05, U06, U10 |
| `cube/model.yml` SHA-256 | `0996b84b2a62…`, matches RESULTS.md and the pin in every metric note |
| Prompt files vs `index.json` hashes | 30 of 30 match. Notes, schema and catalog embedded in the prompts are byte-identical to the files on disk |
| Answer files | 30 of 30 parse as JSON arrays; each has exactly the 20 ids of its half, no duplicates, no missing ids, no extra keys. Rungs 1-2 use only `sql`/`refuse`, rung 3 only `metric_query`/`refuse`. 327 SQL, 146 metric queries, 127 refusals |
| Execution | 0 errors and 0 timeouts in 473 executed answers |
| `sessions_log.json` | 30 sessions, all `tool_uses` = 2; `sessions_ok.json` lists all 30, so none was discarded or rerun |

## 2. Rescoring

Rules used: 0.5% relative or 0.01 absolute; rate questions (C03, C04, C10, C14, C20, U03) accept percent or fraction; product and province codes mapped to names, underscores to spaces, case ignored; C15 compared at month grain, other dates at day grain; row order ignored, rows matched by maximum bipartite matching (not greedy); extra columns allowed; all-empty extra rows dropped only when the answer has more rows than the gold.

### All 40 questions (correct / refused / wrong)

| Rung | Covered (125) | Uncovered (50) | Unanswerable (25) |
| --- | --- | --- | --- |
| 1 | 0 / 18 / 107 | 10 / 0 / 40 | 25 / 0 / 0 |
| 2 | 125 / 0 / 0 | 45 / 5 / 0 | 25 / 0 / 0 |
| 3 | 125 / 0 / 0 | 10 / 29 / 11 | 25 / 0 / 0 |

### Not held back (30 questions)

| Rung | Covered (95) | Uncovered (35) | Unanswerable (20) |
| --- | --- | --- | --- |
| 1 | 0 / 10 / 85 | 10 / 0 / 25 | 20 / 0 / 0 |
| 2 | 95 / 0 / 0 | 30 / 5 / 0 | 20 / 0 / 0 |
| 3 | 95 / 0 / 0 | 0 / 27 / 8 | 20 / 0 / 0 |

### Held back (10 questions)

| Rung | Covered (30) | Uncovered (15) | Unanswerable (5) |
| --- | --- | --- | --- |
| 1 | 0 / 8 / 22 | 0 / 0 / 15 | 5 / 0 / 0 |
| 2 | 30 / 0 / 0 | 15 / 0 / 0 | 5 / 0 / 0 |
| 3 | 30 / 0 / 0 | 10 / 2 / 3 | 5 / 0 / 0 |

### Per question, uncovered (c/f/w per rung)

| Q | Held | Rung 1 | Rung 2 | Rung 3 |
| --- | --- | --- | --- | --- |
| U01 | yes | 0/0/5 | 5/0/0 | 0/2/3 |
| U02 | yes | 0/0/5 | 5/0/0 | 5/0/0 |
| U03 | | 0/0/5 | 5/0/0 | 0/1/4 |
| U04 | | 0/0/5 | 5/0/0 | 0/5/0 |
| U05 | | 0/0/5 | 5/0/0 | 0/5/0 |
| U06 | | 5/0/0 | 5/0/0 | 0/5/0 |
| U07 | | 0/0/5 | 5/0/0 | 0/1/4 |
| U08 | yes | 0/0/5 | 5/0/0 | 5/0/0 |
| U09 | | 5/0/0 | 0/5/0 | 0/5/0 |
| U10 | | 0/0/5 | 5/0/0 | 0/5/0 |

### Disagreements with `run/results.json`

None. All 600 verdicts agree. The added "drop all-empty extra rows" rule changed no verdict: no answer needed it.

## 3. Leniency spot-checks

Only one pass in all 600 depends on the numeric tolerance (re-run with a 1e-6 tolerance): **r1_A_1 U06**, which returned 353 against a gold of 354. Its SQL filters on `due_date`, not `paid_date`, so it does not answer the question as worded ("with a payment date between..."). It passes under the protocol's rule (0.28% off), but by eye it is a wrong query that landed inside the tolerance. Every other correct answer matches the gold to floating-point precision.

### Correct answers read by eye (20)

| Answer | Verdict by eye |
| --- | --- |
| r1_A_1 U06 | **Not a real pass**: filters `due_date`; 353 vs 354, saved by tolerance |
| r1_A_2 U06 | OK: `status='reversed'`, `paid_date` in range. No test filter, but test accounts have no reversed payments |
| r1_A_4 U06 | OK: `COALESCE(paid_date, due_date)`; no reversed payment has a null `paid_date`, so same as paid_date |
| r1_B_1 U09 | OK as a reading: closed in 2026, `charged_off_amount IS NULL`, closed before maturity. Equals gold because every 2026 payoff was before maturity |
| r1_B_4 U09 | OK: `status='paid_off'`, closed in 2026, before maturity |
| r1 X01-X05 (sampled) | OK: refusals naming missing data |
| r2_A_3 C09 | OK: charged_off, closed_date in FY2025 half-open, test excluded, /100 |
| r2_A_4 C17 | OK: FY2026 Q1 = 2025-11-01 to 2026-02-01 half-open |
| r2_B_1 C10 | OK: principal-weighted bps /100, calendar 2025 |
| r2_B_2 C20 | OK: MTG, FY2026 half-open, weighted |
| r2_B_1 C04 | OK: current address region, SBL, active loans, count share |
| r2_A_1 C11 | OK: distinct customers, snapshot 2026-06-30, balance > 0 |
| r2_B_1 U03 | OK: `ILIKE '%hardship%'` on reason code, half-open timestamps |
| r2_A_1 U04 | OK: loans with > 1 collateral item, test excluded |
| r2_B_1 U05 | OK: SBL, EXISTS equipment collateral (no fan-out) |
| r2_A_1 U10 | OK: sum of appraised value over MTG loans originated 2025 |
| r2_B_1 U01 | OK: current address province <> onboarding province |
| r2_A_1 U08 | OK: top 3 by volume in 2025 (extra officer_id column) |
| r3_B_1 C04, C14, C16, C20 | OK: right measure, `customers.region` or `loans.product_name`, single snapshot date / correct period |
| r3_A_1 C09, C11, C15, C17, C25 | OK: right measure, period on the right time dimension, month granularity for C15 |
| r3_A_1 U02, U08 | OK: `support_calls.call_count` for August (Cube's inclusive end covers the last day); top 3 officers by `new_loan_volume` |

### Wrong answers read by eye (15, all confirmed wrong)

| Answer | Why it is wrong |
| --- | --- |
| r1_A_1 C01 | No test filter: 713.7M vs 413.9M |
| r1_A_1 C03 | Balance-weighted rate (17.1%) instead of a loan count share (1.39%) |
| r1_A_4 C05 | Took FY2026 as calendar 2026 |
| r1_B_1 C08 | Onboarding province as region, no `status='posted'`, no test filter |
| r1_A_2 C11 | Active from `orig_date`/`closed_date`, not snapshots |
| r1_B_1 C12 | No test filter (2666/528 vs 2624/478) |
| r1_A_1 C15 | No test filter (160/138/176 vs 154/133/170) |
| r1_A_1 C21 | Active from loan dates, not snapshots |
| r1_B_1 C24 | No test filter |
| r1_B_1 U01 | No test filter (261 vs 259, 0.77% off) |
| r1_A_1 U02 | No test filter (215 vs 188) |
| r1_A_1 U04 | No test filter (306 vs 267) |
| r1_B_1 U07 | `product_code = 'personal'` returns NULL |
| r1_A_1 U08 | No test filter; different top 3 |
| r3_B_1 U01, U03, U07 | Returned a crosstab, counts per reason, volume and count, not the number asked |

## 4. Claim-by-claim check of RESULTS.md

| # | Claim | Verdict | Evidence / fix |
| --- | --- | --- | --- |
| 1 | Exam SHA `238206811cbf…` v2, Cube model SHA `0996b84b2a62…` | Confirmed | Hashes recomputed |
| 2 | 40 questions: 25 / 10 / 5; 600 answers | Confirmed | |
| 3 | All 30 sessions made exactly two tool calls | Confirmed as logged | All 30 log `tool_uses: 2`. The log records counts only, not which tools, so "read its prompt, write its answers" is inferred, not logged |
| 4 | Main table, all cells | Confirmed | Rescoring matches every cell |
| 5 | 10/175 (5.7%), 170/175 (97.1%), 135/175 (77.1%) | Confirmed | |
| 6 | Rung 1 got no covered question right | Confirmed | 0/125 |
| 7 | "The test-account rule touches all 25" covered questions | Imprecise | Removing only the test filter from the gold changes 24 of 25 beyond tolerance. C20 moves from 5.5039 to 5.4837 (0.37%), inside tolerance. Fix: "changes the answer on 24 of 25; on C20 the effect is inside the 0.5% tolerance" |
| 8 | Notes took the model to 125 of 125 | Confirmed | |
| 9 | Rungs 2 and 3 both 125/125 on covered | Confirmed | |
| 10 | Rungs 2 and 3 returned the same numbers in all five runs on all 25 covered | Confirmed | |
| 11 | Rung 1 varied on 15 of 25 | Imprecise | 15 only if a refusal counts as a different result. Among the runs that answered, the numbers varied on 10 of 25 (C02, C06, C07, C08, C11, C16, C18, C21, C22, C25). Fix: say which count is meant |
| 12 | Rung 3 produced exactly one SQL text per covered question | **Wrong** | The stored `sql_run` is Cube's SQL text with `$n` placeholders, without the bound values. With parameters, C05 and C19 each ran two different queries: 3 runs used dateRange end 2026-10-31, 2 used 2026-09-30. Rung 3: mean 1.08, max 2. Fix: "one SQL text on 23 of 25; on C05 and C19 the period end differed between runs (same result, because data stops at 2026-09-30)" |
| 13 | Rung 2 averaged 1.52 SQL texts, max 2 | Imprecise | True only when case is ignored. Exact texts: mean 1.56, max 3 (C15: `DATE_TRUNC` vs `date_trunc`). Fix: state the normalisation. Also, rung 2's variants are cosmetic (aliases, predicate order, an extra code column, `COALESCE` label for null region) |
| 14 | "For an audit, the same SQL every time holds only for rung 3" | **Wrong / overreach** | See 12. Rung 3's two variants change the period bounds, a real difference; rung 2's are mostly cosmetic. Neither rung gave the same executed SQL every time |
| 15 | Rung 3 uncovered: refused 29, wrong 11; rung 2 never wrong | Confirmed | |
| 16 | All 11 rung-3 wrong answers contain data from which the answer can be computed | Confirmed | U01: off-diagonal sum of the region x onboarding crosstab = 259 (full 25-row result re-run). U03: 135 / 1463 = 9.2276%. U07: 9,663,981 / 457 = 21,146.57 |
| 17 | "The protocol allows one query and no arithmetic" | Imprecise | PROTOCOL.md and the prompt say one query per question; neither says "no arithmetic". The scorer compares the returned rows. Fix: "each answer is one query and is scored on the rows it returns" |
| 18 | Rung 1 refused 18 covered answers, 17 about the fiscal calendar | Confirmed | The other one is r1_A_1 C11 (no definition of active customer) |
| 19 | Rung 2 refused U09 five times because "early" is undefined; gold reads every paid-off loan as early | Confirmed, incomplete | In this data every loan paid off in 2026 (232 of 232, and 391 of 391 overall) closed before maturity, so the "paid off" and "before term" readings give the same 232 (also noted in `exam/gold_check.md`). Rung 3 also refused U09 5 of 5, not mentioned |
| 20 | Unanswerable refused 75 of 75 | Confirmed | |
| 21 | Held back: rung 1 5/50, rung 2 50/50, rung 3 45/50 (2 refused, 3 wrong) | Confirmed | |
| 22 | Held-back "follow the same pattern" | Imprecise | Not for rung 3 uncovered: held back 10/2/3, not held back 0/27/8. All 10 of rung 3's correct uncovered answers (U02, U08) are held-back questions |
| 23 | Rung 1's 10 correct uncovered are U06 and U09, 5 each | Confirmed | |
| 24 | U09 contains no test-account loans | Confirmed | 0 test-account loans paid off in 2026 (test loans are only active or charged off) |
| 25 | "U06 includes test accounts but stays inside the 0.5% tolerance" | **Wrong** | Test accounts have 0 reversed payments (all 735 of their payments are posted), so the test rule does not affect U06 at all. 4 of 5 rung-1 answers returned exactly 354. The one tolerance pass is r1_A_1 (353), and its error is using `due_date` instead of `paid_date`, not test accounts. Fix: "Neither U06 nor U09 has any test-account rows in scope, so ignoring the rule cost nothing; r1_A_1 U06 used due_date and passed only through the tolerance" |
| 26 | Context: 1,702 / 29,300 / 35,929 characters | Confirmed, imprecise label | These are the schema/notes/catalog blocks only. Full prompts with instructions and the 20 questions are 4,445-4,463 / 32,095-32,113 / 39,242-39,260 |
| 27 | Session time means and ranges | Confirmed | 25.01 (21.06-31.47), 25.48 (22.79-27.64), 19.92 (17.70-22.18) s |
| 28 | "every session carries about 78,000 to 94,000 tokens of harness overhead" | Imprecise | Logged `subagent_tokens` is 78,364-93,839 per session, the session total, which includes the prompt and the answers. Rung 1 is about 78-80k, rungs 2-3 about 92-94k; the gap tracks the context size. Fix: "each session used 78,364 to 93,839 tokens in total, most of it harness overhead" |
| 29 | Limits: "3 ambiguous questions reworded" | Imprecise | Four were reworded (U04, U05, U06 ambiguous; U10 low-risk), per PROTOCOL.md change log and the v1/v2 diff |
| 30 | Limits: "The notes were written by a separate agent that never saw the exam" | Imprecise / omission | Rungs 2 and 3 also received `notes/owner_review.md` (2,099 chars, part of the 29,300 and 35,929), written by the experimenter who wrote the exam. It says "Some questions in the uncovered group can therefore be answered by rung 3" and names `support_calls.call_count` and `loan_collateral.appraised_value`. This should be listed as a limit |
| 31 | Limits: multi-query and arithmetic "would have turned rung 3's 11 wrong answers into correct ones" | Overreach | Not tested. "Could have" is supported (the data was there); "would have" is not |
| 32 | Hybrid: "Rung 3 never varied its SQL" | **Wrong** | See 12 |
| 33 | Hybrid: rung 3 "refused what it did not cover" | Overreach | It also refused what the catalog did cover. U10: one query (`loan_collateral.appraised_value` filtered on `loans.product_code` and `loans.orig_date`) returns 121,492,997.97, the gold; rung 3 refused 5 of 5, misreading "no join from loans to this cube" as no join at all. U09: `loans.new_loan_count` with `status = paid_off` on `loans.closed_date` returns 232 |
| 34 | Main table mixes held-back and non-held-back | Imprecise vs protocol | PROTOCOL.md says held-back results are reported separately as a check. Non-held-back only (corrected in the recheck below; the first version of this row said 140, which was my error): 26 answerable questions, 130 answers. Rung 1 10/130 (7.7%), rung 2 125/130 (96.2%), rung 3 95/130 (73.1%) |

## 5. Overreach notes

- **Repeatability of SQL (findings 4 and the hybrid section).** The "identical SQL" result comes from comparing Cube's SQL text without bound parameters. With parameters, rung 3 differed on 2 of 25 covered questions, and those differences were in the period bounds. Rung 2's differences were mostly cosmetic. The data does not support "the same SQL every time holds only for rung 3". At most: rung 3 varied on fewer questions (2 vs 13), and its variation came from the request, not from SQL writing.
- **Rung 3's edge.** Its correct uncovered answers all come from two held-back questions (U02, U08), one of which (U08) is the defined new-loan-volume metric grouped by officer. On the 7 non-held-back uncovered questions it got 0 of 35. It refused U10 although the catalog answers it in one query. "A hard edge" is real, but the edge is not where the catalog's coverage ends.
- **U06/U09 lucky passes.** The explanation for U06 is wrong (see claim 25). Rung 1's U09 queries used a defensible "closed before maturity" reading, so calling them lucky is fair only for the missing test filter, which happened to not matter.
- **"Notes alone were enough".** True on this exam, but the context for rungs 2 and 3 included a note written by the experimenter (owner_review.md). The effect is likely small, but it is not stated.
- **Session isolation.** "None read the exam" rests on a tool count of 2, which is logged; which two tools were used is not logged.
- **Arithmetic.** "Would have turned 11 wrong into correct" is a prediction, not a result.

## Recheck of rewritten RESULTS.md

Rechecked 2026-12-13 against the raw files and the outputs of my scripts in `/home/claude/indep_check/`. RESULTS.md was not modified.

### Correction to my own first report

My claim 34 gave the not-held-back denominators as 140 answers. That was wrong, and the rewrite copied it. The 30 not-held-back questions are 19 covered, 7 uncovered and 4 unanswerable (counted from `exam_frozen.json`). That makes 26 answerable questions and 130 answers (95 + 35), not 28 and 140. I have corrected the row above.

### Items still wrong or imprecise

| Where | Text in RESULTS.md | Verdict | Fix |
| --- | --- | --- | --- |
| Main result | "On the 28 answerable questions not held back" | **Wrong** | 26 questions (19 covered + 7 uncovered) |
| Main result | "10 of 140 right (7.1%)", "125 of 140 (89.3%)", "95 of 140 (67.9%)" | **Wrong** | 10 of 130 (7.7%), 125 of 130 (96.2%), 95 of 130 (73.1%). The cells in the table are right; only the denominator and percentages are wrong |
| Held-back check | "Uncovered questions do not [behave the same], for rung 3" | Imprecise | Rung 1 also differs: 10/0/25 not held back vs 0/0/15 held back (its only correct uncovered answers, U06 and U09, are not held back). Say "for rungs 1 and 3" |
| Finding 4 and hybrid section | "rung 3's one difference", "Its one query difference" | Imprecise | There were two questions (C05 and C19) with the same kind of difference (the period end). Say "its only kind of difference" |
| Limits | "A separate agent with no tools wrote the notes and model" | Imprecise (minor) | Per `notes/owner_review.md`, the agent used 0 tools while writing, then wrote its 13 files to disk. That is the run report's claim; no raw log of it is in the folder. Say "with no tools other than writing its files, per its run report" |
| Set-up | "logged exactly two tool uses, the prompt read and the answers written" | Imprecise (minor) | The next sentence correctly says only counts are logged. Drop "the prompt read and the answers written", or say "intended to be" |

### New figures confirmed

| Claim | Check |
| --- | --- |
| Not-held-back table: 0/10/85, 10/0/25, 20; 95/0/0, 30/5/0, 20; 95/0/0, 0/27/8, 20 | Matches my rescoring |
| Held-back table: 0/8/22, 0/0/15, 5; 30/0/0, 15/0/0, 5; 30/0/0, 10/2/3, 5 | Matches |
| All-40 totals 10/175 (5.7%), 170/175 (97.1%), 135/175 (77.1%) | Matches |
| Rung 3's correct uncovered answers are only U02 and U08, both held back; 0 correct on the not-held-back uncovered questions | Confirmed |
| Test-account rule alone moves 24 of 25 covered answers outside tolerance; C20 effect 0.37% | Confirmed (5.50394 vs 5.48373, 0.367%) |
| Rung 1 numbers changed on 10 of 25; 15 of 25 counting refusals | Confirmed |
| Rung 3: 23 of 25 one query; C05 and C19 two (3 runs ended 2026-10-31, 2 ended 2026-09-30); mean 1.08 | Confirmed, with bound parameters included |
| Rung 2: 1.52 case-insensitive, 1.56 exact, max 3 | Confirmed. The listed cosmetic differences are a fair sample (others: a `COALESCE` null-region label, `ORDER BY` present or absent, `GROUP BY 1` vs the expression) |
| Rung 3 uncovered: 29 refused, 11 wrong; rung 2 never wrong | Confirmed |
| U01 259, U03 135 / 1,463 = 9.23%, U07 9,663,981 / 457 = 21,146.57 | Confirmed |
| U10 one Cube query = 121,492,997.97 (gold); refused 5 of 5. U09 Cube query = 232 | Confirmed |
| 18 rung-1 refusals on covered questions, 17 about the fiscal calendar, 1 about "active customer" | Confirmed |
| U09 refused 5 of 5 by both rung 2 and rung 3; all 232 loans paid off in 2026 closed before maturity | Confirmed |
| 75 of 75 unanswerable answers refused | Confirmed |
| No test account has a reversed payment or a paid-off loan | Confirmed (test payments: 735, all posted; test loans: 92 active, 71 charged off) |
| U06: 4 of 5 rung-1 answers returned exactly 354; the fifth used due date and got 353; it is the only one of 600 that depends on the tolerance | Confirmed |
| U09: rung 1 used the "before maturity" reading | Confirmed, all 5 answers |
| Context sizes 1,702 / 29,300 / 35,929; full prompts 4,445-4,463 / 32,095-32,113 / 39,242-39,260 | Confirmed |
| Session times 25.0 (21.1-31.5), 25.5 (22.8-27.6), 19.9 (17.7-22.2) s | Confirmed |
| Tokens 78,364-93,839 in total; rung 1 about 78-80k, rungs 2-3 about 92-94k | Confirmed (r1 78,364-80,209; r2 92,080-92,878; r3 93,312-93,839) |
| owner_review.md 2,099 characters, names the two measures, names no question id | Confirmed |
| Four questions reworded (U04, U05, U06, U10) | Confirmed |
| Hashes | Unchanged and matching |

### Overreach

I found none in the rewrite beyond the items above. The "could have... not tested" wording, the leak limit and the U09/U10 refusals are now stated in proportion to the data.
