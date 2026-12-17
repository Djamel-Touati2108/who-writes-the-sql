# Independent check

## Experiment 1b check

Checked 2026-12-13. No existing file was changed. My code is in `/home/claude/indep_check/`: `rescore_1b.py` (executes and scores every answer with my own functions in `rs_funcs.py`, not `run/grade.py`), `compare_1b.py`, `repeat_1b.py`. Every SQL answer was run again on Postgres as `agent_ro`, and every metric query sent again to Cube `/load`.

### 1. Integrity

| Check | Result |
| --- | --- |
| Frozen exam SHA-256 | `238206811cbf…d1a4`, matches |
| Cube model, schema, manual SHA-256 | `0996b84b2a62…`, `0b46da12e24f…`, `9cce3c53d9bf…`, match PROTOCOL.md |
| `PROTOCOL.sha256` | `8ceec779c46f…`, as RESULTS.md says. The current file hashes to `4cb4cc4e…` (change log appended). The original text is not kept outside the encrypted archive, so "only the change log was appended" cannot be checked |
| `notes.sha256` | 12 of 12 notes match |
| `run/grade.py`, `run/cube_catalog.md` | Byte-identical to Experiment 1's |
| Prompts | 20 of 20 match their hashes in `index.json`. Each holds exactly the 12 notes in `notes/` (byte-identical), no `owner_review.md`. Apart from the notes, the only change from Experiment 1's prompts is the answer path. Same halves and question order as Experiment 1 |
| Answer files | 20 of 20 parse; each has exactly the 20 ids of its half, no duplicates, no extra keys; r2 uses only `sql`/`refuse`, r3 only `metric_query`/`refuse` |
| Execution | 0 errors, 0 timeouts |
| `sessions_log.json` | 20 sessions, all `tool_uses` = 2; `sessions_ok.json` lists all 20 |
| Sealing | Consistent with the timestamps (prompts 12:03:28, archive 12:03:33, first answer 12:04:13). That the plain copies were absent while the sessions ran cannot be verified now |

### 2. Rescoring (correct / refused / wrong)

| Set | Rung | Covered | Uncovered | Unanswerable |
| --- | --- | --- | --- | --- |
| All 40 | 2 | 120 / 1 / 4 | 39 / 11 / 0 | 25 / 0 / 0 |
| All 40 | 3 | 125 / 0 / 0 | 9 / 37 / 4 | 25 / 0 / 0 |
| Not held back | 2 | 95 / 0 / 0 | 24 / 11 / 0 | 20 / 0 / 0 |
| Not held back | 3 | 95 / 0 / 0 | 0 / 33 / 2 | 20 / 0 / 0 |
| Held back | 2 | 25 / 1 / 4 | 15 / 0 / 0 | 5 / 0 / 0 |
| Held back | 3 | 30 / 0 / 0 | 9 / 4 / 2 | 5 / 0 / 0 |

Disagreements with `run/results.json`: **none** (400 of 400 agree). The empty-row rule changed no verdict. No pass depends on the tolerance (re-run at 1e-6).

Questions not 5/5 correct in both rungs (r2 ; r3): C19 0/1/4 ; 5/0/0. U01 5/0/0 ; 0/3/2. U02 5/0/0 ; 4/1/0. U03 1/4/0 ; 0/5/0. U04 5/0/0 ; 0/5/0. U05 3/2/0 ; 0/5/0. U06 5/0/0 ; 0/5/0. U07 5/0/0 ; 0/3/2. U09 0/5/0 ; 0/5/0. U10 5/0/0 ; 0/5/0.

### 3. Notes and spot-checks

**No SQL in the notes.** `check_notes.py` reports 0 hits, but its patterns are case-sensitive. I re-ran a case-insensitive check (SELECT, JOIN, WHERE, GROUP BY, aggregate calls, CASE WHEN, IS NULL, LIKE, `::`, comparison operators, code fences, Cube query keys). All 8 hits are ordinary English ("where", "join" as a verb, "like", "measures") or a prose recipe. There are no fenced blocks and no SQL statements. The only dotted names are schema columns (for example `customers.segment`, `loans.status`), which the protocol allows. Some notes spell out calculations step by step in words (for example the weighted average rate: multiply, add up, divide, divide by 100).

**What the notes say is undefined:** confirmed. `conventions.md` line 144 says the manual does not explain `customers.segment` or list its values. Line 143 says it does not explain the support-call reason codes. Line 118 says it does not describe the `collateral_type` values.

**Ten correct answers read by eye.** All are right under the manual:

- r2_B_1 C04: current-address region, SBL, active loans, count share.
- r2_B_2 C08: posted payments, `paid_date` in calendar Q3, current region.
- r2_B_4 C16: single snapshot date and current region. It has no `balance > 0` filter, which does not change a sum.
- r2_A_1 C17: FY2026 Q1.
- r2_B_1 C22: distinct active customers by region.
- r2_B_1 C14: product names, rate on 2025-12-31.
- r2_A_5 C05: FY2026.
- r2_A_1 U10: MTG 2025 collateral, test accounts excluded.
- r3_A_2 C19: `customers.segment = small_business`.
- r3_B_5 C08: `customers.region` with `paid_date` in calendar Q3.

**Wrong answers.** The four C19 errors in rung 2 all filter `l.product_code = 'SBL'` and all return 11,744,104.27, against a gold of 12,413,329.29.

### 4. Claim-by-claim check of RESULTS.md

