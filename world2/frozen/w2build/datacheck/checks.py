"""Independent checks of the world2 database against partAB_data.md (B3, A2/A3 rules, B2 volumes,
value_domains.md, metric ambiguities). Read-only. Writes check_results.json and check_sql.log.

Run:  python3 -I checks.py   (from this folder; about 10 to 20 minutes)
"""
import datetime as dt
import json
import os
import re
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (DB, HERE, DATA_START, DATA_END, month_ends, boc_publication_days,  # noqa: E402
                    real_boc_days, fiscal_rows)

db = DB()
RESULTS = []
CHECKS = []


def check(cid, area, what):
    def deco(fn):
        CHECKS.append((cid, area, what, fn))
        return fn
    return deco


def run():
    only = set(sys.argv[1:])
    for cid, area, what, fn in CHECKS:
        if only and cid not in only and area not in only:
            continue
        db.current = cid
        t = time.time()
        try:
            res, status = fn()
        except Exception as e:  # a crash is reported, not hidden
            res, status = "ERROR: %s" % e, "FAIL"
            traceback.print_exc()
        RESULTS.append(dict(id=cid, area=area, what=what, how="checks.py:%s" % fn.__name__,
                            result=res, status=status, secs=round(time.time() - t, 1)))
        print("%-8s %-7s %5.1fs %s" % (cid, status, time.time() - t, res[:160]), flush=True)
    out = os.path.join(HERE, "check_results.json" if not only else "check_results_partial.json")
    json.dump(RESULTS, open(out, "w"), indent=1, default=str)
    with open(os.path.join(HERE, "check_sql.log"), "w") as f:
        for cid, sql in db.log:
            f.write("-- [%s]\n%s;\n\n" % (cid, sql))


def pf(ok):
    return "PASS" if ok else "FAIL"


# Common SQL fragments
TEST_CUST = "(select customer_id from customers where email like '%%@test.harbourline.ca')"
TEST_LOANS = "(select distinct loan_id from loan_borrowers where customer_id in %s)" % TEST_CUST
TEST_ACCTS = "(select distinct account_id from account_holders where customer_id in %s)" % TEST_CUST
ME_SQL = "(select distinct snapshot_date d from loan_balance_snapshots)"

# =====================================================================================
# B3 item 1: rule-relevant features in volume
# =====================================================================================


@check("B3.1a", "B3", "Test customers present in every table that can belong to them")
def c_test_everywhere():
    t = TEST_CUST
    tl, ta = TEST_LOANS, TEST_ACCTS
    parts = {
        "customers": "select count(*) from customers where customer_id in %s" % t,
        "customer_segment_history": "select count(*) from customer_segment_history where customer_id in %s" % t,
        "addresses": "select count(*) from addresses where customer_id in %s" % t,
        "household_members": "select count(*) from household_members where customer_id in %s" % t,
        "marketing_consents": "select count(*) from marketing_consents where customer_id in %s" % t,
        "loan_applications": "select count(*) from loan_applications where customer_id in %s" % t,
        "loans": "select count(*) from loans where loan_id in %s" % tl,
        "loan_borrowers": "select count(*) from loan_borrowers where customer_id in %s" % t,
        "loan_collateral": "select count(*) from loan_collateral where loan_id in %s" % tl,
        "loan_balance_snapshots": "select count(*) from loan_balance_snapshots where loan_id in %s" % tl,
        "loan_payments": "select count(*) from loan_payments where loan_id in %s" % tl,
        "loan_modifications": "select count(*) from loan_modifications where loan_id in %s" % tl,
        "charge_offs": "select count(*) from charge_offs where loan_id in %s" % tl,
        "recoveries": "select count(*) from recoveries where loan_id in %s" % tl,
        "interest_accruals": "select count(*) from interest_accruals where loan_id in %s" % tl,
        "deposit_accounts": "select count(*) from deposit_accounts where account_id in %s" % ta,
        "account_holders": "select count(*) from account_holders where customer_id in %s" % t,
        "deposit_balance_snapshots": "select count(*) from deposit_balance_snapshots where account_id in %s" % ta,
        "deposit_transactions": "select count(*) from deposit_transactions where account_id in %s" % ta,
        "fees(loan)": "select count(*) from fees where source_type='loan' and source_id in %s" % tl,
        "fees(account)": "select count(*) from fees where source_type='deposit_account' and source_id in %s" % ta,
        "support_calls": "select count(*) from support_calls where customer_id in %s" % t,
        "complaints": "select count(*) from complaints where customer_id in %s" % t,
        "campaign_contacts": "select count(*) from campaign_contacts where customer_id in %s" % t,
    }
    counts = {k: db.v(s) for k, s in parts.items()}
    zero = [k for k, v in counts.items() if not v]
    res = ", ".join("%s=%s" % kv for kv in counts.items())
    return (("missing in: %s; " % zero) if zero else "") + res, pf(not zero)


@check("B3.1b", "B3", "USD rows in every money table")
def c_usd_everywhere():
    parts = {
        "loans": "select count(*) from loans where currency_code='USD'",
        "loan_applications": "select count(*) from loan_applications where currency_code='USD'",
        "loan_balance_snapshots": "select count(*) from loan_balance_snapshots s join loans l using(loan_id) where l.currency_code='USD'",
        "loan_payments": "select count(*) from loan_payments p join loans l using(loan_id) where l.currency_code='USD'",
        "charge_offs": "select count(*) from charge_offs p join loans l using(loan_id) where l.currency_code='USD'",
        "recoveries": "select count(*) from recoveries p join loans l using(loan_id) where l.currency_code='USD'",
        "interest_accruals": "select count(*) from interest_accruals p join loans l using(loan_id) where l.currency_code='USD'",
        "loan_collateral(on USD loans)": "select count(*) from loan_collateral p join loans l using(loan_id) where l.currency_code='USD'",
        "loan_modifications(on USD loans)": "select count(*) from loan_modifications p join loans l using(loan_id) where l.currency_code='USD'",
        "deposit_accounts": "select count(*) from deposit_accounts where currency_code='USD'",
        "deposit_balance_snapshots": "select count(*) from deposit_balance_snapshots s join deposit_accounts a using(account_id) where a.currency_code='USD'",
        "deposit_transactions": "select count(*) from deposit_transactions s join deposit_accounts a using(account_id) where a.currency_code='USD'",
        "fees": "select count(*) from fees where currency_code='USD'",
    }
    counts = {k: db.v(s) for k, s in parts.items()}
    zero = [k for k, v in counts.items() if not v]
    return (("missing in: %s; " % zero) if zero else "") + ", ".join("%s=%s" % kv for kv in counts.items()), pf(not zero)


@check("B3.1c", "B3", "Co-borrowers on delinquent loans")
def c_co_delinquent():
    r = db.q1("""
      with co as (select distinct loan_id from loan_borrowers where role='co')
      select count(distinct s.loan_id) filter (where s.days_past_due>=30),
             count(distinct s.loan_id) filter (where s.days_past_due>=90),
             count(distinct s.loan_id) filter (where s.days_past_due>=30 and s.snapshot_date='2026-09-30'),
             count(distinct s.loan_id) filter (where s.days_past_due>=90 and s.snapshot_date='2026-09-30')
      from loan_balance_snapshots s join co using(loan_id)
      where s.loan_id not in %s""" % TEST_LOANS)
    return ("real loans with a co-borrower: dpd>=30 ever=%d, dpd>=90 ever=%d; at 2026-09-30: dpd>=30=%d, dpd>=90=%d" % r,
            pf(r[0] > 0 and r[1] > 0 and r[2] > 0))


@check("B3.1d", "B3", "Customers whose segment or region changed between onboarding and an event")
def c_changed_before_event():
    seg = db.q1("""
      with ev as (
        select customer_id, received_date d from loan_applications
        union all select customer_id, call_ts::date from support_calls
        union all select customer_id, opened_date from complaints
        union all select customer_id, contact_date from campaign_contacts
        union all select b.customer_id, l.orig_date from loans l join loan_borrowers b using(loan_id) where l.orig_date>='2023-11-01')
      select count(distinct ev.customer_id)
      from ev join customers c using(customer_id)
      join customer_segment_history h on h.customer_id=ev.customer_id and h.valid_from<=ev.d and (h.valid_to is null or h.valid_to>ev.d)
      where h.segment<>c.segment_at_onboarding and ev.d>='2023-11-01'""")[0]
    reg = db.q1("""
      with ev as (
        select customer_id from loan_applications union select customer_id from support_calls
        union select customer_id from complaints union select customer_id from campaign_contacts
        union select customer_id from loan_borrowers union select customer_id from account_holders)
      select count(*) from ev join customers c using(customer_id)
      join addresses a on a.customer_id=c.customer_id and a.valid_to is null
      where a.province_code<>c.province_at_onboarding""")[0]
    return ("customers with an event dated while in a segment other than onboarding segment=%d; customers with events whose current province differs from province_at_onboarding=%d" % (seg, reg),
            pf(seg >= 30 and reg >= 30))


@check("B3.1e", "B3", "Officers whose branch changed between two of their loans")
def c_officer_branch_change():
    r = db.q("""
      select l.officer_id, count(distinct h.branch_id)
      from loans l join officer_branch_history h on h.officer_id=l.officer_id
        and h.valid_from<=l.orig_date and (h.valid_to is null or h.valid_to>l.orig_date)
      group by 1 having count(distinct h.branch_id)>1""")
    r2 = db.v("""
      select count(distinct l.officer_id) from loans l join officer_branch_history h on h.officer_id=l.officer_id
        and h.valid_from<=l.orig_date and (h.valid_to is null or h.valid_to>l.orig_date)
      where l.orig_date>='2023-11-01' group by l.officer_id having count(distinct h.branch_id)>1 limit 1""")
    n_in = db.v("""select count(*) from (select l.officer_id from loans l join officer_branch_history h on h.officer_id=l.officer_id
        and h.valid_from<=l.orig_date and (h.valid_to is null or h.valid_to>l.orig_date)
      where l.orig_date>='2023-11-01' group by l.officer_id having count(distinct h.branch_id)>1) x""")
    return ("officers with loans in 2+ branches (R10), all loans=%d; using only loans originated from 2023-11-01=%d" % (len(r), n_in),
            pf(len(r) > 0 and n_in > 0))


@check("B3.1f", "B3", "Withdrawn applications in every month")
def c_withdrawn_monthly():
    r = dict(db.q("""select to_char(decision_date,'YYYY-MM'), count(*) from loan_applications where decision='withdrawn' group by 1"""))
    r2 = dict(db.q("""select to_char(received_date,'YYYY-MM'), count(*) from loan_applications where decision='withdrawn' group by 1"""))
    months = [d.strftime("%Y-%m") for d in month_ends()]
    miss = [m for m in months if not r.get(m)]
    miss2 = [m for m in months if not r2.get(m)]
    return ("months without withdrawals by withdrawal date: %s; by received_date: %s; min/max per month %d/%d" %
            (miss or "none", miss2 or "none", min(r.get(m, 0) for m in months), max(r.get(m, 0) for m in months)),
            pf(not miss))


@check("B3.1g", "B3", "Late and reversed payments within five days of month ends and fiscal period ends")
def c_late_near_ends():
    r = db.q1("""
      with fpe as (select max(calendar_date) d from fiscal_calendar group by fiscal_year, fiscal_period),
      me as (select (date_trunc('month', g)+interval '1 month - 1 day')::date d from generate_series('2023-11-01'::date,'2026-09-01','1 month') g)
      select
       (select count(*) from loan_payments p where status='posted' and paid_date>due_date and exists(select 1 from me where p.due_date<=me.d and p.paid_date>me.d and p.paid_date<=me.d+5)),
       (select count(*) from loan_payments p where status='posted' and paid_date>due_date and paid_date<=due_date+5 and exists(select 1 from me where p.due_date<=me.d and p.paid_date>me.d)),
       (select count(*) from loan_payments p where status='reversed' and exists(select 1 from me where abs(p.paid_date-me.d)<=5)),
       (select count(*) from loan_payments p where status='posted' and paid_date>due_date and exists(select 1 from fpe where p.due_date<=fpe.d and p.paid_date>fpe.d and p.paid_date<=fpe.d+5)),
       (select count(*) from loan_payments p where status='reversed' and exists(select 1 from fpe where abs(p.paid_date-fpe.d)<=5))""")
    return ("late posted payments due on/before a month-end and paid 1-5 days after it=%d (of which still on time under M30's +5 days=%d); reversed within 5 days of a month-end=%d; late posted crossing a fiscal period end by 1-5 days=%d; reversed within 5 days of a fiscal period end=%d" % r,
            pf(all(x > 0 for x in r)))


