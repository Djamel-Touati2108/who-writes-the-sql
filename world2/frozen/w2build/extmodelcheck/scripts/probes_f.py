"""Strict R25 probes (0 versus no row compared exactly) and 29-February age-band probes."""
import probes_a, probes_c, probes_e, probes_b
from build import simple, trailing
P = []
n = [0]
def nid():
    n[0] += 1; return f'F{n[0]:02d}'
def strict(p, desc):
    p = dict(p); p['id'] = nid(); p['strict'] = True; p['desc'] = 'STRICT R25: ' + desc; P.append(p)
M, C, PCT = 'money', 'count', 'pct'

# active-loan population: 0, not empty (E1, R25)
strict(simple('x', ['E013','E016','E009','E012'], '', 'ext_loan_snapshots_sbl',
    [('e016_90_day_delinquent_balance_sbl', M), ('e012_90_day_delinquency_rate_sbl', PCT)], 'snapshot_date',
    {'range': ('2026-09-30','2026-09-30')}, 'loansnap', "product_code='SBL'",
    ['COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=90),0)', '100.0*COUNT(*) FILTER (WHERE active AND dpd>=90)/NULLIF(COUNT(*) FILTER (WHERE active),0)'],
    ['officer_id']), 'E016/E012 SBL by officer 2026-09-30: officers with active SBL loans and none 90+ show 0')
strict(simple('x', ['E013','E009'], '', 'ext_loan_snapshots_mtg',
    [('e013_90_day_delinquent_balance_mtg', M), ('e009_90_day_delinquency_rate_mtg', PCT)], 'snapshot_date',
    {'gran': 'month', 'range': ('2025-01-01','2025-03-31')}, 'loansnap', "product_code='MTG'",
    ['COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=90),0)', '100.0*COUNT(*) FILTER (WHERE active AND dpd>=90)/NULLIF(COUNT(*) FILTER (WHERE active),0)'],
    ['region_code','age_band']), 'E013/E009 MTG per month-end x region x age band')
strict(simple('x', ['E014','E010'], '', 'ext_loan_snapshots_auto',
    [('e014_90_day_delinquent_balance_auto', M)], 'snapshot_date',
    {'range': ('2024-02-29','2024-02-29')}, 'loansnap', "product_code='AUTO'",
    ['COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=90),0)'], ['branch_id','segment']), 'E014 AUTO leap day x branch x segment')
strict(simple('x', ['E015'], '', 'ext_loan_snapshots_pers',
    [('e015_90_day_delinquent_balance_pers', M)], 'snapshot_date',
    {'range': ('2025-09-30','2025-09-30')}, 'loansnap', "product_code='PERS'",
    ['COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=90),0)'], ['officer_id']), 'E015 PERS by officer')
strict(simple('x', ['E110','E111','E112','E113'], '', 'ext_loan_snapshots_dpd',
    [('e110_60_day_delinquent_balance', M), ('e111_120_day_delinquent_balance', M),
     ('e112_60_day_delinquent_balance_share', PCT), ('e113_120_day_delinquent_balance_share', PCT)], 'snapshot_date',
    {'range': ('2026-09-30','2026-09-30')}, 'loansnap', None,
    ['COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=60),0)', 'COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=120),0)',
     '100.0*COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=60),0)/NULLIF(SUM(bal),0)',
     '100.0*COALESCE(SUM(bal) FILTER (WHERE active AND dpd>=120),0)/NULLIF(SUM(bal),0)'],
    ['officer_id','currency_code']), 'E110-E113 by officer x currency: 0 not empty')
strict(simple('x', ['E108','E109'], '', 'ext_loan_snapshots_dpd',
    [('e108_60_day_delinquency_rate', PCT), ('e109_120_day_delinquency_rate', PCT)], 'snapshot_date',
    {'gran': 'month', 'range': ('2023-11-01','2023-12-31')}, 'loansnap', None,
    ['100.0*COUNT(*) FILTER (WHERE active AND dpd>=60)/NULLIF(COUNT(*) FILTER (WHERE active),0)',
     '100.0*COUNT(*) FILTER (WHERE active AND dpd>=120)/NULLIF(COUNT(*) FILTER (WHERE active),0)'],
    ['branch_id','product_code']), 'E108/E109 per month-end x branch x product')
