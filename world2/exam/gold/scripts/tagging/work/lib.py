"""Record sources and check queries for rule tagging (read-only)."""
import psycopg2

conn = psycopg2.connect(host="127.0.0.1", port=5433, dbname="world2", user="w2_reader")
conn.set_session(readonly=True, autocommit=True)


def q(sql):
    with conn.cursor() as c:
        c.execute(sql)
        return c.fetchall()


TEST = "(select customer_id from customers where email like '%@test.harbourline.ca')"

# Each record source: owner_type, owner_id, cls (classification customer), d (metric date),
# cur, amt, num (numerator flag for R25 checks), pop (population flag), plus product/officer/branch
LOAN_ATTR = """
  join loans l on l.loan_id = r.owner_id
  join loan_borrowers lbp on lbp.loan_id = l.loan_id and lbp.role='primary'
  left join officer_branch_history obh on obh.officer_id=l.officer_id and obh.valid_from<=l.orig_date
       and (obh.valid_to is null or obh.valid_to>l.orig_date)
"""

SOURCES = {
    # loan snapshot rows; extra: dpd, balance, collateral, modified
    "lsnap": """select 'loan' ot, s.loan_id owner_id, s.snapshot_date d, s.balance amt, s.days_past_due dpd,
                (s.balance>0) active,
                exists(select 1 from loan_collateral c where c.loan_id=s.loan_id) secured,
                exists(select 1 from loan_modifications m where m.loan_id=s.loan_id and m.mod_date<=s.snapshot_date) modified
                from loan_balance_snapshots s""",
    "orig": """select 'loan' ot, l.loan_id owner_id, l.orig_date d, l.principal amt, la.channel o_channel
              from loans l left join loan_applications la on la.application_id=l.application_id""",
    "pay": """select 'loan' ot, loan_id owner_id, paid_date d, amount amt, interest_part from loan_payments where status='posted'""",
    "inst": """select 'loan' ot, loan_id owner_id, due_date d, null::bigint amt, installment_no,
                (due_date <= date '2026-08-31') judged,
                not exists(select 1 from loan_payments p2 where p2.loan_id=p.loan_id and p2.installment_no=p.installment_no
                   and p2.status='posted' and p2.paid_date <= p.due_date + 30) missed,
                exists(select 1 from loan_payments p3 where p3.loan_id=p.loan_id and p3.installment_no=p.installment_no
                   and p3.status='posted' and p3.paid_date <= p.due_date + 5) ontime
               from (select distinct loan_id, installment_no, due_date from loan_payments) p""",
    "co": """select 'loan' ot, loan_id owner_id, charge_off_date d, amount amt from charge_offs""",
    "rec": """select 'loan' ot, loan_id owner_id, recovery_date d, amount amt from recoveries""",
    "accr": """select 'loan' ot, loan_id owner_id, accrual_month_end d, amount amt from interest_accruals""",
    "dsnap": """select 'acct' ot, account_id owner_id, snapshot_date d, balance amt, (status='open' and balance>0) active
                from deposit_balance_snapshots""",
    "dopen": """select 'acct' ot, account_id owner_id, opened_date d, null::bigint amt from deposit_accounts""",
    "txn": """select 'acct' ot, account_id owner_id, txn_date d, amount amt, direction from deposit_transactions where status='posted'""",
    "fee": """select case when source_type='loan' then 'loan' else 'acct' end ot, source_id owner_id, fee_date d, amount amt,
                currency_code fee_cur, fee_type from fees where status='charged' and not waived""",
    "app_recv": """select 'cust' ot, customer_id owner_id, received_date d, requested_amount amt, product_code a_prod, channel a_channel,
                 decision, currency_code a_cur from loan_applications""",
    "app_dec": """select 'cust' ot, customer_id owner_id, decision_date d, requested_amount amt, product_code a_prod, channel a_channel,
                 decision, currency_code a_cur, received_date,
                 (decision='approved' and exists(select 1 from loans l2 where l2.application_id=la.application_id and l2.orig_date<=date '2026-09-30')) pulled
                 from loan_applications la where decision_date is not null""",
    "call": """select 'cust' ot, customer_id owner_id, (call_ts)::date d, null::bigint amt, handled_by_branch_id c_branch, reason_code from support_calls""",
    "cmp": """select 'cust' ot, customer_id owner_id, opened_date d, null::bigint amt, resolved_date, category from complaints""",
    "cmp_res": """select 'cust' ot, customer_id owner_id, resolved_date d, null::bigint amt, opened_date, category,
                  (resolved_date-opened_date<=15) within15 from complaints where resolved_date is not null""",
    "cc": """select 'cust' ot, cc.customer_id owner_id, contact_date d, null::bigint amt, cc.campaign_id, cc.responded, cp.channel cp_channel,
               exists(select 1 from marketing_consents mc where mc.customer_id=cc.customer_id and mc.consent_given
                 and mc.valid_from<=cc.contact_date and (mc.valid_to is null or mc.valid_to>cc.contact_date)) consent
             from campaign_contacts cc join campaigns cp using(campaign_id)""",
}


