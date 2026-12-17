# Experiment 12 results: World 2 headline claims on Gemini 3.8 Flash

Run 2026-12-15. Protocol, with its change log, is in `PROTOCOL.md`. 300 sessions, all compliant, 990 answers per setup. Each setup was scored by its source experiment's scorer, near-miss rule, blind adjudication, independent rescorer and settlement precedents.

## Decision

**All three pass rules hold on Gemini, so the decision rule says: build LiveSQLBench (Experiment 11) and write the paper.**

| Rule | Gemini | Claude (source experiment) | Result |
| --- | --- | --- | --- |
| 1. Layer gives fewer wrong than notes | S3 − S2 wrong: −12.7 pts (CI −16.1 to −9.6) | −2.1 pts (CI −3.1 to −1.2) | Pass on both |
| 2. Thin notes hurt | S3thin − S2thin wrong: −64.9 pts (CI −70.4 to −58.6) | −60.6 pts (CI −66.6 to −54.2) | Pass on both |
| 3. Hybrid adds coverage, no more silent wrong | HY − NC correct: +3.4 pts (CI 1.7 to 5.5); silent wrong 0 vs 13 | +7.0 pts (CI 3.8 to 10.3); 0 vs 0 | Pass on both |

Differences are paired bootstrap differences over questions, with 2,000 resamples and seed 20261214. Both models' numbers were computed with the same script, `analyze.py`.

## Counts (main score, of 990 per setup)

| Setup | Gemini correct | wrong | refused | wrong with no warning | Claude correct | wrong | refused |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S2 notes (SQL) | 840 | 135 | 15 | 107 | 760 | 22 | 208 |
| S3 layer | 766 | 9 | 215 | 9 | 760 | 1 | 229 |
| S2thin thin notes | 228 | 728 | 34 | 616 | 235 | 709 | 46 |
| S3thin layer, thin catalog | 683 | 85 | 222 | 30 | 652 | 109 | 229 |
| NC notes plus checks | 827 | 19 | 144 | 13 | 790 | 6 | 194 |
| HY hybrid | 861 | 16 | 113 | 0 | 859 | 6 | 125 |

"Wrong with no warning" is a wrong answer whose warnings field is empty (the World 2 scorer's `silent_wrong` field). On Claude it is near 0 in every setup: Claude's wrong answers almost always carried a warning.

## What this shows

- **The three headline effects are about the approach, not one model.** They hold on Claude and on Gemini, on 990 answers per setup.
- **The layer matters more on Gemini than on Claude.** Gemini on notes answers more questions right than Claude (840 against 760), but gives 135 wrong answers, 107 of them silent. The layer cuts Gemini's wrong answers to 9, at the cost of 7.5 fewer correct points (CI −13.0 to −2.1): it refuses what it cannot express. On Claude the layer's cost in correct answers was zero.
- **The hybrid closes most of that gap on both models.** Against layer only, the hybrid is +9.6 points correct on Gemini (CI 5.8 to 13.8) and +10.0 on Claude (CI 6.1 to 14.2), with no clear rise in wrong answers. Against notes plus checks, it gives more correct answers on both models, and on Gemini it also removes the 13 silent wrong answers notes plus checks gave.
- **The model changes the safety profile.** Gemini answers more and flags less. That makes the deterministic parts (layer, checks, labels) worth more on a less cautious model. This matches what Experiment 10-G showed on ACME.

## Sensitivity

- **Independent rescorer outcomes** (strict rounding, no blind adjudication):
  - S3 − S2 wrong: −13.9 (CI −17.4 to −10.6).
  - S3thin − S2thin wrong: −64.2 (CI −70.0 to −57.7).
  - HY − NC correct: +3.8 (CI 2.1 to 6.1).
  - All three rules still pass.
- **Rounding.** The blind adjudicators applied "0.01% relative" literally to rounded ratios, for example 1.85 against 1.8489. Claude's 1c adjudicator did the same (for example 11.5 against 11.4938 was ruled wrong), so the procedure is unchanged and those verdicts stand. Gemini rounds more often, so this costs Gemini some correct answers in every setup. It does not change any rule result.

## Scoring record

**Strict score, then near-miss selection by the 1c rule** (`adj_build.py` for c1 and hy, `adj_select.py` for thin, path changes only):

| Setup group | Strict wrong | Sent to adjudicator | Adjudicator correct / wrong |
| --- | --- | --- | --- |
| c1 | 291 | 198 | 146 / 52 |
| hy | 188 | 179 | 152 / 27 |
| thin | — | 268 | 56 / 212 |

The blind adjudicators (Sonnet) used the source instructions with only paths and counts changed.

**Independent rescore** (source rescorer code, unchanged except that the thin rescorer loads the version-2 gold only if present). Differences from the main score: c1 33, hy 25, thin 18. All were settled by existing precedents:

- **Main correct, rescore wrong** (c1 32, hy 24, thin 17): rounding within the frozen comparison floor, blind-adjudicated layout or label matches, and the "not yet judged" month stated in warnings. The main score is kept, as in 1c, 1c axes and Experiment 3.
- **Main wrong, rescore correct** (1 each, on Q171 and Q124): the total was given in place of the complement and the asked part matches. Settled correct, the 1c axes and Experiment 3 precedent (`scores/settled*.json`).
- **Scorer change:** c1's scorer skips the S1 comparison, because S1 was not run. The outcome rules are unchanged.

## Run record

- **Model:** `gemini-3.8-flash` on every call, checked per call. Thinking at the default.
- **Compliance:** 300 of 300 sessions compliant.
  - Reruns: 7 sessions were non-compliant on the first try. Two wrote broken answer JSON; five made one unlogged tool call. All were compliant on the rerun.
  - Infrastructure: 6 sessions were cut off and rerun from scratch, one by a network error and five by a workspace restart.
  - The first pilot was set aside because of my relative-path bug.
- **Rate limit:** the API key's paid-tier-2 limit of 3 million input tokens per minute set the pace. The run took about 11 hours.
- **Estimated cost at list price:** $492 for kept sessions, plus about $13 for set-aside sessions.

| Setup | Cost | Mean tool uses per session |
| --- | --- | --- |
| S2 | $61 | 39 |
| S3 | $51 | 26 |
| S2thin | $72 | 83 |
| S3thin | $44 | 35 |
| NC | $131 | 95 |
| HY | $133 | 94 |

## Limits

- One synthetic world. Outside data so far is ACME only (44 questions), where results were mixed and depend on the reading of three questions.
- Two model families, one model each.
- Blind adjudicators are Sonnet, the same family as the Claude agents. Their instructions and inputs are blind to the model and setup.
