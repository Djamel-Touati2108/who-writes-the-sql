"""Writes the "Extended metrics" section of /home/claude/w2build/model/model_report.md from the live Cube /meta, the
extended sweep, dimension sweep and spot-check results, and the base-model hash check. The section is replaced if it
exists (so this can be rerun after tests/build_report.py, which rewrites the base report)."""
import json
import os
import re
import urllib.request
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPORT = os.path.join(ROOT, "model_report.md")
meta = json.load(urllib.request.urlopen("http://localhost:4001/cubejs-api/v1/meta"))
sweep = json.load(open(os.path.join(HERE, "ext_all_measures_2025_06.json")))
checks = json.load(open(os.path.join(HERE, "ext_spot_checks_result.json")))
dims = json.load(open(os.path.join(HERE, "ext_dims_result.json")))
hashcheck = open(os.path.join(ROOT, "ext", "base_hash_check.txt")).read().strip()
EID = re.compile(r"^e(\d{3})_")


def short(v):
    if v in (None, "", "None"):
        return "null"
    try:
        d = Decimal(v)
        if d == d.to_integral_value():
            return str(d.quantize(Decimal(1)))
        return f"{d:.6f}"
    except Exception:
        return str(v)


ext = sorted((c for c in meta["cubes"] if c["name"].startswith("ext_")), key=lambda c: c["name"])
n_metric = sum(1 for c in ext for m in c["measures"] if EID.match(m["name"].split(".")[1]))
n_r15 = sum(1 for c in ext for m in c["measures"] if m["name"].split(".")[1].startswith("r15_e"))
n_dims = sum(1 for c in ext for d in c["dimensions"])
n_ok = sum(1 for r in sweep if r["value"] is not None and not r["error"])
d_bad = [r for r in dims if r["error"] or r["rows"] == 0]
n_match = sum(1 for c in checks if c["status"] == "MATCH")
covered = sorted({e for c in checks for e in c["eids"]})

FAMILIES = [
    ("Loan product versions", 1, 36), ("Currency versions", 37, 48), ("Trailing 3-month and 12-month", 49, 68),
    ("Deposit product versions", 69, 83), ("Segment versions", 84, 107), ("60-day and 120-day versions", 108, 113),
    ("Channel versions", 114, 122), ("Year-over-year change", 123, 128), ("Primary-only versions", 129, 131),
    ("Other (medians and ratios)", 132, 140),
]


def fam_of(eid):
    n = int(eid[1:])
    return next(f for f, a, b in FAMILIES if a <= n <= b)


L = []
A = L.append
A("## Extended metrics")
A("")
A("The 140 extended metrics of `inputs/manual_addendum_extended.md` (E001 to E140) are added as new cubes named `ext_*`. "
  "No base cube, measure or dimension was changed: the 31 base YAML files are byte-identical before and after (hash check below), "
  "and the base generator's only change is in `main()` (it no longer deletes `ext_*.yml` and it calls the extension generator at the end).")
A("")
A("### Summary")
A("")
A(f"- Cubes: {len(ext)} new `ext_*` cubes (the directory now holds 31 base and {len(ext)} ext YAML files).")
A(f"- Extended metric measures: {n_metric}, one per metric, each named with its ID (`e001_outstanding_loan_balance_mtg` to `e140_complaints_per_1000_active_customers`). "
  "Each description gives the addendum's definition (parsed from section E2 of the addendum, so it is quoted word for word), the base metric, "
  "the counted-by date, the rules (the manual's rules as the base metric applies them, plus the E1 variant rule), the allowed / not defined / "
  "forbidden time grains and dimensions from section E3, and the R15 text.")
A(f"- R15 helpers: {n_r15}, one per extended metric (`r15_e001_customers` ... `r15_e140_customers`), counting the distinct customers behind the row on that metric's population (R25), as the base helpers do. "
  f"Hidden components (`public: false`): {sum(1 for c in ext for m in c['measures'] if not m.get('isVisible', True))}.")
A(f"- Dimensions: {n_dims} across the ext cubes (each with a description), reusing the base model's dimension factories.")
A(f"- Verification: all {n_ok} of {len(sweep)} extended measures return a value for an allowed query (June 2025 sweep); "
  f"dimension sweep {len(dims)} queries (every dimension of every ext cube with all of the cube's measures), {len(d_bad)} failures; "
  f"{len(checks)} spot checks against independently written SQL covering {len(covered)} of the 140 metrics and every family: {n_match} match, {len(checks) - n_match} mismatch.")
