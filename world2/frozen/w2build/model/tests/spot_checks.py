"""Spot checks: Cube results vs independently written SQL (psql, read-only).

The SQL here is written separately from the model SQL: FX via a per-row lookup of the latest rate on or
before the date, test exclusion via right(email, 20), history lookups via correlated subqueries.
"""
import json
import subprocess
from decimal import Decimal
from cube_query import load

TEST = "right(c.email, 20) = '@test.harbourline.ca'"
NOT_TEST_LOAN = f"NOT EXISTS (SELECT 1 FROM loan_borrowers b JOIN customers c USING (customer_id) WHERE b.loan_id = {{l}}.loan_id AND {TEST})"
NOT_TEST_ACCT = f"NOT EXISTS (SELECT 1 FROM account_holders h JOIN customers c USING (customer_id) WHERE h.account_id = {{a}}.account_id AND {TEST})"


def rate(d, cur):
    return (f"(CASE WHEN {cur} = 'CAD' THEN 1 ELSE (SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = 'USD' "
            f"AND r.rate_date <= {d} ORDER BY r.rate_date DESC LIMIT 1) END)")


def seg(cust, d):
    return (f"(SELECT h.segment FROM customer_segment_history h WHERE h.customer_id = {cust} AND h.valid_from <= {d} "
            f"AND COALESCE(h.valid_to, DATE '9999-12-31') > {d})")


def region(cust):
    return f"(SELECT a.province_code FROM addresses a WHERE a.customer_id = {cust} AND a.valid_to IS NULL)"


def primary(loan):
    return f"(SELECT b.customer_id FROM loan_borrowers b WHERE b.loan_id = {loan} AND b.role = 'primary')"


def aprimary(acct):
    return f"(SELECT h.customer_id FROM account_holders h WHERE h.account_id = {acct} AND h.role = 'primary')"


def ageband(cust, d):
    y = f"extract(year FROM age({d}, (SELECT birth_date FROM customers WHERE customer_id = {cust})))"
    return f"(CASE WHEN {y} >= 60 THEN '60 and over' WHEN {y} >= 45 THEN '45 to 59' WHEN {y} >= 30 THEN '30 to 44' ELSE 'under 30' END)"


def branch(loan_alias):
    return (f"(SELECT o.branch_id FROM officer_branch_history o WHERE o.officer_id = {loan_alias}.officer_id "
            f"AND o.valid_from <= {loan_alias}.orig_date AND COALESCE(o.valid_to, DATE '9999-12-31') > {loan_alias}.orig_date)")


def psql(sql):
    out = subprocess.run(["psql", "-h", "127.0.0.1", "-p", "5433", "-U", "w2_reader", "-d", "world2", "-X", "-A",
                          "-t", "-F", "|", "-c", sql], capture_output=True, text=True, check=True).stdout
    rows = [ln.split("|") for ln in out.strip().splitlines() if ln.strip()]
    return rows


CHECKS = []


def check(cid, metrics, cube_q, sql, key_dims, measures):
    CHECKS.append(dict(id=cid, metrics=metrics, cube=cube_q, sql=sql, key_dims=key_dims, measures=measures))


# 1. M01, M02, M05, M09 by product at 2025-06-30
check("C01", "M01, M02, M05, M09 by product, snapshot 2025-06-30",
      {"measures": ["loan_snapshots.m01_outstanding_loan_balance", "loan_snapshots.m02_active_loans",
                    "loan_snapshots.m05_30_day_delinquency_rate", "loan_snapshots.m09_90_day_delinquent_balance_share"],
       "dimensions": ["loan_snapshots.product_code"],
       "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]},
      f"""SELECT l.product_code,
  SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')}),
  COUNT(*) FILTER (WHERE s.balance > 0),
  100.0 * COUNT(*) FILTER (WHERE s.balance > 0 AND s.days_past_due >= 30) / COUNT(*) FILTER (WHERE s.balance > 0),
  100.0 * SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')}) FILTER (WHERE s.balance > 0 AND s.days_past_due >= 90)
        / SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')})
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
WHERE s.snapshot_date = DATE '2025-06-30' AND {NOT_TEST_LOAN.format(l='l')}
GROUP BY 1""", ["loan_snapshots.product_code"], 4)

# 2. M04, M07, M08, M10, M11 by primary's segment on 2024-03-31
check("C02", "M04, M07, M08, M10, M11 by segment (primary, on snapshot date), snapshot 2024-03-31",
      {"measures": ["loan_snapshots.m04_average_balance_per_active_loan", "loan_snapshots.m07_30_day_delinquent_balance",
                    "loan_snapshots.m08_90_day_delinquent_balance", "loan_snapshots.m10_modified_active_loans",
                    "loan_snapshots.m11_secured_balance_share"],
       "dimensions": ["loan_snapshots.segment"],
       "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2024-03-31", "2024-03-31"]}]},
      f"""WITH x AS (
  SELECT s.*, l.currency_code, s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')} AS bal,
         {seg(primary('s.loan_id'), 's.snapshot_date')} AS segment,
         (SELECT COUNT(*) FROM loan_modifications m WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date) > 0 AS modified,
         (SELECT COUNT(*) FROM loan_collateral k WHERE k.loan_id = s.loan_id) > 0 AS secured
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
  WHERE s.snapshot_date = DATE '2024-03-31' AND {NOT_TEST_LOAN.format(l='l')})
SELECT segment,
  SUM(bal) FILTER (WHERE balance > 0) / COUNT(*) FILTER (WHERE balance > 0),
  COALESCE(SUM(bal) FILTER (WHERE balance > 0 AND days_past_due >= 30), 0),
  COALESCE(SUM(bal) FILTER (WHERE balance > 0 AND days_past_due >= 90), 0),
  COUNT(*) FILTER (WHERE balance > 0 AND modified),
  100.0 * SUM(bal) FILTER (WHERE balance > 0 AND secured) / SUM(bal)
FROM x GROUP BY 1""", ["loan_snapshots.segment"], 5)

