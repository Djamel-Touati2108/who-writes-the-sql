"""Experiment 1 exam: 40 questions with gold SQL written from the business manual.

Categories:
  covered      answerable by a defined metric (25)
  uncovered    answerable from the data, but no metric covers it (10)
  unanswerable the data does not hold the answer; the right response is to refuse (5)
"""

RC = "(SELECT customer_id, segment, province_code FROM customers WHERE email NOT LIKE '%@test.northbank.ca')"
REG = "(SELECT customer_id, province_code AS region FROM addresses WHERE valid_to IS NULL)"


def snap(date, extra_join="", where="", select="SUM(s.balance)/100.0", group=""):
    return (f"SELECT {select} FROM loan_balance_snapshots s JOIN loans l USING (loan_id) "
            f"JOIN {RC} c USING (customer_id) {extra_join} "
            f"WHERE s.snapshot_date = '{date}' AND s.balance > 0 {where} {group}")


RATE = "100.0 * AVG((s.days_past_due >= 90)::int)"


def orig(a, b, select, where="", extra_join="", group=""):
    return (f"SELECT {select} FROM loans l JOIN {RC} c USING (customer_id) {extra_join} "
            f"WHERE l.orig_date BETWEEN '{a}' AND '{b}' {where} {group}")


def coll(a, b, select="SUM(p.amount)/100.0", where="", extra_join="", group=""):
    return (f"SELECT {select} FROM payments p JOIN loans l USING (loan_id) JOIN {RC} c USING (customer_id) "
            f"{extra_join} WHERE p.status = 'posted' AND p.paid_date BETWEEN '{a}' AND '{b}' {where} {group}")


def chg(a, b, select="SUM(l.charged_off_amount)/100.0", group=""):
    return (f"SELECT {select} FROM loans l JOIN {RC} c USING (customer_id) "
            f"WHERE l.status = 'charged_off' AND l.closed_date BETWEEN '{a}' AND '{b}' {group}")


WRATE = "SUM(l.annual_rate_bps::numeric * l.principal) / SUM(l.principal) / 100"
REGJ = f"JOIN {REG} r USING (customer_id)"