A("")
A("### Files")
A("")
A("| Path | What it is |")
A("| --- | --- |")
A("| `generate_ext_model.py` | Generator for the `ext_*.yml` cubes. Imports `generate_model.py` (its cube SQL, CTE helpers, dimension factories and description texts) and reads the addendum for names and definitions. Writes or removes only `ext_*.yml`. |")
A("| `generate_model.py` | Unchanged cube definitions; `main()` now skips `ext_*.yml` when cleaning and then calls `generate_ext_model.main()`, so `python3 generate_model.py` rebuilds both. `python3 generate_ext_model.py` rebuilds only the ext cubes. |")
A("| `cube/model/cubes/ext_*.yml` | The extended model (generated, do not hand-edit). |")
A("| `ext/base_hashes_before.txt`, `ext/base_hash_check.txt` | SHA-256 of the 31 base YAML files (and `generate_model.py`) before any change, and the after-rebuild comparison. |")
A("| `tests/ext_cube_query.py` | REST client returning error bodies, plus a read-only psql helper. |")
A("| `tests/ext_run_all_measures.py` | Sweep: every E-measure with its R15 helper, June 2025; output `tests/ext_all_measures_2025_06.json`. |")
A("| `tests/ext_run_dims.py` | Dimension sweep; output `tests/ext_dims_result.json`. |")
A("| `tests/ext_spot_checks.py` | Spot checks vs independent SQL; output `tests/ext_spot_checks_result.json`. |")
A("| `tests/ext_build_report.py` | Writes this section (rerun it after `tests/build_report.py`, which rewrites the base report). |")
A("")
A("### How the addendum's variant rules are implemented")
A("")
A("Every ext cube reuses a base cube's SQL verbatim (so test exclusion R3, FX with the latest-earlier-rate fallback R2, history lookups R22, "
  "primary-customer attribution R11 and branch on orig_date R10 are exactly the base model's) and wraps it in one of the patterns below.")
