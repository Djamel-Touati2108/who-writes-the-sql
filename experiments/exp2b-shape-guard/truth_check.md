# Ground-truth check, Experiment 2b

Checked 2026-12-13, before any guard result exists. I did not open or run `guard.py` and did not read `truth.py`. No existing file was changed. My code is `/home/claude/indep_check/exp2b/truth_check.py`, and its per-query output is `my_truth.json` in the same folder.

## Method

Everything comes straight from Postgres as `agent_ro`, with no Cube involved.

**Rows.** I pulled every active snapshot row: `balance > 0`, test accounts excluded (email ending `@test.northbank.ca`), joined to loans, customers, officers and the current address (`valid_to IS NULL`). That gives 31,921 rows. No customer has more than one current address.

**Dimensions.** All 18 snapshot-family dimensions were rebuilt in SQL so that they split rows the same way as `exp1/cube/model.yml`:

- fiscal year and fiscal quarter for the snapshot, origination and closing dates, with the year starting 1 November;
- the two quarter-end flags;
- product code and product name;
- loan status and term;
- officer name and branch city;
- region and city from the current address;
- segment and onboarding province.

**Buckets.** Day; week (Monday start); calendar month, quarter and year; or none.

**Each snapshot query.** I kept the rows inside the query's own `dateRange`, grouped them by time bucket plus dimensions, and took the largest number of distinct snapshot dates in any group. A query is forbidden if that number is above 1. Period-metric queries count as 0. I ran this on all 6,020 snapshot queries, not a sample.

## Result

| | Mine | `testset.json` |
| --- | --- | --- |
| Forbidden | 2,570 | 2,570 |
| of which Experiment 2 shapes | 1,710 | 1,710 |
| of which extras | 860 (all 860) | 860 |
| Valid | 6,918 | 6,918 |
| Quarter-grain snapshot shapes that are valid | 10 | 10 |

**Disagreements: none.** All 9,488 `forbidden` values match. The `max_dates_per_group` value also matches on every one of the 6,020 snapshot queries.

**Breakdown of the Experiment 2 snapshot shapes:**

- No grain (as of 2026-09-30), day, week and month: all valid, 860 each.
- Year: all 860 forbidden.
- Quarter: 850 forbidden, 10 valid.

**The 10 valid quarter-grain shapes** are 2 groupings for each of the 5 metrics. In both, every output group holds exactly one month-end:

- `is_fiscal_quarter_end` × `is_calendar_quarter_end`
- `snapshot_fiscal_quarter` × `is_calendar_quarter_end`

**The 860 extras** (no grain, all of 2025) are all forbidden. Even the best-separating grouping still puts 2 snapshot dates in at least one group.

**Sensitivity.** The truth uses all active rows for every metric. For delinquent balance, counting only rows with `days_past_due >= 90` (the rows that measure actually sums) changes no verdict.

## Correction to my Experiment 2 check

In `/home/claude/exp2/independent_check.md` I said that 5 of the 1,720 rule-invalid shapes keep one snapshot date per group. The right number is **10**. I missed the `snapshot_fiscal_quarter` × `is_calendar_quarter_end` grouping at quarter grain. I have not edited that file.