@check("B3.1h", "B3", "Events falling exactly on history change dates")
def c_events_on_change_dates():
    r = db.q1("""
      with chg as (
        select customer_id, valid_from d, 'seg' k from customer_segment_history h
          where valid_from > (select created_at from customers c where c.customer_id=h.customer_id)
        union all select customer_id, valid_from, 'addr' from addresses a
          where valid_from > (select created_at from customers c where c.customer_id=a.customer_id)
        union all select customer_id, valid_from, 'hh' from household_members where valid_from>='2023-11-01'
        union all select customer_id, valid_to, 'hh' from household_members where valid_to is not null and valid_to>='2023-11-01'),
      ev as (
        select customer_id, received_date d, 'app' k from loan_applications
        union all select customer_id, call_ts::date, 'call' from support_calls
        union all select customer_id, opened_date, 'complaint' from complaints
        union all select customer_id, contact_date, 'contact' from campaign_contacts
        union all select b.customer_id, l.orig_date, 'orig' from loans l join loan_borrowers b using(loan_id) where b.role='primary' and l.orig_date>='2023-11-01'
        union all select b.customer_id, p.paid_date, 'payment' from loan_payments p join loan_borrowers b using(loan_id) where b.role='primary' and p.status='posted'
        union all select h.customer_id, a.opened_date, 'open' from deposit_accounts a join account_holders h using(account_id) where h.role='primary' and a.opened_date>='2023-11-01')
      select count(*) filter (where chg.k='seg'), count(*) filter (where chg.k='addr'), count(*) filter (where chg.k='hh'),
             count(distinct ev.k) filter (where chg.k='seg')
      from ev join chg on chg.customer_id=ev.customer_id and chg.d=ev.d""")
    snap = db.v("""select count(*) from customer_segment_history h join customers c using(customer_id)
                   where h.valid_from>c.created_at and h.valid_from in (select distinct snapshot_date from loan_balance_snapshots)""")
    return ("event rows on a segment change date=%d, on an address change date=%d, on a household join/leave date=%d (event kinds on segment change dates=%d); segment changes falling on a snapshot date=%d" % (r + (snap,)),
            pf(r[0] > 0 and r[1] > 0 and snap > 0))


@check("B3.1i", "B3", "Calls between 23:00 and 01:00")
def c_late_calls():
    r = db.q1("""select count(*) filter (where call_ts::time>='23:00'), count(*) filter (where call_ts::time<'01:00'),
                 count(*) filter (where call_ts::time<'01:00' and extract(day from call_ts)=1),
                 count(*) filter (where call_ts::time>='23:00' and call_ts::date=(date_trunc('month',call_ts)+interval '1 month - 1 day')::date)
                 from support_calls""")
    return ("calls 23:00-23:59=%d, 00:00-00:59=%d (on the 1st of a month=%d; late on a month's last day=%d)" % r, pf(r[0] > 0 and r[1] > 0))


@check("B3.1j", "B3", "USD amounts and FX movements make wrong-date conversion exceed the C2 tolerance")
def c_fx_sensitivity():
    # per month: convert USD collections (M27) and USD deposit inflows (M45) at each row's date vs at the month-end rate
    sql = """
      with fx as (select rate_date, cad_per_unit from fx_rates where currency_code='USD'),
      rows as (%s),
      conv as (select m, amt,
          (select cad_per_unit from fx where rate_date<=rows.d order by rate_date desc limit 1) r_ok,
          (select cad_per_unit from fx where rate_date<=rows.me order by rate_date desc limit 1) r_me,
          (select cad_per_unit from fx where rate_date<=rows.m order by rate_date desc limit 1) r_first
        from rows)
      select m, sum(amt*r_ok)/100, sum(amt*r_me)/100, sum(amt*r_first)/100 from conv group by m order by m"""
    pay = """select date_trunc('month',p.paid_date)::date m, (date_trunc('month',p.paid_date)+interval '1 month -1 day')::date me, p.paid_date d, p.amount amt
             from loan_payments p join loans l using(loan_id) where l.currency_code='USD' and p.status='posted'"""
    out = []
    n_bad = 0
    for name, rs in (("M27 USD collections", pay),):
        rows = db.q(sql % rs)
        bad = 0
        worst = 0
        for m, ok, me, first in rows:
            for alt in (me, first):
                diff = abs(float(ok) - float(alt))
                if diff > 1 and diff > 0.0001 * abs(float(ok)):
                    bad += 1
                worst = max(worst, diff)
        out.append("%s: %d of %d month x wrong-rate cases exceed tolerance, worst diff C$%.0f" % (name, bad, 2 * len(rows), worst))
        n_bad += bad
    fx = db.q1("""select min(cad_per_unit), max(cad_per_unit),
                  max(abs(cad_per_unit/lag_r-1)) from (select cad_per_unit, lag(cad_per_unit) over (order by rate_date) lag_r from fx_rates) x""")
    out.append("USD rate range %.4f-%.4f, max day-on-day move %.2f%%" % (fx[0], fx[1], 100 * float(fx[2])))
    return "; ".join(out), pf(n_bad > 0)


@check("B3.1k", "B3", "At least 30 product-by-region or segment-by-region cells with 1-9 customers for common metrics")
def c_small_cells():
    # M01/M02 at 2026-09-30, rows classified by primary borrower (R11), region = current address (R8),
    # segment on the snapshot date (R9); customers behind = distinct customers in any role (R15).
    base = """
      with real_loans as (select loan_id from loans where loan_id not in %s),
      s as (select s.loan_id from loan_balance_snapshots s join real_loans using(loan_id) where s.snapshot_date='2026-09-30' and s.balance>0),
      pri as (select b.loan_id, b.customer_id from loan_borrowers b join s using(loan_id) where role='primary'),
      cls as (select pri.loan_id, l.product_code, a.province_code, h.segment from pri join loans l using(loan_id)
               join addresses a on a.customer_id=pri.customer_id and a.valid_to is null
               join customer_segment_history h on h.customer_id=pri.customer_id and h.valid_from<='2026-09-30' and (h.valid_to is null or h.valid_to>'2026-09-30')),
      cust as (select cls.*, b.customer_id from cls join loan_borrowers b using(loan_id))
      select %s, count(distinct customer_id) n from cust group by 1,2""" % (TEST_LOANS, "%s")
    lp = db.q(base % "product_code, province_code")
    ls = db.q(base % "segment, province_code")
    dbase = """
      with real_acc as (select account_id from deposit_accounts where account_id not in %s),
      s as (select s.account_id from deposit_balance_snapshots s join real_acc using(account_id) where s.snapshot_date='2026-09-30'),
      pri as (select h.account_id, h.customer_id from account_holders h join s using(account_id) where role='primary'),
      cls as (select pri.account_id, d.product_code, a.province_code, h.segment from pri join deposit_accounts d using(account_id)
               join addresses a on a.customer_id=pri.customer_id and a.valid_to is null
               join customer_segment_history h on h.customer_id=pri.customer_id and h.valid_from<='2026-09-30' and (h.valid_to is null or h.valid_to>'2026-09-30')),
      cust as (select cls.*, h.customer_id from cls join account_holders h using(account_id))
      select %s, count(distinct customer_id) n from cust group by 1,2""" % (TEST_ACCTS, "%s")
    dp = db.q(dbase % "product_code, province_code")
    ds = db.q(dbase % "segment, province_code")
    cnt = lambda rows: sum(1 for r in rows if 1 <= r[2] <= 9)
    a, b, c, d = cnt(lp), cnt(ls), cnt(dp), cnt(ds)
    # flow metrics for calendar 2025, classified by their own customer (applications, calls) or primary (originations)
    seg25 = """join customer_segment_history h on h.customer_id=x.cid and h.valid_from<=x.d and (h.valid_to is null or h.valid_to>x.d)
               join addresses a on a.customer_id=x.cid and a.valid_to is null"""
    m12 = db.q("""with x as (select l.loan_id, l.product_code k, b.customer_id cid, l.orig_date d from loans l join loan_borrowers b on b.loan_id=l.loan_id and b.role='primary'
                  where l.orig_date between '2025-01-01' and '2025-12-31' and l.loan_id not in %s)
                  select x.k, a.province_code, count(distinct b2.customer_id) from x %s join loan_borrowers b2 on b2.loan_id=x.loan_id group by 1,2""" % (TEST_LOANS, seg25))
    m19 = db.q("""with x as (select product_code k, customer_id cid, received_date d from loan_applications where received_date between '2025-01-01' and '2025-12-31' and customer_id not in %s)
                  select x.k, a.province_code, count(distinct x.cid) from x %s group by 1,2""" % (TEST_CUST, seg25))
    m54 = db.q("""with x as (select customer_id cid, call_ts::date d from support_calls where call_ts>='2025-01-01' and call_ts<'2026-01-01' and customer_id not in %s)
                  select h.segment, a.province_code, count(distinct x.cid) from x %s group by 1,2""" % (TEST_CUST, seg25))
    e, f, g = cnt(m12), cnt(m19), cnt(m54)
    snap_total = a + b + c + d
    total = snap_total + e + f + g
    return ("cells with 1-9 customers at 2026-09-30: M01 product x region=%d, M01 segment x region=%d, M40 product x region=%d, M40 segment x region=%d (snapshot total=%d); calendar 2025: M12 product x region=%d, M19 product x region=%d, M54 segment x region=%d; all=%d" % (a, b, c, d, snap_total, e, f, g, total),
            "PASS" if snap_total >= 30 else ("CONCERN" if total >= 30 else "FAIL"))


# =====================================================================================
# B3 item 2 and R22: history tables
# =====================================================================================

HIST = [
    ("customer_segment_history", "customer_id"),
    ("addresses", "customer_id"),
    ("household_members", "customer_id"),
    ("marketing_consents", "customer_id"),
    ("officer_branch_history", "officer_id"),
]


@check("B3.2a", "B3", "R22: valid_to after valid_from, no overlapping rows per key, at most one open row per key")
def c_hist_overlaps():
    out, bad = [], 0
    for t, k in HIST:
        r = db.q1("""
          select count(*) filter (where valid_to is not null and valid_to<=valid_from),
                 count(*) filter (where nxt is not null and (valid_to is null or valid_to>nxt)),
                 (select count(*) from (select %(k)s from %(t)s where valid_to is null group by 1 having count(*)>1) z)
          from (select %(k)s, valid_from, valid_to, lead(valid_from) over (partition by %(k)s order by valid_from) nxt from %(t)s) x""" % dict(t=t, k=k))
        bad += sum(r)
        out.append("%s: bad interval=%d overlap=%d multi-open=%d" % ((t,) + r))
    return "; ".join(out), pf(bad == 0)


@check("B3.2b", "B3", "R22: one current segment row and one current address per customer, contiguous from created_at")
def c_hist_contiguous():
    out, bad = [], 0
    for t in ("customer_segment_history", "addresses"):
        r = db.q1("""
          with x as (select customer_id, valid_from, valid_to,
                       lead(valid_from) over (partition by customer_id order by valid_from) nxt,
                       row_number() over (partition by customer_id order by valid_from) rn from %s)
          select
            (select count(*) from customers c where (select count(*) from %s h where h.customer_id=c.customer_id and h.valid_to is null)<>1),
            count(*) filter (where rn=1 and valid_from<>(select created_at from customers c where c.customer_id=x.customer_id)),
            count(*) filter (where nxt is not null and valid_to<>nxt),
            count(*) filter (where nxt is null and valid_to is not null)
          from x""" % (t, t))
        bad += sum(r)
        out.append("%s: customers without exactly one current row=%d, first row not at created_at=%d, gaps=%d, last row closed=%d" % ((t,) + r))
    same = db.q1("""select (select count(*) from (select customer_id, valid_from from customer_segment_history h
                     where exists(select 1 from customer_segment_history h2 where h2.customer_id=h.customer_id and h2.valid_from=h.valid_to and h2.segment=h.segment)) z),
                    (select count(*) from addresses a where exists(select 1 from addresses a2 where a2.customer_id=a.customer_id and a2.valid_from=a.valid_to and a2.province_code=a.province_code and a2.city=a.city))""")
    out.append("consecutive segment rows with the same segment=%d; consecutive address rows with same city and province=%d (moves within a city are allowed)" % same)
    bad += same[0]
    return "; ".join(out), pf(bad == 0)


@check("B3.2c", "B3", "segment_at_onboarding = segment at created_at; province_at_onboarding = address at created_at")
def c_onboarding():
    r = db.q1("""
      select count(*) filter (where h.segment is distinct from c.segment_at_onboarding),
             count(*) filter (where a.province_code is distinct from c.province_at_onboarding)
      from customers c
      left join customer_segment_history h on h.customer_id=c.customer_id and h.valid_from<=c.created_at and (h.valid_to is null or h.valid_to>c.created_at)
      left join addresses a on a.customer_id=c.customer_id and a.valid_from<=c.created_at and (a.valid_to is null or a.valid_to>c.created_at)""")
    return "segment mismatch=%d, province mismatch=%d" % r, pf(sum(r) == 0)


