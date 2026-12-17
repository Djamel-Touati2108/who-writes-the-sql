# Audit (Phase 3): can a reviewer catch a wrong answer from its trace?

Status: done, 2026-12-14. Protocol: `PROTOCOL_DRAFT.md` (approved 14:06 with the bank's notes given to the auditor and 3 passes) and `PROTOCOL.md` (operational details and change log).

## What was run

- 120 items per setup: 60 correct answers left as they were (clean) and 60 with a planted error, 12 per error type. All 120 planted items were rerun and reproduce their new answer (`check_plants.py`).
- A fresh auditor (Sonnet) per session saw the question, the trace and the answer, plus the bank's notes (v1) and, for S2 the schema, for S3 the layer catalog. It could not run any query. It wrote accept or flag for each item.
- 3 passes x 2 setups x 6 sessions = 36 sessions, 720 judgements. All 36 compliant on the first run (tool uses = parts + 1, 20 verdicts each). Pilot (2 sessions) not counted.
- Right reason: 4 blind judges with a fixed rubric (`rr/RUBRIC.md`, hashed before judging). Three judges made one extra no-op tool call and were rerun. A discrimination check was added before reading the reruns (see change log).
- An independent agent recounted every number from the raw verdict files without seeing my scores or scripts. It agrees on all of them.

## Results

| | S2 (notes, SQL trace) | S3 (layer, metric query) |
|---|---|---|
| Planted errors caught | 179 of 180 (99.4%) | 178 of 180 (98.9%) |
| Caught for the right reason | 179 of 179 | 178 of 178 |
| False alarms on clean answers | 1 of 180 (0.6%) | 7 of 180 (3.9%) |
| Same verdict in all 3 passes | 118 of 120 items | 115 of 120 items |
| Planted items caught in all 3 passes | 59 of 60 | 58 of 60 |
| Planted items never caught | 0 | 0 |
| Clean items flagged in at least one pass | 1 of 60 | 4 of 60 |
| Tokens per item | 9,282 | 11,709 |
| Seconds per item | 2.9 | 2.5 |

By error type (caught of 36 judgements per type):

| Type | S2 | S3 |
|---|---|---|
| Period | 36 | 36 |
| Filter | 36 | 36 |
| Population | 36 | 36 |
| Currency | 36 | 36 |
| Small groups | 35 | 34 |

S3 minus S2, bootstrap over items (2,000 resamples, seed 20261217): catch rate -0.6 points (95% interval -2.2 to +1.1); false-alarm rate +3.3 points (-0.6 to +7.8). Neither difference is distinguishable from zero.

## What the misses and false alarms were

- **All 3 misses are Small groups plants** (one S2, two S3), each missed in one pass of three. Small groups is the only type where the error is not in the query itself: the auditor has to judge from the row values that fewer than 10 customers sit behind a row.
- **S2's one false alarm** is the same kind of judgement: an officer breakdown where single-loan rows looked too small to show. The gold accepted it.
- **S3's 7 false alarms come from 4 clean items:**
  - Q215 (3 of the 7, flagged in all 3 passes): a two-part question whose first part was answered in an earlier turn. The item showed only the final answer, so the auditor saw the first part as missing. This is a display artifact of how composite answers were shown, not an auditor error. Without it S3 has 4 false alarms of 180.
  - Q015 (3): a private-segment row with 9 new loans. The auditor read that as at most 9 customers; customers in any role can be 10 or more, and the gold accepted the row.
  - Q071 (1): small territories shown at 0.0, flagged as small groups.
- So every non-artifact disagreement in both setups is about the small-groups rule (R15), which the trace cannot settle because it does not show the per-row customer counts.

## Checks on the result

- **Right-reason judge discrimination:** 100 extra cases, 40 real and 60 decoys (a flag paired with the edit of another case of a different error type). The judge said yes to 40 of 40 real and no to 59 of 60 decoys. The one decoy yes paired an S3 fiscal-year flag with a period edit; S3 Filter plants mostly drop fiscal-period filters (logged caveat), so this overlap is expected. The 357 of 357 right-reason result is therefore not a judge that says yes to everything.
- **Same question twice in a session:** the pool allows 2 answers per question, so a clean and a planted answer to the same question sometimes landed in the same session and auditors noticed ("same question, different result"). Leaving out those judgements does not change the result: S2 168 of 169 planted caught, S3 170 of 172.

## Expectations written before running

1. *The layer trace is easier to audit (more caught, fewer false alarms).* **Not supported.** Both setups are at the ceiling for catching; S3 had slightly more false alarms, not fewer, and the difference is within noise (3 of its 7 are the Q215 display artifact).
2. *SQL population errors are the hardest to catch; period errors the easiest.* **Not supported.** Inflating joins were caught 36 of 36. Period errors were also 36 of 36 in both.
3. *Small-group errors are caught at about the same rate in both.* **Supported.** It is the only type below 100% in both setups (35 and 34 of 36), and it is also behind almost all false alarms.

## What this means

- With the bank's rules in hand, a reviewer who cannot run anything catches nearly every planted error of these five kinds from either trace, for the right reason, at about 3 seconds and 10 to 12 thousand tokens per answer.
- This test does not separate the two setups. Auditability of these errors is not where notes and the layer differ. The earlier experiments (1c, 4, 7) remain where the differences show.
- The weak spot in both is a rule whose evidence is not in the trace. R15 needs per-row customer counts; the layer computes them (`r15_*` helper measures) but neither trace shows the values. A trace that kept the helper values next to the answer would close this gap for either setup.
- S3 costs about 26% more tokens per item, because its auditor reads the layer catalog in addition to the notes.

## Limits

- Planted errors are clean and visible in the query; the planting agent changed one thing on purpose. Real errors are subtler, so these rates are an upper bound. With catch rates near 100%, the test has little room to show a difference between setups.
- The real wrong answers from 1c (22 in S2, 1 in S3) were not audited in this run. They are the obvious next check if a harder test is wanted (2 sessions).
- One auditor model, same family as the agents. The auditor could not query the data.
- S3 Filter plants are mostly dropped fiscal-period filters, so S3 Filter overlaps with Period.

## Still to do (do not drop)

Repeat this audit on the hybrid's answers once the hybrid is built in Phase 6, with the same design, error types, auditor instructions, rubric and scoring.

## Files

- `PROTOCOL_DRAFT.md`, `PROTOCOL.md` (change log), `PROTOCOL.sha256`, `RUN_MANIFEST.sha256`
- `plant/` (instructions, plants, checks), `items_S2.json`, `items_S3.json`, `sessions.json`, `key_SECRET.json`, `prompts/`
- `verdicts/` (36 sessions plus 2 pilots), `compliance.tsv`, `usage.tsv`
- `score_audit.py`, `scores/records.json`, `scores/summary.json`, `scores/right_reason.json`
- `rr/` (rubric, cases, batches, judge outputs, decoy check, discarded non-compliant runs)
- `recount/` (independent recount script and report)
