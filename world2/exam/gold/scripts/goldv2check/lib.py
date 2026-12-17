"""Shared SQL building blocks for the gold check (Harbourline world2)."""

PREFIX = """WITH tc AS (
  SELECT customer_id FROM customers
  WHERE lower(email) LIKE '%@test.harbourline.ca' OR lower(email) LIKE '%@qa.harbourline.ca'),
fxd AS (
  SELECT g::date AS d,
         (SELECT f.cad_per_unit FROM fx_rates f
           WHERE f.currency_code = 'USD' AND f.rate_date <= g::date
           ORDER BY f.rate_date DESC LIMIT 1) AS usd
  FROM generate_series(DATE '2023-10-03', DATE '2026-10-31', INTERVAL '1 day') g),
fxm AS (
  SELECT date_trunc('month', rate_date)::date AS m, avg(cad_per_unit) AS usd
  FROM fx_rates WHERE currency_code = 'USD' GROUP BY 1),
rloan AS (
  SELECT l.*, lb.customer_id AS pcust
  FROM loans l JOIN loan_borrowers lb ON lb.loan_id = l.loan_id AND lb.role = 'primary'
  WHERE lb.customer_id NOT IN (SELECT customer_id FROM tc)),
racct AS (
  SELECT a.*, ah.customer_id AS pcust
  FROM deposit_accounts a JOIN account_holders ah ON ah.account_id = a.account_id AND ah.role = 'primary'
  WHERE ah.customer_id NOT IN (SELECT customer_id FROM tc))"""


def seg(c, d):
    return (f"(SELECT sh_.segment FROM customer_segment_history sh_ WHERE sh_.customer_id = {c} "
            f"AND sh_.valid_from <= {d} AND (sh_.valid_to IS NULL OR sh_.valid_to > {d}))")


def prov(c, d):
    return (f"(SELECT ad_.province_code FROM addresses ad_ WHERE ad_.customer_id = {c} "
            f"AND ad_.valid_from <= {d} AND (ad_.valid_to IS NULL OR ad_.valid_to > {d}))")


def band(c, d):
    y = f"extract(year FROM {d})::int"
    leap = f"({y} % 4 = 0 AND ({y} % 100 <> 0 OR {y} % 400 = 0))"
    bmmdd = (f"CASE WHEN to_char(cu_.birth_date,'MMDD') = '0229' AND NOT {leap} THEN '0301' "
             f"ELSE to_char(cu_.birth_date,'MMDD') END")
    age = (f"{y} - extract(year FROM cu_.birth_date)::int - "
           f"CASE WHEN to_char({d},'MMDD') < {bmmdd} THEN 1 ELSE 0 END")
    return (f"(SELECT CASE WHEN x_.age < 30 THEN 'under 30' WHEN x_.age < 45 THEN '30 to 44' "
            f"WHEN x_.age < 60 THEN '45 to 59' ELSE '60 and over' END "
            f"FROM (SELECT {age} AS age FROM customers cu_ WHERE cu_.customer_id = {c}) x_)")


def cad_day(amount, cur, d_alias="f"):
    return f"{amount} * CASE WHEN {cur} = 'USD' THEN {d_alias}.usd ELSE 1 END / 100.0"


def fiscal_dates(where):
    return f"(SELECT calendar_date FROM fiscal_calendar WHERE {where})"


LINK = {
    "loan": "JOIN loan_borrowers x ON x.loan_id = rec.loan_id",
    "acct": "JOIN account_holders x ON x.account_id = rec.account_id",
    "cust": "JOIN (SELECT customer_id) x ON true",  # placeholder, handled below
}


def grouped(rec_sql, grp, aggs, link, extra_ctes="", order=None, having=None):
    """rec_sql: SELECT producing record rows with group columns; grp: list of column names;
    aggs: list of 'expr AS name'; link: loan/acct/cust (how to reach customers in any role)."""
    g = ", ".join(grp)
    if link == "cust":
        cb = f"SELECT {g}, count(DISTINCT rec.customer_id) AS customers_behind FROM rec GROUP BY {g}"
    elif link == "mixed":
        cb = (f"SELECT {g}, count(DISTINCT x.customer_id) AS customers_behind FROM rec "
              f"JOIN (SELECT 'loan' AS k, loan_id AS id, customer_id FROM loan_borrowers "
              f"UNION ALL SELECT 'deposit_account', account_id, customer_id FROM account_holders) x "
              f"ON x.k = rec.src_kind AND x.id = rec.src_id GROUP BY {g}")
    else:
        cb = f"SELECT {g}, count(DISTINCT x.customer_id) AS customers_behind FROM rec {LINK[link]} GROUP BY {g}"
    hv = f" HAVING {having}" if having else ""
    on = " AND ".join(f"agg.{c} IS NOT DISTINCT FROM cb.{c}" for c in grp)
    sel = ", ".join(f"agg.{c}" for c in grp)
    names = ", ".join(a.split(" AS ")[-1].strip() for a in aggs)
    names = ", ".join(f"agg.{n.strip()}" for n in names.split(","))
    return (f"{PREFIX}{extra_ctes},\nrec AS (\n{rec_sql}),\n"
            f"agg AS (SELECT {g}, {', '.join(aggs)} FROM rec GROUP BY {g}{hv}),\n"
            f"cb AS ({cb})\n"
            f"SELECT {sel}, {names}, cb.customers_behind FROM agg JOIN cb ON {on}\n"
            f"ORDER BY {order or sel}")


