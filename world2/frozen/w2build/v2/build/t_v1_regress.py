"""v1 regression: the 60 base metric measures on port 4001 return exactly the values in
/home/claude/w2build/model/tests/all_measures_2025_06.json (same queries as tests/run_all_measures.py)."""
import json
from cq import cube, meta
ref = json.load(open('/home/claude/w2build/model/tests/all_measures_2025_06.json'))
SNAP, MONTH = ["2025-06-30", "2025-06-30"], ["2025-06-01", "2025-06-30"]
got = {}
for c in meta(4001)["cubes"]:
    if c["name"].startswith("ext_"):
        continue
    ms = [m["name"] for m in c["measures"] if m["name"].split(".")[1][:1] == "m" and m["name"].split(".")[1][1:3].isdigit()]
    if not ms:
        continue
    td = [d["name"] for d in c["dimensions"] if d["type"] == "time"][0]
    rng = SNAP if "snapshot" in td else MONTH
    d = cube({"measures": ms, "timeDimensions": [{"dimension": td, "dateRange": rng}]}, port=4001)
    row = d[0] if d else {}
    for m in ms:
        got[m] = row.get(m)
diff = {k: (ref.get(k), got.get(k)) for k in set(ref) | set(got) if ref.get(k) != got.get(k)}
print(len(got), "measures returned;", len(ref), "in reference;", len(diff), "differ (exact string comparison)")
for k, v in diff.items(): print(k, v)
json.dump({"n": len(got), "differ": diff}, open("t_v1_regress.json", "w"), indent=1)
