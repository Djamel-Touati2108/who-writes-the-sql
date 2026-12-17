import json, yaml, itertools, collections
meta = json.load(open("/home/claude/exp2/meta.json"))
model = yaml.safe_load(open("/home/claude/exp1/cube/model.yml"))
joins = {c["name"]: [j["name"] for j in c.get("joins", [])] for c in model["cubes"]}
print("joins from model.yml:", joins)
dims = {}
for c in meta["cubes"]:
    keep = []
    for d in c["dimensions"]:
        s = d["name"].split(".")[1]
        if d["type"] == "time" or s.endswith("_id") or s in ("snapshot_key", "principal_dollars", "annual_rate_percent", "days_past_due"):
            continue
        if d.get("primaryKey"): continue
        keep.append(d["name"])
    dims[c["name"]] = keep
def reach(c):
    out, st = [], [c]
    while st:
        x = st.pop()
        if x in out: continue
        out.append(x); st += joins.get(x, [])
    return out
fam = {"snapshot": ("balance_snapshots", 5), "loans": ("loans", 4), "collections": ("payments", 1)}
T6 = T4 = INV = 0
for f, (cube, n) in fam.items():
    ds = [d for c in reach(cube) for d in dims[c]]
    g = 1 + len(ds) + len(ds) * (len(ds) - 1) // 2
    s6, s4 = g * 6, g * 4
    inv = g * 2 * n if f == "snapshot" else 0
    T6 += s6 * n; T4 += s4 * n; INV += inv
    print(f, "cubes", reach(cube), "dims", len(ds), "groupings", g, "per metric 6g", s6, "family 6g", s6 * n, "family 4g", s4 * n, "invalid", inv)
    print("   ", ds)
inv4 = 172 * 5
print("TOTAL 6g", T6, "4g", T4, "invalid", INV, f"({100*INV/T6:.2f}%)", "valid 6g", T6 - INV)
# compare with shapes.json
sh = json.load(open("/home/claude/exp2/shapes.json"))
print("shapes.json", len(sh), "compiles", sum(s["compiles"] for s in sh), "rule_valid", sum(s["rule_valid"] for s in sh))
print("4g valid from shapes.json", sum(1 for s in sh if s["grain"] in ("day","week","month","quarter") and s["rule_valid"]))
keys = collections.Counter((s["metric"], tuple(s["dims"]), s["grain"]) for s in sh)
print("duplicate shapes:", sum(v > 1 for v in keys.values()))
inval = [s for s in sh if not s["rule_valid"]]
print("invalid all snapshot q/y:", all(s["kind"] == "snapshot" and s["grain"] in ("quarter", "year") for s in inval))
