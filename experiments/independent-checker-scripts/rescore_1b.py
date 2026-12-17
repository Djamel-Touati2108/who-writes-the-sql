"""Independent rescoring of exp1b with my own functions (rs_funcs.py), not run/grade.py."""
import sys, json, hashlib
sys.path.insert(0, "/home/claude/indep_check")
import rs_funcs as R
X = "/home/claude/exp1b"
assert hashlib.sha256(open("/home/claude/exp1/exam/frozen/exam_frozen.json","rb").read()).hexdigest().startswith("238206811cbf")
index = {s["session"]: s for s in json.load(open(f"{X}/run/prompts/index.json"))}
out, problems = [], []
for name in sorted(index):
    meta = index[name]; rung = meta["rung"]
    try: ans = json.load(open(f"{X}/run/answers/{name}.json"))
    except Exception as e: problems.append(f"{name}: unreadable {e}"); continue
    if not isinstance(ans, list): problems.append(f"{name}: not list"); continue
    ids = [a.get("id") for a in ans]
    if sorted(ids) != sorted(meta["order"]): problems.append(f"{name}: ids mismatch")
    if len(ids) != len(set(ids)): problems.append(f"{name}: dup ids")
    for a in ans:
        extra = set(a) - {"id","answer_type","sql","query","reason"}
        if extra: problems.append(f"{name} {a.get('id')}: extra keys {extra}")
    amap = {a["id"]: a for a in ans}
    for qid in meta["order"]:
        q = R.exam[qid]; a = amap.get(qid)
        rec = {"session": name, "rung": rung, "id": qid, "cat": q["category"], "held": q["held_back"]}
        t = a.get("answer_type") if a else None
        allowed = {"sql","refuse"} if rung == "r2" else {"metric_query","refuse"}
        if t not in allowed: problems.append(f"{name} {qid}: type {t}")
        if t == "sql" and not (isinstance(a.get("sql"), str) and a["sql"].strip()): problems.append(f"{name} {qid}: empty sql")
        if t == "metric_query" and not isinstance(a.get("query"), dict): problems.append(f"{name} {qid}: bad query")
        if t == "refuse":
            rec["v"] = "correct" if q["gold"]["type"] == "refuse" else "refused"; rec["why"] = a.get("reason","")
        elif q["gold"]["type"] == "refuse":
            rec["v"] = "wrong"; rec["why"] = "answered unanswerable"
        else:
            try:
                rows = R.run_sql(a["sql"]) if t == "sql" else R.run_cube(a["query"])[0]
                ok, why, dropped = R.compare(qid, q["gold"]["rows"], rows)
                rec.update(v="correct" if ok else "wrong", why=why, dropped_empty=dropped,
                           rows=[[str(x) for x in r] for r in rows[:30]])
            except Exception as e:
                rec.update(v="wrong", why="error: " + str(e)[:200])
        out.append(rec)
json.dump({"results": out, "problems": problems}, open("/home/claude/indep_check/my_results_1b.json","w"), indent=1, default=str)
print(len(out), "answers;", problems)
