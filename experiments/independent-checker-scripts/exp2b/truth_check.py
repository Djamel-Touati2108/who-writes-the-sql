"""Independent ground truth for exp2b, straight from Postgres. Does not read truth.py or guard.py."""
import json, collections, datetime as dt, psycopg2
T = json.load(open("/home/claude/exp2b/testset.json"))
con = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender")
cur = con.cursor()
DIMSQL = {
 "balance_snapshots.snapshot_fiscal_year": "EXTRACT(YEAR FROM s.snapshot_date)::int + CASE WHEN EXTRACT(MONTH FROM s.snapshot_date) >= 11 THEN 1 ELSE 0 END",
 "balance_snapshots.snapshot_fiscal_quarter": "(EXTRACT(YEAR FROM s.snapshot_date)::int + CASE WHEN EXTRACT(MONTH FROM s.snapshot_date) >= 11 THEN 1 ELSE 0 END)::text || '-' || (CASE WHEN EXTRACT(MONTH FROM s.snapshot_date) IN (11,12,1) THEN 1 WHEN EXTRACT(MONTH FROM s.snapshot_date) IN (2,3,4) THEN 2 WHEN EXTRACT(MONTH FROM s.snapshot_date) IN (5,6,7) THEN 3 ELSE 4 END)::text",
 "balance_snapshots.is_fiscal_quarter_end": "EXTRACT(MONTH FROM s.snapshot_date) IN (1,4,7,10)",
 "balance_snapshots.is_calendar_quarter_end": "EXTRACT(MONTH FROM s.snapshot_date) IN (3,6,9,12)",
 "loans.product_code": "l.product_code",
 "loans.product_name": "CASE l.product_code WHEN 'MTG' THEN 'Mortgage' WHEN 'AUTO' THEN 'Auto loan' WHEN 'PERS' THEN 'Personal loan' WHEN 'SBL' THEN 'Small-business loan' END",
 "loans.status": "l.status",
 "loans.term_months": "l.term_months",
 "loans.orig_fiscal_year": "EXTRACT(YEAR FROM l.orig_date)::int + CASE WHEN EXTRACT(MONTH FROM l.orig_date) >= 11 THEN 1 ELSE 0 END",
 "loans.orig_fiscal_quarter": "(EXTRACT(YEAR FROM l.orig_date)::int + CASE WHEN EXTRACT(MONTH FROM l.orig_date) >= 11 THEN 1 ELSE 0 END)::text || '-' || (CASE WHEN EXTRACT(MONTH FROM l.orig_date) IN (11,12,1) THEN 1 WHEN EXTRACT(MONTH FROM l.orig_date) IN (2,3,4) THEN 2 WHEN EXTRACT(MONTH FROM l.orig_date) IN (5,6,7) THEN 3 ELSE 4 END)::text",
 "loans.closed_fiscal_year": "EXTRACT(YEAR FROM l.closed_date)::int + CASE WHEN EXTRACT(MONTH FROM l.closed_date) >= 11 THEN 1 ELSE 0 END",
 "loans.closed_fiscal_quarter": "(EXTRACT(YEAR FROM l.closed_date)::int + CASE WHEN EXTRACT(MONTH FROM l.closed_date) >= 11 THEN 1 ELSE 0 END)::text || '-' || (CASE WHEN EXTRACT(MONTH FROM l.closed_date) IN (11,12,1) THEN 1 WHEN EXTRACT(MONTH FROM l.closed_date) IN (2,3,4) THEN 2 WHEN EXTRACT(MONTH FROM l.closed_date) IN (5,6,7) THEN 3 ELSE 4 END)::text",
 "officers.full_name": "o.full_name",
 "officers.branch_city": "o.branch_city",
 "customers.region": "a.province_code",
 "customers.segment": "c.segment",
 "customers.onboarding_province_code": "c.province_code",
 "customers.current_city": "a.city",
}
names = list(DIMSQL)
sql = f"""SELECT s.snapshot_date, s.days_past_due, {', '.join(DIMSQL[n] + ' AS d' + str(i) for i, n in enumerate(names))}
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
JOIN customers c ON c.customer_id = l.customer_id
JOIN officers o ON o.officer_id = l.officer_id
LEFT JOIN addresses a ON a.customer_id = c.customer_id AND a.valid_to IS NULL
WHERE c.email NOT LIKE '%@test.northbank.ca' AND s.balance > 0"""
cur.execute(sql); rows = cur.fetchall()
cur.execute("SELECT COUNT(*) FROM addresses WHERE valid_to IS NULL GROUP BY customer_id HAVING COUNT(*) > 1"); assert not cur.fetchall()
print("active snapshot rows", len(rows))
col = {n: i + 2 for i, n in enumerate(names)}
def bucket(d, g):
    if g is None: return None
    if g == "day": return d
    if g == "week": return d - dt.timedelta(days=d.weekday())
    if g == "month": return d.replace(day=1)
    if g == "quarter": return dt.date(d.year, 3 * ((d.month - 1) // 3) + 1, 1)
    if g == "year": return dt.date(d.year, 1, 1)
cache = {}
def maxdates(dims, grain, lo, hi, dpd_only=False):
    k = (tuple(dims), grain, lo, hi, dpd_only)
    if k in cache: return cache[k]
    grp = collections.defaultdict(set)
    for r in rows:
        d = r[0]
        if d < lo or d > hi or (dpd_only and r[1] < 90): continue
        grp[(bucket(d, grain),) + tuple(r[col[x]] for x in dims)].add(d)
    m = max((len(v) for v in grp.values()), default=0)
    cache[k] = m; return m
out = []
for t in T:
    rec = {"tid": t["tid"], "theirs": t["forbidden"], "their_max": t["max_dates_per_group"], "source": t["source"], "kind": t["kind"], "metric": t["metric"], "grain": t["grain"], "dims": t["dims"]}
    if t["kind"] == "period":
        rec.update(mine=0, my_max=None)
    else:
        td = t["query"]["timeDimensions"][0]
        assert td["dimension"] == "balance_snapshots.snapshot_date" and td.get("granularity") == t["grain"]
        lo, hi = (dt.date.fromisoformat(x) for x in td["dateRange"])
        m = maxdates(t["dims"], t["grain"], lo, hi)
        rec.update(mine=int(m > 1), my_max=m)
        if t["metric"] == "balance_snapshots.delinquent_balance_90d":
            rec["dpd_only_max"] = maxdates(t["dims"], t["grain"], lo, hi, True)
    out.append(rec)
json.dump(out, open("/home/claude/indep_check/exp2b/my_truth.json", "w"), indent=0, default=str)
c = collections.Counter((r["source"], r["kind"], r["mine"]) for r in out)
print(c)
print("forbidden mine", sum(r["mine"] for r in out), "theirs", sum(r["theirs"] for r in out))
print("valid mine", sum(1 - r["mine"] for r in out), "theirs", sum(1 - r["theirs"] for r in out))
dis = [r for r in out if r["mine"] != r["theirs"]]
print("disagreements", len(dis)); [print(r) for r in dis[:20]]
maxdis = [r for r in out if r["kind"] == "snapshot" and r["my_max"] != r["their_max"]]
print("max_dates disagreements", len(maxdis)); [print(r) for r in maxdis[:10]]
qv = [r for r in out if r["source"] == "exp2" and r["kind"] == "snapshot" and r["grain"] in ("quarter", "year") and r["mine"] == 0]
print("quarter/year snapshot valid:", len(qv), sorted({(r["grain"], tuple(r["dims"])) for r in qv}))
print("valid snapshot by grain (exp2):", collections.Counter((r["grain"], r["mine"]) for r in out if r["source"] == "exp2" and r["kind"] == "snapshot"))
print("extras forbidden:", collections.Counter(r["mine"] for r in out if r["source"] == "extra"), "min max-dates among extras:", min(r["my_max"] for r in out if r["source"] == "extra"))
dd = [r for r in out if "dpd_only_max" in r and int(r["dpd_only_max"] > 1) != r["mine"]]
print("delinquent_balance: verdict would differ if only dpd>=90 rows counted:", len(dd), [(r["tid"], r["grain"], r["dims"]) for r in dd[:5]])
