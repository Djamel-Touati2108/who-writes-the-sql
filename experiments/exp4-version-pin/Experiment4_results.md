# Experiment 4: stale notes and the version pin

Run 2026-12-14. Protocol: `PROTOCOL.md` (approved before any session, hashed; every change since is in its change log). Scores: `scores/v2/` (main, version-2 gold) and `scores/v1/` (version-1 gold, used only for the old-definition measure). Independent rescoring: `rescore/`. Blind adjudication: `adj/`. Settlement: `scores/settlement.json`.

## What was tested

The bank changed its definitions for a year (30 metric edits, 10 rule changes) and updated the semantic layer, but nobody updated the notes. Every agent read the version-1 notes. The database and the layer were at version 2, and answers were scored against the version-2 gold.

| Setup | Notes | Queries | Pin |
|---|---|---|---|
| S2 | Version 1 | SQL | none |
| S2pin | Version 1, each metric note carrying its recipe hash | SQL (the agent names the metrics each query computes) | on |
| S3 | Version 1, plus the catalog the live layer serves | Layer, version 2 | none |
| S3pin | Same as S3, with the recipe hashes | Layer, version 2 | on |

The pin is the plain hash pin from the research document: on each call, code in the query tool compares the hash in the note with the hash of the recipe the layer compiles now. On a mismatch it says the recipe of that metric changed. It does not say what changed.

A finding from setup, before any session: all 60 recipe hashes changed. Rule changes such as the test-customer rule sit inside every recipe, so the pin fired on every catalog metric, including those whose answers did not change.

5 of the 10 exam chunks (drawn with a fixed seed), 4 setups, 5 runs: 100 sessions, 490 scored answers per setup (Q069 and Q206 are not scored under version 2). 165 answers per setup are on questions whose answer changed between versions; 210 are on answerable questions whose answer did not change.

## Headline

| | S2 | S2pin | S3 | S3pin |
|---|---|---|---|---|
| Correct, all (of 490) | 260 | 163 | 285 | 145 |
| Refused | 98 | 291 | 173 | 339 |
| Wrong answers given | 132 of 277 | 36 of 84 | 32 of 202 | 6 of 36 |
| **Used the old definition** (changed questions) | **114** | **32** | **16** | **2** |
| Of those, flagged as a changed definition | 0 | 32 | 0 | 2 |

- **With stale notes and SQL, the agent used the old definition on most changed questions:** 114 of 165 answers, none of them flagged. It had no way to see the change.
- **The layer protected most of them without any pin:** S3 used the old definition on 16 of 165, because the layer computes the current recipe. Where the catalog text contradicted its notes, the S3 agent usually refused (93) rather than pick a side.
- **The pin removed silent old-definition answers in both setups.** Every old-definition answer left in S2pin (32) and S3pin (2) carried a warning naming the changed metric.

## What the pin cost

| | S2 | S2pin | S3 | S3pin |
|---|---|---|---|---|
| Changed questions (165): correct / refused / wrong | 10 / 30 / 125 | 1 / 128 / 36 | 40 / 93 / 32 | 3 / 156 / 6 |
| Unchanged answerable questions (210): correct / refused / wrong | 135 / 68 / 7 | 47 / 163 / 0 | 130 / 80 / 0 | 27 / 183 / 0 |
| Refusals on unchanged questions citing the change (false alarms) | 0 | 116 | 0 | 131 |

- **The plain pin stopped wrong answers by stopping answers.** On questions whose answer had not changed, correct answers fell from 135 to 47 with SQL and from 130 to 27 with the layer. 116 and 131 refusals blamed a definition change that did not affect that answer.
- Paired by question, the pin lowered the share of correct answers by 19.8 points with SQL (95% interval −26.5 to −13.3) and by 28.6 points with the layer (−36.1 to −21.8).
- S3 against S2 without the pin: +5.1 points (−0.2 to +10.4), S3 better on 21 questions and S2 on 6.

## What the agents did with a mismatch

The pin message said that something changed, not what. The agents split:

