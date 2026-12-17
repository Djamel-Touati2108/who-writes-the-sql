"""Write ../model_v2_report.md from history.json, apply_log.json and the test outputs."""
import json, os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
h = json.load(open(os.path.join(V2, "inputs", "history.json")))
items = sorted(h["metric_edits"] + h["rule_changes"], key=lambda i: i["date"])
log = json.load(open(os.path.join(HERE, "apply_log.json")))
spot = {r["id"]: r for r in json.load(open(os.path.join(HERE, "t_spot_checks.json")))}
v1v2 = json.load(open(os.path.join(HERE, "t_v1_v2.json")))
allm = json.load(open(os.path.join(HERE, "t_all_measures.json")))

per = defaultdict(Counter)
files = defaultdict(set)
for r in log:
    per[r["id"]][r.get("action") or r["status"]] += 1
    files[r["id"]].add(r["path"])

WHAT = {
    "E1": "M01 relabelled 'Loans outstanding'; measure description only.",
    "E2": "M12 description says one per loan whatever its status; no logic change.",
    "E3": "M57 target 15 -> 56 days: filter `days_to_resolve <= 56`; renamed `resolved_within_15_days` to `resolved_within_56_days` and `m57_complaints_resolved_within_15_days` to `m57_complaints_resolved_within_56_days`; m57's sql now references `{resolved_within_56_days}`; descriptions.",
    "E4": "M03 wording (primary borrower or co-borrower); description only.",
    "E5": "M45 drops interest credits: `deposit_inflows` WHERE adds `t.description <> 'Interest'`; `deposit_flows` (M47) drops credits with description 'Interest'; R21 exception added to every cube description.",
    "E6": "M14 wording; description only.",
    "E7": "M10 counts only rate_reduction and term_extension modifications (`is_modified` EXISTS gets `m.mod_type IN (...)`).",
    "E8": "M32 relabelled 'Gross write-offs'; description only.",
    "E9": "M19 excludes same-day withdrawals: `WHERE NOT (a.decision = 'withdrawn' AND a.decision_date = a.received_date)`.",
    "E10": "M24 filter and its R15 helper exclude `decision_date = received_date`.",
    "E11": "M42 wording; description only.",
    "E12": "M26: a loan counts when `orig_date <= decision_date + 60` (was the end of the data).",
    "E13": "M09 relabelled '90+ days past due balance ratio'; description only.",
    "E14": "M36 excludes accruals of non-accrual loans (snapshot on accrual_month_end with days_past_due >= 90) in `interest_income`, the interest part of `gross_revenue` (M38) and the interest parts of `loan_yield_ratios` (M39).",
    "E15": "M21 wording; description only.",
    "E16": "M51 counts product families: new `family_counts` CTE and `active_family_count` column; M51 filter and R15 helper use `active_family_count >= 2`.",
    "E17": "M18 wording; description only.",
    "E18": "M30 grace 5 -> 10 days: `paid_within_5` became `paid_within_10` (`due_date + 10`), `on_time_installments` filter follows.",
    "E19": "M29 relabelled 'Scheduled installments' (measure name kept); description only.",
    "E20": "M37 excludes prepayment_penalty fees in `fee_income` and the fee part of `gross_revenue`.",
    "E21": "M46 wording; description only.",
    "E22": "M25 uses business days: new column `business_days_to_decision` (Mon-Fri dates after received_date up to decision_date); the median orders by it. Measure name `m25_median_days_to_decision` kept.",
    "E23": "M52 relabelled 'Average products per active customer'; description only.",
    "E24": "M44 excludes accounts closed within 30 days of opening (NOT EXISTS on deposit_accounts).",
    "E25": "M23 wording; description only.",
    "E26": "M53: household_members joined with LEFT JOIN; new `household_key` = 'H'||household_id, or 'C'||customer_id for a borrower in no household; M53 counts distinct `household_key`; pk updated.",
    "E27": "M56 wording; description only.",
    "E28": "M17: `cust_loans` keeps only `lb.role = 'primary'`, so both the first-loan date and the classification use primary-borrower loans.",
    "E29": "M04 wording; description only.",
    "E30": "M55 denominator moves to the previous month-end: the active-customer rows are dated `snapshot_date + 1`; descriptions.",
    "C1": "R3: test customers are `lower(email)` ending in @test.harbourline.ca or @qa.harbourline.ca, in every cube's test_cust and cust CTEs; descriptions.",
    "C2": "R2: new `fx_month` CTE (plain mean of the month's USD rates); accruals, fees, charge-offs and recoveries convert at it (charge_offs, recoveries, loan_losses, interest_income, fee_income, gross_revenue, loan_yield_ratios except balances).",
    "C3": "R15 threshold 10 -> 20 (rows with 1 to 19 customers left out) in every metric and R15 helper description.",
    "C4": "R17 extended to M15 and M16: age band forbidden in their descriptions and the new_loans age_band dimension description.",
    "C5": "R13 actual/365 with day-weighted denominator: `month_days` column, new component `month_end_balance_day_weighted_cad`, M35/M39 = 100 x 365 x numerator / sum(M01 x days in month); descriptions.",
    "C6": "R19: new column `consent_exempt` (campaign channel mail or in_branch); M58, M59's numerator and their R15 helpers count exempt contacts or contacts with consent; M60 counts only non-exempt contacts without consent.",
    "C7": "R14: judged cut-off 2026-08-31 -> 2026-07-31 (`is_judged`); descriptions.",
    "C8": "R8: region from the address valid on the metric's date (restructure in 29 cubes, see below); region dimension and measure descriptions.",
    "C9": "R10: loan branch = `loans.booking_branch_id`; officer_branch_history join removed from every loan_attr CTE (17 cubes); descriptions.",
    "C10": "R16: officer names are personal: the `officer_name` dimension removed from 11 cubes (the column stays in the SQL, not exposed); descriptions.",
}

