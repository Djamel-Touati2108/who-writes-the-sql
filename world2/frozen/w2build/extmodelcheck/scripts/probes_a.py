"""E001-E048: loan product and currency versions."""
from build import simple
P = []
M, C, PCT = 'money', 'count', 'pct'

def snapq(prod):
    return [f"SUM(bal)", "COUNT(*) FILTER (WHERE active)",
            "100.0*COUNT(*) FILTER (WHERE active AND dpd>=90)/NULLIF(COUNT(*) FILTER (WHERE active),0)",
            "COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=90),0)"]
SN = {'MTG':(1,5,9,13),'AUTO':(2,6,10,14),'PERS':(3,7,11,15),'SBL':(4,8,12,16)}
def snapm(prod):
    a,b,c,d = SN[prod]; p = prod.lower()
    return [(f'e{a:03d}_outstanding_loan_balance_{p}',M),(f'e{b:03d}_active_loans_{p}',C),
            (f'e{c:03d}_90_day_delinquency_rate_{p}',PCT),(f'e{d:03d}_90_day_delinquent_balance_{p}',M)]
def eids(prod): return ['E%03d' % x for x in SN[prod]]

snap_cases = [
  ('MTG', {'range':('2025-02-28','2025-02-28')}, [], 'one snapshot date 2025-02-28, total'),
  ('MTG', {'range':('2026-09-30','2026-09-30')}, ['region_code'], 'last snapshot 2026-09-30 (fx 09-29) by region'),
  ('AUTO', {'gran':'month','range':('2024-01-01','2024-06-30')}, [], 'per month-end Jan-Jun 2024'),
  ('AUTO', {'range':('2024-02-29','2024-02-29')}, ['currency_code'], 'leap-day snapshot 2024-02-29 by currency'),
  ('PERS', {'range':('2025-06-30','2025-06-30')}, ['segment'], '2025-06-30 by segment (primary on snapshot date)'),
  ('PERS', {'range':('2023-11-30','2023-11-30')}, ['age_band'], 'first snapshot 2023-11-30 by age band'),
  ('SBL', {'range':('2025-12-31','2025-12-31')}, ['branch_id'], '2025-12-31 by branch (R10)'),
  ('SBL', {'range':('2026-03-31','2026-03-31')}, ['region_code','age_band'], '2026-03-31 by region x age band (R25 zeros)'),
  ('MTG', {'gran':'month','range':('2025-10-01','2026-01-31')}, ['officer_id'], 'per month-end by officer (R25 zeros)'),
  ('SBL', {'gran':'month','range':('2024-09-01','2024-12-31')}, ['currency_code','segment'], 'per month by currency x segment'),
]
for i, (prod, t, dims, d) in enumerate(snap_cases):
    P.append(simple(f'A{i+1:02d}', eids(prod), f'{prod} snapshot versions: {d}', f'ext_loan_snapshots_{prod.lower()}',
                    snapm(prod), 'snapshot_date', t, 'loansnap', f"product_code='{prod}'", snapq(prod), dims))

NL = {'MTG':(17,21),'AUTO':(18,22),'PERS':(19,23),'SBL':(20,24)}
nl_cases = [
  ('MTG', {'gran':'month','range':('2023-10-01','2024-03-31')}, [], 'by month Oct 2023-Mar 2024 (Oct 2023 before data: carried-over loans must not count, R4)'),
  ('AUTO', {'fiscal':['fiscal_year','fiscal_quarter']}, [], 'by fiscal year and quarter (FY2024 Q1 incomplete)'),
  ('PERS', {'range':('2025-01-01','2025-12-31')}, ['application_channel'], 'year 2025 by application channel'),
  ('SBL', {'gran':'day','range':('2024-02-26','2024-03-02')}, [], 'by day around leap day 2024-02-29'),
  ('AUTO', {'fiscal':['fiscal_year','fiscal_period'],'fy':[2024]}, ['currency_code'], 'FY2024 by fiscal period x currency (USD at orig_date rate)'),
  ('MTG', {'gran':'quarter','range':('2026-01-01','2026-12-31')}, ['segment'], 'by quarter 2026 (Q3 ends at data end, Q4 none) x segment'),
  ('PERS', {'range':('2024-01-01','2024-12-31')}, ['age_band','region_code'], '2024 by age band x region'),
  ('SBL', {'gran':'year','range':('2023-01-01','2026-12-31')}, ['branch_id'], 'by year x branch'),
]
for i, (prod, t, dims, d) in enumerate(nl_cases):
    a, b = NL[prod]; p = prod.lower()
    P.append(simple(f'A{11+i:02d}', [f'E{a:03d}', f'E{b:03d}'], f'{prod} new loans and volume: {d}', f'ext_new_loans_{p}',
                    [(f'e{a:03d}_new_loans_{p}', C), (f'e{b:03d}_new_loan_volume_{p}', M)], 'orig_date', t, 'newloan',
                    f"product_code='{prod}'", ['COUNT(*)', 'SUM(prin)'], dims))

