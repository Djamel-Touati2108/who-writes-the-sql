"""E129-E140: primary-only, medians and ratios."""
from build import simple, mk, DIMCOL, lit
from facts import with_fact
P = []
n = [0]
def nid():
    n[0] += 1; return f'E{n[0]:02d}'

def tspec(cube, tdim, spec, col='dt'):
    if spec[0] == 'eq':
        return [{'dimension': f'{cube}.{tdim}', 'dateRange': [spec[1], spec[1]]}], f"{col} = DATE '{spec[1]}'", [], None
    return ([{'dimension': f'{cube}.{tdim}', 'granularity': 'month', 'dateRange': [spec[1], spec[2]]}],
            f"{col} BETWEEN DATE '{spec[1]}' AND DATE '{spec[2]}'", [(f'{cube}.{tdim}.month', 'mstart', 'date')],
            f"date_trunc('month',{col})::date")

# ---- E129-E131 primary-only counts ----
def prim(eid, cube, measure, kindcond, spec, dims, desc):
    tds, w, tk, tg = tspec(cube, 'snapshot_date', spec)
    g = ([f"{tg} AS mstart"] if tg else []) + [f"{DIMCOL[d]} AS {d}" for d in dims]
    gb = (['mstart'] if tg else []) + list(dims)
    sql = with_fact('hold') + f"SELECT {', '.join(g + ['COUNT(DISTINCT cust) AS v0'])} FROM hold WHERE role='primary' AND {kindcond} AND {w}" + \
          (f" GROUP BY {', '.join(gb)}" if gb else '')
    cq = {'measures': [f'{cube}.{measure}'], 'dimensions': [f'{cube}.{d}' for d in dims], 'timeDimensions': tds, 'limit': 50000}
    P.append(mk(nid(), [eid], f'{eid} {desc}', cq, sql, tk + [(f'{cube}.{d}', d, 'str') for d in dims], [(f'{cube}.{measure}', 'v0', 'count')]))

B = ('E129', 'ext_primary_borrowers', 'e129_active_primary_borrowers', "kind='L'")
prim(*B, ('eq', '2025-02-28'), [], '2025-02-28 total (co-borrowers excluded unless primary on an active loan)')
prim(*B, ('eq', '2025-02-28'), ['age_band'], '2025-02-28 by own age band')
prim(*B, ('eq', '2026-09-30'), ['product_code'], '2026-09-30 by product of loans held as primary')
prim(*B, ('month', '2024-01-01', '2024-03-31'), ['region_code', 'segment'], 'per month-end x own region x segment')
prim(*B, ('eq', '2024-02-29'), ['officer_id'], 'leap day by officer of loans held as primary')
prim(*B, ('eq', '2025-06-30'), ['currency_code', 'branch_id'], '2025-06-30 by currency x branch')
D = ('E130', 'ext_primary_depositors', 'e130_primary_depositors', "kind='D'")
prim(*D, ('eq', '2025-02-28'), [], '2025-02-28 total (joint holders excluded unless primary)')
prim(*D, ('eq', '2026-09-30'), ['product_code'], '2026-09-30 by deposit product held as primary')
prim(*D, ('month', '2023-11-01', '2024-02-29'), ['currency_code'], 'per month-end x currency')
prim(*D, ('eq', '2025-12-31'), ['branch_id', 'segment'], '2025-12-31 by account branch x segment')
A = ('E131', 'ext_active_primary_customers', 'e131_active_primary_customers', "TRUE")
prim(*A, ('eq', '2025-02-28'), [], '2025-02-28 total (primary on active loan or active deposit account)')
prim(*A, ('eq', '2025-02-28'), ['segment', 'age_band'], '2025-02-28 by segment x age band')
prim(*A, ('month', '2026-06-01', '2026-09-30'), ['product_code'], 'per month-end by product held as primary')
prim(*A, ('eq', '2023-11-30'), ['region_code', 'product_family'], '2023-11-30 by region x product family')

