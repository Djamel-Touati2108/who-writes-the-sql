"""Independent checker helpers: Cube client, Postgres client, SQL building blocks
written from business_manual.md (not from the Cube model)."""
import json, time, urllib.parse, urllib.request, decimal
import psycopg2

CUBE = "http://localhost:4001/cubejs-api/v1/load"
DSN = "host=127.0.0.1 port=5433 dbname=world2 user=w2_reader"
TEST = "'%@test.harbourline.ca'"

_conn = None
def db():
    global _conn
    if _conn is None:
        _conn = psycopg2.connect(DSN)
        _conn.set_session(readonly=True, autocommit=True)
        with _conn.cursor() as c:
            c.execute("SET statement_timeout = '600s'")
    return _conn

def sql(q):
    with db().cursor() as c:
        c.execute(q)
        cols = [d[0] for d in c.description]
        out = []
        for r in c.fetchall():
            out.append({k: (float(v) if isinstance(v, decimal.Decimal) else v) for k, v in zip(cols, r)})
        return out

def cube(query, tries=120):
    url = CUBE + "?query=" + urllib.parse.quote(json.dumps(query))
    for _ in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                body = json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = json.loads(e.read() or b"{}")
            if "error" in body and body["error"] != "Continue wait":
                return {"error": body["error"]}
        if body.get("error") == "Continue wait":
            time.sleep(1); continue
        if "error" in body:
            return {"error": body["error"]}
        return {"data": body["data"], "sql": None}
    return {"error": "timeout"}

# ---------------------------------------------------------------- SQL pieces
# R2: daily USD rate with latest-earlier fallback
FXD = ("fxd AS (SELECT g::date AS d, (SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code='USD' "
       "AND r.rate_date <= g::date ORDER BY r.rate_date DESC LIMIT 1) AS usd "
       "FROM generate_series(DATE '2023-10-01', DATE '2026-10-31', INTERVAL '1 day') g)")

def rate(ccy, fx_alias):
    return f"(CASE WHEN {ccy}='CAD' THEN 1 ELSE {fx_alias}.usd END)"

def age_band(birth, d):
    # whole years since birth; a 29 February birthday falls on 1 March in other years (manual, age bands)
    a = (f"(date_part('year', {d}) - date_part('year', {birth}) - CASE WHEN (date_part('month', {d}), date_part('day', {d})) "
         f"< (date_part('month', {birth}), date_part('day', {birth})) THEN 1 ELSE 0 END)")
    return (f"(CASE WHEN {a} < 30 THEN 'under 30' WHEN {a} < 45 THEN '30 to 44' "
            f"WHEN {a} < 60 THEN '45 to 59' ELSE '60 and over' END)")

def cust_join(p, cust, d):
    """Joins giving a customer's region (current address, R8), segment on date d (R9, R22), age band on d."""
    return (f" JOIN customers {p}c ON {p}c.customer_id = {cust}"
            f" JOIN addresses {p}a ON {p}a.customer_id = {cust} AND {p}a.valid_to IS NULL"
            f" LEFT JOIN customer_segment_history {p}s ON {p}s.customer_id = {cust} AND {p}s.valid_from <= {d}"
            f" AND ({p}s.valid_to IS NULL OR {p}s.valid_to > {d}) ")

def cust_cols(p, d):
    return (f"{p}a.province_code AS region_code, {p}s.segment AS segment, "
            f"{age_band(p+'c.birth_date', d)} AS age_band")

def notest(p):
    return f"{p}c.email NOT LIKE {TEST}"

# per-loan attributes: product, currency, officer, branch at orig_date (R10), primary customer (R11), channel
LOANINFO = """loaninfo AS (
  SELECT l.loan_id, l.product_code, pr.product_family, l.currency_code, l.officer_id, obh.branch_id,
         l.orig_date, l.principal, l.annual_rate_bps, l.term_months, l.application_id, la.channel,
         lb.customer_id AS prim
  FROM loans l
  JOIN products pr ON pr.product_code = l.product_code
  JOIN loan_borrowers lb ON lb.loan_id = l.loan_id AND lb.role = 'primary'
  JOIN customers xc ON xc.customer_id = lb.customer_id AND xc.email NOT LIKE '%@test.harbourline.ca'
  LEFT JOIN officer_branch_history obh ON obh.officer_id = l.officer_id AND obh.valid_from <= l.orig_date
       AND (obh.valid_to IS NULL OR obh.valid_to > l.orig_date)
  LEFT JOIN loan_applications la ON la.application_id = l.application_id)"""

