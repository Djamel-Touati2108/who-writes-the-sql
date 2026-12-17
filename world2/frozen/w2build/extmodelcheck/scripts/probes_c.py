"""E069-E122: deposit product, segment, dpd threshold and channel versions."""
from build import simple, mk, lit
from facts import with_fact
P = []
M, C, PCT = 'money', 'count', 'pct'
n = [0]
def nid():
    n[0] += 1; return f'C{n[0]:02d}'

# deposit product snapshots E069-E074
DS = {'CHQ':(69,72),'SAV':(70,73),'GIC':(71,74)}
for prod, t, dims, d in [
    ('CHQ', {'range':('2025-02-28','2025-02-28')}, ['segment'], '2025-02-28 by segment'),
    ('SAV', {'gran':'month','range':('2024-01-01','2024-04-30')}, [], 'per month-end Jan-Apr 2024 (incl. leap day)'),
    ('GIC', {'range':('2026-09-30','2026-09-30')}, ['currency_code'], '2026-09-30 by currency'),
    ('CHQ', {'range':('2023-11-30','2023-11-30')}, ['branch_id'], '2023-11-30 by account branch'),
    ('SAV', {'range':('2025-08-31','2025-08-31')}, ['region_code','age_band'], '2025-08-31 by region x age band'),
    ('GIC', {'gran':'month','range':('2025-11-01','2026-02-28')}, ['segment'], 'per month-end x segment')]:
    a, b = DS[prod]; p = prod.lower()
    P.append(simple(nid(), [f'E{a:03d}', f'E{b:03d}'], f'{prod} deposit balance and active accounts: {d}', f'ext_deposit_snapshots_{p}',
        [(f'e{a:03d}_deposit_balance_{p}', M), (f'e{b:03d}_active_deposit_accounts_{p}', C)], 'snapshot_date', t, 'dsnap',
        f"product_code='{prod}'", ['SUM(bal)', 'COUNT(*) FILTER (WHERE active)'], dims))

# new deposit accounts E075-E077
for prod, num, t, dims, d in [
    ('CHQ', 75, {'gran':'month','range':('2023-09-01','2024-02-29')}, [], 'by month Sep 2023-Feb 2024 (pre-data opened_dates excluded, R4)'),
    ('SAV', 76, {'fiscal':['fiscal_year','fiscal_quarter']}, ['currency_code'], 'by fiscal quarter x currency'),
    ('GIC', 77, {'range':('2025-01-01','2025-12-31')}, ['segment','age_band'], '2025 by segment x age band on opened_date'),
    ('CHQ', 75, {'gran':'day','range':('2024-02-28','2024-03-01')}, ['branch_id'], 'by day around leap day x branch')]:
    p = prod.lower()
    P.append(simple(nid(), [f'E{num:03d}'], f'New {prod} accounts: {d}', f'ext_new_deposit_accounts_{p}',
        [(f'e{num:03d}_new_deposit_accounts_{p}', C)], 'opened_date', t, 'dopen', f"product_code='{prod}'", ['COUNT(*)'], dims))

# deposit inflows/outflows by product E078-E083
for prod, num, dirn, nm, t, dims, d in [
    ('CHQ', 78, 'credit', 'inflows', {'gran':'month','range':('2024-10-01','2024-12-31')}, [], 'by month Q4 2024'),
    ('SAV', 79, 'credit', 'inflows', {'fiscal':['fiscal_year']}, ['segment'], 'by fiscal year x segment (interest credits included)'),
    ('GIC', 80, 'credit', 'inflows', {'range':('2026-01-01','2026-09-30')}, ['region_code'], '2026 YTD by region'),
    ('CHQ', 81, 'debit', 'outflows', {'gran':'quarter','range':('2025-01-01','2025-12-31')}, ['currency_code'], 'by quarter 2025 x currency'),
    ('SAV', 82, 'debit', 'outflows', {'gran':'day','range':('2024-02-28','2024-03-01')}, [], 'by day around leap day'),
    ('GIC', 83, 'debit', 'outflows', {'gran':'year','range':('2023-01-01','2026-12-31')}, ['branch_id'], 'by year x branch')]:
    p = prod.lower()
    P.append(simple(nid(), [f'E{num:03d}'], f'Deposit {nm} {prod}: {d}', f'ext_deposit_{nm}_{p}',
        [(f'e{num:03d}_deposit_{nm}_{p}', M)], 'txn_date', t, 'dtxn', f"product_code='{prod}' AND direction='{dirn}'", ['SUM(amt)'], dims))

