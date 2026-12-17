import json, collections
mine = json.load(open("/home/claude/indep_check/my_results.json"))["results"]
by = collections.defaultdict(list)
for r in mine: by[(r["id"], r["rung"])].append(r)
ids = sorted({r["id"] for r in mine})
print("qid held | r1 c/f/w | r2 | r3 | distinct result sets r1 r2 r3")
for q in ids:
    s = []
    d = []
    for rung in ("r1","r2","r3"):
        rs = by[(q,rung)]
        c = collections.Counter(r["v"] for r in rs)
        s.append(f"{c['correct']}/{c['refused']}/{c['wrong']}")
        d.append(len({json.dumps(sorted(r.get("rows") or [["REFUSE"]])) for r in rs}))
    print(q, "H" if rs[0]["held"] else " ", " | ".join(s), "|", d)
