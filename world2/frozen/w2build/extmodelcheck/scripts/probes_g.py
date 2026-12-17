"""R15 helper spot checks: distinct customers, any role, behind each row (manual R15; addendum E1 for YoY and ratios)."""
from build import mk
from facts import with_fact
P = []
def add(pid, eids, desc, cq, sql, keys, vals):
    p = mk(pid, eids, desc, cq, sql, keys, vals); p['strict'] = True; P.append(p)

c = 'ext_loan_payments_mtg'
add('G01', ['E025'], 'R15 helper for E025 MTG collections by month x region: customers any role on the loans of the payments',
    {'measures': [f'{c}.r15_e025_customers'], 'dimensions': [f'{c}.region_code'],
     'timeDimensions': [{'dimension': f'{c}.paid_date', 'granularity': 'month', 'dateRange': ['2025-01-01', '2025-03-31']}]},
    with_fact('pay') + """SELECT date_trunc('month',p.dt)::date AS m, p.region, COUNT(DISTINCT lb.customer_id) AS v
FROM pay p JOIN loan_borrowers lb ON lb.loan_id=p.loan_id
WHERE p.product_code='MTG' AND p.dt BETWEEN '2025-01-01' AND '2025-03-31' GROUP BY 1,2""",
    [(f'{c}.paid_date.month', 'm', 'date'), (f'{c}.region_code', 'region', 'str')], [(f'{c}.r15_e025_customers', 'v', 'count')])

c = 'ext_active_deposit_accounts'
add('G02', ['E133'], 'R15 helper for E133 median deposit balance by product on 2025-02-28: customers any role on the active accounts',
    {'measures': [f'{c}.r15_e133_customers'], 'dimensions': [f'{c}.product_code'],
     'timeDimensions': [{'dimension': f'{c}.snapshot_date', 'dateRange': ['2025-02-28', '2025-02-28']}]},
    with_fact('dsnap') + """SELECT s.product_code, COUNT(DISTINCT ah.customer_id) AS v FROM dsnap s JOIN account_holders ah ON ah.account_id=s.account_id
WHERE s.active AND s.dt='2025-02-28' GROUP BY 1""",
    [(f'{c}.product_code', 'product_code', 'str')], [(f'{c}.r15_e133_customers', 'v', 'count')])

c = 'ext_yoy_collections'
add('G03', ['E125'], 'R15 helper for E125 by month x region: smaller of the two customer counts (E1)',
    {'measures': [f'{c}.r15_e125_customers'], 'dimensions': [f'{c}.region_code'],
     'timeDimensions': [{'dimension': f'{c}.report_date', 'granularity': 'month', 'dateRange': ['2025-01-01', '2025-02-28']}]},
    with_fact('pay') + """, v AS (SELECT date_trunc('month',p.dt)::date AS m, p.region, COUNT(DISTINCT lb.customer_id) AS n
  FROM pay p JOIN loan_borrowers lb ON lb.loan_id=p.loan_id GROUP BY 1,2)
SELECT c.m, c.region, LEAST(c.n, e.n) AS v FROM v c JOIN v e ON e.m=(c.m - INTERVAL '1 year')::date AND e.region=c.region
WHERE c.m BETWEEN '2025-01-01' AND '2025-02-28'""",
    [(f'{c}.report_date.month', 'm', 'date'), (f'{c}.region_code', 'region', 'str')], [(f'{c}.r15_e125_customers', 'v', 'count')])

c = 'ext_applications_per_1000_active_customers'
add('G04', ['E134'], 'R15 helper for E134 by month x region: the denominator\'s customers (active customers)',
    {'measures': [f'{c}.r15_e134_customers'], 'dimensions': [f'{c}.region_code'],
     'timeDimensions': [{'dimension': f'{c}.period_date', 'granularity': 'month', 'dateRange': ['2025-05-01', '2025-06-30']}]},
    with_fact('hold') + """SELECT date_trunc('month',dt)::date AS m, region, COUNT(DISTINCT cust) AS v FROM hold
WHERE dt BETWEEN '2025-05-01' AND '2025-06-30' GROUP BY 1,2""",
    [(f'{c}.period_date.month', 'm', 'date'), (f'{c}.region_code', 'region', 'str')], [(f'{c}.r15_e134_customers', 'v', 'count')])

c = 'ext_trailing_3m_net_charge_offs'
add('G05', ['E057'], 'R15 helper for E057 as of 2025-06-30 x product: customers any role on loans of charge-offs and recoveries in the window',
    {'measures': [f'{c}.r15_e057_customers'], 'dimensions': [f'{c}.product_code'],
     'timeDimensions': [{'dimension': f'{c}.as_of_date', 'dateRange': ['2025-06-30', '2025-06-30']}]},
    with_fact('co', 'rec') + """, u AS (SELECT loan_id, product_code FROM co WHERE dt BETWEEN '2025-04-01' AND '2025-06-30'
  UNION SELECT loan_id, product_code FROM rec WHERE dt BETWEEN '2025-04-01' AND '2025-06-30')
SELECT u.product_code, COUNT(DISTINCT lb.customer_id) AS v FROM u JOIN loan_borrowers lb ON lb.loan_id=u.loan_id GROUP BY 1""",
    [(f'{c}.product_code', 'product_code', 'str')], [(f'{c}.r15_e057_customers', 'v', 'count')])

c = 'ext_collections_vs_scheduled'
add('G06', ['E135'], 'R15 helper for E135 by month x product: customers any role on the loans of the installments due (denominator)',
    {'measures': [f'{c}.r15_e135_customers'], 'dimensions': [f'{c}.product_code'],
     'timeDimensions': [{'dimension': f'{c}.event_date', 'granularity': 'month', 'dateRange': ['2026-08-01', '2026-09-30']}]},
    with_fact('sched') + """SELECT date_trunc('month',s.dt)::date AS m, s.product_code, COUNT(DISTINCT lb.customer_id) AS v
FROM sched s JOIN loan_borrowers lb ON lb.loan_id=s.loan_id WHERE s.dt BETWEEN '2026-08-01' AND '2026-09-30' GROUP BY 1,2""",
    [(f'{c}.event_date.month', 'm', 'date'), (f'{c}.product_code', 'product_code', 'str')], [(f'{c}.r15_e135_customers', 'v', 'count')])
PROBES = P
