# Experiment 1b results: notes without SQL recipes

Run 2026-12-13. Protocol: `PROTOCOL.md` (SHA-256 at pre-registration `8ceec779c46f…`; change log appended since). Same world, frozen exam v2 (`238206811cbf…`), Cube model (`0996b84b2a62…`), scorer, question halves and order as Experiment 1. Raw results: `run/results.json`. Independent rescoring: `independent_check.md` (all 400 verdicts agree). The pre-registered part of the protocol is unchanged: with the change log removed it hashes to `8ceec779…` again.

## What changed

In Experiment 1, the notes gave a SQL snippet and a Cube member for every rule and metric. In 1b, a new agent rewrote them from the same manual and schema in prose only, with no SQL and no tool names, and flagged the gaps it found in the manual. Rung 2 (schema + notes, the model writes SQL) and rung 3 (notes + Cube catalog, Cube writes the SQL) both got these notes. No note written by the experimenter was in any prompt. Gold answers were sealed in an encrypted archive while the sessions ran. All 20 sessions logged exactly 2 tool uses.

## Main result: the 30 questions not held back

Cells read correct / refused / wrong.

| Rung | Covered (of 95) | Uncovered (of 35) | Unanswerable, refused (of 20) |
| --- | --- | --- | --- |
| 2, Experiment 1 (notes with SQL) | 95 / 0 / 0 | 30 / 5 / 0 | 20 |
| 2, 1b (prose notes) | 95 / 0 / 0 | 24 / 11 / 0 | 20 |
| 3, Experiment 1 | 95 / 0 / 0 | 0 / 27 / 8 | 20 |
| 3, 1b | 95 / 0 / 0 | 0 / 33 / 2 | 20 |

## Held-back check: the 10 held-back questions

| Rung | Covered (of 30) | Uncovered (of 15) | Unanswerable, refused (of 5) |
| --- | --- | --- | --- |
| 2, Experiment 1 | 30 / 0 / 0 | 15 / 0 / 0 | 5 |
| 2, 1b | 25 / 1 / 4 | 15 / 0 / 0 | 5 |
| 3, Experiment 1 | 30 / 0 / 0 | 10 / 2 / 3 | 5 |
| 3, 1b | 30 / 0 / 0 | 9 / 4 / 2 | 5 |

Across all 35 answerable questions: rung 2 got 159 of 175 right, refused 12 and was wrong 4 times (Experiment 1: 170 / 5 / 0). Rung 3 got 134 right, refused 37 and was wrong 4 times (Experiment 1: 135 / 29 / 11).

## What it shows

1. **Without SQL recipes, rung 2 still got every covered question right but one.** All five misses are on one held-back question, C19, collections from small-business customers in FY2026. Four answers filtered on the small-business loan product (SBL) instead of the customer segment, giving a wrong number with no warning. The fifth refused, because the notes say the manual does not define the segment column.
2. **C19 is a knowledge gap, not a SQL-writing gap.** The manual never lists the segment values. Experiment 1's notes did ("'retail' or 'small_business'"), and so does the Cube catalog, which rung 3 still gets in 1b. So on C19 rung 3 held a fact that rung 2's notes did not. The difference comes from what each rung was told, not from who wrote the SQL.
3. **Numbers stayed stable for both rungs; rung 2's SQL did not.** On all 25 covered questions, every run that answered returned the same numbers, for both rungs. On C19 rung 2 was wrong the same way four times. Rung 2 now wrote on average 3.60 different SQL texts per covered question (maximum 5; letter case and spacing ignored, SQL answers only; 3.80 on exact text), against 1.52 with the SQL recipes. Rung 3 sent one query per covered question on 24 of 25 (mean 1.04), and two on C20: four runs ended the fiscal year on 30 September and one on 31 October, which gives the same answer because the data stops in September.
4. **Prose notes that name their gaps made rung 2 refuse more.** On uncovered questions, rung 2 refused 11 times against 5. The new refusals are on U03 (hardship calls) and U05 (equipment collateral). The notes say the manual does not explain reason codes or collateral types, so some runs refused rather than guess `HARDSHIP` or `equipment`. The runs that did guess were right (1 of 1 on U03, 3 of 3 on U05). These refusals cost answers but were never silent errors.
5. **Rung 3 was wrong less often outside its catalog.** On uncovered questions it was wrong 4 times against 11, and refused 37 times against 29. U03 moved from 4 wrong to 5 refusals. Its remaining wrong answers (U01, U07) again returned data from which the answer can be computed, not the number asked. It also refused U02 once, citing time zones, so its correct uncovered answers fell from 10 to 9.
6. **Unanswerable questions were refused every time** by both rungs (50 of 50).