A("")
A("| Variant (E1) | Implementation |")
A("| --- | --- |")
A("| Fixed attribute (product, currency, deposit product, segment, channel) | One cube per fixed value: `SELECT b.* FROM (<base SQL>) b WHERE b.<attribute> = '<value>'` (e.g. `ext_loan_snapshots_mtg` holds E001, E005, E009, E013). Because the restriction is in the cube SQL, a group without records of that value has no row (R25), which matters for E029 to E032 and the deposit flows. The fixed attribute (and product family for a product version) is not a dimension of the cube, so it cannot be a breakdown or filter. Segment is the base cube's segment (primary customer on the counted date for M01, M12, M13; the applicant's on decision_date for M22; the customer's own for M49, M51). Currency is the loan's or account's own currency; money is still CAD per row (R2). Collateral type joins the base `loan_collateral_types` cube from the E001-E008, E037-E038, E084-E087 and E123 cubes (E009-E016 share the E001-E008 cube; the description marks collateral type as not defined for them). |")
A("| 60-day and 120-day thresholds (E108-E113) | `ext_loan_snapshots_dpd` on the unchanged `loan_snapshots` SQL; the balances are `CASE WHEN balance > 0 AND days_past_due >= 60/120 THEN balance_cad ELSE 0 END`, so a group with active loans and none over the threshold shows 0 (R25). No collateral join (not defined). |")
A("| Trailing windows (E049-E068) | One cube per base fact set and window length (`ext_trailing_3m_*`, `ext_trailing_12m_*`). Each record is repeated once for every calendar month-end D (`as_of_date`) whose window contains its own counted date (`CROSS JOIN LATERAL generate_series(0, n-1)`), keeping its own CAD conversion, segment and age band (R9). Filtering one `as_of_date` gives the whole window computed once; month granularity gives one row per month-end. `window_start`, `covered_from`, `covered_to` and `window_complete` say which dates a window covers (R4): as-of dates run until the window no longer overlaps the data (3-month to 2026-11-30, 12-month to 2027-08-31), and incomplete windows are flagged. No fiscal dimensions (not defined, or forbidden for E059, E060, E063, E064). Separate 3- and 12-month cubes keep R25 exact for the charge-off versions (no row when the window has none). |")
A("| Year-over-year (E123-E128) | One cube per metric (`ext_yoy_*`): the base SQL in a CTE, unioned with itself as `part = 'current'` on its own date and `part = 'earlier'` placed one year later; each record keeps its own conversion and classification (R9, R11). Snapshots: an earlier month-end moves to the month-end of the same month a year later (2024-02-29 to 2025-02-28), earlier copies kept only up to 2026-09-30. Flows: `report_date` = date + 1 year for calendar month, quarter and year; `report_day` for day grain, where an earlier 29 February has no same day a year later and is left out (so 2025-02-28 compares with 2024-02-28 only, while February 2025 compares with all of February 2024); `fiscal_year` = the record's fiscal year + 1 for the earlier part with the same quarter and period numbers, so fiscal periods of different lengths compare as they are. The measure is `100 * (current - earlier) / NULLIF(earlier, 0)`: null when either period has no records or the earlier value is 0. The R15 helper is the smaller of the two customer counts, so it is 0 when either period has no records (E1: such a group has no row). |")
A("| Primary-only (E129-E131) | E129 and E130 restrict the base `loan_snapshot_borrowers` and `deposit_snapshot_holders` SQL to role primary; E131 builds active holdings from `loan_attr.primary_customer_id` and `acct_attr.primary_customer_id` (same CTEs). Customers are classified by their own region, segment and age band; `count_distinct` makes a customer count once under each value of the loans or accounts they hold as primary. |")
A("| Ratios (E134-E140) and E135 | Union cubes with one row per part, each part on its own date and classified as its base metric classifies it (the base cubes' SQL for each part, so M49's active customers, M02's active loans, M03's and M42's customers are exactly the base populations). Numerators are `COALESCE(..., 0)` so a group with denominator records and no numerator records shows 0; denominators use `NULLIF`, so a group without denominator records returns null, and its R15 helper (denominator customers) is 0. E135's scheduled amount takes, per (loan_id, installment_no), the row with the lowest payment_id (`DISTINCT ON ... ORDER BY payment_id`), converted at the rate on its due_date. |")
A("| Medians (E132, E133) | `PERCENTILE_CONT(0.5)` over CAD principal of the loans originated, and over the CAD balance of active deposit accounts (cube restricted to M41's population); one value per loan or account, taken over the whole group (R23), checked against explicit middle-value SQL. |")
A("| Identifier length | Every ext cube has a short `sql_alias` (`x001` ...), because `cube__measure` aliases longer than Postgres' 63-character limit were truncated and broke result mapping. The generator asserts that every member alias fits. |")
A("")
A("### Cubes and extended measures")
A("")
A("| Cube | Extended metrics | Time dimension(s) |")
A("| --- | --- | --- |")
for c in ext:
    ms = [m["name"].split(".")[1] for m in c["measures"] if EID.match(m["name"].split(".")[1])]
    tds = [d["name"].split(".")[1] for d in c["dimensions"] if d["type"] == "time"]
    A(f"| `{c['name']}` | " + ", ".join(f"`{m}`" for m in ms) + " | " + ", ".join(f"`{t}`" for t in tds) + " |")
A("")
A("### Measure sweep (June 2025; snapshot and as-of metrics at 2025-06-30)")
A("")
A("Each measure was queried with its R15 helper and the cube's first time dimension, dateRange 2025-06-01 to 2025-06-30. "
  "Fixed-attribute versions add up to their base metric in the base sweep (for example E001 to E004 sum to M01, E100 to E103 to M49, E114 to E116 to M19), "
  "and the June ratios equal the base values divided (E134 = 1,000 x M19 / M49, E137 = M36 / M02, E139 = M02 / M03).")
A("")
A("| ID | Measure | Value | R15 helper |")
A("| --- | --- | --- | --- |")
for r in sweep:
    A(f"| {r['id']} | `{r['measure']}` | {short(r['value'])} | {short(r['r15'])} |")
A("")
A("### Spot checks (Cube vs own SQL)")
A("")
A("The SQL for each check is in `tests/ext_spot_checks.py`, written separately from the model SQL with the base spot checks' helpers: FX by a per-row lookup of the latest USD rate on or before the date, "
  "test customers by `right(email, 20)`, segment / region / primary customer / branch / age band by correlated subqueries. Trailing windows and year-over-year periods are written as explicit date ranges "
  "(not by the model's row expansion or one-year shift), medians by explicit middle-value averaging, E135's installments by a `MIN(payment_id)` subquery. Tolerance: relative 1e-6. "
  "Values are rounded to 6 decimals for display; full values are in `tests/ext_spot_checks_result.json`.")
A("")
A("| Family | Metrics checked |")
A("| --- | --- |")
for f, a, b in FAMILIES:
    got = [e for e in covered if a <= int(e[1:]) <= b]
    A(f"| {f} (E{a:03d}-E{b:03d}) | {', '.join(got)} |")