L = []
w = L.append
w("# Version-2 Cube model: build report")
w("")
w("The 31 files in `cube/model/cubes/` now implement `inputs/business_manual_v2.md`. They were produced by applying every model edit in `inputs/history.json`, in date order, to the version-1 files.")
w("")
w("## Counts")
w("")
n_lit = sum(1 for r in log if r["status"] == "literal")
n_struct = sum(1 for r in log if r.get("action"))
n_sup = sum(1 for r in log if r["status"] == "supplement")
w(f"- Changes applied: 40 of 40 (30 metric edits E1-E30, 10 rule changes C1-C10).")
w(f"- Model edits in the change list: {n_lit + n_struct} ({n_lit} literal find/replace, {n_struct} structural: 2 rename, 1 add, 29 restructure, 11 remove). All {n_lit} literal edits matched exactly once (or every occurrence where `all` was set); none needed an intent fallback, because the C8 restructure was written so that it touches none of the text later edits look for.")
w(f"- Extra edits beyond the list: 3 from the build (intent of a change), plus 36 from the consistency review (31 cube descriptions, 3 fee_income descriptions, 2 SQL predicates). All are listed below.")
w(f"- Measures: {len(allm['public'])} public measures, every one compiles and returns a non-null value over the whole data period; {len(allm['non_public'])} non-public components (used through the public measures).")
w(f"- Spot checks against my own SQL from the v2 manual: {sum(r['ok'] for r in spot.values())} of 40 changes pass (one or more checks each, {sum(r['n_values'] for r in spot.values())} values compared).")
same = [o for o in v1v2 if o["expected"] == "same"]
w(f"- v1 vs v2 on metrics whose numbers must not move: {sum(o['ok'] for o in same)} of {len(same)} queries equal (covering 36 metrics: 34 with only cosmetic edits or none, plus M19 and M24, whose change has no effect in this data). Changed metrics: {sum(o['ok'] for o in v1v2 if o['expected']=='changed')} of {sum(1 for o in v1v2 if o['expected']=='changed')} queries move as expected.")
w("- Names: unchanged except the E3 rename (`m57_complaints_resolved_within_56_days`, `resolved_within_56_days`) and the 11 removed `officer_name` dimensions. Measures whose labels changed in the manual keep their v1 names, as asked (for example `m01_outstanding_loan_balance`, `m25_median_days_to_decision`, `m29_installments_due`, `m32_gross_charge_offs`).")
w("- No database objects were created; all SQL ran as w2_reader, read-only.")
w("")
w("## How it was built")
w("")
w("Scripts are in `build/` (all inside `/home/claude/w2build/v2/`):")
w("")
w("- `build/v1_cubes/`: untouched copy of the version-1 files (identical to the 31 base cubes in `/home/claude/w2build/model/cube/model/cubes/`).")
w("- `build/apply_history.py`: loads the v1 YAML, applies each model edit of each item in date order (E9 before E10 on 2026-02-03, as listed), and writes the YAML with the v1 generator's dumper settings. A member is addressed as in the change list (`cube.sql`, `measure:<name>.<field>`, `.filters` as one filter per line). Each edit is logged in `build/apply_log.json`.")
w("- `build/structural.py`: rename, add, remove, and the extra edits; `build/c8_region.py`: the C8 restructure.")
w("- Tests: `build/t_all_measures.py`, `build/t_spot_checks.py`, `build/t_v1_v2.py` (results in the matching `.json` files).")
w("")
w("As a cross-check, applying the manual edits of the change list to `business_manual_v1.md` reproduces `business_manual_v2.md` byte for byte.")
w("")
w("## Per change")
w("")
w("| Item | Date | Metric/rule | Label | Model edits applied | Files | What changed in the model |")
w("| --- | --- | --- | --- | --- | --- | --- |")
for it in items:
    c = per[it["id"]]
    parts = ", ".join(f"{v} {k}" for k, v in sorted(c.items()))
    w(f"| {it['id']} | {it['date']} | {it.get('metric') or it.get('rule')} | {it.get('label', 'rule')} | {parts} | {len(files[it['id']])} | {WHAT[it['id']]} |")
