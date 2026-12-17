# Audit experiment: can a reviewer catch a wrong answer from its trace? (DRAFT for Djamel's approval)

Status: draft, 2026-12-14. Nothing has run. Phase 3 of the research plan ("Audit": 60 answers per setup get a planted error; a fresh auditor sees only the question and the trace; errors caught, false alarms, cost per audit).

## Question

When an answer is wrong, can a reviewer who was not there tell, from the question and the trace the agent left? Does the kind of trace matter: the SQL a notes-based agent wrote, or the short layer query (plus model hash) a layer-based agent sent?

## Material

- **Answers:** 1c base answers that were scored correct and that Experiment 7 reproduced from their trace (S2: 498 answers on 114 questions; S3: 508 on 103). No new agent answers the exam.
- **Per setup, 120 items, drawn at random with a fixed seed:** 60 to receive a planted error and 60 left as they are (to count false alarms). At most 2 items per question in a setup, never the same answer twice.
- **Traces:** S2, the SQL from the 1c log; S3, the layer query from the 1c log plus the version-1 model hash.

## Planting the errors

Five error types per setup, 12 items each, chosen so each one is realistic for that kind of trace:

| Type | SQL trace (S2) | Layer trace (S3) |
|---|---|---|
| Period | Date range shifted by one month, quarter or year | Same, in the query's date range |
| Filter | A rule filter dropped (test customers, account status, consent) | A filter dropped or its value changed |
| Population | Join to every borrower or holder instead of the primary one (counts and sums inflate) | Measure swapped for a near twin (for example active loans for all loans) |
| Currency | USD amounts not converted to CAD | A dimension filter on currency added or removed |
| Small groups | Rows below the minimum kept, left-out count set to 0 | Same |

- A separate planting agent edits the query, reruns it on the same database or layer as in 1c, and rewrites the answer from the new result. The planted item is then internally consistent: its trace really produces its answer.
- A script checks every planted item: the edited query runs, it reproduces the new answer, and the new answer differs from the original correct one by more than the scoring tolerance. Items that fail are replaced from the pool with the same seed.
- The planting agent never sees the auditor's instructions; the auditor never sees the planting rules.

## The auditor

- A fresh agent (Claude Sonnet, as in all runs), about 20 items per session, items shuffled, planted and clean mixed.
- It sees, for each item: the question, the trace, and the answer. It also has the bank's notes (version 1, the same as the 1c agents), because a reviewer checks against the bank's rules; for S3 items it also has the layer catalog, so it can read the members the query uses.
- It cannot run any query. It writes, for each item, `accept` or `flag`, and for a flag, what it thinks is wrong.
- **Runs:** 3 passes over each setup's 120 items, with different item order and grouping: 2 setups x 6 sessions x 3 passes = **36 sessions** (about 20 items each). Three passes show how consistent the auditor is.
- Compliance rule as in 1c: only the allowed tool calls; a session that breaks it is rerun.

## Scoring

The planted items are known, so no gold is opened.

1. **Errors caught:** planted items flagged, per setup and error type.
2. **Right reason:** of those, how many name the planted error (judged by a separate blind agent from the flag text and the error type, with a fixed rubric).
3. **False alarms:** clean items flagged.
4. **Cost per audit:** tokens and time per item, from the session reports.
5. **Consistency:** items with the same verdict in all 3 passes.
6. Paired comparison S3 against S2 with a bootstrap interval over items, as in 1c.

An independent agent recomputes every count from the raw verdicts.

## Expectations, written before running

1. The layer trace is easier to audit: more errors caught and fewer false alarms than SQL, because a short metric query shows its period, filters and measure at a glance.
2. SQL population errors (inflating joins) are the hardest to catch; period errors the easiest in both setups.
3. Small-group errors are caught at about the same rate in both, because the rule sits in the notes, not in the trace.

## Limits

- One auditor model; the auditor and the agents are the same model family.
- Planted errors are cleaner than real ones. Real wrong answers from 1c (22 in S2, 1 in S3) are too few to test on, and are reported separately as a check.
- The auditor cannot query the data; a human auditor often could.

## Still to do: the hybrid's audit (do not forget)

The research plan audits three traces: notes (SQL), the layer (metric query plus model hash), and **the hybrid (both, depending on the lane)**. The hybrid does not exist yet. When it is built in Phase 6 (Experiments 3 and 5), this audit is **repeated on the hybrid's answers** with the same design, error types, auditor instructions and scoring, so the three setups can be compared directly. This is recorded in the resume notes and the README so it is not dropped.