ACCINFO = """accinfo AS (
  SELECT a.account_id, a.product_code, pr.product_family, a.currency_code, a.branch_id, a.opened_date,
         ah.customer_id AS prim
  FROM deposit_accounts a
  JOIN products pr ON pr.product_code = a.product_code
  JOIN account_holders ah ON ah.account_id = a.account_id AND ah.role = 'primary'
  JOIN customers xc ON xc.customer_id = ah.customer_id AND xc.email NOT LIKE '%@test.harbourline.ca')"""

PARTIES = """parties AS (
  SELECT 'L' AS k, loan_id AS id, customer_id FROM loan_borrowers
  UNION ALL SELECT 'A', account_id, customer_id FROM account_holders
  UNION ALL SELECT 'C', customer_id, customer_id FROM customers)"""

LOANDIMS = "li.product_code, li.product_family, li.currency_code, li.branch_id, li.officer_id"
ACCDIMS = "ai.product_code, ai.product_family, ai.currency_code, ai.branch_id, NULL::int AS officer_id"

def consent_ok(cust, d):
    return (f"EXISTS (SELECT 1 FROM marketing_consents mc WHERE mc.customer_id = {cust} AND mc.consent_given "
            f"AND mc.valid_from <= {d} AND (mc.valid_to IS NULL OR mc.valid_to > {d}))")

# ------------------------------------------------------------------ bases
# Each base: one row per record, with d (counting date), pk_k/pk_id (R15 parties) and dimension columns.
BASES = {}

BASES['loan_snap'] = (["fxd", "loaninfo"], f"""
SELECT s.snapshot_date AS d, 'L' AS pk_k, s.loan_id AS pk_id, s.loan_id,
       s.balance/100.0 * {rate('li.currency_code','fx')} AS bal, s.balance > 0 AS active, s.days_past_due AS dpd,
       EXISTS (SELECT 1 FROM loan_modifications m WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date) AS modified,
       EXISTS (SELECT 1 FROM loan_collateral c WHERE c.loan_id = s.loan_id) AS secured,
       {LOANDIMS}, {cust_cols('p', 's.snapshot_date')}
FROM loan_balance_snapshots s JOIN loaninfo li ON li.loan_id = s.loan_id
JOIN fxd fx ON fx.d = s.snapshot_date {cust_join('p', 'li.prim', 's.snapshot_date')}""")

BASES['loan_snap_coll'] = (["fxd", "loaninfo"], f"""
SELECT s.snapshot_date AS d, 'L' AS pk_k, s.loan_id AS pk_id, s.loan_id,
       s.balance/100.0 * {rate('li.currency_code','fx')} AS bal, s.balance > 0 AS active, ct.collateral_type,
       {LOANDIMS}, {cust_cols('p', 's.snapshot_date')}
FROM loan_balance_snapshots s JOIN loaninfo li ON li.loan_id = s.loan_id
JOIN (SELECT DISTINCT l.loan_id, COALESCE(c.collateral_type, 'none') AS collateral_type
      FROM loans l LEFT JOIN loan_collateral c ON c.loan_id = l.loan_id) ct ON ct.loan_id = s.loan_id
JOIN fxd fx ON fx.d = s.snapshot_date {cust_join('p', 'li.prim', 's.snapshot_date')}""")

# M03: every borrower (any role) of active loans, classified by own attributes
BASES['loan_borrowers_active'] = (["loaninfo"], f"""
SELECT s.snapshot_date AS d, 'C' AS pk_k, b.customer_id AS pk_id, b.customer_id,
       {LOANDIMS}, {cust_cols('p', 's.snapshot_date')}
FROM loan_balance_snapshots s JOIN loaninfo li ON li.loan_id = s.loan_id
JOIN loan_borrowers b ON b.loan_id = s.loan_id {cust_join('p', 'b.customer_id', 's.snapshot_date')}
WHERE s.balance > 0""")

BASES['new_loans'] = (["fxd", "loaninfo"], f"""
SELECT li.orig_date AS d, 'L' AS pk_k, li.loan_id AS pk_id, li.loan_id,
       li.principal/100.0 * {rate('li.currency_code','fx')} AS pcad, li.annual_rate_bps AS bps, li.term_months AS term,
       li.channel, {LOANDIMS}, {cust_cols('p', 'li.orig_date')}
FROM loaninfo li JOIN fxd fx ON fx.d = li.orig_date {cust_join('p', 'li.prim', 'li.orig_date')}
WHERE li.orig_date >= DATE '2023-11-01'""")

