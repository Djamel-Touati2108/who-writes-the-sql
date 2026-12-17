"""E123-E128 year-over-year (addendum E1)."""
from build import mk, DIMCOL, lit
from facts import with_fact
P = []
n = [0]
def nid():
    n[0] += 1; return f'D{n[0]:02d}'

def yoy(eid, cube, measure, fact, valexpr, fact_where, kind, spec, dims=(), filters=(), desc='', hold=False):
    """kind: snap | cal | day | fiscal. valexpr aggregates a fact into the base metric for one period+group."""
    dcols = [DIMCOL[d] for d in dims]
    fw = [fact_where] if fact_where else []
    cf = []
    for dim, vals in filters:
        fw.append(f"{DIMCOL[dim]} IN ({','.join(lit(v) for v in vals)})")
        cf.append({'member': f'{cube}.{dim}', 'operator': 'equals', 'values': vals})
    if kind == 'snap':
        pexpr = 'dt'; earlier = "(date_trunc('month', c.p) - INTERVAL '1 year' + INTERVAL '1 month' - INTERVAL '1 day')::date"
    elif kind == 'cal':
        pexpr = f"date_trunc('{spec['gran']}', dt)::date"; earlier = "(c.p - INTERVAL '1 year')::date"
    elif kind == 'day':
        pexpr = 'dt'; earlier = "(c.p - INTERVAL '1 year')::date"
    if kind == 'fiscal':
        fds = spec['fiscal']
        pcols = [f'fc.{x} AS {x}' for x in fds]
        join = ' JOIN fiscal_calendar fc ON fc.calendar_date=dt'
        pk = list(fds)
        econd = ' AND '.join(['e.fiscal_year = c.fiscal_year - 1'] + [f'e.{x} = c.{x}' for x in fds if x != 'fiscal_year'])
        cwhere = f"c.fiscal_year IN ({','.join(str(x) for x in spec['fy'])})" if 'fy' in spec else 'TRUE'
        keys = [(f'{cube}.{x}', x, 'str') for x in fds]
        cq_t = {'dimensions': [f'{cube}.{x}' for x in fds], 'timeDimensions': []}
        if 'fy' in spec:
            cf.append({'member': f'{cube}.fiscal_year', 'operator': 'equals', 'values': [str(x) for x in spec['fy']]})
    else:
        pcols = [f'{pexpr} AS p']; join = ''; pk = ['p']
        econd = f'e.p = {earlier}'
        a, b = spec['range']
        cwhere = f"c.p BETWEEN DATE '{a}' AND DATE '{b}'"
        tdim = 'report_day' if kind == 'day' else 'report_date'
        gran = 'day' if kind == 'day' else spec.get('gran')
        td = {'dimension': f'{cube}.{tdim}', 'dateRange': [a, b]}
        if gran: td['granularity'] = gran
        keys = [(f'{cube}.{tdim}.{gran}', 'p', 'date')] if gran else []
        cq_t = {'dimensions': [], 'timeDimensions': [td]}
    keys += [(f'{cube}.{d}', d, 'str') for d in dims]
    dsel = ''.join(f', {c} AS {d}' for c, d in zip(dcols, dims))
    dg = ''.join(f', {d}' for d in dims)
    dj = ''.join(f' AND e.{d} IS NOT DISTINCT FROM c.{d}' for d in dims)
    sql = with_fact(fact) + f""", v AS (
  SELECT {', '.join(pcols)}{dsel}, {valexpr} AS val FROM {fact}{join}
  {('WHERE ' + ' AND '.join(fw)) if fw else ''}
  GROUP BY {', '.join(pk)}{dg})
SELECT {', '.join(("date_trunc('month', c.p)::date AS p" if (kind == 'snap' and x == 'p') else 'c.' + x + ' AS ' + x) for x in pk)}{''.join(f', c.{d} AS {d}' for d in dims)},
       c.val AS cur, e.val AS ear, CASE WHEN e.val <> 0 THEN 100.0*(c.val - e.val)/e.val END AS chg
FROM v c JOIN v e ON {econd}{dj}
WHERE {cwhere}"""
    cq = {'measures': [f'{cube}.{measure}', f'{cube}.current_value', f'{cube}.earlier_value'],
          'dimensions': cq_t['dimensions'] + [f'{cube}.{d}' for d in dims], 'timeDimensions': cq_t['timeDimensions'],
          'filters': cf, 'limit': 50000}
    vt = 'count' if hold else 'money'
    vals = [(f'{cube}.{measure}', 'chg', 'pct'), (f'{cube}.current_value', 'cur', vt), (f'{cube}.earlier_value', 'ear', vt)]
    pr = mk(nid(), [eid], f'{eid} {desc}', cq, sql, keys, vals); pr['primary'] = [0]; P.append(pr)