# segment versions: loan balance E084-E087
for seg, num, t, dims, d in [
    ('retail', 84, {'range':('2025-02-28','2025-02-28')}, ['product_code'], '2025-02-28 by product'),
    ('premier', 85, {'gran':'month','range':('2024-01-01','2024-03-31')}, ['currency_code'], 'per month-end x currency'),
    ('private', 86, {'range':('2026-09-30','2026-09-30')}, ['region_code'], '2026-09-30 by region'),
    ('small_business', 87, {'range':('2024-12-31','2024-12-31')}, ['age_band','branch_id'], '2024-12-31 by age band x branch')]:
    P.append(simple(nid(), [f'E{num:03d}'], f'Loan balance, {seg}: {d}', f'ext_loan_snapshots_{seg}',
        [(f'e{num:03d}_outstanding_loan_balance_{seg}', M)], 'snapshot_date', t, 'loansnap', f"segment='{seg}'", ['SUM(bal)'], dims))

# segment versions: new loans E088-E095
for seg, a, b, t, dims, d in [
    ('retail', 88, 92, {'gran':'month','range':('2023-10-01','2024-01-31')}, [], 'by month Oct 2023-Jan 2024'),
    ('premier', 89, 93, {'fiscal':['fiscal_year']}, ['application_channel'], 'by fiscal year x channel'),
    ('private', 90, 94, {'range':('2025-01-01','2025-12-31')}, ['product_code'], '2025 by product'),
    ('small_business', 91, 95, {'gran':'quarter','range':('2024-01-01','2024-12-31')}, ['currency_code'], 'by quarter 2024 x currency'),
    ('retail', 88, 92, {'range':('2026-07-01','2026-09-30')}, ['officer_id'], '2026 Q3 by officer')]:
    P.append(simple(nid(), [f'E{a:03d}', f'E{b:03d}'], f'New loans and volume, {seg}: {d}', f'ext_new_loans_{seg}',
        [(f'e{a:03d}_new_loans_{seg}', C), (f'e{b:03d}_new_loan_volume_{seg}', M)], 'orig_date', t, 'newloan',
        f"segment='{seg}'", ['COUNT(*)', 'SUM(prin)'], dims))

# segment versions: approval rate E096-E099
for seg, num, t, dims, d in [
    ('retail', 96, {'gran':'month','range':('2025-01-01','2025-06-30')}, [], 'by month H1 2025'),
    ('premier', 97, {'fiscal':['fiscal_year','fiscal_quarter']}, [], 'by fiscal quarter'),
    ('private', 98, {'range':('2024-01-01','2024-12-31')}, ['channel'], '2024 by channel'),
    ('small_business', 99, {'gran':'year','range':('2023-01-01','2026-12-31')}, ['product_code'], 'by year x product')]:
    P.append(simple(nid(), [f'E{num:03d}'], f'Approval rate, {seg} (segment on decision_date): {d}', f'ext_applications_decided_{seg}',
        [(f'e{num:03d}_approval_rate_{seg}', PCT)], 'decision_date', t, 'appdec', f"segment='{seg}'",
        ["100.0*COUNT(*) FILTER (WHERE decision='approved')/COUNT(*)"], dims))

# segment versions: active customers and multi-product customers E100-E107 (customer's own segment on the date)
def actcust(pid, seg, a, b, date_spec, dims, d):
    cube = f'ext_active_customers_{seg}'
    if date_spec[0] == 'eq':
        tds = [{'dimension': f'{cube}.snapshot_date', 'dateRange': [date_spec[1], date_spec[1]]}]
        w = f"dt = DATE '{date_spec[1]}'"; tg, tk = [], []
    else:
        tds = [{'dimension': f'{cube}.snapshot_date', 'granularity': 'month', 'dateRange': [date_spec[1], date_spec[2]]}]
        w = f"dt BETWEEN DATE '{date_spec[1]}' AND DATE '{date_spec[2]}'"
        tg, tk = ['dt'], [(f'{cube}.snapshot_date.month', 'mstart', 'date')]
    cols = {'product_code':'product_code','region_code':'region','age_band':'age_band','product_family':'product_family'}
    g = [cols[x] for x in dims]
    # multi-product is a customer-level property, independent of the product breakdown
    sql = with_fact('hold') + f""", h AS (SELECT * FROM hold WHERE segment='{seg}' AND {w}),
mp AS (SELECT dt, cust FROM h GROUP BY dt, cust HAVING COUNT(DISTINCT product_code)>=2)
SELECT {', '.join([f"date_trunc('month',h.dt)::date AS mstart"] if tg else [])}{', ' if tg else ''}{', '.join(f'h.{c} AS {x}' for c, x in zip(g, dims))}{', ' if dims else ''}
       COUNT(DISTINCT h.cust) AS v0,
       COUNT(DISTINCT h.cust) FILTER (WHERE mp.cust IS NOT NULL) AS v1
FROM h LEFT JOIN mp ON mp.dt=h.dt AND mp.cust=h.cust
{('GROUP BY ' + ', '.join((['mstart'] if tg else []) + list(dims))) if (tg or dims) else ''}"""
    meas = [(f'e{a:03d}_active_customers_{seg}', C)]
    vals = [(f'{cube}.e{a:03d}_active_customers_{seg}', 'v0', C)]
    if 'product_code' not in dims and 'product_family' not in dims:
        meas.append((f'e{b:03d}_multi_product_customers_{seg}', C)); vals.append((f'{cube}.e{b:03d}_multi_product_customers_{seg}', 'v1', C))
    cq = {'measures': [f'{cube}.{m}' for m, _ in meas], 'dimensions': [f'{cube}.{x}' for x in dims], 'timeDimensions': tds, 'limit': 50000}
    keys = tk + [(f'{cube}.{x}', x, 'str') for x in dims]
    eids = [f'E{a:03d}'] + ([f'E{b:03d}'] if len(meas) > 1 else [])
    P.append(mk(pid, eids, f'Active / multi-product customers, {seg}: {d}', cq, sql, keys, vals))

