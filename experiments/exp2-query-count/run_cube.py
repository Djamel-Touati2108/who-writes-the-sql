"""Experiment 2: execute the 200 sampled shapes on Cube. Writes cube_results.json (rows in column order)."""
import json, time, urllib.request, urllib.parse, concurrent.futures as cf

sample = json.load(open("/home/claude/exp2/sample.json"))


def load(q):
    url = "http://localhost:4000/cubejs-api/v1/load?" + urllib.parse.urlencode({"query": json.dumps(q)})
    for _ in range(300):
        with urllib.request.urlopen(url, timeout=120) as r:
            d = json.loads(r.read())
        if d.get("error") == "Continue wait":
            time.sleep(1)
            continue
        return d
    return {"error": "timeout"}


def sqltext(q):
    url = "http://localhost:4000/cubejs-api/v1/sql?" + urllib.parse.urlencode({"query": json.dumps(q)})
    with urllib.request.urlopen(url, timeout=60) as r:
        d = json.loads(r.read())
    s = d["sql"]["sql"]
    return {"sql": s[0], "params": s[1]}


def run(s):
    q = s["query"]
    d = load(q)
    if "error" in d:
        return {"sid": s["sid"], "error": d["error"]}
    td = q["timeDimensions"][0]
    keys = []
    if td.get("granularity"):
        keys.append(f"{td['dimension']}.{td['granularity']}")
    keys += q["dimensions"] + q["measures"]
    rows = [[r.get(k) for k in keys] for r in d["data"]]
    return {"sid": s["sid"], "columns": keys, "rows": rows, "sql": sqltext(q)}


with cf.ThreadPoolExecutor(6) as ex:
    out = list(ex.map(run, sample))
json.dump(out, open("/home/claude/exp2/cube_results.json", "w"), default=str)
print(len(out), "run;", sum("error" in o for o in out), "errors;", "rows total", sum(len(o.get("rows", [])) for o in out),
      "max rows", max(len(o.get("rows", [])) for o in out))