# M17: customers (any role) whose first orig_date (all their loans) is from 2023-11-01; rows = their loans on that date
BASES['new_borrowers'] = (["loaninfo"], f"""
SELECT f.first_d AS d, 'C' AS pk_k, f.customer_id AS pk_id, f.customer_id, li.channel,
       {LOANDIMS}, {cust_cols('p', 'f.first_d')}
FROM (SELECT b.customer_id, min(l.orig_date) AS first_d FROM loan_borrowers b JOIN loans l ON l.loan_id = b.loan_id
      GROUP BY b.customer_id) f
JOIN loan_borrowers b2 ON b2.customer_id = f.customer_id
JOIN loaninfo li ON li.loan_id = b2.loan_id AND li.orig_date = f.first_d
{cust_join('p', 'f.customer_id', 'f.first_d')}
WHERE f.first_d >= DATE '2023-11-01'""")

BASES['apps_recv'] = ([], f"""
SELECT a.received_date AS d, 'C' AS pk_k, a.customer_id AS pk_id, a.application_id, a.product_code, pr.product_family,
       a.currency_code, a.channel, {cust_cols('p', 'a.received_date')}
FROM loan_applications a JOIN products pr ON pr.product_code = a.product_code
{cust_join('p', 'a.customer_id', 'a.received_date')} WHERE {notest('p')}""")

BASES['apps_dec'] = ([], f"""
SELECT a.decision_date AS d, 'C' AS pk_k, a.customer_id AS pk_id, a.application_id, a.decision,
       a.decision_date - a.received_date AS days,
       EXISTS (SELECT 1 FROM loans l WHERE l.application_id = a.application_id AND l.orig_date <= DATE '2026-09-30') AS pulled,
       a.product_code, pr.product_family, a.currency_code, a.channel, {cust_cols('p', 'a.decision_date')}
FROM loan_applications a JOIN products pr ON pr.product_code = a.product_code
{cust_join('p', 'a.customer_id', 'a.decision_date')} WHERE {notest('p')} AND a.decision_date IS NOT NULL""")

BASES['payments'] = (["fxd", "loaninfo"], f"""
SELECT lp.paid_date AS d, 'L' AS pk_k, lp.loan_id AS pk_id,
       lp.amount/100.0 * {rate('li.currency_code','fx')} AS amt,
       lp.interest_part/100.0 * {rate('li.currency_code','fx')} AS intp,
       {LOANDIMS}, {cust_cols('p', 'lp.paid_date')}
FROM loan_payments lp JOIN loaninfo li ON li.loan_id = lp.loan_id JOIN fxd fx ON fx.d = lp.paid_date
{cust_join('p', 'li.prim', 'lp.paid_date')} WHERE lp.status = 'posted'""")

BASES['installments'] = (["loaninfo"], f"""
SELECT i.due_date AS d, 'L' AS pk_k, i.loan_id AS pk_id, i.loan_id, i.installment_no,
       i.due_date <= DATE '2026-08-31' AS judged, i.ontime, i.paid30,
       {LOANDIMS}, {cust_cols('p', 'i.due_date')}
FROM (SELECT loan_id, installment_no, min(due_date) AS due_date,
             bool_or(status = 'posted' AND paid_date <= due_date + 5) AS ontime,
             bool_or(status = 'posted' AND paid_date <= due_date + 30) AS paid30
      FROM loan_payments GROUP BY loan_id, installment_no) i
JOIN loaninfo li ON li.loan_id = i.loan_id {cust_join('p', 'li.prim', 'i.due_date')}""")

BASES['losses'] = (["fxd", "loaninfo"], f"""
SELECT e.d, 'L' AS pk_k, e.loan_id AS pk_id, e.kind,
       e.amount/100.0 * {rate('li.currency_code','fx')} AS amt,
       {LOANDIMS}, {cust_cols('p', 'e.d')}
FROM (SELECT charge_off_date AS d, loan_id, amount, 'co' AS kind FROM charge_offs
      UNION ALL SELECT recovery_date, loan_id, amount, 'rec' FROM recoveries) e
JOIN loaninfo li ON li.loan_id = e.loan_id JOIN fxd fx ON fx.d = e.d
{cust_join('p', 'li.prim', 'e.d')}""")