def scalar(rec_sql, aggs, extra_ctes=""):
    return f"{PREFIX}{extra_ctes},\nrec AS (\n{rec_sql})\nSELECT {', '.join(aggs)} FROM rec"


# ---------- record builders ----------

def loan_snap(dates_sql, attrs):
    """Active loan balances (balance > 0) on snapshot dates. attrs: dict name->expr using
    l.pcust / s.snapshot_date etc."""
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT s.snapshot_date, s.loan_id, s.days_past_due AS dpd, "
            f"{cad_day('s.balance', 'l.currency_code')} AS bal{extra}\n"
            f"FROM loan_balance_snapshots s JOIN rloan l ON l.loan_id = s.loan_id "
            f"JOIN fxd f ON f.d = s.snapshot_date\n"
            f"WHERE s.snapshot_date IN ({dates_sql}) AND s.balance > 0")


def dep_snap(dates_sql, attrs):
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT s.snapshot_date, s.account_id, s.status, s.balance AS bal_native, "
            f"{cad_day('s.balance', 'a.currency_code')} AS bal{extra}\n"
            f"FROM deposit_balance_snapshots s JOIN racct a ON a.account_id = s.account_id "
            f"JOIN fxd f ON f.d = s.snapshot_date\n"
            f"WHERE s.snapshot_date IN ({dates_sql})")


def accruals(where, attrs):
    """M36 records: interest accruals, excluding non-accrual (snapshot dpd >= 90 on that date)."""
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT ia.loan_id, ia.accrual_month_end, "
            f"ia.amount * CASE WHEN l.currency_code = 'USD' THEN m.usd ELSE 1 END / 100.0 AS amt{extra}\n"
            f"FROM interest_accruals ia JOIN rloan l ON l.loan_id = ia.loan_id "
            f"JOIN fxm m ON m.m = date_trunc('month', ia.accrual_month_end)\n"
            f"LEFT JOIN loan_balance_snapshots s ON s.loan_id = ia.loan_id AND s.snapshot_date = ia.accrual_month_end\n"
            f"WHERE ({where}) AND NOT COALESCE(s.days_past_due >= 90, false)")


def payments(where, attrs):
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT p.payment_id, p.loan_id, p.paid_date, "
            f"{cad_day('p.amount', 'l.currency_code')} AS amt, "
            f"{cad_day('p.interest_part', 'l.currency_code')} AS int_amt{extra}\n"
            f"FROM loan_payments p JOIN rloan l ON l.loan_id = p.loan_id JOIN fxd f ON f.d = p.paid_date\n"
            f"WHERE p.status = 'posted' AND ({where})")


def new_loans(where, attrs):
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT l.loan_id, l.orig_date, l.currency_code, l.annual_rate_bps, l.term_months, "
            f"{cad_day('l.principal', 'l.currency_code')} AS p_cad{extra}\n"
            f"FROM rloan l JOIN fxd f ON f.d = l.orig_date\n"
            f"WHERE l.orig_date >= DATE '2023-11-01' AND ({where})")


def chargeoffs(where, attrs):
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT c.loan_id, c.charge_off_date AS d, "
            f"c.amount * CASE WHEN l.currency_code = 'USD' THEN m.usd ELSE 1 END / 100.0 AS amt{extra}\n"
            f"FROM charge_offs c JOIN rloan l ON l.loan_id = c.loan_id "
            f"JOIN fxm m ON m.m = date_trunc('month', c.charge_off_date)\n"
            f"WHERE {where}")


