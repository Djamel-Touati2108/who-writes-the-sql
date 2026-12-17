# Experiment 2 results: ten metrics, 8,628 queries

Run 2026-12-13. Protocol: `PROTOCOL.md` (pre-registered SHA-256 `a833e0538d27…`; with the change log removed, the current file hashes to that value again). Independent check: `independent_check.md` (every headline total reproduced with separate code). World and Cube model as in Experiment 1 (model SHA-256 `0996b84b2a62…`). Raw files: `shapes.json` (every shape and its compile result), `sample.json`, `cube_results.json`, `ref/` (reference prompts and SQL), `compare.json`, `adj/` (adjudication).

## The count

A shape is one metric, plus no grouping, one dimension or two, plus a time grain. The dimensions available to each metric are those in its own cube and in the cubes it reaches through the model's joins, without identifiers, time dimensions and continuous amounts.

| Metric family | Metrics | Dimensions available | Shapes per metric (6 grains) | Shapes (6 grains) | Shapes (the document's 4 grains) |
| --- | --- | --- | --- | --- | --- |
| Snapshot (balance, active loans, active customers, delinquency rate, delinquent balance) | 5 | 18 | 1,032 | 5,160 | 3,440 |
| Loans (new loans, volume, weighted average rate, charge-offs) | 4 | 14 | 636 | 2,544 | 1,696 |
| Collections | 1 | 17 | 924 | 924 | 616 |
| **Total** | **10** | | | **8,628** | **5,752** |

- **Every one of the 8,628 shapes compiles.** Cube returned SQL for all of them, with no error.
- **1,720 of them (19.9%) are invalid under the rule fixed in the protocol.** They are the snapshot metrics at quarter or year grain. The manual says balances are never added across snapshot dates and an as-of metric uses one date, but a quarter holds three month-end snapshots and a year twelve. Cube compiles all of these shapes, and running each one returns a number with no error or warning (the independent checker ran all 1,720). The rule is slightly broad: in 10 of the 1,720 shapes (quarter grain grouped by both quarter-end flags, or by fiscal quarter and the calendar quarter-end flag) every group happens to cover one snapshot date (confirmed from the data in Experiment 2b). That leaves 6,908 shapes that are valid under the rule (4,892 under the research document's 4-grain rule, where invalid shapes are 15.0%).
- The research document's illustration was 4,400 queries from 50 metrics. Ten real metrics give 5,752 under the same rule, because the model exposes more dimensions than the illustration assumed (14 to 18, against 6).

## Are the answers right? A sample of 200

200 shapes were drawn at random from the 8,628, and each was written as a plain-language request. Four reference agents (Claude Opus) wrote SQL for them from the manual and the schema alone, never seeing the Cube model. Each used exactly two tools. Both sides were run and compared group by group.

| Shapes in the sample | Count | Cube matched the independent SQL | Reference refused | Same wrong answer on both sides |
| --- | --- | --- | --- | --- |
| Valid under the rules | 157 | 157 | 0 | 0 |
| Invalid under the rules | 43 | 0 counted as right | 34 | 9 |

- **Every valid shape matched: 157 of 157,** within the tolerance (0.5% or 0.01). Each comparison covered a median of 48 groups with a non-zero value on both sides. 45 of the 157 matches rely on the rule that a group present on one side only is fine when its value is null or zero (Cube returns such empty groups). 157 of 157 on a random sample puts the error rate among valid shapes below about 2%, not at zero.
- **The comparator can fail.** A 1% error planted in the first non-zero value of each match was caught in 154 of 157 (`plant_check.py`). The 3 misses are values of 0.775, where 1% is below the 0.01 tolerance.
- **Every invalid shape went to independent adjudicators** (three fresh Claude Opus agents, after a first single agent failed on prompt length; see the protocol change log). They got the manual, the request and both answers, unlabelled, plus one line pointing to the manual's snapshot rule. They ruled Cube's answer wrong on all 43, and said the manual does not define 41 of the requests (2 partly).
  - **Balance metrics (15 shapes):** the reference refused all 15, and the adjudicator agreed each time. Cube added up the month-end balances.
  - **Count-based metrics (28 shapes: active loans, active customers and the delinquency rate):** the reference refused 19, all justified. For the other 9 it wrote the same query as Cube, counting loans or customers active at any month-end of the quarter or year, and the adjudicator ruled both wrong. Counting distinct loans does not add up money, so the number looks plausible, but the manual does not define it. "Wrong" here means the request has no defined answer, which is weaker than a wrong number.

### What a forbidden shape returns

Asked for outstanding balance by year for 2025, Cube returns $1,396,148,738.20. The balance on 31 December 2025, the last snapshot of the year, is $186,071,571.35. The first figure is the twelve month-end balances added together, about 7.5 times the real balance. Nothing in the result says so. The only guards are descriptions: the warning appears in the `balance_snapshots` cube description and in the descriptions of `snapshot_date`, `snapshot_fiscal_year` and `snapshot_fiscal_quarter`. The model itself accepts the query. No exam question in Experiments 1 and 1b asked for a snapshot metric by quarter or year, so those agents never faced this choice.

## Against the expectations stated before running

| Expectation | Outcome |
| --- | --- |
| 1. Every shape compiles, about 8,600 | Yes: 8,628 of 8,628 |
| 2. About a fifth (snapshot metrics at quarter or year) invalid, and Cube returns a number for each | Yes: 1,720 (19.9%), every one compiles, and every one returned a number when the independent checker ran them |
| 3. Valid shapes match at 95% or more; invalid ones mismatch or the reference refuses | Valid: 100% (157 of 157). Invalid: the reference refused 34; on 9 it made the same mistake as Cube |

## What it shows

1. **The combinatorial argument holds and was conservative.** Ten metric definitions in a small model produce thousands of distinct queries. Nobody writes and tests that many SQL statements by hand.
2. **Inside the rules, the layer agreed with independent SQL every time it was tested.** All 157 valid shapes in the sample matched, which puts the error rate among valid shapes below about 2%.
3. **A semantic layer compiles what it is not told to forbid.** One shape in five (15% under the 4-grain rule) breaks a written rule, and the layer answers anyway, with a confident wrong number for balances. "Governed" holds only as far as the model encodes the rules as constraints, not as descriptions.
4. **Independent SQL writers hit the same edge.** On count metrics, a third of the forbidden requests got the same wrong query from the reference writers. The rule is easy to apply to money and easy to miss for counts.

## For the hybrid design

- The governed lane needs shape-level rules, not just descriptions. For example: snapshot measures may only run at day, week or month grain, or on one as-of date. Cube's measure settings have no declarative option for this. It takes custom code (Cube's `query_rewrite` hook can reject a query) or a check in front of the layer.
- The same check covers the exploration lane, because the agents writing SQL made the same mistake.

## Limits

- **The shape count depends on the dimension rule,** fixed in the protocol before counting. Filters are not counted.
- **Same small world and model as Experiment 1.** The experimenter wrote the world and the manual; the Cube model and the reference SQL were written by separate agents.
- **Adjudication was by one model** (Claude Opus), not a person. It was blind to which side was Cube, but Cube's generated SQL has a recognizable style.
- **The 9 matching invalid shapes were added to adjudication after the comparison.** This is logged in the protocol; the rule did not change.
- **The first adjudication run failed** because its prompt was too long for one read, and nothing was written. The prompt was split into three parts with the same items, and the work redone by three fresh agents. Their session counts (2 tool uses each) are in `adj/sessions_log.json`.
- **The adjudicator prompt pointed to the snapshot rule,** a leading line written by the experimenter before any verdict. The engine was side A on 15 of 43 items, so side order was not balanced.