BASES['accruals'] = (["fxd", "loaninfo"], f"""
SELECT ia.accrual_month_end AS d, 'L' AS pk_k, ia.loan_id AS pk_id,
       ia.amount/100.0 * {rate('li.currency_code','fx')} AS amt,
       {LOANDIMS}, {cust_cols('p', 'ia.accrual_month_end')}
FROM interest_accruals ia JOIN loaninfo li ON li.loan_id = ia.loan_id JOIN fxd fx ON fx.d = ia.accrual_month_end
{cust_join('p', 'li.prim', 'ia.accrual_month_end')}""")

# M37 net fees: status charged and not waived; product/currency/branch from the source loan or account
BASES['fees'] = (["fxd", "loaninfo", "accinfo"], f"""
SELECT f.fee_date AS d, CASE WHEN f.source_type='loan' THEN 'L' ELSE 'A' END AS pk_k, f.source_id AS pk_id,
       f.amount/100.0 * {rate('f.currency_code','fx')} AS amt, f.fee_type,
       COALESCE(li.product_code, ai.product_code) AS product_code,
       COALESCE(li.product_family, ai.product_family) AS product_family,
       COALESCE(li.currency_code, ai.currency_code) AS currency_code,
       COALESCE(li.branch_id, ai.branch_id) AS branch_id,
       {cust_cols('p', 'f.fee_date')}
FROM fees f
LEFT JOIN loaninfo li ON f.source_type = 'loan' AND li.loan_id = f.source_id
LEFT JOIN accinfo ai ON f.source_type = 'deposit_account' AND ai.account_id = f.source_id
JOIN fxd fx ON fx.d = f.fee_date
{cust_join('p', 'COALESCE(li.prim, ai.prim)', 'f.fee_date')}
WHERE f.status = 'charged' AND NOT f.waived AND COALESCE(li.prim, ai.prim) IS NOT NULL""")

# M38: interest accruals + net fees, each on its own date
BASES['revenue'] = (["fxd", "loaninfo", "accinfo"], f"""
SELECT d, pk_k, pk_id, amt, part, product_code, product_family, currency_code, branch_id, region_code, segment, age_band FROM (
 SELECT ia.accrual_month_end AS d, 'L' AS pk_k, ia.loan_id AS pk_id, 'int' AS part,
        ia.amount/100.0 * {rate('li.currency_code','fx')} AS amt,
        li.product_code, li.product_family, li.currency_code, li.branch_id, {cust_cols('p', 'ia.accrual_month_end')}
 FROM interest_accruals ia JOIN loaninfo li ON li.loan_id = ia.loan_id JOIN fxd fx ON fx.d = ia.accrual_month_end
 {cust_join('p', 'li.prim', 'ia.accrual_month_end')}
 UNION ALL
 SELECT f.fee_date, CASE WHEN f.source_type='loan' THEN 'L' ELSE 'A' END, f.source_id, 'fee',
        f.amount/100.0 * {rate('f.currency_code','fx2')},
        COALESCE(li.product_code, ai.product_code), COALESCE(li.product_family, ai.product_family),
        COALESCE(li.currency_code, ai.currency_code), COALESCE(li.branch_id, ai.branch_id), {cust_cols('q', 'f.fee_date')}
 FROM fees f
 LEFT JOIN loaninfo li ON f.source_type = 'loan' AND li.loan_id = f.source_id
 LEFT JOIN accinfo ai ON f.source_type = 'deposit_account' AND ai.account_id = f.source_id
 JOIN fxd fx2 ON fx2.d = f.fee_date
 {cust_join('q', 'COALESCE(li.prim, ai.prim)', 'f.fee_date')}
 WHERE f.status = 'charged' AND NOT f.waived AND COALESCE(li.prim, ai.prim) IS NOT NULL) u""")

# M35 / M39 parts: net charge-offs, accruals, month-end balances
BASES['yield'] = (["fxd", "loaninfo"], f"""
SELECT e.d, 'L' AS pk_k, e.loan_id AS pk_id, e.kind,
       e.amount/100.0 * {rate('li.currency_code','fx')} AS amt,
       {LOANDIMS}, pa.province_code AS region_code
FROM (SELECT charge_off_date AS d, loan_id, amount, 'nco' AS kind FROM charge_offs
      UNION ALL SELECT recovery_date, loan_id, -amount, 'nco' FROM recoveries
      UNION ALL SELECT accrual_month_end, loan_id, amount, 'int' FROM interest_accruals
      UNION ALL SELECT snapshot_date, loan_id, balance, 'bal' FROM loan_balance_snapshots) e
JOIN loaninfo li ON li.loan_id = e.loan_id JOIN fxd fx ON fx.d = e.d
JOIN addresses pa ON pa.customer_id = li.prim AND pa.valid_to IS NULL""")

