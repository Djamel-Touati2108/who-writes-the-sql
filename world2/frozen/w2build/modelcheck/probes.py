"""Probe definitions. Each metric's SQL aggregate is written from business_manual.md section 7."""

# metric -> (cube measure, my base, my aggregate, kind, R15 denominator condition or None)
A = "active"
MET = {
 'M01': ('loan_snapshots.m01_outstanding_loan_balance', 'loan_snap', "COALESCE(sum(bal),0)", 'money', None),
 'M02': ('loan_snapshots.m02_active_loans', 'loan_snap', "count(*) FILTER (WHERE active)", 'count', A),
 'M03': ('loan_snapshot_borrowers.m03_active_borrowers', 'loan_borrowers_active', "count(DISTINCT customer_id)", 'count', None),
 'M04': ('loan_snapshots.m04_average_balance_per_active_loan', 'loan_snap',
         "sum(bal) FILTER (WHERE active) / NULLIF(count(*) FILTER (WHERE active),0)", 'money', A),
 'M05': ('loan_snapshots.m05_30_day_delinquency_rate', 'loan_snap',
         "100.0*count(*) FILTER (WHERE active AND dpd>=30) / NULLIF(count(*) FILTER (WHERE active),0)", 'pct', A),
 'M06': ('loan_snapshots.m06_90_day_delinquency_rate', 'loan_snap',
         "100.0*count(*) FILTER (WHERE active AND dpd>=90) / NULLIF(count(*) FILTER (WHERE active),0)", 'pct', A),
 'M07': ('loan_snapshots.m07_30_day_delinquent_balance', 'loan_snap', "COALESCE(sum(bal) FILTER (WHERE active AND dpd>=30),0)", 'money', None),
 'M08': ('loan_snapshots.m08_90_day_delinquent_balance', 'loan_snap', "COALESCE(sum(bal) FILTER (WHERE active AND dpd>=90),0)", 'money', None),
 'M09': ('loan_snapshots.m09_90_day_delinquent_balance_share', 'loan_snap',
         "100.0*COALESCE(sum(bal) FILTER (WHERE active AND dpd>=90),0) / NULLIF(sum(bal),0)", 'pct', None),
 'M10': ('loan_snapshots.m10_modified_active_loans', 'loan_snap', "count(*) FILTER (WHERE active AND modified)", 'count', None),
 'M11': ('loan_snapshots.m11_secured_balance_share', 'loan_snap',
         "100.0*COALESCE(sum(bal) FILTER (WHERE active AND secured),0) / NULLIF(sum(bal),0)", 'pct', None),
 'M12': ('new_loans.m12_new_loans', 'new_loans', "count(*)", 'count', None),
 'M13': ('new_loans.m13_new_loan_volume', 'new_loans', "sum(pcad)", 'money', None),
 'M14': ('new_loans.m14_average_new_loan_size', 'new_loans', "sum(pcad)/NULLIF(count(*),0)", 'money', None),
 'M15': ('new_loans.m15_weighted_average_rate', 'new_loans', "sum(bps*pcad)/NULLIF(sum(pcad),0)/100.0", 'pct', None),
 'M16': ('new_loans.m16_weighted_average_term', 'new_loans', "sum(term*pcad)/NULLIF(sum(pcad),0)", 'num', None),
 'M17': ('new_borrowers.m17_new_borrowers', 'new_borrowers', "count(DISTINCT customer_id)", 'count', None),
 'M18': ('new_loans.m18_usd_share_of_new_volume', 'new_loans',
         "100.0*COALESCE(sum(pcad) FILTER (WHERE currency_code='USD'),0)/NULLIF(sum(pcad),0)", 'pct', None),
 'M19': ('applications_received.m19_applications_received', 'apps_recv', "count(*)", 'count', None),
 'M20': ('applications_decided.m20_applications_decided', 'apps_dec', "count(*) FILTER (WHERE decision IN ('approved','declined'))", 'count', "decision IN ('approved','declined')"),
 'M21': ('applications_decided.m21_approvals', 'apps_dec', "count(*) FILTER (WHERE decision='approved')", 'count', "decision='approved'"),
 'M22': ('applications_decided.m22_approval_rate', 'apps_dec',
         "100.0*count(*) FILTER (WHERE decision='approved')/NULLIF(count(*) FILTER (WHERE decision IN ('approved','declined')),0)", 'pct', "decision IN ('approved','declined')"),
 'M23': ('applications_decided.m23_decline_rate', 'apps_dec',
         "100.0*count(*) FILTER (WHERE decision='declined')/NULLIF(count(*) FILTER (WHERE decision IN ('approved','declined')),0)", 'pct', "decision IN ('approved','declined')"),
 'M24': ('applications_decided.m24_withdrawals', 'apps_dec', "count(*) FILTER (WHERE decision='withdrawn')", 'count', "decision='withdrawn'"),
 'M25': ('applications_decided.m25_median_days_to_decision', 'apps_dec',
         "percentile_cont(0.5) WITHIN GROUP (ORDER BY days) FILTER (WHERE decision IN ('approved','declined'))", 'num', "decision IN ('approved','declined')"),
 'M26': ('applications_decided.m26_pull_through_rate', 'apps_dec',
         "100.0*count(*) FILTER (WHERE decision='approved' AND d<=DATE '2026-08-01' AND pulled)/NULLIF(count(*) FILTER (WHERE decision='approved' AND d<=DATE '2026-08-01'),0)",
         'pct', "decision='approved' AND d<=DATE '2026-08-01'"),
 'M27': ('loan_payments_posted.m27_collections', 'payments', "sum(amt)", 'money', None),
 'M28': ('loan_payments_posted.m28_interest_collected', 'payments', "sum(intp)", 'money', None),
 'M29': ('loan_installments.m29_installments_due', 'installments', "count(*)", 'count', None),
 'M30': ('loan_installments.m30_on_time_payment_rate', 'installments',
         "100.0*count(*) FILTER (WHERE judged AND ontime)/NULLIF(count(*) FILTER (WHERE judged),0)", 'pct', "judged"),
 'M31': ('loan_installments.m31_missed_installments', 'installments',
         "CASE WHEN count(*) FILTER (WHERE judged)=0 THEN NULL ELSE count(*) FILTER (WHERE judged AND NOT paid30) END", 'count', "judged"),
 'M32': ('charge_offs.m32_gross_charge_offs', 'losses', "COALESCE(sum(amt) FILTER (WHERE kind='co'),0)", 'money', "kind='co'"),
 'M33': ('recoveries.m33_recoveries', 'losses', "COALESCE(sum(amt) FILTER (WHERE kind='rec'),0)", 'money', "kind='rec'"),
 'M34': ('loan_losses.m34_net_charge_offs', 'losses',
         "COALESCE(sum(amt) FILTER (WHERE kind='co'),0)-COALESCE(sum(amt) FILTER (WHERE kind='rec'),0)", 'money', None),
 'M35': ('loan_yield_ratios.m35_net_charge_off_rate', 'yield',
         "1200.0*COALESCE(sum(amt) FILTER (WHERE kind='nco'),0)/NULLIF(sum(amt) FILTER (WHERE kind='bal'),0)", 'pct', "kind='bal'"),
 'M36': ('interest_income.m36_interest_income', 'accruals', "sum(amt)", 'money', None),
 'M37': ('fee_income.m37_net_fee_income', 'fees', "sum(amt)", 'money', None),
 'M38': ('gross_revenue.m38_gross_revenue', 'revenue', "sum(amt)", 'money', None),
 'M39': ('loan_yield_ratios.m39_portfolio_yield', 'yield',
         "1200.0*COALESCE(sum(amt) FILTER (WHERE kind='int'),0)/NULLIF(sum(amt) FILTER (WHERE kind='bal'),0)", 'pct', "kind='bal'"),
 'M40': ('deposit_snapshots.m40_deposit_balance', 'dep_snap', "sum(bal)", 'money', None),
 'M41': ('deposit_snapshots.m41_active_deposit_accounts', 'dep_snap', "count(*) FILTER (WHERE active)", 'count', A),
 'M42': ('deposit_snapshot_holders.m42_depositors', 'dep_holders_active', "count(DISTINCT customer_id)", 'count', None),
 'M43': ('deposit_snapshots.m43_average_deposit_balance', 'dep_snap',
         "sum(bal) FILTER (WHERE active)/NULLIF(count(*) FILTER (WHERE active),0)", 'money', A),
 'M44': ('new_deposit_accounts.m44_new_deposit_accounts', 'new_accounts', "count(*)", 'count', None),
 'M45': ('deposit_inflows.m45_deposit_inflows', 'dep_txn', "COALESCE(sum(amt) FILTER (WHERE direction='credit'),0)", 'money', None),
 'M46': ('deposit_outflows.m46_deposit_outflows', 'dep_txn', "COALESCE(sum(amt) FILTER (WHERE direction='debit'),0)", 'money', None),
 'M47': ('deposit_flows.m47_net_deposit_flow', 'dep_txn',
         "COALESCE(sum(amt) FILTER (WHERE direction='credit'),0)-COALESCE(sum(amt) FILTER (WHERE direction='debit'),0)", 'money', None),
 'M48': ('loan_to_deposit.m48_loan_to_deposit_ratio', 'ltd',
         "100.0*COALESCE(sum(bal) FILTER (WHERE kind='loan'),0)/NULLIF(sum(bal) FILTER (WHERE kind='dep'),0)", 'pct', None),
 'M49': ('active_customers.m49_active_customers', 'active_pairs', "count(DISTINCT customer_id)", 'count', None),
 'M50': ('new_customers.m50_new_customers', 'new_customers', "count(*)", 'count', None),
 'M51': ('active_customers.m51_multi_product_customers', 'active_pairs',
         ("count(DISTINCT product_code) AS np", "count(*) FILTER (WHERE np >= 2)"), 'count', None),
 'M52': ('active_customers.m52_products_per_active_customer', 'active_pairs',
         ("count(DISTINCT product_code) AS np", "sum(np)::numeric/NULLIF(count(*),0)"), 'num', None),
 'M53': ('households_with_active_loan.m53_households_with_an_active_loan', 'households', "count(DISTINCT household_id)", 'count', None),
 'M54': ('support_calls.m54_support_calls', 'calls', "count(*)", 'count', None),
 'M55': ('calls_per_active_customer.m55_calls_per_1000_active_customers', 'calls_per_active',
         "1000.0*count(*) FILTER (WHERE kind='call')/NULLIF(count(DISTINCT customer_id) FILTER (WHERE kind='act'),0)", 'num', "kind='act'"),
 'M56': ('complaints_opened.m56_complaints_opened', 'complaints_open', "count(*)", 'count', None),
 'M57': ('complaints_resolved.m57_complaints_resolved_within_15_days', 'complaints_res',
         "100.0*count(*) FILTER (WHERE within15)/NULLIF(count(*),0)", 'pct', None),
 'M58': ('campaign_contacts.m58_campaign_contacts', 'contacts', "count(*) FILTER (WHERE consent)", 'count', "consent"),
 'M59': ('campaign_contacts.m59_campaign_response_rate', 'contacts',
         "100.0*count(*) FILTER (WHERE consent AND responded)/NULLIF(count(*) FILTER (WHERE consent),0)", 'pct', "consent"),
 'M60': ('campaign_contacts.m60_consent_breaches', 'contacts', "count(*) FILTER (WHERE NOT consent)", 'count', "NOT consent"),
}