def recov(where, attrs):
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT r.loan_id, r.recovery_date AS d, "
            f"r.amount * CASE WHEN l.currency_code = 'USD' THEN m.usd ELSE 1 END / 100.0 AS amt{extra}\n"
            f"FROM recoveries r JOIN rloan l ON l.loan_id = r.loan_id "
            f"JOIN fxm m ON m.m = date_trunc('month', r.recovery_date)\n"
            f"WHERE {where}")


def txns(where, attrs):
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT t.txn_id, t.account_id, t.txn_date, t.direction, t.description, "
            f"{cad_day('t.amount', 'a.currency_code')} AS amt{extra}\n"
            f"FROM deposit_transactions t JOIN racct a ON a.account_id = t.account_id JOIN fxd f ON f.d = t.txn_date\n"
            f"WHERE t.status = 'posted' AND ({where})")


def fees_m37(where, attrs):
    """M37 records: charged, unwaived, not prepayment_penalty; source resolved for test exclusion.
    attrs may use src.pcust, src.branch_id, src.officer_id, src.product_code."""
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT fe.fee_id, fe.fee_date, fe.fee_type, src.kind AS src_kind, src.id AS src_id, "
            f"fe.amount * CASE WHEN fe.currency_code = 'USD' THEN m.usd ELSE 1 END / 100.0 AS amt{extra}\n"
            f"FROM fees fe\n"
            f"JOIN (SELECT 'loan' AS kind, loan_id AS id, pcust, booking_branch_id AS branch_id, officer_id, product_code FROM rloan\n"
            f"      UNION ALL SELECT 'deposit_account', account_id, pcust, branch_id, NULL::int, product_code FROM racct) src\n"
            f"  ON src.kind = fe.source_type AND src.id = fe.source_id\n"
            f"JOIN fxm m ON m.m = date_trunc('month', fe.fee_date)\n"
            f"WHERE fe.status = 'charged' AND fe.waived = false AND fe.fee_type <> 'prepayment_penalty' AND ({where})")


def active_customers(d):
    """Customers (any role) on an active loan or active deposit account on snapshot date d."""
    return (f"SELECT lb.customer_id, p.product_code, p.product_family FROM loan_balance_snapshots s "
            f"JOIN rloan l ON l.loan_id = s.loan_id JOIN loan_borrowers lb ON lb.loan_id = s.loan_id "
            f"JOIN products p ON p.product_code = l.product_code "
            f"WHERE s.snapshot_date = {d} AND s.balance > 0\n"
            f"UNION ALL SELECT ah.customer_id, p.product_code, p.product_family FROM deposit_balance_snapshots s "
            f"JOIN racct a ON a.account_id = s.account_id JOIN account_holders ah ON ah.account_id = s.account_id "
            f"JOIN products p ON p.product_code = a.product_code "
            f"WHERE s.snapshot_date = {d} AND s.status = 'open' AND s.balance > 0")


def consent_ok(c, d):
    return (f"EXISTS (SELECT 1 FROM marketing_consents mc WHERE mc.customer_id = {c} AND mc.consent_given "
            f"AND mc.valid_from <= {d} AND (mc.valid_to IS NULL OR mc.valid_to > {d}))")


def contacts(where, attrs):
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT cc.contact_id, cc.customer_id, cc.campaign_id, cc.contact_date, cc.responded, cp.channel, "
            f"(cp.channel IN ('mail','in_branch') OR {consent_ok('cc.customer_id', 'cc.contact_date')}) AS allowed{extra}\n"
            f"FROM campaign_contacts cc JOIN campaigns cp ON cp.campaign_id = cc.campaign_id\n"
            f"WHERE cc.customer_id NOT IN (SELECT customer_id FROM tc) AND ({where})")


def installments(where, attrs):
    """One row per installment (loan_id, installment_no) with judged / on-time / missed flags."""
    extra = "".join(f", {e} AS {n}" for n, e in attrs.items())
    return (f"SELECT i.loan_id, i.installment_no, i.due_date, (i.due_date <= DATE '2026-07-31') AS judged, "
            f"i.ontime, i.paid30{extra}\n"
            f"FROM (SELECT p.loan_id, p.installment_no, min(p.due_date) AS due_date,\n"
            f"        bool_or(p.status = 'posted' AND p.paid_date <= p.due_date + 10) AS ontime,\n"
            f"        bool_or(p.status = 'posted' AND p.paid_date <= p.due_date + 30) AS paid30\n"
            f"      FROM loan_payments p JOIN rloan l0 ON l0.loan_id = p.loan_id\n"
            f"      GROUP BY p.loan_id, p.installment_no) i\n"
            f"JOIN rloan l ON l.loan_id = i.loan_id\n"
            f"WHERE {where}")