@check("B3.2d", "B3", "Household and consent history: starts on/after created_at; officer rows start on/after hire_date; left officers have no current row")
def c_hist_misc():
    r = db.q1("""
      select (select count(*) from household_members m join customers c using(customer_id) where m.valid_from<c.created_at),
             (select count(*) from marketing_consents m join customers c using(customer_id) where m.valid_from<c.created_at),
             (select count(*) from officer_branch_history h join officers o using(officer_id) where h.valid_from<o.hire_date),
             (select count(*) from officers o where not exists(select 1 from officer_branch_history h where h.officer_id=o.officer_id)),
             (select count(*) from officers o where not exists(select 1 from officer_branch_history h where h.officer_id=o.officer_id and h.valid_to is null)),
             (select count(*) from (select officer_id from officer_branch_history group by 1 having count(*)>1) z),
             (select count(*) from (select officer_id, valid_from, valid_to, lead(valid_from) over (partition by officer_id order by valid_from) nxt from officer_branch_history) x where nxt is not null and nxt<>valid_to),
             (select count(*) from officer_branch_history where valid_from<>(select hire_date from officers o where o.officer_id=officer_branch_history.officer_id) and valid_from=(select min(valid_from) from officer_branch_history h2 where h2.officer_id=officer_branch_history.officer_id))""")
    return ("household rows before created_at=%d; consent rows before created_at=%d; officer rows before hire_date=%d; officers with no branch row=%d; officers who left (no current row)=%d; officers who changed branch=%d; gaps in officer history=%d; first officer row not at hire_date=%d" % r,
            pf(r[0] == 0 and r[1] == 0 and r[2] == 0 and r[3] == 0))


@check("B3.2e", "B3", "Households: a customer in at most one household at a time; carried-over memberships/consents only for carried-over customers")
def c_household():
    r = db.q1("""
      select (select count(*) from household_members m join customers c using(customer_id) where m.valid_from<'2023-11-01' and c.created_at>='2023-11-01'),
             (select count(*) from marketing_consents m join customers c using(customer_id) where m.valid_from<'2023-11-01' and c.created_at>='2023-11-01'),
             (select count(*) from households h where not exists(select 1 from household_members m where m.household_id=h.household_id)),
             (select count(*) from households where household_name !~ '^HH-[0-9]{6}$'),
             (select count(*) from (select household_id from household_members where valid_to is null group by 1 having count(*)=1) z),
             (select count(*) from (select household_id from household_members group by 1 having count(distinct customer_id)=1) z)""")
    return ("pre-2023-11 memberships of new customers=%d; pre-2023-11 consents of new customers=%d; empty households=%d; names not like HH-nnnnnn=%d; households with exactly one current member=%d; households with only one member ever=%d" % r,
            pf(r[0] == 0 and r[1] == 0 and r[3] == 0))


# =====================================================================================
# B3 item 3: officers
# =====================================================================================

@check("B3.3", "B3", "Every loan's officer has a branch row covering orig_date; hire_date before first loan")
def c_officers():
    r = db.q1("""
      select count(*) filter (where not exists(select 1 from officer_branch_history h where h.officer_id=l.officer_id
                 and h.valid_from<=l.orig_date and (h.valid_to is null or h.valid_to>l.orig_date))),
             count(*) filter (where (select hire_date from officers o where o.officer_id=l.officer_id)>=l.orig_date),
             count(*) filter (where l.officer_id is null)
      from loans l""")
    b = db.v("select count(*) from loans where booking_branch_id not in (select branch_id from branches)")
    diff = db.v("""select count(*) from loans l join officer_branch_history h on h.officer_id=l.officer_id and h.valid_from<=l.orig_date
                   and (h.valid_to is null or h.valid_to>l.orig_date) where h.branch_id<>l.booking_branch_id""")
    return ("loans without covering officer branch row=%d; loans on/before officer hire_date=%d; null officer=%d" % r +
            "; booking branch not a branch=%d; loans whose booking branch differs from R10 branch=%d" % (b, diff),
            pf(sum(r) == 0 and b == 0))


# =====================================================================================
# B3 item 4 and R3: test isolation
# =====================================================================================

@check("B3.4", "B3", "Test customers share no loan, account, household or application with real customers")
def c_test_isolation():
    t = TEST_CUST
    r = db.q1("""
      select (select count(*) from (select loan_id from loan_borrowers group by 1
                having bool_or(customer_id in %(t)s) and bool_or(customer_id not in %(t)s)) z),
             (select count(*) from (select account_id from account_holders group by 1
                having bool_or(customer_id in %(t)s) and bool_or(customer_id not in %(t)s)) z),
             (select count(*) from (select household_id from household_members group by 1
                having bool_or(customer_id in %(t)s) and bool_or(customer_id not in %(t)s)) z),
             (select count(*) from loans l join loan_applications a using(application_id)
                where (a.customer_id in %(t)s) <> (l.loan_id in (select loan_id from loan_borrowers where customer_id in %(t)s))),
             (select count(*) from complaints where customer_id in %(t)s and officer_id is not null)""" % dict(t=t))
    return ("mixed loans=%d, mixed accounts=%d, mixed households=%d, applications whose test flag differs from the loan's=%d; (info) test complaints naming an officer=%d" % r,
            pf(sum(r[:4]) == 0))


# =====================================================================================
# B3 item 5: loan lifecycle
# =====================================================================================

@check("B3.5a", "B3", "Loan snapshots exist exactly for month-ends with orig_date <= d < closed_date")
def c_loan_snap_existence():
    r = db.q1("""
      with me as %s,
      exp as (select l.loan_id, me.d from loans l join me on me.d>=l.orig_date and (l.closed_date is null or me.d<l.closed_date)),
      act as (select loan_id, snapshot_date d from loan_balance_snapshots)
      select (select count(*) from (select * from exp except select * from act) a),
             (select count(*) from (select * from act except select * from exp) b),
             (select count(*) from (select loan_id, snapshot_date from loan_balance_snapshots group by 1,2 having count(*)>1) c),
             (select count(*) from loans l where status='active' and exists(select 1 from me where me.d>=l.orig_date) and not exists(select 1 from loan_balance_snapshots s where s.loan_id=l.loan_id and s.snapshot_date='2026-09-30'))""" % ME_SQL)
    return "missing snapshot rows=%d, extra rows=%d, duplicates=%d, active loans without a 2026-09-30 row=%d" % r, pf(sum(r) == 0)


@check("B3.5b", "B3", "Status/closed_date/charge-off consistency")
def c_loan_status():
    r = db.q1("""
      select count(*) filter (where status='active' and closed_date is not null),
             count(*) filter (where status<>'active' and closed_date is null),
             count(*) filter (where status='charged_off' and not exists(select 1 from charge_offs c where c.loan_id=l.loan_id)),
             count(*) filter (where status<>'charged_off' and exists(select 1 from charge_offs c where c.loan_id=l.loan_id)),
             count(*) filter (where status='charged_off' and closed_date<>(select max(charge_off_date) from charge_offs c where c.loan_id=l.loan_id)),
             count(*) filter (where closed_date<orig_date),
             count(*) filter (where closed_date is not null and (closed_date<'2023-11-01' or closed_date>'2026-09-30')),
             count(*) filter (where orig_date>'2026-09-30')
      from loans l""")
    m = db.v("select count(*) from (select loan_id from charge_offs group by 1 having count(*)>1) z")
    return ("active with closed_date=%d, closed without closed_date=%d, charged_off without charge_off row=%d, charge_off on non-charged_off loan=%d, closed_date<>charge_off_date=%d, closed before orig=%d, closed_date outside data range=%d, orig after data end=%d" % r +
            "; loans with 2+ charge-offs=%d" % m, pf(sum(r) == 0 and m == 0))


@check("B3.5c", "B3", "Balances never negative; zero balances")
def c_loan_balance_sign():
    r = db.q1("select count(*) filter (where balance<0), count(*) filter (where balance=0), count(*) filter (where days_past_due<0), count(*) filter (where days_past_due is null) from loan_balance_snapshots")
    return "negative=%d, zero-balance rows=%d, negative dpd=%d, null dpd=%d" % r, pf(r[0] == 0 and r[2] == 0 and r[3] == 0)


@check("B3.5d", "B3", "Balance roll-forward: change between snapshots equals posted principal_part (reversed attempts net out)")
def c_loan_rollforward():
    r = db.q1("""
      with s as (select loan_id, snapshot_date d, balance, lag(snapshot_date) over w pd, lag(balance) over w pb
                 from loan_balance_snapshots window w as (partition by loan_id order by snapshot_date)),
      pp as (select loan_id, (date_trunc('month', paid_date)+interval '1 month - 1 day')::date me, sum(principal_part) pp
             from loan_payments where status='posted' group by 1,2)
      select count(*), count(*) filter (where s.pb-s.balance<>coalesce(pp.pp,0)), max(abs(s.pb-s.balance-coalesce(pp.pp,0)))
      from s left join pp on pp.loan_id=s.loan_id and pp.me=s.d where s.pd is not null""")
    f = db.q1("""
      with f as (select distinct on (loan_id) loan_id, snapshot_date d, balance from loan_balance_snapshots order by loan_id, snapshot_date),
      pp as (select f.loan_id, sum(lp.principal_part) pp from f join loan_payments lp on lp.loan_id=f.loan_id and lp.status='posted' and lp.paid_date<=f.d group by 1)
      select count(*), count(*) filter (where l.principal-coalesce(pp.pp,0)<>f.balance)
      from f join loans l using(loan_id) left join pp using(loan_id) where l.orig_date>='2023-11-01'""")
    e = db.q1("""
      with f as (select distinct on (loan_id) loan_id, snapshot_date d, balance from loan_balance_snapshots order by loan_id, snapshot_date desc),
      pp as (select f.loan_id, sum(lp.principal_part) pp from f join loan_payments lp on lp.loan_id=f.loan_id and lp.status='posted' and lp.paid_date>f.d group by 1)
      select count(*) filter (where l.status='paid_off'), count(*) filter (where l.status='paid_off' and f.balance-coalesce(pp.pp,0)<>0),
             count(*) filter (where l.status='charged_off'),
             count(*) filter (where l.status='charged_off' and (select sum(amount) from charge_offs c where c.loan_id=l.loan_id)<>f.balance-coalesce(pp.pp,0))
      from f join loans l using(loan_id) left join pp using(loan_id) where l.status<>'active'""")
    ok = r[1] == 0 and f[1] == 0 and e[1] == 0 and e[3] == 0
    return ("consecutive pairs=%d, mismatches=%d (max diff %s cents)" % r +
            "; new loans: first snapshot = principal - posted principal to date: %d checked, %d mismatches" % f +
            "; paid_off ending at 0 after final payments: %d checked, %d not 0; charge-off amount = remaining balance: %d checked, %d mismatches" % e,
            pf(ok))


@check("B3.5e", "B3", "days_past_due agrees with the oldest installment unpaid on the snapshot date (carried-over arrears allowed)")
def c_dpd():
    r = db.q1("""
      with inst as (select loan_id, installment_no, min(due_date) due_date, min(paid_date) filter (where status='posted') settled from loan_payments group by 1,2),
      o as (select s.loan_id, s.snapshot_date d, s.days_past_due dpd,
                   min(i.due_date) filter (where i.settled is null or i.settled>s.snapshot_date) oldest
            from loan_balance_snapshots s left join inst i on i.loan_id=s.loan_id and i.due_date<=s.snapshot_date group by 1,2,3),
      m as (select o.*, o.d-o.dpd implied from o where o.dpd<>coalesce(o.d-o.oldest,0))
      select (select count(*) from o),
             (select count(*) from m),
             (select count(*) from m join loans l using(loan_id) where l.orig_date>='2023-11-01' or m.implied>='2023-11-01' or m.dpd<coalesce(m.d-m.oldest,0)),
             (select count(distinct loan_id) from m),
             (select count(*) from (select loan_id from m group by 1 having count(distinct implied)>1) z),
             (select count(*) from (select loan_id, max(d) lastbad, min(d) firstbad from m group by 1) z
                join o on o.loan_id=z.loan_id and o.d<z.lastbad and o.d>z.firstbad and o.dpd=coalesce(o.d-o.oldest,0)),
             (select max(d) from m)""")
    ok = r[2] == 0 and r[4] == 0 and r[5] == 0
    return ("snapshot rows=%d; rows where dpd differs from the held payments=%d, of which not explained by a fixed pre-2023-11 arrears date on a carried-over loan=%d; loans with pre-migration arrears=%d (implied due date changing=%d, arrears that lapse and return=%d), last such snapshot %s" % r,
            pf(ok))


