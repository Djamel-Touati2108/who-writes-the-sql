# Experiment 1b protocol: notes without SQL recipes

Written 2026-12-13, before the 1b notes or any 1b answer existed. Parent: `/home/claude/exp1/PROTOCOL.md` (Experiment 1). Everything not stated here is as in Experiment 1.

## Question

In Experiment 1 the notes gave rungs 2 and 3 a SQL snippet for every rule and metric, and a Cube member for each. Rung 2 (schema + notes, the model writes SQL) then matched rung 3 (notes + Cube) on every covered question. 1b asks whether that tie holds when the notes state the business rules in words only, the way most teams document them.

## What changes from Experiment 1

| | Experiment 1 | Experiment 1b |
| --- | --- | --- |
| Notes | Rules and metric definitions, plus a SQL snippet and a Cube member for each | Rules and metric definitions in prose only: no SQL, no code, no Cube member names. Table and column names may be used, as the business manual does |
| Notes writer | A separate agent, from the manual and schema | A new agent, from the same manual and schema only. It never sees the exam, Experiment 1's notes or its results |
| `owner_review.md` in the context | Yes (written by the experimenter) | No. No file written by the experimenter enters any prompt |
| Cube model and catalog | Model SHA-256 `0996b84b2a62…` | Unchanged |
| Rungs | 1, 2, 3 | 2 and 3 only. Rung 1 has no notes, so it would not change |
| Sessions | 30 | 20 (2 rungs x 2 halves x 5 runs) |

Unchanged: the world (Postgres database `lender`, schema SHA-256 `0b46da12e24f…`, manual SHA-256 `9cce3c53d9bf…`), the frozen exam v2 (SHA-256 `238206811cbf1bc8909e70fb451684e4ec17305b70a68dddee042a9d5877d1a4`), the halves, the question order (same seeds), the prompt wording apart from the notes, the agent under test (Claude Sonnet subagent, exactly two tool uses), the scorer `exp1/run/grade.py` and its tolerance and row rules.

Note that rung 3 also changes: in Experiment 1 its notes named the Cube member for each rule. In 1b it has the same prose notes as rung 2 and the Cube catalog descriptions (unchanged). Both rungs therefore hold the same written knowledge, and differ only in who writes the SQL.

## Checks on the notes before any run

1. Automatic: no line in the notes contains SQL code (keywords SELECT, FROM ... JOIN, WHERE, GROUP BY, SUM(, COUNT(, CASE WHEN, a fenced code block) and no Cube member name of the form `cube.member` taken from the catalog.
2. Coverage: every rule in the business manual (money, test accounts, fiscal calendar, calendar periods, region, products, snapshots, active, the ten metrics, collateral fan-out, payments, what is not held) appears in the notes. Checked by the experimenter against the manual only. If a rule is missing, the notes writer is asked to add it, and this is logged. No other edit is allowed.

## Sealing

After the prompts are built and before any session starts, everything that holds gold answers or Experiment 1's notes and answers is moved into an encrypted archive and the plain copies are removed: `exp1/exam`, `exp1/run`, `exp1/notes`, `exp1/RESULTS.md`, `exp1/independent_check.md`, `/home/claude/indep_check`. The key is not stored on disk. The archive is opened only for scoring. The Cube model (`exp1/cube`) stays in place because the Cube server needs it; reading it would show up as an extra tool use.

## Measures

Same as Experiment 1: correct / refused / wrong per rung and category; silent-wrong rate on answerable questions; distinct number sets and distinct query texts per covered question across five runs. Held-back questions reported separately. Paired comparison per question against Experiment 1's rungs 2 and 3.

## Expectations, stated before running

1. Rung 2 loses some covered answers, mostly on questions that combine several rules (month-end snapshots with active defined by balance, region from the current address, the fiscal calendar, the test-account filter through joins).
2. Rung 3 stays at or near all covered answers right, because Cube applies the rules in code.
3. Rung 2's distinct SQL texts per covered question rise above Experiment 1's mean of 1.52.
4. Uncovered questions: rung 2 stays mostly correct; rung 3 keeps refusing most of them.
5. If rung 2 still gets every covered answer right, the tie from Experiment 1 holds without SQL recipes on this world, and that is reported as the result.

## Limits known in advance

- The experimenter has seen which Experiment 1 questions were hard. The notes are written by an agent that has not, and the exam is unchanged.
- Same small world (8 tables, 10 metrics) and one model under test. Experiment 1c addresses both.
- The notes writer is a different model from the agent under test (recorded below).

## Change log

- 2026-12-13, after the notes were written and before any prompt or answer existed: the automatic check flagged 12 lines that name a real table and column (for example `loans.status`, `customers.created_at`) which happens to share its name with a Cube member. The protocol allows table and column names, so the check now skips names that are columns in the schema. With that, 0 hits. No note was edited.
- Notes writer: a Claude Opus subagent (model `opus`), 12 tool uses, all Write calls, one per file. It received the manual and schema inline and was told not to read any file. 12 files: `index.md`, `conventions.md` and ten metric notes (it split "new loans and new loan volume" into two notes).
- Coverage check (experimenter, against the manual only): every manual rule is in `conventions.md` (money, test accounts, data end date, fiscal year and quarters, calendar default, region from the current address, onboarding province not region, products, snapshots and active, never summing across dates, collateral fan-out, payments and reversed, what is not held) and each of the ten metrics has its own note. No addition was needed. No note was edited.
- Session launcher text, identical for every session: "Read the file <prompt path> with the Read tool, then follow the instructions in it exactly."
- 2026-12-13, after all 20 sessions finished: the first scoring run found Postgres and the Cube server not running (both had stopped while the sessions ran; the sessions do not use them). Every answer scored "wrong" with a connection error. That run was discarded. Postgres was restarted on port 5433 with the same data directory, and the Cube server with the same model (SHA-256 `0996b84b2a62…`, checked). The same answer files were then scored once. No answer file was changed.
- Sessions: 20 of 20 logged exactly 2 tool uses. r3_B_5 started about a minute after the others because of the limit of 20 concurrent agents.
