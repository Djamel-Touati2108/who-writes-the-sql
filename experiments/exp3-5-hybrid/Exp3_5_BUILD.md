# Hybrid build (Experiments 3 and 5), 2026-12-14

Built and smoke-tested with code only; no agent session has run. Protocol: PROTOCOL_DRAFT.md (waiting for Djamel's decisions).

- `db/build_hybrid_db.py` rebuilds `world2_h` from world2_tpl (exact copy of the frozen world2): Experiment 6 compile run 1 with the role renamed to `agent_h`, plus pseudonymised customer, loan, account and household ids (keyed with secret/pseudonym_salt.txt; injective, collision-checked). Output SQL: `db/hybrid_compile.sql`.
- Probes on agent_h: all 6 units pass (`probe/result_h.json`). Id-gap check: pass, no readable id range reveals test ids; the only callable function is gov.r15_counts (needs the check's key) (`probe/gap_check_h.json`).
- `bin/ask`: the one tool agents run. Modes lookup, route, metric (shape guard, pin check, layer), sql (agent_h, small-group check), anchor, check. Every call logged to logs/SESSION.jsonl (the trace).
- `bin/guard.py`: frozen World 2 shape guard (SHA-256 abec8382c5ee...), unchanged. `bin/r15_check.py`: run 1's small-group check, unchanged.
- `build_prompts.py`: 100 sessions (HY and NC, 1c chunks c01..c10, runs r1..r5), 9 prompt parts each.
- `run.sh`: preflight (starts Postgres and Cube, checks world2_h and agent_h, recompiles live recipe hashes and compares them with the pinned v1 hashes: 60 of 60 match), prompt, pending, check (compliance), status.
- Smoke test (`checks/smoke/`): lookup ranks M01 first; metric refused before a route; guard blocks a year-grain balance (R5); sql refused on route governed; split route allows both; anchor matches the layer total exactly; public tables denied; check flags an invented number; NC refuses metric and route governed; small-group check removed 71 of 176 groups on a fine breakdown.
