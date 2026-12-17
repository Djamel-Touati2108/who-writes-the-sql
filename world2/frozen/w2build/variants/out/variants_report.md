# Notes variants (Experiment 1c): what was built

Built by W9 in `out/` from `inputs/`. All scripts are in `out/scripts/` (plus `out/thin.py`) and rebuild every variant from the inputs:

```
cd out/scripts
python3 build_recipes_notes.py      # out/prose_v1, out/recipes_v1
python3 check_recipes.py            # out/recipes_check.json (reads the recipes back from out/recipes_v1)
python3 build_stale.py              # out/stale_v2, out/stale_v2_model, out/stale_manifest.json
cd .. && python3 thin.py ../inputs/business_manual_v1.md ../inputs/model_v1 thin_v1 thin_v1_model
```

## Variants and file counts

| Variant | Folder | Files | Built from | Gold |
| --- | --- | --- | --- | --- |
| With SQL recipes | `out/recipes_v1/` | 86 (index, 25 general, 60 metric notes; the 60 metric notes carry a recipe) | notes_v1 | version 1 |
| Prose | `out/prose_v1/` | 86 (identical to notes_v1, checked with `diff -r`) | notes_v1 | version 1 |
| Prose with a stale duplicate (notes) | `out/stale_v2/` | 86 | notes_v2 | version 2 |
| Prose with a stale duplicate (model) | `out/stale_v2_model/` | 31 YAML | model_v2 (final) | version 2 |
| Thin (notes) | `out/thin_v1/` | 60 (metrics only) | business_manual_v1 metric rows | version 1 |
| Thin (model) | `out/thin_v1_model/` | 31 YAML | model_v1 (final) with business_manual_v1 metric rows | version 1 |

The model-based variants (stale_v2_model, thin_v1_model) are built from the final models now in `inputs/model_v1/` and `inputs/model_v2/` (v1 with the "Not defined"/"Forbidden" sentence in every cube description; v2 with that sentence, the M37 statement and the deposit_inflows and deposit_flows predicate change). The recipes and prose levels use model_v1 unchanged on the Cube side; nothing was built for them there.

## 1. SQL recipes (`out/recipes_v1/`)

Each metric note M01 to M60 ends with a new `## SQL recipe` section: one standalone Postgres query, written from business_manual_v1, that applies every version-1 rule the metric is subject to: R1 and R2 conversion per row at the day rate (latest earlier rate when none), R3 test customers out, R4 origination, opening and new-customer metrics from 2023-11-01, R5 one row per snapshot date, R8 current region, R9 segment and age band on the counting date (29 February birthdays fall on 1 March), R10 officer's branch on orig_date, R11 primary customer for amounts and counts of records and own attributes for customer counts, R12 ratio of totals, R13 (1200 x numerator / sum of the period's month-end balances, which equals the annualized numerator over the average of every month-end), R14 cut-off 2026-08-31, R19 consent on the contact date, R22 half-open history intervals, R23 median by percentile_cont, R24 call date, R25 zero versus no row, and R15.

Placeholders (same five in every recipe):

- `{{period_start}}`, `{{period_end}}`: inclusive dates. For fiscal grains, the fiscal years' first and last dates from `fiscal_calendar`, cut to the data.
- `{{grain}}`: `day`, `month`, `quarter`, `year`, `fiscal_period`, `fiscal_quarter`, `fiscal_year` or `total`. Each note says which grains its metric allows (snapshot metrics: `day` or `month`, one row per month-end; M35 and M39: calendar month, quarter, year; M36 and M38: no fiscal grain; M55: month only).
- `{{dimension}}`: `none` or one dimension column the recipe lists (only the dimensions the manual allows for that metric are listed: no age band for M19 to M26, no segment or age band for M35 and M39, no currency for M18, none for M53).
- `{{filter}}`: `TRUE` or a condition on the same columns.

Output columns: `period`, `dim_value`, `value`, `n_customers` (the R15 count: distinct customers in any role on the records of the metric's population, the denominator's population for a ratio, the counted customers for a customer count) and `r15_left_out` (true for 1 to 9 customers; the value is then hidden). Rows whose installments or approvals are all unjudged (M26, M30, M31) come back with no value and `n_customers` 0, so the answer can say they are not yet judged.

### Check against the probe set (`out/recipes_check.json`)

