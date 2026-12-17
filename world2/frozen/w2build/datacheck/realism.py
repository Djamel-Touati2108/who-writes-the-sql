"""Realism metrics for world2 (independent of the generator). Read-only.
Computes, per A6 definitions with R1/R2/R3 applied (CAD at the snapshot/event date rate with fallback to
the latest earlier rate, test customers excluded), M01, M02, M06, M09, M40, M48, M49 and supporting
breakdowns for several snapshot dates, and annual charge-off rate (M35) and yield (M39).
Writes realism.md and realism.json.   Run: python3 -I realism.py
"""
import bisect
import datetime as dt
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DB, HERE  # noqa: E402

db = DB()
DATES = ["2023-11-30", "2024-09-30", "2025-09-30", "2026-09-30"]


def df(sql):
    rows = db.q(sql)
    cur = db.c.cursor()
    cur.execute(sql + " limit 0") if False else None
    return rows


def frame(sql, cols):
    return pd.DataFrame(db.q(sql), columns=cols)


fx = db.q("select rate_date, cad_per_unit from fx_rates where currency_code='USD' order by 1")
fx_d = [r[0] for r in fx]
fx_v = [float(r[1]) for r in fx]


def rate(ccy, d):
    if ccy == "CAD":
        return 1.0
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    i = bisect.bisect_right(fx_d, d) - 1
    return fx_v[i]


TEST = "(select customer_id from customers where email like '%@test.harbourline.ca')"

loans = frame("""select l.loan_id, l.product_code, l.currency_code, l.annual_rate_bps, l.principal, l.orig_date, l.term_months,
                        b.customer_id primary_id
                 from loans l join loan_borrowers b on b.loan_id=l.loan_id and b.role='primary'
                 where l.loan_id not in (select loan_id from loan_borrowers where customer_id in %s)""" % TEST,
              ["loan_id", "product", "ccy", "rate_bps", "principal", "orig_date", "term", "primary_id"])
accts = frame("""select a.account_id, a.product_code, a.currency_code, h.customer_id primary_id
                 from deposit_accounts a join account_holders h on h.account_id=a.account_id and h.role='primary'
                 where a.account_id not in (select account_id from account_holders where customer_id in %s)""" % TEST,
              ["account_id", "product", "ccy", "primary_id"])
seg = frame("select customer_id, segment, valid_from, valid_to from customer_segment_history", ["customer_id", "segment", "vf", "vt"])
borrowers = frame("select loan_id, customer_id from loan_borrowers", ["loan_id", "customer_id"])
holders = frame("select account_id, customer_id from account_holders", ["account_id", "customer_id"])

out = {}
md = ["# Realism metrics (independent computation)", "",
      "All money in C$ millions unless stated; test customers excluded (R3); USD converted at the snapshot-date rate, falling back to the latest earlier rate (R2).", ""]


def seg_on(d):
    d = dt.date.fromisoformat(d)
    s = seg[(seg.vf <= d) & (seg.vt.isna() | (seg.vt > d))]
    return s.set_index("customer_id").segment