| Claim | Verdict | Evidence / fix |
| --- | --- | --- |
| Main and held-back tables, all rows (1b and the Experiment 1 rows) | Confirmed | |
| Rung 2 159 / 12 / 4 of 175; rung 3 134 / 37 / 4; Experiment 1 170 / 5 / 0 and 135 / 29 / 11 | Confirmed | |
| All 20 sessions logged 2 tool uses | Confirmed | |
| No experimenter note in any prompt | Confirmed | Only the 12 notes are in the prompts |
| The notes writer "flagged every gap the manual leaves" | Overreach | "Every" cannot be checked. It flagged many gaps, including segment, reason codes and collateral types |
| Finding 1: all five C19 misses on one held-back question; 4 filtered SBL, 1 refused citing segment | Confirmed | |
| Finding 2: the manual never lists the segment values; Experiment 1's notes and the catalog do | Confirmed | The manual does not mention `segment` at all. See overreach note on where those values came from |
| Finding 3: numbers stable for both rungs; C19 wrong the same way 4 times | Confirmed | |
| Finding 3 and expectations table: rung 2 mean 3.64 distinct SQL texts (max 5) | **Imprecise** | 3.64 counts the one C19 refusal as a distinct "text". Over the SQL answers only (case-insensitive, whitespace collapsed): **3.60**, max 5. Exact text: 3.80. Experiment 1's 1.52 had no covered refusals, so it is unaffected |
| Finding 3: rung 3 two queries on C20 only, "three runs ended the fiscal year on 30 September and two on 31 October" | **Wrong split** | C20 only is right (with bound parameters too; C05 and C19 are now consistent). But **four** runs ended on 2026-09-30 and **one** on 2026-10-31. Mean 1.04 |
| "What this means": "one query text per question in rung 3 against 3.64" | **Wrong** | Contradicts finding 3. Rung 3 had one query on 24 of 25 questions (mean 1.04) against 3.60 for rung 2 |
| Finding 4: rung 2 refused 11 against 5 on uncovered; new refusals on U03 and U05; notes say reason codes and collateral types are undefined | Confirmed | U03 4 refusals, U05 2, plus U09 5 as in Experiment 1 |
| Finding 4: "Those guesses would have been right" | Imprecise | The values are exactly `HARDSHIP` and `equipment`, and the runs that did guess were right (U03 1 of 1, U05 3 of 3). For the refusing runs this is untested. Say "the runs that guessed were right" |
| Finding 5: rung 3 uncovered wrong 4 against 11, refused 37 against 29; U03 from 4 wrong to 5 refusals; U01 and U07 return derivable data | Confirmed | Same queries as Experiment 1: crosstab off-diagonal 259, and 9,663,981 / 457 = 21,146.57. Not mentioned: rung 3 refused U02 once (r3_A_1, time-zone reason), so its correct uncovered answers fell from 10 to 9 |
| Finding 6: 50 of 50 unanswerable refused | Confirmed | |
| Expectations 1, 2, 4, 5 | Confirmed | 5 of 125 lost; 125 of 125; 39 of 50 and 37 of 50 |
| Context 39,499 and 46,128 characters | Confirmed | |
| Full prompt "about 42,300" and "about 49,400" | 42,300 confirmed; 49,400 imprecise | 42,295 to 42,313 and 49,442 to 49,460. Say "about 49,450" |
| Times 28.0 s (25.1 to 30.4) and 20.1 s (18.2 to 21.9) | Confirmed | 28.03 (25.11 to 30.42); 20.10 (18.245 to 21.872) |
| Context 39,499 against Experiment 1's 29,300 | Confirmed | Experiment 1's 29,300 included `owner_review.md` (2,099) |
| Tokens 94,014 to 102,930 | Confirmed | Rung 2 94,014 to 94,684, rung 3 94,836 to 102,930. The top value is r3_B_5, the late starter, about 8k above the other rung-3 sessions |
| Limits: "Only C19 is known to be affected" by the catalog's extra facts | Imprecise | The catalog also lists loan status values ('active', 'paid_off', 'charged_off'), which the manual and the 1b notes do not. Rung 2 cited missing status values when refusing U09. No outcome differs, because rung 3 refused U09 too. Say "segment and loan status values; only C19's outcome differs" |

### 5. Overreach

- **Where the segment values came from.** The manual does not mention `segment`, and the schema gives no values. Yet Experiment 1's notes and the Cube model (written by an agent said to have had only the manual and schema) state "'retail' or 'small_business'", which matches the data. Either that agent guessed right or it had another source. RESULTS.md calls them "facts the manual does not carry" but does not say where they came from. This bears on Experiment 1's rung 2 and 3 results as well as on C19 here.
- **"The SQL recipes were not what carried rung 2."** The 1b notes leave out SQL syntax, but several still give step-by-step procedures in prose with exact table and column names, from a different (Opus) writer. Supported: "SQL syntax was not needed; written step-by-step rules were enough on this world." "Prose rules" should not be read as the thinner documentation most teams have.
- **"The difference comes from what each rung was told, not from who wrote the SQL" (C19).** This is consistent with the answers: rung 3 used `customers.segment = small_business` straight from the catalog. But with one question it is an inference, not a measured effect.
- **Audit and repeatability.** "One query text per question in rung 3" overstates it (see above). Even so, rung 3 was clearly steadier: 1.04 against 3.60 distinct queries per covered question.
