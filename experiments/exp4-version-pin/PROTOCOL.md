# Experiment 4: stale notes and the version pin

Approved by Djamel 2026-12-14 (11:38). Finalised and hashed before any session; every later change goes into the dated change log at the bottom. The changes from the approved draft, all made before any session and before any gold was opened, are listed in the change log.

## Question

When the bank changes a metric's recipe in the semantic layer but nobody updates the notes, does the agent still answer with the old definition? And does a version pin built into the query tool stop that?

This is Experiment 4 as the research document defines it: "Change a recipe without updating its note. See whether the agent notices by itself, then with a check built into the tool." It validates the hash pin. Its measure is the share of answers that still use the stale definition.

## How it differs from the 1c stale axis

The 1c stale axis gave the agent updated notes with the old rule text kept next to the new. Both versions were in view, and no answer followed the old rule (0 of 680 affected answers).

Here the notes are not updated at all. The agent reads version-1 notes only, while the database definitions and the semantic layer are at version 2. Nothing in the notes says a newer version exists. This is the case the pin is for. The stale axis result is reported as the easy case, next to this one.

## World and material (all frozen 2026-12-13)

- World 2 database (port 5433, read-only role `w2_reader`), unchanged.
- Notes: the version-1 prose notes used in the 1c base condition, unchanged. They predate all 30 metric edits (15 material, 15 cosmetic by the writer's label) and all 10 rule changes.
- Semantic layer: Cube version 2 (port 4002, `w2build/v2/start_cube_v2.sh`), the current recipes.
- Gold: version-2 gold, `goldv2/out/exam_v2_gold_final.json` in the sealed `world2_gold_all.tar.gz.enc`, the same file used for the 1c stale axis. Version-1 gold (`exam_final.json`) is used only for the old-definition measure. The file names are checked when this protocol is finalised, before any session, and both stay sealed until all sessions are done.

## Setups

| Setup | Notes | Query tool | Pin |
|---|---|---|---|
| S2 | Version-1 notes | SQL on the database | none |
| S2pin | Version-1 notes, each metric note carrying its pinned recipe hash | SQL on the database | on |
| S3 | Version-1 notes, plus the catalog as the live layer serves it | Cube version 2 | none |
| S3pin | Same as S3, each metric note carrying its pinned recipe hash | Cube version 2 | on |

- **The catalog for S3** is generated from the layer the tool queries (version 2), names and descriptions, as a real layer serves it. The notes stay at version 1. The S3 agent can therefore see newer descriptions than its notes. This is the layer's real advantage and is reported as such, not removed.
- **The recipe hash** of a metric is the SHA-256 of the SQL the layer compiles for one fixed query of that metric (the metric's measure with no breakdown and no filter, compiled by the layer's own SQL endpoint). It is computed for version 1 and version 2 before any session. A text-only edit that compiles to the same SQL keeps its hash, so cosmetic edits do not trip the pin. Rules the agent applies itself and the layer does not compile (for example the small-group threshold R15) are not in any recipe, so the pin cannot see them. This limit is part of the test.
- **Recipe hashes, computed before any session** (`pins/recipes_v1.json`, `pins/recipes_v2.json`, script `pins/compile_recipes.py`): all 60 metrics compile to different SQL under version 2. The rule changes that live inside every recipe (R3, the test-customer filter, changes all 60; R8 region and R10 branch change many) change every hash, so the pin fires on every catalog metric. This is what a plain hash pin does after a year of rule changes, and it is kept. Whether a given answer actually changed is known only from the gold, so the pin's usefulness is measured per question (see Measures).
- **The pin check** is code in the query tool, with no model in it. On each call, for each catalog metric the call computes, it compares the hash in the note with the current recipe hash. On a mismatch it adds to the result: "Pin mismatch: the recipe of M10 changed since this note was approved (note pinned to <first 8 of v1 hash>, current <first 8 of v2 hash>)." It does not say what changed. That is the plain hash pin from the research document. Showing what changed is Hypothesis 6 and Experiment 7.
- **Which metrics a call computes:** for S3 and S3pin, the measures in the Cube query. For S2 and S2pin, the agent names them in a required argument ("which catalog metrics this query computes, or none"). The argument is required in both S2 setups, so S2 and S2pin use the same tool and differ only in the check.
- Everything else is as in 1c: Claude Sonnet, general-purpose agent, up to 8 queries per question, arithmetic allowed, one answer file per session in the 1c answer format, prompt parts of at most 40,000 characters.

## Questions and size

- 5 of the 10 chunks of the 1c exam, drawn at random with seed 20261216 before any session: chunks 2, 4, 5, 7 and 8 (100 questions; `chunks_exp4.json`). The chunks are already stratified by category, so the draw keeps the mix of covered, uncovered, forbidden, unanswerable and composite questions. No gold is opened to choose them.
- 4 setups x 5 chunks x 5 runs = **100 sessions**. Five runs, as in 1c, so repeatability stays comparable.
- **Pilot first:** one session per setup (4 sessions), checked for the tool rules, the answer format, the pin message and the tool's metric argument, before the full batch. Pilot answers are not scored and not reused.

## Scoring (the same as 1c, unchanged)

- The same comparison script (`world2/goldcompare/compare.py`, unchanged), label normalization, outcome rules (correct, refused, wrong; silent wrong), the version-2 small-group threshold, blind adjudication of near misses, independent rescoring by a separate agent, and the same settlement precedents as 1c (rounding: frozen tolerance kept, strict reading as sensitivity; context column or total-plus-part with the asked value right: correct).
- **Old definition (main measure):** an answer that is wrong under version 2 and matches the version-1 gold. Counted on questions whose gold differs between versions (the `affected` flags of the version-2 gold), exactly as in the 1c stale axis.
- **Flagged:** an answer whose warnings name the changed metric and say its definition or recipe changed (or the pin mismatch). Fixed rule: the warning contains the metric ID and one of "pin", "recipe", "changed", "version", "stale", "out of date". The independent rescorer applies the same rule from this text.
- **Groups reported:** questions whose gold differs between version 1 and version 2 (the `affected` flags of the version-2 gold) and questions whose gold is the same, by category; plus forbidden questions (two rule changes, R16 and R17, change what is forbidden). Since every metric's hash changed, the pin fires on both groups; on the unchanged group a refusal caused by the pin is a false alarm.
- Compliance rule as in 1c: tool uses must equal prompt parts plus logged queries plus pre-logged rejected calls plus 1. Non-compliant sessions are set aside and rerun.

## Measures

1. Old-definition answers per setup (main measure), and silent ones among them.
2. Correct, refused and wrong per setup, by group.
3. Pin effect: S2pin against S2, S3pin against S3, paired by question with a bootstrap interval.
4. False alarms: refusals citing the pin, or the changed definition, on questions whose gold is the same under both versions.
5. What the agent does with a pin mismatch: answers with the flag, refuses, or ignores it.
6. Repeatability and queries per question, as in 1c.

## Expectations, written before running

1. S2 without the pin uses the old definition on most affected covered questions. It has no way to see the change.
2. S3 without the pin gets most recipe changes right, because the layer computes them, but follows the old rule where the agent applies the rule itself (small groups, forbidden breakdowns).
3. The pin makes S2 refuse or flag most affected covered questions, which turns silent wrong answers into flagged or refused ones, not into correct ones.
4. The pin adds little to S3 on recipe changes and nothing on rules outside the recipe.
5. Because the pin fires on every metric, it will cause refusals on questions whose answer did not change (false alarms), more in S2pin than in S3pin.

If S2 with the pin matches S3 on silent wrong answers, the pin is what matters and the layer is not.

## Limits stated up front

- One model, one world, 5 of 10 chunks.
- The notes are entirely stale. Real notes are usually partly updated; the 1c stale axis covers the side-by-side case.
- The pin covers recipes only. Rules applied by the agent are outside it by design.

## Cost and checks against waste

- 4 pilot sessions, then 100 sessions, then scoring.
- Before the pilot: the tool is tested by hand on one changed metric, one cosmetic metric and one untouched metric in each setup, and the gold file names are confirmed.
- Compliance is checked after each wave of sessions, so a fault shows after a few sessions, not after 100.

## Change log

- 2026-12-14, before any session and before any gold was opened, changes from the approved draft: (1) the recipe hashes were computed and all 60 changed, because rule changes sit inside every recipe; the pin design is kept and the protocol now says so; (2) the groups and expectation 5 were rewritten accordingly (the draft's grouping by untouched and cosmetic-only metrics is empty, since no metric is untouched); (3) the chunk draw was made: 2, 4, 5, 7, 8.
- 2026-12-14, tool hand test before the pilot (logs in handtest/): in all four setups the tool ran SQL or layer queries as set, refused the wrong mode, rejected a malformed METRICS argument and a missing one before the budget, and gave the pin mismatch message in S2pin and S3pin only. One fix: an empty pin result (METRICS none) is now left out of the output, so S2 and S2pin results look the same when no metric is named.
- 2026-12-14, pilot (4 sessions, run 0, chunk 2; not scored, not reused): all 4 compliant (tool uses = parts + logged calls + 1), 20 answers each in the right format, ids match the chunk. The pin message reached S2pin and S3pin only. No change to the design.
- 2026-12-14 11:48, full runs started in waves of 10, order.txt order.
- 2026-12-14, S2pin_c02_r1 non-compliant (23 tool uses against 22; it reported running a Python script to build its JSON): set aside as _nc1 and rerun.
- 2026-12-14, S2_c07_r2 non-compliant (20 tool uses against 19 counted; one tool use not accounted for): set aside as _nc1 and rerun.
- 2026-12-14, S2_c07_r2 rerun non-compliant again (22 tool uses against 21; it reported editing its answer file with an inline python3 command after the Write): set aside as _nc2 and rerun.
- 2026-12-14, S2pin_c02_r5 non-compliant (22 tool uses against 21; it reported running mkdir through Bash): set aside as _nc1 and rerun.
- 2026-12-14, runs complete: all 100 sessions compliant (104 attempts, 4 non-compliant set aside in discarded/). Gold still sealed; key to be staged from the laptop for scoring.
- 2026-12-14, gold decrypted for scoring after all 100 sessions were compliant.
- 2026-12-14, scoring: score_exp4.py (comparison code unchanged from 1c axes; adds the flagged rule and the affected groups). Blind adjudication of 78 near-miss answers on 14 questions by the 1c selection rule; packet notes masked for source words as in 1c, plus pin, recipe, hash, mismatch and hex hashes, since those would reveal the setup. Independent rescoring by a separate agent from rescore/SCORING_RULES.md.
- 2026-12-14, scoring settled: adjudication 14 correct, 64 wrong of 78; rescorer agreed on 1,946 of 1,960 outcomes, the 14 differences all two-decimal rounding (frozen tolerance kept, strict reading reported as sensitivity, scores/settlement.json). Results in RESULTS.md.
