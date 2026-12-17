# Experiment 2 protocol: how many queries do ten metrics make, and are they right?

Written 2026-12-13, before any combination was counted or any query was run. Uses Experiment 1's world (Postgres database `lender`, manual SHA-256 `9cce3c53d9bf…`) and Cube model (SHA-256 `0996b84b2a62…`), unchanged.

## Question

The research document argues that a few metric definitions make thousands of distinct queries once people slice them: no grouping, one dimension or two, times the time grains, times the metrics. Its figure of 4,400 (50 metrics) was an illustration. Experiment 2 measures it on a real model:

1. How many distinct query shapes do the model's ten business metrics produce, and how many does the semantic layer compile?
2. How many of the compiled shapes are valid under the business manual?
3. On a random sample, does the semantic layer's answer match SQL written independently from the manual?

No model is under test as an agent here. The semantic layer is under test.

## Query shapes

A shape is one metric, plus a grouping, plus a time grain.

- **Metrics:** the ten in the manual, as the Cube model implements them. Snapshot metrics on `balance_snapshots`: outstanding balance, active loans, active customers, 90-day delinquency rate, 90-day delinquent balance. Period metrics: new loans (count), new loan volume and weighted average rate on `loans` (date `orig_date`), charge-offs on `loans` (date `closed_date`), collections on `payments` (date `paid_date`). Measures the manual does not define (`customer_count`, `collateral_item_count`, `appraised_value`, `call_count`) and helper measures are not counted.
- **Dimensions available to a metric:** every dimension in the metric's cube and in the cubes it can reach through the model's joins, except identifiers (`*_id`, `snapshot_key`), time dimensions (they are the grain), and continuous amounts (`principal_dollars`, `annual_rate_percent`, `days_past_due`).
- **Groupings:** none, any one dimension, or any two different dimensions.
- **Time grains:** none, day, week, month, quarter, year, on the metric's own date. The research document's rule used 4 grains (day, week, month, quarter). Both counts are reported.

## Compiled

A shape compiles if Cube's `/sql` endpoint returns SQL for it without an error, with the date range used for execution (below).

## Valid under the business rules (decided now, by rule)

The manual says balances are never added across snapshot dates, and an as-of metric uses the rows for one date. A snapshot-metric shape is valid only when every output row covers one snapshot date: grain day, week or month (one month-end per bucket), or no grain with a single as-of date. Snapshot metrics at grain quarter or year are invalid. Every period-metric shape is valid under this rule. The sample check (below) can find other invalid shapes; they are reported as found, not added to this rule.

## Execution settings

- Period metrics: calendar 2025 on the metric's own date. With a grain, one row per bucket; without one, 2025 as a whole.
- Snapshot metrics: without a grain, as of 2026-09-30 (one day). With a grain, snapshot dates in calendar 2025.
- Row limit 50,000.

## Sample check

1. Draw 200 compiled shapes uniformly at random (seed 20261213), invalid ones included.
2. Render each as a plain-language request, with the period and the output columns spelled out: the time bucket (the first day of each bucket), then each grouping in order, then the metric. Labels that only fix a format (for example fiscal quarters written as FY2026-Q1) are stated.
3. Four reference agents (Claude Opus subagents, 50 requests each) write one SQL query per request from the business manual and the schema only, or refuse when the manual does not define the request. Each gets its batch in one prompt file and may use exactly two tools: read the prompt, write the answer file. They never see the Cube model, its SQL or its results.
4. Both sides are executed (reference SQL as the read-only role `agent_ro`).
5. Comparison, row by row on the grouping keys: numbers within 0.5% or 0.01; dates compared as ISO dates; text case-insensitive; a group present on one side only counts as a match if its value is null or zero.
6. Outcomes per shape: **match**; **mismatch**; **reference refused**.
7. Every mismatch and refusal goes to an adjudicator: a separate Claude Opus agent that gets the manual, the request, both SQL texts and both results. It decides: semantic layer wrong, reference wrong, both wrong, or the manual does not define the request. It does not know which side is the semantic layer.

## Measures

- Shapes, compiled shapes, and rule-valid compiled shapes, per metric and in total, under both grain rules.
- In the sample: match rate overall, among rule-valid shapes and among rule-invalid shapes; adjudicated causes of every mismatch.

## Expectations, stated before running

1. Every shape compiles: about 8,600 with 6 grains.
2. About one fifth of compiled shapes (snapshot metrics at quarter or year grain) are invalid under the rules, and Cube returns a number for each of them.
3. In the sample, rule-valid shapes match at 95% or more. Rule-invalid shapes mismatch or the reference refuses.

## Limits known in advance

- The shape count depends on the dimension rule above. Other reasonable rules give other totals; the rule is fixed here so the count is reproducible.
- Filters are not counted, as in the research document.
- The experimenter wrote the world, the manual and the Cube model's acceptance tests. The Cube model itself was written by a separate agent in Experiment 1.
- Reference SQL can be wrong. That is why every disagreement is adjudicated.

## Change log

- (empty)
- 2026-12-13, after comparison, before adjudication: 9 rule-invalid shapes (count metrics at quarter or year grain) matched, because the reference writer wrote the same query as the engine. The protocol sends only mismatches and refusals to the adjudicator. These 9 are added to adjudication too, so every rule-invalid shape gets a verdict. The rule itself is not changed. Also found: a 1% error planted in one value of each rule-valid match is caught in 154 of 157; the 3 misses are values under 2, where 1% is below the 0.01 tolerance.
- 2026-12-13, adjudication: the single adjudicator agent stopped without writing anything, because its prompt (101,597 characters) was too long for one read. The same 43 items were split into three prompts of 14 to 15 items, otherwise identical, and judged by three fresh Claude Opus agents (2 tool uses each). The adjudicator prompt, written before any verdict, includes one line pointing to the manual's rule on adding balances across snapshot dates. Side order was shuffled per item with seed 7; the engine was side A on 15 of 43.
- The comparator sensitivity check is saved as `plant_check.py`.
- 2026-12-13, after Experiment 2b's ground truth was computed and checked: the number of rule-invalid shapes that keep one snapshot date per group is 10, not 5 (RESULTS.md corrected). The rule and the counts of 1,720 and 6,908 are unchanged.