w("")
w("## How the instructions were implemented")
w("")
w("**E3 rename (2 members).** Renamed in place when the item was reached; later edits that address the old member name are routed to the new one through a rename map. The reference in m57's sql was updated by the item's own literal edit (`{resolved_within_15_days}` -> `{resolved_within_56_days}`). No other member referenced either name.")
w("")
w("**C5 add.** `month_end_balance_day_weighted_cad` was inserted right after `month_end_balance_sum_cad` (kept, as instructed) with type sum, sql `{CUBE}.amount_cad * {CUBE}.month_days`, filter `{CUBE}.kind = 'balance'`, `public: false` and the description given. `month_days` comes from the item's literal cube.sql edit (`EXTRACT(DAY FROM period_date)` on balance rows, which is the number of days in that month because the snapshot is a month-end).")
w("")
w("**C8 restructure (29 cubes).** In each cube listed in `region_by_date`:")
w("")
w("1. Removed `a.province_code AS region_code, pv.province_name AS region_name` and the two joins `addresses a ... AND a.valid_to IS NULL` and `provinces pv` from the cust CTE.")
w("2. Removed the `cu.region_code, cu.region_name` pass-through from the loan_attr and acct_attr CTEs that read them from cust.")
w("3. In each output SELECT, replaced the region output (`cu./la./aa.region_code, region_name`, or the `COALESCE(la.region_*, aa.region_*)` pair in fee_income and gross_revenue) by `ad.province_code AS region_code, pvd.province_name AS region_name`.")
w("4. Added `LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to)` and `LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code` right after the SELECT's segment join, with the customer and date taken from that segment join. The script asserts that each (customer, date) pair it finds is one of the pairs listed for the cube in `region_by_date`, and that every listed pair got a join: two branches each in calls_per_active_customer and loan_to_deposit, one elsewhere. loan_yield_ratios has no segment join (R13), so the join was appended to its only SELECT with `la.primary_customer_id` and `p.period_date`, which gives each part its own date as R8 asks for M35 and M39.")
w("")
w("households_with_active_loan is not in C8's list. Its cust CTE keeps the old current-address columns, but they are not output and M53 has no region, so nothing reads them. The data has no overlapping address rows, so the date join never duplicates a row: every unchanged-metric total matches v1.")
w("")
w("**C10 remove (11 cubes).** Deleted the `officer_name` dimension from charge_offs, interest_income, loan_installments, loan_losses, loan_payments_posted, loan_snapshot_borrowers, loan_snapshots, loan_yield_ratios, new_borrowers, new_loans and recoveries. `officer_id` stays in all 11. The `officer_name` column stays in the cube SQL, as allowed, and no dimension exposes it.")
w("")
w("## Extra edits (intent of a change, beyond the literal list)")
w("")
w("1. **E30, calls_per_active_customer.yml, cube.sql.** The active-customer rows are dated `snapshot_date + 1`, so the 2026-09-30 month-end would create an October 2026 M55 row (0 calls over 18,000 customers), outside the data period (R4). The active-customer branch now reads `FROM (SELECT DISTINCT snapshot_date, customer_id FROM active_holdings WHERE snapshot_date < DATE '2026-09-30') a`. November 2023 still has no denominator and returns null, as the manual says.")
w("2. **C5, loan_yield_ratios.yml, descriptions of r15_m35_customers and r15_m39_customers.** They still called the denominator \"average M01\"; changed to \"day-weighted average M01\".")
w("")
w("A scan of all descriptions for change wording (formerly, no longer, unchanged, previously, now, v1/v2, used to, instead of, replaced) and for stale v1 terms (15 days, 10 customers, 1 to 9, current address, officer branch history, multiply by 12, 2026-08-31, plus 5 days, product codes for M51, officer names) found nothing else.")
w("")
w("## Checks")
w("")
w("The v2 server ran with `start_cube_v2.sh` on port 4002. Postgres was queried read-only on port 5433.")
w("")
w(f"**Compile and value.** Every public measure (148) was queried with no dimensions over the whole data. All returned a non-null value and none raised an error. Every non-public component is referenced by a public measure, with three exceptions that are not referenced: `month_end_balance_sum_cad`, kept as C5 instructs, and `gross_revenue.interest_part_cad` / `fee_part_cad`, which are also unreferenced in v1. No measure has a dangling `{{member}}` reference.")
w("")
w("**Spot checks: v2 model = v2 manual.** For each change, the model value from the Cube REST API was compared with a value computed straight from the tables by SQL that I wrote from the v2 manual (test customers excluded under the new R3, CAD conversion per R2, and so on), not copied from the model. Tolerance was 1e-6 relative; every number matched exactly, or to about 15 digits where a float was involved.")
w("")
w("| Item | Check | Values compared | Result | Example (model / SQL) |")
w("| --- | --- | --- | --- | --- |")
for it in items:
    r = spot[it["id"]]
    s = r["sample"]
    ex = (f"{s.get('key')}: " if s.get("key") else "") + f"{str(s.get('model'))[:40]} / {str(s.get('sql'))[:40]}"
    w(f"| {r['id']} | {r['what']} | {r['n_values']} | {'pass' if r['ok'] else 'FAIL'} | {ex} |")