BASES['dep_snap'] = (["fxd", "accinfo"], f"""
SELECT s.snapshot_date AS d, 'A' AS pk_k, s.account_id AS pk_id, s.account_id,
       s.balance/100.0 * {rate('ai.currency_code','fx')} AS bal, (s.status = 'open' AND s.balance > 0) AS active,
       {ACCDIMS}, {cust_cols('p', 's.snapshot_date')}
FROM deposit_balance_snapshots s JOIN accinfo ai ON ai.account_id = s.account_id
JOIN fxd fx ON fx.d = s.snapshot_date {cust_join('p', 'ai.prim', 's.snapshot_date')}""")

BASES['dep_holders_active'] = (["accinfo"], f"""
SELECT s.snapshot_date AS d, 'C' AS pk_k, h.customer_id AS pk_id, h.customer_id,
       {ACCDIMS}, {cust_cols('p', 's.snapshot_date')}
FROM deposit_balance_snapshots s JOIN accinfo ai ON ai.account_id = s.account_id
JOIN account_holders h ON h.account_id = s.account_id {cust_join('p', 'h.customer_id', 's.snapshot_date')}
WHERE s.status = 'open' AND s.balance > 0""")

BASES['new_accounts'] = (["accinfo"], f"""
SELECT ai.opened_date AS d, 'A' AS pk_k, ai.account_id AS pk_id, ai.account_id,
       {ACCDIMS}, {cust_cols('p', 'ai.opened_date')}
FROM accinfo ai {cust_join('p', 'ai.prim', 'ai.opened_date')} WHERE ai.opened_date >= DATE '2023-11-01'""")

BASES['dep_txn'] = (["fxd", "accinfo"], f"""
SELECT t.txn_date AS d, 'A' AS pk_k, t.account_id AS pk_id, t.direction,
       t.amount/100.0 * {rate('ai.currency_code','fx')} AS amt,
       {ACCDIMS}, {cust_cols('p', 't.txn_date')}
FROM deposit_transactions t JOIN accinfo ai ON ai.account_id = t.account_id JOIN fxd fx ON fx.d = t.txn_date
{cust_join('p', 'ai.prim', 't.txn_date')} WHERE t.status = 'posted'""")

# M48 parts: loans and deposits, each by its own primary customer
BASES['ltd'] = (["fxd", "loaninfo", "accinfo"], f"""
SELECT s.snapshot_date AS d, 'L' AS pk_k, s.loan_id AS pk_id, 'loan' AS kind,
       s.balance/100.0 * {rate('li.currency_code','fx')} AS bal, li.currency_code, {cust_cols('p', 's.snapshot_date')}
FROM loan_balance_snapshots s JOIN loaninfo li ON li.loan_id = s.loan_id JOIN fxd fx ON fx.d = s.snapshot_date
{cust_join('p', 'li.prim', 's.snapshot_date')}
UNION ALL
SELECT s.snapshot_date, 'A', s.account_id, 'dep',
       s.balance/100.0 * {rate('ai.currency_code','fx')}, ai.currency_code, {cust_cols('q', 's.snapshot_date')}
FROM deposit_balance_snapshots s JOIN accinfo ai ON ai.account_id = s.account_id JOIN fxd fx ON fx.d = s.snapshot_date
{cust_join('q', 'ai.prim', 's.snapshot_date')}""")

# M49/M51/M52: (snapshot, customer any role, product) for active loans and active accounts
BASES['active_pairs'] = (["loaninfo", "accinfo"], f"""
SELECT x.d, 'C' AS pk_k, x.customer_id AS pk_id, x.customer_id, x.product_code, pr.product_family,
       {cust_cols('p', 'x.d')}
FROM (SELECT s.snapshot_date AS d, b.customer_id, li.product_code
      FROM loan_balance_snapshots s JOIN loaninfo li ON li.loan_id = s.loan_id
      JOIN loan_borrowers b ON b.loan_id = s.loan_id WHERE s.balance > 0
      UNION
      SELECT s.snapshot_date, h.customer_id, ai.product_code
      FROM deposit_balance_snapshots s JOIN accinfo ai ON ai.account_id = s.account_id
      JOIN account_holders h ON h.account_id = s.account_id WHERE s.status = 'open' AND s.balance > 0) x
JOIN products pr ON pr.product_code = x.product_code
{cust_join('p', 'x.customer_id', 'x.d')}""")

