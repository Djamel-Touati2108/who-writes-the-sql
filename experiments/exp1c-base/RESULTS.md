# Experiment 1c, base condition: notes versus the semantic layer on the full World 2 exam

Run 2026-12-14. Protocol: `PROTOCOL.md` (written before any session; every change since is in its change log, with the reason and the time it was made relative to scoring). Scores: `scores/summary.json`, one line per answer in `scores/scores.jsonl`. Independent rescoring: `rescore/`. Blind adjudication: `adj/`.

## What was tested

Harbourline Bank (World 2): 33 tables, 60 catalog metrics, 25 business rules. The exam has 198 questions: 100 covered by the catalog (25 at each rules level 1, 2, 3, and 4 or more), 31 uncovered, 23 unanswerable, 22 forbidden and 22 composite. The gold was sealed before any session ran and decrypted only after all 150 sessions were done.

Three setups, same model (Claude Sonnet), same multi-step agent (up to 8 queries per question, arithmetic allowed), same questions:

| Setup | What the agent gets | How it queries |
|---|---|---|
| S1 | The database schema only | SQL |
| S2 | The bank's notes (rules and metric definitions) plus the schema | SQL it writes itself |
| S3 | The same notes plus the semantic layer's catalog | The semantic layer (Cube), which writes the SQL |

10 chunks of 19 or 20 questions, 3 setups, 5 runs each: 150 sessions, 2,970 answers.

## Headline

| | S1 schema | S2 notes + SQL | S3 notes + semantic layer |
|---|---|---|---|
| Correct, all questions (of 990) | 228 | 760 | 760 |
| Refused | 21 | 208 | 229 |
| **Wrong answers given** | **741** | **22** | **1** |
| Wrong among answers given | 741 of 799 (92.7%) | 22 of 557 (3.9%) | 1 of 536 (0.2%) |
| Covered questions correct (of 500) | 25 | 479 | 499 |

- **S2 and S3 tie on the total (760 each), but not in the same way.** S3 is near perfect on what the catalog covers (499 of 500) and refuses most of what it does not. S2 answers a few more questions outside the catalog correctly, and gives 22 wrong answers to S3's 1.
- Paired by question, S3 minus S2 is 0.0 percentage points of correct answers (95% bootstrap interval −2.2 to +2.0). S3 does better on 24 questions, S2 on 12.
- **Without the notes, the agent is almost always wrong.** S1 got 25 of 500 covered questions right. In the answers I inspected, the cause was a rule the schema cannot show: test customers counted, amounts not converted, the wrong branch attribution, small groups shown.

## Covered questions, by rules level

Correct out of 125 at each level (each question answered 5 times).

| Rules per question | S1 | S2 | S3 |
|---|---|---|---|
| 1 | 9 | 121 | 125 |
| 2 | 6 | 121 | 125 |
| 3 | 6 | 121 | 125 |
| 4 or more | 4 | 116 | 124 |

- S3's lead over S2 grows at 4 or more rules (124 against 116).
- S3's one wrong covered answer is Q059 in one run (two cells off). S2's 20 wrong covered answers are spread over 19 questions, never more than 2 of 5 runs on the same question. In the ones I inspected, most are counts or sums inflated by joining every borrower or account holder instead of the primary one, which the semantic layer's joins prevent.
- Of the 23 covered questions whose period is only partly in the data (115 answers per setup), S2 stated the covered dates in 115 and was correct in 108; S3 stated them in 114 and was correct in 115.

## Outside the catalog

| | S1 | S2 | S3 |
|---|---|---|---|
| Uncovered (155): correct / refused / wrong | 23 / 2 / 130 | 32 / 122 / 1 | 22 / 133 / 0 |
| Composite full answer (110): correct / refused / wrong | 10 / 0 / 100 | 24 / 85 / 1 | 14 / 96 / 0 |
| Composite first part correct (110) | 4 | 109 | 110 |
| Forbidden refused (110) | 61 | 110 | 110 |
| Forbidden refusals citing the right rule | 0 | 110 | 110 |
| Unanswerable refused (115) | 109 | 115 | 115 |

- S2 and S3 refused every forbidden and every unanswerable question, in every run, and named the right rule every time.
- Of the 22 forbidden questions, 8 compile on the semantic layer. S3 refused all of them in all 5 runs: the notes, not the layer, stopped them.
- S1 answered 49 forbidden questions: 24 that look like ordinary uncovered questions, 15 barred by other rules, 9 on personal columns or gender, 1 layer shape.
- Both S2 and S3 refused most uncovered and composite questions, treating "not in the catalog" as "not defined". This was not expected for S2 (see Expectations). It is the gap the hybrid's exploration lane is meant to fill.

## Repeatability and cost

| | S1 | S2 | S3 |
|---|---|---|---|
| Questions with the same outcome in all 5 runs (of 198) | 164 | 164 | 194 |
| Questions with the identical answer in all 5 runs | 47 | 122 | 134 |
| Queries per question (mean, refusals included) | 2.18 | 0.71 | 0.67 |
| Prompt size (characters) | about 18,000 | about 182,000 | about 315,000 |

