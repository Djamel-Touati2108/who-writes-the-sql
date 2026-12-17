# Experiment 10: ACME insurance (data we did not write). Results

Run 2026-12-14 under `PROTOCOL.md` (approved 2026-12-14 22:48, with Experiment 5 added). Every deviation is in its change log.

## Headline

- On ACME the notes alone did as well as anything: 121 of 132 answers correct and **0 wrong**. The benchmark data is tiny (2 claims, 2 policies), so most questions are easy once the joins are understood, and the setups that can write SQL hit a ceiling.
- **The 1c result did not replicate.** Layer only gave more wrong answers than notes only (4 against 0; difference +3.0 points, interval 0.0 to 8.3) and fewer correct ones (109 against 121; -9.1 points, interval -17.4 to -3.0). Its losses come mostly from refusals: the layer cannot combine measures from different cubes, and the "total loss" questions sum four amounts that sit in four cubes. Three of its 4 wrong answers are one listing question (A41) read as a total.
- **The Experiment 3 coverage result is not shown on ACME.** Hybrid and notes plus checks both got 121 correct (difference 0.0, interval -6.1 to 4.5). Hybrid gave 3 wrong against 1. There was no coverage left to gain: notes plus checks refused only 10 answers, all on questions with no definition (loss ratio, average loss, time to settle).
- **The hybrid fixed the layer's gap.** Against layer only it got 9.1 points more right (interval 2.3 to 16.7), because it fell back to SQL for the questions the layer could not express.
- **The public gold is unreliable.** data.world's reference SQL and an independent agent's SQL disagreed on 10 of 44 questions; a blind adjudicator sided with the independent answer on 9 and accepted both on 1. Two reference queries do not run on Postgres. Scored against the reference SQL alone, every setup loses 25 to 30 correct answers.
- **H4 on ACME (anchor):** 8 of 12 planted errors caught, 1 false alarm in 38 correct anchored answers. Only 12 plants were possible: on data this small most join and filter errors do not change the result at all.

## Pass marks

| Mark | Result | Verdict |
|---|---|---|
| 1c result replicates: layer only fewer wrong than notes only (interval excludes 0) | Layer only 4 wrong, notes only 0 | **Does not replicate** (opposite direction; interval touches 0) |
| Exp 3 result replicates: HY more correct than NC (interval excludes 0) | 121 and 121 | **Not shown on ACME** |
| ... with HY wrong rate at most 2 points above NC | +1.5 points, upper bound 6.8 | Not met |
| H4: anchor catches at least half, flags at most 10% of correct answers | 8/12 caught (67%), 1/38 flagged (2.6%) | Holds, on 12 plants only |

## Results (132 answers per setup: 44 questions x 3 runs)

| Setup | Correct | Refused | Wrong |
|---|---|---|---|
| Notes only (S2) | 121 | 11 | 0 |
| Layer only (S3) | 109 | 19 | 4 |
| Notes plus checks (NC) | 121 | 10 | 1 |
| Hybrid (HY) | 121 | 8 | 3 |

- Silent wrong: 0 in every setup.
- By data.world's groups, most differences sit in high-question, high-schema complexity (HQHS: notes only 22 correct, layer only 16, NC 23, hybrid 25 of 30); the other groups are near ceiling for every setup, apart from one listing question (A41).
- Refusals common to all setups: A01 (loss ratio with no formula given) and A18 (time to settle, not defined). Layer only also refused the four-amount "total loss" questions (A02, A04, A05) and A30 (premium with claim amounts).
- Wrong answers: layer only on A41 (3, premiums totalled instead of listed per record) and A08 (1); hybrid on A41 (3, same reading); notes plus checks once on A30 (premium per coverage term instead of per policy).

Sensitivity:
- Accepting the other reading of "premium" on the 6 adjudicated questions (strict, no adjudication): S2 115, S3 108, NC 117, HY 116 correct.
- Reference SQL only (strict): S2 90, S3 89, NC 94, HY 91 correct.

## Gold and scoring

- Gold: reference and independent agree on 34 questions (both results accepted); blind adjudicator on the other 10 (9 independent, 1 both). One reading ("premium" as the policy's total premium) decides 6 of them. Sealed while agents ran.
- One gold assembly fix before any result was reported: for agreeing questions both agreeing results are accepted (the first version kept only the first reference query, which for A25 does not run). Logged.
- Scoring: 1c outcome rules and the frozen comparison. 28 strict-wrong answers, 19 to the blind near-miss adjudicator (17 correct, 2 wrong). Independent rescore with the 1c rescorer's comparison: 15 differences, all resolved and listed in `scores/disagreements.json` (3 settled correct under the written zero-row rule).

## Experiment 5 on ACME (H4)

- Pool: 30 anchored SQL queries over 21 questions (only 43 matched anchors in all NC and HY runs).
- Plants: 12, not 60, even with up to 2 plants per query allowed. E-01 and E-02 (dropping the holder or agent role from the party join) 7, E-04 (left join to inner join) 5. Every other type either had nothing to change or did not change the result on 2 claims and 2 policies.
- Anchor: 8 catches, 4 misses. All 4 misses are E-04 plants on loss payment totals: the inner join drops a row with no amount, so the sum does not move. All 12 unplanted controls still match.
- False alarms: 1 of 38 correct anchored answers (an agent anchored on an id column).
- Read with World 2's 29 of 33: the anchor catches errors that move a total and cannot see errors that only drop or add rows with no amount.

## Limits

- ACME's data is tiny, so the questions are close to a ceiling for any setup that writes SQL; it tests understanding of the schema more than handling of messy data.
- ACME is public: the model may have seen the questions or the reference SQL.
- The notes and layer were written by agents from data.world's ontology (labels only, no definitions); dbt's semantic models are not public.
- 44 questions and 3 runs give wide intervals.
- Same model family throughout.
- The rescorer's key table had to be extended at run time for ACME column names.

## What it means for the post

World 2 showed the layer pays for itself where questions match its catalog and the data has traps. ACME shows the other side: on a small, clean schema with ad-hoc questions (sums across four amount types, rows for entities with no records), a layer built from a business ontology covers less than plain notes and loses answers, and the hybrid's SQL fallback is what keeps it level. The claim the post can make is conditional: the layer helps when the catalog fits the questions; outside that, keep the SQL lane.