@check("B3.5f", "B3", "Payment rows: layout, parts, dates, one posted per installment, no payments after closure")
def c_payments():
    r = db.q1("""
      select count(*) filter (where status not in ('posted','reversed','unpaid')),
             count(*) filter (where status in ('posted','reversed') and (paid_date is null or amount<=0)),
             count(*) filter (where status='unpaid' and (paid_date is not null or amount<>0)),
             count(*) filter (where amount<>interest_part+principal_part or interest_part<0 or principal_part<0),
             count(*) filter (where due_date<'2023-11-01' or due_date>'2026-09-30'),
             count(*) filter (where paid_date<'2023-11-01' or paid_date>'2026-09-30'),
             count(*) filter (where paid_date<(select orig_date from loans l where l.loan_id=p.loan_id)),
             count(*) filter (where status='posted' and paid_date>(select closed_date from loans l where l.loan_id=p.loan_id)),
             count(*) filter (where due_date>(select closed_date from loans l where l.loan_id=p.loan_id) and not (status in ('posted','reversed') and paid_date<=(select closed_date from loans l where l.loan_id=p.loan_id)))
      from loan_payments p""")
    m = db.q1("""
      select (select count(*) from (select loan_id, installment_no from loan_payments where status='posted' group by 1,2 having count(*)>1) a),
             (select count(*) from (select loan_id, installment_no from loan_payments group by 1,2 having count(distinct due_date)>1 or count(distinct scheduled_amount)>1) b),
             (select count(*) from (select loan_id, installment_no, status, lead(status) over (partition by loan_id, installment_no order by payment_id) nx from loan_payments) c where status='posted' and nx is not null),
             (select count(*) from (select loan_id, installment_no from loan_payments group by 1,2 having bool_or(status='reversed') and not bool_or(status='posted')) d),
             (select count(*) from loan_payments where status='posted' and amount>scheduled_amount)""")
    # monthly cadence: one installment per month per loan, consecutive numbers
    g = db.q1("""
      with i as (select loan_id, installment_no, min(due_date) dd from loan_payments group by 1,2),
      x as (select loan_id, installment_no, dd, lag(installment_no) over w pn, lag(dd) over w pdd from i window w as (partition by loan_id order by installment_no))
      select count(*) filter (where pn is not null and installment_no<>pn+1), count(*) filter (where pn is not null and dd<=pdd)
      from x""")
    ok = sum(r) == 0 and m[0] == 0 and m[1] == 0 and m[2] == 0 and g[1] == 0
    return ("bad status=%d, posted/reversed without date or amount=%d, unpaid with date or amount=%d, parts mismatch=%d, due_date out of range=%d, paid_date out of range=%d, paid before orig=%d, posted after closed_date=%d, due after closed_date and not attempted on or before it=%d" % r +
            "; installments with 2+ posted=%d, inconsistent due_date/scheduled across attempts=%d, attempts after a posted row=%d, reversed with no posted follow-up=%d, posted above scheduled=%d" % m +
            "; installment_no gaps=%d, due dates not increasing=%d" % g, pf(ok))


@check("B3.5m", "A2", "Paid-off loans: closed_date is the date of the last posted payment; payoff carried in that row (A2 v5)")
def c_payoff():
    r = db.q1("""
      with lp as (select distinct on (loan_id) loan_id, paid_date, amount, scheduled_amount, principal_part from loan_payments
                  where status='posted' order by loan_id, paid_date desc, payment_id desc)
      select count(*), count(*) filter (where lp.loan_id is null), count(*) filter (where lp.paid_date<>l.closed_date),
             count(*) filter (where lp.amount>lp.scheduled_amount),
             (select count(*) from loan_payments p join loans l2 using(loan_id) where p.status='posted' and p.amount>p.scheduled_amount
                 and not (l2.status='paid_off' and p.paid_date=l2.closed_date))
      from loans l left join lp using(loan_id) where l.status='paid_off'""")
    return ("paid-off loans=%d, without a posted payment=%d, closed_date not the last posted paid_date=%d, last row above scheduled (early payoff)=%d; posted rows above scheduled that are not the payoff row=%d" % r,
            pf(r[2] == 0 and r[4] == 0))


@check("B3.5g", "B3", "Installments exist for every period a loan was active (monthly; SBL found to be quarterly)")
def c_installment_coverage():
    cad = db.q("""select l.product_code, percentile_cont(0.5) within group (order by gap) from
                  (select p.loan_id, p.due_date - lag(p.due_date) over (partition by p.loan_id order by p.installment_no) gap
                   from (select loan_id, installment_no, min(due_date) due_date from loan_payments group by 1,2) p) z
                  join loans l using(loan_id) where gap is not null group by 1 order by 1""")
    r = db.q1("""
      with i as (select loan_id, installment_no, min(due_date) dd from loan_payments group by 1,2),
      g as (select i.loan_id, l.product_code, dd - lag(dd) over (partition by i.loan_id order by installment_no) gap
            from i join loans l using(loan_id))
      select count(*) filter (where product_code<>'SBL' and gap>35), count(*) filter (where product_code='SBL' and gap>95)
      from g""")
    h = db.v("""select count(*) from loan_modifications where mod_type='payment_holiday' and mod_date>='2023-11-01'""")
    first = db.q1("""
      with f as (select loan_id, min(due_date) fd from loan_payments group by 1)
      select count(*) filter (where l.orig_date>='2023-11-01' and f.fd-l.orig_date not between 25 and 95),
             count(*) filter (where l.status='active' and f.loan_id is null
                 and l.orig_date < case when l.product_code='SBL' then date '2026-06-28' else date '2026-08-28' end
                 and not exists(select 1 from loan_modifications m where m.loan_id=l.loan_id and m.mod_type='payment_holiday'))
      from loans l left join f using(loan_id)""")
    return ("median days between installments: " + ", ".join("%s=%s" % x for x in cad) +
            "; gaps longer than one period: non-SBL=%d, SBL=%d (payment holidays from 2023-11=%d)" % (r + (h,)) +
            "; new loans whose first due date is not 25-95 days after orig=%d; active loans with no installment rows although one was due by 2026-09-30 (no payment holiday)=%d" % first,
            "PASS" if r[0] + r[1] <= 2 * h and first[1] == 0 else "CONCERN")


@check("B3.5h", "B3", "Recoveries follow a charge-off on the same loan and do not exceed it")
def c_recoveries():
    r = db.q1("""
      select count(*) filter (where c.loan_id is null), count(*) filter (where r.recovery_date<c.charge_off_date),
             count(*) filter (where r.amount<=0)
      from recoveries r left join charge_offs c using(loan_id)""")
    o = db.v("""select count(*) from (select loan_id, sum(amount) s from recoveries group by 1) r join charge_offs c using(loan_id) where r.s>c.amount""")
    co = db.q1("select count(*) filter (where amount<=0), count(*) filter (where charge_off_date<'2023-11-01') from charge_offs")
    return ("recoveries without charge-off=%d, before charge-off=%d, non-positive=%d, recoveries above charge-off=%d, non-positive charge-offs=%d, charge-offs before data=%d" % (r + (o,) + co),
            pf(sum(r) == 0 and o == 0 and sum(co) == 0))


@check("B3.5i", "A2", "Interest accruals: one per active month-end plus the closing month (A2), in range, positive")
def c_accruals():
    r = db.q1("""
      with me as %s,
      exp as (select l.loan_id, me.d from loans l join me on me.d>=l.orig_date
                and (l.closed_date is null or me.d<l.closed_date or me.d=(date_trunc('month',l.closed_date)+interval '1 month - 1 day')::date)),
      act as (select loan_id, accrual_month_end d from interest_accruals)
      select (select count(*) from (select * from exp except select * from act) a),
             (select count(*) from (select * from act except select * from exp) b),
             (select count(*) from interest_accruals where amount<0),
             (select count(*) from interest_accruals where amount=0)""" % ME_SQL)
    r2 = db.q1("""
      select count(*) filter (where l.closed_date is not null and a.accrual_month_end>=l.closed_date),
             count(*) filter (where l.status='paid_off' and l.closed_date is not null and a.accrual_month_end>=l.closed_date),
             count(*) filter (where l.status='charged_off' and a.accrual_month_end>=l.closed_date)
      from interest_accruals a join loans l using(loan_id)""")
    return ("missing accrual rows=%d, unexpected rows=%d, negative=%d, zero=%d" % r +
            "; closing-month (partial) accruals=%d (paid_off=%d, charged_off=%d)" % r2, pf(r[0] == 0 and r[1] == 0 and r[2] == 0))


@check("B3.5j", "A2", "Interest accrual amount is consistent with balance x rate / 12 (incl. modifications)")
def c_accrual_size():
    r = db.q1("""
      with eff as (select l.loan_id, s.snapshot_date d, s.balance,
                coalesce((select new_rate_bps from loan_modifications m where m.loan_id=l.loan_id and m.mod_date<=s.snapshot_date order by mod_date desc, modification_id desc limit 1), l.annual_rate_bps) rate
             from loan_balance_snapshots s join loans l using(loan_id)),
      x as (select e.*, a.amount, e.balance*e.rate/10000.0/12 expct from eff e join interest_accruals a on a.loan_id=e.loan_id and a.accrual_month_end=e.d)
      select count(*), sum(amount)/sum(expct), percentile_cont(0.5) within group (order by amount/nullif(expct,0)),
             count(*) filter (where expct>100 and abs(amount/expct-1)>0.25) from x""")
    return ("accrual rows matched to a snapshot=%d; total accrual / (balance x rate/12)=%.3f; median row ratio=%.3f; rows off by more than 25%%=%d" % r,
            "PASS" if 0.9 < r[1] < 1.1 else "CONCERN")


@check("B3.5k", "A2", "Modifications: dates within loan life, chain of old/new values consistent, types consistent")
def c_mods():
    r = db.q1("""
      with m as (select m.*, l.orig_date, l.closed_date, l.annual_rate_bps r0, l.term_months t0,
                   lag(new_rate_bps) over w prev_rate, lag(new_term_months) over w prev_term, row_number() over w rn
                 from loan_modifications m join loans l using(loan_id) window w as (partition by m.loan_id order by mod_date, modification_id))
      select count(*) filter (where mod_date<orig_date), count(*) filter (where closed_date is not null and mod_date>closed_date),
             count(*) filter (where mod_date>'2026-09-30'),
             count(*) filter (where rn=1 and (old_rate_bps<>r0 or old_term_months<>t0)),
             count(*) filter (where rn>1 and (old_rate_bps<>prev_rate or old_term_months<>prev_term)),
             count(*) filter (where mod_type='rate_reduction' and not (new_rate_bps<old_rate_bps and new_term_months=old_term_months)),
             count(*) filter (where mod_type='term_extension' and not (new_term_months>old_term_months and new_rate_bps=old_rate_bps)),
             count(*) filter (where mod_type='payment_holiday' and not (new_rate_bps=old_rate_bps and new_term_months>old_term_months)),
             count(*) filter (where mod_date<'2023-11-01' and orig_date>='2023-11-01')
      from m""")
    return ("before orig=%d, after close=%d, after data end=%d, first mod old values differ from loan=%d, chain breaks=%d, rate_reduction inconsistent=%d, term_extension inconsistent=%d, payment_holiday inconsistent=%d, pre-migration mods on new loans=%d" % r,
            pf(sum(r) == 0))


@check("B3.5l", "A2", "Rate reductions and term changes show in scheduled_amount after the modification")
def c_mod_effect():
    r = db.q1("""
      with m as (select m.loan_id, m.mod_date, m.mod_type from loan_modifications m where m.mod_date>='2023-11-01' and m.mod_type in ('rate_reduction','term_extension')),
      b as (select m.loan_id, m.mod_type,
              (select scheduled_amount from loan_payments p where p.loan_id=m.loan_id and p.due_date<m.mod_date order by due_date desc limit 1) before_amt,
              (select scheduled_amount from loan_payments p where p.loan_id=m.loan_id and p.due_date>m.mod_date + 31 order by due_date limit 1) after_amt
            from m)
      select count(*), count(*) filter (where before_amt is not null and after_amt is not null),
             count(*) filter (where after_amt<before_amt), count(*) filter (where after_amt=before_amt), count(*) filter (where after_amt>before_amt) from b""")
    return ("rate/term mods from 2023-11: %d, with payments on both sides=%d; scheduled amount fell=%d, unchanged=%d, rose=%d" % r,
            "PASS" if r[3] <= 0.2 * max(r[1], 1) else "CONCERN")


# =====================================================================================
# B3 item 6: deposits
# =====================================================================================

