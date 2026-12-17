"""Run every probe of probe_set_v1.json through the recipe of its metric and compare.

Usage: python3 check_recipes.py [PROBE_ID ...]
Writes ../recipes_check.json (only when run on the full probe set).
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import psycopg2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)


def load_from_notes():
    """The recipes are read back from the notes in out/recipes_v1, so the check covers the text the notes carry."""
    d = os.path.join(OUT, "recipes_v1", "metrics")
    out = {}
    for f in sorted(os.listdir(d)):
        text = open(os.path.join(d, f)).read()
        m = re.search(r"## SQL recipe\n.*?```sql\n(.*?)\n```", text, re.S)
        out[f[:-3]] = m.group(1)
    return out


R = load_from_notes()
PROBES = os.path.join(OUT, "..", "inputs", "probe_set_v1.json")
DSN = "host=127.0.0.1 port=5433 dbname=world2 user=w2_reader"

GRAIN = {None: "day", "day": "day", "month": "month", "quarter": "quarter", "year": "year",
         "fy": "fiscal_year", "fq": "fiscal_quarter", "fp": "fiscal_period"}


def fiscal_range(cur, years, rng):
    cur.execute("SELECT min(calendar_date), max(calendar_date) FROM fiscal_calendar WHERE fiscal_year = ANY(%s)",
                (list(years),))
    a, b = cur.fetchone()
    return max(str(a), rng[0]), min(str(b), rng[1])


def instantiate(sql, start, end, grain, dim, flt):
    return (sql.replace("{{period_start}}", start).replace("{{period_end}}", end)
            .replace("{{grain}}", grain).replace("{{dimension}}", dim).replace("{{filter}}", flt))


def unsuppressed(sql):
    """Replace the R15 output select with the raw result, so suppressed rows can be checked too."""
    i = sql.index("-- R15 output")
    return sql[:i] + "SELECT period, dim_value, value, n_customers FROM result"


def probe_key(p, key):
    """Map a probe row key to (period, dim_value) as the recipes label them."""
    key = list(key)
    g = p["grain"]
    if g is None:
        period = p["rng"][0]
    elif g == "fy":
        period = "FY" + key.pop(0)
    elif g == "fq":
        y = key.pop(0); q = key.pop(0)
        period = f"{y}-Q{q}"
    elif g == "fp":
        y = key.pop(0); n = key.pop(0)
        period = f"{y}-P{int(n):02d}"
    else:
        period = key.pop(0)
    dim = key[0] if key else "all"
    return period, str(dim)


def close(kind, a, b):
    if a is None or b is None:
        return a is None and b is None
    a = float(a); b = float(b)
    if kind == "count":
        return abs(a - b) < 1e-9
    if kind == "money":
        return abs(a - b) <= max(1.0, abs(b) * 1e-4)
    if kind == "pct":
        return abs(a - b) <= 0.01
    return abs(a - b) <= max(0.01, abs(b) * 1e-4)  # num: averages, medians, ratios per 1,000


def run(p):
    conn = psycopg2.connect(DSN)
    conn.set_session(readonly=True, autocommit=True)
    cur = conn.cursor()
    start, end = p["rng"]
    if p["fy"]:
        start, end = fiscal_range(cur, p["fy"], p["rng"])
    grain = GRAIN[p["grain"]]
    dim = p["dims"][0] if p["dims"] else "none"
    flt = " AND ".join(f"{k}::text IN ({', '.join(repr(str(v)) for v in vals)})"
                       for k, vals in p["filters"].items()) or "TRUE"
    sql = unsuppressed(instantiate(R[p["metric"]], start, end, grain, dim, flt))
    t = time.time()
    try:
        cur.execute(sql)
        got = {(r[0], r[1]): (r[2], r[3]) for r in cur.fetchall()}
        err = None
    except Exception as e:  # noqa: BLE001
        got, err = {}, str(e).splitlines()[0]
    conn.close()
    secs = round(time.time() - t, 1)
    rows, problems = 0, []
    expected = set()
    for r in p["rows"]:
        k = probe_key(p, r["key"])
        if r["mine"] == "absent":  # the independent SQL has no row here (R25)
            if k in got:
                problems.append({"key": k, "issue": "row should be absent", "got": got[k]})
            continue
        expected.add(k)
        rows += 1
        if k not in got:
            problems.append({"key": k, "issue": "missing row", "want": r["mine"]})
            continue
        v, n = got[k]
        if not close(p["kind"], v, r["mine"]):
            problems.append({"key": k, "issue": "value", "got": None if v is None else float(v), "want": r["mine"]})
        if int(n) != int(r["n_customers"]):
            problems.append({"key": k, "issue": "r15 customers", "got": int(n), "want": r["n_customers"]})
    for k in got:
        if k not in expected and not any(probe_key(p, r["key"]) == k for r in p["rows"]):
            problems.append({"key": k, "issue": "extra row", "got": [None if got[k][0] is None else float(got[k][0]), got[k][1]]})
    return {"id": p["id"], "metric": p["metric"], "grain": p["grain"], "dims": p["dims"], "filters": p["filters"],
            "period": [start, end], "rows_expected": rows, "rows_returned": len(got),
            "match": not problems and err is None, "error": err, "problems": problems[:10],
            "n_problems": len(problems), "seconds": secs}


def main():
    probes = json.load(open(PROBES))
    ids = set(sys.argv[1:])
    if ids:
        probes = [p for p in probes if p["id"] in ids or p["metric"] in ids]
    with ThreadPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(run, probes))
    bad = [r for r in res if not r["match"]]
    for r in bad:
        print(r["id"], r["metric"], r["grain"], r["dims"], r["error"], r["n_problems"], r["problems"][:3])
    print(f"{len(res) - len(bad)}/{len(res)} probes match")
    if not ids:
        metrics = sorted({r["metric"] for r in res})
        per_metric = {m: {"probes": sum(r["metric"] == m for r in res),
                          "matched": sum(r["metric"] == m and r["match"] for r in res)} for m in metrics}
        json.dump({"probe_set": "inputs/probe_set_v1.json", "recipes_source": "out/recipes_v1/metrics/*.md (SQL recipe section)",
                   "compared_against": "probe rows' independent SQL values ('mine') and R15 customer counts (n_customers)",
                   "tolerances": {"money": "0.01% or $1", "count": "exact", "pct": "0.01 points",
                                  "num": "0.01 or 0.01%", "r15_customers": "exact"},
                   "probes": len(res), "probes_matched": len(res) - len(bad),
                   "rows_checked": sum(r["rows_expected"] for r in res),
                   "absent_rows_checked": sum(1 for p in probes for r in p["rows"] if r["mine"] == "absent"),
                   "note": ("Each probe is instantiated with its period (fiscal years cut to the probe range via "
                            "fiscal_calendar), grain, first dimension (or none) and filters; the R15 output select is "
                            "replaced by the raw result so values of rows that R15 leaves out are compared too. "
                            "'absent' probe rows (no row in the independent SQL, R25) must be absent."),
                   "recipes": len(metrics),
                   "recipes_all_probes_matched": sum(v["probes"] == v["matched"] for v in per_metric.values()),
                   "per_metric": per_metric, "results": res},
                  open(os.path.join(OUT, "recipes_check.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
