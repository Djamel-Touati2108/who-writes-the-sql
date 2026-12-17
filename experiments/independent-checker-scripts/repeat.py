import json, collections, re
mine = json.load(open("/home/claude/indep_check/my_results.json"))["results"]
theirs = json.load(open("/home/claude/exp1/run/results.json"))
def nums(rows, rate=False):
    out = []
    for r in rows or []:
        for v in r:
            try:
                f = float(v)
                out.append(round(f, 4))
            except: pass
    return tuple(sorted(out))
by = collections.defaultdict(list)
for r in mine: by[(r["id"], r["rung"])].append(r)
for rung in ("r1","r2","r3"):
    vary_incl_ref, vary_excl_ref, cov = [], [], 0
    for q in sorted({r["id"] for r in mine}):
        if not q.startswith("C"): continue
        rs = by[(q, rung)]
        sets_incl = {("REFUSE",) if r["v"]=="refused" else nums(r.get("rows")) for r in rs}
        sets_excl = {nums(r.get("rows")) for r in rs if r["v"]!="refused"}
        if len(sets_incl) > 1: vary_incl_ref.append((q, len(sets_incl)))
        if len(sets_excl) > 1: vary_excl_ref.append((q, len(sets_excl)))
    print(rung, "covered varying incl refusal:", len(vary_incl_ref), vary_incl_ref)
    print(rung, "covered varying excl refusal:", len(vary_excl_ref), vary_excl_ref)
# also uncovered
for rung in ("r1","r2","r3"):
    v=[]
    for q in sorted({r["id"] for r in mine}):
        if not q.startswith("U"): continue
        rs = by[(q, rung)]
        s = {("REFUSE",) if r["v"]=="refused" else nums(r.get("rows")) for r in rs}
        if len(s)>1: v.append((q,len(s)))
    print(rung, "uncovered varying:", v)
# distinct SQL texts per covered question
tb = collections.defaultdict(list)
for r in theirs: tb[(r["id"], r["rung"])].append(r)
for rung in ("r1","r2","r3"):
    counts = {}; qcounts={}
    for q in sorted({r["id"] for r in theirs}):
        if not q.startswith("C"): continue
        rs = tb[(q,rung)]
        if rung == "r3":
            texts = {json.dumps(r["answer"].get("query"), sort_keys=True) for r in rs if r["answer"]["answer_type"]!="refuse"}
            gen = {r["sql_run"] for r in rs if r["answer"]["answer_type"]!="refuse"}
            qcounts[q]=len(texts)
            counts[q]=len(gen)
        else:
            texts = {r["answer"].get("sql") for r in rs if r["answer"]["answer_type"]=="sql"}
            norm = {re.sub(r"\s+"," ",t.strip().rstrip(';')).lower() for t in texts}
            counts[q]=len(texts); qcounts[q]=len(norm)
    vals=list(counts.values()); qv=list(qcounts.values())
    print(rung, "SQL texts (raw/generated): mean %.2f max %d dist %s" % (sum(vals)/len(vals), max(vals), collections.Counter(vals)))
    print(rung, "alt (r3 query JSON / r1-2 whitespace-normalised): mean %.2f max %d dist %s" % (sum(qv)/len(qv), max(qv), collections.Counter(qv)))