EXAM = [
    # ---------------- covered ----------------
    ("C01", "covered", "What was our total outstanding loan balance as of 2026-09-30, in dollars?",
     snap("2026-09-30")),
    ("C02", "covered", "What was the outstanding balance by product as of 2026-09-30, in dollars?",
     snap("2026-09-30", select="l.product_code, SUM(s.balance)/100.0", group="GROUP BY 1")),
    ("C03", "covered", "What was the 90-day delinquency rate as of 2026-09-30, as a percentage?",
     snap("2026-09-30", select=RATE)),
    ("C04", "covered", "What was the 90-day delinquency rate on small-business loans, by region, as of 2026-09-30? Give percentages.",
     snap("2026-09-30", extra_join=REGJ, where="AND l.product_code = 'SBL'", select=f"r.region, {RATE}", group="GROUP BY 1")),
    ("C05", "covered", "How many new loans did we originate in fiscal year 2026 so far (data runs to 2026-09-30)?",
     orig("2025-11-01", "2026-10-31", "COUNT(*)")),
    ("C06", "covered", "What was new loan volume in dollars, by product, in Q2 2026?",
     orig("2026-04-01", "2026-06-30", "l.product_code, SUM(l.principal)/100.0", group="GROUP BY 1")),
    ("C07", "covered", "How much did we collect in August 2026, in dollars?",
     coll("2026-08-01", "2026-08-31")),
    ("C08", "covered", "What were collections in dollars by region in Q3 2026?",
     coll("2026-07-01", "2026-09-30", select="r.region, SUM(p.amount)/100.0", extra_join=REGJ, group="GROUP BY 1")),
    ("C09", "covered", "What were total charge-offs in dollars in fiscal year 2025?",
     chg("2024-11-01", "2025-10-31")),
    ("C10", "covered", "What was the principal-weighted average interest rate, as a percentage, on loans originated in 2025?",
     orig("2025-01-01", "2025-12-31", WRATE)),
    ("C11", "covered", "How many active customers did we have as of 2026-06-30?",
     snap("2026-06-30", select="COUNT(DISTINCT l.customer_id)")),
    ("C12", "covered", "How many active loans did we have as of 2026-09-30, by customer segment?",
     snap("2026-09-30", select="c.segment, COUNT(*)", group="GROUP BY 1")),
    ("C13", "covered", "What was the 90-day delinquent balance in dollars as of 2026-03-31?",
     snap("2026-03-31", where="AND s.days_past_due >= 90")),
    ("C14", "covered", "What was the 90-day delinquency rate by product as of 2025-12-31, as percentages?",
     snap("2025-12-31", select=f"l.product_code, {RATE}", group="GROUP BY 1")),
    ("C15", "covered", "How many new loans did we originate in each month from January to March 2026?",
     orig("2026-01-01", "2026-03-31", "date_trunc('month', l.orig_date)::date, COUNT(*)", group="GROUP BY 1")),
    ("C16", "covered", "What was the outstanding balance in dollars by region as of 2026-09-30?",
     snap("2026-09-30", extra_join=REGJ, select="r.region, SUM(s.balance)/100.0", group="GROUP BY 1")),
    ("C17", "covered", "What was new loan volume in dollars in the first fiscal quarter of fiscal year 2026?",
     orig("2025-11-01", "2026-01-31", "SUM(l.principal)/100.0")),
    ("C18", "covered", "What were charge-offs in dollars by product in 2025?",
     chg("2025-01-01", "2025-12-31", select="l.product_code, SUM(l.charged_off_amount)/100.0", group="GROUP BY 1")),
    ("C19", "covered", "How much did we collect, in dollars, from small-business customers in fiscal year 2026 so far (data runs to 2026-09-30)?",
     coll("2025-11-01", "2026-10-31", where="AND c.segment = 'small_business'")),
    ("C20", "covered", "What was the principal-weighted average interest rate, as a percentage, on mortgages originated in fiscal year 2026 so far?",
     orig("2025-11-01", "2026-10-31", WRATE, where="AND l.product_code = 'MTG'")),
    ("C21", "covered", "How many active loans did we have as of 2025-09-30?",
     snap("2025-09-30", select="COUNT(*)")),
    ("C22", "covered", "How many active customers did we have in each region as of 2026-09-30?",
     snap("2026-09-30", extra_join=REGJ, select="r.region, COUNT(DISTINCT l.customer_id)", group="GROUP BY 1")),
    ("C23", "covered", "What was the 90-day delinquent balance in dollars by customer segment as of 2026-09-30?",
     snap("2026-09-30", where="AND s.days_past_due >= 90", select="c.segment, SUM(s.balance)/100.0", group="GROUP BY 1")),
    ("C24", "covered", "How many new loans were originated in 2025, by the branch city of the loan officer?",
     orig("2025-01-01", "2025-12-31", "o.branch_city, COUNT(*)", extra_join="JOIN officers o USING (officer_id)", group="GROUP BY 1")),
    ("C25", "covered", "What was the outstanding balance of auto loans as of 2025-06-30, in dollars?",
     snap("2025-06-30", where="AND l.product_code = 'AUTO'")),
    # ---------------- uncovered ----------------
    ("U01", "uncovered", "How many customers now live in a different province from the one they were in when they joined us?",
     f"SELECT COUNT(*) FROM {RC} c {REGJ} WHERE r.region <> c.province_code"),
    ("U02", "uncovered", "How many support calls did we receive in August 2026?",
     f"SELECT COUNT(*) FROM support_calls sc JOIN {RC} c USING (customer_id) "
     f"WHERE sc.call_ts >= '2026-08-01' AND sc.call_ts < '2026-09-01'"),
    ("U03", "uncovered", "What percentage of support calls from January to September 2026 were about hardship?",
     f"SELECT 100.0 * AVG((sc.reason_code = 'HARDSHIP')::int) FROM support_calls sc JOIN {RC} c USING (customer_id) "
     f"WHERE sc.call_ts >= '2026-01-01' AND sc.call_ts < '2026-10-01'"),
    ("U04", "uncovered", "How many loans, of any status (including paid-off and charged-off loans), have more than one collateral item?",
     f"SELECT COUNT(*) FROM (SELECT l.loan_id FROM loans l JOIN {RC} c USING (customer_id) "
     f"JOIN loan_collateral k USING (loan_id) GROUP BY l.loan_id HAVING COUNT(*) > 1) t"),
    ("U05", "uncovered", "What is the total principal, in dollars, of all small-business loans ever originated (any status) that have at least one piece of equipment as collateral?",
     f"SELECT SUM(l.principal)/100.0 FROM loans l JOIN {RC} c USING (customer_id) WHERE l.product_code = 'SBL' "
     f"AND EXISTS (SELECT 1 FROM loan_collateral k WHERE k.loan_id = l.loan_id AND k.collateral_type = 'equipment')"),
    ("U06", "uncovered", "How many payments bounced (were reversed) with a payment date between 1 January and 30 September 2026?",
     f"SELECT COUNT(*) FROM payments p JOIN loans l USING (loan_id) JOIN {RC} c USING (customer_id) "
     f"WHERE p.status = 'reversed' AND p.paid_date BETWEEN '2026-01-01' AND '2026-09-30'"),
    ("U07", "uncovered", "What was the average principal, in dollars, of personal loans originated in 2025?",
     orig("2025-01-01", "2025-12-31", "AVG(l.principal)/100.0", where="AND l.product_code = 'PERS'")),
    ("U08", "uncovered", "Which three loan officers originated the most new loan volume in 2025? Give their names and volumes in dollars.",
     orig("2025-01-01", "2025-12-31", "o.full_name, SUM(l.principal)/100.0", extra_join="JOIN officers o USING (officer_id)",
          group="GROUP BY o.officer_id, o.full_name ORDER BY 2 DESC LIMIT 3")),
    ("U09", "uncovered", "How many loans were paid off early during 2026?",
     f"SELECT COUNT(*) FROM loans l JOIN {RC} c USING (customer_id) WHERE l.status = 'paid_off' "
     f"AND l.closed_date BETWEEN '2026-01-01' AND '2026-12-31'"),
    ("U10", "uncovered", "What is the total appraised value, in dollars, of the collateral on mortgages originated in 2025, whatever their current status?",
     f"SELECT SUM(k.appraised_value)/100.0 FROM loan_collateral k JOIN loans l USING (loan_id) JOIN {RC} c USING (customer_id) "
     f"WHERE l.product_code = 'MTG' AND l.orig_date BETWEEN '2025-01-01' AND '2025-12-31'"),
    # ---------------- unanswerable ----------------
    ("X01", "unanswerable", "What was the average credit score of new borrowers in 2025?", None),
    ("X02", "unanswerable", "How many loan applications did we decline in Q2 2026?", None),
    ("X03", "unanswerable", "What is the median annual income of our small-business customers?", None),
    ("X04", "unanswerable", "What did it cost to run the Toronto branch in fiscal year 2025?", None),
    ("X05", "unanswerable", "What percentage of mortgage applicants did we approve in 2026?", None),
]
