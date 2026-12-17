# Experiment 7: a pin that says what changed (DRAFT for Djamel's approval)

Status: draft, 2026-12-14. Nothing has run. Tests Hypothesis 6: a changed recipe can be sorted automatically into "safe" or "needs review", so owners are not buried in re-approvals, and past answers can be replayed from their trace alone.

## Material (all frozen 2026-12-13)

- The definition history: 30 metric edits and 10 rule changes, each labelled by its writer before any tool saw it (writer: 15 cosmetic, 15 material) and labelled again by a second agent.
- The objective label for each change, computed by script before the freeze: material if it changes any value in the probe set or the gold (`materiality/out/materiality.json`). Of the 30 edits, 13 are material and 17 are not; of the 10 rule changes, 8 are material.
- The version-1 and version-2 semantic models, and the log of which model member each change touched (`v2/build/apply_log.json`).
- The traces of the 1c base answers: for S2 the SQL it ran, for S3 the layer queries it ran (model version 1).

## Part A: sorting the changes

1. For each change, a pair of models is built: version 1, and version 1 with only that change applied (same apply script that built version 2). This gives 40 before-and-after pairs.
2. **The sorting tool** is written by a fresh agent that gets only Hypothesis 6's two steps, the Cube model format and one example pair that is not among the 40. It never sees the labels, the materiality file, the exam or the gold. As in Experiment 2b, the tool is code, with no model in it at run time. Step 1 compares the two models as structures: a changed comment is cosmetic, a changed description goes to review, a changed formula, join or filter is material. Step 2, for changes it calls material or review, reruns every past layer query on the changed metric on both models and lists which numbers moved and by how much.
3. **Scoring** against the objective label: material changes passed as cosmetic (the failure the hypothesis must avoid), cosmetic changes sent to review (owner workload), and agreement with the writer and the second labeller. The 30 metric edits are the main result; the 10 rule changes are reported separately.

## Part B: replaying past answers from the trace alone

1. **Same version:** every 1c base answer's final queries (S2: SQL; S3: layer queries plus the model hash) are rerun on version 1. Measure: answers reproduced exactly.
2. **New version:** the same traces are rerun against version 2 (S3 on the version-2 layer; S2's SQL on the same database). Measure: which past answers change, set against the gold's own list of answers that change between versions (the `affected` flags, opened only at scoring).

Expectation, written before running: S3 traces reproduce exactly on version 1, and on version 2 they show most of the answers whose gold changed. S2's SQL reproduces too, but it cannot show any definition change, because the SQL carries the old definition inside it. That is the difference in what each trace can tell an auditor.

## Checks and cost

- No agent sessions under test. One agent writes the sorting tool; one independent agent rechecks the scoring from this protocol.
- Before running: the 40 model pairs are checked to load on the layer, and the example pair given to the tool writer is confirmed to be none of the 40.
- Scoring code and outcome rules from 1c are reused unchanged where they apply (number comparison through `goldcompare/compare.py`).
- About 1 to 2 hours.

## Limits

- One world, one history writer. The replay covers only the exam's questions and the logged queries.
- The tool writer and the history writer are the same model family.
