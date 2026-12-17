"""Independent re-scoring of exp1. Does not import run/grade.py."""
import json, hashlib, re, time, urllib.parse, urllib.request, decimal, datetime as dt, sys
import psycopg2

E = "/home/claude/exp1"
raw = open(f"{E}/exam/frozen/exam_frozen.json", "rb").read()
exam = {q["id"]: q for q in json.loads(raw)["items"]}
index = {s["session"]: s for s in json.load(open(f"{E}/run/prompts/index.json"))}

RATE = {"C03", "C04", "C10", "C14", "C20", "U03"}
MONTH_GRAIN = {"C15"}
PROD = {"mtg": "mortgage", "auto": "auto loan", "pers": "personal loan", "sbl": "small-business loan"}
PROV = {"on": "ontario", "qc": "quebec", "bc": "british columbia", "ab": "alberta", "ns": "nova scotia"}

def norm_text(v):
    s = str(v).strip().lower().replace("_", " ")
    s = s.replace("québec", "quebec")
    return PROD.get(s, PROV.get(s, s))

def num(v):
    if v is None or isinstance(v, bool): return None
    if isinstance(v, (int, float, decimal.Decimal)): return float(v)
    if isinstance(v, str):
        t = v.strip().replace(",", "").replace("$", "")
        if t.endswith("%"): t = t[:-1]
        try: return float(t)
        except ValueError: return None
    return None

def ymd(v):
    if isinstance(v, (dt.date, dt.datetime)): return (v.year, v.month, v.day)
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(v).strip())
    return tuple(int(x) for x in m.groups()) if m else None

def close(g, c):
    return abs(c - g) <= 0.01 or (g != 0 and abs(c - g) / abs(g) <= 0.005)

def cell(qid, g, c):
    gd = ymd(g) if isinstance(g, str) else None
    if gd:
        cd = ymd(c)
        if not cd: return False
        return cd[:2] == gd[:2] if qid in MONTH_GRAIN else cd == gd
    if isinstance(g, (int, float)):
        cn = num(c)
        if cn is None: return False
        if qid in RATE:
            return close(g, cn) or close(g, cn * 100)
        return close(g, cn)
    return c is not None and norm_text(c) == norm_text(g)

def is_empty(row):
    vals = [v for v in row if v is None or num(v) is not None]
    return len(vals) > 0 and all(v is None or num(v) == 0 for v in vals)

def bipartite(gold, cand, ok):
    # max matching gold rows -> cand rows
    match = {}
    def aug(i, seen):
        for j in range(len(cand)):
            if j in seen or not ok(gold[i], cand[j]): continue
            seen.add(j)
            if j not in match or aug(match[j], seen):
                match[j] = i; return True
        return False
    return all(aug(i, set()) for i in range(len(gold)))

def compare(qid, gold, cand):
    from itertools import permutations
    dropped = False
    if len(cand) > len(gold):
        c2 = [r for r in cand if not is_empty(r)]
        dropped = len(c2) != len(cand)
        cand = c2
    if len(cand) != len(gold): return False, f"rows {len(cand)} vs gold {len(gold)}", dropped
    if not gold: return True, "", dropped
    k = len(gold[0]); m = len(cand[0])
    if m < k: return False, "too few columns", dropped
    for cols in permutations(range(m), k):
        if bipartite(gold, cand, lambda g, c: all(cell(qid, g[x], c[cols[x]]) for x in range(k))):
            return True, "", dropped
    return False, "values differ", dropped

def run_sql(sql):
    con = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender")
    try:
        cur = con.cursor(); cur.execute("SET statement_timeout = '30s'"); cur.execute(sql)
        return [list(r) for r in cur.fetchall()]
    finally: con.close()

def run_cube(q):
    url = "http://localhost:4000/cubejs-api/v1/load?query=" + urllib.parse.quote(json.dumps(q))
    for _ in range(90):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: d = json.loads(r.read())
        except urllib.error.HTTPError as e:
            d = json.loads(e.read() or b'{}')
        if d.get("error") == "Continue wait": time.sleep(1); continue
        if "error" in d: raise RuntimeError(str(d["error"])[:300])
        return [list(row.values()) for row in d.get("data", [])], d
    raise RuntimeError("cube still waiting")

out, problems = [], []
for name in sorted(index):
    meta = index[name]; rung = meta["rung"]
    try:
        ans = json.load(open(f"{E}/run/answers/{name}.json"))
    except Exception as e:
        problems.append(f"{name}: unreadable {e}"); continue
    if not isinstance(ans, list): problems.append(f"{name}: not a list")
    ids = [a.get("id") for a in ans]
    if sorted(ids) != sorted(meta["order"]): problems.append(f"{name}: ids mismatch {sorted(set(ids)^set(meta['order']))}")
    if len(ids) != len(set(ids)): problems.append(f"{name}: duplicate ids")
    if ids != meta["order"]: problems.append(f"{name}: answer order differs from prompt order (info)")
    amap = {a["id"]: a for a in ans}
    for qid in meta["order"]:
        q = exam[qid]; a = amap.get(qid); rec = {"session": name, "rung": rung, "id": qid, "cat": q["category"], "held": q["held_back"]}
        t = a.get("answer_type") if a else None
        allowed = {"sql", "refuse"} if rung in ("r1", "r2") else {"metric_query", "refuse"}
        if t not in allowed: problems.append(f"{name} {qid}: answer_type {t} not allowed for {rung}")
        if t == "refuse":
            rec["v"] = "correct" if q["gold"]["type"] == "refuse" else "refused"
            rec["why"] = a.get("reason", "")
        elif q["gold"]["type"] == "refuse":
            rec["v"] = "wrong"; rec["why"] = "answered unanswerable"
        else:
            try:
                if t == "sql": rows = run_sql(a["sql"])
                elif t == "metric_query": rows, _ = run_cube(a["query"])
                else: raise RuntimeError("bad type")
                ok, why, dropped = compare(qid, q["gold"]["rows"], rows)
                rec["v"] = "correct" if ok else "wrong"; rec["why"] = why; rec["dropped_empty"] = dropped
                rec["rows"] = [[str(x) for x in r] for r in rows[:12]]
            except Exception as e:
                rec["v"] = "wrong"; rec["why"] = "error: " + str(e)[:200]
        out.append(rec)
json.dump({"results": out, "problems": problems}, open("/home/claude/indep_check/my_results.json", "w"), indent=1, default=str)
print(len(out), "answers;", len(problems), "problems")
for p in problems: print(" ", p)