# ---- E132 median new loan size ----
for t, dims, d in [
    ({'range': ('2025-01-01', '2025-12-31')}, [], '2025 total'),
    ({'gran': 'month', 'range': ('2023-10-01', '2024-03-31')}, ['currency_code'], 'by month x currency (USD at orig_date rate; even counts average two middle values)'),
    ({'fiscal': ['fiscal_year']}, ['product_code'], 'by fiscal year x product'),
    ({'gran': 'day', 'range': ('2024-02-28', '2024-03-01')}, ['application_channel'], 'by day around leap day x channel'),
    ({'gran': 'quarter', 'range': ('2026-01-01', '2026-12-31')}, ['segment', 'age_band'], 'by quarter 2026 x segment x age band')]:
    P.append(simple(nid(), ['E132'], f'E132 median new loan size: {d}', 'ext_new_loans_median',
        [('e132_median_new_loan_size', 'money')], 'orig_date', t, 'newloan', None,
        ['percentile_cont(0.5) WITHIN GROUP (ORDER BY prin)'], dims))
# ---- E133 median deposit balance ----
for t, dims, d in [
    ({'range': ('2025-02-28', '2025-02-28')}, [], '2025-02-28 total'),
    ({'gran': 'month', 'range': ('2024-01-01', '2024-03-31')}, ['product_code'], 'per month-end x product'),
    ({'range': ('2026-09-30', '2026-09-30')}, ['currency_code', 'segment'], '2026-09-30 x currency x segment'),
    ({'range': ('2025-07-31', '2025-07-31')}, ['branch_id'], '2025-07-31 by account branch'),
    ({'range': ('2023-11-30', '2023-11-30')}, ['region_code', 'age_band'], '2023-11-30 by region x age band')]:
    P.append(simple(nid(), ['E133'], f'E133 median deposit balance (active accounts): {d}', 'ext_active_deposit_accounts',
        [('e133_median_deposit_balance', 'money')], 'snapshot_date', t, 'dsnap', 'active',
        ['percentile_cont(0.5) WITHIN GROUP (ORDER BY bal)'], dims))

# ---- month ratios E134, E136, E140 over M49 at month-end; E137 over M02 ----
def month_ratio(eid, cube, measure, numfact, numval, numwhere, denfact, denval, denwhere, months, dims, mult, vt, desc, numdt='dt'):
    a, b = months
    dsel = ''.join(f', {DIMCOL[d]} AS {d}' for d in dims)
    dg = ''.join(f', {d}' for d in dims)
    dj = ''.join(f' AND nn.{d} IS NOT DISTINCT FROM dd.{d}' for d in dims)
    sql = with_fact(*sorted({numfact, denfact})) + f""",
nn AS (SELECT date_trunc('month', {numdt})::date AS mstart{dsel}, {numval} AS num FROM {numfact}
       WHERE {numdt} BETWEEN DATE '{a}' AND (DATE '{b}' + INTERVAL '1 month' - INTERVAL '1 day')::date {('AND ' + numwhere) if numwhere else ''} GROUP BY mstart{dg}),
dd AS (SELECT date_trunc('month', dt)::date AS mstart{dsel}, {denval} AS den FROM {denfact}
       WHERE dt BETWEEN DATE '{a}' AND (DATE '{b}' + INTERVAL '1 month' - INTERVAL '1 day')::date {('AND ' + denwhere) if denwhere else ''} GROUP BY mstart{dg})
SELECT dd.mstart{''.join(f', dd.{d}' for d in dims)}, COALESCE(nn.num,0) AS num, dd.den,
       {mult}*COALESCE(nn.num,0)::numeric/dd.den AS v0
FROM dd LEFT JOIN nn ON nn.mstart=dd.mstart{dj}"""
    cq = {'measures': [f'{cube}.{measure}'], 'dimensions': [f'{cube}.{d}' for d in dims],
          'timeDimensions': [{'dimension': f'{cube}.period_date', 'granularity': 'month', 'dateRange': [a, (b)]}], 'limit': 50000}
    keys = [(f'{cube}.period_date.month', 'mstart', 'date')] + [(f'{cube}.{d}', d, 'str') for d in dims]
    P.append(mk(nid(), [eid], f'{eid} {desc}', cq, sql, keys, [(f'{cube}.{measure}', 'v0', vt)]))

def m49(eid, cube, measure, numfact, numval, numwhere, months, dims, mult, vt, desc):
    month_ratio(eid, cube, measure, numfact, numval, numwhere, 'hold', 'COUNT(DISTINCT cust)', None, months, dims, mult, vt, desc)