BASES['households'] = (["loaninfo"], f"""
SELECT s.snapshot_date AS d, 'C' AS pk_k, b.customer_id AS pk_id, hm.household_id
FROM loan_balance_snapshots s JOIN loaninfo li ON li.loan_id = s.loan_id
JOIN loan_borrowers b ON b.loan_id = s.loan_id
JOIN household_members hm ON hm.customer_id = b.customer_id AND hm.valid_from <= s.snapshot_date
     AND (hm.valid_to IS NULL OR hm.valid_to > s.snapshot_date)
WHERE s.balance > 0""")

BASES['new_customers'] = ([], f"""
SELECT pc.created_at AS d, 'C' AS pk_k, pc.customer_id AS pk_id, {cust_cols('p', 'pc.created_at')}
FROM customers c0 {cust_join('p', 'c0.customer_id', 'c0.created_at')}
WHERE {notest('p')} AND c0.created_at >= DATE '2023-11-01'""")

# R24: call date is the date part of call_ts (Toronto local, stored without zone)
BASES['calls'] = ([], f"""
SELECT sc.call_ts::date AS d, 'C' AS pk_k, sc.customer_id AS pk_id, sc.reason_code,
       sc.handled_by_branch_id AS branch_id, {cust_cols('p', 'sc.call_ts::date')}
FROM support_calls sc {cust_join('p', 'sc.customer_id', 'sc.call_ts::date')} WHERE {notest('p')}""")

# M55 parts: calls (call date) and active customers (month-end), each classified on its own date
BASES['calls_per_active'] = (["loaninfo", "accinfo"], f"""
SELECT sc.call_ts::date AS d, 'C' AS pk_k, sc.customer_id AS pk_id, 'call' AS kind, NULL::int AS customer_id,
       {cust_cols('p', 'sc.call_ts::date')}
FROM support_calls sc {cust_join('p', 'sc.customer_id', 'sc.call_ts::date')} WHERE {notest('p')}
UNION ALL
SELECT x.d, 'C', x.customer_id, 'act', x.customer_id, {cust_cols('q', 'x.d')}
FROM (SELECT s.snapshot_date AS d, b.customer_id FROM loan_balance_snapshots s JOIN loaninfo li ON li.loan_id = s.loan_id
      JOIN loan_borrowers b ON b.loan_id = s.loan_id WHERE s.balance > 0
      UNION
      SELECT s.snapshot_date, h.customer_id FROM deposit_balance_snapshots s JOIN accinfo ai ON ai.account_id = s.account_id
      JOIN account_holders h ON h.account_id = s.account_id WHERE s.status = 'open' AND s.balance > 0) x
{cust_join('q', 'x.customer_id', 'x.d')}""")

BASES['complaints_open'] = ([], f"""
SELECT co.opened_date AS d, 'C' AS pk_k, co.customer_id AS pk_id, co.category, {cust_cols('p', 'co.opened_date')}
FROM complaints co {cust_join('p', 'co.customer_id', 'co.opened_date')} WHERE {notest('p')}""")

BASES['complaints_res'] = ([], f"""
SELECT co.resolved_date AS d, 'C' AS pk_k, co.customer_id AS pk_id, co.category,
       (co.resolved_date - co.opened_date) <= 15 AS within15, {cust_cols('p', 'co.resolved_date')}
FROM complaints co {cust_join('p', 'co.customer_id', 'co.resolved_date')}
WHERE {notest('p')} AND co.resolved_date IS NOT NULL""")

BASES['contacts'] = ([], f"""
SELECT cc.contact_date AS d, 'C' AS pk_k, cc.customer_id AS pk_id, cc.responded,
       {consent_ok('cc.customer_id', 'cc.contact_date')} AS consent,
       cc.campaign_id, cp.channel AS campaign_channel, {cust_cols('p', 'cc.contact_date')}
FROM campaign_contacts cc JOIN campaigns cp ON cp.campaign_id = cc.campaign_id
{cust_join('p', 'cc.customer_id', 'cc.contact_date')} WHERE {notest('p')}""")

CTE_DEFS = {"fxd": FXD, "loaninfo": LOANINFO, "accinfo": ACCINFO}

def with_base(base):
    deps, body = BASES[base]
    ctes = [CTE_DEFS[d] for d in deps] + [PARTIES, f"base AS ({body})"]
    return "WITH " + ",\n".join(ctes) + "\n"
