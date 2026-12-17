import json, collections, re, urllib.parse, urllib.request, time
mine = json.load(open("/home/claude/indep_check/my_results_1b.json"))["results"]
theirs = json.load(open("/home/claude/exp1b/run/results.json"))
exp1 = json.load(open("/home/claude/exp1/run/results.json"))
def nums(rows):
    o=[]
    for r in rows or []:
        for v in r:
            try: o.append(round(float(v),4))
            except: pass
    return tuple(sorted(o))
by = collections.defaultdict(list)
for r in mine: by[(r["id"], r["rung"])].append(r)
for rung in ("r2","r3"):
    v=[(q,len({nums(r.get("rows")) for r in by[(q,rung)] if r["v"]!="refused"})) for q in sorted({r["id"] for r in mine}) if q.startswith("C")]
    print(rung, "covered q with >1 number set among answered:", [x for x in v if x[1]>1])
def norm(s): return re.sub(r"\s+"," ",s.strip().rstrip(";").strip()).lower()
def stats(res, rung, f):
    tb=collections.defaultdict(list)
    for r in res:
        if r["rung"]==rung and r["id"].startswith("C") and r["answer"]["answer_type"]=="sql": tb[r["id"]].append(f(r["answer"]["sql"]))
    c={q:len(set(v)) for q,v in tb.items()}
    return sum(c.values())/len(c), max(c.values()), len(c), collections.Counter(c.values())
for lab,f in [("raw",lambda s:s),("lower",lambda s:s.lower()),("ws+lower",norm)]:
    print("1b r2",lab, stats(theirs,"r2",f), "| exp1 r2", stats(exp1,"r2",f))
# r2 C19 only answered? count includes 4 answers
def cube_sql(q):
    url="http://localhost:4000/cubejs-api/v1/sql?query="+urllib.parse.quote(json.dumps(q))
    for _ in range(60):
        d=json.loads(urllib.request.urlopen(url,timeout=60).read())
        if d.get("error")=="Continue wait": time.sleep(1); continue
        return d["sql"]["sql"]
tb=collections.defaultdict(list)
for r in theirs:
    if r["rung"]=="r3" and r["id"].startswith("C"): tb[r["id"]].append(r)
tot=0
for q in sorted(tb):
    rs=[r for r in tb[q] if r["answer"]["answer_type"]=="metric_query"]
    qs=collections.Counter(json.dumps(r["answer"]["query"],sort_keys=True) for r in rs)
    full=collections.Counter(json.dumps(cube_sql(r["answer"]["query"])) for r in rs)
    txt=collections.Counter(r["sql_run"] for r in rs)
    tot+=len(full)
    if len(qs)>1 or len(full)>1 or len(txt)>1:
        print(q,"queries",len(qs),"sql_text",len(txt),"sql+params",len(full))
        for k,v in qs.items(): print("   ",v,k)
print("r3 mean executed queries per covered q:", tot/len(tb))