actcust(nid(), 'retail', 100, 104, ('eq', '2025-02-28'), [], '2025-02-28 total')
actcust(nid(), 'premier', 101, 105, ('month', '2024-01-01', '2024-04-30'), ['region_code'], 'per month-end x region')
actcust(nid(), 'private', 102, 106, ('eq', '2026-09-30'), ['age_band'], '2026-09-30 by age band')
actcust(nid(), 'small_business', 103, 107, ('eq', '2024-12-31'), [], '2024-12-31 total')
actcust(nid(), 'retail', 100, 104, ('eq', '2025-06-30'), ['product_code'], '2025-06-30 by product (customer counts under each product held, R11)')
actcust(nid(), 'small_business', 103, 107, ('month', '2026-06-01', '2026-09-30'), ['region_code', 'age_band'], 'per month-end x region x age band')
actcust(nid(), 'premier', 101, 105, ('eq', '2023-11-30'), ['product_family'], '2023-11-30 by product family')
actcust(nid(), 'private', 102, 106, ('eq', '2024-02-29'), ['region_code'], 'leap-day snapshot x region')

# dpd thresholds E108-E113
DPD = ['COUNT(*) FILTER (WHERE active)', 'SUM(bal)',
       '100.0*COUNT(*) FILTER (WHERE active AND dpd>=60)/NULLIF(COUNT(*) FILTER (WHERE active),0)',
       '100.0*COUNT(*) FILTER (WHERE active AND dpd>=120)/NULLIF(COUNT(*) FILTER (WHERE active),0)',
       'COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=60),0)', 'COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=120),0)',
       '100.0*COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=60),0)/NULLIF(SUM(bal),0)',
       '100.0*COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=120),0)/NULLIF(SUM(bal),0)']
DPDM = [('active_loans', C), ('outstanding_balance_cad', M), ('e108_60_day_delinquency_rate', PCT), ('e109_120_day_delinquency_rate', PCT),
        ('e110_60_day_delinquent_balance', M), ('e111_120_day_delinquent_balance', M),
        ('e112_60_day_delinquent_balance_share', PCT), ('e113_120_day_delinquent_balance_share', PCT)]
for t, dims, d in [
    ({'range':('2025-02-28','2025-02-28')}, [], '2025-02-28 total'),
    ({'gran':'month','range':('2023-11-01','2024-03-31')}, ['product_code'], 'per month-end x product'),
    ({'range':('2026-09-30','2026-09-30')}, ['officer_id'], '2026-09-30 by officer (0 not empty when none over threshold, R25)'),
    ({'range':('2024-06-30','2024-06-30')}, ['region_code','segment'], '2024-06-30 by region x segment'),
    ({'range':('2025-11-30','2025-11-30')}, ['currency_code','age_band'], '2025-11-30 by currency x age band'),
    ({'range':('2024-02-29','2024-02-29')}, ['branch_id'], 'leap-day snapshot by branch')]:
    P.append(simple(nid(), ['E108','E109','E110','E111','E112','E113'], f'60/120-day delinquency: {d}', 'ext_loan_snapshots_dpd',
        DPDM, 'snapshot_date', t, 'loansnap', None, DPD, dims))

