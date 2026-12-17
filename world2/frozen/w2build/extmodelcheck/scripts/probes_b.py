"""E049-E068 trailing 3- and 12-month windows (addendum E1)."""
from build import trailing
P = []
M, C = 'money', 'count'
LD = "dt, product_code, product_family, currency_code, region, segment, age_band, branch, officer, cust"
U = {
 'newloan': (f"SELECT {LD}, channel, prin AS v FROM newloan", ['newloan']),
 'pay': (f"SELECT {LD}, amt AS v FROM pay", ['pay']),
 'co': (f"SELECT {LD}, amt AS v FROM co", ['co']),
 'nco': (f"SELECT {LD}, amt AS v FROM co UNION ALL SELECT {LD}, -amt FROM rec", ['co','rec']),
 'ia': (f"SELECT {LD}, amt AS v FROM ia", ['ia']),
 'fee': ("SELECT dt, product_code, product_family, currency_code, region, segment, age_band, branch, cust, fee_type, amt AS v FROM fee", ['fee']),
 'rev': ("SELECT dt, product_code, product_family, currency_code, region, segment, age_band, branch, cust, amt AS v FROM ia "
         "UNION ALL SELECT dt, product_code, product_family, currency_code, region, segment, age_band, branch, cust, amt FROM fee", ['ia','fee']),
 'call': ("SELECT dt, region, segment, age_band, branch, reason_code, cust, 1 AS v FROM call", ['call']),
 'cmp': ("SELECT dt, region, segment, age_band, category, cust, 1 AS v FROM cmp", ['cmp']),
}
def T(pid, eid, cube, measure, vt, months, asof, key, agg, dims=(), filters=(), desc=''):
    sql, facts = U[key]
    P.append(trailing(pid, [eid], f'{eid} {desc}', cube, measure, vt, months, asof, sql, agg, dims, filters, facts=facts))

