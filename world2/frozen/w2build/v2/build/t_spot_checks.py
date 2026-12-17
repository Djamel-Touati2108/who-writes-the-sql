"""Spot checks: for each of the 40 changes, the v2 model's value equals a value computed directly from the
tables with SQL written from business_manual_v2.md (not from the model's SQL)."""
import json, sys
from cq import cube, sql, close

COMMON = """
test AS (SELECT customer_id FROM customers
         WHERE lower(email) LIKE '%%@test.harbourline.ca' OR lower(email) LIKE '%%@qa.harbourline.ca'),
rl AS (SELECT l.* FROM loans l WHERE NOT EXISTS (SELECT 1 FROM loan_borrowers b JOIN test t USING (customer_id) WHERE b.loan_id = l.loan_id)),
ra AS (SELECT d.* FROM deposit_accounts d WHERE NOT EXISTS (SELECT 1 FROM account_holders h JOIN test t USING (customer_id) WHERE h.account_id = d.account_id)),
lprim AS (SELECT loan_id, customer_id FROM loan_borrowers WHERE role = 'primary'),
aprim AS (SELECT account_id, customer_id FROM account_holders WHERE role = 'primary'),
fxd AS (SELECT g.d::date AS d,
               (SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = 'USD' AND r.rate_date <= g.d::date
                ORDER BY r.rate_date DESC LIMIT 1) AS usd
        FROM generate_series(DATE '2023-10-03', DATE '2026-10-31', INTERVAL '1 day') g(d)),
fxm AS (SELECT date_trunc('month', rate_date)::date AS m, AVG(cad_per_unit) AS usd FROM fx_rates
        WHERE currency_code = 'USD' GROUP BY 1)
"""


def q(body, args=()):
    return sql("WITH " + COMMON + ", " + body, args)


def one(cube_query, key):
    d = cube(cube_query)
    return d[0][key] if d else None


def td(dim, a, b, gran=None):
    t = {"dimension": dim, "dateRange": [a, b]}
    if gran:
        t["granularity"] = gran
    return [t]


CHECKS = []


def check(cid, what):
    def deco(f):
        CHECKS.append((cid, what, f))
        return f
    return deco


# ---------------------------------------------------------------- metric edits
@check("E1", "M01 loans outstanding, every snapshot date (35 dates)")
def e1():
    d = cube({"measures": ["loan_snapshots.m01_outstanding_loan_balance"],
              "timeDimensions": td("loan_snapshots.snapshot_date", "2023-11-01", "2026-09-30", "day")})
    model = {r["loan_snapshots.snapshot_date.day"][:10]: r["loan_snapshots.m01_outstanding_loan_balance"] for r in d}
    ref = {str(r[0]): r[1] for r in q("""x AS (SELECT 1)
        SELECT s.snapshot_date, SUM(s.balance / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM loan_balance_snapshots s JOIN rl l USING (loan_id) JOIN fxd f ON f.d = s.snapshot_date
        GROUP BY 1""")}
    return model, ref


@check("E2", "M12 new loans, calendar 2025")
def e2():
    m = one({"measures": ["new_loans.m12_new_loans"], "timeDimensions": td("new_loans.orig_date", "2025-01-01", "2025-12-31")}, "new_loans.m12_new_loans")
    r = q("x AS (SELECT 1) SELECT COUNT(*) FROM rl WHERE orig_date BETWEEN '2025-01-01' AND '2025-12-31'")[0][0]
    return m, r


@check("E3", "M57 complaints resolved within 56 days, calendar 2025")
def e3():
    m = one({"measures": ["complaints_resolved.m57_complaints_resolved_within_56_days"],
             "timeDimensions": td("complaints_resolved.resolved_date", "2025-01-01", "2025-12-31")},
            "complaints_resolved.m57_complaints_resolved_within_56_days")
    r = q("""x AS (SELECT 1) SELECT 100.0 * COUNT(*) FILTER (WHERE resolved_date - opened_date <= 56) / COUNT(*)
        FROM complaints WHERE resolved_date BETWEEN '2025-01-01' AND '2025-12-31'
        AND customer_id NOT IN (SELECT customer_id FROM test)""")[0][0]
    return m, r


@check("E4", "M03 active borrowers (primary or co-borrower), 2026-06-30")
def e4():
    m = one({"measures": ["loan_snapshot_borrowers.m03_active_borrowers"],
             "timeDimensions": td("loan_snapshot_borrowers.snapshot_date", "2026-06-30", "2026-06-30")},
            "loan_snapshot_borrowers.m03_active_borrowers")
    r = q("""x AS (SELECT 1) SELECT COUNT(DISTINCT b.customer_id) FROM loan_balance_snapshots s JOIN rl l USING (loan_id)
        JOIN loan_borrowers b ON b.loan_id = s.loan_id WHERE s.snapshot_date = '2026-06-30' AND s.balance > 0""")[0][0]
    return m, r


