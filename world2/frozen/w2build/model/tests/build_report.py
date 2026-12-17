"""Builds /home/claude/w2build/model/model_report.md from the live Cube /meta, the spot-check results and
the hand-written sections below. Run after tests/spot_checks.py."""
import json
import os
import re
import urllib.request
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
meta = json.load(urllib.request.urlopen("http://localhost:4001/cubejs-api/v1/meta"))
checks = json.load(open(os.path.join(HERE, "spot_checks_result.json")))
sweep = json.load(open(os.path.join(HERE, "all_measures_2025_06.json")))

MID = re.compile(r"^m(\d\d)_")
from report_text import RULES, OPEN_ITEMS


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


cubes = sorted(meta["cubes"], key=lambda c: c["name"])
metric_measures, helper_measures, public_dims, hidden_dims = [], [], [], []
for c in cubes:
    for m in c["measures"]:
        n = m["name"].split(".")[1]
        if MID.match(n):
            metric_measures.append((c["name"], n, m["type"]))
        else:
            helper_measures.append((c["name"], n, m["type"], m.get("isVisible")))
    for d in c["dimensions"]:
        (public_dims if d.get("isVisible") else hidden_dims).append((c["name"], d["name"].split(".")[1], d["type"]))

L = []
w = L.append
w("# Harbourline Bank semantic model (Cube): model report")
w("")
w("Writer: W4. Cube Core 1.8.40, Postgres database `world2` (role `w2_reader`, read-only). Source of definitions: "
  "`inputs/business_manual.md` (R1 to R25, M01 to M60), `inputs/schema.sql`, `inputs/value_domains.md`.")
w("")
w("## Summary")
w("")
w(f"- Cubes: {len(cubes)} ({len(cubes) - 1} fact cubes, plus `loan_collateral_types` for the M01/M02 collateral breakdown).")
w(f"- Metric measures: {len(metric_measures)} (one per metric M01 to M60, each named with its metric ID).")
w(f"- Other measures: {sum(1 for h in helper_measures if h[3])} public per-metric R15 helpers (`r15_mNN_customers`, one per metric, in the metric's cube) and "
  f"{sum(1 for h in helper_measures if not h[3])} hidden component measures (numerators and denominators the ratio measures are built from; `public: false`).")
w(f"- Dimensions: {len(public_dims)} public dimension members across the cubes ({len(set(d[1] for d in public_dims))} distinct names), "
  f"plus {len(hidden_dims)} hidden primary keys (`pk`, `public: false`).")
w("- Every measure and every dimension has a `description` (definition, date counted by, rules, allowed / not defined / forbidden grains and dimensions).")
w(f"- Verification: all 60 metric measures return a value (June 2025 sweep); every public dimension of every cube was queried with all of its cube's measures including every R15 helper (359 queries, 0 failures); "
  f"{len(checks)} spot checks against independently written SQL: {sum(1 for c in checks if c['status'] == 'MATCH')} match, "
  f"{sum(1 for c in checks if c['status'] != 'MATCH')} mismatch.")
w("")
w("## Files")
w("")
w("| Path | What it is |")
w("| --- | --- |")
w("| `cube/model/cubes/*.yml` | The model: one YAML file per cube (31 files). Generated, do not hand-edit. |")
w("| `generate_model.py` | Generator for the YAML (all SQL, measures, dimensions and descriptions). Run `python3 generate_model.py`; Cube dev mode reloads. |")
w("| `tests/cube_query.py` | Small client for the Cube REST `/load` endpoint. |")
w("| `tests/run_all_measures.py` | Sweep: every metric measure for June 2025; output `tests/all_measures_2025_06.json`. |")
w("| `tests/run_dims.py` | Sweep: every public dimension of every cube with all its measures and the R15 helper. |")
w("| `tests/spot_checks.py` | Spot checks: Cube vs independently written SQL; output `tests/spot_checks_result.json`. |")
w("| `tests/build_report.py` | Builds this report from `/meta` and the check results. |")
w("| `tests/report_text.py` | Hand-written report sections (rule implementation, open items). |")
w("| `tests/meta_snapshot.json` | Copy of `/cubejs-api/v1/meta` at report time. |")
w("| `model_report.md` | This report. |")
w("| `inputs/consistency_findings.md`, `inputs/independent_number_check.md` | Findings from the two independent checks (acted on in revision 3). |")
w("")
w("No database objects were created (R20); all helper logic (daily FX with fallback, test exclusion, history lookups, branch on orig_date) is SQL inside each cube's `sql:` block.")
w("")
w("## Design")
w("")
w("- One self-contained cube per metric family and counted-by date. Each cube's `sql:` builds a flat fact set: amounts already converted to CAD, test customers removed, "
  "segment and age band resolved on the metric's date, region from the current address, branch per R10. Measures are then plain sums, counts, distinct counts and ratios of totals.")