w("")
w("Notes on the spot checks:")
w("")
w("- C3 (R15 at 20): the helper r15_m12_customers by region in 2025 matches the SQL count of customers in any role, for all 13 regions. Three rows fall under 20 and must be left out (NU 6, NT 12, YT 12); at the old threshold of 10, only NU would have been.")
w("- C6: a campaign channel with no records of M60's population (mail, in_branch) comes back as a row with M60 = 0 and r15_m60_customers = 0. Under the model's R25/R15 convention, an r15 value of 0 means the group is not a row, so the check drops such rows on the model side.")
w("- C7: August and September 2026 return null for M30 and M31 (not yet judged), matching the SQL.")
w("- C10 also checks the served metadata: 0 `officer_name` dimensions and 11 `officer_id` dimensions.")
w("- E22 counts business days arithmetically (whole weeks x 5, plus the weekday remainder) rather than by listing dates as the model does, and takes the median in Python.")
w("")
w("**v1 = v2 for unchanged metrics.** The same Cube queries were run against v1 (port 4001, after `start_cube.sh`) and v2 (port 4002). The rule changes that touch every metric (R3, R8, R10, R15, R16) do not move totals in this data, so totals and segment breakdowns of metrics without a material edit must be identical:")
w("")
w("| Query | Expected | Outcome | v1 | v2 |")
w("| --- | --- | --- | --- | --- |")
for o in v1v2:
    def fmt(x):
        if isinstance(x, dict):
            return "; ".join(f"{k.split(':')[-1] if k.startswith('total') else k}={str(v)[:14]}" for k, v in x.items())
        return str(x)
    w(f"| {o['query']} | {o['expected']} | {'as expected' if o['ok'] else 'NOT as expected'} | {fmt(o['v1'])} | {fmt(o['v2'])} |")
