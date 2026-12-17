import json, sys
sys.path.insert(0, '.')
from specs import S
chk = json.load(open('checks.json'))
# R4-corrected R15 results for origination/opening questions
fix = {"Q085": (54, 19), "Q136": (14, 0), "Q158": (4, 0), "Q160": (11, 2), "Q214": (11, 4), "Q221": (4, 0),
       "Q132": (1, 0), "Q163": (1, 0), "Q217": (1, 0)}
order = lambda r: int(r[1:])
tags = []
for s in S:
    c = chk[s["id"]]
    why = dict(s["static"])
    main = c.get("main") or c.get("cust")
    # R2
    usd = sum(v.get("usd", 0) for v in c.values())
    if s["money"] and usd > 0:
        why["R2"] = "USD amounts enter the answer (convert each row at the rate on its counted/snapshot date)"
    # R15
    rows, lt10 = (main["rows"], main["rows_lt10"])
    if s["id"] in fix:
        rows, lt10 = fix[s["id"]]
    if lt10 > 0:
        why["R15"] = f"{lt10} of {rows} rows have fewer than 10 customers and must be left out (no total row)"
    # R25
    m = c.get("main")
    if s["r25"] and m and s["chk"]["dims"]:
        bits = []
        if m["zero_num_rows"] > 0:
            bits.append(f"{m['zero_num_rows']} groups have population records but a zero numerator: they show 0, not no row")
        if m["lt10_num_only"] != m["rows_lt10"]:
            bits.append(f"R15 must use the population's customers (numerator-only customers would suppress {m['lt10_num_only']} rows instead of {m['rows_lt10']})")
        if bits:
            why["R25"] = "; ".join(bits)
    if s["dom"] and m and m["rows"] < s["dom"]:
        why["R25"] = f"only {m['rows']} of {s['dom']} groups have records: groups with none have no row, not 0"
    rules = sorted(why, key=order)
    tags.append({"id": s["id"], "rules": rules, "why": {r: why[r] for r in rules}, "metrics": s["metrics"]})
qs = [q["id"] for q in json.load(open('../inputs/covered_questions.json'))]
assert sorted(qs) == sorted(t["id"] for t in tags), set(qs) ^ set(t["id"] for t in tags)
tags.sort(key=lambda t: qs.index(t["id"]))
json.dump(tags, open('../out/tags.json', 'w'), indent=1)
from collections import Counter
cnt = Counter(min(len(t["rules"]), 4) for t in tags)
print(dict(sorted(cnt.items())))
print(Counter(len(t["rules"]) for t in tags))
rc = Counter(r for t in tags for r in t["rules"]); print(sorted(rc.items(), key=lambda x: order(x[0])))
for t in tags: print(t["id"], t["metrics"], t["rules"])
