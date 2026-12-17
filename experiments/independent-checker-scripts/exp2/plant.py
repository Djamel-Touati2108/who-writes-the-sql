import json, sys
sys.path.insert(0, "/home/claude/indep_check/exp2")
# reuse my comparator pieces
src = open("/home/claude/indep_check/exp2/recompare.py").read()
ns = {}; exec(src[:src.index("def run(s):")].replace('print("ref answers"', '0 and print("ref answers"'), ns)
compare, cube_load = ns["compare"], ns["cube_load"]
import psycopg2
E="/home/claude/exp2"
sample = {s["sid"]: s for s in json.load(open(f"{E}/sample.json"))}
cr = {c["sid"]: c for c in json.load(open(f"{E}/cube_results.json"))}
mine = json.load(open("/home/claude/indep_check/exp2/my_compare.json"))
vm = [o["sid"] for o in mine if o["rule_valid"] and o["outcome"] == "match"]
res = {"first": 0, "largest": 0, "smallest": 0}; miss = {k: [] for k in res}
for sid in vm:
    rows = cr[sid]["rows"]
    con = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender")
    ref = json.load(open(f"{E}/ref/answers/batch{(int(sid[1:])-1)//50+1}.json"))
    sql = [a for a in ref if a["id"] == sid][0]["sql"]
    cur = con.cursor(); cur.execute(sql); rrows = [list(r) for r in cur.fetchall()]; con.close()
    idx = [i for i, r in enumerate(rows) if r[-1] is not None and float(r[-1]) != 0]
    for mode in res:
        if mode == "first": i = idx[0]
        elif mode == "largest": i = max(idx, key=lambda j: abs(float(rows[j][-1])))
        else: i = min(idx, key=lambda j: abs(float(rows[j][-1])))
        p = [list(r) for r in rows]; p[i][-1] = float(p[i][-1]) * 1.01
        bad, dups, *_ = compare(p, rrows)
        if bad or dups: res[mode] += 1
        else: miss[mode].append((sid, rows[i][-1]))
print({k: f"{v} of {len(vm)}" for k, v in res.items()})
for k, v in miss.items(): print(k, v[:6], "count", len(v))