cases = [
 # E049 / E050 new loans
 ('E049','ext_trailing_3m_new_loans','e049_trailing_3_month_new_loans',C,3,'newloan','COUNT(*)',[
   (('eq','2025-03-31'),[],[],'as of 2025-03-31 (complete)'),
   (('eq','2023-12-31'),[],[],'as of 2023-12-31: window from 2023-10-01, covered 2023-11-01..12-31 (R4 incomplete; carried-over loans excluded)'),
   (('month','2026-07-31','2026-12-31'),['application_channel'],[],'per month-end Jul-Dec 2026 x channel (windows past data end)')]),
 ('E050','ext_trailing_12m_new_loans','e050_trailing_12_month_new_loans',C,12,'newloan','COUNT(*)',[
   (('eq','2024-06-30'),['product_code'],[],'as of 2024-06-30 (incomplete 12m) x product'),
   (('eq','2025-09-30'),['segment'],[],'as of 2025-09-30 x segment on orig_date'),
   (('eq','2027-08-31'),[],[],'as of 2027-08-31: only Sep 2026 covered')]),
 ('E051','ext_trailing_3m_new_loans','e051_trailing_3_month_new_loan_volume',M,3,'newloan','SUM(v)',[
   (('month','2023-11-30','2024-03-31'),[],[],'per month-end Nov 2023-Mar 2024'),
   (('eq','2024-02-29'),['currency_code'],[],'as of leap day 2024-02-29 x currency')]),
 ('E052','ext_trailing_12m_new_loans','e052_trailing_12_month_new_loan_volume',M,12,'newloan','SUM(v)',[
   (('eq','2024-10-31'),[],[],'as of 2024-10-31 (first complete 12m)'),
   (('eq','2026-09-30'),['region_code'],[],'as of 2026-09-30 x region'),
   (('eq','2023-10-31'),[],[],'as of 2023-10-31: window lies partly before data (Nov 2022-Oct 2023) -> entirely before 2023-11-01, refused/no row')]),
 ('E053','ext_trailing_3m_collections','e053_trailing_3_month_collections',M,3,'pay','SUM(v)',[
   (('eq','2025-03-31'),[],[],'as of 2025-03-31'),
   (('month','2024-01-31','2024-04-30'),['age_band'],[],'per month-end x age band on paid_date')]),
 ('E054','ext_trailing_12m_collections','e054_trailing_12_month_collections',M,12,'pay','SUM(v)',[
   (('eq','2025-12-31'),['product_family'],[],'as of 2025-12-31 x product family'),
   (('eq','2024-03-31'),[],[('currency_code','equals',['USD'])],'as of 2024-03-31 (incomplete) filtered USD')]),
 ('E055','ext_trailing_3m_charge_offs','e055_trailing_3_month_gross_charge_offs',M,3,'co','SUM(v)',[
   (('eq','2025-06-30'),['product_code'],[],'as of 2025-06-30 x product'),
   (('month','2026-08-31','2026-11-30'),[],[],'per month-end Aug-Nov 2026 (past data end)')]),
 ('E056','ext_trailing_12m_charge_offs','e056_trailing_12_month_gross_charge_offs',M,12,'co','SUM(v)',[
   (('eq','2024-12-31'),['region_code'],[],'as of 2024-12-31 x region (no row where none, R25)'),
   (('eq','2026-09-30'),['branch_id'],[],'as of 2026-09-30 x branch')]),
 ('E057','ext_trailing_3m_net_charge_offs','e057_trailing_3_month_net_charge_offs',M,3,'nco','SUM(v)',[
   (('eq','2025-03-31'),[],[],'as of 2025-03-31'),
   (('month','2024-01-31','2024-06-30'),['product_code'],[],'per month-end x product (recoveries without charge-offs in window)')]),
 ('E058','ext_trailing_12m_net_charge_offs','e058_trailing_12_month_net_charge_offs',M,12,'nco','SUM(v)',[
   (('eq','2025-09-30'),['segment'],[],'as of 2025-09-30 x segment (each part on own date)'),
   (('eq','2024-06-30'),[],[],'as of 2024-06-30 (incomplete)')]),
 ('E059','ext_trailing_3m_interest_income','e059_trailing_3_month_interest_income',M,3,'ia','SUM(v)',[
   (('eq','2024-02-29'),[],[],'as of 2024-02-29 (3 month-ends Dec-Feb)'),
   (('eq','2023-11-30'),['currency_code'],[],'as of 2023-11-30: one month-end covered x currency')]),
 ('E060','ext_trailing_12m_interest_income','e060_trailing_12_month_interest_income',M,12,'ia','SUM(v)',[
   (('eq','2025-10-31'),['product_code'],[],'as of 2025-10-31 x product'),
   (('month','2026-09-30','2027-01-31'),[],[],'per month-end Sep 2026-Jan 2027 (past data end)')]),
 ('E061','ext_trailing_3m_net_fee_income','e061_trailing_3_month_net_fee_income',M,3,'fee','SUM(v)',[
   (('eq','2025-03-31'),['fee_type'],[],'as of 2025-03-31 x fee type'),
   (('eq','2024-01-31'),['product_code'],[],'as of 2024-01-31 (first complete 3m) x any product')]),
 ('E062','ext_trailing_12m_net_fee_income','e062_trailing_12_month_net_fee_income',M,12,'fee','SUM(v)',[
   (('eq','2026-06-30'),['branch_id'],[],'as of 2026-06-30 x loan-or-account branch'),
   (('eq','2024-09-30'),[],[],'as of 2024-09-30 (incomplete 12m)')]),
 ('E063','ext_trailing_3m_gross_revenue','e063_trailing_3_month_gross_revenue',M,3,'rev','SUM(v)',[
   (('eq','2025-06-30'),['product_code'],[],'as of 2025-06-30 x product (deposit products: fees only)'),
   (('month','2023-11-30','2024-02-29'),[],[],'per month-end Nov 2023-Feb 2024')]),
 ('E064','ext_trailing_12m_gross_revenue','e064_trailing_12_month_gross_revenue',M,12,'rev','SUM(v)',[
   (('eq','2025-12-31'),['segment'],[],'as of 2025-12-31 x segment'),
   (('eq','2026-12-31'),['currency_code'],[],'as of 2026-12-31 (covered 2026-01-01..09-30) x currency')]),
 ('E065','ext_trailing_3m_support_calls','e065_trailing_3_month_support_calls',C,3,'call','COUNT(*)',[
   (('eq','2025-03-31'),['reason_code'],[],'as of 2025-03-31 x reason'),
   (('month','2023-11-30','2024-02-29'),['branch_id'],[],'per month-end x handling branch')]),
 ('E066','ext_trailing_12m_support_calls','e066_trailing_12_month_support_calls',C,12,'call','COUNT(*)',[
   (('eq','2025-10-31'),['age_band'],[],'as of 2025-10-31 x age band on call date'),
   (('eq','2026-09-30'),['region_code'],[],'as of 2026-09-30 x region')]),
 ('E067','ext_trailing_3m_complaints_opened','e067_trailing_3_month_complaints_opened',C,3,'cmp','COUNT(*)',[
   (('eq','2026-09-30'),['category'],[],'as of 2026-09-30 x category'),
   (('month','2025-01-31','2025-06-30'),['segment'],[],'per month-end x segment')]),
 ('E068','ext_trailing_12m_complaints_opened','e068_trailing_12_month_complaints_opened',C,12,'cmp','COUNT(*)',[
   (('eq','2024-10-31'),[],[],'as of 2024-10-31'),
   (('eq','2025-05-31'),['region_code'],[],'as of 2025-05-31 x region')]),
]
n = 0
for eid, cube, meas, vt, months, key, agg, subs in cases:
    for asof, dims, filters, desc in subs:
        n += 1
        T(f'B{n:02d}', eid, cube, meas, vt, months, asof, key, agg, dims, filters, desc)
PROBES = P
