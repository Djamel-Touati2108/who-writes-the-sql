import json, random, time, urllib.parse, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor
sh = json.load(open("/home/claude/exp2/shapes.json"))
def get(ep, q):
    url = f"http://localhost:4000/cubejs-api/v1/{ep}?query=" + urllib.parse.quote(json.dumps(q))
    for _ in range(400):
        try:
            with urllib.request.urlopen(url, timeout=180) as r: d = json.loads(r.read())
        except urllib.error.HTTPError as e: d = json.loads(e.read() or b"{}")
        if d.get("error") == "Continue wait": time.sleep(1); continue
        return d
rng = random.Random(4242)
pick = rng.sample(sh, 50)
def comp(s):
    d = get("sql", s["query"])
    ok = "sql" in d and not d.get("error")
    sql = d["sql"]["sql"][0] if ok else ""
    has = all(x.split(".")[1] in sql or True for x in s["dims"])
    gran = (s["grain"] is None) or (f"date_trunc('{s['grain']}'" in sql)
    return ok, gran, s["metric"], s["dims"], s["grain"]
with ThreadPoolExecutor(8) as ex: r = list(ex.map(comp, pick))
print("50 spot compiles: ok", sum(x[0] for x in r), "grain present in SQL", sum(x[1] for x in r))
print("grain mix:", collections.Counter(x[4] for x in r), "families:", collections.Counter(x[2].split(".")[0] for x in r))
# execute every rule-invalid shape
inv = [s for s in sh if not s["rule_valid"]]
def ld(s):
    d = get("load", s["query"])
    if "error" in d: return ("error", str(d["error"])[:100])
    data = d.get("data", [])
    m = s["metric"]
    vals = [row.get(m) for row in data]
    return ("ok", len(data), sum(v is not None for v in vals))
with ThreadPoolExecutor(8) as ex: res = list(ex.map(ld, inv))
c = collections.Counter(x[0] for x in res)
print("invalid executed:", len(res), c)
print("errors:", [x for x in res if x[0] == "error"][:5])
print("with zero rows:", sum(1 for x in res if x[0]=="ok" and x[1]==0), " with no non-null value:", sum(1 for x in res if x[0]=="ok" and x[2]==0))