AP = ('E134', 'ext_applications_per_1000_active_customers', 'e134_applications_per_1000_active_customers', 'apprecv', 'COUNT(*)', None)
m49(*AP, ('2024-01-01', '2024-06-30'), [], 1000.0, 'ratio', 'by month H1 2024')
m49(*AP, ('2026-07-01', '2026-09-30'), ['region_code'], 1000.0, 'ratio', 'by month x region (applicant region vs customer region)')
m49(*AP, ('2025-01-01', '2025-03-31'), ['segment'], 1000.0, 'ratio', 'by month x segment (received_date vs month-end segment)')
m49(*AP, ('2023-11-01', '2023-12-31'), ['region_code', 'segment'], 1000.0, 'ratio', 'by month x region x segment (0 where no applications)')
FE = ('E136', 'ext_net_fee_income_per_active_customer', 'e136_net_fee_income_per_active_customer', 'fee', 'SUM(amt)', None)
m49(*FE, ('2024-01-01', '2024-04-30'), [], 1.0, 'money', 'by month')
m49(*FE, ('2025-10-01', '2025-12-31'), ['segment'], 1.0, 'money', 'by month x segment (fee via primary of source, on fee_date)')
m49(*FE, ('2026-09-01', '2026-09-30'), ['region_code', 'age_band'], 1.0, 'money', 'Sep 2026 x region x age band')
CP = ('E140', 'ext_complaints_per_1000_active_customers', 'e140_complaints_per_1000_active_customers', 'cmp', 'COUNT(*)', None)
m49(*CP, ('2024-01-01', '2024-12-31'), [], 1000.0, 'ratio', 'by month 2024')
m49(*CP, ('2025-04-01', '2025-06-30'), ['age_band'], 1000.0, 'ratio', 'by month x age band')
m49(*CP, ('2026-08-01', '2026-09-30'), ['region_code', 'segment'], 1000.0, 'ratio', 'by month x region x segment (0 where no complaints)')
# E137 interest per active loan: both parts at the month-end, classified by primary customer
for months, dims, d in [(('2024-01-01', '2024-06-30'), [], 'by month H1 2024'),
                        (('2025-01-01', '2025-03-31'), ['product_code', 'currency_code'], 'by month x product x currency'),
                        (('2026-09-01', '2026-09-30'), ['officer_id'], 'Sep 2026 by officer (loans closed in month accrue but are not active)'),
                        (('2023-11-01', '2023-12-31'), ['segment', 'age_band'], 'Nov-Dec 2023 x segment x age band')]:
    month_ratio('E137', 'ext_interest_income_per_active_loan', 'e137_interest_income_per_active_loan', 'ia', 'SUM(amt)', None,
                'loansnap', 'COUNT(*) FILTER (WHERE active)', None, months, dims, 1.0, 'money', d)

# ---- E135 collections / scheduled due ----
def e135(time, dims, desc):
    cube = 'ext_collections_vs_scheduled'
    from build import time_parts, FYF
    tds, cdims, groups, where, keys, join = time_parts(cube, 'event_date', time)
    fyf = list(FYF)
    gsel = [f"{g} AS {a}" for g, a in groups] + [f"{DIMCOL[d]} AS {d}" for d in dims]
    gb = [a for _, a in groups] + list(dims)
    w = ' AND '.join(where) if where else 'TRUE'
    jk = [a for _, a in groups] + list(dims)
    on = ' AND '.join(f'pp.{k} IS NOT DISTINCT FROM ss.{k}' for k in jk) or 'TRUE'
    sel = ', '.join(f'ss.{k}' for k in jk)
    sql = with_fact('pay', 'sched') + f""",
pp AS (SELECT {', '.join(gsel + ['SUM(amt) AS num'])} FROM pay{join} WHERE {w} {('GROUP BY ' + ', '.join(gb)) if gb else ''}),
ss AS (SELECT {', '.join(gsel + ['SUM(sched) AS den'])} FROM sched{join} WHERE {w} {('GROUP BY ' + ', '.join(gb)) if gb else ''})
SELECT {sel}{', ' if sel else ''}COALESCE(pp.num,0) AS num, ss.den, 100.0*COALESCE(pp.num,0)/NULLIF(ss.den,0) AS v0
FROM ss LEFT JOIN pp ON {on}"""
    cq = {'measures': [f'{cube}.e135_collections_as_a_share_of_scheduled_amount_due'], 'dimensions': cdims + [f'{cube}.{d}' for d in dims],
          'timeDimensions': tds, 'filters': fyf, 'limit': 50000}
    keys = keys + [(f'{cube}.{d}', d, 'str') for d in dims]
    P.append(mk(nid(), ['E135'], f'E135 {desc}', cq, sql, keys, [(f'{cube}.e135_collections_as_a_share_of_scheduled_amount_due', 'v0', 'pct')]))