# own-record populations: no row where none
strict(simple('x', ['E029'], '', 'ext_charge_offs_mtg', [('e029_gross_charge_offs_mtg', M)], 'event_date',
    {'gran': 'month', 'range': ('2024-01-01','2026-09-30')}, 'co', "product_code='MTG'", ['SUM(amt)'], ['region_code']),
    'E029 MTG by month x region: no row where none')
strict(simple('x', ['E032'], '', 'ext_charge_offs_sbl', [('e032_gross_charge_offs_sbl', M)], 'event_date',
    {'gran': 'quarter', 'range': ('2024-01-01','2026-09-30')}, 'co', "product_code='SBL'", ['SUM(amt)'], ['officer_id']),
    'E032 SBL by quarter x officer')
strict(simple('x', ['E046'], '', 'ext_deposit_inflows_usd', [('e046_deposit_inflows_usd_accounts', M)], 'txn_date',
    {'gran': 'day', 'range': ('2025-12-24','2025-12-28')}, 'dtxn', "currency_code='USD' AND direction='credit'", ['SUM(amt)'], ['branch_id']),
    'E046 USD inflows by day x branch over holidays')
LD = "dt, product_code, product_family, currency_code, region, segment, age_band, branch, officer, cust"
strict(trailing('x', ['E055'], '', 'ext_trailing_3m_charge_offs', 'e055_trailing_3_month_gross_charge_offs', M, 3,
    ('month', '2024-01-31', '2024-06-30'), f"SELECT {LD}, amt AS v FROM co", 'SUM(u.v)', ['product_code', 'region_code'], facts=['co']),
    'E055 per month-end x product x region: no row without charge-offs')
strict(trailing('x', ['E057'], '', 'ext_trailing_3m_net_charge_offs', 'e057_trailing_3_month_net_charge_offs', M, 3,
    ('month', '2024-01-31', '2024-06-30'), f"SELECT {LD}, amt AS v FROM co UNION ALL SELECT {LD}, -amt FROM rec", 'SUM(u.v)',
    ['product_code', 'region_code'], facts=['co', 'rec']), 'E057 per month-end x product x region: recovery-only groups are rows')
strict(trailing('x', ['E058'], '', 'ext_trailing_12m_net_charge_offs', 'e058_trailing_12_month_net_charge_offs', M, 12,
    ('eq', '2026-09-30'), f"SELECT {LD}, amt AS v FROM co UNION ALL SELECT {LD}, -amt FROM rec", 'SUM(u.v)',
    ['officer_id'], facts=['co', 'rec']), 'E058 as of 2026-09-30 x officer')
strict(trailing('x', ['E067'], '', 'ext_trailing_3m_complaints_opened', 'e067_trailing_3_month_complaints_opened', C, 3,
    ('eq', '2024-01-31'), "SELECT dt, region, segment, age_band, category, cust, 1 AS v FROM cmp", 'SUM(u.v)',
    ['region_code', 'category'], facts=['cmp']), 'E067 as of 2024-01-31 x region x category')
PROBES = P

# ratios: denominator population (E1): 0 where no numerator records, no row where no denominator
import probes_e as pe
pe.P.clear(); pe.n[0] = 0
pe.m49('E134', 'ext_applications_per_1000_active_customers', 'e134_applications_per_1000_active_customers', 'apprecv', 'COUNT(*)', None,
       ('2026-08-01', '2026-09-30'), ['region_code', 'segment'], 1000.0, 'ratio', 'x region x segment')
pe.m49('E140', 'ext_complaints_per_1000_active_customers', 'e140_complaints_per_1000_active_customers', 'cmp', 'COUNT(*)', None,
       ('2024-01-01', '2024-03-31'), ['region_code', 'age_band'], 1000.0, 'ratio', 'x region x age band')
pe.m49('E136', 'ext_net_fee_income_per_active_customer', 'e136_net_fee_income_per_active_customer', 'fee', 'SUM(amt)', None,
       ('2023-11-01', '2023-12-31'), ['region_code', 'segment', 'age_band'], 1.0, 'money', 'x region x segment x age band')
pe.month_ratio('E137', 'ext_interest_income_per_active_loan', 'e137_interest_income_per_active_loan', 'ia', 'SUM(amt)', None,
       'loansnap', 'COUNT(*) FILTER (WHERE active)', None, ('2026-08-01', '2026-09-30'), ['officer_id', 'currency_code'], 1.0, 'money', 'x officer x currency')