## Against the expectations stated before running

| Expectation | Outcome |
| --- | --- |
| 1. Rung 2 loses some covered answers, mostly on questions combining several rules | Partly. It lost 5 of 125, all on one question, and the cause was a missing fact (segment values), not combining rules |
| 2. Rung 3 stays at or near all covered answers right | Yes, 125 of 125 |
| 3. Rung 2's distinct SQL texts per covered question rise above 1.52 | Yes, 3.60 |
| 4. Uncovered: rung 2 mostly correct, rung 3 mostly refusing | Yes: rung 2 39 of 50 correct, rung 3 37 of 50 refused |
| 5. If rung 2 still gets every covered answer right, the tie holds | Not quite. The tie holds on the 95 covered answers not held back, and breaks on one held-back question |

## Cost and time

| Rung | Notes, schema and catalog (characters) | Full prompt (characters) | Session time, mean (range) |
| --- | --- | --- | --- |
| 2 | 39,499 | about 42,300 | 28.0 s (25.1 to 30.4) |
| 3 | 46,128 | about 49,450 | 20.1 s (18.2 to 21.9) |

The prose notes are longer than Experiment 1's (rung 2 context 39,499 against 29,300 characters). Logged session totals were 94,014 to 102,930 tokens, mostly harness overhead.

## Limits

- **Knowledge was not fully equal across rungs.** The Cube catalog descriptions came from Experiment 1's model and carry facts the manual does not: the segment values and the loan status values. C19 is the only outcome known to differ because of it. Rung 2 also cited the missing status values when it refused U09, but rung 3 refused U09 too. Experiment 1c should write the catalog descriptions and the notes from one source.
- **Where Experiment 1's segment values came from is not recorded.** The manual and schema do not give them, yet Experiment 1's notes and Cube model list "'retail' or 'small_business'", which matches the data. Either that writer was given more than the manual and schema, or it guessed right. This is open, and it bears on Experiment 1's rungs 2 and 3 as well as on C19 here.
- **The prose notes are not thin documentation.** They have no SQL, but they give step-by-step procedures in words with exact column names, written by a strong model from a complete manual. Most teams' documentation is thinner.
- **The no-SQL check (`check_notes.py`) is case-sensitive.** The independent checker reran it without case and found no SQL either.
- **The experimenter has seen which Experiment 1 questions were hard.** The notes writer and the agents under test did not, and the exam did not change.
- **Same small world and one model under test** (8 tables, 10 metrics, Claude Sonnet). The notes writer was Claude Opus.
- **Infrastructure:** Postgres and the Cube server stopped during the run. The first scoring run was discarded and the same answers rescored after a restart (logged in the protocol).
- **Single query per answer, answers within a session not independent:** as in Experiment 1.

## What this means for the plan

- **SQL syntax in the notes was not needed.** Detailed prose rules were enough on 95 of 95 covered answers not held back. The objection "the notes handed it the SQL" does not explain the tie, but these notes were still unusually complete.
- **The one failure is the kind real teams have:** a value nobody wrote down. On this one question, the semantic layer did not avoid it by being a layer. It avoided it because its descriptions held that value.
- **Repeatability is where the layer showed a difference:** the same numbers in both rungs, but a mean of 1.04 queries per covered question in rung 3 against 3.60 SQL texts in rung 2. That matters for audit, which Experiments 4 and 7 test.
- **Experiment 1c needs a harder world** to tell the rungs apart on accuracy, and one source for both the notes and the catalog descriptions.
