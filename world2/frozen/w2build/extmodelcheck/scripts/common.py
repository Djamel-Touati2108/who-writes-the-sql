"""Shared helpers for the independent extended-metric check.
SQL here is written from business_manual.md and manual_addendum_extended.md only."""
import json, time, urllib.request, urllib.parse, decimal
import psycopg2

CUBE = "http://localhost:4001/cubejs-api/v1/load"
PG = dict(host="127.0.0.1", port=5433, user="w2_reader", dbname="world2")

def cube_load(q, timeout=180):
    url = CUBE + "?query=" + urllib.parse.quote(json.dumps(q))
    t0 = time.time()
    while True:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            d = json.loads(r.read())
        if d.get("error") == "Continue wait":
            if time.time() - t0 > timeout:
                raise RuntimeError("cube timeout")
            time.sleep(1); continue
        if "error" in d:
            raise RuntimeError("cube error: " + str(d["error"]))
        return d["data"]

_conn = None
def sql_rows(sql):
    global _conn
    if _conn is None:
        _conn = psycopg2.connect(**PG); _conn.set_session(readonly=True, autocommit=True)
    with _conn.cursor() as c:
        c.execute("SET statement_timeout='300s'")
        c.execute(sql)
        cols = [d[0] for d in c.description]
        return [dict(zip(cols, r)) for r in c.fetchall()]

# ---------- SQL building blocks (from the manual) ----------
TEST = "SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca'"   # R3

BASE_CTES = f"""
tc AS ({TEST}),
fx AS (  -- R2: USD rate on the date, else latest earlier rate; CAD at 1
  SELECT g::date AS d,
         (SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code='USD' AND r.rate_date<=g::date
           ORDER BY r.rate_date DESC LIMIT 1) AS usd
  FROM generate_series(DATE '2023-10-03', DATE '2026-12-31', INTERVAL '1 day') g),
cu AS (  -- non-test customers with region = current address (R8)
  SELECT c.customer_id, c.birth_date, a.province_code AS region
  FROM customers c JOIN addresses a ON a.customer_id=c.customer_id AND a.valid_to IS NULL
  WHERE c.customer_id NOT IN (SELECT customer_id FROM tc)),
ln AS (  -- non-test loans, primary customer, branch = officer's branch on orig_date (R10)
  SELECT l.loan_id, l.product_code, p.product_family, l.currency_code, l.principal, l.orig_date,
         l.officer_id, l.application_id, obh.branch_id AS branch, lb.customer_id AS pcust
  FROM loans l JOIN products p ON p.product_code=l.product_code
  JOIN loan_borrowers lb ON lb.loan_id=l.loan_id AND lb.role='primary'
  LEFT JOIN officer_branch_history obh ON obh.officer_id=l.officer_id AND obh.valid_from<=l.orig_date
       AND (obh.valid_to IS NULL OR obh.valid_to>l.orig_date)
  WHERE NOT EXISTS (SELECT 1 FROM loan_borrowers b2 WHERE b2.loan_id=l.loan_id AND b2.customer_id IN (SELECT customer_id FROM tc))),
ac AS (  -- non-test deposit accounts, primary holder, account branch (R10)
  SELECT d.account_id, d.product_code, p.product_family, d.currency_code, d.opened_date,
         d.branch_id AS branch, ah.customer_id AS pcust
  FROM deposit_accounts d JOIN products p ON p.product_code=d.product_code
  JOIN account_holders ah ON ah.account_id=d.account_id AND ah.role='primary'
  WHERE NOT EXISTS (SELECT 1 FROM account_holders h2 WHERE h2.account_id=d.account_id AND h2.customer_id IN (SELECT customer_id FROM tc)))
"""

def seg_join(alias, cust, d):
    # R22: valid_from <= d < valid_to; on a change date the new row applies
    return (f"LEFT JOIN customer_segment_history {alias} ON {alias}.customer_id={cust} "
            f"AND {alias}.valid_from<={d} AND ({alias}.valid_to IS NULL OR {alias}.valid_to>{d})")

def age_band(birth, d):
    # whole years; 29 Feb birthday falls on 1 Mar in other years
    y = (f"(EXTRACT(YEAR FROM {d})::int - EXTRACT(YEAR FROM {birth})::int "
         f"- CASE WHEN to_char({d},'MMDD') < to_char({birth},'MMDD') THEN 1 ELSE 0 END)")
    return (f"CASE WHEN {y}<30 THEN 'under 30' WHEN {y}<45 THEN '30 to 44' "
            f"WHEN {y}<60 THEN '45 to 59' ELSE '60 and over' END")

def conv(amount, cur, fxalias):
    return f"({amount}/100.0 * CASE WHEN {cur}='USD' THEN {fxalias}.usd ELSE 1 END)"
