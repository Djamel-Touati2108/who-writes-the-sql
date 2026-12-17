import json, collections, urllib.parse, urllib.request, time
theirs = json.load(open("/home/claude/exp1/run/results.json"))
tb = collections.defaultdict(list)
for r in theirs:
    if r["rung"]=="r3": tb[r["id"]].append(r)
def cube_sql(q):
    url = "http://localhost:4000/cubejs-api/v1/sql?query=" + urllib.parse.quote(json.dumps(q))
    for _ in range(60):
        with urllib.request.urlopen(url, timeout=60) as r: d = json.loads(r.read())
        if d.get("error") == "Continue wait": time.sleep(1); continue
        return d["sql"]["sql"]
for q in sorted(tb):
    rs = tb[q]
    qs = collections.Counter(json.dumps(r["answer"].get("query"), sort_keys=True) for r in rs if r["answer"]["answer_type"]=="metric_query")
    full = collections.Counter(json.dumps(cube_sql(r["answer"]["query"])) for r in rs if r["answer"]["answer_type"]=="metric_query")
    texts = collections.Counter(r["sql_run"] for r in rs if r["answer"]["answer_type"]=="metric_query")
    if len(qs)>1 or len(full)>1 or len(texts)>1 or q.startswith("C"):
        print(q, "queries", len(qs), "sql_text", len(texts), "sql+params", len(full))
        if len(qs)>1:
            for k,v in qs.items(): print("   ", v, k[:400])
