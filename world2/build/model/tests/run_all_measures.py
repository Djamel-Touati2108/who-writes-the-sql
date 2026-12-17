import json, urllib.request
from cube_query import load
meta = json.load(urllib.request.urlopen("http://localhost:4001/cubejs-api/v1/meta"))
SNAP = ["2025-06-30", "2025-06-30"]
MONTH = ["2025-06-01", "2025-06-30"]
results = {}
for c in meta["cubes"]:
    ms = [m["name"] for m in c["measures"] if m["name"].split(".")[1][:1] == "m" and m["name"].split(".")[1][1:3].isdigit()]
    if not ms: continue
    tds = [d["name"] for d in c["dimensions"] if d["type"] == "time"]
    td = tds[0]
    rng = SNAP if "snapshot" in td else MONTH
    q = {"measures": ms, "timeDimensions": [{"dimension": td, "dateRange": rng}]}
    d = load(q)
    if "error" in d:
        print(c["name"], "ERROR", d["error"][:500]); continue
    row = d["data"][0] if d["data"] else {}
    print(c["name"], td, rng, f"{d['_secs']}s")
    for m in ms:
        print("   ", m, row.get(m))
        results[m] = row.get(m)
json.dump(results, open("all_measures_2025_06.json", "w"), indent=1)
print(len(results), "measures returned;", sum(1 for v in results.values() if v is None), "null")
