# Independent check of Experiment 2

Checked 2026-12-13. No existing file was changed. My code is in `/home/claude/indep_check/exp2/`. None of it imports `enumerate.py`, `compare.py` or `sample.py`.

- `recount.py` counts the shapes from `meta.json` and the joins in `model.yml`.
- `compile_check.py` spot-compiles 50 shapes and executes all 1,720 rule-invalid shapes.
- `recompare.py` reruns the reference SQL and Cube and compares them.
- `plant.py` repeats the planted-error check.
- `adj.py` checks the unblinding.

Services were started with `start_services.sh`.

## 1. Shape count

My recount uses the dimensions from `meta.json` and the directed joins from `cube/model.yml`: loans to customers and officers; balance_snapshots to loans; payments to loans. It drops identifiers, primary keys, time dimensions and the three continuous amounts.

| Family | Dimensions | Groupings (1 + d + d(d-1)/2) | Per metric, 6 grains | Family, 6 grains | Family, 4 grains | Rule-invalid |
| --- | --- | --- | --- | --- | --- | --- |
| Snapshot (5 metrics) | 18 | 172 | 1,032 | 5,160 | 3,440 | 1,720 |
| Loans (4 metrics) | 14 | 106 | 636 | 2,544 | 1,696 | 0 |
| Collections (1 metric) | 17 | 154 | 924 | 924 | 616 | 0 |
| **Total** | | | | **8,628** | **5,752** | **1,720 (19.94%)** |

- Rule-valid: 6,908 with 6 grains, 4,892 with 4 grains. `shapes.json` agrees: 8,628 shapes, 0 duplicates, all marked compiled, 6,908 rule-valid. Every rule-invalid shape is a snapshot metric at quarter or year grain.
- The 6-grain count includes "no grain"; the 4-grain count (day, week, month, quarter) does not. This matches the research document's illustration: 22 groupings x 4 grains x 50 metrics = 4,400 (`hybrid-nlq/docs/01 …research document.md`, line 150).
- **Spot-compile:** 50 random shapes (my seed 4242: 27 snapshot, 16 loans, 7 collections; all six grains) compiled on `/sql`. The requested `date_trunc` grain appears in each SQL.
- **All 1,720 rule-invalid shapes executed by me on `/load`:** 1,720 returned rows, none errored, and every one returned at least one non-null value. The raw files only show compilation for all shapes and execution for the 43 in the sample. My run confirms the "returns a number for each" claim, which the raw files alone did not.

### A nuance in the rule-invalid count

The rule is fixed by grain. Five of the 1,720 shapes (one per snapshot metric) are quarter grain grouped by both `is_fiscal_quarter_end` and `is_calendar_quarter_end`. In data, each output group of those five holds exactly one snapshot date: every calendar quarter has one fiscal-quarter-end month, one calendar-quarter-end month and one other month. So those 5 do not add balances across dates. Another 170 quarter-grain shapes with one of the flags have some single-date groups. "1,720 break the manual" is exact for the pre-registered rule but overstates by 5 for the manual itself.

## 2. Sample recomparison

- The sample reproduces from seed 20261213. It holds 157 rule-valid shapes (82 snapshot, 75 period) and 43 rule-invalid. The expected invalid count at 19.9% is about 40.
- Reference prompts match their hashes in `index.json`. They contain the manual and schema only, with no mention of Cube or any member name. 200 answers: 166 SQL, 34 refusals. `ref/sessions_log.json` shows 4 sessions with 2 tool uses each.
- I re-ran all 166 reference SQL answers as `agent_ro` and all 200 Cube queries on `/load`. My comparator works row by row on the key columns, with typed keys (ISO date, boolean, decimal, lower-case text) and the protocol's tolerance and null-or-zero rule.

| | My result | `compare.json` |
| --- | --- | --- |
| Rule-valid | 157 match | 157 match |
| Rule-invalid | 34 refused, 9 match (SQL) | same |

**Disagreements: none.**

