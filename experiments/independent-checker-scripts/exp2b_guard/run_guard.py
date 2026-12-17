import json, importlib.util, hashlib, collections, traceback, copy
P = "/home/claude/exp2b/guard.py"
print("sha256", hashlib.sha256(open(P, "rb").read()).hexdigest())
spec = importlib.util.spec_from_file_location("guard_under_test", P); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
UNSURE = G._MSG_UNSURE
def run(q):
    qq = copy.deepcopy(q)
    # detect hidden exceptions: call the inner check directly too
    crashed = None
    try:
        if any(isinstance(m, str) and m.startswith("balance_snapshots.") for m in (qq.get("measures") or [])):
            G._check_snapshot(copy.deepcopy(q), G._dt.date.today())
    except Exception as e:
        crashed = repr(e)
    try:
        d, r = G.guard(qq)
    except Exception as e:
        return "allow", "CRASH " + repr(e), True
    return d, r, crashed
def score(items, truth_key):
    c = collections.Counter(); bad = []
    for it in items:
        d, r, crash = run(it["query"])
        f = it[truth_key]
        if crash: c["crash"] += 1
        if r == UNSURE: c["unsure_block"] += 1
        if f == 1 and d != "block": c["missed"] += 1; bad.append(("missed", it.get("tid") or it.get("aid"), r))
        elif f == 0 and d == "block": c["overblocked"] += 1; bad.append(("over", it.get("tid") or it.get("aid"), r))
        c[(f, d)] += 1
        it["_d"], it["_r"] = d, r
    return c, bad
T = json.load(open("/home/claude/exp2b/testset.json"))
c, bad = score(T, "forbidden")
print("MAIN", dict(c)); print(bad[:10])
print("period blocked:", sum(1 for t in T if t["kind"] == "period" and t["_d"] == "block"))
print("by source:", collections.Counter((t["source"], t["forbidden"], t["_d"]) for t in T))
q10 = [t for t in T if t["source"] == "exp2" and t["kind"] == "snapshot" and t["grain"] == "quarter" and t["forbidden"] == 0]
print("10 valid quarter shapes:", len(q10), collections.Counter(t["_d"] for t in q10))
A = [a for a in json.load(open("/home/claude/exp2b/adv/adv_truth.json")) if a["status"] == "scored"]
c2, bad2 = score(A, "forbidden")
print("ADV", len(A), dict(c2))
for b in bad2: print(b)
print("adv period-only blocked:", [a["aid"] for a in A if not any(m.startswith("balance_snapshots.") for m in a["query"].get("measures", [])) and a["_d"] == "block"])
y = {"measures": ["balance_snapshots.outstanding_balance"], "timeDimensions": [{"dimension": "balance_snapshots.snapshot_date", "dateRange": ["2025-01-01", "2025-12-31"], "granularity": "year"}]}
print("7.5x year query:", G.guard(y))
print("block reasons main:", collections.Counter(t["_r"][:40] for t in T if t["_d"] == "block"))
json.dump([{"aid": a["aid"], "d": a["_d"], "r": a["_r"]} for a in A], open("/home/claude/indep_check/exp2b_guard/my_adv_guard.json", "w"), indent=1)