pe.e135({'gran': 'day', 'range': ('2025-03-03', '2025-03-05')}, ['officer_id'], 'by day x officer (payments without dues: no row; dues without payments: 0)')
pe.e135({'gran': 'month', 'range': ('2026-09-01', '2026-09-30')}, ['branch_id', 'segment'], 'Sep 2026 x branch x segment')
pe.e135({'fiscal': ['fiscal_year', 'fiscal_period'], 'fy': [2026]}, ['region_code'], 'FY2026 periods x region (P12 past data end)')
pe.snap_ratio('E138', 'ext_deposit_balance_per_depositor', 'e138_deposit_balance_per_depositor', 'dsnap', 'SUM(bal)', None, None, "kind='D'",
       ('eq', '2026-09-30'), ['branch_id', 'age_band'], 'money', 'x branch x age band (dormant-only groups: no row)')
pe.snap_ratio('E139', 'ext_loans_per_active_borrower', 'e139_active_loans_per_active_borrower', 'loansnap', 'COUNT(*) FILTER (WHERE active)', None, None, "kind='L'",
       ('eq', '2024-02-29'), ['officer_id', 'segment'], 'ratio', 'leap day x officer x segment')
for p in pe.P: strict(p, p['desc'])

# 29 February birthdays: customers born 1980-02-29 / 1996-02-29 turn 45 / 30 on 1 March (not 28 Feb)
P.append(dict(simple(nid(), ['E130'], 'E130 primary depositors by age band on 2026-02-28 (1996-02-29 births still under 30)', 'ext_primary_depositors',
    [('e130_primary_depositors', C)], 'snapshot_date', {'range': ('2026-02-28','2026-02-28')}, 'hold', "role='primary' AND kind='D'",
    ['COUNT(DISTINCT cust)'], ['age_band']), strict=True))
P.append(dict(simple(nid(), ['E131'], 'E131 active primary customers by age band on 2025-02-28 (1980-02-29 birth still 44)', 'ext_active_primary_customers',
    [('e131_active_primary_customers', C)], 'snapshot_date', {'range': ('2025-02-28','2025-02-28')}, 'hold', "role='primary'",
    ['COUNT(DISTINCT cust)'], ['age_band']), strict=True))
P.append(dict(simple(nid(), ['E069','E072'], 'E069/E072 CHQ by age band on 2026-02-28 and 2026-03-31', 'ext_deposit_snapshots_chq',
    [('e069_deposit_balance_chq', M), ('e072_active_deposit_accounts_chq', C)], 'snapshot_date', {'gran': 'month', 'range': ('2026-02-01','2026-03-31')},
    'dsnap', "product_code='CHQ'", ['SUM(bal)', 'COUNT(*) FILTER (WHERE active)'], ['age_band']), strict=True))
P.append(dict(simple(nid(), ['E070','E073'], 'E070/E073 SAV by age band on 2025-02-28 and 2026-02-28', 'ext_deposit_snapshots_sav',
    [('e070_deposit_balance_sav', M), ('e073_active_deposit_accounts_sav', C)], 'snapshot_date', {'gran': 'month', 'range': ('2025-02-01','2025-02-28')},
    'dsnap', "product_code='SAV'", ['SUM(bal)', 'COUNT(*) FILTER (WHERE active)'], ['age_band']), strict=True))
P.append(dict(simple(nid(), ['E001','E005'], 'E001/E005 MTG by age band on 2025-02-28', 'ext_loan_snapshots_mtg',
    [('e001_outstanding_loan_balance_mtg', M), ('e005_active_loans_mtg', C)], 'snapshot_date', {'range': ('2025-02-28','2025-02-28')},
    'loansnap', "product_code='MTG'", ['SUM(bal)', 'COUNT(*) FILTER (WHERE active)'], ['age_band']), strict=True))
P.append(dict(simple(nid(), ['E100'], 'E100-E103 via E101..: active customers small_business/retail by age band 2026-02-28', 'ext_active_customers_retail',
    [('e100_active_customers_retail', C)], 'snapshot_date', {'range': ('2026-02-28','2026-02-28')},
    'hold', "segment='retail'", ['COUNT(DISTINCT cust)'], ['age_band']), strict=True))