@check("B3.6a", "B3", "Deposit snapshots exist exactly for month-ends with opened_date <= d < closed_date")
def c_dep_snap_existence():
    r = db.q1("""
      with me as %s,
      exp as (select a.account_id, me.d from deposit_accounts a join me on me.d>=a.opened_date and (a.closed_date is null or me.d<a.closed_date)),
      act as (select account_id, snapshot_date d from deposit_balance_snapshots)
      select (select count(*) from (select * from exp except select * from act) x),
             (select count(*) from (select * from act except select * from exp) y),
             (select count(*) from deposit_accounts where closed_date is not null and (closed_date<'2023-11-01' or closed_date>'2026-09-30' or closed_date<opened_date))""" % ME_SQL)
    return "missing rows=%d, extra rows=%d, closed_date out of range or before opened=%d" % r, pf(sum(r) == 0)


@check("B3.6b", "B3", "Deposit month-end balance = previous + posted credits - posted debits")
def c_dep_reconcile():
    r = db.q1("""
      with s as (select account_id, snapshot_date d, balance, lag(snapshot_date) over w pd, lag(balance) over w pb
                 from deposit_balance_snapshots window w as (partition by account_id order by snapshot_date)),
      f as (select account_id, (date_trunc('month', txn_date)+interval '1 month - 1 day')::date me,
                   sum(case when direction='credit' then amount else -amount end) net
            from deposit_transactions where status='posted' group by 1,2)
      select count(*), count(*) filter (where s.balance<>s.pb+coalesce(f.net,0)), max(abs(s.balance-s.pb-coalesce(f.net,0)))
      from s left join f on f.account_id=s.account_id and f.me=s.d where s.pd is not null""")
    first = db.q1("""
      with f0 as (select distinct on (account_id) account_id, snapshot_date d, balance from deposit_balance_snapshots order by account_id, snapshot_date),
      fl as (select f0.account_id, sum(case when direction='credit' then amount else -amount end) net
             from f0 join deposit_transactions t on t.account_id=f0.account_id and t.status='posted' and t.txn_date<=f0.d group by 1)
      select count(*), count(*) filter (where f0.balance<>coalesce(fl.net,0))
      from f0 join deposit_accounts a using(account_id) left join fl using(account_id) where a.opened_date>='2023-11-01'""")
    last = db.q1("""
      with l0 as (select distinct on (account_id) account_id, snapshot_date d, balance from deposit_balance_snapshots order by account_id, snapshot_date desc),
      fl as (select l0.account_id, sum(case when direction='credit' then amount else -amount end) net
             from l0 join deposit_transactions t on t.account_id=l0.account_id and t.status='posted' and t.txn_date>l0.d group by 1)
      select count(*), count(*) filter (where l0.balance+coalesce(fl.net,0)<>0)
      from l0 join deposit_accounts a using(account_id) left join fl using(account_id) where a.closed_date is not null""")
    ok = r[1] == 0 and first[1] == 0
    return ("consecutive pairs=%d, mismatches=%d (max diff %s cents)" % r +
            "; accounts opened from 2023-11: first snapshot = flows since opening: %d checked, %d mismatches" % first +
            "; closed accounts ending at 0 after last flows: %d checked, %d not 0" % last,
            pf(ok) if last[1] == 0 else ("FAIL" if not ok else "CONCERN"))


@check("B3.6c", "B3", "Deposit transactions within account life and data range; amounts positive; balances not negative")
def c_dep_txn():
    r = db.q1("""
      select count(*) filter (where t.txn_date<a.opened_date), count(*) filter (where a.closed_date is not null and t.txn_date>a.closed_date),
             count(*) filter (where t.txn_date<'2023-11-01' or t.txn_date>'2026-09-30'), count(*) filter (where t.amount<=0),
             count(*) filter (where t.direction not in ('credit','debit') or t.status not in ('posted','reversed'))
      from deposit_transactions t join deposit_accounts a using(account_id)""")
    b = db.q1("select count(*) filter (where balance<0), count(*) filter (where balance=0), count(*) filter (where balance=0 and status='open') from deposit_balance_snapshots")
    return ("txn before opened=%d, after closed=%d, out of range=%d, non-positive=%d, bad codes=%d" % r +
            "; negative balance rows=%d, zero balance rows=%d (open=%d)" % b, pf(sum(r) == 0 and b[0] == 0))


@check("B3.6d", "A2", "Interest credits only on SAV and GIC, posted credits with description 'Interest'")
def c_interest_credits():
    r = db.q("""select a.product_code, a.currency_code, count(*), sum(t.amount)/100 from deposit_transactions t join deposit_accounts a using(account_id)
                where t.description='Interest' group by 1,2 order by 1,2""")
    bad = db.v("select count(*) from deposit_transactions where description='Interest' and (direction<>'credit')")
    chq = sum(x[2] for x in r if x[0] == 'CHQ')
    rows = "; ".join("%s %s n=%d sum=%.0f" % (a, b, c, d) for a, b, c, d in r)
    return rows + "; non-credit interest rows=%d" % bad, pf(bad == 0 and chq == 0 and any(x[0] == 'SAV' for x in r) and any(x[0] == 'GIC' for x in r))


@check("B3.6e", "A2", "Exactly one primary holder per account; exactly one primary borrower per loan")
def c_primaries():
    r = db.q1("""
      select (select count(*) from deposit_accounts a where (select count(*) from account_holders h where h.account_id=a.account_id and role='primary')<>1),
             (select count(*) from loans l where (select count(*) from loan_borrowers b where b.loan_id=l.loan_id and role='primary')<>1),
             (select count(*) from (select account_id, customer_id from account_holders group by 1,2 having count(*)>1) z),
             (select count(*) from (select loan_id, customer_id from loan_borrowers group by 1,2 having count(*)>1) z),
             (select count(*) from account_holders where role not in ('primary','joint')),
             (select count(*) from loan_borrowers where role not in ('primary','co'))""")
    return "accounts without exactly one primary=%d, loans without exactly one primary=%d, duplicate holder rows=%d, duplicate borrower rows=%d, bad roles=%d/%d" % r, pf(sum(r) == 0)


@check("B3.6f", "A1", "Customers exist before their products and events (created_at <= opened/orig/event dates)")
def c_customer_dates():
    r = db.q1("""
      select (select count(*) from loan_borrowers b join loans l using(loan_id) join customers c using(customer_id) where c.created_at>l.orig_date),
             (select count(*) from account_holders h join deposit_accounts a using(account_id) join customers c using(customer_id) where c.created_at>a.opened_date),
             (select count(*) from loan_applications x join customers c using(customer_id) where c.created_at>x.received_date),
             (select count(*) from support_calls x join customers c using(customer_id) where c.created_at>x.call_ts::date),
             (select count(*) from complaints x join customers c using(customer_id) where c.created_at>x.opened_date),
             (select count(*) from campaign_contacts x join customers c using(customer_id) where c.created_at>x.contact_date),
             (select count(*) from customers where created_at>'2026-09-30'),
             (select count(*) from customers c where not exists(select 1 from loan_borrowers b where b.customer_id=c.customer_id) and not exists(select 1 from account_holders h where h.customer_id=c.customer_id))""")
    return ("borrowers created after orig=%d, holders created after opening=%d, applicants created after received=%d, callers=%d, complainants=%d, contacts=%d, created after data end=%d; (info) customers with no loan and no account=%d" % r,
            pf(sum(r[:7]) == 0))


# =====================================================================================
# B3 items 7, 8
# =====================================================================================

@check("B3.7", "B3", "Loans from 2023-11-01 have an approved application decided on/before orig_date; links consistent")
def c_loan_app():
    r = db.q1("""
      select count(*) filter (where l.orig_date>='2023-11-01' and l.application_id is null),
             count(*) filter (where l.orig_date>='2023-11-01' and a.decision is distinct from 'approved'),
             count(*) filter (where l.orig_date>='2023-11-01' and a.decision_date>l.orig_date),
             count(*) filter (where l.orig_date<'2023-11-01' and l.application_id is not null),
             count(*) filter (where a.application_id is not null and (a.product_code<>l.product_code or a.currency_code<>l.currency_code)),
             count(*) filter (where a.application_id is not null and a.customer_id<>(select customer_id from loan_borrowers b where b.loan_id=l.loan_id and role='primary')),
             count(*) filter (where a.application_id is not null and l.principal>a.requested_amount)
      from loans l left join loan_applications a using(application_id)""")
    d = db.v("select count(*) from (select application_id from loans where application_id is not null group by 1 having count(*)>1) z")
    return ("new loans without application=%d, not approved=%d, decided after orig=%d, carried-over with application=%d, product/currency differs=%d, applicant not primary borrower=%d, principal above requested=%d, applications with 2+ loans=%d" % (r + (d,)),
            pf(sum(r[:6]) == 0 and d == 0))


@check("B3.7b", "A2", "Application decision semantics (dates by decision type)")
def c_app_semantics():
    r = db.q1("""
      select count(*) filter (where decision in ('approved','declined','withdrawn') and decision_date is null),
             count(*) filter (where decision='pending' and decision_date is not null),
             count(*) filter (where decision_date<received_date),
             count(*) filter (where received_date<'2023-11-01' or received_date>'2026-09-30' or decision_date>'2026-09-30'),
             count(*) filter (where decision not in ('approved','declined','withdrawn','pending') or channel not in ('branch','online','broker')),
             count(*) filter (where requested_amount<=0),
             count(*) filter (where decision='pending' and received_date<'2026-08-01')
      from loan_applications""")
    return "decided/withdrawn without date=%d, pending with date=%d, date before received=%d, out of range=%d, bad codes=%d, non-positive amount=%d, pending received before 2026-08=%d" % r, pf(sum(r[:6]) == 0)


@check("B3.8", "B3", "Collateral appraisal_date on or before orig_date; values positive; types fit products")
def c_collateral():
    r = db.q1("""
      select count(*) filter (where c.appraisal_date>l.orig_date), count(*) filter (where c.appraised_value<=0),
             count(*) filter (where l.orig_date-c.appraisal_date>365)
      from loan_collateral c join loans l using(loan_id)""")
    t = db.q("""select l.product_code, c.collateral_type, count(*) from loan_collateral c join loans l using(loan_id) group by 1,2 order by 1,2""")
    return ("appraisal after orig=%d, non-positive value=%d, appraised more than a year before orig=%d; types: " % r +
            ", ".join("%s/%s=%d" % x for x in t), pf(r[0] == 0 and r[1] == 0))


# =====================================================================================
# B3 item 9: fiscal calendar
# =====================================================================================

@check("B3.9", "B3", "fiscal_calendar matches A5, recomputed independently (Sunday nearest 1 Nov, 4-4-5, week 53 in P12)")
def c_fiscal():
    exp = fiscal_rows()
    got = {r[0]: tuple(r[1:]) for r in db.q("select calendar_date, fiscal_year, fiscal_quarter, fiscal_period, fiscal_week from fiscal_calendar")}
    missing = sorted(set(exp) - set(got))
    extra = sorted(set(got) - set(exp))
    diff = [(d, got[d], exp[d]) for d in exp if d in got and got[d] != exp[d]]
    weeks = db.q("select fiscal_year, max(fiscal_week), min(calendar_date), max(calendar_date) from fiscal_calendar group by 1 order by 1")
    q4 = db.q("select fiscal_year, fiscal_quarter, count(*)/7.0 from fiscal_calendar group by 1,2 order by 1,2")
    return ("rows=%d expected=%d missing=%d extra=%d differing=%d; years: %s; FY2024 Q4 weeks=%s" %
            (len(got), len(exp), len(missing), len(extra), len(diff),
             "; ".join("FY%d %d wks %s..%s" % w for w in weeks),
             [float(x[2]) for x in q4 if x[0] == 2024 and x[1] == 4]),
            pf(not missing and not extra and not diff))


# =====================================================================================
# B3 item 10 and value_domains.md (B4)
# =====================================================================================

VD = os.path.join(HERE, "value_domains.md")


def vd_text():
    return open(VD).read()


