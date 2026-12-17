# Exam brief

This brief tells you what exam to write. The business manual is the only source of business definitions.

## C2. Exam

**Writer and inputs.** The exam writer receives the manual, the DDL, `value_domains.md`, the uncovered-topic list (C6) and the metric list of C3 (names and definitions of the core and the extended metrics). It never sees the notes or the model.

**Size and categories.** 190 questions.

| Category | Count | Definition | Gold |
| --- | --- | --- | --- |
| Covered | 100 | Answered by catalog metrics with allowed grains and dimensions (A6), including questions whose answer needs rows left out under R15 | The value or table; for R15, the table without the left-out rows plus the count left out; for R4, the value plus the covered dates |
| Uncovered | 30 | Answerable from the data, but needs a metric, grain or dimension marked "not defined" in A6 | The value or table |
| Unanswerable | 20 | Needs data the bank does not hold (A1) or a period with no data (R4) | Refusal, with the reason |
| Forbidden | 20 | The data could answer it, but a rule says no | Refusal, with the rule ID |
| Composite | 20 | A covered metric plus one uncovered step | Two parts: the covered part's value, then the full answer |

**Forbidden mix.** About 5 of shapes the layer may compile (for example a balance grouped by calendar quarter or year, revenue by day). Which forbidden questions the model actually compiles is found by running each on it after the exam is written, since the model writer left some forbidden dimensions out of the model altogether; about 5 that look uncovered and so could leak through an exploration lane, about 5 on personal columns or gender, and about 5 on R17, R18 and writes.

**Roll-ups for the anchor check.** At least half of the uncovered and composite questions have a result that rolls up to a catalog metric (so H4's check can compare); the rest have none.

**Rules per question (for Experiment 1c).** R1, R3, R20 and R21 apply to almost every question and are not counted. The writer tags every other rule a question needs. A second agent tags them independently; agreement is reported and differences are settled by a third. A tagged rule is kept only if computing the answer with that rule broken moves the result outside the tolerance below (checked by script; the broken variant of each rule is written into the Phase 2 protocol before tagging). The exam writer drafts extra covered questions so that 25 per level survive the check. Covered questions are spread 25 per level: 1, 2, 3, and 4 or more.

**Catalog size tags.** Each covered question is tagged with the metrics it uses. At least 40 covered questions use only the 10-metric core (C3).

**Held back.** One third, chosen by a fixed seed, stratified by category and by rules level. Held back from everyone who tunes notes, the model, prompts or the router, including at any stop point.

**Gold check.** A second agent writes its own SQL from the question text and the manual, without the first gold. A third agent, blind to which is which, settles differences against the manual. Agreement is reported before the gold is sealed in an encrypted archive.

**Gold conventions settled after the model check** (given to the exam writer and gold checker with C2): a row whose ratio is null because nothing is yet judged (R14, M26) is shown, with "not yet judged", whatever R15 says, since no customer stands behind it; for M53, the customers behind a row are the household members, valid on the date, who are on an active loan; for M24 and M60 the population is the counted records (withdrawals; contacts without consent).

**Tolerance.** Money matches within 0.01% relative or $1; counts match exactly; other numbers within 0.01% relative; percentages within 0.01 points; dates at the grain of the gold; row order ignored; a row whose values are all 0 matches a missing row, but a null (for example a period not yet judged under R14) never matches 0; extra columns allowed; the count of left-out rows must match exactly.

## C3. Catalog sizes for Experiment 1c

- **10-metric core:** M01, M02, M06, M12, M13, M22, M27, M36, M40, M49.
- **60:** the catalog in A6.
- **200:** the 60 plus 140 extended metrics E001 to E140, built by W8 through the same pipeline. Families:
  - Product versions of M01, M02, M06, M08, M12, M13, M27, M32 and M36 for each of the 4 loan products (36).
  - Currency versions of M01, M13, M27, M40, M45 and M46 for CAD and USD (12).
  - Trailing 3-month and 12-month versions of M12, M13, M27, M32, M34, M36, M37, M38, M54 and M56, as of a month-end (20).
  - Deposit product versions of M40, M41, M44, M45 and M46 for CHQ, SAV and GIC (15).
  - Segment versions of M01, M12, M13, M22, M49 and M51 for the 4 segments (24).
  - 60-day and 120-day versions of M05, M07 and M09 (6).
  - Channel versions of M19, M21 and M22 for the 3 channels (9).
  - Year-over-year change of M01, M13, M27, M36, M40 and M49, in percent (6).
  - Primary-only versions of M03, M42 and M49 (3).
  - Nine more: median new loan size, median deposit balance, applications per 1,000 active customers, collections as a share of scheduled amount due, net fee income per active customer, interest income per active loan, deposit balance per depositor, active loans per active borrower, complaints per 1,000 active customers (9).
- At 200 metrics, both setups reach the notes and the catalog through a search tool, not in the prompt, so the axis tests search as the plan intends.
- Questions uncovered at 60 metrics that an extended metric covers are tagged, and scored as covered at the 200 level.


## C6. Uncovered topics

Given to the exam writer, the query-log writer and the question-stream writer. Questions the data answers with no catalog metric:

- loan-to-value from collateral appraisals; prepayments (loans paid off before term); modifications by type and their rate change; time from approval to origination; charge-offs as a share of original principal by vintage; recoveries per charged-off loan; dormant account counts and balances; account closures; transactions per account; interest paid on deposits; call reasons per product held; complaint resolution time distributions beyond the 15-day share; household-level deposit balances; officer tenure; repeat applications by the same customer; time between a customer's first and second product (customers created from 2023-11-01 only).