TIMEDIM = {
 'loan_snapshots': 'snapshot_date', 'loan_snapshot_borrowers': 'snapshot_date', 'new_loans': 'orig_date',
 'new_borrowers': 'first_orig_date', 'applications_received': 'received_date', 'applications_decided': 'decision_date',
 'loan_payments_posted': 'paid_date', 'loan_installments': 'due_date', 'loan_losses': 'event_date',
 'charge_offs': 'event_date', 'recoveries': 'event_date', 'deposit_inflows': 'txn_date', 'deposit_outflows': 'txn_date',
 'loan_yield_ratios': 'period_date', 'interest_income': 'accrual_month_end', 'fee_income': 'fee_date',
 'gross_revenue': 'revenue_date', 'deposit_snapshots': 'snapshot_date', 'deposit_snapshot_holders': 'snapshot_date',
 'new_deposit_accounts': 'opened_date', 'deposit_flows': 'txn_date', 'loan_to_deposit': 'snapshot_date',
 'active_customers': 'snapshot_date', 'new_customers': 'created_at', 'households_with_active_loan': 'snapshot_date',
 'support_calls': 'call_date', 'calls_per_active_customer': 'period_date', 'complaints_opened': 'opened_date',
 'complaints_resolved': 'resolved_date', 'campaign_contacts': 'contact_date',
}

