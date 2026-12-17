"""Score every answer file against the frozen exam. Writes run/results.json and prints a summary.

A session is used only if it is listed in run/sessions_ok.json (tool count checked = 2).
"""
import json, pathlib, sys, collections, hashlib
sys.path.insert(0, "/home/claude/exp1b/run")
from grade import score, cube_sql

X = pathlib.Path("/home/claude/exp1")
E = pathlib.Path("/home/claude/exp1b")
frozen = (X / "exam/frozen/exam_frozen.json").read_bytes()
want = (X / "exam/frozen/exam_frozen.sha256").read_text().split()[0]
assert hashlib.sha256(frozen).hexdigest() == want, "frozen exam changed"
exam = {it["id"]: it for it in json.loads(frozen)["items"]}
index = {s["session"]: s for s in json.loads((E / "run/prompts/index.json").read_text())}
ok = json.loads((E / "run/sessions_ok.json").read_text())

results = []
for name in sorted(ok):
    meta = index[name]
    path = E / "run/answers" / f"{name}.json"
    try:
        answers = {a["id"]: a for a in json.loads(path.read_text())}
    except Exception as e:
        print("unreadable", name, e)
        continue
    for qid in meta["order"]:
        a = answers.get(qid)
        outcome, detail, rows = score(exam[qid], a) if a else ("wrong", "no answer", None)
        gen_sql = a.get("sql") if a and a.get("answer_type") == "sql" else None
        if a and a.get("answer_type") == "metric_query":
            try:
                gen_sql = cube_sql(a["query"])
            except Exception:
                gen_sql = None
        results.append({"session": name, "rung": meta["rung"], "run": meta["run"], "id": qid,
                        "category": exam[qid]["category"], "held_back": exam[qid]["held_back"],
                        "outcome": outcome, "detail": detail,
                        "answer": a, "sql_run": gen_sql,
                        "result": [[str(v) for v in r] for r in rows[:20]] if rows else None})
(E / "run/results.json").write_text(json.dumps(results, indent=1, default=str))

tab = collections.Counter((r["rung"], r["category"], r["outcome"]) for r in results)
for rung in ("r2", "r3"):
    for cat in ("covered", "uncovered", "unanswerable"):
        c, f, w = (tab[(rung, cat, o)] for o in ("correct", "refused", "wrong"))
        print(f"{rung} {cat:12} correct {c:3}  refused {f:3}  wrong {w:3}  (n={c+f+w})")
