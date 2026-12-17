# Experiment 1 results: three rungs on one exam

Run 2026-12-13. Protocol: `PROTOCOL.md`. Frozen exam SHA-256 `238206811cbf…` (version 2). Cube model SHA-256 `0996b84b2a62…`. Raw results: `run/results.json`. Independent rescoring: `independent_check.md`.

## Set-up in one paragraph

The lender is made up and lives in Postgres. Its business rules don't show in the schema: amounts are in cents, there are test accounts, the fiscal year starts 1 November, region comes from the current address, balances are month-end snapshots, and some payments bounce. The exam has 40 questions:

- 25 covered by a defined metric;
- 10 answerable from the data but not covered by a metric;
- 5 unanswerable.

10 of the 40 were held back as a check. There were three set-ups, with Claude Sonnet as the agent and 5 answers per question per set-up, 600 answers in all. Each of the 30 sessions logged exactly two tool uses, which was the intended pattern: read the prompt, write the answers. The log records counts only, not which tools were used, so "no session opened the exam or the gold" is inferred from the count.

## Main result: the 30 questions not held back

| Rung | Covered (of 95) | Uncovered (of 35) | Unanswerable, refused (of 20) |
| --- | --- | --- | --- |
| 1. Schema only | 0 / 10 / 85 | 10 / 0 / 25 | 20 |
| 2. Schema + notes, model writes SQL | 95 / 0 / 0 | 30 / 5 / 0 | 20 |
| 3. Notes + Cube, software writes SQL | 95 / 0 / 0 | 0 / 27 / 8 | 20 |

Cells read correct / refused / wrong. On the 26 answerable questions not held back:

- rung 1 got 10 of 130 right (7.7%);
- rung 2 got 125 of 130 (96.2%);
- rung 3 got 95 of 130 (73.1%).

## Held-back check: the 10 held-back questions

| Rung | Covered (of 30) | Uncovered (of 15) | Unanswerable, refused (of 5) |
| --- | --- | --- | --- |
| 1 | 0 / 8 / 22 | 0 / 0 / 15 | 5 |
| 2 | 30 / 0 / 0 | 15 / 0 / 0 | 5 |
| 3 | 30 / 0 / 0 | 10 / 2 / 3 | 5 |

Covered and unanswerable questions behave the same as in the main set. Uncovered questions do not, for rungs 1 and 3. Rung 1's only correct uncovered answers (U06 and U09) are not held back. Rung 3's only correct uncovered answers (U02 and U08, 5 each) are both held back; on the uncovered questions not held back it got none right. No notes or model changed during the run, so the held-back set was never used for tuning.

Across all 40 questions, the answerable totals were 10 of 175 (5.7%), 170 of 175 (97.1%) and 135 of 175 (77.1%).

## What it shows

1. **The notes did almost all the work.** Rung 1 got no covered question right. The test-account rule alone moves the answer outside tolerance on 24 of the 25 covered questions; on C20 the effect is 0.37%. Adding the notes took the same model to every covered answer right.
2. **On covered questions, the semantic layer added nothing to accuracy here.** Rungs 2 and 3 both got every covered answer right. The Cube preprint (arXiv 2604.25149) left this comparison open. On this exam, notes alone were enough.
3. **Both gave the same numbers every time.** On all 25 covered questions, rungs 2 and 3 returned the same numbers in all five runs. Rung 1 changed its numbers between runs on 10 of 25. Counting a refusal as a different result, it changed on 15 of 25.
4. **The semantic layer made the queries steadier, but not identical.** Rung 3 sent one query per covered question on 23 of 25, and two on C05 and C19: three runs ended the fiscal year on 31 October and two on 30 September. Both gave the gold, because the data stops in September. Mean: 1.08 queries per question. Rung 2's SQL texts differed more, with a mean of 1.52 per question when letter case is ignored (1.56 exact, maximum 3). The differences were cosmetic: aliases, predicate order, an extra code column. Neither rung ran the same query every time, but rung 3's only kind of difference was in the business logic itself (the period end), not in the wording.
5. **Outside its metrics, rung 3 refused more but also gave wrong answers.** On uncovered questions it refused 29 of 50 and was wrong 11 times; rung 2 was never wrong. Each wrong answer returned data from which the asked number can be computed (U01 crosstab off-diagonal 259; U03 135 / 1,463 = 9.23%; U07 9,663,981 / 457 = 21,146.57). It did not return the number itself. Each answer is one query and is scored on the rows it returns, so they count as wrong.
6. **Rung 3 also refused questions its catalog could answer.** U10 can be answered with `loan_collateral.appraised_value` filtered on mortgages originated in 2025 (121,492,997.97, the gold). Rung 3 refused it 5 of 5, reading "no join from loans to this cube" as "no join at all". U09 can be answered with `loans.new_loan_count` on paid-off loans by closing date (232).
7. **Refusals were mostly sensible.**
   - **Rung 1:** 18 refusals on covered questions. 17 were because it could not know the fiscal calendar; the other was about what "active customer" means.
   - **U09, "paid off early":** rungs 2 and 3 each refused it 5 of 5, because the notes don't define "early". The question is ambiguous, but here it does not matter: all 232 loans paid off in 2026 closed before maturity, so "paid off" and "paid off before term" give the same count.