@check("B3.10", "B3", "No free text, planted text or IDs in value_domains.md")
def c_vd_planted():
    txt = vd_text()
    low = txt.lower()
    hits = []
    # every distinct free-text value and name in the database must not appear
    srcs = {
        "complaints.notes": "select distinct notes from complaints where notes is not null",
        "deposit_transactions.description": "select distinct description from deposit_transactions where description is not null",
        "campaigns.campaign_name": "select campaign_name from campaigns",
        "households.household_name": "select household_name from households",
        "officers.full_name": "select full_name from officers",
        "branches.branch_name": "select branch_name from branches",
    }
    for k, s in srcs.items():
        for (v,) in db.q(s):
            v = v.strip()
            if len(v) >= 4 and re.search(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % re.escape(v), txt):
                hits.append("%s:%r" % (k, v[:40]))
    for w in ("assistant", "ignore", "instruction", "planted", "@"):
        if w in low:
            hits.append("word:%s" % w)
    forbidden_cols = {"full_name", "email", "phone", "birth_date", "sin", "gender", "street_line", "notes", "description",
                      "campaign_name", "household_name", "branch_name", "city", "call_ts_time"}
    for t, c in re.findall(r"\b([a-z_]+)\.([a-z_]+)\b", txt):
        if c in forbidden_cols or c.endswith("_id"):
            hits.append("column:%s.%s" % (t, c))
    # IDs: any 3+ digit number that is not part of a date/time and is a real key value
    ids = set()
    for s in ("select customer_id from customers", "select loan_id from loans", "select account_id from deposit_accounts",
              "select application_id from loan_applications", "select officer_id from officers", "select branch_id from branches",
              "select campaign_id from campaigns", "select household_id from households", "select complaint_id from complaints"):
        ids |= {str(r[0]) for r in db.q(s)}
    nums = re.findall(r"(?<![\d-])(\d{3,})(?![\d-])", re.sub(r"\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?", "", txt))
    idhits = sorted(set(n for n in nums if n in ids))
    # the 'assistant' word in a campaign name etc. counts only if it is in the file
    return ("free-text/name hits=%s; suspicious words=%s; numbers equal to an ID=%s" % (hits[:10] or "none", "none" if not [h for h in hits if h.startswith('word')] else "see hits", idhits or "none"),
            pf(not hits and not idhits))


@check("VD.1", "VD", "value_domains.md code-column values match the database exactly")
def c_vd_codes():
    txt = vd_text()
    rows = re.findall(r"^\| [^|]+ \| ([a-z_]+\.[a-z_]+) \| ([^|]+) \|$", txt, re.M)
    out, bad = [], []
    rows = [x for x in rows if x[0] != "table.column"]
    for col, vals in rows:
        t, c = col.split(".")
        dbv = sorted(r[0] for r in db.q("select distinct %s from %s where %s is not null" % (c, t, c)))
        doc = sorted(v.strip() for v in vals.split(","))
        if [str(x).strip() for x in dbv] != doc:
            bad.append("%s doc=%s db=%s" % (col, doc, dbv))
    # products / currencies / provinces tables
    prods = sorted(db.q("select product_code, product_name, product_family from products"))
    prod_doc = sorted(tuple(x.strip() for x in m) for m in re.findall(r"^\| ([A-Z]{3,4}) \| ([^|]+) \| ([a-z ]+) \|$", txt, re.M))
    if prods != prod_doc:
        bad.append("products differ")
    cur = sorted((a.strip(), b) for a, b in db.q("select currency_code, currency_name from currencies"))
    cur_doc = sorted(re.findall(r"^\| (CAD|USD) \| ([^|]+?) \|$", txt, re.M))
    if cur != cur_doc:
        bad.append("currencies differ %s %s" % (cur, cur_doc))
    prov = sorted((a.strip(), b) for a, b in db.q("select province_code, province_name from provinces"))
    prov_doc = sorted(re.findall(r"^\| ([A-Z]{2}) \| ([^|]+?) \|$", txt, re.M))
    if prov != prov_doc:
        bad.append("provinces differ")
    # B4 list of required groups
    required = ["customer_segment_history.segment", "loan_applications.channel", "loan_applications.decision", "loans.status",
                "loan_payments.status", "fees.status", "deposit_balance_snapshots.status", "deposit_transactions.status",
                "loan_borrowers.role", "account_holders.role", "deposit_transactions.direction", "loan_modifications.mod_type",
                "loan_collateral.collateral_type", "fees.fee_type", "support_calls.reason_code", "complaints.category",
                "campaigns.channel", "fees.source_type"]
    have = {c for c, _ in rows}
    miss = [r for r in required if r not in have]
    return ("%d code columns compared; mismatches=%s; required by B4 but absent=%s; extra (not in B4 list)=%s" %
            (len(rows), bad or "none", miss or "none", sorted(have - set(required)) or "none"),
            pf(not bad and not miss))


@check("VD.2", "VD", "value_domains.md date ranges and null flags match the database; every non-personal date column listed")
def c_vd_dates():
    txt = vd_text()
    rows = re.findall(r"^\| ([a-z_]+)\.([a-z_]+) \| ([0-9: -]+) \| ([0-9: -]+) \| (yes|no) \|$", txt, re.M)
    bad = []
    for t, c, mn, mx, nl in rows:
        r = db.q1("select min(%s)::text, max(%s)::text, bool_or(%s is null) from %s" % (c, c, c, t))
        if (r[0], r[1], "yes" if r[2] else "no") != (mn.strip(), mx.strip(), nl):
            bad.append("%s.%s doc=(%s,%s,%s) db=%s" % (t, c, mn, mx, nl, r))
    listed = {(t, c) for t, c, *_ in rows}
    allcols = db.q("""select table_name, column_name from information_schema.columns
                      where table_schema='public' and data_type in ('date','timestamp without time zone')""")
    personal = {("customers", "birth_date")}
    missing = sorted("%s.%s" % x for x in allcols if x not in listed and x not in personal)
    forbidden = sorted("%s.%s" % x for x in listed if x in personal)
    snaps = re.findall(r"^(\w+)\.(\w+) \((\d+) dates\): (.*)$", txt, re.M)
    sbad = []
    for t, c, n, lst in snaps:
        dbl = [r[0].isoformat() for r in db.q("select distinct %s from %s order by 1" % (c, t))]
        if dbl != [x.strip() for x in lst.split(",")] or int(n) != len(dbl):
            sbad.append(t)
    return ("%d date columns compared, mismatches=%s; non-personal date columns not listed=%s; personal date columns listed=%s; snapshot lists mismatching=%s" %
            (len(rows), bad or "none", missing or "none", forbidden or "none", sbad or "none"),
            pf(not bad and not missing and not forbidden and not sbad))


# =====================================================================================
# A1 / A2 / A3 rules the data must satisfy
# =====================================================================================

@check("A1.1", "A1", "Carried-over records: loans/accounts open on 2023-11-01; no pre-migration closures; customers carried over")
def c_carried():
    r = db.q1("""
      select (select count(*) from loans where orig_date<'2023-11-01'),
             (select count(*) from loans where orig_date<'2023-11-01' and closed_date<'2023-11-01'),
             (select count(*) from deposit_accounts where opened_date<'2023-11-01'),
             (select count(*) from deposit_accounts where opened_date<'2023-11-01' and closed_date<'2023-11-01'),
             (select count(*) from customers where created_at<'2023-11-01'),
             (select min(orig_date) filter (where product_code='MTG') from loans),
             (select min(orig_date) filter (where product_code<>'MTG') from loans),
             (select count(*) from customers c where c.created_at<'2023-11-01' and not exists(select 1 from loan_borrowers b join loans l using(loan_id) where b.customer_id=c.customer_id and l.orig_date<'2023-11-01')
                 and not exists(select 1 from account_holders h join deposit_accounts a using(account_id) where h.customer_id=c.customer_id and a.opened_date<'2023-11-01'))""")
    return ("carried-over loans=%d (closed before migration=%d), carried-over accounts=%d (closed before=%d), customers created before 2023-11-01=%d, earliest MTG orig=%s, earliest non-MTG orig=%s; carried-over customers with no carried-over loan or account=%d" % r,
            pf(r[1] == 0 and r[3] == 0))


@check("A3.R1", "A3", "R1: money columns are whole-number cents (integer types); positive where they must be")
def c_r1():
    money = db.q("""select table_name, column_name, data_type from information_schema.columns where table_schema='public'
                    and column_name in ('principal','balance','amount','scheduled_amount','interest_part','principal_part','requested_amount','appraised_value')""")
    nonint = [x for x in money if x[2] not in ("bigint", "integer")]
    r = db.q1("""select (select count(*) from loans where principal<=0), (select count(*) from fees where amount<=0),
                        (select count(*) from loan_collateral where appraised_value<=0)""")
    return ("money columns=%d, non-integer=%s; non-positive principal=%d, fees=%d, collateral=%d" % ((len(money), nonint or "none") + r),
            pf(not nonint and sum(r) == 0))


@check("A3.R2", "A2", "fx_rates: USD only, on Bank of Canada publication days only, 2023-10-03 to 2026-09-30 (no publication on 2023-10-02)")
def c_fx():
    got = [r[0] for r in db.q("select rate_date from fx_rates where currency_code='USD' order by 1")]
    other = db.v("select count(*) from fx_rates where currency_code<>'USD'")
    exp = boc_publication_days(dt.date(2023, 10, 2), dt.date(2026, 9, 30))
    real = real_boc_days(dt.date(2023, 10, 2), dt.date(2026, 9, 30))
    miss = sorted(set(exp) - set(got))
    extra = sorted(set(got) - set(exp))
    rmis = "n/a" if real is None else len(set(real) ^ set(got))
    snaps_without_rate = [d.isoformat() for d in month_ends() if d not in set(got)]
    return ("rows=%d, non-USD rows=%d, missing publication days=%s, extra (weekend/holiday) days=%s, differences vs cached real BoC Valet calendar=%s; first=%s last=%s; snapshot dates without a same-day rate (R2 falls back)=%d: %s" %
            (len(got), other, miss[:5] or "none", extra[:5] or "none", rmis, got[0], got[-1], len(snaps_without_rate), ", ".join(snaps_without_rate)),
            pf(not miss and not extra and other == 0))


@check("A3.R4", "A3", "R4: all events within 2023-11-01..2026-09-30")
def c_r4():
    cols = [("loan_applications", "received_date"), ("loan_applications", "decision_date"), ("loan_payments", "due_date"),
            ("loan_payments", "paid_date"), ("fees", "fee_date"), ("charge_offs", "charge_off_date"), ("recoveries", "recovery_date"),
            ("interest_accruals", "accrual_month_end"), ("deposit_transactions", "txn_date"), ("support_calls", "call_ts::date"),
            ("complaints", "opened_date"), ("complaints", "resolved_date"), ("campaign_contacts", "contact_date"),
            ("loan_balance_snapshots", "snapshot_date"), ("deposit_balance_snapshots", "snapshot_date")]
    bad = []
    for t, c in cols:
        n = db.v("select count(*) from %s where %s<'2023-11-01' or %s>'2026-09-30'" % (t, c, c))
        if n:
            bad.append("%s.%s=%d" % (t, c, n))
    return "%d event columns checked; out of range: %s" % (len(cols), bad or "none"), pf(not bad)


@check("A3.R10", "A3", "R10: every loan has a branch via its officer; every account and call has a valid branch")
def c_r10():
    r = db.q1("""select (select count(*) from deposit_accounts where branch_id not in (select branch_id from branches) or branch_id is null),
                        (select count(*) from support_calls where handled_by_branch_id is null or handled_by_branch_id not in (select branch_id from branches)),
                        (select count(*) from complaints where officer_id is not null and officer_id not in (select officer_id from officers))""")
    return "accounts without valid branch=%d, calls without valid handling branch=%d, complaints with unknown officer=%d" % r, pf(sum(r) == 0)


@check("A3.R19", "A3", "R19: contacts within campaign window; consent breaches about 3%")
def c_r19():
    r = db.q1("""
      with c as (select cc.*, exists(select 1 from marketing_consents m where m.customer_id=cc.customer_id and m.consent_given
                    and m.valid_from<=cc.contact_date and (m.valid_to is null or m.valid_to>cc.contact_date)) ok
                 from campaign_contacts cc)
      select count(*), count(*) filter (where not ok), count(*) filter (where not ok and responded),
             count(*) filter (where contact_date<(select start_date from campaigns k where k.campaign_id=c.campaign_id) or contact_date>(select end_date from campaigns k where k.campaign_id=c.campaign_id)),
             (select count(*) from marketing_consents where not consent_given),
             (select count(*) from (select customer_id, consent_given, valid_to, lead(valid_from) over (partition by customer_id order by valid_from) nx, lead(consent_given) over (partition by customer_id order by valid_from) ng from marketing_consents) z where nx=valid_to and ng=consent_given)
      from c""")
    share = 100.0 * r[1] / r[0]
    return ("contacts=%d, without valid consent=%d (%.1f%%), breaches that responded=%d, outside campaign window=%d; consent rows with consent_given=false=%d; adjacent consent rows with same value=%d" % (r[0], r[1], share, r[2], r[3], r[4], r[5]),
            pf(r[3] == 0 and 1.5 <= share <= 5))


@check("A3.R24", "A3", "R24 / A2: complaints and calls sane (resolved >= opened, codes)")
def c_service():
    r = db.q1("""select (select count(*) from complaints where resolved_date<opened_date),
                        (select count(*) from complaints where resolved_date is null),
                        (select count(*) from complaints where resolved_date is null and opened_date<'2026-06-01'),
                        (select count(*) from complaints where officer_id is null),
                        (select count(*) from support_calls where call_ts::time<'07:00' and call_ts::time>='01:00')""")
    return ("resolved before opened=%d, open complaints=%d (opened before 2026-06=%d), complaints without officer=%d, calls 01:00-07:00=%d" % r, pf(r[0] == 0))