# channel versions E114-E122
for ch, num, t, dims, d in [
    ('branch', 114, {'gran':'month','range':('2023-11-01','2024-02-29')}, [], 'by month'),
    ('online', 115, {'fiscal':['fiscal_year','fiscal_period'],'fy':[2025]}, [], 'FY2025 by fiscal period'),
    ('broker', 116, {'range':('2025-01-01','2025-12-31')}, ['segment','product_code'], '2025 by segment (on received_date) x product'),
    ('online', 115, {'gran':'day','range':('2024-02-28','2024-03-01')}, ['region_code'], 'by day around leap day x region')]:
    P.append(simple(nid(), [f'E{num:03d}'], f'Applications received, {ch}: {d}', f'ext_applications_received_{ch}',
        [(f'e{num:03d}_applications_received_{ch}', C)], 'received_date', t, 'apprecv', f"channel='{ch}'", ['COUNT(*)'], dims))
for ch, a, b, t, dims, d in [
    ('branch', 117, 120, {'gran':'quarter','range':('2024-01-01','2026-12-31')}, [], 'by quarter'),
    ('online', 118, 121, {'range':('2025-07-01','2025-09-30')}, ['segment'], '2025 Q3 by segment on decision_date'),
    ('broker', 119, 122, {'fiscal':['fiscal_year']}, ['currency_code'], 'by fiscal year x currency'),
    ('branch', 117, 120, {'gran':'month','range':('2026-07-01','2026-09-30')}, ['product_family','region_code'], 'by month x product family x region'),
    ('broker', 119, 122, {'gran':'day','range':('2025-03-01','2025-03-07')}, [], 'by day')]:
    P.append(simple(nid(), [f'E{a:03d}', f'E{b:03d}'], f'Approvals and approval rate, {ch}: {d}', f'ext_applications_decided_{ch}',
        [(f'e{a:03d}_approvals_{ch}', C), (f'e{b:03d}_approval_rate_{ch}', PCT)], 'decision_date', t, 'appdec', f"channel='{ch}'",
        ["COUNT(*) FILTER (WHERE decision='approved')", "100.0*COUNT(*) FILTER (WHERE decision='approved')/COUNT(*)"], dims))
PROBES = P

# second probes for the approval-rate ratios
for seg, num, t, dims, d in [
    ('retail', 96, {'fiscal':['fiscal_year']}, ['region_code'], 'by fiscal year x region'),
    ('premier', 97, {'gran':'day','range':('2024-02-27','2024-03-01')}, [], 'by day around leap day'),
    ('private', 98, {'gran':'quarter','range':('2026-01-01','2026-12-31')}, ['currency_code'], 'by quarter 2026 x currency'),
    ('small_business', 99, {'range':('2025-01-01','2025-12-31')}, ['channel','product_family'], '2025 by channel x product family')]:
    P.append(simple(nid(), [f'E{num:03d}'], f'Approval rate, {seg} (segment on decision_date): {d}', f'ext_applications_decided_{seg}',
        [(f'e{num:03d}_approval_rate_{seg}', PCT)], 'decision_date', t, 'appdec', f"segment='{seg}'",
        ["100.0*COUNT(*) FILTER (WHERE decision='approved')/COUNT(*)"], dims))
for ch, a, b, t, dims, d in [
    ('online', 118, 121, {'fiscal':['fiscal_year','fiscal_quarter']}, ['product_code'], 'by fiscal quarter x product'),
    ('branch', 117, 120, {'range':('2024-01-01','2024-12-31')}, ['segment','region_code'], '2024 by segment x region')]:
    P.append(simple(nid(), [f'E{a:03d}', f'E{b:03d}'], f'Approvals and approval rate, {ch}: {d}', f'ext_applications_decided_{ch}',
        [(f'e{a:03d}_approvals_{ch}', C), (f'e{b:03d}_approval_rate_{ch}', PCT)], 'decision_date', t, 'appdec', f"channel='{ch}'",
        ["COUNT(*) FILTER (WHERE decision='approved')", "100.0*COUNT(*) FILTER (WHERE decision='approved')/COUNT(*)"], dims))
# currency-version second probes (single-probe flows)
P.append(simple(nid(), ['E037'], 'CAD loan balance per month-end Q3 2026 by segment', 'ext_loan_snapshots_cad',
    [('e037_outstanding_loan_balance_cad_loans', M)], 'snapshot_date', {'gran':'month','range':('2026-07-01','2026-09-30')}, 'loansnap', "currency_code='CAD'", ['SUM(bal)'], ['segment']))
P.append(simple(nid(), ['E043'], 'CAD deposit balance per month-end Nov 2023-Feb 2024 by age band', 'ext_deposit_snapshots_cad',
    [('e043_deposit_balance_cad_accounts', M)], 'snapshot_date', {'gran':'month','range':('2023-11-01','2024-02-29')}, 'dsnap', "currency_code='CAD'", ['SUM(bal)'], ['age_band']))