col_cases = [
  ('MTG', 25, {'gran':'quarter','range':('2023-10-01','2026-12-31')}, [], 'by calendar quarter'),
  ('AUTO', 26, {'gran':'month','range':('2025-03-01','2025-03-31')}, ['segment'], 'Mar 2025 by segment on paid_date'),
  ('PERS', 27, {'fiscal':['fiscal_year']}, ['branch_id'], 'by fiscal year x branch'),
  ('SBL', 28, {'gran':'day','range':('2024-02-27','2024-03-02')}, ['currency_code'], 'by day around leap day x currency'),
]
for i, (prod, n, t, dims, d) in enumerate(col_cases):
    p = prod.lower()
    P.append(simple(f'A{19+i:02d}', [f'E{n:03d}'], f'Collections {prod}: {d}', f'ext_loan_payments_{p}',
                    [(f'e{n:03d}_collections_{p}', M)], 'paid_date', t, 'pay', f"product_code='{prod}'", ['SUM(amt)'], dims))

co_cases = [
  ('MTG', 29, {'gran':'year','range':('2023-01-01','2026-12-31')}, [], 'by year'),
  ('AUTO', 30, {'range':('2025-01-01','2025-12-31')}, ['region_code'], '2025 by region (no row where none, R25)'),
  ('PERS', 31, {'gran':'month','range':('2024-01-01','2024-12-31')}, [], 'by month 2024'),
  ('SBL', 32, {'fiscal':['fiscal_year','fiscal_quarter']}, [], 'by fiscal quarter'),
]
for i, (prod, n, t, dims, d) in enumerate(co_cases):
    p = prod.lower()
    P.append(simple(f'A{23+i:02d}', [f'E{n:03d}'], f'Gross charge-offs {prod}: {d}', f'ext_charge_offs_{p}',
                    [(f'e{n:03d}_gross_charge_offs_{p}', M)], 'event_date', t, 'co', f"product_code='{prod}'", ['SUM(amt)'], dims))

ia_cases = [
  ('MTG', 33, {'gran':'month','range':('2024-01-01','2024-06-30')}, [], 'by month H1 2024'),
  ('AUTO', 34, {'gran':'quarter','range':('2025-01-01','2025-12-31')}, ['currency_code'], 'by quarter 2025 x currency'),
  ('PERS', 35, {'gran':'year','range':('2023-01-01','2026-12-31')}, ['age_band'], 'by year x age band (2023 and 2026 incomplete)'),
  ('SBL', 36, {'range':('2026-07-01','2026-09-30')}, ['branch_id'], '2026 Q3 by branch'),
]
for i, (prod, n, t, dims, d) in enumerate(ia_cases):
    p = prod.lower()
    P.append(simple(f'A{27+i:02d}', [f'E{n:03d}'], f'Interest income {prod}: {d}', f'ext_interest_income_{p}',
                    [(f'e{n:03d}_interest_income_{p}', M)], 'accrual_month_end', t, 'ia', f"product_code='{prod}'", ['SUM(amt)'], dims))

# currency versions
P.append(simple('A31', ['E037'], 'CAD loan balance 2025-02-28 by product', 'ext_loan_snapshots_cad',
    [('e037_outstanding_loan_balance_cad_loans', M)], 'snapshot_date', {'range':('2025-02-28','2025-02-28')}, 'loansnap', "currency_code='CAD'", ['SUM(bal)'], ['product_code']))
P.append(simple('A32', ['E038'], 'USD loan balance 2026-09-30 (no rate that day: 2026-09-29 rate) by region', 'ext_loan_snapshots_usd',
    [('e038_outstanding_loan_balance_usd_loans', M)], 'snapshot_date', {'range':('2026-09-30','2026-09-30')}, 'loansnap', "currency_code='USD'", ['SUM(bal)'], ['region_code']))
P.append(simple('A33', ['E038'], 'USD loan balance per month-end 2024 (weekend month-ends use earlier rate)', 'ext_loan_snapshots_usd',
    [('e038_outstanding_loan_balance_usd_loans', M)], 'snapshot_date', {'gran':'month','range':('2024-01-01','2024-12-31')}, 'loansnap', "currency_code='USD'", ['SUM(bal)']))