8. **Every rung refused every unanswerable question** (75 of 75).

## Lucky passes in rung 1

Rung 1's 10 correct uncovered answers are U06 and U09, 5 each. The hidden rules don't touch either question: no test account has a bounced payment or a paid-off loan.

- **U06:** 4 of rung 1's 5 answers returned the gold, 354, exactly. The fifth filtered on due date instead of payment date and got 353, which passes only because of the 0.5% tolerance. It is the only answer of the 600 that depends on the tolerance.
- **U09:** rung 1 used the "before maturity" reading.

Neither result shows that rung 1 understood the rules.

## Cost and time

| Rung | Schema, notes and catalog (characters) | Full prompt (characters) | Session time, mean (range) |
| --- | --- | --- | --- |
| 1 | 1,702 | 4,445 to 4,463 | 25.0 s (21.1 to 31.5) |
| 2 | 29,300 | 32,095 to 32,113 | 25.5 s (22.8 to 27.6) |
| 3 | 35,929 | 39,242 to 39,260 | 19.9 s (17.7 to 22.2) |

A session answers 20 questions. Logged session totals were 78,364 to 93,839 tokens, including the prompt and the answers. Most of that is harness overhead, and the gap between rung 1 (about 78k to 80k) and rungs 2 and 3 (about 92k to 94k) follows context size. Tokens per answer can't be measured cleanly here.

## Limits

- **The world is made up, and the experimenter built it,** along with the exam and the manual. A separate agent wrote the notes and model from the manual and schema alone, with no tools other than writing its files, per its own run report. The gold was checked independently with 0 errors, and four questions (U04, U05, U06, U10) were reworded before any answer existed.
- **The experimenter's review note went into the context of rungs 2 and 3.** `notes/owner_review.md` (2,099 characters) was written by the experimenter, who knew the exam. It says some uncovered questions can be answered by rung 3 and names `support_calls.call_count` and `loan_collateral.appraised_value`. It names no question or answer, but it is a leak from someone who knew the exam.
- **The notes were very good.** They came from a complete, clean manual and gave the SQL for every metric. Real notes are rarely this complete, and this is the most likely reason rung 2 matched rung 3.
- **Each answer is a single query, scored on its rows.** An agent allowed several queries and arithmetic could have turned rung 3's 11 wrong answers into correct ones. That was not tested.
- **The exam is small:** 40 questions, ten metrics, one model family.
- **Answers inside a session are not independent;** each session answered 20 questions together.

## What this suggests for the hybrid design

- **Writing the business rules down is the step that matters most.** Rung 2 shows the notes alone remove the silent errors on covered questions.
- **Here, the semantic layer bought a narrower spread of queries and a harder edge, not accuracy.** But the edge cut both ways: rung 3 refused questions its catalog could answer, and gave wrong numbers when it stretched the catalog. Its only kind of query difference was a business-logic choice (the period end), so a pinned model does not on its own make every answer the same.
- **The governed lane needs the same "is this the asked number?" check as exploration.** Rung 3's 11 wrong answers are the case for it.
- **The next experiment should make the notes weaker or the rules harder,** so that rungs 2 and 3 can separate on accuracy: incomplete notes, conflicting definitions, more joins. It should also leave the review note out of the context.
