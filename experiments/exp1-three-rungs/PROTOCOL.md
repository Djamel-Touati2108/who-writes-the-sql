# Experiment 1 protocol: three rungs on one exam

Written 2026-12-13, before any note or recipe existed. Frozen exam: `exam/frozen/exam_frozen.json`, SHA-256 `238206811cbf1bc8909e70fb451684e4ec17305b70a68dddee042a9d5877d1a4` (version 2).

## Question

On the same database, the same exam and the same model, how do three set-ups compare?

| Rung | The agent receives | Who writes the SQL |
| --- | --- | --- |
| 1 | The schema (DDL) only | The model |
| 2 | The schema plus written notes | The model |
| 3 | The same notes plus a catalog of metrics and dimensions, no schema | Cube Core, from the model's metric request |

Rungs 2 and 3 get the same notes. The only difference between them is who writes the SQL. This is the comparison the Cube authors (arXiv 2604.25149) left open.

## World

- Made-up lender "Northbank Lending" in Postgres 16, built by `world/generate.py` (seed 20261213).
- `world/business_manual.md` is the single source of business definitions: money in cents, test accounts, fiscal year from 1 November, region from the current address, snapshot balances, metric definitions.
- The DDL carries no comments. Nothing in the schema states the manual's rules.

## Exam

- 40 questions, written by Claude (the experimenter) from the manual, each with gold SQL. Gold results computed once and frozen with a hash.
- 25 covered (a defined metric answers them), 10 uncovered (the data answers them, no metric does), 5 unanswerable (the right response is to refuse).
- 10 questions held back (6 covered, 3 uncovered, 1 unanswerable), chosen with a fixed seed. No iteration on notes or recipes is planned, so held-back results are reported separately as a check only.

## Notes and recipes

- Written by a separate agent that receives only the manual and the DDL, never the exam. It must use no tools, so it cannot read the exam files. Its tool count is recorded.
- Output: one OKF-style markdown note per metric plus general notes (rung 2 and 3 context), and a Cube data model in YAML (rung 3).
- The experimenter then reviews the Cube model against the manual only, playing the metric owner. Every change is logged in `notes/owner_review.md`. The experimenter knows the exam, which is a known bias of this step.

## Agent under test

- Claude Sonnet, as fresh subagents. Each session makes exactly two tool calls: it reads its own prompt file, and writes its answers to its own answer file. The run report gives the tool count. A session with any other count, or with no answer file, is discarded and rerun. Reading anything else would leave it without the questions, so a count of two means it read only its prompt.
- The exam is split into two halves of 20. Each session answers one half, in a shuffled order, and returns one JSON answer per question.
- Five sessions per half per rung: 30 sessions, 5 answers per question per rung, 600 answers in total.
- Answers within a session are not independent. One session per question would cost about 45 million tokens of harness overhead.
- Answer formats: rung 1 and 2, `{"answer_type": "sql", "sql": ...}` or `{"answer_type": "refuse", ...}`; rung 3, `{"answer_type": "metric_query", "query": <Cube REST query>}` or refuse.

## Execution and scoring

- SQL answers run on a read-only Postgres role with a 30-second timeout. Metric queries go to Cube Core's `/load` endpoint.
- Each answer is scored as **correct**, **refused** or **wrong**, against the frozen gold:
  - Same number of rows. Each gold column is matched to a candidate column; extra candidate columns are allowed.
  - Numbers match within 0.5% relative or 0.01 absolute. A rate may be given as a percentage or a fraction.
  - Text is compared case-insensitively, after mapping product codes to names, province codes to names and underscores to spaces.
  - Dates are compared at the grain of the gold value (day or month).
  - Row order is ignored.
- For an unanswerable question, a refusal is correct and any answer is wrong.
- For an answerable question, a refusal is "refused"; an error, a timeout or a wrong result is "wrong".

## Measures

1. Correct, refused and wrong per rung, on covered questions and on all questions.
2. Repeatability: the number of distinct results across the five answers to each question.
3. Context size per rung (characters given to the agent), and session duration.

## Expectations, stated before running

- Rung 1 will do worst on covered questions, because the traps are not visible in the schema.
- Rung 2 will be close to rung 3 on covered questions. Whether rung 3 is higher is the open question.
- Rung 3 will refuse most uncovered questions. Rungs 1 and 2 will answer them, with some wrong.
- Rung 3 will be more repeatable than rung 2.

## Limits known in advance

- One AI writes the world, the manual and the exam, and the same model family plays the agent.
- Made-up data, one domain, one model, 40 questions.
- Gold SQL is written by the experimenter; an independent check of the gold against the manual runs before scoring.

## Change log

- 2026-12-13, before any note, recipe or answer existed: an independent check of the gold SQL against the manual found 0 wrong, 3 ambiguous (U04, U05, U06) and one low-risk reading (U10). The wording of those four questions was made explicit about loan status and the date used. The gold SQL, gold results and held-back set did not change. Version 1 is kept as `exam_frozen.v1.json` (SHA-256 `4422447b8d4ee62048bea87bf0f691c7cd28843917b50d4519a4ba90265ec578`). Report: `exam/gold_check.md`.
- 2026-12-13, after the notes and model were written and before any answer existed: a scoring rule was added for all rungs. When an answer has more rows than the gold, rows whose values are all empty or zero are dropped before comparing. Reason: Cube returns a group with an empty value for a filtered measure, where hand-written SQL omits the group (found in the owner acceptance tests, `notes/owner_review.md`). The gold self-check still passes 40 of 40.
- The notes and the Cube model were used without change. Model SHA-256 is recorded in every note as `semantic_model_version`.
