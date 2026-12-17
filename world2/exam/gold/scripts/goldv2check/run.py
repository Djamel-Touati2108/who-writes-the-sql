import json, sys, os, time, decimal, datetime
import psycopg2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from questions_sql import A

conn = psycopg2.connect(host="127.0.0.1", port=5433, dbname="world2", user="w2_reader")
conn.set_session(readonly=True, autocommit=True)


def conv(v):
    if isinstance(v, decimal.Decimal):
        return float(round(v, 6))
    if isinstance(v, float):
        return round(v, 6)
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.isoformat()
    return v


def run(sql):
    with conn.cursor() as cur:
        cur.execute("SET statement_timeout = '600s'")
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        return [{c: conv(v) for c, v in zip(cols, row)} for row in cur.fetchall()]


qs = json.load(open(os.path.join(os.path.dirname(__file__), "inputs/questions.json")))
only = set(sys.argv[1:])
outp = os.path.join(os.path.dirname(__file__), "out/answers.json")
prev = {}
if only and os.path.exists(outp):
    prev = {a["id"]: a for a in json.load(open(outp))}
out = []
for q in qs:
    qid = q["id"]
    if only and qid not in only:
        if qid in prev:
            out.append(prev[qid])
        continue
    spec = A[qid]
    rec = {"id": qid, "question": q["question"], "decision": spec["decision"]}
    if spec["decision"] == "refuse":
        rec.update(refusal_reason=spec["refusal_reason"], sql=None, result=None)
    else:
        t = time.time()
        rec["refusal_reason"] = None
        rec["sql"] = spec["sql"]
        try:
            rec["result"] = run(spec["sql"])
        except Exception as e:
            rec["result"] = None
            rec["error"] = str(e)
        if q.get("first_part_question"):
            fp = {"question": q["first_part_question"], "sql": spec["first"]}
            try:
                fp["result"] = run(spec["first"])
            except Exception as e:
                fp["result"] = None
                fp["error"] = str(e)
            rec["first_part"] = fp
        if spec.get("covered"):
            rec["covered_dates"] = spec["covered"]
        print(qid, f"{time.time()-t:.1f}s", "ERR" if "error" in rec else len(rec["result"] or []), flush=True)
    rec["rules_applied"] = spec["rules"]
    rec["notes"] = spec.get("notes", "")
    out.append(rec)
os.makedirs(os.path.dirname(outp), exist_ok=True)
json.dump(out, open(outp, "w"), indent=1)
