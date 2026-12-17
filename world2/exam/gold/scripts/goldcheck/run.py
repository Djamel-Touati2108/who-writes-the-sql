"""Run every question spec and write out/answers.json.
Usage: python3 run.py [QIDS...]   (no args = all; results cached by SQL hash in out/cache)"""
import sys, json, hashlib, os, datetime, decimal, time
import psycopg2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec import ANS  # noqa: E402
import spec_q1, spec_q2, spec_q3  # noqa: F401,E402  (register entries)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CACHE = os.path.join(OUT, "cache")
os.makedirs(CACHE, exist_ok=True)


def conv(v):
    if isinstance(v, decimal.Decimal):
        f = float(v)
        return int(f) if f.is_integer() and abs(f) < 2**53 and v == v.to_integral_value() and '.' not in str(v) else f
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.isoformat()
    return v


def run_sql(cur, sql):
    h = hashlib.sha1(sql.encode()).hexdigest()
    p = os.path.join(CACHE, h + ".json")
    if os.path.exists(p):
        return json.load(open(p))
    t = time.time()
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = [{c: conv(v) for c, v in zip(cols, r)} for r in cur.fetchall()]
    json.dump(rows, open(p, "w"))
    print(f"   ran in {time.time()-t:.1f}s, {len(rows)} rows", flush=True)
    return rows


def main():
    only = set(sys.argv[1:])
    conn = psycopg2.connect(host="127.0.0.1", port=5433, dbname="world2", user="w2_reader")
    conn.set_session(readonly=True, autocommit=True)
    cur = conn.cursor()
    cur.execute("SET statement_timeout = '600s'")
    out = []
    for qid in sorted(ANS):
        e = dict(ANS[qid])
        if e["decision"] == "answer" and (not only or qid in only):
            print(qid, flush=True)
            e["result"] = run_sql(cur, e["sql"])
            if e.get("first_part"):
                e["first_part"] = {"sql": e["first_part"], "result": run_sql(cur, e["first_part"])}
        elif e["decision"] == "answer":
            e["result"] = run_sql(cur, e["sql"]) if os.path.exists(os.path.join(CACHE, hashlib.sha1(e["sql"].encode()).hexdigest() + ".json")) else None
            if e.get("first_part"):
                fp = e["first_part"]
                e["first_part"] = {"sql": fp, "result": run_sql(cur, fp) if os.path.exists(os.path.join(CACHE, hashlib.sha1(fp.encode()).hexdigest() + ".json")) else None}
        out.append({k: e.get(k) for k in ["id", "decision", "refusal_reason", "sql", "result", "first_part",
                                          "covered_dates", "rules_applied", "notes"]})
    json.dump(out, open(os.path.join(OUT, "answers.json"), "w"), indent=1)
    print("wrote", len(out))


if __name__ == "__main__":
    main()
