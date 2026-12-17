import sys, json
sys.path.insert(0, "/home/claude/indep_check")
import rs_funcs as R
mine = json.load(open("/home/claude/indep_check/my_results.json"))["results"]
R.close = lambda g, c: abs(c - g) <= 1e-6 * max(1, abs(g))
for r in mine:
    if r["v"] != "correct" or not r.get("rows"): continue
    rows = [[None if x == "None" else x for x in row] for row in r["rows"]]
    ok, why, _ = R.compare(r["id"], R.exam[r["id"]]["gold"]["rows"], rows)
    if not ok: print("tolerance-dependent:", r["session"], r["id"], r["rows"], R.exam[r["id"]]["gold"]["rows"])
# rate given as fraction?
for r in mine:
    if r["v"]=="correct" and r["id"] in R.RATE and r.get("rows"):
        R.close = lambda g, c: abs(c - g) <= 1e-6 * max(1, abs(g))
        rows=r["rows"]
        vals=[float(x) for row in rows for x in row if R.num(x) is not None]
        if all(v<1 for v in vals) and any(v>0 for v in vals): print("fraction form:", r["session"], r["id"], rows)
print("done")