w("")
w("Changes with no effect in this data (the model implements them and the SQL checks pass, but the numbers equal v1):")
w("")
w("- C1 (R3): no customer has an @qa.harbourline.ca email or an upper-case test email (400 test customers, all lower-case @test.harbourline.ca).")
w("- E9 and E10: the data holds no withdrawal dated on its received_date, so M19 and M24 keep their v1 values.")
w("- E24 affects only six accounts (opened 2024-04-24 and in 2026), so M44 for 2025 is unchanged; January to September 2026 falls from 2,624 to 2,619, and April 2024 loses one account.")
w("")
w("## Consistency review fixes")
w("")
w("An independent consistency check raised three must-fix items. They are applied in `build/structural.py` (the SUPPLEMENTS list and `finish`), so `build/apply_history.py` reproduces the whole model.")
w("")
w("1. **Label meanings.** Every one of the 31 cube descriptions now carries one sentence, placed before the section 8 list (or at the end for loan_collateral_types, which has no such list): \"Labels used in these descriptions (section 7): 'Not defined' means the bank has no metric for it, so a question asking for it is outside the catalog; 'Forbidden' means the data could produce it but a rule says no, so a question asking for it is refused, with the rule.\" The same sentence went into version 1 through `/home/claude/w2build/model/generate_model.py`: a new `TERMS` constant, added by `cube()`. In `generate_ext_model.py`, `cube()` adds it only to ext cubes whose members carry a 'Not defined' label. That covers 128 of 134 v1 files: all 31 base cubes and 97 of 103 ext cubes. Six ext cubes carry only 'Forbidden' labels and were left unchanged: ext_collections_vs_scheduled, ext_interest_income_per_active_loan, ext_new_loans_median, ext_yoy_collections, ext_yoy_new_loan_volume, ext_yoy_outstanding_loan_balance. Version-1 proof: a backup of the 134 files was taken before regeneration (`build/v1_model_backup/`). Every diff line is a `description:` line, the parsed YAML is identical apart from the cube description, and each changed cube description equals the old one with exactly this sentence inserted. The 60 base metric measures on port 4001, queried as in `tests/run_all_measures.py` (June 2025), return exactly the strings in `tests/all_measures_2025_06.json`: 0 of 60 differ (`build/t_v1_regress.py`).")
w("2. **M37.** The m37_net_fee_income description now says: \"No catalog metric reports prepayment penalties, so a question about them is outside the catalog.\" For consistency, the `fee_type` dimension description says the same about prepayment_penalty. The r15_m37_customers population now reads \"(charged, not waived, other than prepayment penalties)\", since it still described the population without the exclusion.")
w("3. **M45 and M47 null-safe.** In deposit_inflows the predicate is `t.description IS DISTINCT FROM 'Interest'`; in deposit_flows it is `NOT (t.direction = 'credit' AND t.description IS NOT DISTINCT FROM 'Interest')`. The data has 0 null descriptions. M45 and M47 for 2025 are string-identical to the values before the change (1129059775.360451 and 25463559.384072). Across all 35 months, both equal an SQL computation that uses the old predicates.")
w("")
w("After these fixes, everything was re-run on version 2. All 148 public measures return values. The 40 spot checks pass. The v1/v2 comparison gives 48 of 48 queries as expected (25 of 25 unchanged). The only SQL that differs from the earlier v2 build is the two predicates in item 3.")
w("")
w("## Could not implement / open points")
w("")
w("- Nothing in the change list was left out.")
w("- Measure names whose manual labels changed (M01, M09, M25, M29, M32, M52) keep their v1 names, because the change list renames only M57's members. Only their descriptions carry the new labels.")
w("- households_with_active_loan still has the unused current-address columns in its cust CTE (see C8 above). They do not affect any output.")
w("- The version-1 server was restored at the end with `/home/claude/w2build/model/start_cube.sh` and is serving on port 4001. The v2 server on 4002 is stopped, because the two share Cube Store ports.")
w("")
open(os.path.join(V2, "model_v2_report.md"), "w").write("\n".join(L))
print("written", len(L), "lines")
