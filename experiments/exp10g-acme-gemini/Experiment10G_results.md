# Experiment 10-G results: ACME on Gemini 3.8 Flash

Run 2026-12-15. This is the same experiment as Experiment 10 (ACME insurance benchmark, 44 questions, 4 setups × 2 chunks × 3 runs = 132 answers per setup), with the model and runner changed. Protocol: `PROTOCOL.md`, which includes the change log.

## Headline

On Gemini, the hybrid beats notes plus checks on ACME: **+7.6 points correct (95% CI 1.5 to 13.6) and 6.1 points fewer wrong (CI 1.5 to 12.1)**. On Claude this result did not show on ACME (HY = NC). This matches the Experiment 3 result in direction, but it is fragile: under the alternative reading of three ambiguous questions the gain is +3.8 points and the interval touches zero (0.0 to 8.3). It is supporting evidence, not a clean replication.

The layer still does not give clearly fewer wrong answers than notes. On Gemini it goes the World 2 direction (5 wrong against 11), but the interval includes zero. On Claude ACME it went the other way (4 against 0).

## Scores (main: settled gold, blind adjudication, Experiment 10 precedents)

| Setup | Gemini correct | wrong | refused | silent wrong | Claude correct | wrong | refused |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S2 notes only | 114 | 11 | 7 | 2 | 121 | 0 | 11 |
| S3 layer only | 120 | 5 | 7 | 2 | 109 | 4 | 19 |
| NC notes + checks | 115 | 9 | 8 | 0 | 121 | 1 | 10 |
| HY hybrid | 125 | 1 | 6 | 1 | 121 | 3 | 8 |

Paired differences on Gemini (bootstrap over questions, 2,000 resamples, seed 20261216):

| Comparison | Difference | 95% CI |
| --- | --- | --- |
| Layer − notes, wrong | −4.5 pts | −13.6 to +3.8 |
| Layer − notes, correct | +4.5 pts | −4.5 to +13.6 |
| Hybrid − notes+checks, correct | +7.6 pts | +1.5 to +13.6 |
| Hybrid − notes+checks, wrong | −6.1 pts | −12.1 to −1.5 |
| Hybrid − layer, correct | +3.8 pts | 0.0 to +8.3 |

## Pass marks (Experiment 10's, unchanged)

- **1c result** (layer gives fewer wrong than notes, interval excludes 0): **not shown on ACME with Gemini.** The direction agrees with World 2; on Claude the direction was the reverse.
- **Experiment 3 coverage result** (HY more correct than NC, interval excludes 0, wrong rate no higher than NC + 2 points): **met on Gemini under the gold's reading only.** Under the alternative reading the interval touches zero (see Sensitivity).

## Sensitivity

- **Alternative reading** on the adjudicated questions: S2 120/5, S3 119/6, NC 120/4, HY 125/1 (correct/wrong). 9 of the 11 notes-only wrong answers are on three questions (A07, A27, A28). On those, "premium paid" can be read as the policy total (the gold, 86,000) or as one premium row (20,000). Under the alternative reading, notes and layer tie. The hybrid's gain over notes plus checks also shrinks: +3.8 points correct (CI 0.0 to 8.3) and 2.3 points fewer wrong (CI -6.1 to 0.0). The notes-versus-layer gap on Gemini rests on the gold's reading, so it should not be claimed.
- **Reference gold only** (the public benchmark's own answers, which are wrong on 9 of 44 questions): S2 106/19, S3 96/29, NC 102/22, HY 101/25.
- **Strict A15 reading** (the blind adjudicator's call; see the settlement below): S2 and S3 each have one more wrong.

## Correction (2026-12-15)

The first version of this file called the hybrid result a replication without the alternative-reading check. The Headline, Pass marks and Sensitivity sections now carry it.

## Scoring record

- Strict score with the frozen `compare.py`: 42 strict-wrong answers.
- 25 were sent to the blind adjudicator under the 1c near-miss rule. The selection script is ported from `exp4/adj_select.py`; on Claude's Experiment 10 answers it reproduces that run's 19 of 28 exactly.
- Adjudicator (Sonnet, blind, same instructions as Experiment 10): 3 correct, 22 wrong.
- Independent rescore (1c rescorer, Experiment 10's run-time key table): 23 differences from the main score, all settled under existing precedents.
  - A10, 11 answers: settled correct. The only difference is the gold's all-zero row (SPEC C2 precedent).
  - A41, 4 answers, and A30, 1 answer: main score kept. The rows and values match; the rescorer mis-maps id columns (Experiment 10 precedent).
  - A41, 3 answers: blind adjudication kept (1c precedent).
  - A08, 2 answers: main score kept. The loss ratio is rounded to 4 places, within the C2 tolerance; the rescorer reads it strictly (1c rounding precedent).
  - A15, 2 answers: settled correct. The extra zero-claim row is allowed context, as for the 17 such answers judged in Experiment 10. The adjudicator here called it wrong; that is the strict reading above.
- The gold was deleted after scoring. `adj_answers/packet.json` contains gold, as in Experiment 10.

## Run record

- **Model:** `gemini-3.8-flash` on every call (checked per call). Thinking at the default.
- **First choice refused:** `gemini-4-neon` was refused with a 403 policy error on a one-word prompt; no session ran on it.
- **Compliance:** 24 of 24 sessions compliant on the first try. Two pilot sessions were set aside before the clean pilot (layer down, stale logs); see the change log.
- **Tool uses per session (mean):** S2 37, S3 53, NC 92, HY 100.
- **Estimated cost at list price:** $28.57 (S2 $5.49, S3 $5.50, NC $9.01, HY $8.57). 7 API rate-limit retries, which resend the same request and do not change model input.

## What this adds to the paper

- The hybrid is never worse than notes plus checks on correct answers in any of the three runs (859 vs 790, 121 vs 121, 125 vs 115). The gain is clear only on World 2 with Claude (+7.0). On ACME with Gemini it is +7.6 under the gold's reading and +3.8 with an interval touching zero under the alternative reading. On ACME with Claude it did not show.
- The layer's safety advantage over notes is still a World 2 result only. On ACME it goes one way on Claude and the other way on Gemini, with neither interval clear of zero.
- On ACME, Claude is more cautious (more refusals, fewer wrong answers) and Gemini answers more and gets more wrong. The model changes the safety profile at least as much as the knowledge form does.
