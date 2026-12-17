import json, collections
mine = json.load(open("/home/claude/indep_check/my_results.json"))["results"]
theirs = json.load(open("/home/claude/exp1/run/results.json"))
tk = {(r["session"], r["id"]): r for r in theirs}
print("their count", len(theirs), "unique keys", len(tk))
def tab(rs, key):
    c = collections.Counter((r["rung"], r["cat"] if "cat" in r else r["category"], r[key]) for r in rs)
    return c
mt = tab(mine, "v")
for held in (None, False, True):
    print("== held:", held)
    sub = [r for r in mine if held is None or r["held"] == held]
    c = tab(sub, "v")
    for rung in ("r1","r2","r3"):
        line = []
        for cat in ("covered","uncovered","unanswerable"):
            line.append(f"{cat}: {c[(rung,cat,'correct')]}/{c[(rung,cat,'refused')]}/{c[(rung,cat,'wrong')]}")
        print(rung, " | ".join(line))
print("disagreements:")
for r in mine:
    t = tk[(r["session"], r["id"])]
    if t["outcome"] != r["v"]:
        print(r["session"], r["id"], "theirs", t["outcome"], "mine", r["v"], r.get("why"), r.get("rows"))
print("dropped-empty used:", [(r["session"], r["id"], r["v"]) for r in mine if r.get("dropped_empty")])
