"""Sweep: every extended metric measure (E001-E140) with its R15 helper, one allowed query each:
June 2025 on the cube's counted-by / as-of / reporting time dimension (snapshot and as-of metrics land on 2025-06-30).
Output: tests/ext_all_measures_2025_06.json"""
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen

from ext_cube_query import load

HERE = os.path.dirname(os.path.abspath(__file__))
meta = json.load(urlopen("http://localhost:4001/cubejs-api/v1/meta"))
jobs = []
for c in meta["cubes"]:
    if not c["name"].startswith("ext_"):
        continue
    tdim = [d["name"] for d in c["dimensions"] if d["type"] == "time"][0]
    for m in c["measures"]:
        short = m["name"].split(".")[1]
        if re.match(r"^e\d{3}_", short):
            helper = f"{c['name']}.r15_{short[:4]}_customers"
            jobs.append((short[:4].upper(), m["name"], helper, tdim))


def run(job):
    eid, mname, helper, tdim = job
    q = {"measures": [mname, helper], "timeDimensions": [{"dimension": tdim, "dateRange": ["2025-06-01", "2025-06-30"]}]}
    d = load(q)
    row = (d.get("data") or [{}])[0] if d.get("data") is not None else {}
    return dict(id=eid, measure=mname, query=q, value=row.get(mname), r15=row.get(helper), error=d.get("error"),
                secs=d["_secs"])


with ThreadPoolExecutor(4) as ex:
    res = sorted(ex.map(run, jobs), key=lambda r: r["id"])
json.dump(res, open(os.path.join(HERE, "ext_all_measures_2025_06.json"), "w"), indent=1)
bad = [r for r in res if r["error"] or r["value"] is None]
print(len(res), "measures;", len(bad), "without a value")
for r in bad:
    print(r["id"], r["measure"], (r["error"] or "null")[:300])
print("slowest:", sorted(((r["secs"], r["id"]) for r in res), reverse=True)[:5])