# R25 population per metric: the WHERE that decides whether a row exists (None: every base record).
# M26, M30, M31 keep rows of their wider population so that R14 / the M26 cut-off show as null.
ACT = "active"
ROWPOP = {
 'M02': ACT, 'M04': ACT, 'M05': ACT, 'M06': ACT, 'M07': ACT, 'M08': ACT, 'M10': ACT,
 'M20': "decision IN ('approved','declined')", 'M21': "decision='approved'", 'M22': "decision IN ('approved','declined')",
 'M23': "decision IN ('approved','declined')", 'M24': "decision='withdrawn'", 'M25': "decision IN ('approved','declined')",
 'M26': "decision='approved'",
 'M32': "kind='co'", 'M33': "kind='rec'", 'M41': ACT, 'M43': ACT,
 'M45': "direction='credit'", 'M46': "direction='debit'",
 'M58': "consent", 'M59': "consent", 'M60': "NOT consent",
}
# R15: records whose customers are behind a row (population, or the denominator's population for a ratio)
R15POP = dict(ROWPOP)
R15POP.update({
 'M26': "decision='approved' AND d<=DATE '2026-08-01'", 'M30': "judged", 'M31': "judged",
 'M35': "kind='bal'", 'M39': "kind='bal'", 'M48': "kind='dep'", 'M55': "kind='act'",
})

