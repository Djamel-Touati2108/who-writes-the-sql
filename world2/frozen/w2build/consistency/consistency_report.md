# W5 consistency report, round 2: manual vs notes vs Cube model

Round 1 is kept as `consistency_report_round1.md`. No input was edited.

Inputs checked in this round:

- `business_manual.md`: rules R1 to R25, metrics M01 to M60.
- `notes/`: 86 files, including the new `general/metric-populations.md`.
- `model/`: 31 cubes and `meta.json`. New cubes: `charge_offs`, `recoveries`, `deposit_inflows`, `deposit_outflows`. The `record_parties` cube was replaced by 60 per-metric `r15_mNN_customers` measures.

## Method

**Manual changes since round 1.** I compared the revised manual with round 1. These are the changes:

- R2 now says a fee converts from its own currency_code.
- R6 now names M36 and M38 explicitly. This also settles round 1's side note on M37: fiscal grains are allowed for M37.
- 29 February birthdays fall on 1 March.
- New rule R25 (metric populations; 0 vs no row).
- R13: the averaged denominator counts every month-end in the period, including ones where the group has no balance.
- R15 is now population-based. For a count of customers, the customers behind a row are the customers counted in it.
- M17: a returning customer whose earlier loans all closed before 2023-11-01 counts as new.
- M41: "active deposit account" has the same meaning everywhere.

**Reading.** I read every general note and all 60 metric notes again, and every cube's SQL, measures and descriptions.

**Automated comparison.** I re-ran the per-metric comparison of allowed, forbidden and not-defined grains and dimensions across manual, notes and model. All 60 metrics still agree. The only three flags were the same parser false positives as in round 1: the M18 sentence "currency is not defined", the channel value "branch", and the campaign channel "in_branch".

**SQL tests.** I started a throwaway local PostgreSQL 16 instance with no bank data and tested two SQL patterns the model relies on:

- **Age band.** `date_part('year', age(...))` gives age 24 on 2025-02-28 and 25 on 2025-03-01 for someone born 2000-02-29. That matches the new 1 March rule.
- **R15 helper.** The pattern `(SELECT COUNT(DISTINCT p) FROM unnest(string_to_array(string_agg(CASE WHEN <population> THEN party_ids END, ','), ',')))` runs as an outer-level aggregate and returns the right distinct counts, including 0 for a group with no population records.

## Part A: round 1 findings rechecked