A("")
for c in checks:
    A(f"#### {c['id']}: {c['title']}: {c['status']}")
    A("")
    qs = c.get("cube_query")
    for q in (qs if isinstance(qs, list) else [qs]) if qs else []:
        A(f"Cube query: `{json.dumps(q)}`")
        A("")
    if c.get("rows"):
        ms = [m.split(".")[1] for m in c["measures"]]
        A("| Row | " + " | ".join(f"{m} (Cube / SQL)" for m in ms) + " |")
        A("| --- | " + " | ".join("---" for _ in ms) + " |")
        for k, cv, sv in c["rows"]:
            cells = []
            for i in range(len(ms)):
                a = short(cv[i]) if i < len(cv) else "no row"
                b = short(sv[i]) if i < len(sv) else "no row"
                cells.append(f"{a} / {b}")
            A("| " + ", ".join(k) + " | " + " | ".join(cells) + " |")
        A("")
A("### Base model unchanged")
A("")
A("SHA-256 of the 31 base YAML files and of `generate_model.py` were recorded before any change (`ext/base_hashes_before.txt`). "
  "After the final `python3 generate_model.py` (which rewrites the base YAML and then the ext YAML):")
A("")
A("```")
A(hashcheck)
A("```")
A("")
A("### Points the addendum leaves open, and how I decided")
A("")
A("1. **Trailing as-of dates after the data.** E1 says a window crossing 2026-09-30 is incomplete and is reported for the dates covered, so as-of month-ends run until the window no longer overlaps the data (3-month to 2026-11-30, 12-month to 2027-08-31), flagged by `window_complete = false` with `covered_from` / `covered_to`. Windows entirely outside the data have no rows (refused, R4).")
A("2. **Year-over-year at day grain and 29 February.** E1 compares a day with the same month and day one year earlier. 2025-02-28 compares with 2024-02-28; 2024-02-29 has no same day in 2025 and is left out of day comparisons (`report_day`) but belongs to February 2024 for the month, quarter and year comparisons (`report_date`). Checked in X31 and X32.")
A("3. **Year-over-year periods after the data.** Earlier flow records are kept when placed after 2026-09-30, because a calendar year 2026 or FY2026 comparison needs the whole of 2025 (or FY2025) as its earlier value (E1: neither value is trimmed). Periods entirely after the data then show rows with only an earlier part; their change is null and the helper is 0 (R4: refused).")
A("4. **Fixed attribute as a cube, not a measure filter.** One cube per fixed value keeps R25 (\"a group without records has no row\") exact for every version, at the cost of more cubes (66 of the 103).")
A("5. **E009 to E016 and collateral type.** E3 allows collateral type for E001 to E008 but not E009 to E016, which live in the same per-product cube; the join is present and the descriptions say not defined (as the base model does for M04 to M11).")
A("6. **E100 to E103 by product** use the products of the customer's active loans and accounts (as M49 does, R11); the same cube holds E104 to E107, for which product is not defined (stated in the dimension descriptions).")
A("7. **E136** uses M37's own classification for the numerator (the primary customer of the fee's loan or account, on fee_date) and M49's for the denominator; **E134** classifies applications by the applicant on received_date (as M19).")
A("8. **E135 grains**: the addendum lists E135 with the flow grains, including fiscal ones, so its cube has fiscal dimensions on each part's own date.")
A("")
A("### What I could not implement in Cube (stated in descriptions instead)")
A("")
A("- As in the base model, Cube cannot refuse a query: forbidden or undefined grains that remain possible are stated in the descriptions (quarter or year granularity on snapshot, as-of and YoY snapshot cubes; day on E033-E036 and E126; any grain but calendar month on E134, E136, E137, E140; `report_date` at day grain on E124 and E125, where `report_day` must be used; collateral type with E009-E016; product with E104-E107).")
A("- R4 refusal and incomplete-period notes, and R15 suppression: the answering layer applies them, using `covered_from` / `covered_to` / `window_complete` for trailing windows and the R15 helpers (for YoY, the smaller of the two periods' counts).")
A("- YoY \"no row\": a group with records in only one of the two periods returns a row with a null change (not no row); its R15 helper is 0, which marks it as not a row. The same holds for ratio groups without denominator records, and for count measures sharing a cube with other records (as in the base model).")
A("")

text = open(REPORT).read()
i = text.find("\n## Extended metrics\n")
if i >= 0:
    text = text[:i + 1]
else:
    text = text.rstrip("\n") + "\n\n"
open(REPORT, "w").write(text + "\n".join(L))
print("wrote Extended metrics section:", len(L), "lines")