PROBES = []
def P(metric, grain, rng, dims=(), filters=None, fy=None, note=''):
    """grain: None (single total over rng), day/month/quarter/year, or fy/fq/fp (fiscal; fy = list of fiscal years)."""
    PROBES.append(dict(id=f"P{len(PROBES)+1:03d}", metric=metric, grain=grain, rng=rng, dims=list(dims),
                       filters=filters or {}, fy=fy, note=note))

D = lambda d: (d, d)
Y = lambda y: (f"{y}-01-01", f"{y}-12-31")
ALL = ("2023-11-01", "2026-09-30")

# ---- loan snapshot metrics M01-M11
P('M01', None, D('2026-09-30'), note='R2: no USD rate on 2026-09-30, latest earlier (09-29)')
P('M01', None, D('2024-03-31'), ['currency_code'], note='R2: Sunday after Good Friday, rate of 2024-03-28')
P('M01', None, D('2025-06-30'), ['region_code'], note='R8 current address')
P('M01', None, D('2024-12-31'), ['branch_id'], note='R10 branch at origination')
P('M01', 'month', ('2026-01-01', '2026-09-30'), note='R5 per month-end')
P('M01', None, D('2025-12-31'), ['collateral_type'], note='collateral type incl. none')
P('M01', None, D('2025-03-31'), ['segment'], note='R9 segment on snapshot date')
P('M01', None, D('2026-09-30'), ['officer_id'], filters={'currency_code': ['USD']}, note='officer, USD filter')
P('M02', None, D('2026-09-30'), ['product_code'])
P('M02', None, D('2024-06-30'), ['collateral_type'], note='collateral type incl. none, rows do not add up')
P('M02', None, D('2023-11-30'), ['age_band'], note='R9 age band on snapshot date')
P('M02', 'month', ('2024-01-01', '2024-06-30'), ['currency_code'])
P('M03', None, D('2026-09-30'), note='R11 distinct customers any role')
P('M03', None, D('2025-09-30'), ['product_code'], note='R11 counts once per product held')
P('M03', None, D('2024-12-31'), ['region_code'], note='R11 own region')
P('M03', None, D('2026-06-30'), ['segment'], note='R11 own segment')
P('M03', None, D('2025-03-31'), ['branch_id'], note='R11 loan attribute: branch')
P('M04', None, D('2026-09-30'))
P('M04', None, D('2025-12-31'), ['product_family'])
P('M04', 'month', ('2024-07-01', '2024-12-31'), ['currency_code'])
P('M05', 'month', ('2025-01-01', '2025-12-31'))
P('M05', None, D('2026-09-30'), ['region_code'])
P('M06', None, D('2026-09-30'), ['product_code'])
P('M06', None, D('2024-09-30'), ['age_band'])
P('M07', None, D('2026-08-31'), note='R2 Monday 08-31')
P('M07', None, D('2025-06-30'), ['currency_code'])
P('M08', None, D('2024-03-31'))
P('M08', None, D('2026-09-30'), ['branch_id'])
P('M09', 'month', ('2026-01-01', '2026-09-30'))
P('M09', None, D('2025-09-30'), ['segment'])
P('M10', None, D('2026-09-30'))
P('M10', None, D('2023-11-30'), ['product_code'], note='carried-over modifications before 2023-11-01')
P('M11', None, D('2026-09-30'))
P('M11', None, D('2024-12-31'), ['product_family'])
P('M11', None, D('2026-09-30'), ['currency_code'])
# ---- originations M12-M18
P('M12', 'fy', ALL, fy=[2024], note='R4: FY2024 starts 2023-10-29; carried-over loans 10-29..10-31 excluded')
P('M12', 'year', Y(2023), note='R4 incomplete year 2023')
P('M12', 'quarter', Y(2025), ['channel'])
P('M12', 'year', Y(2025), ['branch_id'], note='R10')
P('M12', 'fq', ALL, ['product_code'], fy=[2025])
P('M12', 'day', D('2024-08-18'), ['branch_id'], filters={'officer_id': ['314']}, note='R22/R10: officer changed branch on orig_date')
P('M12', 'day', D('2024-06-17'), ['branch_id'], filters={'officer_id': ['316']}, note='R22/R10: officer changed branch on orig_date')
P('M13', 'fy', ALL, ['currency_code'], fy=[2024], note='R4 + R2 on orig_date')
P('M13', 'month', ('2024-03-01', '2024-03-31'), ['region_code'])
P('M13', 'year', Y(2026), ['segment'], note='R4 incomplete 2026')
P('M13', 'day', ('2024-03-29', '2024-04-01'), filters={'currency_code': ['USD']}, note='R2 Good Friday/weekend fallback')
P('M14', 'year', Y(2025), ['product_code'])
P('M14', 'quarter', ('2024-01-01', '2024-03-31'))
P('M15', 'year', Y(2025), ['product_code'], note='weighted by CAD principal')
P('M15', 'fp', ALL, ['currency_code'], fy=[2026])
P('M16', 'year', Y(2024), ['product_code'])
P('M16', 'fy', ALL, fy=[2025])
P('M17', 'fy', ALL, fy=[2024], note='first orig_date incl. carried-over loans; R4')
P('M17', 'year', Y(2025), ['product_code'], note='classified by loans on first orig_date')
P('M17', 'quarter', ('2026-07-01', '2026-09-30'), ['channel'])
P('M17', 'month', ('2024-11-01', '2024-11-30'), ['region_code'])
P('M17', 'year', Y(2024), ['branch_id'])
P('M17', 'year', Y(2023), ['age_band'], note='R4 incomplete year')
P('M18', 'year', Y(2025))
P('M18', 'quarter', Y(2024), ['region_code'])
P('M18', 'fy', ALL, ['channel'], fy=[2026], note='R4: FY2026 P12 runs past the data')
# ---- applications M19-M26
P('M19', 'fy', ALL, ['channel'], fy=[2025])
P('M19', 'month', ('2026-09-01', '2026-09-30'), ['product_code'])
P('M19', 'year', Y(2024), ['segment'], note='segment on received_date')
P('M19', 'day', ('2024-03-29', '2024-03-31'), ['currency_code'])
P('M20', 'year', Y(2025), ['region_code'])
P('M20', 'fq', ALL, fy=[2026])
P('M21', 'quarter', Y(2025), ['product_code'])
P('M21', 'fy', ALL, ['currency_code'], fy=[2024])
P('M22', 'year', Y(2024), ['channel'], note='R12 ratio of totals')
P('M22', 'month', ('2026-01-01', '2026-09-30'))
P('M23', 'year', Y(2025), ['segment'], note='segment on decision_date')
P('M23', 'fy', ALL, ['product_family'], fy=[2025])
P('M24', 'year', Y(2025))
P('M24', 'quarter', Y(2026), ['channel'])
P('M25', 'year', Y(2025), note='R23 median')
P('M25', 'month', ('2024-02-01', '2024-02-29'), ['product_code'], note='R23 median')
P('M25', 'fq', ALL, ['channel'], fy=[2026], note='R23 median')
P('M25', 'day', ('2025-03-03', '2025-03-07'), note='R23 median, small groups')
P('M26', 'month', ('2026-05-01', '2026-09-30'), note='M26 cut-off 2026-08-01; Aug partial, Sep none')
P('M26', 'year', Y(2025), ['channel'])
P('M26', 'day', ('2026-07-30', '2026-08-03'), note='M26 cut-off day by day')
P('M26', 'fy', ALL, ['product_code'], fy=[2026], note='M26 cut-off inside FY2026')
# ---- payments M27-M31
P('M27', 'fy', ALL, fy=[2025])
P('M27', 'month', ('2026-09-01', '2026-09-30'), ['currency_code'], note='R2: 2026-09-30 falls back to 09-29')
P('M27', 'year', Y(2024), ['branch_id'])
P('M27', 'day', ('2024-03-29', '2024-04-01'), filters={'currency_code': ['USD']}, note='R2 fallback on holiday/weekend')
P('M28', 'quarter', Y(2025), ['product_code'])
P('M28', 'fy', ALL, ['region_code'], fy=[2026])
P('M28', 'year', Y(2023), ['age_band'], note='R4 incomplete')
P('M29', 'month', ('2026-01-01', '2026-09-30'))
P('M29', 'year', Y(2025), ['product_code'])
P('M29', 'fp', ALL, ['currency_code'], fy=[2024])
P('M30', 'month', ('2026-06-01', '2026-09-30'), note='R14: Sep 2026 unjudged -> null')
P('M30', 'year', Y(2025), ['region_code'])
P('M30', 'fp', ALL, fy=[2026], note='R14 within FY2026 periods')
P('M30', 'year', Y(2026), ['officer_id'], filters={'product_code': ['SBL']}, note='R14 partial year')
P('M31', 'month', ('2026-06-01', '2026-09-30'), note='R14: Sep 2026 unjudged -> null')
P('M31', 'quarter', ('2026-07-01', '2026-09-30'), ['product_code'], note='R14 quarter partly unjudged')
P('M31', 'fy', ALL, ['segment'], fy=[2024])
P('M31', 'day', ('2026-08-30', '2026-09-02'), note='R14 boundary 2026-08-31')
# ---- losses and income M32-M39
P('M32', 'year', Y(2025), ['product_code'])
P('M32', 'fy', ALL, fy=[2026])
P('M32', 'month', ('2026-09-01', '2026-09-30'), ['currency_code'])
P('M33', 'year', Y(2024), ['product_code'])
P('M33', 'quarter', Y(2026))
P('M34', 'year', Y(2025), ['region_code'])
P('M34', 'fy', ALL, ['segment'], fy=[2025], note='each part on its own date')
P('M34', 'month', ('2025-01-01', '2025-06-30'), ['officer_id'], filters={'product_code': ['AUTO']})
P('M35', 'year', Y(2023), note='R13 incomplete year: 2 month-ends')
P('M35', 'quarter', Y(2026), ['product_code'], note='R13')
P('M35', 'year', Y(2025), ['branch_id'], note='R13 by branch')
P('M35', 'month', ('2026-09-01', '2026-09-30'), ['currency_code'], note='R13 month; R2 fallback')
P('M36', 'month', ('2026-07-01', '2026-09-30'), ['currency_code'], note='R2: 2026-09-30 accruals use 09-29 rate')
P('M36', 'year', Y(2025), ['officer_id'], filters={'region_code': ['ON']})
P('M36', 'quarter', Y(2024), ['segment'])
P('M37', 'fy', ALL, ['fee_type'], fy=[2025])
P('M37', 'year', Y(2025), ['product_code'], note='any product')
P('M37', 'month', ('2024-03-01', '2024-03-31'), ['branch_id'], note='loan or account branch')
P('M37', 'day', ('2026-09-28', '2026-09-30'), ['currency_code'], note='R2 fallback')
P('M38', 'year', Y(2025))
P('M38', 'quarter', Y(2026), ['product_family'])
P('M38', 'month', ('2026-09-01', '2026-09-30'), ['branch_id'])
P('M38', 'year', Y(2024), ['age_band'], note='each part classified on its own date')
P('M39', 'year', Y(2024), note='R13')
P('M39', 'quarter', Y(2025), ['currency_code'], note='R13')
P('M39', 'year', Y(2026), ['region_code'], note='R13 incomplete year: 9 month-ends')
P('M39', 'quarter', ('2023-10-01', '2023-12-31'), ['officer_id'], filters={'product_code': ['MTG']}, note='R13 Q4 2023: 2 month-ends')
# ---- deposits M40-M48
P('M40', None, D('2026-09-30'), ['currency_code'], note='R2 fallback')
P('M40', 'month', Y(2025))
P('M40', None, D('2024-03-31'), ['branch_id'], note='R2 Good Friday fallback')
P('M40', None, D('2025-08-31'), ['product_code'], note='Sunday month-end')
P('M41', None, D('2026-09-30'), ['product_code'])
P('M41', None, D('2025-06-30'), ['age_band'])
P('M42', None, D('2026-09-30'), note='R11 any role')
P('M42', None, D('2025-12-31'), ['product_code'], note='R11 once per product')
P('M42', None, D('2024-06-30'), ['branch_id'])
P('M43', None, D('2026-09-30'), ['product_code'])
P('M43', None, D('2025-03-31'), ['segment'])
P('M44', 'fy', ALL, fy=[2024], note='R4: FY2024 accounts opened 10-29..10-31 excluded')
P('M44', 'year', Y(2025), ['product_code'])
P('M44', 'quarter', Y(2024), ['branch_id'])
P('M44', 'year', Y(2023), ['region_code'], note='R4 incomplete year')
P('M45', 'month', ('2026-09-01', '2026-09-30'), ['currency_code'])
P('M45', 'fy', ALL, ['product_code'], fy=[2025])
P('M46', 'year', Y(2025), ['region_code'])
P('M46', 'fp', ALL, fy=[2026])
P('M47', 'quarter', Y(2025))
P('M47', 'year', Y(2024), ['segment'])
P('M47', 'day', ('2024-03-29', '2024-04-01'), ['currency_code'], note='R2 fallback')
P('M48', None, D('2026-09-30'), note='R2 fallback both sides')
P('M48', None, D('2025-12-31'), ['currency_code'], note='own primary customers')
P('M48', None, D('2024-03-31'), ['region_code'])
P('M48', 'month', Y(2025), ['segment'], note='segment of each side on snapshot date')
# ---- customers M49-M53
P('M49', None, D('2026-09-30'))
P('M49', None, D('2025-09-30'), ['product_code'], note='R11 once per product')
P('M49', None, D('2024-12-31'), ['region_code'])
P('M49', 'month', ('2026-04-01', '2026-09-30'), ['age_band'])
P('M50', 'fy', ALL, fy=[2024], note='R4: customers created 10-29..10-31 excluded')
P('M50', 'year', Y(2025), ['region_code'])
P('M50', 'quarter', Y(2026), ['segment'], note='segment on created_at')
P('M50', 'month', ('2023-11-01', '2023-12-31'), ['age_band'])
P('M51', None, D('2026-09-30'))
P('M51', None, D('2025-06-30'), ['age_band'])
P('M51', None, D('2024-12-31'), ['region_code'])
P('M52', None, D('2026-09-30'))
P('M52', None, D('2024-12-31'), ['segment'])
P('M52', 'month', ('2025-01-01', '2025-06-30'))
P('M53', None, D('2026-09-30'), note='R22 membership on date')
P('M53', 'month', Y(2025))
P('M53', None, D('2023-11-30'))
# ---- service and marketing M54-M60
P('M54', 'month', ('2026-01-01', '2026-09-30'), note='R24 call date')
P('M54', 'year', Y(2025), ['branch_id'], note='handling branch')
P('M54', 'day', ('2024-03-09', '2024-03-11'), note='R24 around DST change')
P('M54', 'fy', ALL, ['reason_code'], fy=[2025])
P('M54', 'day', ('2023-11-01', '2023-11-02'), ['region_code'])
P('M55', 'month', ('2026-01-01', '2026-09-30'))
P('M55', 'month', ('2025-01-01', '2025-03-31'), ['region_code'])
P('M55', 'month', ('2024-06-01', '2024-06-30'), ['segment'], note='each part on own date')
P('M56', 'year', Y(2025), ['category'])
P('M56', 'fy', ALL, ['segment'], fy=[2026])
P('M56', 'month', ('2026-09-01', '2026-09-30'), ['age_band'])
P('M57', 'year', Y(2025))
P('M57', 'quarter', Y(2026), ['category'])
P('M57', 'fq', ALL, ['region_code'], fy=[2024])
P('M58', 'year', Y(2025), ['campaign_channel'], note='R19 consent')
P('M58', 'fy', ALL, fy=[2025])
P('M58', 'quarter', Y(2024), ['campaign_id'])
P('M59', 'year', Y(2025), ['campaign_id'])
P('M59', 'quarter', Y(2024), ['segment'])
P('M59', 'fy', ALL, ['age_band'], fy=[2026])
P('M60', 'year', Y(2025))
P('M60', 'year', Y(2026), ['campaign_channel'])
P('M60', 'month', ('2024-01-01', '2024-06-30'), ['region_code'])

