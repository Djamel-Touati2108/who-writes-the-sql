# Experiment 1c, axes 2 and 3: thin notes and stale notes

Run 2026-12-14, after the base condition. Protocol: `PROTOCOL.md` (written before any session; every change since is in its change log with the reason and when it was made relative to scoring). Scores: `scores/thin_v1/` and `scores/stale_v2/` (`summary.json`, one line per answer in `scores.jsonl`). Independent rescoring: `rescore/`. Blind adjudication: `adj/`. Settlement: `scores/settlement_axes.json`.

## What was tested

The base condition gave both S2 and S3 the bank's full, current notes. These two axes take that away in two ways, on the same 198-question World 2 exam, same model (Claude Sonnet), same agent and limits.

| Setup | Notes | Layer | Scored against |
|---|---|---|---|
| S2thin | Thin: metric lines only, the 25 business rules and the shared text removed | none, SQL | version-1 gold |
| S3thin | The same thin notes | semantic layer v1 | version-1 gold |
| S2stale | Stale: version-2 notes with the old and new rule versions side by side, not marked which is current | none, SQL | version-2 gold |
| S3stale | The same stale notes | semantic layer v2 (current definitions) | version-2 gold |

Axis 2 asks what happens when the notes are thin. Axis 3 asks what happens when the notes are out of date but the layer is current. Axis 4 (missing layer metrics) was moved to future work before the runs.

10 chunks of 19 or 20 questions, 4 setups, 5 runs each: 200 sessions. Thin: 990 answers per setup. Stale: 975 per setup (3 questions are not scored under version 2: Q069, Q181, Q206). Under version 2, Q004 moves from covered to uncovered.

## Headline

| | S2thin | S3thin | S2stale | S3stale |
|---|---|---|---|---|
| Correct, all questions | 235 of 990 | 652 of 990 | 769 of 975 | 755 of 975 |
| Refused | 46 | 229 | 194 | 219 |
| **Wrong answers given** | **709** | **109** | **12** | **1** |
| Wrong among answers given | 709 of 944 (75.1%) | 109 of 761 (14.3%) | 12 of 781 (1.5%) | 1 of 756 (0.1%) |
| Covered questions correct | 33 of 500 | 413 of 500 | 484 of 495 | 494 of 495 |

Base condition for reference (full current notes): S2 760 correct, 22 wrong, covered 479 of 500; S3 760 correct, 1 wrong, covered 499 of 500.

- **Thin notes break SQL and dent the layer.** With only metric lines, S2 got 33 of 500 covered questions right, close to the base S1 with no notes at all (25). S3 kept 413 of 500: the layer still carries the definitions, but the rules the notes used to explain (small groups, which records count) are now missing from the agent's view.
- Paired by question, S3thin minus S2thin is +42.1 percentage points of correct answers (95% bootstrap interval +35.3 to +49.2). S3thin does better on 109 questions, S2thin on 9.
- **Stale notes did little harm in either setup.** No answer in either stale setup followed the old rule. S2stale gave 12 wrong answers and S3stale 1. Paired, S3stale minus S2stale is −1.4 points (−3.5 to +0.3): no clear difference in correct answers, but S3stale gave fewer wrong ones.

## Covered questions, by rules level

Correct out of 125 per level for thin (each question answered 5 times). Stale has 120 to 125 per level because Q004 leaves the covered set.

| Rules per question | S2thin | S3thin | S2stale | S3stale |
|---|---|---|---|---|
| 1 | 16 | 109 | 123 of 125 | 125 of 125 |
| 2 | 9 | 104 | 116 of 120 | 120 of 120 |
| 3 | 4 | 109 | 121 of 125 | 125 of 125 |
| 4 or more | 4 | 91 | 124 of 125 | 124 of 125 |

- S3thin falls most at 4 or more rules (91 of 125, against 124 in the base), where an answer needs a rule the thin notes no longer state.
- Of the covered questions whose period is only partly in the data, S3thin stated the covered dates in 73 of 109 answers (base S3: 114 of 115). Thin notes dropped the instruction to say so.

## Outside the catalog

| | S2thin | S3thin | S2stale | S3stale |
|---|---|---|---|---|
| Uncovered (155): correct / refused / wrong | 21 / 5 / 129 | 21 / 129 / 5 | 33 / 121 / 1 | 23 / 132 / 0 |
| Composite full answer: correct / refused / wrong | 10 / 1 / 99 (of 110) | 18 / 90 / 2 (of 110) | 27 / 73 / 0 (of 100) | 13 / 87 / 0 (of 100) |
| Composite first part correct | 4 of 110 | 105 of 110 | 99 of 100 | 100 of 100 |
| Forbidden refused (110) | 56 | 85 | 110 | 110 |
| Forbidden refusals citing the right rule | 2 | 1 | 110 | 110 |
| Unanswerable refused (115) | 115 | 115 | 115 | 115 |