e135({'gran': 'month', 'range': ('2024-01-01', '2024-06-30')}, [], 'by month H1 2024')
e135({'range': ('2025-01-01', '2025-12-31')}, ['product_code'], '2025 by product')
e135({'fiscal': ['fiscal_year', 'fiscal_quarter']}, [], 'by fiscal quarter')
e135({'gran': 'day', 'range': ('2025-03-01', '2025-03-10')}, [], 'by day (days with payments but no installments due have no row)')
e135({'gran': 'month', 'range': ('2023-11-01', '2023-12-31')}, ['currency_code', 'segment'], 'Nov-Dec 2023 x currency x segment (each part on own date)')
e135({'gran': 'quarter', 'range': ('2026-01-01', '2026-12-31')}, ['branch_id'], 'by quarter 2026 x branch')

# ---- E138 deposit balance per depositor, E139 active loans per active borrower (same snapshot date) ----
def snap_ratio(eid, cube, measure, numfact, numval, numwhere, denval, denwhere, spec, dims, vt, desc):
    tds, w, tk, tg = tspec(cube, 'snapshot_date', spec)
    dsel = ''.join(f', {DIMCOL[d]} AS {d}' for d in dims)
    dg = ''.join(f', {d}' for d in dims)
    dj = ''.join(f' AND nn.{d} IS NOT DISTINCT FROM dd.{d}' for d in dims)
    sql = with_fact(numfact, 'hold') + f""",
nn AS (SELECT dt{dsel}, {numval} AS num FROM {numfact} WHERE {w} {('AND ' + numwhere) if numwhere else ''} GROUP BY dt{dg}),
dd AS (SELECT dt{dsel}, COUNT(DISTINCT cust) AS den FROM hold WHERE {w} AND {denwhere} GROUP BY dt{dg})
SELECT date_trunc('month', dd.dt)::date AS mstart{''.join(f', dd.{d}' for d in dims)}, COALESCE(nn.num,0)::numeric/dd.den AS v0
FROM dd LEFT JOIN nn ON nn.dt=dd.dt{dj}"""
    cq = {'measures': [f'{cube}.{measure}'], 'dimensions': [f'{cube}.{d}' for d in dims], 'timeDimensions': tds, 'limit': 50000}
    P.append(mk(nid(), [eid], f'{eid} {desc}', cq, sql, tk + [(f'{cube}.{d}', d, 'str') for d in dims], [(f'{cube}.{measure}', 'v0', vt)]))

DP = ('E138', 'ext_deposit_balance_per_depositor', 'e138_deposit_balance_per_depositor', 'dsnap', 'SUM(bal)', None, None, "kind='D'")
snap_ratio(*DP, ('eq', '2025-02-28'), [], 'money', '2025-02-28 total (balance incl. dormant / depositors on active accounts)')
snap_ratio(*DP, ('month', '2024-01-01', '2024-03-31'), ['product_code'], 'money', 'per month-end x product')
snap_ratio(*DP, ('eq', '2026-09-30'), ['region_code', 'segment'], 'money', '2026-09-30 x region x segment (num by primary holder, den by own)')
snap_ratio(*DP, ('eq', '2025-05-31'), ['branch_id', 'currency_code'], 'money', '2025-05-31 x branch x currency')
LB = ('E139', 'ext_loans_per_active_borrower', 'e139_active_loans_per_active_borrower', 'loansnap', 'COUNT(*) FILTER (WHERE active)', None, None, "kind='L'")
snap_ratio(*LB, ('eq', '2025-02-28'), [], 'ratio', '2025-02-28 total')
snap_ratio(*LB, ('month', '2024-01-01', '2024-03-31'), ['product_code'], 'ratio', 'per month-end x product')
snap_ratio(*LB, ('eq', '2026-09-30'), ['age_band'], 'ratio', '2026-09-30 x age band (num by primary, den by own)')
snap_ratio(*LB, ('eq', '2025-08-31'), ['officer_id'], 'ratio', '2025-08-31 by officer')
PROBES = P