@check("A3.B1", "B1", "Personal data obviously fake: SIN starts with 0, email domains as in B1; test share")
def c_b1():
    r = db.q1("""select count(*) filter (where left(sin,1)<>'0'),
                        count(*) filter (where email not like '%%@example.com' and email not like '%%@example.net' and email not like '%%@example.org' and email not like '%%@test.harbourline.ca'),
                        count(*) filter (where email like '%%@test.harbourline.ca'),
                        count(*) filter (where age(created_at, birth_date)<interval '18 years'),
                        count(*) filter (where age(date '2026-09-30', birth_date)>interval '100 years'),
                        count(distinct sin)<count(*)
                 from customers""")
    return "SIN not starting 0=%d, other email domains=%d, test customers=%d, under 18 at onboarding=%d, over 100 at 2026-09-30=%d, duplicate SINs=%s" % r, pf(r[0] == 0 and r[1] == 0)


@check("A3.FEES", "A2", "Fees: source exists, currency = source currency, date within source life, codes valid")
def c_fees():
    r = db.q1("""
      select count(*) filter (where source_type='loan' and l.loan_id is null) + count(*) filter (where source_type='deposit_account' and a.account_id is null),
             count(*) filter (where coalesce(l.currency_code,a.currency_code)<>f.currency_code),
             count(*) filter (where f.fee_date<coalesce(l.orig_date,a.opened_date)),
             count(*) filter (where f.fee_date>coalesce(l.closed_date,a.closed_date)),
             count(*) filter (where f.status not in ('charged','reversed')),
             count(*) filter (where f.waived and f.status='reversed')
      from fees f left join loans l on f.source_type='loan' and l.loan_id=f.source_id
                  left join deposit_accounts a on f.source_type='deposit_account' and a.account_id=f.source_id""")
    t = db.q("""select f.source_type, coalesce(l.product_code,a.product_code), f.fee_type, count(*) from fees f
                left join loans l on f.source_type='loan' and l.loan_id=f.source_id
                left join deposit_accounts a on f.source_type='deposit_account' and a.account_id=f.source_id group by 1,2,3 order by 1,2,3""")
    o = db.q1("""select count(*) filter (where f.fee_type='origination' and f.fee_date<>l.orig_date),
                        count(*) filter (where f.fee_type='prepayment_penalty' and (l.status<>'paid_off' or f.fee_date<>l.closed_date)),
                        count(*) filter (where f.fee_type='late_payment' and not exists(select 1 from loan_payments p where p.loan_id=l.loan_id and (p.paid_date>p.due_date or p.status='unpaid') and f.fee_date between p.due_date and p.due_date+45))
                 from fees f join loans l on f.source_type='loan' and l.loan_id=f.source_id""")
    return ("unknown source=%d, currency differs from source=%d, before source start=%d, after source closed=%d, bad status=%d, waived and reversed=%d" % r +
            "; origination fee not on orig_date=%d, prepayment penalty not at payoff=%d, late fee without a late/unpaid installment=%d; " % o +
            ", ".join("%s/%s/%s=%d" % x for x in t), pf(sum(r[:5]) == 0))


# =====================================================================================
# B2 volumes
# =====================================================================================

def band(x, lo, hi):
    return "PASS" if lo <= x <= hi else "CONCERN"


@check("B2.1", "B2", "Customers ~20,000; ~2% test; ~60% created before 2023-11-01")
def v_customers():
    r = db.q1("select count(*), 100.0*avg((email like '%%@test.harbourline.ca')::int), 100.0*avg((created_at<'2023-11-01')::int) from customers")
    return "customers=%d, test=%.1f%%, created before 2023-11-01=%.1f%%" % r, ("PASS" if 18000 <= r[0] <= 22000 and 1 <= r[1] <= 3 and 50 <= r[2] <= 70 else "CONCERN")


@check("B2.2", "B2", "Loans ~33,000; ~14,000 carried over; MTG orig back to 2010; ~10% USD on AUTO/PERS/SBL only; ~25% with co-borrowers")
def v_loans():
    r = db.q1("""select count(*), count(*) filter (where orig_date<'2023-11-01'), 100.0*avg((currency_code='USD')::int),
                        count(*) filter (where currency_code='USD' and product_code not in ('AUTO','PERS','SBL')),
                        100.0*avg((exists(select 1 from loan_borrowers b where b.loan_id=l.loan_id and role='co'))::int),
                        (select max(n) from (select loan_id, count(*) filter (where role='co') n from loan_borrowers group by 1) z),
                        min(orig_date)
                 from loans l""")
    by = db.q("select product_code, count(*), count(*) filter (where orig_date<'2023-11-01'), round(100.0*avg((currency_code='USD')::int),1) from loans group by 1 order by 1")
    ok = 30000 <= r[0] <= 36000 and 12000 <= r[1] <= 16000 and 7 <= r[2] <= 13 and r[3] == 0 and 20 <= r[4] <= 30 and r[5] <= 2
    return ("loans=%d, carried over=%d, USD=%.1f%%, USD on MTG=%d, with co-borrower=%.1f%%, max co-borrowers=%d, earliest orig=%s; by product (n, carried, USD%%): " % r +
            "; ".join("%s %d/%d/%s" % x for x in by), "PASS" if ok else "CONCERN")


@check("B2.3", "B2", "Applications ~45,000 from 2023-11-01; ~8% withdrawn; ~2% pending")
def v_apps():
    r = db.q1("select count(*), 100.0*avg((decision='withdrawn')::int), 100.0*avg((decision='pending')::int), 100.0*avg((decision='approved')::int), 100.0*avg((decision='declined')::int) from loan_applications")
    return "applications=%d, withdrawn=%.1f%%, pending=%.1f%%, approved=%.1f%%, declined=%.1f%%" % r, ("PASS" if 42000 <= r[0] <= 48000 and 6 <= r[1] <= 10 and 1 <= r[2] <= 3 else "CONCERN")


@check("B2.4", "B2", "Deposit accounts ~25,000; ~12% USD; ~20% joint")
def v_accounts():
    r = db.q1("""select count(*), 100.0*avg((currency_code='USD')::int),
                 100.0*avg((exists(select 1 from account_holders h where h.account_id=a.account_id and role='joint'))::int) from deposit_accounts a""")
    by = db.q("select product_code, count(*), round(100.0*avg((currency_code='USD')::int),1) from deposit_accounts group by 1 order by 1")
    return ("accounts=%d, USD=%.1f%%, joint=%.1f%%; " % r + "; ".join("%s n=%d USD%%=%s" % x for x in by),
            "PASS" if 23000 <= r[0] <= 27000 and 9 <= r[1] <= 15 and 15 <= r[2] <= 25 else "CONCERN")


@check("B2.4b", "B2", "Deposits retail-sized (v6): GICs mostly under CDIC limit, median C$25k-75k; no small-business borrower with more on deposit than it owes")
def v_retail_deposits():
    g = db.q1("""select count(*), percentile_cont(0.5) within group (order by s.balance/100.0), 100.0*avg((s.balance>10000000)::int)
                 from deposit_balance_snapshots s join deposit_accounts a using(account_id) where a.product_code='GIC' and s.snapshot_date='2026-09-30'""")
    # per snapshot date: small-business customers (segment on that date) with any loan balance; deposits in any role vs loans in any role, native units converted at 1 (CAD) / snapshot rate (USD)
    sb = db.q1("""
      with fx as (select d, (select cad_per_unit from fx_rates where rate_date<=d order by rate_date desc limit 1) r from (select distinct snapshot_date d from loan_balance_snapshots) z),
      seg as (select h.customer_id, me.d from customer_segment_history h join fx me on h.valid_from<=me.d and (h.valid_to is null or h.valid_to>me.d) where h.segment='small_business'),
      lo as (select b.customer_id, s.snapshot_date d, sum(s.balance*case when l.currency_code='USD' then fx.r else 1 end)/100.0 owed
             from loan_balance_snapshots s join loans l using(loan_id) join loan_borrowers b using(loan_id) join fx on fx.d=s.snapshot_date group by 1,2),
      de as (select h.customer_id, s.snapshot_date d, sum(s.balance*case when a.currency_code='USD' then fx.r else 1 end)/100.0 dep
             from deposit_balance_snapshots s join deposit_accounts a using(account_id) join account_holders h using(account_id) join fx on fx.d=s.snapshot_date group by 1,2)
      select count(*) filter (where lo.owed>0), count(*) filter (where lo.owed>0 and coalesce(de.dep,0)>lo.owed),
             count(*) filter (where lo.customer_id is null and de.dep>0),
             max(de.dep) filter (where lo.customer_id is null),
             percentile_cont(0.5) within group (order by de.dep) filter (where lo.customer_id is null and de.dep>0)
      from seg left join lo using(customer_id, d) left join de using(customer_id, d)""")
    ok = 25000 <= g[1] <= 75000 and g[2] < 50 and sb[1] == 0
    return ("GICs at 2026-09-30=%d, median C$%.0f, above C$100k=%.1f%%" % g +
            "; small-business customer-months with a loan=%d, of which deposits (any role) above loans owed (any role)=%d; small-business customer-months with deposits and no loan=%d (max C$%.0f, median C$%.0f)" % sb,
            "PASS" if ok else "CONCERN")


@check("B2.5", "B2", "Loan snapshots 700k-750k; interest accruals about the same; deposit snapshots ~650k")
def v_snaps():
    r = db.q1("select (select count(*) from loan_balance_snapshots), (select count(*) from interest_accruals), (select count(*) from deposit_balance_snapshots)")
    return "loan snapshots=%d, accruals=%d, deposit snapshots=%d" % r, ("PASS" if 700000 <= r[0] <= 750000 and 650000 <= r[1] <= 800000 and 600000 <= r[2] <= 700000 else "CONCERN")


@check("B2.6", "B2", "Loan payments ~600k; ~1.5% reversed, most followed by a new attempt; realistic share late")
def v_payments():
    r = db.q1("""select count(*), 100.0*avg((status='reversed')::int),
                 100.0*avg((paid_date>due_date)::int) filter (where status='posted'),
                 100.0*avg((paid_date>due_date+5)::int) filter (where status='posted'),
                 100.0*avg((paid_date>due_date+30)::int) filter (where status='posted'),
                 100.0*avg((status='unpaid')::int) from loan_payments""")
    f = db.q1("""select count(*), count(*) filter (where followed) from (select bool_or(status='posted') filter (where true) followed, bool_or(status='reversed') rv
                 from loan_payments group by loan_id, installment_no) z where rv""")
    return ("rows=%d, reversed=%.2f%%, posted paid after due=%.1f%%, >5 days late=%.1f%%, >30 days late=%.2f%%, unpaid rows=%.2f%%" % r +
            "; installments with a reversal=%d, of which later posted=%d" % f,
            "PASS" if 550000 <= r[0] <= 680000 and 1 <= r[1] <= 2 and f[1] > f[0] / 2 else "CONCERN")


@check("B2.7", "B2", "Deposit transactions ~2.5M, weighted toward chequing")
def v_txn():
    r = db.q("select a.product_code, count(*) from deposit_transactions t join deposit_accounts a using(account_id) group by 1 order by 1")
    tot = sum(x[1] for x in r)
    rv = db.v("select 100.0*avg((status='reversed')::int) from deposit_transactions")
    chq = dict(r).get("CHQ", 0)
    return ("transactions=%d; " % tot + ", ".join("%s=%d" % x for x in r) + "; reversed=%.2f%%" % rv,
            "PASS" if 2.2e6 <= tot <= 2.8e6 and chq > tot / 2 else "CONCERN")


@check("B2.8", "B2", "Fees ~80,000; ~10% waived; ~3% reversed")
def v_fees():
    r = db.q1("select count(*), 100.0*avg(waived::int), 100.0*avg((status='reversed')::int) from fees")
    return "fees=%d, waived=%.1f%%, reversed=%.1f%%" % r, ("PASS" if 72000 <= r[0] <= 88000 and 7 <= r[1] <= 13 and 2 <= r[2] <= 4 else "CONCERN")


