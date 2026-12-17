# World 2: how to resume

Last updated 2026-12-13, 22:00 Toronto. Read this first after any break. The research plan (Claude Doc "Governed NLQ research plan", https://claude.ai/artifact/1mSPC2pU4oifeCc1Baoxtv) and `SPEC.md` (version 9) are the sources of truth.

## Where things live

| What | Cloud workspace | Laptop (`research\hybrid-nlq\`) |
| --- | --- | --- |
| Specification, reviews | `/home/claude/world2/SPEC.md`, `review/` | `world2/SPEC.md`, `world2/review/` |
| Generator, data checks | `/home/claude/w2build/gen/`, `datacheck/` | `world2/build/generator/`, `world2/build/checks/` |
| Database | Postgres 16, port 5433, socket /tmp, database `world2`; read-only role `w2_reader` | `world2/world2_db.dump` (restore with pg_restore) |
| Manual v1, notes v1, model v1 | `w2build/manual/`, `w2build/notes/out/`, `w2build/model/cube/model/cubes/` | `world2/build/` (older copy; refresh at freeze) |
| Extended catalog (E001 to E140) | addendum `w2build/extcat/out/`, notes `w2build/notes/out_ext/`, model `ext_*.yml` in the v1 cubes folder | not yet copied |
| Exam and gold (v1) | `/home/claude/world2/exam/` (sealed archive, public questions, EXAM_REPORT.md) | `world2/exam/` |
| Version 2 (manual, notes, model) | `w2build/v2/manual/`, `w2build/v2/notes/`, `w2build/v2/cube/model/cubes/` | not yet copied |
| Gold under v2 | `w2build/goldv2/out/exam_v2_gold_final.json` (plaintext, to be sealed) | not yet copied |
| Shape guard | `w2build/guard/out/guard.py` (SHA-256 abec8382c5ee860b0421c5b9ef13b8d105f6053e2f4d42b5d63b9228edd487b2) | not yet copied |
| Error catalog, rule set, query log, question stream, history | `w2build/errcat/out/`, `ruleset/out/`, `querylog/out/`, `stream/out/`, `history/out/` | not yet copied |
| Notes variants (1c) | `w2build/variants/out/` | not yet copied |

Seal key for the exam gold: `/home/claude/world2/.seal_key_world2_exam` (copy on the laptop at `world2/exam/SEAL_KEY_world2_exam.txt`). Comparison script: `/home/claude/world2/goldcompare/compare.py` (set R15_THRESHOLD=20 for version 2).

## Servers (they stop when idle)

- Postgres and the version-1 Cube on port 4001: `/home/claude/w2build/model/start_cube.sh`
- Version-2 Cube on port 4002: `/home/claude/w2build/v2/start_cube_v2.sh` (stops 4001; only one Cube runs at a time because they share Cube Store ports; restore 4001 afterwards)
- Always query Cube with timezone UTC.

## Status

Done and independently checked: specification v9; data (3 rounds); manual v1 (7 comparisons); notes and model v1 (consistency, 238 number probes); exam (198 questions, gold by two agents plus a blind adjudicator, sealed); forbidden questions on the layer (8 of 22 compile); shape guard (written blind, hashed, untested by design); error catalog (64 types); rule set (24 rules, 109 attacks); query log (3,000 queries); question stream (602); extended catalog (addendum checked, notes and model consistent, 262 number probes); definition history (30 edits, 10 rule changes; labels 30 of 30 between two labellers, 28 of 30 against computed materiality); v2 manual and notes (checked, no leaks); v2 model (40 of 40 changes checked; consistency fixes applied 2026-12-13); gold under v2 (71 questions affected; 78 of 91 agreed with an independent checker, rest adjudicated; Q069, Q181, Q206 not scored under v2).

In progress when this was written: notes variants (W9, output in `w2build/variants/out/`). If it stopped: check `variants_report.md`; anything missing can be rebuilt by a fresh agent from `w2build/variants/inputs/` with the C5 spec.

## Next steps, in order

1. **Rebase the notes variants on the final models.** The v1 and v2 model descriptions changed after W9 copied them (one sentence on "Not defined"/"Forbidden" in every cube; v2 M37 statement; v2 M45/M47 SQL predicate). Re-run the thin stripping script (`variants/out/thin.py`) on the final v1 model, and rebuild the stale v2 model variant from the final v2 model. Recheck that notes and model variants carry equal knowledge.
2. **Freeze.** Hash every artifact into `/home/claude/world2/MANIFEST.md` (manual v1/v2, notes v1/v2/ext/variants, models v1/v2/ext, guard, error catalog, rule set, query log and key, stream and key, history, materiality, exam public questions, sealed gold archive, gold v2 sealed into the same or a second archive, database dump hash, rule_break_variants.md). Dump the database. Seal `exam_v2_gold_final.json` and delete its plaintext copies in `w2build/goldv2/inputs/` and `out/`. Copy everything to the laptop. Put the manifest hash in the research plan and update the README.
3. **Experiments,** each with a protocol written and hashed before any answer: 1c (rules per question, catalog size, notes quality, model; stop after the base condition), then 4 and 7, 8 and 9, 6, 3 and 5, 10, the H3 reader study, then the Medium post through the accuracy gate.

## Rules that keep the work valid

- Separate hands: each artifact from its own agent; checkers never see the drafting; adjudicators blind to sides.
- Agents under test get only their tools (no shell, no files); the experimenter writes nothing they read.
- Protocol first, hashed; later changes in a dated log.
- Independent rescoring before any number is quoted; limits next to every headline.
- Save results to `research\hybrid-nlq` as each step finishes.
- Never edit World 2 after the freeze; log problems in the protocol of the experiment they affect.
