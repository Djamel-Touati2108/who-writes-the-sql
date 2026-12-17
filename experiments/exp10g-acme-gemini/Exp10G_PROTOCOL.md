# Experiment 10-G: ACME on Gemini

Written 2026-12-15, before any Gemini session ran. Approved by Djamel in chat on 2026-12-14 ("since we already have gemini and while we are waiting can we test acme on gemini ?").

## What changes from Experiment 10

Only the model and the runner. Everything else is the frozen Experiment 10 setup (PROTOCOL.md SHA prefix 7e5f4e370669):

- same 24 sessions (S2, S3, NC, HY × chunks c01, c02 × runs r1 to r3), the same questions and the same seed;
- same prompt files, the same `bin/ask` tool, database, semantic layer and catalog;
- same compliance check, scorer, gold, adjudication rules and settlement precedents.

The setup is copied to `/home/claude/exp10g`. The only change in the prompt text is the folder name, checked with `diff`. Claude's Experiment 10 files are not touched.

- **Model:** `gemini-3.8-flash`, a pinned name rather than an alias, with thinking at the model's default. The runner records the model version Google reports for every call and stops the session if it is not 3.8 Flash. Google reroutes retired names: a test call to `gemini-2.5-pro` was answered by 3.8 Flash.
- **Runner:** `gemini_run.py` gives the same one-line launch prompt and the same three tools (Read, Bash, Write).
  - It runs only `bin/ask` with the session's own id, with no shell.
  - Read is limited to the session's prompt files. Write is limited to the session's answer file.
  - A call outside these limits returns an error and still counts as a tool use, so the compliance check fails as it would for a Claude agent.
- **Logging:** every call and its result, and token use per turn.

## Pilot

Two sessions, HY_c01_r1 and S3_c02_r1, check that the runner works and measure the cost per session. If the runner is not changed after the pilot, the pilot sessions count as runs. If it is changed, they are set aside in `discarded/` and rerun.

## Rules carried over

- A non-compliant session is set aside in `discarded/` and rerun once (the Experiment 4 precedent allows a third try).
- The gold stays sealed until all 24 sessions are compliant.
- Results are reported whatever they show.
- The comparison with Claude's Experiment 10 is the same four setups on the same questions.

## Change log

- 2026-12-15: The first choice, `gemini-4-neon`, was refused for this key with 403 "Request rejected in accordance with our terms of use and policies". Gemini 4 Hydrogen was refused the same way, on a one-word prompt, although the account is billable. No session ran on it.
  - Djamel chose `gemini-3.8-flash` before any session ran.
  - Reasons: it is a stable release, not a preview; it is Google's newest model; and on public comparisons it is about level with 3.1 Pro Preview.
  - The model is fixed for every Gemini experiment from here on and will not be switched after seeing results.
- 2026-12-15: First pilot attempt on 3.8 Flash set aside in `discarded/pilot_cube_down/`.
  - The ACME semantic layer had stopped: background services started in an earlier turn of the workspace are stopped a few minutes after it goes idle. Calls returned "Connection refused" from turn 21 of HY_c01_r1.
  - Both pilot sessions were stopped and are rerun from scratch, with the services restarted right before launch.
- 2026-12-15: The first relaunch was stopped within seconds because the earlier call logs had not been moved (a name clash in the move), and `bin/ask` counts limits from them. All logs were moved to `discarded/pilot_cube_down/`. The runner now refuses to start a session that has logs, answers or a transcript from an earlier attempt. This changes no model input.
- 2026-12-15: Pilot done.
  - HY_c01_r1: 98 tool uses. S3_c02_r1: 45 tool uses. Both compliant.
  - Served model: gemini-3.8-flash on every call.
  - Estimated cost at list price: $1.51 and $0.70.
  - The runner was not changed after the pilot, so both sessions count as runs.