- **Group counts:** the median of 60 is Cube's group count, which includes groups whose value is null. 45 of the 157 matches have different group sets on the two sides and match through the null-or-zero rule (for example S040: 339 Cube groups, 105 reference groups). The median number of groups with a non-zero value on both sides is **48**. Every match has at least 1 such group; 4 matches rest on a single non-zero group.
- **Planted errors:** the script for this check is not in the folder. I re-ran it three ways:
  - 1% planted in the first non-zero Cube value: caught 154 of 157, the reported figure. The 3 misses are S032, S054 and S133, each with a value of 0.775.
  - 1% in the largest value: caught 157 of 157.
  - 1% in the smallest value: caught 148 of 157.
  - With the protocol tolerance, a 1% error escapes when the value is 1 or less, not "under 2".

## 3. Adjudication

| Check | Result |
| --- | --- |
| Items | 43 verdicts across 3 files, 43 unique ids, equal to the 43 rule-invalid sample shapes and to `key.json` |
| Unblinding | Recomputed from `key.json`: 0 differences from `verdicts_unblinded.json` |
| Blinding | The three prompts never mention Cube, engine or semantic layer. Side A was the engine on 15 of 43 items (B on 28), so not balanced, but still hidden |
| Engine wrong | 43 of 43 |
| Reference | refusal justified 34, wrong 9 |
| Defined | no 41, partly 2 (S034, S050: both quarter grain grouped by `is_fiscal_quarter_end`) |
| By metric | balance metrics 15 (outstanding 10, delinquent balance 5): all refused, all justified. Active loans 12, active customers 5, delinquency rate 11: 19 refused (justified), 9 answered and ruled wrong |
| The 9 answered | 6 active loans or customers, 3 delinquency rates (S010, S017, S034) |
| Split prompts | `prompt.txt` (101,597 characters) holds the same 43 items as `prompt_1..3` (15, 14, 14) |

- **Leading instruction:** the adjudicator prompt contains a line written by the experimenter that points at the very rule in question ("Pay attention to the manual's rule that balances are never added across snapshot dates…").
- **No logs:** there is no session log for the adjudicators, so their tool counts and the failed first run are not verifiable.

## 4. The example

| Figure | My result |
| --- | --- |
| Cube, outstanding balance, granularity year, 2025 | 1,396,148,738.20 |
| SQL, 2025-12-31, test accounts excluded | 186,071,571.35 (Cube single-date query gives the same) |
| Number of 2025 snapshot dates summed | 12 |
| Ratio | 7.503 |

The year figure is exactly the sum of the twelve month-end balances. For reference, the month-end balances in 2025 range from 64.0 M to 186.1 M (mean 116.3 M), and with test accounts the 2025-12-31 balance would be 271,090,614.28.

## 5. Claim-by-claim check of RESULTS.md

