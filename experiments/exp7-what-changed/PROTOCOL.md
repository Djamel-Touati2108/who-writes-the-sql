# Experiment 7: a pin that says what changed

Approved by Djamel 2026-12-14 (11:47) as drafted (`PROTOCOL_DRAFT.md`, kept unchanged). This file adds the operational details fixed before anything ran; they stay inside the approved design. Hashed before the tool writer starts; later changes go into the dated change log.

## Part A: sorting the changes

1. **Model pairs.** `build_pairs.py` builds version 1 (`variants/base`, from `w2build/v2/build/v1_cubes`) and, for each of the 40 changes (30 metric edits, 10 rule changes), version 1 with only that change applied (`variants/<ID>`), using the same apply code that built version 2, with the item list filtered to one item and that item's own review supplements. All 40 applied with no failure (`build_log.json`).
2. **Serving.** One Cube server on port 4003 serves every variant, chosen per request by a header (`cube/cube.js`). `run_query.py` runs one query on one variant.
3. **The tool.** A fresh agent writes `toolwriter/sort_change.py` from `toolwriter/INSTRUCTIONS.md` only: Hypothesis 6's two steps, the model format, `run_query.py`, the 372 distinct layer queries the 1c base S3 agents ran (`past_queries.json`, queries only), and one example pair on the one cube no change touches (`loan_collateral_types`). It never sees the labels, the materiality file, the exam or the gold, and works only in its folder. The tool is code with no model at run time.
4. **Run.** The tool is run once on each of the 40 pairs (base against the change). Its outputs are kept as written.
5. **Scoring.** Against the objective label (`w2build/materiality/out/materiality.json`: material if any probe or gold value changes; 13 of 30 edits and 8 of 10 rule changes are material):
   - material changes the tool calls cosmetic (the failure Hypothesis 6 must avoid);
   - cosmetic changes the tool sends to review or calls material (owner workload);
   - whether the replay showed moved numbers, against the objective label;
   - agreement with the history writer's labels and the second labeller's (`w2build/labeller/out/labels.json`).
   The 30 metric edits are the main result; the 10 rule changes are reported separately.

## Part B: replaying past answers from the trace alone

1. **Traces.** The 1c base sessions' query logs (`exp1c/logs/*.jsonl`): S3 layer queries, S2 SQL. A question's trace is every query logged for it, in order.
2. **Same version.** S3 traces rerun on the version-1 model as served during 1c (`variants/v1served`); S2 traces rerun as SQL on the same database. An answer is **reproduced from its trace** if every number in its answer rows appears in the rerun results (same tolerance as `goldcompare/compare.py`: 0.01% relative or 0.01 absolute; a percentage may appear as a fraction). Otherwise it **needs the agent's own arithmetic**, which the trace does not hold. Refusals and forbidden or unanswerable questions are left out.
3. **New version.** S3 traces rerun on version 2 (`variants/v2`). An answer **shows a change** if any rerun result differs numerically from its version-1 rerun, or a query that worked on version 1 errors on version 2. S2 SQL runs on the same data under either version, so its trace cannot show a definition change; this is reported as such, with no rerun.
4. **Against the gold.** The version-2 gold's `affected` flags (sealed; opened only for this count, after all replays are done) say which questions' answers changed. Reported: for S3, changed answers whose trace shows a change, and unchanged answers whose trace shows one; for S2, changed answers its trace cannot reveal.

## Checks

- The comparison code and tolerance are those of 1c. Before the tool writer starts: the example pair loads on the server, and it is none of the 40 changes.
- An independent agent rechecks Part A's scoring and Part B's counts from this protocol and the outputs.

## Change log
- 2026-12-14, tool written (toolwriter/sort_change.py, hash in PROTOCOL.sha256) before any of the 40 pairs was run; kept as written.
- 2026-12-14, Part A run on all 40 pairs; Part B replay done (partB/replay.jsonl). Gold v2 decrypted only to read the affected flags (partB/affected_flags.json), after all replays.
- 2026-12-14, gold and seal key removed again; only partB/affected_flags.json (question-level flags) kept for the recheck, removed after it.
- 2026-12-14, recheck agreed on every count (recheck/report.md). Results in RESULTS.md. affected_flags.json removed.
