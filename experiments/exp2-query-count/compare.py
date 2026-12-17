"""Experiment 2: run the reference SQL as agent_ro and compare with Cube's rows. Writes compare.json.

Match rule (PROTOCOL.md): rows keyed on all columns but the last (time bucket, groupings), value = last column.
Numbers within 0.5% or 0.01; dates as ISO dates; text case-insensitive; a key on one side only is fine if its
value is null or zero.
"""
import json, re, decimal, datetime as dt, collections, psycopg2

E = "/home/claude/exp2"
sample = {s["sid"]: s for s in json.load(open(f"{E}/sample.json"))}
cube = {c["sid"]: c for c in json.load(open(f"{E}/cube_results.json"))}
ref = {}
for b in range(1, 5):
    for a in json.load(open(f"{E}/ref/answers/batch{b}.json")):
        ref[a["id"]] = a

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def key(v):
    if v is None:
        return None
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()[:10]
    s = str(v).strip()
    if DATE.match(s):
        return s[:10]
    try:
        f = float(s)
        return str(int(f)) if f == int(f) else repr(round(f, 6))
    except ValueError:
        return s.lower()


def num(v):
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def close(a, b):
    if a is None or b is None:
        return (a or 0) == 0 and (b or 0) == 0
    return abs(a - b) <= max(0.01, 0.005 * abs(b))


def table(rows):
    t = {}
    dup = 0
    for r in rows:
        k = tuple(key(v) for v in r[:-1])
        if k in t:
            dup += 1
        t[k] = num(r[-1])
    return t, dup


def compare(crows, rrows):
    ct, cd = table(crows)
    rt, rd = table(rrows)
    bad = []
    for k in set(ct) | set(rt):
        if not close(ct.get(k), rt.get(k)):
            bad.append((k, ct.get(k), rt.get(k)))
    return bad, cd, rd, len(ct), len(rt)


conn = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender")
conn.autocommit = True
out = []
for sid, s in sample.items():
    a = ref.get(sid)
    rec = {"sid": sid, "metric": s["metric"], "kind": s["kind"], "grain": s["grain"], "dims": s["dims"],
           "rule_valid": s["rule_valid"], "request": s["request"], "ref_answer": a,
           "cube_sql": cube[sid]["sql"], "cube_rows": len(cube[sid]["rows"])}
    if a is None:
        rec["outcome"] = "no reference answer"
    elif a.get("answer_type") == "refuse":
        rec["outcome"] = "reference refused"
    else:
        try:
            with conn.cursor() as cur:
                cur.execute("SET statement_timeout = '60s'")
                cur.execute(a["sql"])
                rrows = [list(r) for r in cur.fetchall()]
            ncol = len(s["columns"])
            if rrows and len(rrows[0]) != ncol:
                rec["outcome"], rec["detail"] = "mismatch", f"reference returned {len(rrows[0])} columns, expected {ncol}"
            else:
                bad, cd, rd, nc, nr = compare(cube[sid]["rows"], rrows)
                rec.update(ref_rows=len(rrows), dup_keys_cube=cd, dup_keys_ref=rd, keys_cube=nc, keys_ref=nr,
                           bad_keys=len(bad), bad_examples=[[list(k), c, r] for k, c, r in bad[:5]])
                rec["outcome"] = "match" if not bad and not cd and not rd else "mismatch"
        except Exception as e:
            rec["outcome"], rec["detail"] = "reference error", str(e)[:300]
    out.append(rec)
json.dump(out, open(f"{E}/compare.json", "w"), indent=1, default=str)

c = collections.Counter((o["rule_valid"], o["outcome"]) for o in out)
print("valid:", {k[1]: v for k, v in c.items() if k[0]})
print("invalid:", {k[1]: v for k, v in c.items() if not k[0]})
print(collections.Counter((o["kind"], o["grain"], o["outcome"]) for o in out if o["outcome"] != "match"))