# ---- extra probes aimed at groups where a ratio's or a filtered sum's numerator is empty
P('M09', None, D('2026-09-30'), ['officer_id'], note='zero-numerator groups (no 90+ balance)')
P('M08', None, D('2026-09-30'), ['officer_id'], note='zero 90+ balance groups')
P('M07', None, D('2023-11-30'), ['region_code'], note='zero 30+ balance groups')
P('M11', None, D('2026-09-30'), ['product_code'], note='unsecured products -> 0%')
P('M18', 'year', Y(2025), ['product_code'], note='products without USD loans -> 0%')
P('M18', 'month', ('2025-01-01', '2025-03-31'), ['branch_id'], note='branches without USD loans')
P('M33', 'month', ('2025-01-01', '2025-03-31'), ['region_code'], note='groups with charge-offs but no recoveries')
P('M32', 'month', ('2025-01-01', '2025-03-31'), ['region_code'], note='groups with recoveries but no charge-offs')
P('M35', 'month', ('2025-01-01', '2025-03-31'), ['region_code'], note='R13 groups with no charge-offs')
P('M10', None, D('2023-11-30'), ['region_code'], note='groups with no modified loans')
P('M05', None, D('2026-09-30'), ['officer_id'], filters={'product_code': ['SBL']}, note='groups with no delinquency')
P('M59', 'month', ('2025-01-01', '2025-03-31'), ['campaign_id'], note='campaign months with no response')
P('M60', 'quarter', Y(2025), ['campaign_id'], note='campaigns with zero breaches')
P('M26', 'month', ('2025-01-01', '2025-03-31'), ['product_code'], note='pull-through by product')
P('M57', 'month', ('2025-01-01', '2025-03-31'), ['category'], note='categories with no within-15 resolution')
P('M46', 'day', ('2025-06-01', '2025-06-01'), ['branch_id'], note='Sunday: branches with credits but no debits')
P('M45', 'day', ('2025-06-01', '2025-06-01'), ['branch_id'], note='Sunday: branches with debits but no credits')
P('M47', 'day', ('2025-06-01', '2025-06-01'), ['branch_id'])
P('M31', 'month', ('2025-01-01', '2025-03-31'), ['branch_id'], filters={'product_code': ['SBL']}, note='groups with zero missed')
P('M24', 'month', ('2025-01-01', '2025-03-31'), ['region_code'], note='zero withdrawals groups')
P('M34', 'month', ('2025-01-01', '2025-03-31'), ['region_code'], note='groups with only charge-offs or only recoveries')
P('M47', 'day', ('2025-06-01', '2025-06-07'), ['product_code'], note='groups with one flow direction only')
P('M46', 'day', ('2025-06-01', '2025-06-07'), ['product_code'], note='groups with no debits')
P('M38', 'quarter', ('2025-01-01', '2025-06-30'), ['product_code'], note='deposit products: fees only, no interest part')
P('M08', None, D('2025-06-30'), ['product_code'], filters={'region_code': ['YT']}, note='zero 90+ balance groups')
P('M45', 'month', ('2025-01-01', '2025-03-31'), ['product_code'], filters={'region_code': ['NU']})