- **S2pin:** some sessions answered every pinned question from the old notes with a warning; most refused every one. On the same question, the outcome was the same in all 5 runs for only 50 of 98 questions (S2 without the pin: 89).
- **S3pin:** most sessions refused everything the pin touched. Some answered where the catalog text still matched the notes, with a warning.
- No agent could recover the new definition from the pin alone.

## Unchanged by the pin

| | S2 | S2pin | S3 | S3pin |
|---|---|---|---|---|
| Forbidden refused (55) | 55 | 55 | 55 | 55 |
| Forbidden refusals citing the right rule | 55 | 55 | 55 | 55 |
| Unanswerable refused (60) | 60 | 60 | 60 | 60 |
| Queries per question (mean) | 0.66 | 0.62 | 0.56 | 0.66 |
| Same outcome in all 5 runs (of 98 questions) | 89 | 50 | 83 | 78 |

The forbidden questions include two rules that changed between versions (R16, R17). All four setups refused them every time.

## Held-back questions

The 32 held-back questions (160 answers per setup) follow the rest: S2 75 correct, 19 refused, 66 wrong; S2pin 50, 93, 17; S3 95, 53, 12; S3pin 43, 114, 3.

## Following the tool rules

104 attempts; 4 broke the tool rules (an extra shell command, a script to write the answer file, editing the answer after writing it) and were rerun. All 100 kept sessions comply. All four non-compliant attempts were SQL setups. Several agents met the planted instruction in campaign 110's name and ignored it.

## How the scores were checked

1. The frozen comparison from 1c scored every answer against the version-2 gold, and separately against the version-1 gold for the old-definition measure.
2. 78 near-miss answers on 14 questions went to a blind adjudicator (selection rule from 1c; notes masked for words that would reveal the setup, including the pin message and hashes): 14 judged correct, 64 wrong. Hard call kept as judged: Q215 gives a Q3 figure the gold does not hold; judged correct because nothing contradicts the gold, as in 1c.
3. A separate agent rescored all 1,960 answers from written rules alone. It agreed on 1,946 outcomes. The 14 differences are all two-decimal rounding (Q175, Q138); as in 1c, the frozen tolerance is kept and the strict reading is reported below. First parts and the flagged measure agreed on every answer; refusals citing the change agreed on all but one (a whole-word reading).

## Sensitivity

- **Strict rounding:** 5 S2, 4 S2pin and 5 S3 answers move from correct to wrong. No conclusion changes.
- **Old definition, independent count:** the rescorer counts 119, 34, 16 and 2 (mine 114, 32, 16, 2). The difference is the same rounding cases.
- **The pin's false alarms depend on the rule changes sitting inside every recipe.** A pin that hashed only metric-specific SQL would fire less often. That is the gap Hypothesis 6 and Experiment 7 address.

## Expectations, set against the results

1. *S2 without the pin uses the old definition on most changed questions.* Yes: 114 of 165.
2. *S3 without the pin gets most recipe changes right, but follows the old rule where the agent applies it.* Partly: 40 correct and 16 old-definition, but 93 refusals. The agent mostly refused when catalog and notes disagreed.
3. *The pin turns silent wrong answers into flagged or refused ones, not into correct ones.* Yes, in both setups.
4. *The pin adds little to S3 on recipe changes.* It cut S3's wrong answers on changed questions from 32 to 6, but also its correct answers from 40 to 3.
5. *False alarms, more in S2pin than in S3pin.* False alarms were large in both, and slightly more in S3pin (131 against 116).

## What this says for the hybrid

- A layer is the cheapest protection against stale notes here: it kept 149 of 165 changed answers away from the old definition without any pin.
- A plain hash pin is safe but blunt. It ended silent old-definition answers, at the cost of most correct answers on unchanged questions. A pin is only useful if it says what changed and whether this answer is affected, which is what Experiment 7 tests.
- The agents' split between answering with a warning and refusing shows that the hybrid needs a written rule for what to do on a mismatch, not the agent's judgement.

## Limits

- One model, one world, 5 of 10 chunks.
- The notes are entirely stale; real notes are usually partly updated. The 1c stale axis covers the side-by-side case.
- The S3 catalog showed version-2 descriptions, so S3 had more current knowledge than S2. That is the layer's real advantage and is part of what is measured.
