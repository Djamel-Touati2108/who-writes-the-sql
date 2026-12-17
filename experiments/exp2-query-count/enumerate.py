"""Experiment 2: enumerate query shapes, compile each with Cube /sql, flag rule validity.

Writes shapes.json and prints the counts. Rules are in PROTOCOL.md.
"""
import json, itertools, urllib.request, urllib.parse, concurrent.futures as cf, collections

META = json.load(open("/home/claude/exp2/meta.json"))
DIMS = {c["name"]: [d for d in c["dimensions"]] for c in META["cubes"]}
JOINS = {"loans": ["customers", "officers"], "balance_snapshots": ["loans"], "payments": ["loans"],
         "loan_collateral": ["loans"], "support_calls": ["customers"], "customers": [], "officers": []}
EXCLUDE = {"principal_dollars", "annual_rate_percent", "days_past_due", "snapshot_key"}

METRICS = {  # measure: (cube, date dimension, kind)
    "balance_snapshots.outstanding_balance": ("balance_snapshots", "balance_snapshots.snapshot_date", "snapshot"),
    "balance_snapshots.active_loans": ("balance_snapshots", "balance_snapshots.snapshot_date", "snapshot"),
    "balance_snapshots.active_customers": ("balance_snapshots", "balance_snapshots.snapshot_date", "snapshot"),
    "balance_snapshots.delinquency_rate_90d": ("balance_snapshots", "balance_snapshots.snapshot_date", "snapshot"),
    "balance_snapshots.delinquent_balance_90d": ("balance_snapshots", "balance_snapshots.snapshot_date", "snapshot"),
    "loans.new_loan_count": ("loans", "loans.orig_date", "period"),
    "loans.new_loan_volume": ("loans", "loans.orig_date", "period"),
    "loans.weighted_average_rate": ("loans", "loans.orig_date", "period"),
    "loans.charge_offs": ("loans", "loans.closed_date", "period"),
    "payments.collections": ("payments", "payments.paid_date", "period"),
}
GRAINS = [None, "day", "week", "month", "quarter", "year"]
DOC_GRAINS = {"day", "week", "month", "quarter"}   # the research document's 4-grain rule


def reachable(cube):
    seen, todo = [], [cube]
    while todo:
        c = todo.pop(0)
        if c not in seen:
            seen.append(c)
            todo += JOINS[c]
    return seen


def dims_for(cube):
    out = []
    for c in reachable(cube):
        for d in DIMS[c]:
            short = d["name"].split(".")[1]
            if d["type"] == "time" or short.endswith("_id") or short in EXCLUDE:
                continue
            out.append(d["name"])
    return out


def query(measure, dims, grain):
    cube, date, kind = METRICS[measure]
    if kind == "snapshot" and grain is None:
        rng = ["2026-09-30", "2026-09-30"]
    else:
        rng = ["2025-01-01", "2025-12-31"]
    td = {"dimension": date, "dateRange": rng}
    if grain:
        td["granularity"] = grain
    return {"measures": [measure], "dimensions": list(dims), "timeDimensions": [td], "limit": 50000}


def compiles(q):
    url = "http://localhost:4000/cubejs-api/v1/sql?" + urllib.parse.urlencode({"query": json.dumps(q)})
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            d = json.loads(r.read())
        return ("sql" in d and not d.get("error")), d.get("error")
    except Exception as e:
        return False, str(e)[:200]


shapes = []
for m, (cube, date, kind) in METRICS.items():
    ds = dims_for(cube)
    groupings = [()] + [(d,) for d in ds] + list(itertools.combinations(ds, 2))
    for g in groupings:
        for grain in GRAINS:
            valid = not (kind == "snapshot" and grain in ("quarter", "year"))
            shapes.append({"metric": m, "kind": kind, "dims": list(g), "grain": grain, "n_dims_available": len(ds),
                           "rule_valid": valid, "query": query(m, g, grain)})

with cf.ThreadPoolExecutor(16) as ex:
    for s, (ok, err) in zip(shapes, ex.map(lambda s: compiles(s["query"]), shapes)):
        s["compiles"], s["compile_error"] = ok, err
json.dump(shapes, open("/home/claude/exp2/shapes.json", "w"), indent=0)

per = collections.defaultdict(lambda: collections.Counter())
for s in shapes:
    c = per[s["metric"]]
    c["shapes"] += 1
    c["compiled"] += s["compiles"]
    c["valid"] += s["compiles"] and s["rule_valid"]
    if s["grain"] in DOC_GRAINS:
        c["doc_shapes"] += 1
        c["doc_compiled"] += s["compiles"]
        c["doc_valid"] += s["compiles"] and s["rule_valid"]
tot = collections.Counter()
for m, c in per.items():
    print(f"{m:45} dims {shapes[[x['metric'] for x in shapes].index(m)]['n_dims_available']:2}  {dict(c)}")
    tot.update(c)
print("TOTAL", dict(tot))
print("compile errors:", collections.Counter(s["compile_error"] for s in shapes if not s["compiles"]).most_common(5))