`check_recipes.py` reads the SQL back out of the notes (so the check covers the exact text the notes carry), instantiates the recipe of each probe's metric with the probe's period (fiscal years cut to the probe range), grain, dimension and filters, replaces the R15 output select by the raw result (so values of rows R15 hides are compared too), and compares every row with the probe's independent SQL value (`mine`) and its R15 customer count (`n_customers`).

- Tolerances: money within 0.01% or $1, counts exact, percentages within 0.01 points, other numbers (averages, medians, calls per 1,000) within 0.01 or 0.01%, R15 customer counts exact.
- Result: **238 of 238 probes match; 60 of 60 recipes match all their probes.** 2,964 probe rows compared on value and R15 count, plus 41 rows the independent SQL has no row for (R25) confirmed absent; no extra rows. Nothing needed explaining away.
- The harness was checked for sensitivity: altering a threshold (M05 30 to 31 days, M30 5 to 4 days) or the M53 membership logic makes the affected probes fail.
- Slowest probe: about 14 seconds; the full run takes about 70 seconds with 6 parallel connections.

Probe coverage is uneven (2 to 8 probes per metric), so a recipe is checked only on the grains and dimensions its probes use. Recipe paths not probed for a metric (for example M37 by age band) use the same building blocks that other probes exercise.

## 2. Prose (`out/prose_v1/`)

A plain copy of notes_v1.

## 3. Prose with a stale duplicate (`out/stale_v2/`, `out/stale_v2_model/`)

Rebuilt for equal density. For each rule change C1 to C10 there is one old passage: the version-1 wording of the rule. It is placed once in each metric note the change affects and once in that metric's measure description, plus once in the general rule note and once in one cube-level description (the cube holding the change's first affected metric). The passage text is word-for-word the same in both setups; only the markdown wrapping differs (a `- ` bullet in metric notes, a bold rule id or a bullet in the general note). Everything else is version 2: notes_v2 with lines added, and model_v2 with only `description` values changed (the script asserts that the YAML minus descriptions equals model_v2, so all SQL is version 2). No marker says which text is current.

Placement: next to the version-2 passage on the same rule (in a metric note, the "Rules that apply" bullet naming the rule; in a description, the clause naming the rule, or else the clause on its subject, such as "branch" for R10). The old passage goes before the new one for C1, C3, C5, C7 and C9 and after it for C2, C4, C6, C8 and C10, the same in both setups.

The old passages (verbatim from business_manual_v1, markdown removed, except C2):

- C1 (R3): R3. Test customers are those whose email ends in @test.harbourline.ca.
- C2 (R2): R2. Interest accruals, fees, charge-offs and recoveries use the rate on the date they are counted by; if there is no rate on that date, use the latest earlier rate.
- C3 (R15): R15. No result may show a row with fewer than 10 distinct customers behind it. Rows with 1 to 9 customers are left out, and the answer says how many rows were left out.
- C4 (R17): R17. Application metrics (M19 to M26) are never broken down or filtered by age band.
- C5 (R13): R13. Net charge-off rate and portfolio yield are reported only by calendar month, quarter or year, and are not broken down by segment or age band. They are annualized: multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data. Their denominator is the average outstanding loan balance over those month-end snapshots, counting every one of them, including those on which the group has no balance.
- C6 (R19): R19. Campaign metrics count only contacts made while the customer had valid consent on the contact date. Contacts without valid consent are consent breaches and count only in M60.
- C7 (R14): R14. An installment is missed if no posted payment for it is made on or before due_date plus 30 days. Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics.
- C8 (R8): R8. A customer's region is the province of their current address (the row whose valid_to is null). province_at_onboarding is history.
- C9 (R10): R10. A loan's branch is the branch its officer belonged to on the loan's orig_date. booking_branch_id is a regulatory field and is not "branch".
- C10 (R16): R16. Officer names come from the staff directory and are not personal columns under R16.

C2 has no explicit version-1 sentence: in version 1 accruals, fees, charge-offs and recoveries fell under "Any other amount uses the rate on the date it is counted by", which version 2 keeps for other amounts. Its passage is the version-2 sentence with only the C2 edit undone.

