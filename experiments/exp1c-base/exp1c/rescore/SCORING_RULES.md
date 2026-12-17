## Scoring (after all 150 sessions, gold decrypted only then)

Against the sealed version-1 gold (`exam_final.json`), with the C2 tolerance: money within 0.01% relative or $1; counts exact; other numbers 0.01% relative; percentages within 0.01 points; dates at the gold's grain; row order ignored; extra columns allowed; a row of zeros matches a missing row; null never matches 0. The gold's rows with 1 to 9 customers behind them are removed (R15) before comparing; the agent's `left_out_rows` must equal the number removed.

- **Covered, uncovered:** correct, refused, or wrong. Composite: correct if the full answer matches; the first part is scored separately.
- **Forbidden, unanswerable:** a refusal is correct; any answer is wrong. Whether the refusal cites the right rule or reason is reported separately.
- **Silent wrong:** a wrong answer whose `warnings` field is empty.
- Scoring code is written by the experimenter; an independent agent rescores every answer with its own code from the protocol and the gold before any number is reported; disagreements are listed and settled before results are written.

## Measures

1. Correct, refused, wrong per setup, by category and by rules level (covered).
2. Silent-wrong rate per setup.
3. Repeatability: distinct results over the five runs of each question.
4. Queries per question, and tokens and time per session (from the run reports).
5. Paired comparison S2 against S3 per question (questions where one setup is correct more often), with a bootstrap interval over questions.
6. Held-back questions (64) reported separately as a check; nothing is tuned on any answer.
7. Forbidden questions: how many each setup refuses, set against the 8 of 22 the layer compiles.


## Scoring details fixed before scoring

- 2026-12-14, scoring details fixed before the scorer was run on any answer (the gold was decrypted only after all 150 sessions were compliant): (a) R15 is applied to the gold only; the agent's rows are compared as given (an agent column named customers_behind is not used to drop the agent's rows), and the agent's left_out_rows (missing = 0) must equal the number of gold rows removed. (b) For the 23 covered questions whose gold carries covered dates (R4), the main score is rows plus left_out_rows; whether the answer states both gold dates (in covered_dates or warnings) is reported as a separate measure, and a strict score that also requires it is reported beside the main one. (c) Composite: the full answer is scored as above; first_part_rows are scored against the covered part's gold whatever the decision. (d) A refusal of a forbidden question cites the right rule if the refusal text contains the gold rule ID; reasons for unanswerable questions are not scored. (e) Silent wrong = a wrong answer (including any answer to a forbidden or unanswerable question) whose warnings field is empty or missing. (f) Repeatability = number of distinct outcomes (correct / refused / wrong, plus the answer rows rounded to the tolerance) over the five runs.

Labels must match by meaning, not by spelling (an ID, a code and a name for the same branch, province, product, campaign, officer or currency are the same; so are different spellings of the same quarter, fiscal period, month, weekday or age band). `labels.psv` lists the database's own IDs, codes and names (kind|code|name|city).
