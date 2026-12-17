import json, collections
E = "/home/claude/exp2"
key = json.load(open(f"{E}/adj/key.json"))
v = []
for i in (1, 2, 3): v += json.load(open(f"{E}/adj/verdicts_{i}.json"))
print("verdicts", len(v), "unique ids", len({x['id'] for x in v}), "key", len(key))
unb = {x["sid"]: x for x in json.load(open(f"{E}/adj/verdicts_unblinded.json"))}
cmp = {x["sid"]: x for x in json.load(open(f"{E}/compare.json"))}
invalid = {sid for sid, x in cmp.items() if not x["rule_valid"]}
print("adjudicated == invalid set:", set(key) == invalid == set(unb) == {x['id'] for x in v})
print("labels A/B values:", collections.Counter(tuple(sorted(k.values())) for k in key.values()), "A=engine count", sum(k["A"]=="engine" for k in key.values()))
mine = {}
bad = []
for x in v:
    k = key[x["id"]]
    eng = x["side_A"] if k["A"] == "engine" else x["side_B"]
    ref = x["side_B"] if k["A"] == "engine" else x["side_A"]
    mine[x["id"]] = (x["defined"], eng, ref)
    u = unb[x["id"]]
    if (u["defined"], u["engine"], u["reference"]) != mine[x["id"]]: bad.append((x["id"], mine[x["id"]], (u["defined"], u["engine"], u["reference"])))
print("unblinding errors:", bad)
print("engine:", collections.Counter(m[1] for m in mine.values()))
print("reference:", collections.Counter(m[2] for m in mine.values()))
print("defined:", collections.Counter(m[0] for m in mine.values()))
# by metric family and ref outcome
fam = lambda m: "balance" if m in ("balance_snapshots.outstanding_balance","balance_snapshots.delinquent_balance_90d") else ("rate" if "rate" in m else "count")
c = collections.Counter((fam(cmp[s]["metric"]), cmp[s]["outcome"], mine[s][2]) for s in mine)
for k, n in sorted(c.items()): print(k, n)
print("partly:", [(s, cmp[s]["metric"], cmp[s]["grain"], cmp[s]["dims"]) for s in mine if mine[s][0] != "no"])
print("by metric:", collections.Counter(cmp[s]["metric"] for s in mine))
# check prompts do not reveal engine
for i in (1,2,3):
    p = open(f"{E}/adj/prompt_{i}.txt").read()
    print("prompt", i, len(p), "mentions cube/engine:", p.lower().count("cube"), p.lower().count("engine"), p.lower().count("semantic layer"))