# E123 outstanding loan balance YoY (snapshot)
LB = ('E123', 'ext_yoy_outstanding_loan_balance', 'e123_outstanding_loan_balance_year_over_year_change', 'loansnap', 'SUM(bal)', None)
yoy(*LB, 'snap', {'range': ('2025-02-28', '2025-02-28')}, desc='2025-02-28 vs leap day 2024-02-29')
yoy(*LB, 'snap', {'gran': 'month', 'range': ('2024-09-01', '2025-01-31')}, desc='per month-end Sep 2024-Jan 2025 (first comparable 2024-11-30; earlier dates refused)')
yoy(*LB, 'snap', {'range': ('2026-09-30', '2026-09-30')}, ['product_code'], desc='2026-09-30 vs 2025-09-30 by product')
yoy(*LB, 'snap', {'range': ('2025-12-31', '2025-12-31')}, ['segment', 'currency_code'], desc='2025-12-31 by segment (each date own segment) x currency')
yoy(*LB, 'snap', {'range': ('2026-02-28', '2026-02-28')}, ['officer_id'], desc='2026-02-28 by officer (officers absent a year earlier -> no row)')
# E124 new loan volume YoY
NV = ('E124', 'ext_yoy_new_loan_volume', 'e124_new_loan_volume_year_over_year_change', 'newloan', 'SUM(prin)', None)
yoy(*NV, 'cal', {'gran': 'year', 'range': ('2024-01-01', '2026-12-31')}, desc='calendar years (2024 vs Nov-Dec 2023 only; 2026 Jan-Sep vs full 2025, untrimmed)')
yoy(*NV, 'cal', {'gran': 'month', 'range': ('2024-10-01', '2025-03-31')}, ['application_channel'], desc='by month x channel (Oct 2024 vs Oct 2023: earlier has no data -> no row)')
yoy(*NV, 'fiscal', {'fiscal': ['fiscal_year']}, desc='fiscal years (FY2025 vs FY2024 from 2023-11-01; FY2026 incomplete)')
yoy(*NV, 'fiscal', {'fiscal': ['fiscal_year', 'fiscal_quarter'], 'fy': [2025]}, ['product_code'], desc='FY2025 quarters vs FY2024 quarters (Q4 14 vs 13 weeks) x product')
yoy(*NV, 'day', {'range': ('2025-02-26', '2025-03-02')}, desc='by day around 2025-02-28 / 03-01 vs 2024 (2024-02-29 not compared)')
yoy(*NV, 'cal', {'gran': 'quarter', 'range': ('2024-10-01', '2026-09-30')}, ['region_code'], desc='by quarter x region')
# E125 collections YoY
CO = ('E125', 'ext_yoy_collections', 'e125_collections_year_over_year_change', 'pay', 'SUM(amt)', None)
yoy(*CO, 'cal', {'gran': 'month', 'range': ('2024-11-01', '2025-02-28')}, desc='by month (Feb 2025 vs Feb 2024 incl. leap day)')
yoy(*CO, 'fiscal', {'fiscal': ['fiscal_year', 'fiscal_period'], 'fy': [2025, 2026]}, desc='fiscal periods FY2025-26 vs previous year (P1 FY2024 incomplete, P12 FY2026 incomplete)')
yoy(*CO, 'day', {'range': ('2026-02-27', '2026-03-02')}, ['currency_code'], desc='by day x currency (rate on each date)')
yoy(*CO, 'cal', {'gran': 'year', 'range': ('2025-01-01', '2026-12-31')}, ['age_band', 'segment'], desc='by year x age band x segment (classified on each record date)')
yoy(*CO, 'fiscal', {'fiscal': ['fiscal_year', 'fiscal_quarter']}, ['branch_id'], desc='fiscal quarters x branch')
# E126 interest income YoY
II = ('E126', 'ext_yoy_interest_income', 'e126_interest_income_year_over_year_change', 'ia', 'SUM(amt)', None)
yoy(*II, 'cal', {'gran': 'month', 'range': ('2024-11-01', '2025-03-31')}, desc='by month (first comparable Nov 2024)')
yoy(*II, 'cal', {'gran': 'quarter', 'range': ('2024-01-01', '2026-12-31')}, ['product_code'], desc='by quarter x product (Q4 2024 vs Q4 2023 Nov-Dec only)')
yoy(*II, 'cal', {'gran': 'year', 'range': ('2024-01-01', '2026-12-31')}, ['currency_code'], desc='by year x currency')
# E127 deposit balance YoY
DB = ('E127', 'ext_yoy_deposit_balance', 'e127_deposit_balance_year_over_year_change', 'dsnap', 'SUM(bal)', None)
yoy(*DB, 'snap', {'range': ('2025-02-28', '2025-02-28')}, desc='2025-02-28 vs 2024-02-29')
yoy(*DB, 'snap', {'gran': 'month', 'range': ('2024-10-01', '2026-09-30')}, desc='per month-end Oct 2024-Sep 2026')
yoy(*DB, 'snap', {'range': ('2026-06-30', '2026-06-30')}, ['branch_id', 'product_code'], desc='2026-06-30 by account branch x product')
yoy(*DB, 'snap', {'range': ('2025-09-30', '2025-09-30')}, ['region_code', 'age_band'], desc='2025-09-30 by region x age band')
# E128 active customers YoY
AC = ('E128', 'ext_yoy_active_customers', 'e128_active_customers_year_over_year_change', 'hold', 'COUNT(DISTINCT cust)', None)
yoy(*AC, 'snap', {'range': ('2025-02-28', '2025-02-28')}, desc='2025-02-28 vs 2024-02-29', hold=True)
yoy(*AC, 'snap', {'gran': 'month', 'range': ('2024-10-01', '2025-03-31')}, ['segment'], desc='per month-end x segment on each date', hold=True)
yoy(*AC, 'snap', {'range': ('2026-09-30', '2026-09-30')}, ['product_code'], desc='2026-09-30 by product (per R11, each product held)', hold=True)
yoy(*AC, 'snap', {'range': ('2025-11-30', '2025-11-30')}, ['region_code', 'age_band'], desc='2025-11-30 by region x age band', hold=True)
PROBES = P
