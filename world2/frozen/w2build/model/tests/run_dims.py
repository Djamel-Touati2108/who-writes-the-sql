import json, urllib.request
from cube_query import load
meta = json.load(urllib.request.urlopen("http://localhost:4001/cubejs-api/v1/meta"))
fails = 0; n = 0
for c in meta["cubes"]:
    ms = [m["name"] for m in c["measures"] if m.get("public", True) and m.get("isVisible", True)]
    if not ms: continue
    tds = [d["name"] for d in c["dimensions"] if d["type"] == "time"]
    dims = [d["name"] for d in c["dimensions"] if d["type"] != "time" and d.get("isVisible", True) and d.get("public", True)]
    td = tds[0] if tds else None
    rng = ["2025-06-30", "2025-06-30"] if td and "snapshot" in td else ["2025-04-01", "2025-06-30"]
    for dm in dims + ([None] if True else []):
        q = {"measures": ms, "dimensions": [dm] if dm else []}
        if td: q["timeDimensions"] = [{"dimension": td, "dateRange": rng}]
        if dm and "fiscal" in dm:
            q["timeDimensions"] = [{"dimension": td, "dateRange": ["2024-11-03", "2025-11-01"]}]
        d = load(q); n += 1
        if "error" in d or not d.get("data"):
            fails += 1; print("FAIL", c["name"], dm, d.get("error", "no rows")[:300])
    print(c["name"], len(dims), "dims ok" , f"last {d['_secs']}s")
print(n, "queries,", fails, "failures")