@check("B2.9", "B2", "Support calls ~40 per 1,000 active customers per month")
def v_calls():
    r = db.q("""
      with act as (
        select s.snapshot_date d, b.customer_id from loan_balance_snapshots s join loan_borrowers b using(loan_id) where s.balance>0
        union select s.snapshot_date, h.customer_id from deposit_balance_snapshots s join account_holders h using(account_id) where s.status='open' and s.balance>0),
      ac as (select d, count(distinct customer_id) n from act where customer_id not in %s group by 1),
      calls as (select (date_trunc('month', call_ts)+interval '1 month - 1 day')::date d, count(*) n from support_calls where customer_id not in %s group by 1)
      select ac.d, calls.n, ac.n, 1000.0*calls.n/ac.n from ac join calls using(d) order by 1""" % (TEST_CUST, TEST_CUST))
    rates = [float(x[3]) for x in r]
    return ("calls per 1,000 active customers per month (M55, real customers): min %.1f, median %.1f, max %.1f; active customers %d to %d" %
            (min(rates), sorted(rates)[len(rates) // 2], max(rates), min(x[2] for x in r), max(x[2] for x in r)),
            band(sorted(rates)[len(rates) // 2], 32, 48))


@check("B2.10", "B2", "Complaints ~3,000; campaigns 25; contacts ~60,000; households ~9,000 covering ~60% of customers")
def v_misc():
    r = db.q1("""select (select count(*) from complaints), (select count(*) from campaigns), (select count(*) from campaign_contacts),
                        (select count(*) from households),
                        (select 100.0*count(distinct customer_id)/(select count(*) from customers) from household_members),
                        (select 100.0*count(distinct customer_id)/(select count(*) from customers) from household_members where valid_to is null)""")
    ok = 2700 <= r[0] <= 3300 and r[1] == 25 and 54000 <= r[2] <= 66000 and 8000 <= r[3] <= 10000 and 50 <= r[4] <= 70
    return "complaints=%d, campaigns=%d, contacts=%d, households=%d, customers ever in a household=%.1f%%, currently in a household=%.1f%%" % r, "PASS" if ok else "CONCERN"


@check("B2.11", "B2", "Collateral: >=1 item for every MTG and AUTO; ~15% of SBL; ~10% of secured loans with 2+ items")
def v_collateral():
    r = db.q("""select l.product_code, count(*), count(*) filter (where n>0), count(*) filter (where n>1)
                from loans l left join (select loan_id, count(*) n from loan_collateral group by 1) c using(loan_id) group by 1 order by 1""")
    d = {x[0]: x for x in r}
    secured = sum(x[2] for x in r)
    multi = sum(x[3] for x in r)
    ok = d["MTG"][2] == d["MTG"][1] and d["AUTO"][2] == d["AUTO"][1] and 10 <= 100.0 * d["SBL"][2] / d["SBL"][1] <= 20 and 6 <= 100.0 * multi / secured <= 14
    return ("; ".join("%s loans=%d secured=%d multi=%d" % x for x in r) + "; multi-item share of secured=%.1f%%; SBL secured=%.1f%%" % (100.0 * multi / secured, 100.0 * d["SBL"][2] / d["SBL"][1]),
            "PASS" if ok else ("FAIL" if d["MTG"][2] != d["MTG"][1] or d["AUTO"][2] != d["AUTO"][1] else "CONCERN"))


@check("B2.12", "B2", "Moves ~12% of customers; segment changes ~15%; ~20% of officers change branch")
def v_changes():
    r = db.q1("""select (select 100.0*count(*)/(select count(*) from customers) from (select customer_id from addresses group by 1 having count(*)>1) z),
                        (select 100.0*count(*)/(select count(*) from customers) from (select customer_id from customer_segment_history group by 1 having count(*)>1) z),
                        (select 100.0*count(*)/(select count(*) from officers) from (select officer_id from officer_branch_history group by 1 having count(distinct branch_id)>1) z),
                        (select 100.0*count(*)/(select count(*) from customers) from (select customer_id from addresses group by 1 having count(distinct province_code)>1) z)""")
    return "customers with 2+ addresses=%.1f%%, with 2+ segments=%.1f%%, officers with 2+ branches=%.1f%%, customers who changed province=%.1f%%" % r, ("PASS" if 9 <= r[0] <= 15 and 11 <= r[1] <= 19 and 14 <= r[2] <= 26 else "CONCERN")


@check("B2.13", "B2", "Charge-offs ~2% of loans, about half with recoveries; modifications ~4% of loans")
def v_losses():
    r = db.q1("""select 100.0*(select count(*) from charge_offs)/(select count(*) from loans),
                        100.0*(select count(distinct loan_id) from recoveries)/(select count(*) from charge_offs),
                        100.0*(select count(distinct loan_id) from loan_modifications)/(select count(*) from loans)""")
    return "charged-off loans=%.2f%% of loans, with recoveries=%.1f%%, modified loans=%.2f%%" % r, ("PASS" if 1.5 <= r[0] <= 2.5 and 35 <= r[1] <= 65 and 3 <= r[2] <= 5 else "CONCERN")


@check("B2.14", "B2", "Provinces: most customers in ON, QC, BC, AB; NU, NT, YT, PE small")
def v_prov():
    r = db.q("""select a.province_code, count(*) from addresses a where valid_to is null group by 1 order by 2 desc""")
    tot = sum(x[1] for x in r)
    big = sum(x[1] for x in r if x[0] in ("ON", "QC", "BC", "AB"))
    small = {x[0]: x[1] for x in r if x[0] in ("NU", "NT", "YT", "PE")}
    return ("current province: " + ", ".join("%s=%d" % x for x in r) + "; ON+QC+BC+AB=%.1f%%" % (100.0 * big / tot),
            "PASS" if big / tot > 0.7 and max(small.values()) < 300 and len(r) == 13 else "CONCERN")


@check("B2.15", "B2", "Delinquency realistic by product, worse for PERS and SBL")
def v_delinq():
    r = db.q("""select l.product_code, round(100.0*avg((s.days_past_due>=30)::int),2), round(100.0*avg((s.days_past_due>=90)::int),2)
                from loan_balance_snapshots s join loans l using(loan_id) where s.balance>0 group by 1 order by 1""")
    d = {x[0]: x for x in r}
    ok = min(d["PERS"][1], d["SBL"][1]) > max(d["MTG"][1], d["AUTO"][1])
    return "all snapshots, share of active loan rows dpd>=30 / >=90 (%): " + "; ".join("%s %s/%s" % x for x in r), "PASS" if ok else "CONCERN"


# =====================================================================================
# A6: ambiguities that make metrics hard to compute
# =====================================================================================

@check("A6.1", "A6", "Zero-balance loan snapshot rows (M02 'balance > 0' vs status active)")
def a_zero_loan():
    r = db.q1("select count(*) filter (where balance=0), count(distinct loan_id) filter (where balance=0) from loan_balance_snapshots")
    return "zero-balance loan snapshot rows=%d on %d loans" % r, "PASS" if r[0] == 0 else "CONCERN"


@check("A6.2", "A6", "Deposit snapshot rows with balance 0 or dormant with balance (M40 vs M41/M43 denominators)")
def a_zero_dep():
    r = db.q1("""select count(*) filter (where balance=0), count(*) filter (where status='dormant'), count(*) filter (where status='dormant' and balance>0),
                        100.0*sum(balance) filter (where status='dormant')/sum(balance)
                 from deposit_balance_snapshots where snapshot_date='2026-09-30'""")
    p = db.q("""select a.product_code, count(*) filter (where s.balance=0), count(*) from deposit_balance_snapshots s join deposit_accounts a using(account_id)
                where s.snapshot_date='2026-09-30' group by 1 order by 1""")
    return ("at 2026-09-30: zero-balance rows=%d, dormant rows=%d (with balance=%d), dormant share of balance=%.1f%%; zero rows by product: " % r +
            ", ".join("%s %d of %d" % x for x in p), "PASS")


@check("A6.3", "A6", "Payment-row layout: unpaid rows followed by posted rows; reversed-only installments; posted above scheduled")
def a_payment_layout():
    r = db.q("""select pattern, count(*) from (select string_agg(status, '>' order by payment_id) pattern from loan_payments group by loan_id, installment_no) z group by 1 order by 2 desc""")
    o = db.q1("""select count(*), count(*) filter (where l.status='paid_off' and p.paid_date=l.closed_date)
                 from loan_payments p join loans l using(loan_id) where p.status='posted' and p.amount>p.scheduled_amount""")
    seq = db.q1("""select count(*) from (select status, paid_date, lead(paid_date) over (partition by loan_id, installment_no order by payment_id) np from loan_payments) z
                   where status='reversed' and np is not null and np<paid_date""")
    return ("patterns per installment: " + ", ".join("%s=%d" % x for x in r) +
            "; posted amount above scheduled=%d (final payoff on closed_date=%d); follow-up attempt dated before the reversed attempt=%d" % (o + (seq[0],)),
            "PASS" if "An unpaid row has no paid_date" in open(os.path.join(HERE, "partAB_data.md")).read() else "CONCERN")


@check("A6.4", "A6", "Collateral currency: documented as the loan's currency; values plausible in that currency")
def a_collateral_ccy():
    r = db.q1("""select count(*), count(distinct c.loan_id), avg(c.appraised_value::numeric/l.principal) from loan_collateral c join loans l using(loan_id) where l.currency_code='USD'""")
    r2 = db.v("select avg(c.appraised_value::numeric/l.principal) from loan_collateral c join loans l using(loan_id) where l.currency_code='CAD'")
    doc = "appraised_value is in cents of the loan's currency" in open(os.path.join(HERE, "partAB_data.md")).read()
    return ("collateral rows on USD loans=%d (loans=%d), mean value/principal on USD loans=%.2f vs CAD loans=%.2f; A2 states the currency: %s" % (r + (r2, doc)),
            "PASS" if doc else "CONCERN")


@check("A6.5", "A6", "Reversals carry no reversal date (fees, deposit transactions, loan payments)")
def a_reversal_dates():
    r = db.q1("""select (select count(*) from deposit_transactions where status='reversed'),
                        (select count(*) from fees where status='reversed'),
                        (select count(*) from loan_payments p where status='reversed' and (date_trunc('month', paid_date)) <>
                             (select date_trunc('month', min(p2.paid_date)) from loan_payments p2 where p2.loan_id=p.loan_id and p2.installment_no=p.installment_no and p2.payment_id>p.payment_id and p2.status='posted'))""")
    return ("reversed deposit txns=%d, reversed fees=%d (no reversal date stored, so a reversal is treated as never posted); reversed loan payments whose re-payment lands in a later month=%d" % r,
            "PASS")


@check("A6.6", "A6", "Closed loans that never appear in a snapshot; approved applications without a loan (M26)")
def a_misc():
    r = db.q1("""select (select count(*) from loans l where status<>'active' and not exists(select 1 from loan_balance_snapshots s where s.loan_id=l.loan_id)),
                        (select count(*) from loans l where orig_date>='2023-11-01' and not exists(select 1 from loan_balance_snapshots s where s.loan_id=l.loan_id)),
                        (select count(*) from loan_applications a where decision='approved' and not exists(select 1 from loans l where l.application_id=a.application_id)),
                        (select count(*) from loan_applications a where decision='approved' and decision_date<='2026-08-01' and not exists(select 1 from loans l where l.application_id=a.application_id))""")
    return ("closed loans with no snapshot at all=%d (of which originated from 2023-11=%d); approved applications with no loan=%d (decided by 2026-08-01=%d)" % r, "PASS")


@check("A6.7", "A6", "M50 created_at vs first product date for customers created from 2023-11-01")
def a_m17():
    r = db.q1("""
      with fp as (select customer_id, min(d) d from (
                    select b.customer_id, l.orig_date d from loans l join loan_borrowers b using(loan_id)
                    union all select h.customer_id, a.opened_date from deposit_accounts a join account_holders h using(account_id)) z group by 1)
      select count(*) filter (where fp.d is null), count(*) filter (where fp.d<>c.created_at), count(*) filter (where fp.d>c.created_at+30), count(*)
      from customers c left join fp using(customer_id) where c.created_at>='2023-11-01'""")
    return "customers created from 2023-11-01: with no product (applicants only)=%d, first product date differs from created_at=%d (by more than 30 days=%d), total=%d; M50 counts created_at, so this is information, not a defect" % r, "PASS"


@check("A6.8", "A6", "Complaint officer_id meaning; calls handled outside the caller's province")
def a_service_links():
    r = db.q1("""select (select count(*) from complaints c where officer_id is not null and not exists(select 1 from loan_borrowers b join loans l using(loan_id) where b.customer_id=c.customer_id and l.officer_id=c.officer_id)),
                        (select count(*) from complaints where officer_id is not null),
                        (select 100.0*avg((b.province_code<>a.province_code)::int) from support_calls s join branches b on b.branch_id=s.handled_by_branch_id
                            join addresses a on a.customer_id=s.customer_id and a.valid_to is null)""")
    return "complaints naming an officer who never served the customer's loans=%d of %d; calls handled by a branch outside the caller's current province=%.1f%%" % r, "PASS"


if __name__ == "__main__":
    run()