| ID | Topic | Round 1 severity | Status | Evidence now |
| --- | --- | --- | --- | --- |
| F01 | "Quarter/year" without "fiscal" = calendar (R7) | must fix | **fixed** | In 59 measure descriptions and in every time dimension description |
| F02 | Incomplete fiscal periods; FY2025 to FY2027 starts | must fix | **fixed** | Full fiscal calendar block in all 35 flow measures. It says FY2024 P1/Q1/FY and FY2026 P12/Q4/FY are incomplete |
| F03 | R15 helper ignored measure filters | must fix | **fixed** | `r15_mNN_customers` per metric, each filtered to that metric's population. For example: M07, M08 and M10 on active loans; M09 and M11 on all M01 loans; M41 and M43 on open with balance > 0; M30 and M31 on judged installments; M58/M59 on consented contacts and M60 on contacts without consent; M48 on deposit accounts; M35 and M39 on balance rows. Customer-count cubes use the customer itself. Matches the notes' R15 statements |
| F04 | Funding explanation for M48 | must fix | **fixed** | Section 1 funding text in the `loan_to_deposit` cube and M48 descriptions |
| F05 | Section 8 "data not held" | must fix | **fixed** | All 12 items in every fact cube description |
| F06 | R16 personal-column list | must fix | **fixed** | Full list in every fact cube description |
| F07 | Bank profile (14 branches, 9 provinces, ~60 officers, ~20,000 customers, cross-border USD clients) | minor | still open | Not in the model; in the notes (`bank-overview`) |
| F08 | Migration details | minor | still open (partly) | The model now says "carried-over" (section 8, M17). It still lacks real dates kept, accounts/loans closed before 2023-11-01 not carried, and history carried over |
| F09 | R4: an earlier orig_date/created_at used as an attribute is not a period | minor | still open | Not in the model. No such dimension is exposed |
| F10 | R20 read-only | minor | **fixed** | In every fact cube description |
| F11 | R21 full list | minor | **fixed** | All five text kinds listed in every fact cube description |
| F12 | days_past_due caveat only on M05 | minor | **fixed** | Now on M05 to M09 |
| F13 | Payment behaviour (SBL quarterly, no partial payments, unpaid/reversed rows, early payoff) | minor | still open | Not in model descriptions. Logic is correct |
| F14 | R3 email rule | minor | **fixed** | "email ending in @test.harbourline.ca" in all measures |
| F15 | R22 coverage (no gaps for segment/address, household/consent gaps, officer who left) | minor | still open | Not in the model. Logic is correct |
| F16 | "Combinations with no records are not rows" | minor | **fixed** | In every measure's R15 text |
| F17 | Fiscal structure (Q1 = P1 to P3, FY2024 Q4 = 14 weeks) | minor | **fixed** | In the fiscal calendar block |
| F18 | fx_rates coverage (from 2023-10-03, publication days only) | minor | **fixed** | In all money measures |
| F19 | Schema facts only in the notes (keys, unique indexes, no FK on fees.source_id, call_ts is timestamp without time zone) | minor | still open | Unchanged in `tables-*` and `medians-and-time-zone` |
| F20 | Profiled ranges in the notes (contact_date 2023-11-18 to 2026-09-12; call_ts range) | minor | still open | Unchanged in `tables-fees-and-service` |
| F21 | Product and province names only in the notes | minor | still open | Unchanged in `bank-overview` and `region` |
| F22 | Value lists for collateral types, fee types, call reasons and complaint categories, in both setups (same values) | minor | still open (consistent) | Unchanged in both |
| F23 | "Calendar week is not among the allowed grains" only in the model | minor | still open | Unchanged |
| F24 | Derived claims in the notes | minor | **fixed** | Removed: M34 can be negative, M22 + M23 = 100, ΔM40 vs M47, "only M53 uses households", "fully test or fully real", "very high M48 expected" (replaced by the manual's own funding text) |
| F25 | M48 description mentioned age band | minor | **fixed** | Now "segment on the snapshot date" only |
| F26 | Inner joins that could drop rows (officers, branches, products, addresses) | minor | **fixed** | All changed to LEFT JOIN |
| F27 | Grain bans enforced only by description | minor | still open | Snapshot cubes still offer quarter/year granularity; M35/M36/M38/M39 still offer day. Same reliance on instruction as the notes |
| F28 | Broken note link in `data-not-held` | minor | **fixed** | Now `grains-and-dimensions` |

Recheck tally: 17 fixed (all 6 must-fix among them), 11 still open (all minor), 0 got worse.

## Part B: new findings (fresh full pass)

| ID | Metric or rule | Manual says | Notes say | Model says | Kind | Severity |
| --- | --- | --- | --- | --- | --- | --- |
| G01 | M10 population (R25, R15) | M10 = active loans with at least one modification on or before the snapshot date. R25 names populations only for M07, M08, M09, M11, M18, M32, M33, M45 and M46 | `M10.md` gives no population. It has no R25 line and R15 says only "at least 10 distinct customers, any role, per row". A notes agent will most likely count R15 customers on the modified loans and leave out groups with no modified loans | Sets the population as all active loans "as R25 does for M07". So a group with active loans and no modified loans shows **0**, and R15 counts customers on all active loans (SQL: `m10` count gives 0; `r15_m10_customers` uses `balance > 0`) | notes vs model differ | must fix |
| G02 | M31 population for R15 | R14: a row whose installments are all unjudged has no missed count, which implies other rows show a count, even 0. R15 population not named | `M31.md` has R14 but no R15 or population line | Population = judged installments; a group with judged installments and none missed shows 0 | notes vs model differ | minor |
| G03 | M34 and M47 populations | R25 does not name them | M34: "customers on the records that enter the row". M47: nothing | "population: charge-offs and recoveries (credits and debits), so a group with either has a row" | added fact in model (derived) | minor |
| G04 | FY2027 | FY2027 starts 2026-11-01 (manual gives no explicit refusal) | Start date only | "FY2027 lies entirely after the data (R4: a question about it is refused)" | added fact in model (correct derivation from R4) | minor |
| G05 | R15 helper SQL inside Cube | n/a | n/a | Each `r15_mNN_customers` is a `number` measure built from a scalar subquery around an outer-level `string_agg`. It works in PostgreSQL (tested locally), but I couldn't test how Cube rewrites it, for example with the one_to_many `loan_collateral_types` join or with other measures in the same query. COUNT DISTINCT doesn't change if rows are duplicated, so the risk is low | model logic vs description (untested risk) | minor |

### Coverage of the round 2 manual changes

| Change | Notes | Model (text and SQL) |
| --- | --- | --- |
| R2: fee converts from its own currency | `money-and-fx`, `tables-fees-and-service`, M37, M38 | M37 and M38 descriptions; SQL uses `f.currency_code` |
| R6 names M36/M38; M37 allows fiscal grains | `fiscal-calendar`, M36 to M38 | Grains match; no fiscal dimensions in the M36/M38 cubes; fiscal dimensions present for M37 |
| 29 Feb birthday falls on 1 March | `history-intervals` | All age_band descriptions; Postgres `age()` behaves this way (tested) |
| R25 populations, 0 vs no row | `metric-populations` plus M07 to M09, M11, M18, M32, M33, M45, M46 | Descriptions match. SQL: M07, M08, M11 and M18 numerators use `CASE ... ELSE 0`; M32, M33, M45 and M46 have their own cubes, so no zero rows |
| R13: every month-end counts | `ratios-and-annualization`, M35, M39 | Description matches. 12 x numerator / sum of balances is unchanged by month-ends with no balance |
| R15 population-based | `small-groups` and every metric note (M10 and M31 not explicit, see G01 and G02) | Per-metric helpers (see F03) |
| M17 returning customers count as new | M17, `data-not-held` | M17 description. Logic is correct because loans closed before 2023-11-01 are not in the data |
| M41 "active deposit account" meaning everywhere | `tables-deposit`, M41 to M43, M49, M51, M52, M55 | M41 to M43, M49, M51 and M52 descriptions; SQL uses `status = 'open' AND balance > 0` everywhere |

### Model statements about computation only (not business facts, not counted)

- M35 and M39 are computed as 100 x 12 x numerator / sum of M01 over the period's month-ends.
- M25 uses `percentile_cont 0.5`.
- M30 and M31 return null when no installments are judged.
- "Query with timezone UTC (Cube's default)" on every time dimension.
- Fiscal quarter and fiscal period are grouped with fiscal_year.
- "This cube's measure r15_mNN_customers gives that count" and "a value of 0 means the group is not a row".
- Snapshot dates use day or month granularity.

## Totals

All rows that are open after round 2 (11 carried over from round 1 plus 5 new):

| Kind | must fix | minor | total |
| --- | --- | --- | --- |
| missing in notes | 0 | 0 | 0 |
| missing in model | 0 | 5 (F07, F08, F09, F13, F15) | 5 |
| added fact in notes | 0 | 3 (F19, F20, F21) | 3 |
| added fact in notes and model (consistent) | 0 | 1 (F22) | 1 |
| added fact in model | 0 | 3 (F23, G03, G04) | 3 |
| notes vs model differ | 1 (G01) | 1 (G02) | 2 |
| model logic vs description | 0 | 2 (F27, G05) | 2 |
| **all open** | **1** | **15** | **16** |

Round 1's 29 findings: 17 fixed (all 6 must-fix), 11 still open (all minor). No previously fixed point regressed. There are 5 new findings, 1 of them must fix.

## Verdict

The two setups now carry **essentially equal knowledge**.

**All three sources agree.** These match across manual, notes and model:

- metric definitions and counting dates
- grains and dimensions
- attribution and cut-offs
- R25 populations for the metrics the manual names
- R13 averaging, the R15 rules, section 8, R16, R20 and R21
- the fiscal calendar, including which fiscal periods are incomplete
- the funding background for M48

The model's SQL implements every definition it describes.

**One real gap is left (G01).** For M10 the model fixes a population (all active loans: 0 rows shown, R15 counted on active loans), but the manual doesn't name one and the notes say nothing. The two agents would likely give different rows. The fix is to settle M10's population in the manual (and preferably M31's), then state it the same way in `notes/metrics/M10.md` and the model.

**The open minor items don't change answers.** The model still lacks the bank-profile numbers and some data-behaviour and history facts. The notes still carry a few schema facts and profiled facts that aren't in the manual. None of these change a metric value, a grain or dimension decision, or a refusal.