P.append(simple('A34', ['E039'], 'CAD new loan volume by quarter', 'ext_new_loans_cad',
    [('e039_new_loan_volume_cad_loans', M)], 'orig_date', {'gran':'quarter','range':('2023-07-01','2026-12-31')}, 'newloan', "currency_code='CAD'", ['SUM(prin)']))
P.append(simple('A35', ['E040'], 'USD new loan volume by day Sep 26-30 2026 (09-30 holiday)', 'ext_new_loans_usd',
    [('e040_new_loan_volume_usd_loans', M)], 'orig_date', {'gran':'day','range':('2026-09-24','2026-09-30')}, 'newloan', "currency_code='USD'", ['SUM(prin)']))
P.append(simple('A36', ['E040'], 'USD new loan volume by fiscal year x product', 'ext_new_loans_usd',
    [('e040_new_loan_volume_usd_loans', M)], 'orig_date', {'fiscal':['fiscal_year']}, 'newloan', "currency_code='USD'", ['SUM(prin)'], ['product_code']))
P.append(simple('A37', ['E041'], 'CAD collections by year x product family', 'ext_loan_payments_cad',
    [('e041_collections_cad_loans', M)], 'paid_date', {'gran':'year','range':('2023-01-01','2026-12-31')}, 'pay', "currency_code='CAD'", ['SUM(amt)'], ['product_family']))
P.append(simple('A38', ['E042'], 'USD collections by day 2025-06-27..07-02 (weekend + Canada Day)', 'ext_loan_payments_usd',
    [('e042_collections_usd_loans', M)], 'paid_date', {'gran':'day','range':('2025-06-27','2025-07-02')}, 'pay', "currency_code='USD'", ['SUM(amt)']))
P.append(simple('A39', ['E043'], 'CAD deposit balance 2025-12-31 by product', 'ext_deposit_snapshots_cad',
    [('e043_deposit_balance_cad_accounts', M)], 'snapshot_date', {'range':('2025-12-31','2025-12-31')}, 'dsnap', "currency_code='CAD'", ['SUM(bal)'], ['product_code']))
P.append(simple('A40', ['E044'], 'USD deposit balance per month-end 2026', 'ext_deposit_snapshots_usd',
    [('e044_deposit_balance_usd_accounts', M)], 'snapshot_date', {'gran':'month','range':('2026-01-01','2026-12-31')}, 'dsnap', "currency_code='USD'", ['SUM(bal)']))
P.append(simple('A41', ['E044'], 'USD deposit balance 2026-09-30 by account branch', 'ext_deposit_snapshots_usd',
    [('e044_deposit_balance_usd_accounts', M)], 'snapshot_date', {'range':('2026-09-30','2026-09-30')}, 'dsnap', "currency_code='USD'", ['SUM(bal)'], ['branch_id']))
P.append(simple('A42', ['E045'], 'CAD deposit inflows by month Q1 2024', 'ext_deposit_inflows_cad',
    [('e045_deposit_inflows_cad_accounts', M)], 'txn_date', {'gran':'month','range':('2024-01-01','2024-03-31')}, 'dtxn', "currency_code='CAD' AND direction='credit'", ['SUM(amt)']))
P.append(simple('A43', ['E046'], 'USD deposit inflows by fiscal year x product', 'ext_deposit_inflows_usd',
    [('e046_deposit_inflows_usd_accounts', M)], 'txn_date', {'fiscal':['fiscal_year']}, 'dtxn', "currency_code='USD' AND direction='credit'", ['SUM(amt)'], ['product_code']))
P.append(simple('A44', ['E047'], 'CAD deposit outflows 2025 by segment', 'ext_deposit_outflows_cad',
    [('e047_deposit_outflows_cad_accounts', M)], 'txn_date', {'range':('2025-01-01','2025-12-31')}, 'dtxn', "currency_code='CAD' AND direction='debit'", ['SUM(amt)'], ['segment']))
P.append(simple('A45', ['E048'], 'USD deposit outflows by day 2024-12-23..12-28 (holidays)', 'ext_deposit_outflows_usd',
    [('e048_deposit_outflows_usd_accounts', M)], 'txn_date', {'gran':'day','range':('2024-12-23','2024-12-28')}, 'dtxn', "currency_code='USD' AND direction='debit'", ['SUM(amt)']))
P.append(simple('A46', ['E041'], 'CAD collections FY2026 P12 (runs past data end) by age band', 'ext_loan_payments_cad',
    [('e041_collections_cad_loans', M)], 'paid_date', {'fiscal':['fiscal_year','fiscal_period'],'fy':[2026]}, 'pay', "currency_code='CAD'", ['SUM(amt)'], ['age_band']))
PROBES = P
