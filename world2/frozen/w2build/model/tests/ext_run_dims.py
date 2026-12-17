"""Dimension sweep for the ext cubes: for every ext cube, every public dimension is queried with all of the cube's
public measures (metric measures and R15 helpers), one dimension per query, June 2025 (snapshot and as-of metrics on
2025-06-30); cubes with the collateral join also get loan_collateral_types.collateral_type.
Output: tests/ext_dims_result.json"""
import json
import os
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen

from ext_cube_query import load

HERE = os.path.dirname(os.path.abspath(__file__))
meta = json.load(urlopen("http://localhost:4001/cubejs-api/v1/meta"))
jobs = []
for c in meta["cubes"]:
    if not c["name"].startswith("ext_"):
        continue
    times = [d["name"] for d in c["dimensions"] if d["type"] == "time"]
    measures = [m["name"] for m in c["measures"]]
    dims = [d["name"] for d in c["dimensions"] if d["type"] != "time"]
    if any(j for j in (c.get("joins") or [])) or c["name"] in ("ext_loan_snapshots_mtg",):
        pass
    for d in dims + [t for t in times[1:]]:
        jobs.append((c["name"], d, measures, times[0]))
    if c["name"].startswith(("ext_loan_snapshots_", "ext_yoy_outstanding_loan_balance")) and not c["name"].endswith("_dpd"):
        jobs.append((c["name"], "loan_collateral_types.collateral_type", measures, times[0]))


def run(job):
    cube, dim, measures, tdim = job
    q = {"measures": measures, "dimensions": [dim], "timeDimensions": [{"dimension": tdim, "dateRange": ["2025-06-01", "2025-06-30"]}],
         "limit": 50}
    if dim.endswith("report_day"):
        q = {"measures": measures, "timeDimensions": [{"dimension": dim, "dateRange": ["2025-06-01", "2025-06-30"], "granularity": "day"}], "limit": 50}
    d = load(q)
    return dict(cube=cube, dimension=dim, rows=len(d.get("data") or []), error=(d.get("error") or None), secs=d["_secs"])


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(run, jobs))
json.dump(res, open(os.path.join(HERE, "ext_dims_result.json"), "w"), indent=1)
bad = [r for r in res if r["error"] or r["rows"] == 0]
print(len(res), "queries over", len({r["cube"] for r in res}), "cubes;", len(bad), "failures or empty")
for r in bad:
    print(r)
