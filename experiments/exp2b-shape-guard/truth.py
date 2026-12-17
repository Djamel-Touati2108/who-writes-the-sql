"""Experiment 2b ground truth: a query is forbidden when one of its output groups combines rows from more than one
snapshot date (PROTOCOL.md). Row-level dimension values come from Cube itself, so they group exactly as Cube does.

Writes testset.json: every test query with its truth label.
"""
import json, time, copy, urllib.request, urllib.parse
import pandas as pd

shapes = json.load(open("/home/claude/exp2/shapes.json"))
SNAP_DIMS = sorted({d for s in shapes if s["kind"] == "snapshot" for d in s["dims"]})


def load(q):
    url = "http://localhost:4000/cubejs-api/v1/load?" + urllib.parse.urlencode({"query": json.dumps(q)})
    for _ in range(600):
        with urllib.request.urlopen(url, timeout=300) as r:
            d = json.loads(r.read())
        if d.get("error") == "Continue wait":
            time.sleep(1)
            continue
        if "error" in d:
            raise RuntimeError(d["error"])
        return d["data"]


frames = []
for rng in (["2025-01-01", "2025-12-31"], ["2026-09-30", "2026-09-30"]):
    q = {"measures": ["balance_snapshots.active_loans"], "dimensions": SNAP_DIMS + ["loans.loan_id"],
         "timeDimensions": [{"dimension": "balance_snapshots.snapshot_date", "dateRange": rng, "granularity": "day"}],
         "limit": 50000}
    frames.append(pd.DataFrame(load(q)))
rows = pd.concat(frames)
rows = rows[pd.to_numeric(rows["balance_snapshots.active_loans"]) > 0].copy()
rows["date"] = rows["balance_snapshots.snapshot_date.day"].str[:10]
assert not rows.duplicated(["date", "loans.loan_id"]).any(), "one row per loan per date expected"
rows = rows.fillna("<null>")
d = pd.to_datetime(rows["date"])
rows["b_day"] = rows["date"]
rows["b_week"] = (d - pd.to_timedelta(d.dt.weekday, unit="D")).dt.strftime("%Y-%m-%d")
rows["b_month"] = d.dt.strftime("%Y-%m")
rows["b_quarter"] = d.dt.year.astype(str) + "Q" + d.dt.quarter.astype(str)
rows["b_year"] = d.dt.year.astype(str)
print("active snapshot rows:", len(rows), "dates:", rows["date"].nunique())


def forbidden(q):
    td = q["timeDimensions"][0]
    lo, hi = td["dateRange"]
    sub = rows[(rows["date"] >= lo) & (rows["date"] <= hi)]
    keys = list(q["dimensions"]) + ([f"b_{td['granularity']}"] if td.get("granularity") else [])
    if not keys:
        return int(sub["date"].nunique() > 1), int(sub["date"].nunique())
    m = sub.groupby(keys)["date"].nunique().max() if len(sub) else 0
    return int(m > 1), int(m)


tests = []
for s in shapes:
    t = {"source": "exp2", "metric": s["metric"], "kind": s["kind"], "dims": s["dims"], "grain": s["grain"],
         "exp2_rule_valid": s["rule_valid"], "query": s["query"]}
    tests.append(t)
for s in shapes:   # 860 extras: snapshot metric, no grain, all of 2025
    if s["kind"] == "snapshot" and s["grain"] is None:
        q = copy.deepcopy(s["query"])
        q["timeDimensions"][0]["dateRange"] = ["2025-01-01", "2025-12-31"]
        tests.append({"source": "extra", "metric": s["metric"], "kind": "snapshot", "dims": s["dims"], "grain": None,
                      "exp2_rule_valid": None, "query": q})
cache = {}
for t in tests:
    if t["kind"] == "period":
        t["forbidden"], t["max_dates_per_group"] = 0, 0
        continue
    td = t["query"]["timeDimensions"][0]
    k = (tuple(t["dims"]), td.get("granularity"), tuple(td["dateRange"]))
    if k not in cache:
        cache[k] = forbidden(t["query"])
    t["forbidden"], t["max_dates_per_group"] = cache[k]
for i, t in enumerate(tests):
    t["tid"] = f"T{i:05d}"
json.dump(tests, open("/home/claude/exp2b/testset.json", "w"))

import collections
print("tests:", len(tests), collections.Counter(t["source"] for t in tests))
print("forbidden by source:", collections.Counter((t["source"], t["forbidden"]) for t in tests))
print("exp2 rule vs truth:", collections.Counter((t["exp2_rule_valid"], t["forbidden"]) for t in tests if t["source"] == "exp2" and t["kind"] == "snapshot"))
print("snapshot forbidden by grain:", collections.Counter((t["source"], t["grain"], t["forbidden"]) for t in tests if t["kind"] == "snapshot"))