# ---- round 2: R25 population probes (0 versus no row)
R25_START = len(PROBES)
P('M33', 'year', Y(2025), ['officer_id'], note='R25: officers with charge-offs but no recoveries have no M33 row')
P('M32', 'month', ('2026-01-01', '2026-09-30'), ['product_code'], note='R25: groups with recoveries only have no M32 row')
P('M45', 'day', ('2025-06-01', '2025-06-07'), ['product_code'], note='R25: groups with no credits have no M45 row')
P('M46', 'day', ('2025-06-01', '2025-06-07'), ['branch_id'], filters={'product_code': ['GIC']}, note='R25: GIC branch-days with no debits have no M46 row')
P('M07', None, D('2026-09-30'), ['officer_id'], note='R25: active loans, none 30+ -> 0')
P('M09', None, D('2023-11-30'), ['region_code'], note='R25: M09 numerator 0, not empty')
P('M11', None, D('2025-06-30'), ['region_code'], filters={'product_code': ['PERS']}, note='R25: unsecured product -> 0%')
P('M18', 'quarter', Y(2026), ['product_code'], note='R25: products without USD loans -> 0%')
P('M34', 'month', ('2025-01-01', '2025-06-30'), ['officer_id'], note='R25: M34 row exists with one part only')
P('M47', 'day', ('2025-06-01', '2025-06-07'), ['branch_id'], filters={'product_code': ['GIC']}, note='R25: M47 row exists with one direction only')
P('M08', 'month', ('2026-01-01', '2026-09-30'), ['segment'], filters={'region_code': ['NU']}, note='R25: 0 rows for 90+ balance')
P('M33', 'fq', ALL, ['region_code'], fy=[2026], note='R25 at fiscal grain')
P('M10', None, D('2023-11-30'), ['officer_id'], note='population of M10 (R15 helper check)')
P('M31', 'month', ('2026-01-01', '2026-09-30'), ['region_code'], note='population of M31 (R15 helper check), R14')
P('M53', 'month', ('2026-01-01', '2026-09-30'), note='R15 customers behind M53')
P('M51', None, D('2026-09-30'), ['segment'], note='R15: counted customers')
P('M24', 'year', Y(2025), ['channel'], note='population of M24')
P('M21', 'month', ('2026-07-01', '2026-09-30'), ['product_code'], note='population of M21')