for d in DATES:
    r = rate("USD", d)
    ls = frame("select loan_id, balance, days_past_due from loan_balance_snapshots where snapshot_date='%s'" % d, ["loan_id", "balance", "dpd"])
    ls = ls.merge(loans, on="loan_id")
    ls["cad"] = ls.balance / 100.0 * ls.ccy.map(lambda c: rate(c, d))
    act = ls[ls.balance > 0]
    ds = frame("select account_id, balance, status from deposit_balance_snapshots where snapshot_date='%s'" % d, ["account_id", "balance", "status"])
    ds = ds.merge(accts, on="account_id")
    ds["cad"] = ds.balance / 100.0 * ds.ccy.map(lambda c: rate(c, d))
    dact = ds[(ds.status == "open") & (ds.balance > 0)]
    m01 = ls.cad.sum()
    m02 = len(act)
    m06 = 100.0 * (act.dpd >= 90).sum() / m02
    m05 = 100.0 * (act.dpd >= 30).sum() / m02
    m09 = 100.0 * act[act.dpd >= 90].cad.sum() / m01
    m40 = ds.cad.sum()
    m48 = 100.0 * m01 / m40
    cust = set(borrowers[borrowers.loan_id.isin(act.loan_id)].customer_id) | set(holders[holders.account_id.isin(dact.account_id)].customer_id)
    m49 = len(cust)
    sg = seg_on(d)
    prod = act.groupby("product").agg(n=("loan_id", "size"), bal=("cad", "sum"),
                                      d30=("dpd", lambda x: 100.0 * (x >= 30).mean()), d90=("dpd", lambda x: 100.0 * (x >= 90).mean()),
                                      rate=("rate_bps", "mean"))
    prod["avg_bal"] = prod.bal / prod.n
    prod["usd_bal_share"] = act[act.ccy == "USD"].groupby("product").cad.sum() / prod.bal * 100
    dprod = ds.groupby("product").agg(n=("account_id", "size"), bal=("cad", "sum"), dormant=("status", lambda x: 100.0 * (x == "dormant").mean()),
                                      zero=("balance", lambda x: 100.0 * (x == 0).mean()))
    dprod["avg_bal_per_acct"] = dprod.bal / dprod.n
    dprod["usd_bal_share"] = ds[ds.ccy == "USD"].groupby("product").cad.sum() / dprod.bal * 100
    ds["segment"] = ds.primary_id.map(sg)
    dseg = ds.groupby(["product", "segment"]).agg(n=("account_id", "size"), bal=("cad", "sum"))
    dseg["per_acct"] = dseg.bal / dseg.n
    act_seg = act.assign(segment=act.primary_id.map(sg)).groupby("segment").agg(n=("loan_id", "size"), bal=("cad", "sum"))
    o = dict(M01_mn=m01 / 1e6, M02=m02, M05=m05, M06=m06, M09=m09, M40_mn=m40 / 1e6, M48=m48, M49=m49,
             usd_share_loans=100.0 * ls[ls.ccy == "USD"].cad.sum() / m01, usd_share_deposits=100.0 * ds[ds.ccy == "USD"].cad.sum() / m40,
             deposit_accounts=len(ds), active_deposit_accounts=len(dact), usd_rate=r)
    out[d] = dict(summary=o, loan_by_product=prod.reset_index().to_dict("records"), dep_by_product=dprod.reset_index().to_dict("records"),
                  dep_by_product_segment=dseg.reset_index().to_dict("records"), loans_by_segment=act_seg.reset_index().to_dict("records"))
    md += ["## Snapshot %s (USD rate %.4f)" % (d, r), "",
           "| M01 C$m | M02 | M05 % | M06 % | M09 % | M40 C$m | M48 % | M49 | USD share of M01 % | USD share of M40 % |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
           "| %.1f | %d | %.2f | %.2f | %.2f | %.1f | %.1f | %d | %.1f | %.1f |" % (m01 / 1e6, m02, m05, m06, m09, m40 / 1e6, m48, m49, o["usd_share_loans"], o["usd_share_deposits"]), "",
           "Loans by product:", "", "| product | active loans | balance C$m | avg balance C$ | dpd30 % | dpd90 % | mean rate % | USD % of balance |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for p, x in prod.iterrows():
        md.append("| %s | %d | %.1f | %.0f | %.2f | %.2f | %.2f | %.1f |" % (p, x.n, x.bal / 1e6, x.avg_bal, x.d30, x.d90, x.rate / 100, 0 if pd.isna(x.usd_bal_share) else x.usd_bal_share))
    md += ["", "Deposits by product:", "", "| product | accounts | balance C$m | avg per account C$ | dormant % | zero-balance % | USD % of balance |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for p, x in dprod.iterrows():
        md.append("| %s | %d | %.1f | %.0f | %.1f | %.1f | %.1f |" % (p, x.n, x.bal / 1e6, x.avg_bal_per_acct, x.dormant, x.zero, 0 if pd.isna(x.usd_bal_share) else x.usd_bal_share))
    md += ["", "Deposit balance per account by product and primary holder's segment (C$):", "", "| product | segment | accounts | per account |", "| --- | --- | --- | --- |"]
    for (p, s), x in dseg.iterrows():
        md.append("| %s | %s | %d | %.0f |" % (p, s, x.n, x.per_acct))
    md += ["", "Active loans by primary borrower's segment:", "", "| segment | loans | balance C$m |", "| --- | --- | --- |"]
    for s, x in act_seg.iterrows():
        md.append("| %s | %d | %.1f |" % (s, x.n, x.bal / 1e6))
    md.append("")

# ---------------- flows by calendar year (M35, M39, rates, fees, service) ----------------
real_loans = set(loans.loan_id)
snapm = frame("""select s.snapshot_date, l.currency_code, sum(s.balance) from loan_balance_snapshots s join loans l using(loan_id)
                 where l.loan_id not in (select loan_id from loan_borrowers where customer_id in %s) group by 1,2""" % TEST, ["d", "ccy", "bal"])
snapm["cad"] = [b / 100.0 * rate(c, d) for b, c, d in zip(snapm.bal.astype(float), snapm.ccy, snapm.d)]
m01_by_me = snapm.groupby("d").cad.sum()
acc = frame("""select a.accrual_month_end, l.currency_code, l.product_code, sum(a.amount) from interest_accruals a join loans l using(loan_id)
               where l.loan_id not in (select loan_id from loan_borrowers where customer_id in %s) group by 1,2,3""" % TEST, ["d", "ccy", "product", "amt"])
acc["cad"] = [a / 100.0 * rate(c, d) for a, c, d in zip(acc.amt.astype(float), acc.ccy, acc.d)]
co = frame("""select c.charge_off_date, l.currency_code, l.product_code, c.amount from charge_offs c join loans l using(loan_id)
              where l.loan_id not in (select loan_id from loan_borrowers where customer_id in %s)""" % TEST, ["d", "ccy", "product", "amt"])
co["cad"] = [a / 100.0 * rate(c, d) for a, c, d in zip(co.amt, co.ccy, co.d)]
rc = frame("""select r.recovery_date, l.currency_code, l.product_code, r.amount from recoveries r join loans l using(loan_id)
              where l.loan_id not in (select loan_id from loan_borrowers where customer_id in %s)""" % TEST, ["d", "ccy", "product", "amt"])
rc["cad"] = [a / 100.0 * rate(c, d) for a, c, d in zip(rc.amt, rc.ccy, rc.d)]
fees = frame("""select f.fee_date, f.currency_code, f.fee_type, f.source_type, f.amount from fees f
                where f.status='charged' and not f.waived and not (
                  (f.source_type='loan' and f.source_id in (select loan_id from loan_borrowers where customer_id in %s)) or
                  (f.source_type='deposit_account' and f.source_id in (select account_id from account_holders where customer_id in %s)))""" % (TEST, TEST),
             ["d", "ccy", "fee_type", "src", "amt"])
fees["cad"] = [a / 100.0 * rate(c, d) for a, c, d in zip(fees.amt, fees.ccy, fees.d)]
dint = frame("""select date_trunc('year', t.txn_date)::date, a.currency_code, a.product_code, sum(t.amount) from deposit_transactions t join deposit_accounts a using(account_id)
                where t.description='Interest' and t.status='posted' and a.account_id not in (select account_id from account_holders where customer_id in %s) group by 1,2,3""" % TEST,
             ["y", "ccy", "product", "amt"])
dep_by_me = frame("""select s.snapshot_date, a.currency_code, a.product_code, sum(s.balance) from deposit_balance_snapshots s join deposit_accounts a using(account_id)
                     where a.account_id not in (select account_id from account_holders where customer_id in %s) group by 1,2,3""" % TEST, ["d", "ccy", "product", "bal"])
dep_by_me["cad"] = [b / 100.0 * rate(c, d) for b, c, d in zip(dep_by_me.bal.astype(float), dep_by_me.ccy, dep_by_me.d)]

md += ["## Calendar-year flows (R13 annualization: x12 / month-ends in the data)", "",
       "| year | month-ends | avg M01 C$m | gross charge-offs C$m | recoveries C$m | M35 net charge-off rate % | interest income C$m | M39 yield % | net fee income C$m | deposit interest paid C$m | deposit interest / avg deposits % |",
       "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
flows = {}
for y in (2023, 2024, 2025, 2026):
    mes = [d for d in m01_by_me.index if d.year == y]
    n = len(mes)
    avg = m01_by_me[mes].mean()
    g = co[co.d.map(lambda d: d.year == y)].cad.sum()
    rr = rc[rc.d.map(lambda d: d.year == y)].cad.sum()
    ii = acc[acc.d.map(lambda d: d.year == y)].cad.sum()
    ff = fees[fees.d.map(lambda d: d.year == y)].cad.sum()
    di = sum(float(a) / 100.0 * (1 if c == "CAD" else sum(rate("USD", d) for d in mes) / n) for yy, c, p, a in dint.itertuples(index=False) if yy.year == y)
    davg = dep_by_me[dep_by_me.d.map(lambda d: d.year == y)].groupby("d").cad.sum().mean()
    m35 = (g - rr) / avg * 12 / n * 100
    m39 = ii / avg * 12 / n * 100
    dcost = di / davg * 12 / n * 100
    flows[y] = dict(n=n, avg_m01=avg, gross=g, rec=rr, m35=m35, interest=ii, m39=m39, fees=ff, dep_int=di, dep_cost=dcost)
    md.append("| %d | %d | %.1f | %.2f | %.2f | %.2f | %.1f | %.2f | %.2f | %.2f | %.2f |" % (y, n, avg / 1e6, g / 1e6, rr / 1e6, m35, ii / 1e6, m39, ff / 1e6, di / 1e6, dcost))

# by product, full data range
md += ["", "By loan product over the whole range (2023-11 to 2026-09):", "", "| product | avg balance C$m | annualized net charge-off % | annualized yield % | gross charge-offs C$m | recoveries/charge-offs % |", "| --- | --- | --- | --- | --- | --- |"]
snapp = frame("""select s.snapshot_date, l.currency_code, l.product_code, sum(s.balance) from loan_balance_snapshots s join loans l using(loan_id)
                 where l.loan_id not in (select loan_id from loan_borrowers where customer_id in %s) group by 1,2,3""" % TEST, ["d", "ccy", "product", "bal"])
snapp["cad"] = [b / 100.0 * rate(c, d) for b, c, d in zip(snapp.bal.astype(float), snapp.ccy, snapp.d)]
nme = snapp.d.nunique()
byp = {}
for p in sorted(snapp["product"].unique()):
    avg = snapp[snapp["product"] == p].groupby("d").cad.sum().sum() / nme
    g = co[co["product"] == p].cad.sum()
    rr = rc[rc["product"] == p].cad.sum()
    ii = acc[acc["product"] == p].cad.sum()
    byp[p] = dict(avg=avg, nco=(g - rr) / avg * 12 / nme * 100, yld=ii / avg * 12 / nme * 100)
    md.append("| %s | %.1f | %.2f | %.2f | %.2f | %.0f |" % (p, avg / 1e6, byp[p]["nco"], byp[p]["yld"], g / 1e6, 100 * rr / g if g else 0))

# originations, rates, terms, sizes
orig = frame("""select l.product_code, l.currency_code, date_part('year', l.orig_date)::int, count(*), avg(l.principal)/100, sum(l.principal*l.annual_rate_bps)::numeric/sum(l.principal)/100,
                       sum(l.principal*l.term_months)::numeric/sum(l.principal)
                from loans l where l.orig_date>='2023-11-01' and l.loan_id not in (select loan_id from loan_borrowers where customer_id in %s)
                group by 1,2,3 order by 1,2,3""" % TEST, ["product", "ccy", "year", "n", "avg_principal", "w_rate", "w_term"])
md += ["", "Originations from 2023-11-01 (native currency):", "", "| product | ccy | year | loans | avg principal | wtd rate % | wtd term (months) |", "| --- | --- | --- | --- | --- | --- | --- |"]
for x in orig.itertuples(index=False):
    md.append("| %s | %s | %d | %d | %.0f | %.2f | %.0f |" % (x.product, x.ccy, x.year, x.n, x.avg_principal, x.w_rate, x.w_term))
carried = frame("""select product_code, count(*), avg(principal)/100, avg(annual_rate_bps)/100.0, avg(term_months), min(orig_date), max(orig_date)
                   from loans where orig_date<'2023-11-01' group by 1 order by 1""", ["product", "n", "avg_principal", "rate", "term", "min_orig", "max_orig"])
md += ["", "Carried-over loans:", "", "| product | loans | avg principal | mean rate % | mean term | earliest orig | latest orig |", "| --- | --- | --- | --- | --- | --- | --- |"]
for x in carried.itertuples(index=False):
    md.append("| %s | %d | %.0f | %.2f | %.0f | %s | %s |" % tuple(x))
rate_by_year = frame("""select product_code, case when orig_date<'2016-01-01' then '<2016' when orig_date<'2020-01-01' then '2016-19' when orig_date<'2022-04-01' then '2020-22Q1' when orig_date<'2023-11-01' then '2022Q2-23' else '2023-11+' end,
                        count(*), avg(annual_rate_bps)/100.0 from loans where product_code='MTG' group by 1,2 order by 2""", ["p", "bucket", "n", "rate"])
md += ["", "Mortgage rate at origination by period (stored rate never changes except by modification):", "", "| period | loans | mean rate % |", "| --- | --- | --- |"]
for x in rate_by_year.itertuples(index=False):
    md.append("| %s | %d | %.2f |" % (x.bucket, x.n, x.rate))
# MTG terms: Canadian mortgages amortize up to 25-30y with 5-year renewals
mtgterm = frame("select term_months, count(*) from loans where product_code='MTG' group by 1 order by 1", ["term", "n"])
md += ["", "MTG term_months distribution: " + ", ".join("%d=%d" % tuple(x) for x in mtgterm.itertuples(index=False)), ""]

# applications
apps = frame("""select product_code, count(*), 100.0*avg((decision='approved')::int) filter (where decision in ('approved','declined')),
                       percentile_cont(0.5) within group (order by decision_date-received_date) filter (where decision in ('approved','declined')),
                       100.0*avg((exists(select 1 from loans l where l.application_id=a.application_id))::int) filter (where decision='approved' and decision_date<='2026-08-01')
                from loan_applications a where customer_id not in %s group by 1 order by 1""" % TEST, ["product", "n", "approval", "median_days", "pull_through"])
md += ["Applications:", "", "| product | received | approval rate % | median days to decision | pull-through % |", "| --- | --- | --- | --- | --- |"]
for x in apps.itertuples(index=False):
    md.append("| %s | %d | %.1f | %.1f | %.1f |" % tuple(x))

# payments behaviour
pay = frame("""with i as (select loan_id, installment_no, min(due_date) due, min(paid_date) filter (where status='posted') paid from loan_payments group by 1,2)
               select l.product_code, count(*), 100.0*avg((paid<=due+5)::int), 100.0*avg((paid is null or paid>due+30)::int)
               from i join loans l using(loan_id) where due<='2026-08-31' and l.loan_id not in (select loan_id from loan_borrowers where customer_id in %s) group by 1 order by 1""" % TEST,
            ["product", "inst", "on_time", "missed"])
md += ["", "Installments due 2023-11-01..2026-08-31 (M29/M30/M31):", "", "| product | installments | on-time % (M30) | missed % (M31 share) |", "| --- | --- | --- | --- |"]
for x in pay.itertuples(index=False):
    md.append("| %s | %d | %.2f | %.2f |" % tuple(x))

# service per customer
svc = frame("""select date_part('year', call_ts)::int, count(*) from support_calls where customer_id not in %s group by 1 order by 1""" % TEST, ["y", "calls"])
cmp_ = frame("""select date_part('year', opened_date)::int, count(*), percentile_cont(0.5) within group (order by resolved_date-opened_date), 100.0*avg((resolved_date-opened_date<=15)::int) filter (where resolved_date is not null)
                from complaints where customer_id not in %s group by 1 order by 1""" % TEST, ["y", "complaints", "median_days", "within15"])
md += ["", "Service (real customers): calls and complaints per active customer (M49 at 2026-09-30 = %d):" % out["2026-09-30"]["summary"]["M49"], "",
       "| year | calls | calls per active customer per year | complaints | complaints per 1,000 active customers per year | median days to resolve | resolved within 15 days % |", "| --- | --- | --- | --- | --- | --- | --- |"]
m49 = out["2026-09-30"]["summary"]["M49"]
for (y, c), (_, k, md_, w15) in zip(svc.itertuples(index=False), cmp_.itertuples(index=False)):
    months = 2 if y == 2023 else (9 if y == 2026 else 12)
    md.append("| %d | %d | %.2f (annualized) | %d | %.1f (annualized) | %.1f | %.1f |" % (y, c, c / m49 * 12 / months, k, k / m49 * 1000 * 12 / months, md_ or 0, w15 or 0))
reason = frame("select reason_code, count(*) from support_calls group by 1 order by 2 desc", ["r", "n"])
hours = frame("select extract(hour from call_ts)::int, count(*) from support_calls group by 1 order by 1", ["h", "n"])
md += ["", "Call reasons: " + ", ".join("%s=%d" % tuple(x) for x in reason.itertuples(index=False)),
       "", "Calls by hour (Toronto): " + ", ".join("%02d=%d" % tuple(x) for x in hours.itertuples(index=False)), ""]

# customers: age and tenure, products per customer
agep = frame("""select case when age('2026-09-30', birth_date) < interval '30 years' then 'under 30' when age('2026-09-30', birth_date) < interval '45 years' then '30-44'
                       when age('2026-09-30', birth_date) < interval '60 years' then '45-59' else '60+' end, count(*)
                from customers where email not like '%@test.harbourline.ca' group by 1 order by 1""", ["band", "n"])
md += ["Age band at 2026-09-30 (all real customers): " + ", ".join("%s=%d" % tuple(x) for x in agep.itertuples(index=False)), ""]
segnow = frame("select segment, count(*) from customer_segment_history where valid_to is null group by 1 order by 2 desc", ["s", "n"])
md += ["Current segment: " + ", ".join("%s=%d" % tuple(x) for x in segnow.itertuples(index=False)), ""]
# deposit flows per month by product (inflow/outflow balance)
flow = frame("""select a.product_code, t.direction, count(*), sum(t.amount)/100.0 from deposit_transactions t join deposit_accounts a using(account_id)
                where t.status='posted' group by 1,2 order by 1,2""", ["p", "dir", "n", "amt"])
md += ["Posted deposit transactions over the range (native units): " + "; ".join("%s %s n=%d sum=%.0f" % tuple(x) for x in flow.itertuples(index=False)), ""]
open(os.path.join(HERE, "realism.md"), "w").write("\n".join(md) + "\n")
json.dump(dict(snapshots=out, flows=flows, by_product=byp), open(os.path.join(HERE, "realism.json"), "w"), indent=1, default=str)
print("\n".join(md))