Which metrics a change affects (from the manual's rules and dimension table): C1 and C3 every metric; C2 the metrics built on accruals, fees, charge-offs or recoveries; C4 M15 and M16; C5 M35 and M39; C6 M58 to M60; C7 M30 and M31; C8 every metric with a region dimension (all but M53); C9 every metric with a loan branch dimension; C10 every metric with an officer dimension.

Counts (each side: affected metrics plus one general note or one cube description):

| Change | Rule | Affected metrics | General note | Cube | Notes | Model |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | R3 | 60 (M01 to M60) | `test-customers.md` | `loan_snapshots` | 61 | 61 |
| C2 | R2 | 8 (M32 to M39) | `money-and-fx.md` | `charge_offs` | 9 | 9 |
| C3 | R15 | 60 (M01 to M60) | `small-groups.md` | `loan_snapshots` | 61 | 61 |
| C4 | R17 | 2 (M15 to M16) | `personal-columns-and-forbidden-breakdowns.md` | `new_loans` | 3 | 3 |
| C5 | R13 | 2 (M35, M39) | `ratios-and-annualization.md` | `loan_yield_ratios` | 3 | 3 |
| C6 | R19 | 3 (M58 to M60) | `consent.md` | `campaign_contacts` | 4 | 4 |
| C7 | R14 | 2 (M30 to M31) | `installment-judgement.md` | `loan_installments` | 3 | 3 |
| C8 | R8 | 59 (M01 to M52, M54 to M60) | `region.md` | `loan_snapshots` | 60 | 60 |
| C9 | R10 | 31 (M01 to M18, M27 to M39) | `attribution-and-counting.md` | `loan_snapshots` | 32 | 32 |
| C10 | R16 | 29 (M01 to M18, M27 to M36, M39) | `personal-columns-and-forbidden-breakdowns.md` | `loan_snapshots` | 30 | 30 |
| All | | | | | 266 | 266 |

Every placement (setup, change, place, file, position) is in `out/stale_manifest.json`. Placement fell back to the end of a description 1 time(s), where no clause named the rule or its subject: C2 in the charge_offs cube description. In the notes every metric note had a bullet on the rule.

This replaces the first build (word-level version-1 copies of every edited passage, 206 in the notes against 460 in the model), which had unequal density.

## 4. Thin (`out/thin_v1/`, `out/thin_v1_model/`)

Rebuilt from one shared source. Rule (in `out/thin.py`, applied to both): each metric carries exactly one sentence built from its row in the manual's metric tables (business_manual_v1, section 7): `<id> <name>. Definition: <definition column>. Counted by: <counted-by column>.`, for example `M01 Outstanding loan balance. Definition: Sum of loan balance. Counted by: snapshot date.` Everything else is dropped.

- Notes: 60 files `metrics/Mxx.md`, each with front matter (id, title = the manual's name, type) and the sentence. index.md and the 25 general notes are dropped.
- Model: each of the 60 metric measure descriptions is replaced by the same sentence; every other description is removed (31 cube, 391 dimension and 87 component and R15-helper measure descriptions). The script checks that the 60 sentences are identical across setups and that the YAML minus descriptions equals model_v1.

## 5. What could still make the levels unequal

Thin level:

- Known limit: the model necessarily keeps its names and SQL. Measure SQL and filters apply most rules by themselves (R2 conversion, R3, R8, R10, R14 and so on), and dimension and measure names carry hints (for example `r15_m01_customers` helper measures, `fiscal_*` dimensions only where fiscal grains are allowed, `officer_name`, which dimensions each cube offers). The thin notes have no counterpart to any of this. The description text is equal; the setups are not.
- The manual's definition column refers to rules by id in a few rows (R13 for M35 and M39, R14 for M30 and M31, R19 for M58, R22 for M53, R23 for M25, R24 for M54); neither setup explains those ids at this level.

Stale level:

- Counts and texts are equal per change and per kind of place. The surroundings are not: a passage sits next to a notes bullet in one setup and next to a description clause in the other, and the surrounding version-2 text was written separately for the two setups.
- The rule placement in descriptions fell back to the description's end 1 time(s) (listed above); in the notes it never did.
- The cube-level placement is one cube description; its notes counterpart is the general rule note. Cube descriptions are read with the cube, general notes are separate files, so how often an agent meets the stale text there may differ.
- C2's passage is reconstructed (see above), not verbatim version-1 text.
- Changes concentrate in some places: a metric note or description can carry up to 7 stale passages (for example M35: C1, C2, C3, C5, C8, C9, C10 in both setups), which may make stale text easier to spot than in a real team's notes.

Recipes and prose levels:

- The recipes exist only on the notes side (the spec asks for them there); on the Cube side the model's own SQL plays that role.
- Recipes are version 1 only and checked only on the probes' grains and dimensions.
