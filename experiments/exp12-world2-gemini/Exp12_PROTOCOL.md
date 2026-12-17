# Experiment 12: World 2 headline claims on Gemini

Written 2026-12-15, before any Experiment 12 session ran. Approved by Djamel in chat on 2026-12-15 ("okay then let's do the gemini test you suggested for now"). He had already been shown the four rules below and the 300-session size.

## Purpose

Find out whether the World 2 headline results are about the approach or about Claude. Experiment 10-G showed that the model changes the safety profile on ACME. This is the deciding test: if rules 2 and 3 pass, we build LiveSQLBench (Experiment 11) and write the paper. If they fail, experiments stop and the finding is that the effects depend on the model.

## What runs

Three frozen Claude setups, unchanged except for the model and runner. Each is copied to `/home/claude/exp12g/<dir>`, with only the folder name in the prompts and tool changed (checked with `diff`).

| Dir | Source | Setups | Sessions |
| --- | --- | --- | --- |
| `c1` | Experiment 1c base | S2 (notes, SQL), S3 (layer) | 100 |
| `thin` | Experiment 1c axes | S2thin, S3thin | 100 |
| `hy` | Experiments 3 and 5 | HY (hybrid), NC (notes plus checks) | 100 |

All three use chunks c01 to c10 and runs r1 to r5, with the same questions, seeds and sessions as Claude, giving 990 answers per setup. Not run: S1, the stale axis, the Experiment 3 suite and router sessions, the audit, and Experiment 5. None of these is a headline claim.

- **Model:** `gemini-3.8-flash`, the same as Experiment 10-G. Pinned, with thinking at the default. The runner checks the served model on every call and stops the session if it changes.
- **Runner:** `gemini_run.py GDIR SID`, the Experiment 10-G runner with the folder made a parameter.
  - Same one-line launch prompt and same three tools.
  - Read is limited to the session's prompt files. Bash may run only `bin/ask` with the session's id, without a shell. Write is limited to the session's answer file.
  - A call outside these limits counts as a tool use, so compliance fails as it would for Claude.
- **Queue:** `run_queue.sh`. Order shuffled with seed 20261215. At most 5 sessions at a time, because the API key hit rate limits at 5 in Experiment 10-G.
- The queue stops before launching if the layer or Postgres is down, or if disk is low.
- Services are restarted with `hy/run.sh preflight` before every batch.

## Pass rules (fixed before any run)

Each difference uses a 95% bootstrap interval over questions, computed as in the source experiment.

1. **Layer safer:** S3 gives fewer wrong answers than S2, and the interval excludes 0.
2. **Thin notes hurt:** S2thin gives more wrong answers than S3thin, and the interval excludes 0.
3. **Hybrid adds coverage:** HY gets more correct than NC, the interval excludes 0, and HY has no more silent wrong answers than NC.
4. **Reporting:** every result is reported, whatever it shows.

Decision rule: if 2 and 3 pass, build Experiment 11. If either fails, stop experiments.

## Scoring (unchanged)

- Each setup is scored by its source experiment's scorer, label rules, near-miss rule, blind adjudication, independent rescorer and settlement precedents, with only the base path changed.
- The gold stays sealed until all 300 sessions are compliant.
- The Claude results are not rescored.

## Compliance

- Same checks: `check.py` for c1 and thin, and `run.sh check` for hy. Tool uses = parts + logged calls + pre-logged rejects + 1 write, and the answer ids must match the questions.
- A non-compliant session goes to `discarded/` and is rerun once. A third try is allowed under the Experiment 4 precedent.

## Change log

- 2026-12-15: First pilot set aside in `<dir>/discarded/pilot_relpath/`, by my error: the folder was passed to the runner as a relative path. The launch prompt and the runner's allowed paths were therefore relative, and the runner refused the agents' correct absolute-path reads and tool calls. The runner now takes the folder as an absolute path and refuses any folder other than the three. The pilot is rerun from scratch.

- 2026-12-15: Pilot done. S3_c01_r1 (28 tool uses), S2thin_c01_r1 (90) and HY_c01_r1 (112) are all compliant, and every call was served by gemini-3.8-flash. Estimated cost at list price: $1.07, $1.59 and $3.21. The runner was not changed after the pilot, so these count as runs.
- 2026-12-15 07:31 UTC: S2thin_c07_r1 crashed at turn 102 on a network error ('Connection reset by peer') that the runner did not retry. It will be set aside as non-compliant and rerun. The runner now also retries network errors (connection reset, read error, timeout, server disconnect) by resending the same request. Model input is unchanged. Sessions already running keep the old code.
- 2026-12-15 16:47 UTC: The cloud workspace restarted, ending the queue and the 5 running sessions: S2_c07_r4, S2thin_c05_r1, S3thin_c05_r1, NC_c06_r1 and NC_c07_r5. These and S2thin_c07_r1 (the earlier network crash) were cut off by infrastructure, not by the model. Their partial files are in `discarded/<sid>_env_restart` or `_network_crash`, and they are rerun from scratch.
  - At the restart, 288 sessions had finished and 6 had not started.
  - Non-compliant: 7 of 288 finished sessions, set aside in `discarded/<sid>_try1` and rerun once.
    - Broken answer JSON (a key name dropped in a long write): S3thin_c02_r5, HY_c02_r4.
    - Tool uses one more than logged (an unparseable command or a call outside the logged forms): S2_c09_r3, S2thin_c05_r4, S2thin_c05_r5, S2thin_c07_r3, HY_c05_r1.
  - Services were restarted with preflight before relaunch. Estimated spend so far: $472 at list price.
- 2026-12-15 17:35 UTC: All 300 sessions compliant; the reruns needed one try each. Estimated cost at list price: $492. The gold is unsealed only now.
- 2026-12-15: c1/score.py: one line added so that the paired comparisons skip pairs with a setup not run (S1). The outcome rules are unchanged.
- 2026-12-15: thin/rescore/rescore.py: the version-2 (stale) gold is loaded only if present. Experiment 12 runs no stale sessions; the thin scoring code is unchanged.
- 2026-12-15: Scoring done. All three pass rules hold (see RESULTS.md). Gold deleted after scoring. The adjudication packets (adj/packet*.json) contain gold, as in earlier experiments.