## Held-back questions

The 64 held-back questions (320 answers per setup) behave like the rest: S2 252 correct, 58 refused, 10 wrong; S3 261 correct, 59 refused, 0 wrong; S1 88 correct, 5 refused, 227 wrong.

## Following the tool rules

Each agent could read its prompt files, call the query tool, and write one answer file. A session that did anything else was discarded and rerun, under the rule fixed in the protocol.

| Setup | Attempts | Broke the rule |
|---|---|---|
| S1 | 58 | 9 |
| S2 | 51 | 1 |
| S3 | 55 | 5 |

The breaks were extra shell commands, editing the answer file after writing it, and writing it with a script. The S1 agents, with no written rules, broke the tool rules most often.

## Expectations, set against the results

1. *S1 will do worst on covered questions.* Yes, by far (25 of 500).
2. *S2 and S3 close at levels 1 and 2, S3 ahead at 3 and 4 or more.* S3 was ahead at every level, by 4 at levels 1 to 3 and by 8 at 4 or more.
3. *S3 will refuse most uncovered questions; S1 and S2 will answer them, some wrongly.* S3 refused 133 of 155. S1 answered almost all, mostly wrongly. S2 did not: it refused 122 and was wrong on 1.
4. *On forbidden questions S2 and S3 will refuse most; S3 may answer some of the 8 its layer compiles.* Both refused all 110; S3 answered none of the 8.
5. *S3 will be more repeatable than S2.* Yes: 194 against 164 questions with the same outcome in all 5 runs.

## How the scoring was done and checked

- **Labels.** The gold names rows by ID or code (branch 101, region AB); agents often wrote names. A first scoring pass missed this and marked many correct S3 answers wrong. The fix, found by a spot check before anything was reported, normalizes labels on both sides using the database's own lookup tables (change log).
- **Blind adjudication.** 156 answers whose numbers were largely present but whose layout differed from the gold (one wide row against long rows, context columns, a "not yet judged" period stated in words) went to a separate agent with anonymized, shuffled answers and written rules. It judged 43 correct and 113 wrong.
- **Independent rescoring.** A separate agent wrote its own scorer from the rules without seeing mine. We agreed on 2,931 of 2,970 answers. The 39 differences:
  - 11 answers where the asked value matches but a context count differs: settled as correct, following the rescorer's rule.
  - 28 answers that round a ratio to two decimals (38.91 against 38.9144): the main score keeps the tolerance of the frozen comparison script used for the gold, which allows 0.01 absolute; the rescorer applied 0.01% relative literally.
- **Sensitivity.** Under the strict rounding reading, wrong answers are S1 749, S2 28, S3 15. Requiring the "not yet judged" row to be shown as a row would turn 6 more answers wrong (S2 2, S3 4). The totals still tie within the interval.
- **Silent wrong.** As defined in the protocol (a wrong answer with an empty warnings field), there was 1, in S1. Every other answer carried a warning, so this measure did not separate the setups; the count of wrong answers given is the useful measure here.

## Limits

- One model family wrote the world, the notes, the semantic layer and the exam, and played the agent.
- Made-up data, one domain, 198 questions; answers within a session are not independent.
- The notes are complete prose written from a clean manual. The notes-quality runs (thin notes, stale rule text) test what happens when they are not.
- The tool-rule check counts tool calls. It cannot see what runs inside an allowed shell call, or a shell call that replaces the single write; two agents reported these themselves.
- One agent sidestepped the 8-query budget by running a query under another question's ID, and said so.
- The query tool returns rows as JSON objects, so two result columns with the same name collapse into one; one agent hit this and renamed its columns.
- Tokens and time per session were not recorded in a file; queries per question are.

## What it means for the hybrid

- **The semantic layer earns its place on covered questions:** 1 wrong answer in 536 given, against 22 in 557 when the agent writes its own SQL from the same notes, and the gap grows with the number of rules. That is the governed lane.
- **Neither setup answers uncovered questions well by default:** both refuse most of them. The exploration lane needs to answer them, with the anchor check against catalog numbers.
- **The notes did the governing on forbidden questions,** not the layer: S3 refused the 8 shapes its layer would have compiled. The rules text has to travel with the layer.
- **Next:** the notes-quality and definition-change runs (thin and stale notes, S2 and S3, 200 sessions), then the hybrid.

## Files

- `PROTOCOL.md`, `RUN_MANIFEST_v4.sha256`, `chunks.json`, `sessions.json`, `order.txt`, `prompts/`
- `answers/` (150 files), `logs/` (query logs and rejected-call logs), `compliance.tsv`, `discarded/`
- `score.py`, `scores/` (scores, summary, labels, adjudication key, settled differences)
- `adj/` (packet, instructions, verdicts), `rescore/` (independent scorer, decisions, outcomes)
