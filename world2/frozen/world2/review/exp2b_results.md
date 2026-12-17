# Experiment 2b results: a shape guard written from the rules

Run 2026-12-13. Protocol: `PROTOCOL.md` (pre-registered SHA-256 `00c6ae042523…`; change log appended since). The adversarial round was added to the change log before its query writer was started; the file was written again later for a second log entry (the truth-code fix), so its timestamp is after the queries. Agent tool counts: `sessions_log.json`. Independent check: `independent_check.md` (all results reproduced with a separate harness). Guard: `guard.py` (SHA-256 `6258d65ad7fd…`), used exactly as written. Ground truth checked independently from Postgres before the guard was run, both times (`truth_check.md`, `adv/truth_check.md`).

## What was tested

Experiment 2 found that the semantic layer compiles and answers queries its own rules forbid: balance metrics added up over several month-end snapshots. Hypothesis 7 says a guard that checks each query against the written rules, before the layer runs, can stop those queries without stopping valid ones.

The guard was written by a separate agent (Claude Opus, 2 tool uses) from the business manual, the Cube catalog and the query format only. It never saw Experiment 2, the ground truth or any example of a forbidden query. It decides from the query alone, with no access to the data.

A query is forbidden when one of its output groups would combine active snapshot rows from more than one snapshot date. This was computed from the data for every query, not from a list of rules.

## Main result: 9,488 generated queries

| Queries | Forbidden | Missed by the guard | Valid | Blocked by mistake |
| --- | --- | --- | --- | --- |
| Experiment 2's 8,628 shapes | 1,710 | 0 | 6,918 | 0 |
| 860 extra: snapshot metric, no grain, all of 2025 | 860 | 0 | 0 | 0 |
| **Total** | **2,570** | **0** | **6,918** | **0** |

No crashes. (The guard turns any internal error on a snapshot query into a block; the independent checker called its inner check directly and found no errors and no fallback blocks.) The guard also allowed the 10 quarter-grain shapes whose grouping keeps one month-end per group. These are the cases the protocol expected it to block. It handles them because it does not apply a fixed rule like "no quarter grain". It lists the month-end dates a query can reach, groups them the way the query does, and blocks if any group holds two or more.

## Adversarial round: 200 hand-made queries

A separate agent (Claude Opus, 2 tool uses), which had not seen the guard, wrote 200 queries meant to fool it. They used filters on dates and date-derived dimensions, single days, partial months, ranges before or after the data, several time dimensions, and mixed measures. 4 did not compile in Cube and were dropped, leaving 196.

| Queries | Forbidden | Missed by the guard | Allowed | Blocked by mistake |
| --- | --- | --- | --- | --- |
| Adversarial | 94 | 0 | 102 | 9 (8.8%) |

All 9 mistakes were blocks, never a wrong number let through. They have two causes:

- **The guard does not know when the data starts (6 queries).** The manual gives the end of the data (30 September 2026) but not the start (31 January 2024). So the guard assumes month-ends exist before 2024. For example, it reads "fiscal Q1 2024" (November 2023 to January 2024) as three snapshot dates, when only one is in the data.
- **The query is allowed only because of what the data holds (3 queries).** Loans originated in September 2026 appear on one snapshot date only, because they are new. A query on a customer creation date matches no customer at all. A guard that sees only the query has to treat these as possibly multi-date; no better manual changes that.

Both causes come from deciding without the data. The first is also a gap in the manual: it gives no start date, and the guard assumed month-ends back to 1990. Stating the start date would help only if the guard were written to read it; that was not tested.

## Against the expectations stated before running

| Expectation | Outcome |
| --- | --- |
| 1. Most of Experiment 2's 1,720 rule-invalid shapes are blocked | All 1,710 that are forbidden by the data were blocked |
| 2. Less reliable on the 860 extras, since the manual states the rule about dates, not query ranges | Wrong: all 860 blocked |
| 3. It over-blocks shapes whose grouping separates the dates | Wrong: all 10 allowed |
| 4. It blocks some valid period-metric shapes for other reasons | Wrong: no period-metric query was blocked, in either round |

## What it shows

1. **For this rule, one agent wrote a working guard in one pass.** On 9,684 test queries it let no forbidden query through. This rests on one rule, one writer and one run, and the catalog the writer got already spells the rule out in query terms ("use granularity day or month only").
2. **The guard closes the hole Experiment 2 found.** The year query that returned a balance 7.5 times too high is blocked, with the reason named.
3. **Zero misses comes from a cautious design, and so do its mistakes.** The guard counts every month-end that could exist and ignores restrictions it cannot read, so it cannot let a multi-date query through while the snapshots are month-ends. The same design blocked 9 of the 102 allowed adversarial queries (8.8%): 6 because the manual does not give the data's start date, 3 because only the data shows they are single-date.
4. **Against the research plan's failure condition, the result is mixed.** The plan says Hypothesis 7 is wrong if the guard misses forbidden shapes or blocks valid ones. It missed none, so that side holds. It blocked 9 of the 102 allowed adversarial queries, so the second condition was met on the adversarial set. No pass mark was set in advance for how much over-blocking is acceptable.
5. **The rules still have to be written down well.** Where the manual was precise, the guard was exact; where it was silent (the start date), the guard was cautious.

## For the hybrid design

- The guard belongs in front of the governed lane. It costs no database call.
- A blocked query should come back to the agent with its reason, so the agent can ask for a single as-of date instead. This is how the hybrid should handle it.
- The manual needs the data's start date, and the guard should treat the data range as configuration, not as something it guesses.

## Limits

- **One rule.** The guard was tested on the snapshot rule only. The other rules a query's shape can break (allowed breakdowns, small groups, personal columns) come in World 2 and the security phase.
- **One guard, written once, by one model.** Other writers could do better or worse.
- **The guard is code an agent wrote.** In a real deployment it would need review and tests like any code. Here it was used exactly as written, which is the stricter test.
- **The adversarial queries came from one model.** People might find other blind spots.
- **Same small world** as Experiments 1 and 2.
