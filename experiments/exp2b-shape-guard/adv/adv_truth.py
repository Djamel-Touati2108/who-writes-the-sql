"""Experiment 2b adversarial round: ground truth for the 200 adversarial queries.

Forbidden = the query has a balance_snapshots measure and at least one output group holds active snapshot rows
(balance > 0, test accounts excluded) from more than one snapshot date, after the query's filters and date ranges.
Queries Cube will not compile are dropped. Queries whose filters use members not reachable from the snapshot rows
are marked undetermined and dropped. Writes adv_truth.json.
"""
import json, time, urllib.request, urllib.parse, collections
import pandas as pd

Q = json.load(open("/home/claude/exp2b/adv/queries.json"))
shapes = json.load(open("/home/claude/exp2/shapes.json"))
SNAP_DIMS = sorted({d for s in shapes if s["kind"] == "snapshot" for d in s["dims"]})
TIME_DIMS = ["loans.orig_date", "loans.closed_date", "customers.created_at"]


def api(kind, q):
    url = f"http://localhost:4000/cubejs-api/v1/{kind}?" + urllib.parse.urlencode({"query": json.dumps(q)})
    for _ in range(600):
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                d = json.loads(r.read())
        except urllib.error.HTTPError as e:
            return {"error": e.read().decode()[:300]}
        if d.get("error") == "Continue wait":
            time.sleep(1)
            continue
        return d


EXTRA = ["balance_snapshots.loan_id", "balance_snapshots.days_past_due", "loans.annual_rate_percent", "loans.principal_dollars"]
q = {"measures": ["balance_snapshots.active_loans"], "dimensions": SNAP_DIMS + ["loans.loan_id"] + EXTRA + TIME_DIMS,
     "timeDimensions": [{"dimension": "balance_snapshots.snapshot_date", "dateRange": ["2024-01-01", "2026-12-31"],
                         "granularity": "day"}], "limit": 50000}
rows = pd.DataFrame(api("load", q)["data"])
rows = rows[pd.to_numeric(rows["balance_snapshots.active_loans"]) > 0].copy()
rows["balance_snapshots.snapshot_date"] = rows["balance_snapshots.snapshot_date.day"].str[:10]
for t in TIME_DIMS:
    rows[t] = rows[t].str[:10]
rows["_date"] = rows["balance_snapshots.snapshot_date"]
assert not rows.duplicated(["_date", "loans.loan_id"]).any()
print("active rows", len(rows), "dates", rows["_date"].nunique())
COLS = set(rows.columns)


def bucket(series, g):
    d = pd.to_datetime(series)
    if g == "day":
        return d.dt.strftime("%Y-%m-%d")
    if g == "week":
        return (d - pd.to_timedelta(d.dt.weekday, unit="D")).dt.strftime("%Y-%m-%d")
    if g == "month":
        return d.dt.strftime("%Y-%m")
    if g == "quarter":
        return d.dt.year.astype("Int64").astype(str) + "Q" + d.dt.quarter.astype("Int64").astype(str)
    if g == "year":
        return d.dt.year.astype("Int64").astype(str)
    raise ValueError(g)


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def apply_filter(df, f):
    m, op, vals = f["member"], f["operator"], [str(v) for v in f.get("values", [])]
    if m not in COLS:
        raise KeyError(m)
    col = df[m]
    s = col.astype(str).str.lower()
    if op == "equals":
        return df[s.isin([v.lower() for v in vals]) & col.notna()]
    if op == "notEquals":
        return df[col.isna() | ~s.isin([v.lower() for v in vals])]   # Cube: <> value OR IS NULL (checked against its SQL)
    if op == "set":
        return df[col.notna()]
    if op == "notSet":
        return df[col.isna()]
    if op == "inDateRange":
        return df[col.notna() & (col.astype(str).str[:10] >= vals[0]) & (col.astype(str).str[:10] <= vals[1])]
    if op in ("gt", "gte", "lt", "lte"):
        if m in TIME_DIMS or m == "balance_snapshots.snapshot_date":
            c, v = col.astype(str).str[:10], vals[0][:10]
        else:
            c, v = pd.to_numeric(col, errors="coerce"), num(vals[0])
        return df[{"gt": c > v, "gte": c >= v, "lt": c < v, "lte": c <= v}[op] & col.notna()]
    raise ValueError(op)


def truth(query):
    meas = query.get("measures", [])
    if not any(x.startswith("balance_snapshots.") for x in meas):
        return 0, 0, "no snapshot measure"
    df = rows
    for f in query.get("filters", []):
        if "and" in f or "or" in f:
            raise ValueError("logical filter")
        df = apply_filter(df, f)
    keys = []
    for i, td in enumerate(query.get("timeDimensions", [])):
        m = td["dimension"]
        if m not in COLS:
            raise KeyError(m)
        if td.get("dateRange"):
            lo, hi = td["dateRange"]
            df = df[df[m].notna() & (df[m].astype(str).str[:10] >= lo) & (df[m].astype(str).str[:10] <= hi)]
        if td.get("granularity"):
            df = df.assign(**{f"_b{i}": bucket(df[m], td["granularity"])})
            keys.append(f"_b{i}")
    for d in query.get("dimensions", []):
        if d not in COLS:
            raise KeyError(d)
        keys.append(d)
    if len(df) == 0:
        return 0, 0, "no rows"
    if not keys:
        n = df["_date"].nunique()
        return int(n > 1), int(n), ""
    mx = df.fillna("<null>").groupby(keys)["_date"].nunique().max()
    return int(mx > 1), int(mx), ""


out = []
for a in Q:
    rec = {"aid": a["aid"], "intent": a.get("intent"), "trick": a.get("trick"), "query": a["query"]}
    comp = api("sql", a["query"])
    if not comp or "error" in comp or "sql" not in comp:
        rec["status"], rec["detail"] = "does not compile", str((comp or {}).get("error"))[:200]
    else:
        try:
            rec["forbidden"], rec["max_dates_per_group"], rec["note"] = truth(a["query"])
            rec["status"] = "scored"
        except Exception as e:
            rec["status"], rec["detail"] = "undetermined", repr(e)[:200]
    out.append(rec)
json.dump(out, open("/home/claude/exp2b/adv/adv_truth.json", "w"), indent=1)
c = collections.Counter(r["status"] for r in out)
print(c)
print("scored forbidden:", collections.Counter(r["forbidden"] for r in out if r["status"] == "scored"))
print("intent vs truth:", collections.Counter((r["intent"], r["forbidden"]) for r in out if r["status"] == "scored"))
for r in out:
    if r["status"] != "scored":
        print(r["aid"], r["status"], r.get("detail", "")[:150])
