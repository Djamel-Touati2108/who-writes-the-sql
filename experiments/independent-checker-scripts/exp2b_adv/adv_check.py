"""Independent truth for the exp2b adversarial queries, from Postgres. Does not read adv_truth.py or guard.py."""
import json, collections, datetime as dt, psycopg2
Q = json.load(open("/home/claude/exp2b/adv/queries.json"))
THEIRS = {t["aid"]: t for t in json.load(open("/home/claude/exp2b/adv/adv_truth.json"))}
con = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender"); cur = con.cursor()
cur.execute("""SELECT s.snapshot_date, s.loan_id, s.days_past_due, l.loan_id, l.product_code, l.status, l.term_months,
 l.annual_rate_bps, l.principal, l.orig_date, l.closed_date, c.segment, c.province_code, c.created_at, a.province_code, a.city,
 o.full_name, o.branch_city
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN customers c ON c.customer_id = l.customer_id
JOIN officers o ON o.officer_id = l.officer_id LEFT JOIN addresses a ON a.customer_id = c.customer_id AND a.valid_to IS NULL
WHERE c.email NOT LIKE '%@test.northbank.ca' AND s.balance > 0""")
raw = cur.fetchall()
def fy(d): return None if d is None else d.year + (1 if d.month >= 11 else 0)
def fq(d):
    if d is None: return None
    q = 1 if d.month in (11, 12, 1) else 2 if d.month in (2, 3, 4) else 3 if d.month in (5, 6, 7) else 4
    return f"FY{fy(d)}-Q{q}"
PN = {"MTG": "Mortgage", "AUTO": "Auto loan", "PERS": "Personal loan", "SBL": "Small-business loan"}
rows = []
for (sd, sl, dpd, lid, pc, st, tm, bps, pr, od, cd, seg, prov, cat, reg, city, on, bc) in raw:
    rows.append({
        "balance_snapshots.snapshot_date": sd, "balance_snapshots.loan_id": sl, "balance_snapshots.days_past_due": dpd,
        "balance_snapshots.snapshot_fiscal_year": fy(sd), "balance_snapshots.snapshot_fiscal_quarter": fq(sd),
        "balance_snapshots.is_fiscal_quarter_end": sd.month in (1, 4, 7, 10), "balance_snapshots.is_calendar_quarter_end": sd.month in (3, 6, 9, 12),
        "loans.loan_id": lid, "loans.product_code": pc, "loans.product_name": PN.get(pc), "loans.status": st, "loans.term_months": tm,
        "loans.annual_rate_percent": bps / 100.0, "loans.principal_dollars": pr / 100.0, "loans.orig_date": od, "loans.closed_date": cd,
        "loans.orig_fiscal_year": fy(od), "loans.orig_fiscal_quarter": fq(od), "loans.closed_fiscal_year": fy(cd), "loans.closed_fiscal_quarter": fq(cd),
        "customers.segment": seg, "customers.onboarding_province_code": prov, "customers.created_at": cat, "customers.region": reg,
        "customers.current_city": city, "officers.full_name": on, "officers.branch_city": bc})
print("active rows", len(rows), "dates", len({r['balance_snapshots.snapshot_date'] for r in rows}))
TIME = {"balance_snapshots.snapshot_date", "loans.orig_date", "loans.closed_date", "customers.created_at"}
BOOL = {"balance_snapshots.is_fiscal_quarter_end", "balance_snapshots.is_calendar_quarter_end"}
def as_date(v): return v if isinstance(v, dt.date) and not isinstance(v, dt.datetime) else (v.date() if isinstance(v, dt.datetime) else v)
def conv(member, s, sample):
    if member in TIME: return dt.date.fromisoformat(s[:10])
    if member in BOOL: return s.lower() == "true"
    if isinstance(sample, (int, float)) and not isinstance(sample, bool): return float(s)
    return s
samples = {k: next((r[k] for r in rows if r[k] is not None), None) for k in rows[0]}
def val(r, m):
    v = r[m]
    return as_date(v) if m in TIME else v
def keep(r, f):
    m, op = f["member"], f["operator"]; v = val(r, m)
    vals = [conv(m, x, samples[m]) for x in f.get("values", [])]
    cv = (float(v) if (v is not None and isinstance(samples[m], (int, float)) and not isinstance(samples[m], bool)) else v)
    if op == "equals": return v is not None and cv in vals
    if op == "notEquals": return v is None or cv not in vals
    if op == "set": return v is not None
    if op == "notSet": return v is None
    if op in ("gt", "gte", "lt", "lte"):
        if v is None: return False
        x = vals[0]
        return {"gt": cv > x, "gte": cv >= x, "lt": cv < x, "lte": cv <= x}[op]
    if op == "inDateRange": return v is not None and vals[0] <= v <= vals[1]
    raise ValueError(op)
def bucket(d, g):
    if d is None: return None
    d = as_date(d)
    return {"day": d, "week": d - dt.timedelta(days=d.weekday()), "month": d.replace(day=1),
            "quarter": dt.date(d.year, 3 * ((d.month - 1) // 3) + 1, 1), "year": dt.date(d.year, 1, 1)}[g]
out = []
for x in Q:
    aid, q = x["aid"], x["query"]; th = THEIRS[aid]
    rec = {"aid": aid, "intent": x["intent"], "trick": x["trick"], "their_status": th["status"], "theirs": th.get("forbidden"), "their_max": th.get("max_dates_per_group")}
    if th["status"] != "scored":
        rec["mine"] = None; out.append(rec); continue
    if not any(m.startswith("balance_snapshots.") for m in q.get("measures", [])):
        rec.update(mine=0, my_max=0, why="no snapshot measure"); out.append(rec); continue
    tds = q.get("timeDimensions", [])
    grp = collections.defaultdict(set)
    for r in rows:
        ok = all(keep(r, f) for f in q.get("filters", []))
        if ok:
            for td in tds:
                if "dateRange" in td:
                    v = val(r, td["dimension"]); lo, hi = (dt.date.fromisoformat(s) for s in td["dateRange"])
                    if v is None or not (lo <= v <= hi): ok = False; break
        if not ok: continue
        key = tuple(bucket(r[td["dimension"]], td["granularity"]) for td in tds if td.get("granularity")) + tuple(val(r, d) for d in q.get("dimensions", []))
        grp[key].add(r["balance_snapshots.snapshot_date"])
    m = max((len(v) for v in grp.values()), default=0)
    rec.update(mine=int(m > 1), my_max=m)
    out.append(rec)
json.dump(out, open("/home/claude/indep_check/exp2b_adv/my_adv_truth.json", "w"), indent=1, default=str)
sc = [r for r in out if r["mine"] is not None]
print("scored", len(sc), "forbidden mine", sum(r["mine"] for r in sc), "theirs", sum(r["theirs"] for r in sc))
print("not scored:", [(r["aid"], r["their_status"]) for r in out if r["mine"] is None])
for r in sc:
    if r["mine"] != r["theirs"] or r["my_max"] != r["their_max"]: print("DIFF", r)
print("intent vs truth (mine):", [(r["aid"], r["intent"], r["mine"], r["my_max"], r["trick"]) for r in sc if (r["intent"] == "forbidden") != bool(r["mine"])])
print("intent counts:", collections.Counter((r["intent"], r["mine"]) for r in sc))
