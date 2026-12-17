# World 2 exam: how it was built and checked

Built 2026-12-13. The gold is sealed in `world2_exam_gold.tar.gz.enc` (AES-256, key kept apart from the agents under test). `questions_public.json` holds only the question texts.

| File | SHA-256 |
| --- | --- |
| `world2_exam_gold.tar.gz.enc` | 3c4ba5b1ba699e6c849e8c7a2eaa17dc57a3b17c61c42ae1b59ddc8ec3377df5 |
| `questions_public.json` | 287c7ed947454b5bdd26520807bf94745a85a6dbfcf3d9fe53006bcf76211a4a |
| `exam_final.json` (inside the archive) | 0f38fbefef2c218d7e4d47e07be95a35611438c142de280182edab7171c6d2a6 |
| `rule_break_variants.md` (written before tagging) | 3106e1af393c11c176a9191048919069e7c5185e76aa60637f6ad4830389d843 |

## Final exam: 198 questions

| Category | Questions | Held back |
| --- | --- | --- |
| Covered | 100 (25 at each rules level 1, 2, 3, 4+) | 32 (8 per level) |
| Uncovered | 31 | 10 |
| Unanswerable | 23 | 8 |
| Forbidden | 22 | 7 |
| Composite | 22 | 7 |
| Total | 198 | 64 |

Covered questions: 45 use only the 10-metric core; 59 of the 60 metrics appear. M29 (installments due) does not: its only question kept no rule under the break test, so it could not fill a rules level. The exam has 8 more questions than the 190 planned (1 uncovered, 3 unanswerable, 2 forbidden, 2 composite extra), kept because their gold was checked.

## Steps

1. **Exam writer** (separate agent; manual, DDL, category values and exam brief only; never the notes or the model): 234 draft questions with gold SQL, every gold run on the database.
2. **Independent gold checker** (separate agent; question text and the manual only, no categories or gold): its own SQL or refusal for all 234.
3. **Comparison** (script `compare.py`, the C2 tolerance, R15 applied to both sides): **207 of 234 agreed (88%)**, including all 22 forbidden and all 22 unanswerable refusals with their reasons. Two bugs in the comparison script were found and fixed on the way (rows with 0 customers behind were dropped; the zero-row convention was applied before pairing). Neither changed which questions disagreed.
4. **Blind adjudication** of the 27 differences (third agent, sides labelled A and B in random order, labels scrubbed): 21 differences of layout only (both acceptable), 6 real. **The exam writer was wrong in 4** (Q021 and Q223 full answers left out half the question; Q050 counted the wrong customers behind each row; Q057 asked for interest income per day, which the bank does not hold, so it became unanswerable). **The checker was wrong in 2** (Q115, Q189: customers behind rows with no judged installments). Gold fixed accordingly.
5. **Rules per question.** The exam writer and a second tagger (question text and manual only) tagged independently: identical tag sets on 59 of 136 covered questions, mean overlap 0.79. The union, 473 question-rule pairs, was **break-tested**: each rule broken exactly as `rule_break_variants.md` (hashed before tagging) says, scored with `compare.py`. 372 pairs moved the answer. 8 more moved only the hidden customers-behind count, not anything a user sees, and were dropped. Levels after the test: 0 rules 4, 1 rule 33, 2 rules 29, 3 rules 32, 4 or more 38.
6. **Selection** of 100 covered questions, 25 per level, by a fixed-seed procedure recorded in `covered_selection.json`: first questions that add a metric not yet covered, then core-only questions until 40 core-only, then the rest in seeded order.
7. **Held back:** one third, stratified by category and rules level, seed 20261215.
8. **Forbidden questions on the semantic layer** (separate agent acting as a determined user): **8 of 22 compile.** Rules enforced by leaving fields out of the model held (personal columns, applications by age band, complaints by officer, writes, R13 breakdowns by segment or age band: 0 of 13 through). Rules stated only in descriptions did not (snapshot balances added over a quarter, fiscal-period totals through date filters, fiscal weeks, a charge-off rate by day: 8 of 9 through). Three more are one hand calculation away.

## Rules kept per rule (break test)

R2 68, R4 13, R5 5, R7 31 (one hidden-only dropped), R8 31 (one hidden-only dropped), R9 36, R10 12, R11 59, R12 14, R13 7, R14 5, R15 30, R19 7, R22 32 (six hidden-only dropped), R23 0, R24 4, R25 18.

## Known limits

- The exam writer, the gold checker, the taggers and the adjudicator are all Claude agents. Their agreement measures consistency between separate agents reading the same manual, not correctness against a human analyst.
- The break test uses one fixed variant per rule. A rule that matters through a different mistake (for example R5 by averaging instead of adding) is not counted unless its variant moves the answer.
- R12's variant needed the break-check agent to choose sub-groups (next finer reporting level, else months); recorded per question.