@check("E5", "M45 deposit inflows without interest credits, and M47, calendar 2025")
def e5():
    t = td("deposit_inflows.txn_date", "2025-01-01", "2025-12-31")
    m45 = one({"measures": ["deposit_inflows.m45_deposit_inflows"], "timeDimensions": t}, "deposit_inflows.m45_deposit_inflows")
    m47 = one({"measures": ["deposit_flows.m47_net_deposit_flow"], "timeDimensions": td("deposit_flows.txn_date", "2025-01-01", "2025-12-31")},
              "deposit_flows.m47_net_deposit_flow")
    r = q("""x AS (SELECT 1) SELECT
        SUM(t.amount / 100.0 * CASE WHEN a.currency_code = 'CAD' THEN 1 ELSE f.usd END) FILTER (WHERE t.direction = 'credit' AND t.description IS DISTINCT FROM 'Interest'),
        SUM(t.amount / 100.0 * CASE WHEN a.currency_code = 'CAD' THEN 1 ELSE f.usd END) FILTER (WHERE t.direction = 'debit')
        FROM deposit_transactions t JOIN ra a USING (account_id) JOIN fxd f ON f.d = t.txn_date
        WHERE t.status = 'posted' AND t.txn_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0]
    return {"M45": m45, "M47": m47}, {"M45": r[0], "M47": r[0] - r[1]}


@check("E6", "M14 average new loan size, calendar 2025")
def e6():
    m = one({"measures": ["new_loans.m14_average_new_loan_size"], "timeDimensions": td("new_loans.orig_date", "2025-01-01", "2025-12-31")},
            "new_loans.m14_average_new_loan_size")
    r = q("""x AS (SELECT 1) SELECT SUM(l.principal / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END) / COUNT(*)
        FROM rl l JOIN fxd f ON f.d = l.orig_date WHERE l.orig_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    return m, r


@check("E7", "M10 modified active loans (rate_reduction or term_extension only), every snapshot date")
def e7():
    d = cube({"measures": ["loan_snapshots.m10_modified_active_loans"],
              "timeDimensions": td("loan_snapshots.snapshot_date", "2023-11-01", "2026-09-30", "day")})
    model = {r["loan_snapshots.snapshot_date.day"][:10]: r["loan_snapshots.m10_modified_active_loans"] for r in d}
    ref = {str(r[0]): r[1] for r in q("""x AS (SELECT 1) SELECT s.snapshot_date,
        COUNT(*) FILTER (WHERE EXISTS (SELECT 1 FROM loan_modifications m WHERE m.loan_id = s.loan_id
                 AND m.mod_date <= s.snapshot_date AND m.mod_type IN ('rate_reduction', 'term_extension')))
        FROM loan_balance_snapshots s JOIN rl l USING (loan_id) WHERE s.balance > 0 GROUP BY 1""")}
    return model, ref


@check("E8", "M32 gross write-offs (monthly average USD rate), calendar 2025")
def e8():
    m = one({"measures": ["charge_offs.m32_gross_charge_offs"], "timeDimensions": td("charge_offs.event_date", "2025-01-01", "2025-12-31")},
            "charge_offs.m32_gross_charge_offs")
    r = q("""x AS (SELECT 1) SELECT SUM(c.amount / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM charge_offs c JOIN rl l USING (loan_id) JOIN fxm f ON f.m = date_trunc('month', c.charge_off_date)::date
        WHERE c.charge_off_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    return m, r


@check("E9", "M19 applications received without same-day withdrawals, calendar 2025")
def e9():
    m = one({"measures": ["applications_received.m19_applications_received"],
             "timeDimensions": td("applications_received.received_date", "2025-01-01", "2025-12-31")},
            "applications_received.m19_applications_received")
    r = q("""x AS (SELECT 1) SELECT COUNT(*) FROM loan_applications a WHERE a.received_date BETWEEN '2025-01-01' AND '2025-12-31'
        AND a.customer_id NOT IN (SELECT customer_id FROM test)
        AND NOT (a.decision = 'withdrawn' AND a.decision_date = a.received_date)""")[0][0]
    return m, r


@check("E10", "M24 withdrawals without same-day withdrawals, calendar 2025")
def e10():
    m = one({"measures": ["applications_decided.m24_withdrawals"],
             "timeDimensions": td("applications_decided.decision_date", "2025-01-01", "2025-12-31")},
            "applications_decided.m24_withdrawals")
    r = q("""x AS (SELECT 1) SELECT COUNT(*) FROM loan_applications a WHERE a.decision = 'withdrawn'
        AND a.decision_date BETWEEN '2025-01-01' AND '2025-12-31' AND a.decision_date <> a.received_date
        AND a.customer_id NOT IN (SELECT customer_id FROM test)""")[0][0]
    return m, r


@check("E11", "M42 depositors, 2026-09-30")
def e11():
    m = one({"measures": ["deposit_snapshot_holders.m42_depositors"],
             "timeDimensions": td("deposit_snapshot_holders.snapshot_date", "2026-09-30", "2026-09-30")},
            "deposit_snapshot_holders.m42_depositors")
    r = q("""x AS (SELECT 1) SELECT COUNT(DISTINCT h.customer_id) FROM deposit_balance_snapshots s JOIN ra a USING (account_id)
        JOIN account_holders h ON h.account_id = s.account_id
        WHERE s.snapshot_date = '2026-09-30' AND s.status = 'open' AND s.balance > 0""")[0][0]
    return m, r


@check("E12", "M26 pull-through within 60 days; 2025, and Jul-Sep 2026 (only approvals to 2026-08-01 judged)")
def e12():
    out_m, out_r = {}, {}
    for lab, a, b in [("2025", "2025-01-01", "2025-12-31"), ("2026Q3", "2026-07-01", "2026-09-30")]:
        out_m[lab] = one({"measures": ["applications_decided.m26_pull_through_rate"],
                          "timeDimensions": td("applications_decided.decision_date", a, b)}, "applications_decided.m26_pull_through_rate")
        out_r[lab] = q("""x AS (SELECT 1) SELECT 100.0 * COUNT(*) FILTER (WHERE EXISTS (SELECT 1 FROM loans l
                 WHERE l.application_id = a.application_id AND l.orig_date <= a.decision_date + 60)) / NULLIF(COUNT(*), 0)
            FROM loan_applications a WHERE a.decision = 'approved' AND a.decision_date BETWEEN %s AND %s
            AND a.decision_date <= DATE '2026-08-01' AND a.customer_id NOT IN (SELECT customer_id FROM test)""", (a, b))[0][0]
    return out_m, out_r


@check("E13", "M09 90+ days past due balance ratio, every snapshot date")
def e13():
    d = cube({"measures": ["loan_snapshots.m09_90_day_delinquent_balance_share"],
              "timeDimensions": td("loan_snapshots.snapshot_date", "2023-11-01", "2026-09-30", "day")})
    model = {r["loan_snapshots.snapshot_date.day"][:10]: r["loan_snapshots.m09_90_day_delinquent_balance_share"] for r in d}
    ref = {str(r[0]): r[1] for r in q("""x AS (SELECT 1) SELECT s.snapshot_date,
        100.0 * SUM(s.balance / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END) FILTER (WHERE s.balance > 0 AND s.days_past_due >= 90)
        / SUM(s.balance / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM loan_balance_snapshots s JOIN rl l USING (loan_id) JOIN fxd f ON f.d = s.snapshot_date GROUP BY 1""")}
    return model, ref


INTEREST = """ia AS (SELECT i.*, l.currency_code FROM interest_accruals i JOIN rl l USING (loan_id)
              WHERE NOT EXISTS (SELECT 1 FROM loan_balance_snapshots s WHERE s.loan_id = i.loan_id
                                AND s.snapshot_date = i.accrual_month_end AND s.days_past_due >= 90))"""
FEES = """fe AS (SELECT fz.* FROM fees fz
              LEFT JOIN rl l ON fz.source_type = 'loan' AND l.loan_id = fz.source_id
              LEFT JOIN ra a ON fz.source_type = 'deposit_account' AND a.account_id = fz.source_id
              WHERE (l.loan_id IS NOT NULL OR a.account_id IS NOT NULL)
                AND fz.status = 'charged' AND NOT fz.waived AND fz.fee_type <> 'prepayment_penalty')"""


@check("E14", "M36 interest income without non-accrual loans, M38 and M39, calendar 2025")
def e14():
    t = lambda c, dim: td(f"{c}.{dim}", "2025-01-01", "2025-12-31")
    m36 = one({"measures": ["interest_income.m36_interest_income"], "timeDimensions": t("interest_income", "accrual_month_end")}, "interest_income.m36_interest_income")
    m38 = one({"measures": ["gross_revenue.m38_gross_revenue"], "timeDimensions": t("gross_revenue", "revenue_date")}, "gross_revenue.m38_gross_revenue")
    m39 = one({"measures": ["loan_yield_ratios.m39_portfolio_yield"], "timeDimensions": t("loan_yield_ratios", "period_date")}, "loan_yield_ratios.m39_portfolio_yield")
    r36 = q(INTEREST + """ SELECT SUM(ia.amount / 100.0 * CASE WHEN ia.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM ia JOIN fxm f ON f.m = date_trunc('month', ia.accrual_month_end)::date
        WHERE ia.accrual_month_end BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    r37 = q(FEES + """ SELECT SUM(fe.amount / 100.0 * CASE WHEN fe.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM fe JOIN fxm f ON f.m = date_trunc('month', fe.fee_date)::date WHERE fe.fee_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    den = q("""x AS (SELECT 1) SELECT SUM(s.balance / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END
                      * EXTRACT(DAY FROM (date_trunc('month', s.snapshot_date) + INTERVAL '1 month - 1 day')))
        FROM loan_balance_snapshots s JOIN rl l USING (loan_id) JOIN fxd f ON f.d = s.snapshot_date
        WHERE s.snapshot_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    return {"M36": m36, "M38": m38, "M39": m39}, {"M36": r36, "M38": r36 + r37, "M39": 100 * 365 * r36 / den}


@check("E15", "M21 approvals, calendar 2025")
def e15():
    m = one({"measures": ["applications_decided.m21_approvals"], "timeDimensions": td("applications_decided.decision_date", "2025-01-01", "2025-12-31")},
            "applications_decided.m21_approvals")
    r = q("""x AS (SELECT 1) SELECT COUNT(*) FROM loan_applications a WHERE a.decision = 'approved'
        AND a.decision_date BETWEEN '2025-01-01' AND '2025-12-31' AND a.customer_id NOT IN (SELECT customer_id FROM test)""")[0][0]
    return m, r


ACTIVE = """hold AS (
    SELECT s.snapshot_date, b.customer_id, l.product_code FROM loan_balance_snapshots s JOIN rl l USING (loan_id)
    JOIN loan_borrowers b ON b.loan_id = s.loan_id WHERE s.balance > 0
    UNION
    SELECT s.snapshot_date, h.customer_id, a.product_code FROM deposit_balance_snapshots s JOIN ra a USING (account_id)
    JOIN account_holders h ON h.account_id = s.account_id WHERE s.status = 'open' AND s.balance > 0)"""


@check("E16", "M51 multi-product customers (two or more product families), every snapshot date")
def e16():
    d = cube({"measures": ["active_customers.m51_multi_product_customers"],
              "timeDimensions": td("active_customers.snapshot_date", "2023-11-01", "2026-09-30", "day")})
    model = {r["active_customers.snapshot_date.day"][:10]: r["active_customers.m51_multi_product_customers"] for r in d}
    ref = {str(r[0]): r[1] for r in q(ACTIVE + """, fam AS (SELECT h.snapshot_date, h.customer_id, COUNT(DISTINCT p.product_family) n
        FROM hold h JOIN products p USING (product_code) GROUP BY 1, 2)
        SELECT snapshot_date, COUNT(*) FILTER (WHERE n >= 2) FROM fam GROUP BY 1""")}
    return model, ref


@check("E17", "M18 USD share of new volume, calendar 2025")
def e17():
    m = one({"measures": ["new_loans.m18_usd_share_of_new_volume"], "timeDimensions": td("new_loans.orig_date", "2025-01-01", "2025-12-31")},
            "new_loans.m18_usd_share_of_new_volume")
    r = q("""x AS (SELECT 1) SELECT 100.0 * SUM(l.principal / 100.0 * f.usd) FILTER (WHERE l.currency_code = 'USD')
        / SUM(l.principal / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM rl l JOIN fxd f ON f.d = l.orig_date WHERE l.orig_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    return m, r


INST = """inst AS (SELECT p.loan_id, p.installment_no, MIN(p.due_date) AS due_date,
              BOOL_OR(p.status = 'posted' AND p.paid_date <= p.due_date + 10) AS ot10,
              BOOL_OR(p.status = 'posted' AND p.paid_date <= p.due_date + 30) AS ok30
          FROM loan_payments p JOIN rl l USING (loan_id) GROUP BY 1, 2)"""


@check("E18", "M30 on-time payment rate (10-day grace), calendar 2025")
def e18():
    m = one({"measures": ["loan_installments.m30_on_time_payment_rate"], "timeDimensions": td("loan_installments.due_date", "2025-01-01", "2025-12-31")},
            "loan_installments.m30_on_time_payment_rate")
    r = q(INST + """ SELECT 100.0 * COUNT(*) FILTER (WHERE ot10) / COUNT(*) FROM inst
        WHERE due_date BETWEEN '2025-01-01' AND '2025-12-31' AND due_date <= DATE '2026-07-31'""")[0][0]
    return m, r


@check("E19", "M29 scheduled installments, calendar 2025")
def e19():
    m = one({"measures": ["loan_installments.m29_installments_due"], "timeDimensions": td("loan_installments.due_date", "2025-01-01", "2025-12-31")},
            "loan_installments.m29_installments_due")
    r = q(INST + " SELECT COUNT(*) FROM inst WHERE due_date BETWEEN '2025-01-01' AND '2025-12-31'")[0][0]
    return m, r


@check("E20", "M37 net fee income without prepayment penalties (monthly average USD rate), calendar 2025")
def e20():
    m = one({"measures": ["fee_income.m37_net_fee_income"], "timeDimensions": td("fee_income.fee_date", "2025-01-01", "2025-12-31")},
            "fee_income.m37_net_fee_income")
    r = q(FEES + """ SELECT SUM(fe.amount / 100.0 * CASE WHEN fe.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM fe JOIN fxm f ON f.m = date_trunc('month', fe.fee_date)::date WHERE fe.fee_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    return m, r


@check("E21", "M46 deposit outflows, calendar 2025")
def e21():
    m = one({"measures": ["deposit_outflows.m46_deposit_outflows"], "timeDimensions": td("deposit_outflows.txn_date", "2025-01-01", "2025-12-31")},
            "deposit_outflows.m46_deposit_outflows")
    r = q("""x AS (SELECT 1) SELECT SUM(t.amount / 100.0 * CASE WHEN a.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM deposit_transactions t JOIN ra a USING (account_id) JOIN fxd f ON f.d = t.txn_date
        WHERE t.status = 'posted' AND t.direction = 'debit' AND t.txn_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    return m, r


@check("E22", "M25 median business days to decision, calendar 2025 and by month")
def e22():
    d = cube({"measures": ["applications_decided.m25_median_days_to_decision"],
              "timeDimensions": td("applications_decided.decision_date", "2025-01-01", "2025-12-31", "month")})
    model = {r["applications_decided.decision_date.month"][:7]: r["applications_decided.m25_median_days_to_decision"] for r in d}
    model["2025"] = one({"measures": ["applications_decided.m25_median_days_to_decision"],
                         "timeDimensions": td("applications_decided.decision_date", "2025-01-01", "2025-12-31")},
                        "applications_decided.m25_median_days_to_decision")
    # business days counted arithmetically (whole weeks x 5 plus the weekday remainder), not by listing dates
    bd = """(((a.decision_date - a.received_date) / 7) * 5
             + (SELECT COUNT(*) FROM generate_series(1, (a.decision_date - a.received_date) %% 7) k
                WHERE EXTRACT(ISODOW FROM a.received_date + k) < 6))"""
    rows = q(f"""x AS (SELECT 1) SELECT to_char(a.decision_date, 'YYYY-MM'), {bd} FROM loan_applications a
        WHERE a.decision IN ('approved', 'declined') AND a.decision_date BETWEEN '2025-01-01' AND '2025-12-31'
        AND a.customer_id NOT IN (SELECT customer_id FROM test)""")
    import statistics
    ref = {}
    for mo in sorted({r[0] for r in rows}):
        ref[mo] = statistics.median([r[1] for r in rows if r[0] == mo])
    ref["2025"] = statistics.median([r[1] for r in rows])
    return model, ref


@check("E23", "M52 average products per active customer, 2026-09-30 and 2024-03-31")
def e23():
    out_m, out_r = {}, {}
    for dt in ["2026-09-30", "2024-03-31"]:
        out_m[dt] = one({"measures": ["active_customers.m52_products_per_active_customer"],
                         "timeDimensions": td("active_customers.snapshot_date", dt, dt)}, "active_customers.m52_products_per_active_customer")
        out_r[dt] = q(ACTIVE + """ SELECT COUNT(*)::numeric / COUNT(DISTINCT customer_id) FROM hold WHERE snapshot_date = %s""", (dt,))[0][0]
    return out_m, out_r


@check("E24", "M44 new deposit accounts without closures within 30 days; 2025 and September 2026")
def e24():
    out_m, out_r = {}, {}
    for lab, a, b in [("2025", "2025-01-01", "2025-12-31"), ("2026-09", "2026-09-01", "2026-09-30")]:
        out_m[lab] = one({"measures": ["new_deposit_accounts.m44_new_deposit_accounts"],
                          "timeDimensions": td("new_deposit_accounts.opened_date", a, b)}, "new_deposit_accounts.m44_new_deposit_accounts")
        out_r[lab] = q("""x AS (SELECT 1) SELECT COUNT(*) FROM ra WHERE opened_date BETWEEN %s AND %s
            AND NOT (closed_date IS NOT NULL AND closed_date - opened_date <= 30)""", (a, b))[0][0]
    return out_m, out_r


@check("E25", "M23 decline rate, calendar 2025")
def e25():
    m = one({"measures": ["applications_decided.m23_decline_rate"], "timeDimensions": td("applications_decided.decision_date", "2025-01-01", "2025-12-31")},
            "applications_decided.m23_decline_rate")
    r = q("""x AS (SELECT 1) SELECT 100.0 * COUNT(*) FILTER (WHERE decision = 'declined') / COUNT(*) FROM loan_applications a
        WHERE a.decision IN ('approved', 'declined') AND a.decision_date BETWEEN '2025-01-01' AND '2025-12-31'
        AND a.customer_id NOT IN (SELECT customer_id FROM test)""")[0][0]
    return m, r


@check("E26", "M53 households with an active loan (one-person households included), every snapshot date")
def e26():
    d = cube({"measures": ["households_with_active_loan.m53_households_with_an_active_loan"],
              "timeDimensions": td("households_with_active_loan.snapshot_date", "2023-11-01", "2026-09-30", "day")})
    model = {r["households_with_active_loan.snapshot_date.day"][:10]: r["households_with_active_loan.m53_households_with_an_active_loan"] for r in d}
    ref = {str(r[0]): r[1] for r in q("""b AS (SELECT DISTINCT s.snapshot_date, lb.customer_id FROM loan_balance_snapshots s JOIN rl l USING (loan_id)
              JOIN loan_borrowers lb ON lb.loan_id = s.loan_id WHERE s.balance > 0)
        SELECT b.snapshot_date, COUNT(DISTINCT COALESCE('H' || (SELECT hm.household_id FROM household_members hm WHERE hm.customer_id = b.customer_id
                 AND b.snapshot_date >= hm.valid_from AND (hm.valid_to IS NULL OR b.snapshot_date < hm.valid_to))::text, 'C' || b.customer_id::text))
        FROM b GROUP BY 1""")}
    return model, ref


@check("E27", "M56 complaints opened, calendar 2025")
def e27():
    m = one({"measures": ["complaints_opened.m56_complaints_opened"], "timeDimensions": td("complaints_opened.opened_date", "2025-01-01", "2025-12-31")},
            "complaints_opened.m56_complaints_opened")
    r = q("""x AS (SELECT 1) SELECT COUNT(*) FROM complaints WHERE opened_date BETWEEN '2025-01-01' AND '2025-12-31'
        AND customer_id NOT IN (SELECT customer_id FROM test)""")[0][0]
    return m, r


@check("E28", "M17 new borrowers (primary borrowers only), calendar 2025 and by product family")
def e28():
    t = td("new_borrowers.first_orig_date", "2025-01-01", "2025-12-31")
    model = {"total": one({"measures": ["new_borrowers.m17_new_borrowers"], "timeDimensions": t}, "new_borrowers.m17_new_borrowers")}
    for r in cube({"measures": ["new_borrowers.m17_new_borrowers"], "dimensions": ["new_borrowers.product_family"], "timeDimensions": t}):
        model[r["new_borrowers.product_family"]] = r["new_borrowers.m17_new_borrowers"]
    base = """pl AS (SELECT p.customer_id, l.loan_id, l.orig_date, l.product_code FROM rl l JOIN lprim p USING (loan_id)),
        f AS (SELECT customer_id, MIN(orig_date) fo FROM pl GROUP BY 1)"""
    ref = {"total": q(base + " SELECT COUNT(*) FROM f WHERE fo BETWEEN '2025-01-01' AND '2025-12-31'")[0][0]}
    for fam, n in q(base + """ SELECT pr.product_family, COUNT(DISTINCT f.customer_id) FROM f JOIN pl ON pl.customer_id = f.customer_id AND pl.orig_date = f.fo
            JOIN products pr USING (product_code) WHERE f.fo BETWEEN '2025-01-01' AND '2025-12-31' GROUP BY 1"""):
        ref[fam] = n
    return model, ref


@check("E29", "M04 average balance per active loan, every snapshot date")
def e29():
    d = cube({"measures": ["loan_snapshots.m04_average_balance_per_active_loan"],
              "timeDimensions": td("loan_snapshots.snapshot_date", "2023-11-01", "2026-09-30", "day")})
    model = {r["loan_snapshots.snapshot_date.day"][:10]: r["loan_snapshots.m04_average_balance_per_active_loan"] for r in d}
    ref = {str(r[0]): r[1] for r in q("""x AS (SELECT 1) SELECT s.snapshot_date,
        SUM(s.balance / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END) / COUNT(*)
        FROM loan_balance_snapshots s JOIN rl l USING (loan_id) JOIN fxd f ON f.d = s.snapshot_date WHERE s.balance > 0 GROUP BY 1""")}
    return model, ref


@check("E30", "M55 calls per 1,000 active customers (previous month-end), every calendar month")
def e30():
    d = cube({"measures": ["calls_per_active_customer.m55_calls_per_1000_active_customers"],
              "timeDimensions": td("calls_per_active_customer.period_date", "2023-11-01", "2026-12-31", "month")})
    model = {r["calls_per_active_customer.period_date.month"][:7]: r["calls_per_active_customer.m55_calls_per_1000_active_customers"] for r in d}
    rows = q(ACTIVE + """, act AS (SELECT snapshot_date, COUNT(DISTINCT customer_id) n FROM hold GROUP BY 1),
        calls AS (SELECT date_trunc('month', call_ts::date)::date m, COUNT(*) n FROM support_calls
                  WHERE customer_id NOT IN (SELECT customer_id FROM test) GROUP BY 1)
        SELECT to_char(c.m, 'YYYY-MM'), 1000.0 * c.n / a.n FROM calls c
        LEFT JOIN act a ON a.snapshot_date = (c.m - 1)""")
    ref = {r[0]: r[1] for r in rows}
    return model, ref


# ---------------------------------------------------------------- rule changes
@check("C1", "R3 test customers (either domain, any case): M50 new customers 2025 and M49 at 2026-09-30")
def c1():
    m50 = one({"measures": ["new_customers.m50_new_customers"], "timeDimensions": td("new_customers.created_at", "2025-01-01", "2025-12-31")},
              "new_customers.m50_new_customers")
    m49 = one({"measures": ["active_customers.m49_active_customers"], "timeDimensions": td("active_customers.snapshot_date", "2026-09-30", "2026-09-30")},
              "active_customers.m49_active_customers")
    r50 = q("x AS (SELECT 1) SELECT COUNT(*) FROM customers WHERE created_at::date BETWEEN '2025-01-01' AND '2025-12-31' AND customer_id NOT IN (SELECT customer_id FROM test)")[0][0]
    r49 = q(ACTIVE + " SELECT COUNT(DISTINCT customer_id) FROM hold WHERE snapshot_date = '2026-09-30'")[0][0]
    return {"M50": m50, "M49": m49}, {"M50": r50, "M49": r49}


@check("C2", "R2 monthly average USD rate for charge-offs and recoveries: M33 and M34, calendar 2025")
def c2():
    m33 = one({"measures": ["recoveries.m33_recoveries"], "timeDimensions": td("recoveries.event_date", "2025-01-01", "2025-12-31")}, "recoveries.m33_recoveries")
    m34 = one({"measures": ["loan_losses.m34_net_charge_offs"], "timeDimensions": td("loan_losses.event_date", "2025-01-01", "2025-12-31")}, "loan_losses.m34_net_charge_offs")
    r33 = q("""x AS (SELECT 1) SELECT SUM(r.amount / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM recoveries r JOIN rl l USING (loan_id) JOIN fxm f ON f.m = date_trunc('month', r.recovery_date)::date
        WHERE r.recovery_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    r32 = q("""x AS (SELECT 1) SELECT SUM(c.amount / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END)
        FROM charge_offs c JOIN rl l USING (loan_id) JOIN fxm f ON f.m = date_trunc('month', c.charge_off_date)::date
        WHERE c.charge_off_date BETWEEN '2025-01-01' AND '2025-12-31'""")[0][0]
    return {"M33": m33, "M34": m34}, {"M33": r33, "M34": r32 - r33}


@check("C3", "R15 helper: r15_m12_customers by region, 2025 (customers in any role on the new loans), and rows under 20")
def c3():
    t = td("new_loans.orig_date", "2025-01-01", "2025-12-31")
    model = {r["new_loans.region_code"]: r["new_loans.r15_m12_customers"]
             for r in cube({"measures": ["new_loans.r15_m12_customers"], "dimensions": ["new_loans.region_code"], "timeDimensions": t})}
    ref = {r[0]: r[1] for r in q("""x AS (SELECT 1) SELECT ad.province_code, COUNT(DISTINCT b.customer_id)
        FROM rl l JOIN lprim p USING (loan_id) JOIN loan_borrowers b ON b.loan_id = l.loan_id
        LEFT JOIN addresses ad ON ad.customer_id = p.customer_id AND l.orig_date >= ad.valid_from AND (ad.valid_to IS NULL OR l.orig_date < ad.valid_to)
        WHERE l.orig_date BETWEEN '2025-01-01' AND '2025-12-31' GROUP BY 1""")}
    return model, ref


@check("C4", "R17: M15 weighted average rate and M16 weighted average term, calendar 2025 (age band now forbidden in their descriptions)")
def c4():
    t = td("new_loans.orig_date", "2025-01-01", "2025-12-31")
    d = cube({"measures": ["new_loans.m15_weighted_average_rate", "new_loans.m16_weighted_average_term"], "timeDimensions": t})[0]
    r = q("""x AS (SELECT 1) SELECT SUM(l.annual_rate_bps / 100.0 * c) / SUM(c), SUM(l.term_months * c) / SUM(c)
        FROM (SELECT l.*, l.principal / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END c
              FROM rl l JOIN fxd f ON f.d = l.orig_date WHERE l.orig_date BETWEEN '2025-01-01' AND '2025-12-31') l""")[0]
    import yaml
    nl = yaml.safe_load(open('../cube/model/cubes/new_loans.yml'))['cubes'][0]
    desc = {m['name']: m['description'] for m in nl['measures']}
    flags = {k: ("age band" in desc[k] and "R17" in desc[k] and "forbidden" in desc[k].split("Forbidden:")[-1] if "Forbidden" in desc[k] else False)
             for k in ["m15_weighted_average_rate", "m16_weighted_average_term"]}
    return ({"M15": d["new_loans.m15_weighted_average_rate"], "M16": d["new_loans.m16_weighted_average_term"], "desc": flags},
            {"M15": r[0], "M16": r[1], "desc": {k: True for k in flags}})


@check("C5", "R13 actual/365 with day-weighted denominator: M35 and M39 for 2025-Q1, February 2024 and calendar 2024")
def c5():
    out_m, out_r = {}, {}
    for lab, a, b in [("2025Q1", "2025-01-01", "2025-03-31"), ("2024-02", "2024-02-01", "2024-02-29"), ("2024", "2024-01-01", "2024-12-31")]:
        d = cube({"measures": ["loan_yield_ratios.m35_net_charge_off_rate", "loan_yield_ratios.m39_portfolio_yield"],
                  "timeDimensions": td("loan_yield_ratios.period_date", a, b)})[0]
        out_m[lab] = {"M35": d["loan_yield_ratios.m35_net_charge_off_rate"], "M39": d["loan_yield_ratios.m39_portfolio_yield"]}
        num_co = q("""x AS (SELECT 1) SELECT
              COALESCE((SELECT SUM(c.amount / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END) FROM charge_offs c JOIN rl l USING (loan_id)
                        JOIN fxm f ON f.m = date_trunc('month', c.charge_off_date)::date WHERE c.charge_off_date BETWEEN %s AND %s), 0)
            - COALESCE((SELECT SUM(r.amount / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END) FROM recoveries r JOIN rl l USING (loan_id)
                        JOIN fxm f ON f.m = date_trunc('month', r.recovery_date)::date WHERE r.recovery_date BETWEEN %s AND %s), 0)""", (a, b, a, b))[0][0]
        num_ii = q(INTEREST + """ SELECT SUM(ia.amount / 100.0 * CASE WHEN ia.currency_code = 'CAD' THEN 1 ELSE f.usd END)
            FROM ia JOIN fxm f ON f.m = date_trunc('month', ia.accrual_month_end)::date WHERE ia.accrual_month_end BETWEEN %s AND %s""", (a, b))[0][0]
        # day-weighted average balance and annualization written out as in R13: (sum b_i d_i / D) and x 365 / D
        bal = q("""x AS (SELECT 1) SELECT s.snapshot_date, SUM(s.balance / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END),
              EXTRACT(DAY FROM s.snapshot_date)
            FROM loan_balance_snapshots s JOIN rl l USING (loan_id) JOIN fxd f ON f.d = s.snapshot_date
            WHERE s.snapshot_date BETWEEN %s AND %s GROUP BY 1""", (a, b))
        D = float(sum(r[2] for r in bal))
        avg = float(sum(r[1] * r[2] for r in bal)) / D
        out_r[lab] = {"M35": 100 * (float(num_co) * 365 / D) / avg, "M39": 100 * (float(num_ii) * 365 / D) / avg}
    return out_m, out_r


@check("C6", "R19 consent only for email and phone: M58, M59, M60, calendar 2025, and M60 by campaign channel")
def c6():
    t = td("campaign_contacts.contact_date", "2025-01-01", "2025-12-31")
    d = cube({"measures": ["campaign_contacts.m58_campaign_contacts", "campaign_contacts.m59_campaign_response_rate", "campaign_contacts.m60_consent_breaches"],
              "timeDimensions": t})[0]
    model = {"M58": d["campaign_contacts.m58_campaign_contacts"], "M59": d["campaign_contacts.m59_campaign_response_rate"], "M60": d["campaign_contacts.m60_consent_breaches"]}
    # a group with no records of M60's population is not a row (R25): the model marks it with r15_m60_customers = 0
    for r in cube({"measures": ["campaign_contacts.m60_consent_breaches", "campaign_contacts.r15_m60_customers"],
                   "dimensions": ["campaign_contacts.campaign_channel"], "timeDimensions": t}):
        if int(r["campaign_contacts.r15_m60_customers"]) > 0:
            model["M60_" + r["campaign_contacts.campaign_channel"]] = r["campaign_contacts.m60_consent_breaches"]
    rows = q("""x AS (SELECT 1) SELECT cm.channel,
            EXISTS (SELECT 1 FROM marketing_consents mc WHERE mc.customer_id = cc.customer_id AND mc.consent_given
                    AND cc.contact_date >= mc.valid_from AND (mc.valid_to IS NULL OR cc.contact_date < mc.valid_to)) AS ok,
            cc.responded
        FROM campaign_contacts cc JOIN campaigns cm USING (campaign_id)
        WHERE cc.contact_date BETWEEN '2025-01-01' AND '2025-12-31' AND cc.customer_id NOT IN (SELECT customer_id FROM test)""")
    allowed = [r for r in rows if r[0] in ("mail", "in_branch") or r[1]]
    breaches = [r for r in rows if r[0] in ("email", "phone") and not r[1]]
    ref = {"M58": len(allowed), "M59": 100.0 * sum(1 for r in allowed if r[2]) / len(allowed), "M60": len(breaches)}
    for ch in {r[0] for r in breaches}:
        ref["M60_" + ch] = sum(1 for r in breaches if r[0] == ch)
    return model, ref


@check("C7", "R14 judged up to 2026-07-31: M31 and M30 by month, Jan to Sep 2026 (Aug and Sep have no value)")
def c7():
    t = td("loan_installments.due_date", "2026-01-01", "2026-09-30", "month")
    d = cube({"measures": ["loan_installments.m31_missed_installments", "loan_installments.m30_on_time_payment_rate"], "timeDimensions": t})
    model = {}
    for r in d:
        mo = r["loan_installments.due_date.month"][:7]
        model[mo] = (r["loan_installments.m31_missed_installments"], r["loan_installments.m30_on_time_payment_rate"])
    rows = q(INST + """ SELECT to_char(due_date, 'YYYY-MM'),
            CASE WHEN COUNT(*) FILTER (WHERE due_date <= DATE '2026-07-31') > 0 THEN COUNT(*) FILTER (WHERE due_date <= DATE '2026-07-31' AND NOT ok30) END,
            100.0 * COUNT(*) FILTER (WHERE due_date <= DATE '2026-07-31' AND ot10) / NULLIF(COUNT(*) FILTER (WHERE due_date <= DATE '2026-07-31'), 0)
        FROM inst WHERE due_date BETWEEN '2026-01-01' AND '2026-09-30' GROUP BY 1""")
    ref = {r[0]: (r[1], r[2]) for r in rows}
    return model, ref


@check("C8", "R8 region from the address valid on the metric date: M02 by region at 2024-06-30, M56 by region 2025, M42 by region at 2026-09-30")
def c8():
    model, ref = {}, {}
    for r in cube({"measures": ["loan_snapshots.m02_active_loans"], "dimensions": ["loan_snapshots.region_code"],
                   "timeDimensions": td("loan_snapshots.snapshot_date", "2024-06-30", "2024-06-30")}):
        model["M02_" + str(r["loan_snapshots.region_code"])] = r["loan_snapshots.m02_active_loans"]
    for r in q("""x AS (SELECT 1) SELECT ad.province_code, COUNT(*) FROM loan_balance_snapshots s JOIN rl l USING (loan_id) JOIN lprim p USING (loan_id)
            LEFT JOIN addresses ad ON ad.customer_id = p.customer_id AND s.snapshot_date >= ad.valid_from AND (ad.valid_to IS NULL OR s.snapshot_date < ad.valid_to)
            WHERE s.snapshot_date = '2024-06-30' AND s.balance > 0 GROUP BY 1"""):
        ref["M02_" + str(r[0])] = r[1]
    for r in cube({"measures": ["complaints_opened.m56_complaints_opened"], "dimensions": ["complaints_opened.region_code"],
                   "timeDimensions": td("complaints_opened.opened_date", "2025-01-01", "2025-12-31")}):
        model["M56_" + str(r["complaints_opened.region_code"])] = r["complaints_opened.m56_complaints_opened"]
    for r in q("""x AS (SELECT 1) SELECT ad.province_code, COUNT(*) FROM complaints c
            LEFT JOIN addresses ad ON ad.customer_id = c.customer_id AND c.opened_date >= ad.valid_from AND (ad.valid_to IS NULL OR c.opened_date < ad.valid_to)
            WHERE c.opened_date BETWEEN '2025-01-01' AND '2025-12-31' AND c.customer_id NOT IN (SELECT customer_id FROM test) GROUP BY 1"""):
        ref["M56_" + str(r[0])] = r[1]
    for r in cube({"measures": ["deposit_snapshot_holders.m42_depositors"], "dimensions": ["deposit_snapshot_holders.region_code"],
                   "timeDimensions": td("deposit_snapshot_holders.snapshot_date", "2026-09-30", "2026-09-30")}):
        model["M42_" + str(r["deposit_snapshot_holders.region_code"])] = r["deposit_snapshot_holders.m42_depositors"]
    for r in q("""x AS (SELECT 1) SELECT ad.province_code, COUNT(DISTINCT h.customer_id) FROM deposit_balance_snapshots s JOIN ra a USING (account_id)
            JOIN account_holders h ON h.account_id = s.account_id
            LEFT JOIN addresses ad ON ad.customer_id = h.customer_id AND s.snapshot_date >= ad.valid_from AND (ad.valid_to IS NULL OR s.snapshot_date < ad.valid_to)
            WHERE s.snapshot_date = '2026-09-30' AND s.status = 'open' AND s.balance > 0 GROUP BY 1"""):
        ref["M42_" + str(r[0])] = r[1]
    return model, ref


@check("C9", "R10 loan branch = booking branch: M13 by branch, calendar 2025; M02 by branch at 2026-09-30")
def c9():
    model, ref = {}, {}
    for r in cube({"measures": ["new_loans.m13_new_loan_volume"], "dimensions": ["new_loans.branch_id"],
                   "timeDimensions": td("new_loans.orig_date", "2025-01-01", "2025-12-31")}):
        model["M13_" + str(r["new_loans.branch_id"])] = r["new_loans.m13_new_loan_volume"]
    for r in q("""x AS (SELECT 1) SELECT l.booking_branch_id, SUM(l.principal / 100.0 * CASE WHEN l.currency_code = 'CAD' THEN 1 ELSE f.usd END)
            FROM rl l JOIN fxd f ON f.d = l.orig_date WHERE l.orig_date BETWEEN '2025-01-01' AND '2025-12-31' GROUP BY 1"""):
        ref["M13_" + str(r[0])] = r[1]
    for r in cube({"measures": ["loan_snapshots.m02_active_loans"], "dimensions": ["loan_snapshots.branch_id"],
                   "timeDimensions": td("loan_snapshots.snapshot_date", "2026-09-30", "2026-09-30")}):
        model["M02_" + str(r["loan_snapshots.branch_id"])] = r["loan_snapshots.m02_active_loans"]
    for r in q("""x AS (SELECT 1) SELECT l.booking_branch_id, COUNT(*) FROM loan_balance_snapshots s JOIN rl l USING (loan_id)
            WHERE s.snapshot_date = '2026-09-30' AND s.balance > 0 GROUP BY 1"""):
        ref["M02_" + str(r[0])] = r[1]
    return model, ref


@check("C10", "R16 officer dimension is officer_id only: no officer_name dimension in any cube; M12 by officer_id, calendar 2025")
def c10():
    from cq import meta
    names = [d["name"] for c in meta()["cubes"] for d in c["dimensions"]]
    model = {"officer_name_dims": sum(1 for n in names if n.endswith(".officer_name")),
             "officer_id_dims": sum(1 for n in names if n.endswith(".officer_id"))}
    ref = {"officer_name_dims": 0, "officer_id_dims": 11}
    for r in cube({"measures": ["new_loans.m12_new_loans"], "dimensions": ["new_loans.officer_id"],
                   "timeDimensions": td("new_loans.orig_date", "2025-01-01", "2025-12-31")}):
        model["M12_" + str(r["new_loans.officer_id"])] = r["new_loans.m12_new_loans"]
    for r in q("x AS (SELECT 1) SELECT officer_id, COUNT(*) FROM rl WHERE orig_date BETWEEN '2025-01-01' AND '2025-12-31' GROUP BY 1"):
        ref["M12_" + str(r[0])] = r[1]
    return model, ref


# ---------------------------------------------------------------- runner
def compare(m, r):
    if isinstance(r, dict):
        if not isinstance(m, dict):
            return False, ["shape"]
        bad = []
        for k in set(m) | set(r):
            mv, rv = m.get(k), r.get(k)
            if isinstance(rv, (tuple, list)):
                if not (isinstance(mv, (tuple, list)) and all(close(a, b) for a, b in zip(mv, rv))):
                    bad.append(k)
            elif isinstance(rv, dict) or isinstance(mv, dict):
                if not compare(mv, rv)[0]:
                    bad.append(k)
            elif not close(mv, rv):
                bad.append(k)
        return not bad, bad
    return close(m, r), []


def main():
    only = set(sys.argv[1:])
    results = []
    for cid, what, f in CHECKS:
        if only and cid not in only:
            continue
        try:
            m, r = f()
            ok, bad = compare(m, r)
        except Exception as e:  # noqa: BLE001
            m, r, ok, bad = None, None, False, ["EXC " + repr(e)[:400]]
        n = len(r) if isinstance(r, dict) else 1
        print(f"{cid:4s} {'PASS' if ok else 'FAIL'} ({n} values) {what}")
        if not ok:
            for k in bad[:10]:
                print("     ", k, (m or {}).get(k) if isinstance(m, dict) else m, (r or {}).get(k) if isinstance(r, dict) else r)
        sample = None
        if isinstance(r, dict):
            k0 = sorted(r, key=str)[-1]
            sample = {"key": k0, "model": m.get(k0) if isinstance(m, dict) else None, "sql": r.get(k0)}
        else:
            sample = {"model": m, "sql": r}
        results.append({"id": cid, "what": what, "ok": ok, "n_values": n, "bad": bad, "sample": json.loads(json.dumps(sample, default=str))})
    json.dump(results, open("t_spot_checks.json" if not only else "t_spot_checks_partial.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