def enriched(src, where_pre="true"):
    """Wrap a source with classification attributes."""
    return f"""
    select r.*,
      coalesce(l.product_code, da.product_code, r_prod) product_code,
      p.product_family,
      coalesce(r_cur, l.currency_code, da.currency_code) currency_code,
      l.officer_id,
      coalesce(obh.branch_id, da.branch_id, r_branch) branch,
      cls.cls_cust,
      (select a.province_code from addresses a where a.customer_id=cls.cls_cust and a.valid_to is null) region,
      (select s.segment from customer_segment_history s where s.customer_id=cls.cls_cust and s.valid_from<=r.d
         and (s.valid_to is null or s.valid_to>r.d)) segment,
      (select case when date_part('year', age(r.d, c.birth_date))<30 then 'u30'
                   when date_part('year', age(r.d, c.birth_date))<45 then '30-44'
                   when date_part('year', age(r.d, c.birth_date))<60 then '45-59' else '60+' end
         from customers c where c.customer_id=cls.cls_cust) ageband
    from (select x.*, {_extra_cols(src)} from ({SOURCES[src]}) x) r
    left join loans l on r.ot='loan' and l.loan_id=r.owner_id
    left join officer_branch_history obh on obh.officer_id=l.officer_id and obh.valid_from<=l.orig_date
         and (obh.valid_to is null or obh.valid_to>l.orig_date)
    left join deposit_accounts da on r.ot='acct' and da.account_id=r.owner_id
    cross join lateral (select case r.ot
         when 'loan' then (select customer_id from loan_borrowers b where b.loan_id=r.owner_id and b.role='primary')
         when 'acct' then (select customer_id from account_holders h where h.account_id=r.owner_id and h.role='primary')
         else r.owner_id end cls_cust) cls
    left join products p on p.product_code = coalesce(l.product_code, da.product_code, r_prod)
    where cls.cls_cust not in {TEST} and ({where_pre})
    """


def _extra_cols(src):
    prod = "x.a_prod" if src.startswith("app") else "null::text"
    cur = "x.a_cur" if src.startswith("app") else ("x.fee_cur" if src == "fee" else "null::text")
    br = "x.c_branch" if src == "call" else "null::int"
    return f"{prod} r_prod, {cur} r_cur, {br} r_branch"


CUST_BEHIND = """
  case r.ot when 'loan' then (select array_agg(customer_id) from loan_borrowers b where b.loan_id=r.owner_id)
            when 'acct' then (select array_agg(customer_id) from account_holders h where h.account_id=r.owner_id)
            else array[r.owner_id] end
"""


def check(src, where_pre, where, dims, num=None, pop=None, money=True):
    """Return dict: rows, min_cust, rows_lt10, usd_records, zero_num_rows, lt10_if_num_only."""
    dims_sql = ", ".join(dims) if dims else "'all'"
    num = num or "true"
    pop = pop or "true"
    sql = f"""
    with e as ({enriched(src, where_pre)}),
    f as (select e.*, ({num}) is true as isnum from e where ({where}) and ({pop})),
    fc as (select f.*, unnest({CUST_BEHIND.replace('r.', 'f.')}) cust from f)
    select concat_ws('|', {dims_sql}) as g, count(distinct cust) ncust,
       count(distinct cust) filter (where isnum) ncust_num,
       count(*) filter (where isnum) nnum,
       count(*) filter (where currency_code='USD') nusd
    from fc group by 1
    """
    rows = q(sql)
    out = {
        "rows": len(rows),
        "min_cust": min((r[1] for r in rows), default=None),
        "rows_lt10": sum(1 for r in rows if r[1] < 10),
        "usd": sum(r[4] for r in rows),
        "zero_num_rows": sum(1 for r in rows if r[3] == 0),
        "lt10_num_only": sum(1 for r in rows if r[2] < 10),
    }
    return out


def active_cust_sql(D, loans=True, deps=True):
    parts = []
    if loans:
        parts.append(f"""select b.customer_id, l.product_code from loan_balance_snapshots s join loans l using(loan_id)
            join loan_borrowers b on b.loan_id=s.loan_id where s.snapshot_date=date '{D}' and s.balance>0""")
    if deps:
        parts.append(f"""select h.customer_id, a.product_code from deposit_balance_snapshots s join deposit_accounts a using(account_id)
            join account_holders h on h.account_id=s.account_id where s.snapshot_date=date '{D}' and s.status='open' and s.balance>0""")
    return " union ".join(parts)


def cust_dims(D):
    return f"""
      (select a.province_code from addresses a where a.customer_id=x.customer_id and a.valid_to is null) region,
      (select s.segment from customer_segment_history s where s.customer_id=x.customer_id and s.valid_from<=date '{D}'
         and (s.valid_to is null or s.valid_to>date '{D}')) segment,
      (select case when date_part('year', age(date '{D}', c.birth_date))<30 then 'u30'
                   when date_part('year', age(date '{D}', c.birth_date))<45 then '30-44'
                   when date_part('year', age(date '{D}', c.birth_date))<60 then '45-59' else '60+' end
         from customers c where c.customer_id=x.customer_id) ageband"""


def cust_count_check(D, dims, loans=True, deps=True, multi=False):
    dims_sql = ", ".join(dims) if dims else "'all'"
    having = "having count(distinct product_code)>=2" if multi else ""
    sql = f"""
    with ac as ({active_cust_sql(D, loans, deps)}),
    x as (select customer_id, product_code from ac where customer_id not in {TEST}),
    y as (select x.*, {cust_dims(D)} from x),
    z as (select customer_id, region, segment, ageband {', product_code' if 'product_code' in dims else ''}
          from y group by customer_id, region, segment, ageband {', product_code' if 'product_code' in dims else ''}
          {having if 'product_code' not in dims else ''})
    select concat_ws('|', {dims_sql}) g, count(distinct customer_id) from z group by 1"""
    rows = q(sql)
    return {"rows": len(rows), "min_cust": min(r[1] for r in rows), "rows_lt10": sum(1 for r in rows if r[1] < 10)}
