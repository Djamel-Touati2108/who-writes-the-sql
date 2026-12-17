"""Independent recomparison of the 200 sampled shapes (my own code; does not import compare.py)."""
import json, re, time, urllib.parse, urllib.request, decimal, datetime as dt, collections, statistics
import psycopg2
from concurrent.futures import ThreadPoolExecutor
E = "/home/claude/exp2"
sample = json.load(open(f"{E}/sample.json"))
ref = {}
for b in range(1, 5):
    for a in json.load(open(f"{E}/ref/answers/batch{b}.json")):
        assert a["id"] not in ref; ref[a["id"]] = a
print("ref answers", len(ref), collections.Counter(a["answer_type"] for a in ref.values()))

def cube_load(q):
    url = "http://localhost:4000/cubejs-api/v1/load?query=" + urllib.parse.quote(json.dumps(q))
    for _ in range(400):
        with urllib.request.urlopen(url, timeout=180) as r: d = json.loads(r.read())
        if d.get("error") == "Continue wait": time.sleep(1); continue
        if "error" in d: raise RuntimeError(d["error"])
        td = q["timeDimensions"][0]
        cols = ([f"{td['dimension']}.{td['granularity']}"] if td.get("granularity") else []) + q["dimensions"] + q["measures"]
        return [[row.get(c) for c in cols] for row in d["data"]]
    raise RuntimeError("wait timeout")

def norm_key(v):
    if v is None: return ("null",)
    if isinstance(v, bool): return ("b", v)
    if isinstance(v, dt.datetime): return ("d", v.date().isoformat())
    if isinstance(v, dt.date): return ("d", v.isoformat())
    s = str(v).strip()
    m = re.match(r"^(\d{4}-\d{2}-\d{2})(?:[T ]00:00:00(?:\.0+)?(?:Z|[+-]00(?::?00)?)?)?$", s)
    if m: return ("d", m.group(1))
    if s.lower() in ("true", "false"): return ("b", s.lower() == "true")
    try: return ("n", decimal.Decimal(s).normalize())
    except decimal.InvalidOperation: return ("s", s.lower())

def val(v):
    if v is None: return None
    return float(v)

def same(a, b):
    if a is None or b is None: return (a or 0) == 0 and (b or 0) == 0
    return abs(a - b) <= 0.01 or abs(a - b) <= 0.005 * max(abs(a), abs(b))

def compare(crows, rrows):
    ct = collections.defaultdict(list); rt = collections.defaultdict(list)
    for r in crows: ct[tuple(norm_key(x) for x in r[:-1])].append(val(r[-1]))
    for r in rrows: rt[tuple(norm_key(x) for x in r[:-1])].append(val(r[-1]))
    dups = sum(len(v) > 1 for v in ct.values()) + sum(len(v) > 1 for v in rt.values())
    bad = [k for k in set(ct) | set(rt) if not same((ct.get(k) or [None])[0], (rt.get(k) or [None])[0])]
    nonzero_common = sum(1 for k in set(ct) & set(rt) if (ct[k][0] or 0) != 0)
    return bad, dups, len(ct), len(rt), nonzero_common

def run(s):
    sid = s["sid"]; a = ref[sid]; rec = {"sid": sid, "rule_valid": s["rule_valid"], "metric": s["metric"], "grain": s["grain"], "dims": s["dims"]}
    try: crows = cube_load(s["query"])
    except Exception as e: rec.update(outcome="cube error", detail=str(e)[:200]); return rec
    rec["cube_groups"] = len(crows)
    if a["answer_type"] == "refuse": rec["outcome"] = "refused"; return rec
    con = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender")
    try:
        cur = con.cursor(); cur.execute("SET statement_timeout='120s'"); cur.execute(a["sql"]); rrows = [list(r) for r in cur.fetchall()]
    except Exception as e: rec.update(outcome="ref error", detail=str(e)[:200]); return rec
    finally: con.close()
    ncol = len(s["columns"])
    if rrows and len(rrows[0]) != ncol: rec.update(outcome="mismatch", detail="column count"); return rec
    bad, dups, nc, nr, nz = compare(crows, rrows)
    rec.update(outcome="match" if not bad and not dups else "mismatch", bad=len(bad), dups=dups, cube_keys=nc, ref_keys=nr, nonzero_common=nz,
               bad_examples=[str(k) for k in bad[:3]])
    return rec

with ThreadPoolExecutor(6) as ex: out = list(ex.map(run, sample))
json.dump(out, open("/home/claude/indep_check/exp2/my_compare.json", "w"), indent=1, default=str)
c = collections.Counter((o["rule_valid"], o["outcome"]) for o in out)
print(c)
theirs = {o["sid"]: o for o in json.load(open(f"{E}/compare.json"))}
m = {"match": "match", "mismatch": "mismatch", "refused": "reference refused"}
for o in out:
    if m.get(o["outcome"], o["outcome"]) != theirs[o["sid"]]["outcome"]: print("DISAGREE", o["sid"], o["outcome"], theirs[o["sid"]]["outcome"], o.get("detail"), o.get("bad_examples"))
vm = [o for o in out if o["rule_valid"] and o["outcome"] == "match"]
print("valid matches", len(vm), "median keys (cube)", statistics.median(o["cube_keys"] for o in vm), "median union", statistics.median(max(o["cube_keys"], o["ref_keys"]) for o in vm))
print("valid matches with 0 non-zero common groups:", [(o["sid"], o["cube_keys"], o["ref_keys"]) for o in vm if o["nonzero_common"] == 0])
print("matches where key sets differ:", [(o["sid"], o["cube_keys"], o["ref_keys"]) for o in vm if o["cube_keys"] != o["ref_keys"]][:20])