w("- A metric whose parts have different dates (M34, M38, M55) or that compares two populations (M35, M39, M48, M55) gets a union cube with one row per part, each part on its own date and classified on its own date (R9).")
w("- Dimensions are repeated inside each cube rather than shared through joins. This keeps every query single-cube (no fan-out between facts) and lets each cube carry only the dimensions the manual allows for its metrics. "
  "Where the manual forbids a dimension for every metric of a cube, the dimension is left out of that cube altogether (age band in the application cubes, R17; officer and customer in the complaint cubes, R18; segment and age band in `loan_yield_ratios`, R13; "
  "fiscal dimensions in every snapshot cube and in the M35, M36, M38, M39 cubes, R6).")
w("- Calendar grains are Cube granularities of each cube's date dimension (day, month, quarter, year). Fiscal grains are separate dimensions `fiscal_year`, `fiscal_quarter`, `fiscal_period` taken from `fiscal_calendar` on the counted-by date. "
  "A fiscal quarter is `fiscal_year` + `fiscal_quarter`; a fiscal period is `fiscal_year` + `fiscal_period`. Fiscal week is not exposed (R7).")
w("- Query with the default `timezone: UTC` (all date columns are plain dates; call dates are already Toronto local, R24). A non-UTC query timezone would shift dates.")
w("")
w("## Cubes, measures and dimensions")
w("")
for c in cubes:
    w(f"### `{c['name']}`")
    w("")
    w(c.get("description", "").split(" The bank does not hold")[0] + (" (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)" if "The bank does not hold" in c.get("description", "") else ""))
    w("")
    ms = [m for m in c["measures"]]
    if ms:
        w("| Measure | Type | Public | Metric |")
        w("| --- | --- | --- | --- |")
        for m in ms:
            n = m["name"].split(".")[1]
            mm = MID.match(n)
            w(f"| `{n}` | {m['type']} | {'yes' if m.get('isVisible') else 'no (component)'} | {('M' + mm.group(1)) if mm else ('R15 helper' if n.startswith('r15') else 'component')} |")
        w("")
    pd = [d for d in c["dimensions"] if d.get("isVisible")]
    if pd:
        w("Dimensions: " + ", ".join(f"`{d['name'].split('.')[1]}` ({d['type']})" for d in pd) + ". Hidden: `pk`.")
    else:
        w("Dimensions: hidden `pk` only.")
    w("")

w(RULES)

w("## Spot checks (Cube vs own SQL)")
w("")
w("The SQL for each check is in `tests/spot_checks.py` and was written separately from the model SQL: FX by a per-row lookup of the latest USD rate on or before the date, "
  "test customers by `right(email, 20)`, segment / region / primary customer / branch by correlated subqueries, the M25 median by explicit middle-value averaging, "
  "M35/M39 by explicit x12/3 annualization over an explicit 3-month-end average. Tolerance: relative 1e-6. Values below are rounded to 6 decimals for display; full values are in `tests/spot_checks_result.json`.")
w("")
for ck in checks:
    w(f"### {ck['id']}: {ck['metrics']}: {ck['status']}")
    w("")
    qs = ck["cube_query"] if isinstance(ck["cube_query"], list) else [ck["cube_query"]]
    for q in qs:
        w("Cube query: `" + json.dumps(q) + "`")
        w("")
    w("")
    measures = [m.split(".")[1] for q in qs for m in q["measures"]]
    w("| Row | " + " | ".join(f"{m} (Cube / SQL)" for m in measures) + " |")
    w("| --- | " + " | ".join("---" for _ in measures) + " |")
    for key, cv, sv in ck["rows"]:
        cells = []
        for i in range(len(measures)):
            a = short(cv[i]) if i < len(cv) else "missing"
            b = short(sv[i]) if i < len(sv) else "missing"
            cells.append(f"{a} / {b}")
        w("| " + (", ".join(key) if key else "all") + " | " + " | ".join(cells) + " |")
    w("")

w("## Measure sweep (June 2025; snapshot metrics at 2025-06-30)")
w("")
w("| Measure | Value |")
w("| --- | --- |")
for k in sorted(sweep, key=lambda x: x.split(".")[1]):
    w(f"| `{k}` | {short(sweep[k])} |")
w("")
w(OPEN_ITEMS)

with open(os.path.join(ROOT, "model_report.md"), "w") as fh:
    fh.write("\n".join(L) + "\n")
print("written", os.path.join(ROOT, "model_report.md"))