| Claim | Verdict | Evidence / fix |
| --- | --- | --- |
| Pre-registered PROTOCOL SHA-256 `a833e0538d27…`; model `0996b84b2a62…` | Confirmed | `PROTOCOL.sha256` matches. The current file hashes to `bf9f90dd…` (change log added). The appended-only claim cannot be checked |
| Count table (18 / 14 / 17 dimensions; 1,032 / 636 / 924; 5,160 / 2,544 / 924; 3,440 / 1,696 / 616; 8,628; 5,752) | Confirmed | |
| Every one of the 8,628 compiles | Confirmed | `shapes.json`, plus my 50 spot-compiles |
| 1,720 (19.9%) break the manual; Cube returns a number for each, with no warning | Confirmed for the rule; imprecise for "break the manual" | I executed all 1,720: all return values. But 5 of them (quarter grain grouped by both quarter-end flags) have one snapshot date per group. Say "1,720 are invalid under the pre-registered grain rule; 5 of them in fact keep one date per group" |
| 6,908 valid (4,892 under 4 grains) | Confirmed | |
| 4,400 from 50 metrics; 14 to 18 dimensions against 6 | Confirmed | Research document lines 150-152 |
| Sample: 157 valid all match; 43 invalid: 34 refused, 9 same answer | Confirmed | My own comparator agrees on all 200 |
| "The median comparison covered 60 groups" | Imprecise | 60 counts Cube's groups including null-valued ones. Groups with a non-zero value on both sides: median 48. 45 of 157 matches rely on the null-or-zero rule for one-sided groups |
| Planted 1% error caught 154 of 157; "3 misses were values under 2" | Imprecise | Reproducible only when the planted value is the first non-zero value in Cube's rows (no script in the folder). Largest value: 157 of 157; smallest: 148 of 157. A 1% error escapes the tolerance when the value is 1 or less (the misses are 0.775), not "under 2" |
| Adjudicator ruled Cube wrong on all 43; not defined 41, partly 2 | Confirmed | Unblinding checked |
| Balance metrics (15): reference refused all, adjudicator agreed | Confirmed | |
| "Count metrics (28 shapes)": 19 refused, all justified; 9 same query "counting loans or customers active at any month-end" | Imprecise | 11 of the 28 are delinquency rates, not counts. Of the 9, 3 are rates (S010, S017, S034). Say "count-based metrics (active loans, active customers, delinquency rate)" |
| Example: 1,396,148,738.20 vs 186,071,571.35, about 7.5 times | Confirmed | Ratio 7.503; 12 dates summed |
| "The only guard is one line in the catalog description of `snapshot_date`" | **Wrong** | The catalog also says it in the `balance_snapshots` cube description ("…use granularity month or day. Never aggregate across several snapshot dates"), and in the `snapshot_fiscal_year` and `snapshot_fiscal_quarter` descriptions. Experiment 1's notes (conventions §6) say it too. Fix: "The only guards are descriptions (the cube, `snapshot_date` and the fiscal dimensions); nothing in the model enforces them" |
| "The agents in Experiments 1 and 1b only avoided it because they read that line" | **Not supported** | No Experiment 1 or 1b question asked for a snapshot metric by quarter or year, and 0 rung-3 answers in either used a quarter or year grain or a fiscal grouping on snapshots. The agents never faced the choice |
| Expectation 2: "every one compiles and returns a number" | Confirmed by my run | Not shown by the raw files, which executed only the 43 sampled invalid shapes |
| Expectation 3: 100% valid match | Confirmed | |
| Finding 2: "Inside the rules, the layer was exact" | Overreach (mild) | Matched within 0.5% or 0.01, on a sample of 157 of 6,908 valid shapes. A clean 157 of 157 bounds the error rate at about 1.9% (95%, rule of three), not zero |
| Finding 3: "One shape in five breaks a written rule" | Confirmed (19.9%) | Under 6 grains; under the 4-grain rule it is 860 of 5,752 (15.0%) |
| Finding 4: "a third of the forbidden requests" on count metrics got the same wrong query | Confirmed (9 of 28 = 32%) | With the count/rate caveat above |
| "Cube has no built-in way to forbid a granularity for a measure" | Not verifiable as stated; likely imprecise | Cube's measures reference documents no setting that restricts granularities for a measure. But Cube's built-in `query_rewrite` configuration hook can inspect a query and throw an error to reject it (the access-control docs show examples that throw). The check could therefore sit inside Cube's config, not only in front of it. Say "Cube's data model has no declarative way to forbid a granularity for a measure; it takes custom code (for example in `query_rewrite`) or a check in front" |
| Four reference agents, Claude Opus, exactly two tools each | Tool counts confirmed | The model name is not in the log |
| Limits: first adjudication run failed and was redone by three fresh agents | Consistent, not verifiable | Prompt sizes fit the story (101,597 split into about 38k each), but there is no adjudicator session log. The protocol's change log records the 9 added items but not the split into three adjudicators (the protocol says "a separate Claude Opus agent") |
| Limits: adjudicator blind but Cube SQL has a recognizable style | Confirmed, incomplete | Also add the leading line in the adjudicator prompt (see 3) |

## 6. Overreach

- **The guard and the agents.** "The only guard is one line" is wrong (there are four descriptions and a note), and "the agents only avoided it because they read that line" has no support: the exams never asked a question where they could have made the mistake.
- **"Exact."** The 157 matches are within tolerance, and some groups exist on one side only, with null or zero values. "Matched within tolerance on all 157 sampled valid shapes" is what the data shows.
- **The adjudication** was steered toward the rule by a line in its prompt, and the 9 "same mistake" items rest on one model's reading of a request that the manual does not define. "Wrong" here means "undefined by the manual", which is a weaker claim than a wrong number.
- **"Cube has no built-in way…"** goes beyond what was checked. See the `query_rewrite` note.
- **"Every rule-invalid shape breaks the manual"** overstates by 5 shapes.