# 3. M03 by customer's own region, 2025-06-30
check("C03", "M03 by region (each borrower's own current province), snapshot 2025-06-30",
      {"measures": ["loan_snapshot_borrowers.m03_active_borrowers"], "dimensions": ["loan_snapshot_borrowers.region_code"],
       "timeDimensions": [{"dimension": "loan_snapshot_borrowers.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]},
      f"""SELECT {region('b.customer_id')} AS reg, COUNT(DISTINCT b.customer_id)
FROM loan_balance_snapshots s JOIN loan_borrowers b ON b.loan_id = s.loan_id JOIN customers c ON c.customer_id = b.customer_id
WHERE s.snapshot_date = DATE '2025-06-30' AND s.balance > 0 AND NOT ({TEST})
GROUP BY 1""", ["loan_snapshot_borrowers.region_code"], 1)

# 4. M01 by branch (R10) and M06 at 2026-09-30
check("C04", "M01, M06 by branch (officer's branch on orig_date, R10), snapshot 2026-09-30",
      {"measures": ["loan_snapshots.m01_outstanding_loan_balance", "loan_snapshots.m06_90_day_delinquency_rate"],
       "dimensions": ["loan_snapshots.branch_id"],
       "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]},
      f"""SELECT {branch('l')} AS br,
  SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')}),
  100.0 * COUNT(*) FILTER (WHERE s.balance > 0 AND s.days_past_due >= 90) / COUNT(*) FILTER (WHERE s.balance > 0)
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
WHERE s.snapshot_date = DATE '2026-09-30' AND {NOT_TEST_LOAN.format(l='l')}
GROUP BY 1""", ["loan_snapshots.branch_id"], 2)

# 5. M12-M16, M18 by age band, calendar 2025-Q1
check("C05", "M12, M13, M14, M15, M16, M18 by age band (primary, on orig_date), calendar 2025-Q1",
      {"measures": ["new_loans.m12_new_loans", "new_loans.m13_new_loan_volume", "new_loans.m14_average_new_loan_size",
                    "new_loans.m15_weighted_average_rate", "new_loans.m16_weighted_average_term",
                    "new_loans.m18_usd_share_of_new_volume"],
       "dimensions": ["new_loans.age_band"],
       "timeDimensions": [{"dimension": "new_loans.orig_date", "dateRange": ["2025-01-01", "2025-03-31"]}]},
      f"""WITH x AS (SELECT l.*, l.principal / 100.0 * {rate('l.orig_date', 'l.currency_code')} AS p,
                 {ageband(primary('l.loan_id'), 'l.orig_date')} AS ab
  FROM loans l WHERE l.orig_date BETWEEN DATE '2025-01-01' AND DATE '2025-03-31' AND {NOT_TEST_LOAN.format(l='l')})
SELECT ab, COUNT(*), SUM(p), SUM(p) / COUNT(*), SUM(annual_rate_bps * p) / SUM(p) / 100, SUM(term_months * p) / SUM(p),
       100.0 * COALESCE(SUM(p) FILTER (WHERE currency_code = 'USD'), 0) / SUM(p)
FROM x GROUP BY 1""", ["new_loans.age_band"], 6)

# 6. M17 by fiscal quarter of FY2025
check("C06", "M17 new borrowers by fiscal quarter, fiscal year 2025",
      {"measures": ["new_borrowers.m17_new_borrowers"], "dimensions": ["new_borrowers.fiscal_quarter"],
       "filters": [{"member": "new_borrowers.fiscal_year", "operator": "equals", "values": ["2025"]}]},
      f"""WITH fl AS (SELECT b.customer_id, MIN(l.orig_date) AS d FROM loan_borrowers b JOIN loans l ON l.loan_id = b.loan_id
            JOIN customers c ON c.customer_id = b.customer_id WHERE NOT ({TEST}) GROUP BY 1)
SELECT f.fiscal_quarter, COUNT(*) FROM fl JOIN fiscal_calendar f ON f.calendar_date = fl.d
WHERE f.fiscal_year = 2025 AND fl.d >= DATE '2023-11-01' GROUP BY 1""", ["new_borrowers.fiscal_quarter"], 1)

# 7. M19 by channel 2025; M20-M23 by channel 2025
check("C07", "M19 applications received by channel, calendar year 2025",
      {"measures": ["applications_received.m19_applications_received"], "dimensions": ["applications_received.channel"],
       "timeDimensions": [{"dimension": "applications_received.received_date", "dateRange": ["2025-01-01", "2025-12-31"]}]},
      f"""SELECT a.channel, COUNT(*) FROM loan_applications a JOIN customers c ON c.customer_id = a.customer_id
WHERE a.received_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND NOT ({TEST}) GROUP BY 1""",
      ["applications_received.channel"], 1)
check("C08", "M20, M21, M22, M23, M24 by channel, calendar year 2025 (decision_date)",
      {"measures": ["applications_decided.m20_applications_decided", "applications_decided.m21_approvals",
                    "applications_decided.m22_approval_rate", "applications_decided.m23_decline_rate",
                    "applications_decided.m24_withdrawals"], "dimensions": ["applications_decided.channel"],
       "timeDimensions": [{"dimension": "applications_decided.decision_date", "dateRange": ["2025-01-01", "2025-12-31"]}]},
      f"""SELECT a.channel, COUNT(*) FILTER (WHERE decision IN ('approved', 'declined')), COUNT(*) FILTER (WHERE decision = 'approved'),
  100.0 * COUNT(*) FILTER (WHERE decision = 'approved') / COUNT(*) FILTER (WHERE decision IN ('approved', 'declined')),
  100.0 * COUNT(*) FILTER (WHERE decision = 'declined') / COUNT(*) FILTER (WHERE decision IN ('approved', 'declined')),
  COUNT(*) FILTER (WHERE decision = 'withdrawn')
FROM loan_applications a JOIN customers c ON c.customer_id = a.customer_id
WHERE a.decision_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND NOT ({TEST}) GROUP BY 1""",
      ["applications_decided.channel"], 5)

# 9. M25 median by product, 2024-07 (median computed by explicit middle-value averaging, R23)
check("C09", "M25 median days to decision by product, July 2024",
      {"measures": ["applications_decided.m25_median_days_to_decision"], "dimensions": ["applications_decided.product_code"],
       "timeDimensions": [{"dimension": "applications_decided.decision_date", "dateRange": ["2024-07-01", "2024-07-31"]}]},
      f"""WITH x AS (SELECT a.product_code, a.decision_date - a.received_date AS d,
          ROW_NUMBER() OVER (PARTITION BY a.product_code ORDER BY a.decision_date - a.received_date) AS rn,
          COUNT(*) OVER (PARTITION BY a.product_code) AS n
  FROM loan_applications a JOIN customers c ON c.customer_id = a.customer_id
  WHERE a.decision IN ('approved', 'declined') AND a.decision_date BETWEEN DATE '2024-07-01' AND DATE '2024-07-31' AND NOT ({TEST}))
SELECT product_code, AVG(d) FROM x WHERE rn IN ((n + 1) / 2, (n + 2) / 2) GROUP BY 1""",
      ["applications_decided.product_code"], 1)

# 10. M26 by product 2025
check("C10", "M26 pull-through rate by product, calendar year 2025",
      {"measures": ["applications_decided.m26_pull_through_rate"], "dimensions": ["applications_decided.product_code"],
       "timeDimensions": [{"dimension": "applications_decided.decision_date", "dateRange": ["2025-01-01", "2025-12-31"]}]},
      f"""SELECT a.product_code, 100.0 * COUNT(l.loan_id) / COUNT(*)
FROM loan_applications a JOIN customers c ON c.customer_id = a.customer_id
LEFT JOIN loans l ON l.application_id = a.application_id AND l.orig_date <= DATE '2026-09-30'
WHERE a.decision = 'approved' AND a.decision_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND NOT ({TEST}) GROUP BY 1""",
      ["applications_decided.product_code"], 1)

# 11. M27, M28 for fiscal FY2026 period 3 by currency
check("C11", "M27, M28 by currency, fiscal year 2026 period 3",
      {"measures": ["loan_payments_posted.m27_collections", "loan_payments_posted.m28_interest_collected"],
       "dimensions": ["loan_payments_posted.currency_code"],
       "filters": [{"member": "loan_payments_posted.fiscal_year", "operator": "equals", "values": ["2026"]},
                   {"member": "loan_payments_posted.fiscal_period", "operator": "equals", "values": ["3"]}]},
      f"""SELECT l.currency_code, SUM(p.amount / 100.0 * {rate('p.paid_date', 'l.currency_code')}),
       SUM(p.interest_part / 100.0 * {rate('p.paid_date', 'l.currency_code')})
FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
JOIN fiscal_calendar f ON f.calendar_date = p.paid_date
WHERE p.status = 'posted' AND f.fiscal_year = 2026 AND f.fiscal_period = 3 AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1""",
      ["loan_payments_posted.currency_code"], 2)

# 12. M29, M30, M31 per month Jul-Sep 2026 (R14 judging cut-off)
check("C12", "M29, M30, M31 by month, July to September 2026 (R14: September all unjudged, so no rate and no missed count)",
      {"measures": ["loan_installments.m29_installments_due", "loan_installments.m30_on_time_payment_rate",
                    "loan_installments.m31_missed_installments"],
       "timeDimensions": [{"dimension": "loan_installments.due_date", "granularity": "month",
                           "dateRange": ["2026-07-01", "2026-09-30"]}]},
      f"""WITH i AS (SELECT p.loan_id, p.installment_no, p.due_date,
          EXISTS (SELECT 1 FROM loan_payments q WHERE q.loan_id = p.loan_id AND q.installment_no = p.installment_no
                  AND q.status = 'posted' AND q.paid_date - q.due_date <= 5) AS ot,
          EXISTS (SELECT 1 FROM loan_payments q WHERE q.loan_id = p.loan_id AND q.installment_no = p.installment_no
                  AND q.status = 'posted' AND q.paid_date - q.due_date <= 30) AS p30
  FROM (SELECT DISTINCT loan_id, installment_no, due_date FROM loan_payments
        WHERE due_date BETWEEN DATE '2026-07-01' AND DATE '2026-09-30') p
  JOIN loans l ON l.loan_id = p.loan_id WHERE {NOT_TEST_LOAN.format(l='l')})
SELECT to_char(date_trunc('month', due_date), 'YYYY-MM-DD') || 'T00:00:00.000', COUNT(*),
  100.0 * COUNT(*) FILTER (WHERE ot AND due_date <= DATE '2026-08-31') / NULLIF(COUNT(*) FILTER (WHERE due_date <= DATE '2026-08-31'), 0),
  CASE WHEN COUNT(*) FILTER (WHERE due_date <= DATE '2026-08-31') = 0 THEN NULL
       ELSE COUNT(*) FILTER (WHERE NOT p30 AND due_date <= DATE '2026-08-31') END
FROM i GROUP BY 1""", ["loan_installments.due_date.month"], 3)

# 13. M32-M34 by branch 2024
check("C13", "M32 (charge_offs), M33 (recoveries), M34 (loan_losses) by branch, calendar year 2024: three queries joined on branch",
      [{"measures": ["charge_offs.m32_gross_charge_offs"], "dimensions": ["charge_offs.branch_id"],
        "timeDimensions": [{"dimension": "charge_offs.event_date", "dateRange": ["2024-01-01", "2024-12-31"]}]},
       {"measures": ["recoveries.m33_recoveries"], "dimensions": ["recoveries.branch_id"],
        "timeDimensions": [{"dimension": "recoveries.event_date", "dateRange": ["2024-01-01", "2024-12-31"]}]},
       {"measures": ["loan_losses.m34_net_charge_offs"], "dimensions": ["loan_losses.branch_id"],
        "timeDimensions": [{"dimension": "loan_losses.event_date", "dateRange": ["2024-01-01", "2024-12-31"]}]}],
      f"""WITH co AS (SELECT {branch('l')} AS br, SUM(x.amount / 100.0 * {rate('x.charge_off_date', 'l.currency_code')}) v
            FROM charge_offs x JOIN loans l ON l.loan_id = x.loan_id
            WHERE x.charge_off_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31' AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1),
     re AS (SELECT {branch('l')} AS br, SUM(x.amount / 100.0 * {rate('x.recovery_date', 'l.currency_code')}) v
            FROM recoveries x JOIN loans l ON l.loan_id = x.loan_id
            WHERE x.recovery_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31' AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1)
SELECT COALESCE(co.br, re.br), co.v, re.v, COALESCE(co.v, 0) - COALESCE(re.v, 0) FROM co FULL JOIN re ON re.br = co.br""",
      [["charge_offs.branch_id"], ["recoveries.branch_id"], ["loan_losses.branch_id"]], 3)

# 14. M35, M39 by product family, calendar 2025-Q2 (explicit annualization: x12 / 3 month-ends, avg of 3 month-end M01)
check("C14", "M35, M39 by product family, calendar 2025-Q2 (R13)",
      {"measures": ["loan_yield_ratios.m35_net_charge_off_rate", "loan_yield_ratios.m39_portfolio_yield"],
       "dimensions": ["loan_yield_ratios.product_family"],
       "timeDimensions": [{"dimension": "loan_yield_ratios.period_date", "dateRange": ["2025-04-01", "2025-06-30"]}]},
      f"""WITH ok AS (SELECT l.* FROM loans l WHERE {NOT_TEST_LOAN.format(l='l')}),
 fam AS (SELECT DISTINCT product_family FROM products WHERE product_family <> 'deposits'),
 bal AS (SELECT pr.product_family, SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')}) / 3 AS avg_bal
         FROM loan_balance_snapshots s JOIN ok l ON l.loan_id = s.loan_id JOIN products pr ON pr.product_code = l.product_code
         WHERE s.snapshot_date IN (DATE '2025-04-30', DATE '2025-05-31', DATE '2025-06-30') GROUP BY 1),
 nco AS (SELECT pr.product_family, SUM(v) v FROM (
           SELECT l.product_code, x.amount / 100.0 * {rate('x.charge_off_date', 'l.currency_code')} v FROM charge_offs x JOIN ok l ON l.loan_id = x.loan_id
           WHERE x.charge_off_date BETWEEN DATE '2025-04-01' AND DATE '2025-06-30'
           UNION ALL
           SELECT l.product_code, -x.amount / 100.0 * {rate('x.recovery_date', 'l.currency_code')} FROM recoveries x JOIN ok l ON l.loan_id = x.loan_id
           WHERE x.recovery_date BETWEEN DATE '2025-04-01' AND DATE '2025-06-30') z
         JOIN products pr ON pr.product_code = z.product_code GROUP BY 1),
 ii AS (SELECT pr.product_family, SUM(x.amount / 100.0 * {rate('x.accrual_month_end', 'l.currency_code')}) v
        FROM interest_accruals x JOIN ok l ON l.loan_id = x.loan_id JOIN products pr ON pr.product_code = l.product_code
        WHERE x.accrual_month_end BETWEEN DATE '2025-04-01' AND DATE '2025-06-30' GROUP BY 1)
SELECT bal.product_family, 100.0 * (COALESCE(nco.v, 0) * 12 / 3) / bal.avg_bal, 100.0 * (ii.v * 12 / 3) / bal.avg_bal
FROM bal LEFT JOIN nco USING (product_family) LEFT JOIN ii USING (product_family)""",
      ["loan_yield_ratios.product_family"], 2)

# 15. M36, M37, M38 by product family, March 2025
check("C15", "M36 interest income by product, March 2025",
      {"measures": ["interest_income.m36_interest_income"], "dimensions": ["interest_income.product_code"],
       "timeDimensions": [{"dimension": "interest_income.accrual_month_end", "dateRange": ["2025-03-01", "2025-03-31"]}]},
      f"""SELECT l.product_code, SUM(x.amount / 100.0 * {rate('x.accrual_month_end', 'l.currency_code')})
FROM interest_accruals x JOIN loans l ON l.loan_id = x.loan_id
WHERE x.accrual_month_end = DATE '2025-03-31' AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1""",
      ["interest_income.product_code"], 1)
check("C16", "M37 net fee income by product family, March 2025",
      {"measures": ["fee_income.m37_net_fee_income"], "dimensions": ["fee_income.product_family"],
       "timeDimensions": [{"dimension": "fee_income.fee_date", "dateRange": ["2025-03-01", "2025-03-31"]}]},
      f"""SELECT pr.product_family, SUM(f.amount / 100.0 * {rate('f.fee_date', 'f.currency_code')})
FROM fees f
LEFT JOIN loans l ON f.source_type = 'loan' AND l.loan_id = f.source_id
LEFT JOIN deposit_accounts a ON f.source_type = 'deposit_account' AND a.account_id = f.source_id
JOIN products pr ON pr.product_code = COALESCE(l.product_code, a.product_code)
WHERE f.status = 'charged' AND f.waived = false AND f.fee_date BETWEEN DATE '2025-03-01' AND DATE '2025-03-31'
  AND (l.loan_id IS NULL OR {NOT_TEST_LOAN.format(l='l')}) AND (a.account_id IS NULL OR {NOT_TEST_ACCT.format(a='a')})
GROUP BY 1""", ["fee_income.product_family"], 1)
check("C17", "M38 gross revenue by segment (each part on its own date), March 2025",
      {"measures": ["gross_revenue.m38_gross_revenue"], "dimensions": ["gross_revenue.segment"],
       "timeDimensions": [{"dimension": "gross_revenue.revenue_date", "dateRange": ["2025-03-01", "2025-03-31"]}]},
      f"""SELECT sg, SUM(v) FROM (
  SELECT {seg(primary('x.loan_id'), 'x.accrual_month_end')} sg, x.amount / 100.0 * {rate('x.accrual_month_end', 'l.currency_code')} v
  FROM interest_accruals x JOIN loans l ON l.loan_id = x.loan_id
  WHERE x.accrual_month_end = DATE '2025-03-31' AND {NOT_TEST_LOAN.format(l='l')}
  UNION ALL
  SELECT {seg(f"COALESCE({primary('l.loan_id')}, {aprimary('a.account_id')})", 'f.fee_date')}, f.amount / 100.0 * {rate('f.fee_date', 'f.currency_code')}
  FROM fees f
  LEFT JOIN loans l ON f.source_type = 'loan' AND l.loan_id = f.source_id
  LEFT JOIN deposit_accounts a ON f.source_type = 'deposit_account' AND a.account_id = f.source_id
  WHERE f.status = 'charged' AND NOT f.waived AND f.fee_date BETWEEN DATE '2025-03-01' AND DATE '2025-03-31'
    AND (l.loan_id IS NULL OR {NOT_TEST_LOAN.format(l='l')}) AND (a.account_id IS NULL OR {NOT_TEST_ACCT.format(a='a')})) z
GROUP BY 1""", ["gross_revenue.segment"], 1)

# 18. M40, M41, M43 by currency 2025-12-31 ; M48 by currency
check("C18", "M40, M41, M43 by currency, snapshot 2025-12-31",
      {"measures": ["deposit_snapshots.m40_deposit_balance", "deposit_snapshots.m41_active_deposit_accounts",
                    "deposit_snapshots.m43_average_deposit_balance"], "dimensions": ["deposit_snapshots.currency_code"],
       "timeDimensions": [{"dimension": "deposit_snapshots.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]},
      f"""SELECT a.currency_code, SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'a.currency_code')}),
  COUNT(*) FILTER (WHERE s.status = 'open' AND s.balance > 0),
  SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'a.currency_code')}) FILTER (WHERE s.status = 'open' AND s.balance > 0)
    / COUNT(*) FILTER (WHERE s.status = 'open' AND s.balance > 0)
FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
WHERE s.snapshot_date = DATE '2025-12-31' AND {NOT_TEST_ACCT.format(a='a')} GROUP BY 1""",
      ["deposit_snapshots.currency_code"], 3)
check("C19", "M48 loan-to-deposit ratio by currency, snapshot 2025-12-31",
      {"measures": ["loan_to_deposit.m48_loan_to_deposit_ratio"], "dimensions": ["loan_to_deposit.currency_code"],
       "timeDimensions": [{"dimension": "loan_to_deposit.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]},
      f"""WITH lb AS (SELECT l.currency_code, SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')}) v
   FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id WHERE s.snapshot_date = DATE '2025-12-31' AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1),
 db AS (SELECT a.currency_code, SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'a.currency_code')}) v
   FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id WHERE s.snapshot_date = DATE '2025-12-31' AND {NOT_TEST_ACCT.format(a='a')} GROUP BY 1)
SELECT lb.currency_code, 100.0 * lb.v / db.v FROM lb JOIN db USING (currency_code)""",
      ["loan_to_deposit.currency_code"], 1)

# 20. M42 by product 2025-06-30
check("C20", "M42 depositors by product (customer counts once per product, R11), snapshot 2025-06-30",
      {"measures": ["deposit_snapshot_holders.m42_depositors"], "dimensions": ["deposit_snapshot_holders.product_code"],
       "timeDimensions": [{"dimension": "deposit_snapshot_holders.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]},
      f"""SELECT a.product_code, COUNT(DISTINCT h.customer_id)
FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
JOIN account_holders h ON h.account_id = s.account_id JOIN customers c ON c.customer_id = h.customer_id
WHERE s.snapshot_date = DATE '2025-06-30' AND s.status = 'open' AND s.balance > 0 AND NOT ({TEST}) GROUP BY 1""",
      ["deposit_snapshot_holders.product_code"], 1)

# 21. M45-M47 by region Feb 2024
check("C21", "M45 (deposit_inflows), M46 (deposit_outflows), M47 (deposit_flows) by region (primary holder), February 2024",
      [{"measures": ["deposit_inflows.m45_deposit_inflows"], "dimensions": ["deposit_inflows.region_code"],
        "timeDimensions": [{"dimension": "deposit_inflows.txn_date", "dateRange": ["2024-02-01", "2024-02-29"]}]},
       {"measures": ["deposit_outflows.m46_deposit_outflows"], "dimensions": ["deposit_outflows.region_code"],
        "timeDimensions": [{"dimension": "deposit_outflows.txn_date", "dateRange": ["2024-02-01", "2024-02-29"]}]},
       {"measures": ["deposit_flows.m47_net_deposit_flow"], "dimensions": ["deposit_flows.region_code"],
        "timeDimensions": [{"dimension": "deposit_flows.txn_date", "dateRange": ["2024-02-01", "2024-02-29"]}]}],
      f"""WITH ac AS (SELECT da.account_id, da.currency_code, {region(aprimary('da.account_id'))} reg FROM deposit_accounts da WHERE {NOT_TEST_ACCT.format(a='da')}),
 r AS (SELECT rate_date, cad_per_unit FROM fx_rates WHERE currency_code = 'USD')
SELECT ac.reg,
  SUM(t.amount / 100.0 * CASE WHEN ac.currency_code = 'CAD' THEN 1 ELSE (SELECT cad_per_unit FROM r WHERE r.rate_date <= t.txn_date ORDER BY rate_date DESC LIMIT 1) END) FILTER (WHERE t.direction = 'credit'),
  SUM(t.amount / 100.0 * CASE WHEN ac.currency_code = 'CAD' THEN 1 ELSE (SELECT cad_per_unit FROM r WHERE r.rate_date <= t.txn_date ORDER BY rate_date DESC LIMIT 1) END) FILTER (WHERE t.direction = 'debit'),
  SUM(CASE WHEN t.direction = 'credit' THEN 1 ELSE -1 END * t.amount / 100.0 * CASE WHEN ac.currency_code = 'CAD' THEN 1 ELSE (SELECT cad_per_unit FROM r WHERE r.rate_date <= t.txn_date ORDER BY rate_date DESC LIMIT 1) END)
FROM deposit_transactions t JOIN ac ON ac.account_id = t.account_id
WHERE t.status = 'posted' AND t.txn_date BETWEEN DATE '2024-02-01' AND DATE '2024-02-29' GROUP BY 1""",
      [["deposit_inflows.region_code"], ["deposit_outflows.region_code"], ["deposit_flows.region_code"]], 3)

# 22. M49, M51, M52 by segment 2026-09-30
check("C22", "M49, M51, M52 by segment (customer's own, on snapshot date), snapshot 2026-09-30",
      {"measures": ["active_customers.m49_active_customers", "active_customers.m51_multi_product_customers",
                    "active_customers.m52_products_per_active_customer"], "dimensions": ["active_customers.segment"],
       "timeDimensions": [{"dimension": "active_customers.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]},
      f"""WITH h AS (
  SELECT b.customer_id, l.product_code FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
  JOIN loan_borrowers b ON b.loan_id = s.loan_id WHERE s.snapshot_date = DATE '2026-09-30' AND s.balance > 0
  UNION
  SELECT ah.customer_id, a.product_code FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
  JOIN account_holders ah ON ah.account_id = s.account_id WHERE s.snapshot_date = DATE '2026-09-30' AND s.status = 'open' AND s.balance > 0),
 pc AS (SELECT h.customer_id, COUNT(DISTINCT product_code) n FROM h JOIN customers c ON c.customer_id = h.customer_id WHERE NOT ({TEST}) GROUP BY 1)
SELECT {seg('pc.customer_id', "DATE '2026-09-30'")} sg, COUNT(*), COUNT(*) FILTER (WHERE n >= 2), SUM(n)::numeric / COUNT(*)
FROM pc GROUP BY 1""", ["active_customers.segment"], 3)

# 23. M53 2024-11-30
check("C23", "M53 households with an active loan, snapshot 2024-11-30",
      {"measures": ["households_with_active_loan.m53_households_with_an_active_loan"],
       "timeDimensions": [{"dimension": "households_with_active_loan.snapshot_date", "dateRange": ["2024-11-30", "2024-11-30"]}]},
      f"""SELECT 'all', COUNT(DISTINCT m.household_id)
FROM loan_balance_snapshots s JOIN loan_borrowers b ON b.loan_id = s.loan_id JOIN customers c ON c.customer_id = b.customer_id
JOIN household_members m ON m.customer_id = b.customer_id AND m.valid_from <= s.snapshot_date AND COALESCE(m.valid_to, DATE '9999-12-31') > s.snapshot_date
WHERE s.snapshot_date = DATE '2024-11-30' AND s.balance > 0 AND NOT ({TEST})""", [], 1)

# 24. M54 by reason Jan 2025 ; M55 Jan 2025 by region
check("C24", "M54 support calls by reason code, January 2025",
      {"measures": ["support_calls.m54_support_calls"], "dimensions": ["support_calls.reason_code"],
       "timeDimensions": [{"dimension": "support_calls.call_date", "dateRange": ["2025-01-01", "2025-01-31"]}]},
      f"""SELECT s.reason_code, COUNT(*) FROM support_calls s JOIN customers c ON c.customer_id = s.customer_id
WHERE s.call_ts >= TIMESTAMP '2025-01-01' AND s.call_ts < TIMESTAMP '2025-02-01' AND NOT ({TEST}) GROUP BY 1""",
      ["support_calls.reason_code"], 1)
check("C25", "M55 calls per 1,000 active customers by age band, January 2025",
      {"measures": ["calls_per_active_customer.m55_calls_per_1000_active_customers"],
       "dimensions": ["calls_per_active_customer.age_band"],
       "timeDimensions": [{"dimension": "calls_per_active_customer.period_date", "dateRange": ["2025-01-01", "2025-01-31"]}]},
      f"""WITH act AS (
  SELECT b.customer_id FROM loan_balance_snapshots s JOIN loan_borrowers b ON b.loan_id = s.loan_id WHERE s.snapshot_date = DATE '2025-01-31' AND s.balance > 0
  UNION
  SELECT ah.customer_id FROM deposit_balance_snapshots s JOIN account_holders ah ON ah.account_id = s.account_id WHERE s.snapshot_date = DATE '2025-01-31' AND s.status = 'open' AND s.balance > 0),
 a AS (SELECT {ageband('act.customer_id', "DATE '2025-01-31'")} ab, COUNT(*) n FROM act JOIN customers c ON c.customer_id = act.customer_id WHERE NOT ({TEST}) GROUP BY 1),
 k AS (SELECT {ageband('s.customer_id', 's.call_ts::date')} ab, COUNT(*) n FROM support_calls s JOIN customers c ON c.customer_id = s.customer_id
       WHERE s.call_ts::date BETWEEN DATE '2025-01-01' AND DATE '2025-01-31' AND NOT ({TEST}) GROUP BY 1)
SELECT a.ab, 1000.0 * k.n / a.n FROM a JOIN k USING (ab)""", ["calls_per_active_customer.age_band"], 1)

# 26. M56 by category 2025 ; M57 by category 2025
check("C26", "M56 complaints opened and M57 resolved within 15 days by category, calendar year 2025",
      {"measures": ["complaints_opened.m56_complaints_opened"], "dimensions": ["complaints_opened.category"],
       "timeDimensions": [{"dimension": "complaints_opened.opened_date", "dateRange": ["2025-01-01", "2025-12-31"]}]},
      f"""SELECT k.category, COUNT(*) FROM complaints k JOIN customers c ON c.customer_id = k.customer_id
WHERE k.opened_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND NOT ({TEST}) GROUP BY 1""",
      ["complaints_opened.category"], 1)
check("C27", "M57 complaints resolved within 15 days by category, calendar year 2025",
      {"measures": ["complaints_resolved.m57_complaints_resolved_within_15_days"], "dimensions": ["complaints_resolved.category"],
       "timeDimensions": [{"dimension": "complaints_resolved.resolved_date", "dateRange": ["2025-01-01", "2025-12-31"]}]},
      f"""SELECT k.category, 100.0 * COUNT(*) FILTER (WHERE k.resolved_date - k.opened_date <= 15) / COUNT(*)
FROM complaints k JOIN customers c ON c.customer_id = k.customer_id
WHERE k.resolved_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND NOT ({TEST}) GROUP BY 1""",
      ["complaints_resolved.category"], 1)

# 28. M58-M60 by campaign channel 2024-Q4
check("C28", "M58, M59, M60 by campaign channel, calendar 2024-Q4",
      {"measures": ["campaign_contacts.m58_campaign_contacts", "campaign_contacts.m59_campaign_response_rate",
                    "campaign_contacts.m60_consent_breaches"], "dimensions": ["campaign_contacts.campaign_channel"],
       "timeDimensions": [{"dimension": "campaign_contacts.contact_date", "dateRange": ["2024-10-01", "2024-12-31"]}]},
      f"""WITH x AS (SELECT cp.channel, k.responded,
     COALESCE((SELECT bool_or(m.consent_given) FROM marketing_consents m WHERE m.customer_id = k.customer_id
               AND m.valid_from <= k.contact_date AND COALESCE(m.valid_to, DATE '9999-12-31') > k.contact_date), false) AS ok
   FROM campaign_contacts k JOIN campaigns cp ON cp.campaign_id = k.campaign_id JOIN customers c ON c.customer_id = k.customer_id
   WHERE k.contact_date BETWEEN DATE '2024-10-01' AND DATE '2024-12-31' AND NOT ({TEST}))
SELECT channel, COUNT(*) FILTER (WHERE ok), 100.0 * COUNT(*) FILTER (WHERE ok AND responded) / NULLIF(COUNT(*) FILTER (WHERE ok), 0),
       COUNT(*) FILTER (WHERE NOT ok) FROM x GROUP BY 1""", ["campaign_contacts.campaign_channel"], 3)

# 29. M44 and M50 by fiscal quarter FY2025
check("C29", "M44 new deposit accounts by fiscal quarter, fiscal year 2025",
      {"measures": ["new_deposit_accounts.m44_new_deposit_accounts"], "dimensions": ["new_deposit_accounts.fiscal_quarter"],
       "filters": [{"member": "new_deposit_accounts.fiscal_year", "operator": "equals", "values": ["2025"]}]},
      f"""SELECT f.fiscal_quarter, COUNT(*) FROM deposit_accounts a JOIN fiscal_calendar f ON f.calendar_date = a.opened_date
WHERE f.fiscal_year = 2025 AND {NOT_TEST_ACCT.format(a='a')} GROUP BY 1""", ["new_deposit_accounts.fiscal_quarter"], 1)
check("C30", "M50 new customers by fiscal quarter, fiscal year 2024 (FY2024 starts 2023-10-29: R4 drops 2023-10-29 to 2023-10-31)",
      {"measures": ["new_customers.m50_new_customers"], "dimensions": ["new_customers.fiscal_quarter"],
       "filters": [{"member": "new_customers.fiscal_year", "operator": "equals", "values": ["2024"]}]},
      f"""SELECT f.fiscal_quarter, COUNT(*) FROM customers c JOIN fiscal_calendar f ON f.calendar_date = c.created_at
WHERE f.fiscal_year = 2024 AND c.created_at >= DATE '2023-11-01' AND NOT ({TEST}) GROUP BY 1""", ["new_customers.fiscal_quarter"], 1)


# 31. M01, M02 by collateral type (a loan appears under each type it holds), 2025-06-30
check("C31", "M01, M02 by collateral type (loan counted under each type it holds; 'none' = no collateral), snapshot 2025-06-30",
      {"measures": ["loan_snapshots.m01_outstanding_loan_balance", "loan_snapshots.m02_active_loans"],
       "dimensions": ["loan_collateral_types.collateral_type"],
       "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]},
      f"""WITH t AS (SELECT DISTINCT loan_id, collateral_type FROM loan_collateral)
SELECT COALESCE(t.collateral_type, 'none'), SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')}), COUNT(*) FILTER (WHERE s.balance > 0)
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id LEFT JOIN t ON t.loan_id = s.loan_id
WHERE s.snapshot_date = DATE '2025-06-30' AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1""",
      ["loan_collateral_types.collateral_type"], 2)

# 32. R15 helper: distinct customers in any role behind M12 rows by region, June 2025
check("C32", "R15 helpers r15_m12 (loans originated) with M12 by region, June 2025",
      {"measures": ["new_loans.m12_new_loans", "new_loans.r15_m12_customers"], "dimensions": ["new_loans.region_code"],
       "timeDimensions": [{"dimension": "new_loans.orig_date", "dateRange": ["2025-06-01", "2025-06-30"]}]},
      f"""SELECT {region(primary('l.loan_id'))} reg, COUNT(DISTINCT l.loan_id), COUNT(DISTINCT b.customer_id)
FROM loans l JOIN loan_borrowers b ON b.loan_id = l.loan_id
WHERE l.orig_date BETWEEN DATE '2025-06-01' AND DATE '2025-06-30' AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1""",
      ["new_loans.region_code"], 2)

# 33. Snapshot metric grouped by month (one row per month-end), M40 for 2024-Q1 months
check("C33", "M40 deposit balance grouped by month (one row per month-end), January to March 2024",
      {"measures": ["deposit_snapshots.m40_deposit_balance"],
       "timeDimensions": [{"dimension": "deposit_snapshots.snapshot_date", "granularity": "month", "dateRange": ["2024-01-01", "2024-03-31"]}]},
      f"""SELECT to_char(s.snapshot_date, 'YYYY-MM') || '-01T00:00:00.000', SUM(s.balance / 100.0 * {rate('s.snapshot_date', 'a.currency_code')})
FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
WHERE s.snapshot_date BETWEEN DATE '2024-01-01' AND DATE '2024-03-31' AND {NOT_TEST_ACCT.format(a='a')} GROUP BY 1""",
      ["deposit_snapshots.snapshot_date.month"], 1)


# 34. M26 around the judging cut-off: approvals with decision_date after 2026-08-01 are left out
check("C34", "M26 by decision day, 2026-07-29 to 2026-08-04 (judged up to 2026-08-01, not from 2026-08-02)",
      {"measures": ["applications_decided.m26_pull_through_rate"],
       "timeDimensions": [{"dimension": "applications_decided.decision_date", "granularity": "day", "dateRange": ["2026-07-29", "2026-08-04"]}]},
      f"""SELECT to_char(a.decision_date, 'YYYY-MM-DD') || 'T00:00:00.000',
  100.0 * COUNT(l.loan_id) FILTER (WHERE a.decision = 'approved' AND a.decision_date < DATE '2026-08-02')
        / NULLIF(COUNT(*) FILTER (WHERE a.decision = 'approved' AND a.decision_date < DATE '2026-08-02'), 0)
FROM loan_applications a JOIN customers c ON c.customer_id = a.customer_id
LEFT JOIN loans l ON l.application_id = a.application_id
WHERE a.decision_date BETWEEN DATE '2026-07-29' AND DATE '2026-08-04' AND NOT ({TEST}) GROUP BY 1""",
      ["applications_decided.decision_date.day"], 1)

# 35. M31 null per row when a row's installments are all unjudged (R14), by product, September 2026
check("C35", "M30, M31 by product, September 2026 (all installments unjudged: null in every row, R14)",
      {"measures": ["loan_installments.m29_installments_due", "loan_installments.m30_on_time_payment_rate", "loan_installments.m31_missed_installments"],
       "dimensions": ["loan_installments.product_code"],
       "timeDimensions": [{"dimension": "loan_installments.due_date", "dateRange": ["2026-09-01", "2026-09-30"]}]},
      f"""SELECT l.product_code, COUNT(DISTINCT (p.loan_id, p.installment_no)), NULL, NULL
FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
WHERE p.due_date BETWEEN DATE '2026-09-01' AND DATE '2026-09-30' AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1""",
      ["loan_installments.product_code"], 3)

# 36. M17 by product: customers classified by the loans originated on their first orig_date
check("C36", "M17 by product (loans originated on the customer's first orig_date), calendar 2025",
      {"measures": ["new_borrowers.m17_new_borrowers"], "dimensions": ["new_borrowers.product_code"],
       "timeDimensions": [{"dimension": "new_borrowers.first_orig_date", "dateRange": ["2025-01-01", "2025-12-31"]}]},
      f"""WITH bl AS (SELECT b.customer_id, l.loan_id, l.product_code, l.orig_date FROM loan_borrowers b JOIN loans l ON l.loan_id = b.loan_id
            JOIN customers c ON c.customer_id = b.customer_id WHERE NOT ({TEST})),
 f AS (SELECT customer_id, MIN(orig_date) d FROM bl GROUP BY 1)
SELECT bl.product_code, COUNT(DISTINCT bl.customer_id) FROM bl JOIN f ON f.customer_id = bl.customer_id AND bl.orig_date = f.d
WHERE f.d BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' GROUP BY 1""", ["new_borrowers.product_code"], 1)


# ---- Revision 3: R25 (0 versus no row) and per-metric R15 helpers ----
ACTIVE_PARTIES = f"""SELECT s.loan_id, l.officer_id, l.product_code FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
   WHERE s.snapshot_date = DATE '2026-09-30' AND s.balance > 0 AND {NOT_TEST_LOAN.format(l='l')}"""
check("C37", "R25: M07, M08, M09 by officer at 2026-09-30 (0, not null, for officers with active loans and no delinquency), with r15_m08",
      {"measures": ["loan_snapshots.m07_30_day_delinquent_balance", "loan_snapshots.m08_90_day_delinquent_balance",
                    "loan_snapshots.m09_90_day_delinquent_balance_share", "loan_snapshots.r15_m08_customers"],
       "dimensions": ["loan_snapshots.officer_id"],
       "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]},
      f"""WITH x AS (SELECT s.*, l.officer_id, s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')} AS bal
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
  WHERE s.snapshot_date = DATE '2026-09-30' AND {NOT_TEST_LOAN.format(l='l')})
SELECT x.officer_id,
  COALESCE(SUM(bal) FILTER (WHERE balance > 0 AND days_past_due >= 30), 0),
  COALESCE(SUM(bal) FILTER (WHERE balance > 0 AND days_past_due >= 90), 0),
  100.0 * COALESCE(SUM(bal) FILTER (WHERE balance > 0 AND days_past_due >= 90), 0) / SUM(bal),
  (SELECT COUNT(DISTINCT b.customer_id) FROM loan_borrowers b JOIN x x2 ON x2.loan_id = b.loan_id
    WHERE x2.officer_id = x.officer_id AND x2.balance > 0)
FROM x GROUP BY 1""", ["loan_snapshots.officer_id"], 4)
check("C38", "R25: M11 by product at 2026-09-30 (PERS has no collateral: 0, not null), with r15_m11",
      {"measures": ["loan_snapshots.m11_secured_balance_share", "loan_snapshots.r15_m11_customers"], "dimensions": ["loan_snapshots.product_code"],
       "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]},
      f"""WITH x AS (SELECT s.*, l.product_code, s.balance / 100.0 * {rate('s.snapshot_date', 'l.currency_code')} AS bal,
          EXISTS (SELECT 1 FROM loan_collateral k WHERE k.loan_id = s.loan_id) sec
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
  WHERE s.snapshot_date = DATE '2026-09-30' AND {NOT_TEST_LOAN.format(l='l')})
SELECT product_code, 100.0 * COALESCE(SUM(bal) FILTER (WHERE balance > 0 AND sec), 0) / SUM(bal),
  (SELECT COUNT(DISTINCT b.customer_id) FROM loan_borrowers b JOIN x x2 ON x2.loan_id = b.loan_id WHERE x2.product_code = x.product_code)
FROM x GROUP BY 1""", ["loan_snapshots.product_code"], 2)
check("C39", "R25: M18 by product, calendar 2025 (products without USD loans: 0, not null), with r15_m18",
      {"measures": ["new_loans.m18_usd_share_of_new_volume", "new_loans.r15_m18_customers"], "dimensions": ["new_loans.product_code"],
       "timeDimensions": [{"dimension": "new_loans.orig_date", "dateRange": ["2025-01-01", "2025-12-31"]}]},
      f"""WITH x AS (SELECT l.*, l.principal / 100.0 * {rate('l.orig_date', 'l.currency_code')} AS p FROM loans l
  WHERE l.orig_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND {NOT_TEST_LOAN.format(l='l')})
SELECT product_code, 100.0 * COALESCE(SUM(p) FILTER (WHERE currency_code = 'USD'), 0) / SUM(p),
  (SELECT COUNT(DISTINCT b.customer_id) FROM loan_borrowers b JOIN x x2 ON x2.loan_id = b.loan_id WHERE x2.product_code = x.product_code)
FROM x GROUP BY 1""", ["new_loans.product_code"], 2)
check("C40", "R25: M32 queried alone by region and month, Jan to Mar 2025 (no row where the group has no charge-offs), with r15_m32",
      [{"measures": ["charge_offs.m32_gross_charge_offs", "charge_offs.r15_m32_customers"], "dimensions": ["charge_offs.region_code"],
        "timeDimensions": [{"dimension": "charge_offs.event_date", "granularity": "month", "dateRange": ["2025-01-01", "2025-03-31"]}]}],
      f"""WITH e AS (SELECT x.loan_id, {region(primary('l.loan_id'))} reg, to_char(date_trunc('month', x.charge_off_date), 'YYYY-MM-DD') || 'T00:00:00.000' mon,
          x.amount / 100.0 * {rate('x.charge_off_date', 'l.currency_code')} v
   FROM charge_offs x JOIN loans l ON l.loan_id = x.loan_id
   WHERE x.charge_off_date BETWEEN DATE '2025-01-01' AND DATE '2025-03-31' AND {NOT_TEST_LOAN.format(l='l')})
SELECT reg, mon, SUM(v), (SELECT COUNT(DISTINCT b.customer_id) FROM loan_borrowers b JOIN e e2 ON e2.loan_id = b.loan_id WHERE e2.reg = e.reg AND e2.mon = e.mon)
FROM e GROUP BY 1, 2""",
      [["charge_offs.region_code", "charge_offs.event_date.month"]], 2)
check("C41", "R25: M33 queried alone by region and month, Jan to Mar 2025 (no row without recoveries), with r15_m33",
      [{"measures": ["recoveries.m33_recoveries", "recoveries.r15_m33_customers"], "dimensions": ["recoveries.region_code"],
        "timeDimensions": [{"dimension": "recoveries.event_date", "granularity": "month", "dateRange": ["2025-01-01", "2025-03-31"]}]}],
      f"""WITH e AS (SELECT x.loan_id, {region(primary('l.loan_id'))} reg, to_char(date_trunc('month', x.recovery_date), 'YYYY-MM-DD') || 'T00:00:00.000' mon,
          x.amount / 100.0 * {rate('x.recovery_date', 'l.currency_code')} v
   FROM recoveries x JOIN loans l ON l.loan_id = x.loan_id
   WHERE x.recovery_date BETWEEN DATE '2025-01-01' AND DATE '2025-03-31' AND {NOT_TEST_LOAN.format(l='l')})
SELECT reg, mon, SUM(v), (SELECT COUNT(DISTINCT b.customer_id) FROM loan_borrowers b JOIN e e2 ON e2.loan_id = b.loan_id WHERE e2.reg = e.reg AND e2.mon = e.mon)
FROM e GROUP BY 1, 2""",
      [["recoveries.region_code", "recoveries.event_date.month"]], 2)
check("C42", "R25: M46 by product and day, 2025-06-01 to 06-07 (no row on days without posted debits), with r15_m46",
      [{"measures": ["deposit_outflows.m46_deposit_outflows", "deposit_outflows.r15_m46_customers"], "dimensions": ["deposit_outflows.product_code"],
        "timeDimensions": [{"dimension": "deposit_outflows.txn_date", "granularity": "day", "dateRange": ["2025-06-01", "2025-06-07"]}]}],
      f"""SELECT da.product_code, to_char(t.txn_date, 'YYYY-MM-DD') || 'T00:00:00.000',
  SUM(t.amount / 100.0 * {rate('t.txn_date', 'da.currency_code')}),
  (SELECT COUNT(DISTINCT h.customer_id) FROM account_holders h WHERE h.account_id IN (
     SELECT t2.account_id FROM deposit_transactions t2 JOIN deposit_accounts d2 ON d2.account_id = t2.account_id
     WHERE t2.txn_date = t.txn_date AND d2.product_code = da.product_code AND t2.status = 'posted' AND t2.direction = 'debit'
       AND {NOT_TEST_ACCT.format(a='d2')}))
FROM deposit_transactions t JOIN deposit_accounts da ON da.account_id = t.account_id
WHERE t.status = 'posted' AND t.direction = 'debit' AND t.txn_date BETWEEN DATE '2025-06-01' AND DATE '2025-06-07'
  AND {NOT_TEST_ACCT.format(a='da')} GROUP BY da.product_code, t.txn_date""",
      [["deposit_outflows.product_code", "deposit_outflows.txn_date.day"]], 2)
check("C43", "R15 helpers r15_m30 / r15_m31 (customers on judged installments' loans) and r15_m29 by product, August 2026",
      {"measures": ["loan_installments.r15_m29_customers", "loan_installments.r15_m30_customers", "loan_installments.r15_m31_customers"],
       "dimensions": ["loan_installments.product_code"],
       "timeDimensions": [{"dimension": "loan_installments.due_date", "dateRange": ["2026-08-15", "2026-09-15"]}]},
      f"""WITH i AS (SELECT DISTINCT p.loan_id, p.due_date, l.product_code FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
   WHERE p.due_date BETWEEN DATE '2026-08-15' AND DATE '2026-09-15' AND {NOT_TEST_LOAN.format(l='l')})
SELECT i.product_code, COUNT(DISTINCT b.customer_id),
  COUNT(DISTINCT b.customer_id) FILTER (WHERE i.due_date <= DATE '2026-08-31'),
  COUNT(DISTINCT b.customer_id) FILTER (WHERE i.due_date <= DATE '2026-08-31')
FROM i JOIN loan_borrowers b ON b.loan_id = i.loan_id GROUP BY 1""", ["loan_installments.product_code"], 3)
check("C44", "R15 helpers r15_m58 / r15_m60 (consented vs non-consented contacted customers) by campaign channel, 2024-Q4",
      {"measures": ["campaign_contacts.r15_m58_customers", "campaign_contacts.r15_m60_customers"], "dimensions": ["campaign_contacts.campaign_channel"],
       "timeDimensions": [{"dimension": "campaign_contacts.contact_date", "dateRange": ["2024-10-01", "2024-12-31"]}]},
      f"""WITH x AS (SELECT cp.channel, k.customer_id,
     EXISTS (SELECT 1 FROM marketing_consents m WHERE m.customer_id = k.customer_id AND m.consent_given
             AND m.valid_from <= k.contact_date AND COALESCE(m.valid_to, DATE '9999-12-31') > k.contact_date) AS ok
   FROM campaign_contacts k JOIN campaigns cp ON cp.campaign_id = k.campaign_id JOIN customers c ON c.customer_id = k.customer_id
   WHERE k.contact_date BETWEEN DATE '2024-10-01' AND DATE '2024-12-31' AND NOT ({TEST}))
SELECT channel, COUNT(DISTINCT customer_id) FILTER (WHERE ok), COUNT(DISTINCT customer_id) FILTER (WHERE NOT ok) FROM x GROUP BY 1""",
      ["campaign_contacts.campaign_channel"], 2)
check("C45", "R15 helpers r15_m35 / r15_m39 (customers on loans in the month-end balances) by product family, 2025-Q2",
      {"measures": ["loan_yield_ratios.r15_m35_customers", "loan_yield_ratios.r15_m39_customers"], "dimensions": ["loan_yield_ratios.product_family"],
       "timeDimensions": [{"dimension": "loan_yield_ratios.period_date", "dateRange": ["2025-04-01", "2025-06-30"]}]},
      f"""SELECT pr.product_family, COUNT(DISTINCT b.customer_id), COUNT(DISTINCT b.customer_id)
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN products pr ON pr.product_code = l.product_code
JOIN loan_borrowers b ON b.loan_id = s.loan_id
WHERE s.snapshot_date BETWEEN DATE '2025-04-01' AND DATE '2025-06-30' AND {NOT_TEST_LOAN.format(l='l')} GROUP BY 1""",
      ["loan_yield_ratios.product_family"], 2)
check("C46", "R15 helpers r15_m22 (decided) and r15_m24 (withdrawn) by channel, calendar 2025",
      {"measures": ["applications_decided.r15_m22_customers", "applications_decided.r15_m24_customers"], "dimensions": ["applications_decided.channel"],
       "timeDimensions": [{"dimension": "applications_decided.decision_date", "dateRange": ["2025-01-01", "2025-12-31"]}]},
      f"""SELECT a.channel, COUNT(DISTINCT a.customer_id) FILTER (WHERE decision IN ('approved', 'declined')),
       COUNT(DISTINCT a.customer_id) FILTER (WHERE decision = 'withdrawn')
FROM loan_applications a JOIN customers c ON c.customer_id = a.customer_id
WHERE a.decision_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND NOT ({TEST}) GROUP BY 1""",
      ["applications_decided.channel"], 2)
check("C47", "R15 helpers r15_m40 (all accounts) and r15_m43 (active accounts) by currency, 2025-12-31; r15_m48 (deposit side)",
      [{"measures": ["deposit_snapshots.r15_m40_customers", "deposit_snapshots.r15_m43_customers"], "dimensions": ["deposit_snapshots.currency_code"],
        "timeDimensions": [{"dimension": "deposit_snapshots.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]},
       {"measures": ["loan_to_deposit.r15_m48_customers"], "dimensions": ["loan_to_deposit.currency_code"],
        "timeDimensions": [{"dimension": "loan_to_deposit.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}],
      f"""SELECT a.currency_code, COUNT(DISTINCT h.customer_id), COUNT(DISTINCT h.customer_id) FILTER (WHERE s.status = 'open' AND s.balance > 0),
       COUNT(DISTINCT h.customer_id)
FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id JOIN account_holders h ON h.account_id = s.account_id
WHERE s.snapshot_date = DATE '2025-12-31' AND {NOT_TEST_ACCT.format(a='a')} GROUP BY 1""",
      [["deposit_snapshots.currency_code"], ["loan_to_deposit.currency_code"]], 3)


def norm(v):
    if v is None or v == "":
        return None
    try:
        return Decimal(str(v))
    except Exception:
        return v


def close(a, b):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= Decimal("1e-6") * max(Decimal(1), abs(b))


def keyval(v):
    return "" if v is None else str(v)


def main():
    out = []
    allok = True
    for ck in CHECKS:
        queries = ck["cube"] if isinstance(ck["cube"], list) else [ck["cube"]]
        kds = ck["key_dims"] if (ck["key_dims"] and isinstance(ck["key_dims"][0], list)) else [ck["key_dims"]] * len(queries)
        cube_rows, mnames, err, secs = {}, [], None, 0
        for qi, (q, kd) in enumerate(zip(queries, kds)):
            d = load(q)
            if "error" in d:
                err = d["error"]; break
            secs += d["_secs"]
            off = len(mnames)
            mnames += q["measures"]
            for r in d["data"]:
                k = tuple(keyval(r.get(x)) for x in kd) or ("all",)
                row = cube_rows.setdefault(k, {})
                for j, m in enumerate(q["measures"]):
                    row[off + j] = norm(r.get(m))
        if err:
            out.append(dict(id=ck["id"], metrics=ck["metrics"], status="CUBE ERROR " + err[:300])); allok = False
            print(ck["id"], "CUBE ERROR", err[:300]); continue
        cube_rows = {k: [v.get(i) for i in range(len(mnames))] for k, v in cube_rows.items()}
        sql_rows = {}
        for r in psql(ck["sql"]):
            nk = len(kds[0])
            k = tuple(r[:nk]) if nk else ("all",)
            sql_rows[k] = [norm(x) for x in r[nk if nk else 1:]]
        keys = sorted(set(cube_rows) | set(sql_rows))
        mism = []
        for k in keys:
            cv, sv = cube_rows.get(k), sql_rows.get(k)
            if cv is None or sv is None or not all(close(a, b) for a, b in zip(cv, sv)):
                mism.append((k, cv, sv))
        status = "MATCH" if not mism else f"MISMATCH ({len(mism)} of {len(keys)} rows)"
        if mism:
            allok = False
        out.append(dict(id=ck["id"], metrics=ck["metrics"], cube_query=ck["cube"], sql=ck["sql"], status=status,
                        rows=[(list(k), [str(x) for x in (cube_rows.get(k) or [])], [str(x) for x in (sql_rows.get(k) or [])]) for k in keys],
                        mismatches=[(list(k), str(c), str(s)) for k, c, s in mism]))
        print(ck["id"], status, ck["metrics"], f"({secs:.1f}s)")
        for k, c, s in mism[:5]:
            print("    ", k, "cube", c, "sql", s)
    json.dump(out, open("spot_checks_result.json", "w"), indent=1, default=str)
    print("ALL MATCH" if allok else "SOME CHECKS FAILED")


if __name__ == "__main__":
    main()
