# Independent check of Experiment 2b

Checked 2026-12-13. No existing file was changed. My harness is `/home/claude/indep_check/exp2b_guard/run_guard.py`. It loads `guard.py` from its path and calls `guard()` on deep copies of each query. It also calls the inner `_check_snapshot()` directly, because `guard()` catches every exception and turns it into a block. It scores against `testset.json` and `adv/adv_truth.json`. The ground truth for both sets was checked earlier (`truth_check.md`, `adv/truth_check.md`).

## 1. Rerun

| Check | Result |
| --- | --- |
| `guard.py` SHA-256 | `6258d65ad7fd3ee0…0c56`, matches `guard.sha256` and RESULTS.md |
| Main set (9,488) | 2,570 forbidden, all blocked. 6,918 valid, all allowed. **0 missed, 0 over-blocked** |
| Main set by source | Experiment 2: 1,710 blocked and 6,918 allowed. Extras: 860 blocked |
| The 10 valid quarter-grain shapes | All 10 allowed |
| Adversarial (196 scored) | 94 forbidden, all blocked. Of 102 allowed, 93 allowed and **9 blocked**. **0 missed** |
| Crashes | 0. No exception from `_check_snapshot` on any query, and no block with the guard's "could not be checked" message (its catch-all) |
| Agreement with the experimenter's result files | `guard_results.json` and `adv/adv_guard_results.json` give the same decision on every query |

## 2. The 9 over-blocks

| Query | Guard's dates in one group | Truth | Cause |
| --- | --- | --- | --- |
| A022 | 3 (2023-11-30, 2023-12-31, 2024-01-31) | 1 date | Data start unknown |
| A174 | 3 (same, by region) | 1 date | Data start unknown |
| A057 | 13 (from 2023-01-31) | 1 date | Data start unknown |
| A090 | 409 (from 1990-01-31) | 1 date | Data start unknown |
| A092 | 409 | 1 date | Data start unknown |
| A173 | 406 | No rows | Data start unknown |
| A109 | 441 (no snapshot restriction seen) | 1 date | Data-dependent: `loans.orig_date` range, September 2026 |
| A136 | 441 | 1 date | Data-dependent: `loans.orig_date` filter, September 2026 |
| A111 | 441 | No rows | Data-dependent: `customers.created_at` range with no customers |

Causes confirmed: **6 data start, 3 data-dependent**. The guard enumerates month-ends from 1990 up to 2026-09-30, and it ignores restrictions on non-snapshot members. In the data the first snapshot is 2024-01-31, and all 33 snapshot dates are month-ends.

## 3. Other checks

| Claim | Result |
| --- | --- |
| No period-metric query blocked | Confirmed. 0 of 3,468 in the main set. In the adversarial set, all 5 queries without a snapshot measure (A117, A120, A121, A166, A200) were allowed |
| Experiment 2's 7.5x year query is blocked | Confirmed. Outstanding balance, year grain, 2025 → block, "puts 12 snapshot dates (2025-01-31, 2025-02-28, ...) into one row…" |
| The manual states the end of the data but not the start | Confirmed. Manual line 16: "The data runs to 30 September 2026." No start is stated. The first snapshot in the data is 2024-01-31 |
| Guard writer: 2 tool uses | Confirmed. `sessions_log.json` shows `guard_writer`: 2 tool uses, model `opus` |
| Adversarial writer: 2 tool uses | **Not verifiable.** It is not in `sessions_log.json`, and the protocol change log does not state it either. It names the agent (Claude Opus) but gives no tool count. The claim appears only in RESULTS.md |
| Truth checked before the guard was run | Consistent with timestamps. Main set: `truth_check.md` at 13:25:27, `guard_results.json` at 13:25:42. Adversarial set: `adv/truth_check.md` at 13:34:20, `adv_guard_results.json` at 13:34:35 |
| Pre-registered PROTOCOL SHA-256 `00c6ae042523…` | Matches `PROTOCOL.sha256`. The current file hashes to `dc412a99…` (change log appended). "The adversarial entry was added before any adversarial query existed" cannot be checked: the file was last written at 13:32, after `adv/queries.json` (13:31) |
| 9,684 test queries (9,488 + 196) | Confirmed |
| Expectations table (1,710 blocked; all 860 blocked; all 10 allowed; no period block) | Confirmed |
| The guard "lists the month-end dates a query can reach, groups them the way the query does, and blocks if any group holds two or more" | Confirmed from the code |

## 4. Wrong or imprecise

| Where | Text | Verdict | Fix |
| --- | --- | --- | --- |
| Adversarial section | "A separate agent (Claude Opus, 2 tool uses)" | Not verifiable | No log records the adversarial writer's tool count. Add it to `sessions_log.json` or drop the count |
| What it shows, 3 | "9 of 196 adversarial allowed queries were blocked" | **Imprecise (mixed denominators)** | 9 of the 102 allowed adversarial queries were blocked (8.8%), which is 9 of all 196 |
| Over-block causes | "A query filtered on a customer creation date matches no customer at all" | Imprecise (minor) | A111 uses a `timeDimension` on `customers.created_at`, not a filter |
| Over-block causes | "one line stating where the data starts would remove it" | Imprecise | The guard hard-codes 1990 as the earliest year. A start date in the manual would remove these 6 only if the guard were written to use it. That is likely but untested |
| Main result | "No crashes" | Confirmed, but worth saying how | The guard turns any exception on a snapshot query into a block. A crash would show up as a block, not an allow. I checked the inner function directly: no exceptions |

## 5. Overreach

- **"A rule written in plain words can be turned into a working guard, by an agent, in one pass."** This is one rule, one writer and one run. The catalog the writer received also spells the rule out in query terms: "Use granularity day or month only", "A quarter holds 3 snapshot dates", "Never aggregate across several snapshot dates". The guard prompt itself framed the problem ("Cube will compile any combination…"). What the data supports: "For this one rule, one agent wrote a guard in one pass that missed nothing on 9,684 queries."
- **Why 0 missed.** The guard is built to over-count dates: it assumes month-ends back to 1990 and ignores any restriction it cannot read, such as filters on loans or customers. It cannot miss a forbidden query as long as snapshots fall only on month-ends up to 2026-09-30, which they do. The 0 is real, but it comes from a deliberately cautious design that will over-block whenever the data is narrower than the guard assumes. This test only probes that side with 102 allowed adversarial queries.
- **"The guard was only as good as the manual: precise where the manual was precise, cautious where it was silent."** This fits 6 of the 9 over-blocks. The other 3 do not come from the manual's silence: no shape-level guard could allow them without seeing the data.
- **"Its mistakes are cautious ones."** True on these 196 queries from one adversarial writer, which RESULTS.md lists as a limit.
