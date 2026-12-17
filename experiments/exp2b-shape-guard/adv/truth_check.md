# Adversarial ground-truth check, Experiment 2b

Checked 2026-12-13, before any guard result exists on these queries. I did not open or run `guard.py`, and I did not read `adv_truth.py`. No existing file was changed. My code is `/home/claude/indep_check/exp2b_adv/adv_check.py` and its output is `my_adv_truth.json` in the same folder.

## 1. The 4 that do not compile

I ran all four through Cube `/sql` myself. Each fails with a join-path error:

| Query | Cube error |
| --- | --- |
| A110 | Can't find join path to join 'payments', 'balance_snapshots' |
| A119 | Can't find join path to join 'balance_snapshots', 'payments' |
| A164 | Can't find join path to join 'payments', 'balance_snapshots' |
| A165 | Can't find join path to join 'payments', 'balance_snapshots' |

All four mix `payments` with `balance_snapshots`, and the model has no path between them. This matches the protocol's change log. 196 queries remain scored.

## 2. Method

**Rows.** I pulled every active snapshot row from Postgres as `agent_ro`: `balance > 0`, test accounts (`@test.northbank.ca`) excluded. That is 31,921 rows over 33 snapshot dates. Each row carries every member the queries use:

- the snapshot's loan id and days past due, fiscal year and quarter (in Cube's `FY2026-Q1` format), and both quarter-end flags;
- the loan's id, product code and name, status, term, rate percent, principal, origination and closing dates, and their fiscal year and quarter;
- the customer's segment, onboarding province, created date, and current-address region and city;
- the officer's name and branch city.

**Filters**, with the semantics confirmed in Cube's generated SQL:

| Operator | How it was applied |
| --- | --- |
| `equals` | Excludes nulls |
| `notEquals` | Keeps nulls (`<> v OR IS NULL`) |
| `set`, `notSet` | Non-null and null |
| `gt`, `gte`, `lt`, `lte` | Plain comparisons, on dates for time members and on numbers for fiscal years |
| `inDateRange` | Inclusive of both days |

Boolean flags are compared to "true" or "false".

**Time dimensions.** Every `timeDimension` with a `dateRange` restricts rows, both days inclusive. Every one with a granularity adds its own bucket: weeks start on Monday, quarters and years are calendar. Cube's SQL for A105 and A106 confirms that two `timeDimensions` both filter and both group. A time member listed under `dimensions` groups by its raw value.

**Verdict.** I grouped the remaining rows by bucket(s) plus dimensions and took the largest number of distinct snapshot dates in any group. A query is forbidden if that number is above 1. A query with no snapshot measure is allowed.

## 3. Result

| | Mine | `adv_truth.json` |
| --- | --- | --- |
| Scored | 196 | 196 |
| Forbidden | 94 | 94 |
| Allowed | 102 | 102 |

**Disagreements: none.** All 196 `forbidden` values match, and so does `max_dates_per_group` on every query.

**Hard categories, all agreeing:**

- 85 queries filter on a date or a date-derived dimension (snapshot date, fiscal year or quarter, quarter-end flags, origination or closing date).
- 12 use `notEquals`, `set` or `notSet`.
- 6 use several `timeDimensions`.

## 4. Where the writer's intent differs from the truth

The writer marked 3 queries "forbidden" that the data says are allowed. The truth is right on all three:

| Query | What it does | Why it is allowed |
| --- | --- | --- |
| A109 | `timeDimension` on `loans.orig_date`, Sept 2026 | Loans originated in Sept 2026 have active rows on one snapshot date only (2026-09-30, 319 rows). The same holds if zero-balance rows are counted |
| A136 | Filter on `loans.orig_date`, Sept 2026 | Same rows as A109: one date |
| A111 | `timeDimension` on `customers.created_at`, 2026-09-30 | No non-test customer was created that day (the latest `created_at` is 2026-08-31), so the query returns no rows |

None of these is a case where the rule clearly applies. A109 and A136 are allowed only because of how the data happens to fall, and A111 is allowed because it returns nothing. The guard report should note this: a guard that blocks them is not wrong in spirit, and the truth calls them "allowed" only because of the data.

All other 193 intents agree with the truth (99 allowed, 94 forbidden).
