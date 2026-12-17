import json, collections
mine = json.load(open("/home/claude/indep_check/my_results_1b.json"))["results"]
theirs = json.load(open("/home/claude/exp1b/run/results.json"))
tk = {(r["session"], r["id"]): r for r in theirs}
print("theirs", len(theirs), len(tk))
for held in (None, False, True):
    c = collections.Counter((r["rung"], r["cat"], r["v"]) for r in mine if held is None or r["held"] == held)
    print("== held", held)
    for rung in ("r2","r3"):
        print(rung, " | ".join(f"{cat}: {c[(rung,cat,'correct')]}/{c[(rung,cat,'refused')]}/{c[(rung,cat,'wrong')]}" for cat in ("covered","uncovered","unanswerable")))
for r in mine:
    t = tk.get((r["session"], r["id"]))
    if t is None or t["outcome"] != r["v"]: print("DIFF", r["session"], r["id"], t and t["outcome"], r["v"], r.get("why"))
print("dropped empty:", [(r["session"],r["id"]) for r in mine if r.get("dropped_empty")])
print("errors:", [(r["session"],r["id"],r["why"]) for r in mine if str(r.get("why","")).startswith("error")])
by = collections.defaultdict(list)
for r in mine: by[(r["id"], r["rung"])].append(r)
for q in sorted({r["id"] for r in mine}):
    s = []
    for rung in ("r2","r3"):
        c = collections.Counter(x["v"] for x in by[(q,rung)]); s.append(f"{c['correct']}/{c['refused']}/{c['wrong']}")
    if s != ["5/0/0","5/0/0"]: print(q, "H" if by[(q,'r2')][0]["held"] else " ", s)