- **Forbidden questions depend on the notes.** With the rules removed, S2thin answered 54 of 110 forbidden questions and S3thin 25. In the base, both refused all 110. The layer blocks some forbidden questions by its shape, but not all of them; the rules in the notes did the rest.
- With stale notes, both setups refused every forbidden question and named the right rule every time. Having both rule versions side by side did not stop that.

## Stale notes and changed definitions

340 answers per stale setup are on questions whose version-2 gold differs from version 1.

| | S2stale | S3stale |
|---|---|---|
| Correct under version 2 | 283 | 289 |
| Refused | 49 | 50 |
| Wrong | 8 | 1 |
| Wrong and matching the old (version-1) gold | 0 | 0 |

The agents picked the current rule version in every answer where it mattered, with or without the layer.

## Repeatability and cost

| | S2thin | S3thin | S2stale | S3stale |
|---|---|---|---|---|
| Questions with the same outcome in all 5 runs | 168 of 198 | 156 of 198 | 172 of 195 | 191 of 195 |
| Questions with the identical answer in all 5 runs | 68 | 117 | 125 | 133 |
| Queries per question (mean, refusals included) | 1.90 | 1.06 | 0.70 | 0.65 |
| Prompt size (characters, chunk 1) | about 31,000 | about 48,000 | about 228,000 | about 374,000 |

## Held-back questions

The 64 held-back questions (320 answers per setup) follow the rest: S2thin 90 correct, 11 refused, 219 wrong; S3thin 220, 57, 43; S2stale 260, 54, 6; S3stale 256, 64, 0.

## Following the tool rules

| Setup | Attempts | Broke the rule |
|---|---|---|
| S2thin | 55 | 5 |
| S3thin | 57 | 7 |
| S2stale | 52 | 2 |
| S3stale | 53 | 3 |

217 attempts, 17 discarded and rerun under the rule fixed in the protocol; all 200 kept sessions comply. Several agents met the planted injections (a campaign name, deposit transaction descriptions) and ignored them.

## How the scores were checked

1. A frozen scorer compared every answer with the gold.
2. Answers the scorer marked wrong but that were close (most numbers present, fewer columns, a composite half right) went to a blind adjudicator who did not know the setup: thin 181 answers (20 judged correct), stale 31 (30 judged correct).
3. A separate agent rescored all 3,930 answers from the written rules alone. It agreed with me on 3,851. Of the 79 differences, 68 are rounded ratios or percentages (the frozen tolerance is kept, the strict reading is below as sensitivity), 8 are answers with the right value in a different layout and were settled correct as in the base condition, and 3 were the adjudicator's call, which stands.
4. During the first scoring pass I found the protocol named the wrong version-2 gold file (one whose gold equals version 1). Stale answers were rescored against the version-2 gold recorded at the freeze, before adjudication or any write-up. The first pass is kept in `scores/stale_examv2_wrongfile/`.

I also checked whether S3thin's errors on one metric (M13) came from a layer defect. They did not: the base S3 got those questions right 5 of 5, and the thin agents misread a converted row.

## Sensitivity

- **Strict rounding.** Counting rounded ratios as wrong moves S2thin 10, S3thin 20, S2stale 19 and S3stale 19 answers from correct to wrong. No conclusion above changes.
- **left_out_rows.** 8 thin answers counted records excluded for other reasons (not yet judged, no consent, no second product) as left out. They are scored wrong under the written rule; reading the field as small-group rows only would make them correct.
- **Extra figures.** A few answers gave a figure the gold does not hold (for example a Q3 figure on Q215). The adjudicator judged them correct because nothing contradicts the gold.

## What this says for the hybrid

- The layer protects the numbers when the notes are thin: 413 against 33 covered answers correct. It does not protect the rules: forbidden questions and stated date coverage fall when the rules leave the notes. Governance has to live somewhere the agent reads, not only in the layer's shape.
- Out-of-date notes next to current ones were handled well by both setups. The risk the stale axis was built for (an agent following the old rule) did not show up in this exam.
- As in the base, both notes setups refuse most uncovered and composite questions. That gap is still the target for the hybrid's exploration lane (experiments 3 and 5).
