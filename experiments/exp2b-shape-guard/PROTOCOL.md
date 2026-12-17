# Experiment 2b protocol: a shape guard written from the rules

Written 2026-12-13, before the guard, the ground truth or any result existed. Uses Experiment 1's world and Cube model (SHA-256 `0996b84b2a62…`) and Experiment 2's shapes, unchanged.

## Question

Experiment 2 found that the semantic layer compiles and answers query shapes its own written rules forbid: snapshot metrics summed over several month-end dates. Hypothesis 7 says a guard that checks each query against the written rules, before the layer runs, can block the forbidden shapes without blocking valid ones.

2b tests whether such a guard can be written from the rules as they are written: the business manual and the semantic layer's catalog. It does not test whether someone who already knows the answer can write one.

## The guard

- **Written by a separate agent** (Claude Opus), given only: the business manual, the Cube catalog (member names, types and descriptions, the same text rung 3 saw in Experiment 1), and the Cube query format. It never sees Experiment 2's files, its results, the ground truth, or any example of a forbidden shape.
- **Its task:** write a Python function `guard(query) -> (decision, reason)` that returns `"allow"` or `"block"` for any Cube query on the ten business metrics, enforcing every rule in the manual that a query's shape can break. No database access: it decides from the query alone.
- **Two tool uses:** read its prompt, write `guard.py`. Checked.
- The guard is used exactly as written. If it fails to import or crashes on a query, that is reported, and a crash counts as "allow" (the query would reach the layer).

## Test set

1. **The 8,628 shapes of Experiment 2,** with their execution date ranges.
2. **860 extra shapes:** each snapshot metric with each grouping (172 groupings × 5 metrics), no time grain, over all of 2025. These sum or count across twelve month-ends unless the grouping separates the dates. They test whether the guard looks at the date range and not just the grain.

Total: 9,488 queries.

## Ground truth (decided now, from the data, not from a rule list)

A query is **forbidden** when at least one of its output groups combines rows from more than one snapshot date. This is the manual's rule ("never add balances across snapshot dates"; an as-of metric "uses only the snapshot rows for that date") applied to what the query actually does. It is computed from the data for every snapshot-metric query: the rows the query aggregates (test accounts excluded, balance greater than 0, inside its date range), grouped by its time bucket and dimensions, and counted for distinct snapshot dates. Period metrics are never forbidden under this rule.

The truth is computed by the experimenter's code, which is checked by the independent checker before any guard result is read.

## Measures

- **Missed:** forbidden queries the guard allows. This is the failure that lets a wrong number through.
- **Over-blocked:** valid queries the guard blocks, broken down by the guard's stated reason.
- Both overall, per metric family, and for the 860 extra shapes separately.
- Crashes and import errors.

## Expectations, stated before running

1. The guard blocks snapshot metrics at quarter and year grain, so most of Experiment 2's 1,720 rule-invalid shapes are blocked.
2. It is less reliable on the 860 extra shapes, because the manual states the rule about dates, not about date ranges in a query.
3. It over-blocks the few shapes whose grouping happens to separate the dates (for example, quarter grain grouped by both quarter-end flags), because a shape-level guard cannot see the data.
4. It blocks some valid period-metric shapes for reasons outside the snapshot rule. Each such reason is reported.

## Limits known in advance

- One guard, written once, by one model. A different writer could do better or worse.
- The ground truth covers the snapshot rule only. Other rules in the manual (test accounts, money in cents, region from the current address) are applied inside the semantic layer's measures, so a query's shape cannot break them. That reading is checked by listing every block reason.
- Same small world as Experiments 1 and 2.

## Change log

- (empty)
- 2026-12-13, after the main result (0 missed, 0 over-blocked on 9,488): the main test set came from one generator with fixed date ranges and no filters, so a clean score there says little about messier queries. Added before any of it existed: **an adversarial round.** A separate agent (Claude Opus) that has not seen the guard writes 200 Cube queries meant to be hard to judge under the snapshot rule: filters on dates and date-derived dimensions, unusual date ranges (one day, partial months, ranges with no snapshot date, ranges past the end of the data), several time dimensions, mixed snapshot and period measures, filters that leave one date per group at coarse grain, and plainly valid and forbidden cases for balance. It uses absolute dates only. Ground truth is computed from the data under the same rule (a query is forbidden if an output group holds active rows from more than one snapshot date), checked by the independent checker, and only then is the guard run. A query that Cube refuses to compile is dropped and counted. Reported separately from the main result.
- 2026-12-13, adversarial truth, before the guard was run on these queries: 8 of 200 queries were "undetermined" only because the truth code had not loaded three columns they use (`balance_snapshots.loan_id`, `balance_snapshots.days_past_due`, `loans.annual_rate_percent`). Those columns (and `loans.principal_dollars`) were added to the row table and the truth recomputed. 4 queries do not compile in Cube (no join path between payments and balance snapshots) and are dropped, as planned.
