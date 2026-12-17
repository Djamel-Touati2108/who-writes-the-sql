# Experiment 7: a pin that says what changed

Run 2026-12-14. Protocol: `PROTOCOL.md` (approved draft kept as `PROTOCOL_DRAFT.md`; operational details and change log in `PROTOCOL.md`, hashed before the tool was written). Part A outputs: `partA/`, scores `partA_scores.json`. Part B: `partB/replay.jsonl`, `partB/summary.json`. Independent recheck: `recheck/` (every count agreed).

## What was tested

Hypothesis 6: a changed recipe can be sorted automatically into safe or needs-review, so owners are not buried in re-approvals, and past answers can be replayed from their trace alone.

- **Part A.** For each of the 40 changes in the definition history (30 metric edits, 10 rule changes), a model with only that change applied was compared with version 1 by a tool that a fresh agent wrote from Hypothesis 6's two steps only. Step 1 compares the recipes as structures: comment cosmetic, description to review, formula, join or filter material. Step 2 reruns the 372 past layer queries from 1c on both models and shows which numbers moved. The tool never saw the labels. Scored against the objective label: a change is material if it moves any probe or gold value (13 of 30 edits, 8 of 10 rule changes).
- **Part B.** Every answered 1c base question (S3: 536, S2: 557) was replayed from its logged queries alone, on version 1 and, for the layer, on version 2.

## Part A: sorting the changes

**Metric edits (30)**

| Objective label | Tool: cosmetic | Tool: review | Tool: material | Replay moved numbers or a new error |
|---|---|---|---|---|
| Material (13) | 0 | 0 | 13 | 13 (12 moved; 1 renamed member now errors) |
| Not material (17) | 0 | 15 | 2 | 0 |

- **No material edit was passed as cosmetic** (0 of 13), which is the failure the hypothesis had to avoid.
- **Step 1 alone does not reduce the owner's work.** The tool never said cosmetic: every one of the 15 description-only edits went to review, and 2 more (E9, E10) were called material. All 17 non-material edits would still reach the owner.
- **Step 2 is what sorts them.** The replay moved numbers, or broke a query, for all 13 material edits and for none of the 17 others. An owner reading the replay would see at once which edits matter.
- The history writer and the second labeller each matched the objective label on 28 of 30; both called E9 and E10 material. Those two edits change a definition in a way no exam question or probe exercises.

**Rule changes (10)**

| Objective label | Tool: cosmetic | Tool: review | Tool: material | Replay moved numbers |
|---|---|---|---|---|
| Material (8) | 0 | 2 | 6 | 6 |
| Not material (2) | 0 | 0 | 2 | 0 (1 shows new errors) |

- Again no material change was passed as cosmetic.
- **Two material rule changes are invisible to the layer's numbers:** the small-group minimum rising from 10 to 20 (C3) and age band becoming forbidden for pricing (C4). Both live only in descriptions and are applied by the agent, so the tool sent them to review (correct) but the replay showed nothing moving.
- C10 (officer names removed) is not material by the objective label, but its replay shows new errors where past queries used the removed member. That is a real break for anyone rerunning old queries, even though no exam number changes.

## Part B: replaying past answers from the trace

| | S3 (layer) | S2 (SQL) |
|---|---|---|
| Answered questions replayed | 536 | 557 |
| Reproduced from the trace on version 1 | 509 | 518 |
| Need the agent's own arithmetic (not in the trace) | 27 | 39 |

**Replay on version 2, against the questions whose gold changed**

| | S3 trace shows a change | S3 trace shows no change |
|---|---|---|
| Gold changed (295 answers) | 265 | 30 |
| Gold unchanged (241 answers) | 10 | 231 |

- **A layer trace, replayed on the new model, showed 265 of the 295 answers whose correct value had changed (90%).** By question: 53 of 59.
- **All 30 misses come from one rule change**, the small-group minimum (C3), which the agent applies and the layer does not compute.
- 10 answers on 2 questions showed a change where the gold did not move (one through a removed member that now errors, one through layer numbers that moved without changing the scored answer).
- **The SQL trace cannot show any definition change.** 296 S2 answers rest on a changed definition, and rerunning their SQL gives the same numbers on the same data. The old definition is inside the SQL.
- 8 S2 answers are on questions not scored under version 2 (Q069, Q181, Q206) and are left out of the changed/unchanged counts.

## How the results were checked

- The tool was written by a separate agent that never saw the labels, the materiality file or the exam, and was hashed before it ran on any of the 40 changes.
- An independent agent recomputed every Part A and Part B count with its own code and reran 25 replays by hand (15 S3, 10 S2, drawn at random). It agreed on every count and every sampled line.
- The recheck noted that the tool's error count includes queries that already failed on version 1. Counting only new errors does not change the edit results; for rule changes it removes C1 and C3 from "moved or errored", which the table above already reflects.

## What this says for the hybrid

- **Hash pin plus replay works; structure comparison alone does not.** A pin that reports which past answers move would have sent 13 of 30 edits to the owner instead of 30, with no material edit missed.
- **Rules the agent applies need their own check.** The replay cannot see a threshold or a ban that lives only in a description. Those must be versioned and re-checked separately, which is the case for compiling rules into the database (Experiment 6).
- **The layer's trace is auditable over time; the SQL trace is not.** Replaying a layer query on a new model tells an auditor whether an old answer still holds. Replaying SQL only says the data has not changed.

## Limits

- One world, one history writer, one tool writer; the same model family wrote the changes, the tool and the labels.
- The replay covers only the 372 queries agents happened to run in 1c, and the exam's questions.
- "Reproduced" means every number in the answer appears in the replayed results; it does not check that the agent combined them correctly.
