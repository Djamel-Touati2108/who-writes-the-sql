"""Spot checks for the extended metrics (E001-E140): Cube results vs independently written SQL (psql, read-only).

Same method as spot_checks.py (and its SQL helpers, which were written separately from the model SQL): FX by a per-row
lookup of the latest USD rate on or before the date, test customers by right(email, 20), segment / region / primary
customer / branch / age band by correlated subqueries. Trailing windows and year-over-year periods are written as
explicit date ranges here (not by the model's row expansion or date shift); medians by explicit middle-value averaging.
Output: tests/ext_spot_checks_result.json
"""
import json
import os
import re
from urllib.request import urlopen

from ext_cube_query import load, psql
from spot_checks import (NOT_TEST_ACCT, NOT_TEST_LOAN, TEST, ageband, aprimary, branch, close, keyval, norm,
                         primary, rate, region, seg)

HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(urlopen("http://localhost:4001/cubejs-api/v1/meta"))
EM = {}
for _c in META["cubes"]:
    for _m in _c["measures"]:
        short = _m["name"].split(".")[1]
        if re.match(r"^e\d{3}_", short):
            EM[short[:4].upper()] = _m["name"]


def M(eid):
    return EM[eid]


def C(eid):
    return EM[eid].split(".")[0]


def R(eid):
    return f"{C(eid)}.r15_{eid.lower()}_customers"


def td(cube, dim, a, b=None, gran=None):
    t = {"dimension": f"{cube}.{dim}", "dateRange": [a, b or a]}
    if gran:
        t["granularity"] = gran
    return [t]


NTL = NOT_TEST_LOAN.format(l="l")
NTA = NOT_TEST_ACCT.format(a="a")


def lcad(amount, d, cur="l.currency_code"):
    return f"({amount} / 100.0 * {rate(d, cur)})"


CHECKS = []


def check(cid, title, eids, cube_q, sql, key_dims, nmeas):
    CHECKS.append(dict(id=cid, title=title, eids=eids, cube=cube_q, sql=sql, key_dims=key_dims, n=nmeas))


# ---------------------------------------------------------------- loan product versions
c = C("E001")
check("X01", "E001, E005, E009, E013 (MTG) and R15 helper r15_e005 by region, snapshot 2026-03-31", ["E001", "E005", "E009", "E013"],
      {"measures": [M("E001"), M("E005"), M("E009"), M("E013"), R("E005")], "dimensions": [f"{c}.region_code"],
       "timeDimensions": td(c, "snapshot_date", "2026-03-31")},
      f"""WITH x AS (SELECT s.loan_id, s.balance, s.days_past_due, {region(primary('l.loan_id'))} AS r, {lcad('s.balance', 's.snapshot_date')} AS bc
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
  WHERE s.snapshot_date = DATE '2026-03-31' AND l.product_code = 'MTG' AND {NTL})
SELECT r, SUM(bc), COUNT(*) FILTER (WHERE balance > 0),
  100.0 * COUNT(*) FILTER (WHERE balance > 0 AND days_past_due >= 90) / NULLIF(COUNT(*) FILTER (WHERE balance > 0), 0),
  COALESCE(SUM(bc) FILTER (WHERE balance > 0 AND days_past_due >= 90), 0),
  (SELECT COUNT(DISTINCT b.customer_id) FROM loan_borrowers b WHERE b.loan_id IN (SELECT x2.loan_id FROM x x2 WHERE x2.r = x.r AND x2.balance > 0))
FROM x GROUP BY 1""", [f"{c}.region_code"], 5)

c = C("E004")
check("X02", "E004, E008, E012, E016 (SBL) by branch (officer's branch on orig_date, R10), snapshot 2024-12-31", ["E004", "E008", "E012", "E016"],
      {"measures": [M("E004"), M("E008"), M("E012"), M("E016")], "dimensions": [f"{c}.branch_id"],
       "timeDimensions": td(c, "snapshot_date", "2024-12-31")},
      f"""SELECT {branch('l')},
  SUM({lcad('s.balance', 's.snapshot_date')}), COUNT(*) FILTER (WHERE s.balance > 0),
  100.0 * COUNT(*) FILTER (WHERE s.balance > 0 AND s.days_past_due >= 90) / NULLIF(COUNT(*) FILTER (WHERE s.balance > 0), 0),
  COALESCE(SUM({lcad('s.balance', 's.snapshot_date')}) FILTER (WHERE s.balance > 0 AND s.days_past_due >= 90), 0)
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
WHERE s.snapshot_date = DATE '2024-12-31' AND l.product_code = 'SBL' AND {NTL}
GROUP BY 1""", [f"{c}.branch_id"], 4)

c = C("E018")
check("X03", "E018, E022 (AUTO) by application channel, calendar 2025-Q3", ["E018", "E022"],
      {"measures": [M("E018"), M("E022")], "dimensions": [f"{c}.application_channel"],
       "timeDimensions": td(c, "orig_date", "2025-07-01", "2025-09-30")},
      f"""SELECT a.channel, COUNT(*), SUM({lcad('l.principal', 'l.orig_date')})
FROM loans l LEFT JOIN loan_applications a ON a.application_id = l.application_id
WHERE l.orig_date BETWEEN DATE '2025-07-01' AND DATE '2025-09-30' AND l.product_code = 'AUTO' AND {NTL}
GROUP BY 1""", [f"{c}.application_channel"], 2)

c = C("E019")
check("X04", "E019, E023 (PERS) by fiscal quarter, fiscal year 2025", ["E019", "E023"],
      {"measures": [M("E019"), M("E023")], "dimensions": [f"{c}.fiscal_year", f"{c}.fiscal_quarter"],
       "filters": [{"member": f"{c}.fiscal_year", "operator": "equals", "values": ["2025"]}]},
      f"""SELECT fc.fiscal_year, fc.fiscal_quarter, COUNT(*), SUM({lcad('l.principal', 'l.orig_date')})
FROM loans l JOIN fiscal_calendar fc ON fc.calendar_date = l.orig_date
WHERE fc.fiscal_year = 2025 AND l.orig_date >= DATE '2023-11-01' AND l.product_code = 'PERS' AND {NTL}
GROUP BY 1, 2""", [f"{c}.fiscal_year", f"{c}.fiscal_quarter"], 2)

c = C("E026")
check("X05", "E026 (AUTO collections) by segment of the primary customer on paid_date, February 2024", ["E026"],
      {"measures": [M("E026")], "dimensions": [f"{c}.segment"], "timeDimensions": td(c, "paid_date", "2024-02-01", "2024-02-29")},
      f"""SELECT {seg(primary('l.loan_id'), 'p.paid_date')}, SUM({lcad('p.amount', 'p.paid_date')})
FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
WHERE p.status = 'posted' AND p.paid_date BETWEEN DATE '2024-02-01' AND DATE '2024-02-29' AND l.product_code = 'AUTO' AND {NTL}
GROUP BY 1""", [f"{c}.segment"], 1)

c = C("E031")
check("X06", "E031 (PERS gross charge-offs) and r15_e031 by region, calendar 2025 (R25: only regions with PERS charge-offs are rows)", ["E031"],
      {"measures": [M("E031"), R("E031")], "dimensions": [f"{c}.region_code"], "timeDimensions": td(c, "event_date", "2025-01-01", "2025-12-31")},
      "", [f"{c}.region_code"], 2)
# the R15 count needs the borrowers of the charged-off loans without doubling the sums, so the SQL is set here
CHECKS[-1]["sql"] = f"""WITH co AS (
  SELECT co.charge_off_id, co.loan_id, {region(primary('l.loan_id'))} AS r, {lcad('co.amount', 'co.charge_off_date')} AS amt
  FROM charge_offs co JOIN loans l ON l.loan_id = co.loan_id
  WHERE co.charge_off_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND l.product_code = 'PERS' AND {NTL})
SELECT r, SUM(amt), (SELECT COUNT(DISTINCT b.customer_id) FROM loan_borrowers b WHERE b.loan_id IN (SELECT loan_id FROM co co2 WHERE co2.r = co.r))
FROM co GROUP BY r"""

c = C("E034")
check("X07", "E034 (AUTO interest income) by age band of the primary customer, March 2026", ["E034"],
      {"measures": [M("E034")], "dimensions": [f"{c}.age_band"], "timeDimensions": td(c, "accrual_month_end", "2026-03-01", "2026-03-31")},
      f"""SELECT {ageband(primary('l.loan_id'), 'ia.accrual_month_end')}, SUM({lcad('ia.amount', 'ia.accrual_month_end')})
FROM interest_accruals ia JOIN loans l ON l.loan_id = ia.loan_id
WHERE ia.accrual_month_end = DATE '2026-03-31' AND l.product_code = 'AUTO' AND {NTL}
GROUP BY 1""", [f"{c}.age_band"], 1)

# ---------------------------------------------------------------- currency versions
check("X08", "E037 (CAD loans) and E038 (USD loans) outstanding balance by product, snapshot 2025-12-31", ["E037", "E038"],
      [{"measures": [M("E037")], "dimensions": [f"{C('E037')}.product_code"], "timeDimensions": td(C("E037"), "snapshot_date", "2025-12-31")},
       {"measures": [M("E038")], "dimensions": [f"{C('E038')}.product_code"], "timeDimensions": td(C("E038"), "snapshot_date", "2025-12-31")}],
      f"""SELECT l.product_code,
  SUM({lcad('s.balance', 's.snapshot_date')}) FILTER (WHERE l.currency_code = 'CAD'),
  SUM({lcad('s.balance', 's.snapshot_date')}) FILTER (WHERE l.currency_code = 'USD')
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
WHERE s.snapshot_date = DATE '2025-12-31' AND {NTL} GROUP BY 1""",
      [[f"{C('E037')}.product_code"], [f"{C('E038')}.product_code"]], 2)

c = C("E040")
check("X09", "E040 (USD new loan volume, principal at the orig_date rate) by product, calendar 2024", ["E040"],
      {"measures": [M("E040")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "orig_date", "2024-01-01", "2024-12-31")},
      f"""SELECT l.product_code, SUM({lcad('l.principal', 'l.orig_date')})
FROM loans l WHERE l.currency_code = 'USD' AND l.orig_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31' AND {NTL}
GROUP BY 1""", [f"{c}.product_code"], 1)

c = C("E042")
check("X10", "E042 (USD collections, rate on paid_date) by month, 2026-Q1", ["E042"],
      {"measures": [M("E042")], "timeDimensions": td(c, "paid_date", "2026-01-01", "2026-03-31", "month")},
      f"""SELECT to_char(date_trunc('month', p.paid_date), 'YYYY-MM-DD'), SUM({lcad('p.amount', 'p.paid_date')})
FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
WHERE p.status = 'posted' AND l.currency_code = 'USD' AND p.paid_date BETWEEN DATE '2026-01-01' AND DATE '2026-03-31' AND {NTL}
GROUP BY 1""", [f"{c}.paid_date.month"], 1)

c = C("E044")
check("X11", "E044 (USD deposit balance) by product, snapshot 2026-09-30 (no rate that day: R2 falls back to 2026-09-29)", ["E044"],
      {"measures": [M("E044")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "snapshot_date", "2026-09-30")},
      f"""SELECT a.product_code, SUM({lcad('s.balance', 's.snapshot_date', 'a.currency_code')})
FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
WHERE s.snapshot_date = DATE '2026-09-30' AND a.currency_code = 'USD' AND {NTA} GROUP BY 1""", [f"{c}.product_code"], 1)

check("X12", "E046 (USD inflows) and E048 (USD outflows) by product, May 2025", ["E046", "E048"],
      [{"measures": [M("E046")], "dimensions": [f"{C('E046')}.product_code"], "timeDimensions": td(C("E046"), "txn_date", "2025-05-01", "2025-05-31")},
       {"measures": [M("E048")], "dimensions": [f"{C('E048')}.product_code"], "timeDimensions": td(C("E048"), "txn_date", "2025-05-01", "2025-05-31")}],
      f"""SELECT a.product_code,
  SUM({lcad('t.amount', 't.txn_date', 'a.currency_code')}) FILTER (WHERE t.direction = 'credit'),
  SUM({lcad('t.amount', 't.txn_date', 'a.currency_code')}) FILTER (WHERE t.direction = 'debit')
FROM deposit_transactions t JOIN deposit_accounts a ON a.account_id = t.account_id
WHERE t.status = 'posted' AND a.currency_code = 'USD' AND t.txn_date BETWEEN DATE '2025-05-01' AND DATE '2025-05-31' AND {NTA}
GROUP BY 1""", [[f"{C('E046')}.product_code"], [f"{C('E048')}.product_code"]], 2)

# ---------------------------------------------------------------- trailing windows (explicit windows)
c = C("E049")
check("X13", "E049, E051 trailing 3-month new loans and volume by product, as of 2025-03-31 (window 2025-01-01 to 2025-03-31)", ["E049", "E051"],
      {"measures": [M("E049"), M("E051")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "as_of_date", "2025-03-31")},
      f"""SELECT l.product_code, COUNT(*), SUM({lcad('l.principal', 'l.orig_date')})
FROM loans l WHERE l.orig_date BETWEEN DATE '2025-01-01' AND DATE '2025-03-31' AND {NTL} GROUP BY 1""",
      [f"{c}.product_code"], 2)

c = C("E050")
check("X14", "E050, E052 trailing 12-month new loans and volume, one row per as-of month-end 2024-04-30 to 2024-06-30, with covered_from and window_complete (incomplete windows, R4)", ["E050", "E052"],
      {"measures": [M("E050"), M("E052")], "dimensions": [f"{c}.covered_from", f"{c}.window_complete"],
       "timeDimensions": td(c, "as_of_date", "2024-04-01", "2024-06-30", "month")},
      " UNION ALL ".join(
          f"""SELECT '{asof[:8]}01', '2023-11-01', 'false', COUNT(*), SUM({lcad('l.principal', 'l.orig_date')})
FROM loans l WHERE l.orig_date BETWEEN GREATEST(DATE '{ws}', DATE '2023-11-01') AND DATE '{asof}' AND {NTL}"""
          for asof, ws in [("2024-04-30", "2023-05-01"), ("2024-05-31", "2023-06-01"), ("2024-06-30", "2023-07-01")]),
      [f"{c}.as_of_date.month", f"{c}.covered_from", f"{c}.window_complete"], 2)

c = C("E054")
check("X15", "E054 trailing 12-month collections by currency, as of 2025-09-30 (window 2024-10-01 to 2025-09-30)", ["E054"],
      {"measures": [M("E054")], "dimensions": [f"{c}.currency_code"], "timeDimensions": td(c, "as_of_date", "2025-09-30")},
      f"""SELECT l.currency_code, SUM({lcad('p.amount', 'p.paid_date')})
FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
WHERE p.status = 'posted' AND p.paid_date BETWEEN DATE '2024-10-01' AND DATE '2025-09-30' AND {NTL} GROUP BY 1""",
      [f"{c}.currency_code"], 1)

check("X16", "E056 trailing 12-month gross charge-offs and E058 net charge-offs by product, as of 2026-09-30 (window 2025-10-01 to 2026-09-30)", ["E056", "E058"],
      [{"measures": [M("E056")], "dimensions": [f"{C('E056')}.product_code"], "timeDimensions": td(C("E056"), "as_of_date", "2026-09-30")},
       {"measures": [M("E058")], "dimensions": [f"{C('E058')}.product_code"], "timeDimensions": td(C("E058"), "as_of_date", "2026-09-30")}],
      f"""WITH co AS (SELECT l.product_code, SUM({lcad('x.amount', 'x.charge_off_date')}) AS amt
  FROM charge_offs x JOIN loans l ON l.loan_id = x.loan_id
  WHERE x.charge_off_date BETWEEN DATE '2025-10-01' AND DATE '2026-09-30' AND {NTL} GROUP BY 1),
rc AS (SELECT l.product_code, SUM({lcad('x.amount', 'x.recovery_date')}) AS amt
  FROM recoveries x JOIN loans l ON l.loan_id = x.loan_id
  WHERE x.recovery_date BETWEEN DATE '2025-10-01' AND DATE '2026-09-30' AND {NTL} GROUP BY 1)
SELECT COALESCE(co.product_code, rc.product_code), co.amt, COALESCE(co.amt, 0) - COALESCE(rc.amt, 0)
FROM co FULL JOIN rc ON rc.product_code = co.product_code""",
      [[f"{C('E056')}.product_code"], [f"{C('E058')}.product_code"]], 2)

check("X17", "E059 (3-month) and E060 (12-month) trailing interest income by segment (each accrual's own month-end), as of 2025-12-31", ["E059", "E060"],
      [{"measures": [M("E059")], "dimensions": [f"{C('E059')}.segment"], "timeDimensions": td(C("E059"), "as_of_date", "2025-12-31")},
       {"measures": [M("E060")], "dimensions": [f"{C('E060')}.segment"], "timeDimensions": td(C("E060"), "as_of_date", "2025-12-31")}],
      f"""SELECT {seg(primary('l.loan_id'), 'ia.accrual_month_end')},
  SUM({lcad('ia.amount', 'ia.accrual_month_end')}) FILTER (WHERE ia.accrual_month_end >= DATE '2025-10-01'),
  SUM({lcad('ia.amount', 'ia.accrual_month_end')})
FROM interest_accruals ia JOIN loans l ON l.loan_id = ia.loan_id
WHERE ia.accrual_month_end BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND {NTL} GROUP BY 1""",
      [[f"{C('E059')}.segment"], [f"{C('E060')}.segment"]], 2)

FEE_SRC = """CASE WHEN f.source_type = 'loan' THEN (SELECT product_code FROM loans WHERE loan_id = f.source_id)
            ELSE (SELECT product_code FROM deposit_accounts WHERE account_id = f.source_id) END"""
FEE_NT = f"""CASE WHEN f.source_type = 'loan' THEN NOT EXISTS (SELECT 1 FROM loan_borrowers b JOIN customers c USING (customer_id) WHERE b.loan_id = f.source_id AND {TEST})
            ELSE NOT EXISTS (SELECT 1 FROM account_holders h JOIN customers c USING (customer_id) WHERE h.account_id = f.source_id AND {TEST}) END"""
check("X18", "E062 trailing 12-month net fee income and E064 trailing 12-month gross revenue by product family, as of 2025-06-30 (window 2024-07-01 to 2025-06-30)", ["E062", "E064"],
      [{"measures": [M("E062")], "dimensions": [f"{C('E062')}.product_family"], "timeDimensions": td(C("E062"), "as_of_date", "2025-06-30")},
       {"measures": [M("E064")], "dimensions": [f"{C('E064')}.product_family"], "timeDimensions": td(C("E064"), "as_of_date", "2025-06-30")}],
      f"""WITH fe AS (
  SELECT (SELECT product_family FROM products WHERE product_code = {FEE_SRC}) AS fam,
         {lcad('f.amount', 'f.fee_date', 'f.currency_code')} AS amt
  FROM fees f WHERE f.status = 'charged' AND NOT f.waived AND f.fee_date BETWEEN DATE '2024-07-01' AND DATE '2025-06-30' AND {FEE_NT}),
ii AS (
  SELECT (SELECT product_family FROM products WHERE product_code = l.product_code) AS fam,
         {lcad('ia.amount', 'ia.accrual_month_end')} AS amt
  FROM interest_accruals ia JOIN loans l ON l.loan_id = ia.loan_id
  WHERE ia.accrual_month_end BETWEEN DATE '2024-07-01' AND DATE '2025-06-30' AND {NTL}),
a AS (SELECT fam, SUM(amt) AS f FROM fe GROUP BY 1), b AS (SELECT fam, SUM(amt) AS i FROM ii GROUP BY 1)
SELECT COALESCE(a.fam, b.fam), a.f, COALESCE(a.f, 0) + COALESCE(b.i, 0) FROM a FULL JOIN b ON b.fam = a.fam""",
      [[f"{C('E062')}.product_family"], [f"{C('E064')}.product_family"]], 2)

check("X19", "E065 trailing 3-month support calls and E067 trailing 3-month complaints opened by region, as of 2026-02-28 (window 2025-12-01 to 2026-02-28)", ["E065", "E067"],
      [{"measures": [M("E065")], "dimensions": [f"{C('E065')}.region_code"], "timeDimensions": td(C("E065"), "as_of_date", "2026-02-28")},
       {"measures": [M("E067")], "dimensions": [f"{C('E067')}.region_code"], "timeDimensions": td(C("E067"), "as_of_date", "2026-02-28")}],
      f"""WITH k AS (SELECT {region('sc.customer_id')} AS r, COUNT(*) AS n FROM support_calls sc JOIN customers c ON c.customer_id = sc.customer_id
  WHERE sc.call_ts::date BETWEEN DATE '2025-12-01' AND DATE '2026-02-28' AND NOT {TEST} GROUP BY 1),
q AS (SELECT {region('cp.customer_id')} AS r, COUNT(*) AS n FROM complaints cp JOIN customers c ON c.customer_id = cp.customer_id
  WHERE cp.opened_date BETWEEN DATE '2025-12-01' AND DATE '2026-02-28' AND NOT {TEST} GROUP BY 1)
SELECT COALESCE(k.r, q.r), k.n, q.n FROM k FULL JOIN q ON q.r = k.r""",
      [[f"{C('E065')}.region_code"], [f"{C('E067')}.region_code"]], 2)

# ---------------------------------------------------------------- deposit product versions
c = C("E070")
check("X20", "E070 (SAV balance) and E073 (active SAV accounts) by account branch, snapshot 2025-03-31", ["E070", "E073"],
      {"measures": [M("E070"), M("E073")], "dimensions": [f"{c}.branch_id"], "timeDimensions": td(c, "snapshot_date", "2025-03-31")},
      f"""SELECT a.branch_id, SUM({lcad('s.balance', 's.snapshot_date', 'a.currency_code')}),
  COUNT(*) FILTER (WHERE s.status = 'open' AND s.balance > 0)
FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
WHERE s.snapshot_date = DATE '2025-03-31' AND a.product_code = 'SAV' AND {NTA} GROUP BY 1""", [f"{c}.branch_id"], 2)

check("X21", "E075 (CHQ) and E077 (GIC) new deposit accounts by fiscal year (opened_date from 2023-11-01, R4)", ["E075", "E077"],
      [{"measures": [M("E075")], "dimensions": [f"{C('E075')}.fiscal_year"]},
       {"measures": [M("E077")], "dimensions": [f"{C('E077')}.fiscal_year"]}],
      f"""SELECT fc.fiscal_year, NULLIF(COUNT(*) FILTER (WHERE a.product_code = 'CHQ'), 0), NULLIF(COUNT(*) FILTER (WHERE a.product_code = 'GIC'), 0)
FROM deposit_accounts a JOIN fiscal_calendar fc ON fc.calendar_date = a.opened_date
WHERE a.opened_date BETWEEN DATE '2023-11-01' AND DATE '2026-09-30' AND {NTA} GROUP BY 1""",
      [[f"{C('E075')}.fiscal_year"], [f"{C('E077')}.fiscal_year"]], 2)

check("X22", "E079 (SAV inflows) and E082 (SAV outflows) by age band of the primary holder on txn_date, August 2025", ["E079", "E082"],
      [{"measures": [M("E079")], "dimensions": [f"{C('E079')}.age_band"], "timeDimensions": td(C("E079"), "txn_date", "2025-08-01", "2025-08-31")},
       {"measures": [M("E082")], "dimensions": [f"{C('E082')}.age_band"], "timeDimensions": td(C("E082"), "txn_date", "2025-08-01", "2025-08-31")}],
      f"""SELECT {ageband(aprimary('a.account_id'), 't.txn_date')},
  SUM({lcad('t.amount', 't.txn_date', 'a.currency_code')}) FILTER (WHERE t.direction = 'credit'),
  SUM({lcad('t.amount', 't.txn_date', 'a.currency_code')}) FILTER (WHERE t.direction = 'debit')
FROM deposit_transactions t JOIN deposit_accounts a ON a.account_id = t.account_id
WHERE t.status = 'posted' AND a.product_code = 'SAV' AND t.txn_date BETWEEN DATE '2025-08-01' AND DATE '2025-08-31' AND {NTA}
GROUP BY 1""", [[f"{C('E079')}.age_band"], [f"{C('E082')}.age_band"]], 2)

# ---------------------------------------------------------------- segment versions
check("X23", "E085 (premier) and E087 (small_business) outstanding loan balance by product (segment of the primary on the snapshot date), snapshot 2024-09-30", ["E085", "E087"],
      [{"measures": [M("E085")], "dimensions": [f"{C('E085')}.product_code"], "timeDimensions": td(C("E085"), "snapshot_date", "2024-09-30")},
       {"measures": [M("E087")], "dimensions": [f"{C('E087')}.product_code"], "timeDimensions": td(C("E087"), "snapshot_date", "2024-09-30")}],
      f"""SELECT l.product_code,
  SUM({lcad('s.balance', 's.snapshot_date')}) FILTER (WHERE {seg(primary('l.loan_id'), 's.snapshot_date')} = 'premier'),
  SUM({lcad('s.balance', 's.snapshot_date')}) FILTER (WHERE {seg(primary('l.loan_id'), 's.snapshot_date')} = 'small_business')
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
WHERE s.snapshot_date = DATE '2024-09-30' AND {NTL} GROUP BY 1""",
      [[f"{C('E085')}.product_code"], [f"{C('E087')}.product_code"]], 2)

c = C("E090")
check("X24", "E090, E094 (private: primary's segment on orig_date) new loans and volume by application channel, calendar 2025", ["E090", "E094"],
      {"measures": [M("E090"), M("E094")], "dimensions": [f"{c}.application_channel"], "timeDimensions": td(c, "orig_date", "2025-01-01", "2025-12-31")},
      f"""SELECT a.channel, COUNT(*), SUM({lcad('l.principal', 'l.orig_date')})
FROM loans l LEFT JOIN loan_applications a ON a.application_id = l.application_id
WHERE l.orig_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND {seg(primary('l.loan_id'), 'l.orig_date')} = 'private' AND {NTL}
GROUP BY 1""", [f"{c}.application_channel"], 2)

check("X25", "E096 (retail) and E099 (small_business) approval rate (applicant's segment on decision_date) by channel, calendar 2025", ["E096", "E099"],
      [{"measures": [M("E096")], "dimensions": [f"{C('E096')}.channel"], "timeDimensions": td(C("E096"), "decision_date", "2025-01-01", "2025-12-31")},
       {"measures": [M("E099")], "dimensions": [f"{C('E099')}.channel"], "timeDimensions": td(C("E099"), "decision_date", "2025-01-01", "2025-12-31")}],
      f"""WITH x AS (SELECT ap.channel, ap.decision, {seg('ap.customer_id', 'ap.decision_date')} AS sg
  FROM loan_applications ap JOIN customers c ON c.customer_id = ap.customer_id
  WHERE ap.decision_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND NOT {TEST})
SELECT channel,
  100.0 * COUNT(*) FILTER (WHERE sg = 'retail' AND decision = 'approved') / NULLIF(COUNT(*) FILTER (WHERE sg = 'retail' AND decision IN ('approved', 'declined')), 0),
  100.0 * COUNT(*) FILTER (WHERE sg = 'small_business' AND decision = 'approved') / NULLIF(COUNT(*) FILTER (WHERE sg = 'small_business' AND decision IN ('approved', 'declined')), 0)
FROM x GROUP BY 1""", [[f"{C('E096')}.channel"], [f"{C('E099')}.channel"]], 2)

ACTIVE_HOLD = """SELECT b.customer_id, l.product_code FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
    JOIN loan_borrowers b ON b.loan_id = s.loan_id WHERE s.snapshot_date = DATE '{d}' AND s.balance > 0 AND {ntl}
  UNION SELECT h.customer_id, a.product_code FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
    JOIN account_holders h ON h.account_id = s.account_id WHERE s.snapshot_date = DATE '{d}' AND s.status = 'open' AND s.balance > 0 AND {nta}"""


def active_hold(d):
    return ACTIVE_HOLD.format(d=d, ntl=NTL, nta=NTA)


c = C("E102")
check("X26", "E102 (private active customers) and E106 (private multi-product customers) by region, snapshot 2026-06-30", ["E102", "E106"],
      {"measures": [M("E102"), M("E106")], "dimensions": [f"{c}.region_code"], "timeDimensions": td(c, "snapshot_date", "2026-06-30")},
      f"""WITH h AS ({active_hold('2026-06-30')}),
pc AS (SELECT customer_id, COUNT(DISTINCT product_code) AS np FROM h GROUP BY 1)
SELECT {region('pc.customer_id')}, COUNT(*), NULLIF(COUNT(*) FILTER (WHERE np >= 2), 0)
FROM pc WHERE {seg('pc.customer_id', "DATE '2026-06-30'")} = 'private' GROUP BY 1""", [f"{c}.region_code"], 2)

# ---------------------------------------------------------------- 60/120-day versions
c = C("E108")
check("X27", "E108 to E113 (60- and 120-day delinquency rate, balance, share) by product, snapshot 2025-09-30", [e for e in ("E108", "E109", "E110", "E111", "E112", "E113")],
      {"measures": [M(x) for x in ("E108", "E109", "E110", "E111", "E112", "E113")], "dimensions": [f"{c}.product_code"],
       "timeDimensions": td(c, "snapshot_date", "2025-09-30")},
      f"""WITH s AS (SELECT l.product_code, s.balance, s.days_past_due, {lcad('s.balance', 's.snapshot_date')} AS bc
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id WHERE s.snapshot_date = DATE '2025-09-30' AND {NTL})
SELECT product_code,
  100.0 * COUNT(*) FILTER (WHERE balance > 0 AND days_past_due >= 60) / COUNT(*) FILTER (WHERE balance > 0),
  100.0 * COUNT(*) FILTER (WHERE balance > 0 AND days_past_due >= 120) / COUNT(*) FILTER (WHERE balance > 0),
  COALESCE(SUM(bc) FILTER (WHERE balance > 0 AND days_past_due >= 60), 0),
  COALESCE(SUM(bc) FILTER (WHERE balance > 0 AND days_past_due >= 120), 0),
  100.0 * COALESCE(SUM(bc) FILTER (WHERE balance > 0 AND days_past_due >= 60), 0) / SUM(bc),
  100.0 * COALESCE(SUM(bc) FILTER (WHERE balance > 0 AND days_past_due >= 120), 0) / SUM(bc)
FROM s GROUP BY 1""", [f"{c}.product_code"], 6)

# ---------------------------------------------------------------- channel versions
check("X28", "E114 (received), E117 (approvals), E120 (approval rate), branch channel, by product, calendar 2024", ["E114", "E117", "E120"],
      [{"measures": [M("E114")], "dimensions": [f"{C('E114')}.product_code"], "timeDimensions": td(C("E114"), "received_date", "2024-01-01", "2024-12-31")},
       {"measures": [M("E117"), M("E120")], "dimensions": [f"{C('E117')}.product_code"], "timeDimensions": td(C("E117"), "decision_date", "2024-01-01", "2024-12-31")}],
      f"""WITH a AS (SELECT ap.* FROM loan_applications ap JOIN customers c ON c.customer_id = ap.customer_id WHERE ap.channel = 'branch' AND NOT {TEST}),
r AS (SELECT product_code, COUNT(*) AS n FROM a WHERE received_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31' GROUP BY 1),
d AS (SELECT product_code, COUNT(*) FILTER (WHERE decision = 'approved') AS ap,
        100.0 * COUNT(*) FILTER (WHERE decision = 'approved') / NULLIF(COUNT(*) FILTER (WHERE decision IN ('approved', 'declined')), 0) AS rate
      FROM a WHERE decision_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31' GROUP BY 1)
SELECT COALESCE(r.product_code, d.product_code), r.n, d.ap, d.rate FROM r FULL JOIN d ON d.product_code = r.product_code""",
      [[f"{C('E114')}.product_code"], [f"{C('E117')}.product_code"]], 3)

# ---------------------------------------------------------------- year-over-year (explicit periods)
c = C("E123")
check("X29", "E123 outstanding loan balance YoY by product, 2025-02-28 vs 2024-02-29, with r15_e123 (smaller of the two customer counts)", ["E123"],
      {"measures": [M("E123"), R("E123")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "report_date", "2025-02-28")},
      f"""WITH v AS (SELECT l.product_code, s.snapshot_date, SUM({lcad('s.balance', 's.snapshot_date')}) AS bal
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
  WHERE s.snapshot_date IN (DATE '2025-02-28', DATE '2024-02-29') AND {NTL} GROUP BY 1, 2),
k AS (SELECT l.product_code, s.snapshot_date, COUNT(DISTINCT b.customer_id) AS n
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN loan_borrowers b ON b.loan_id = s.loan_id
  WHERE s.snapshot_date IN (DATE '2025-02-28', DATE '2024-02-29') AND {NTL} GROUP BY 1, 2)
SELECT cur.product_code, 100.0 * (cur.bal - ear.bal) / NULLIF(ear.bal, 0),
  LEAST((SELECT n FROM k WHERE k.product_code = cur.product_code AND k.snapshot_date = DATE '2025-02-28'),
        (SELECT n FROM k WHERE k.product_code = cur.product_code AND k.snapshot_date = DATE '2024-02-29'))
FROM v cur JOIN v ear ON ear.product_code = cur.product_code AND ear.snapshot_date = DATE '2024-02-29'
WHERE cur.snapshot_date = DATE '2025-02-28'""", [f"{c}.product_code"], 2)

c = C("E124")
check("X30", "E124 new loan volume YoY by fiscal year: FY2025 vs FY2024 (FY2024 incomplete: from 2023-11-01) and FY2026 vs FY2025", ["E124"],
      {"measures": [M("E124")], "dimensions": [f"{c}.fiscal_year"],
       "filters": [{"member": f"{c}.fiscal_year", "operator": "equals", "values": ["2025", "2026"]}]},
      f"""WITH v AS (SELECT fc.fiscal_year AS fy, SUM({lcad('l.principal', 'l.orig_date')}) AS vol
  FROM loans l JOIN fiscal_calendar fc ON fc.calendar_date = l.orig_date
  WHERE l.orig_date BETWEEN DATE '2023-11-01' AND DATE '2026-09-30' AND {NTL} GROUP BY 1)
SELECT cur.fy, 100.0 * (cur.vol - ear.vol) / ear.vol FROM v cur JOIN v ear ON ear.fy = cur.fy - 1 WHERE cur.fy IN (2025, 2026)""",
      [f"{c}.fiscal_year"], 1)

c = C("E125")
check("X31", "E125 collections YoY by day (report_day), 2025-02-27 to 2025-03-01: 2025-02-28 compares with 2024-02-28 only", ["E125"],
      {"measures": [M("E125")], "timeDimensions": td(c, "report_day", "2025-02-27", "2025-03-01", "day")},
      f"""WITH v AS (SELECT p.paid_date AS d, SUM({lcad('p.amount', 'p.paid_date')}) AS amt
  FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
  WHERE p.status = 'posted' AND p.paid_date IN (DATE '2025-02-27', DATE '2025-02-28', DATE '2025-03-01', DATE '2024-02-27', DATE '2024-02-28', DATE '2024-03-01') AND {NTL}
  GROUP BY 1)
SELECT to_char(cur.d, 'YYYY-MM-DD'), 100.0 * (cur.amt - ear.amt) / ear.amt
FROM v cur JOIN v ear ON ear.d = (cur.d - INTERVAL '1 year')::date WHERE cur.d >= DATE '2025-01-01'""",
      [f"{c}.report_day.day"], 1)

check("X32", "E125 collections YoY by month, February 2025 vs February 2024 (the earlier month includes 2024-02-29)", ["E125"],
      {"measures": [M("E125")], "timeDimensions": td(c, "report_date", "2025-02-01", "2025-02-28", "month")},
      f"""WITH v AS (SELECT date_trunc('month', p.paid_date)::date AS m, SUM({lcad('p.amount', 'p.paid_date')}) AS amt
  FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
  WHERE p.status = 'posted' AND (p.paid_date BETWEEN DATE '2025-02-01' AND DATE '2025-02-28' OR p.paid_date BETWEEN DATE '2024-02-01' AND DATE '2024-02-29') AND {NTL}
  GROUP BY 1)
SELECT '2025-02-01', 100.0 * (cur.amt - ear.amt) / ear.amt FROM v cur, v ear WHERE cur.m = DATE '2025-02-01' AND ear.m = DATE '2024-02-01'""",
      [f"{c}.report_date.month"], 1)

c = C("E126")
check("X33", "E126 interest income YoY by product, calendar 2025-Q3 vs 2024-Q3", ["E126"],
      {"measures": [M("E126")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "report_date", "2025-07-01", "2025-09-30")},
      f"""WITH v AS (SELECT l.product_code, EXTRACT(YEAR FROM ia.accrual_month_end) AS y, SUM({lcad('ia.amount', 'ia.accrual_month_end')}) AS amt
  FROM interest_accruals ia JOIN loans l ON l.loan_id = ia.loan_id
  WHERE (ia.accrual_month_end BETWEEN DATE '2025-07-01' AND DATE '2025-09-30' OR ia.accrual_month_end BETWEEN DATE '2024-07-01' AND DATE '2024-09-30') AND {NTL}
  GROUP BY 1, 2)
SELECT cur.product_code, 100.0 * (cur.amt - ear.amt) / ear.amt FROM v cur JOIN v ear ON ear.product_code = cur.product_code AND ear.y = 2024 WHERE cur.y = 2025""",
      [f"{c}.product_code"], 1)

c = C("E127")
check("X34", "E127 deposit balance YoY by currency, 2025-11-30 vs 2024-11-30", ["E127"],
      {"measures": [M("E127")], "dimensions": [f"{c}.currency_code"], "timeDimensions": td(c, "report_date", "2025-11-30")},
      f"""WITH v AS (SELECT a.currency_code, s.snapshot_date, SUM({lcad('s.balance', 's.snapshot_date', 'a.currency_code')}) AS bal
  FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
  WHERE s.snapshot_date IN (DATE '2025-11-30', DATE '2024-11-30') AND {NTA} GROUP BY 1, 2)
SELECT cur.currency_code, 100.0 * (cur.bal - ear.bal) / ear.bal FROM v cur JOIN v ear ON ear.currency_code = cur.currency_code AND ear.snapshot_date = DATE '2024-11-30'
WHERE cur.snapshot_date = DATE '2025-11-30'""", [f"{c}.currency_code"], 1)

c = C("E128")
check("X35", "E128 active customers YoY by segment (each customer's own segment on each date), 2026-09-30 vs 2025-09-30", ["E128"],
      {"measures": [M("E128")], "dimensions": [f"{c}.segment"], "timeDimensions": td(c, "report_date", "2026-09-30")},
      f"""WITH cur AS (SELECT {seg('ah.customer_id', "DATE '2026-09-30'")} AS sg, COUNT(DISTINCT ah.customer_id) AS n FROM ({active_hold('2026-09-30')}) ah GROUP BY 1),
ear AS (SELECT {seg('ah.customer_id', "DATE '2025-09-30'")} AS sg, COUNT(DISTINCT ah.customer_id) AS n FROM ({active_hold('2025-09-30')}) ah GROUP BY 1)
SELECT cur.sg, 100.0 * (cur.n - ear.n) / ear.n FROM cur JOIN ear ON ear.sg = cur.sg""", [f"{c}.segment"], 1)

# ---------------------------------------------------------------- primary-only
c = C("E129")
check("X36", "E129 active primary borrowers by product (customer counts once under each product held as primary), snapshot 2025-06-30", ["E129"],
      {"measures": [M("E129")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "snapshot_date", "2025-06-30")},
      f"""SELECT l.product_code, COUNT(DISTINCT b.customer_id)
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN loan_borrowers b ON b.loan_id = s.loan_id AND b.role = 'primary'
WHERE s.snapshot_date = DATE '2025-06-30' AND s.balance > 0 AND {NTL} GROUP BY 1""", [f"{c}.product_code"], 1)

c = C("E130")
check("X37", "E130 primary depositors by currency, snapshot 2024-12-31", ["E130"],
      {"measures": [M("E130")], "dimensions": [f"{c}.currency_code"], "timeDimensions": td(c, "snapshot_date", "2024-12-31")},
      f"""SELECT a.currency_code, COUNT(DISTINCT h.customer_id)
FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id JOIN account_holders h ON h.account_id = s.account_id AND h.role = 'primary'
WHERE s.snapshot_date = DATE '2024-12-31' AND s.status = 'open' AND s.balance > 0 AND {NTA} GROUP BY 1""", [f"{c}.currency_code"], 1)

c = C("E131")
check("X38", "E131 active primary customers by region and in total, snapshot 2026-09-30", ["E131"],
      {"measures": [M("E131")], "dimensions": [f"{c}.region_code"], "timeDimensions": td(c, "snapshot_date", "2026-09-30")},
      f"""WITH p AS (
  SELECT b.customer_id FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN loan_borrowers b ON b.loan_id = s.loan_id AND b.role = 'primary'
  WHERE s.snapshot_date = DATE '2026-09-30' AND s.balance > 0 AND {NTL}
  UNION
  SELECT h.customer_id FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id JOIN account_holders h ON h.account_id = s.account_id AND h.role = 'primary'
  WHERE s.snapshot_date = DATE '2026-09-30' AND s.status = 'open' AND s.balance > 0 AND {NTA})
SELECT {region('p.customer_id')}, COUNT(DISTINCT p.customer_id) FROM p GROUP BY 1""", [f"{c}.region_code"], 1)

# ---------------------------------------------------------------- medians and ratios
c = C("E132")
check("X39", "E132 median new loan size by product (explicit middle-value median, R23), calendar 2025-Q2", ["E132"],
      {"measures": [M("E132")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "orig_date", "2025-04-01", "2025-06-30")},
      f"""WITH x AS (SELECT l.product_code AS g, {lcad('l.principal', 'l.orig_date')} AS v
  FROM loans l WHERE l.orig_date BETWEEN DATE '2025-04-01' AND DATE '2025-06-30' AND {NTL}),
r AS (SELECT g, v, ROW_NUMBER() OVER (PARTITION BY g ORDER BY v) AS rn, COUNT(*) OVER (PARTITION BY g) AS n FROM x)
SELECT g, AVG(v) FROM r WHERE rn IN ((n + 1) / 2, (n + 2) / 2) GROUP BY g""", [f"{c}.product_code"], 1)

c = C("E133")
check("X40", "E133 median deposit balance of active accounts by product (explicit middle-value median), snapshot 2025-12-31", ["E133"],
      {"measures": [M("E133")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "snapshot_date", "2025-12-31")},
      f"""WITH x AS (SELECT a.product_code AS g, {lcad('s.balance', 's.snapshot_date', 'a.currency_code')} AS v
  FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id
  WHERE s.snapshot_date = DATE '2025-12-31' AND s.status = 'open' AND s.balance > 0 AND {NTA}),
r AS (SELECT g, v, ROW_NUMBER() OVER (PARTITION BY g ORDER BY v) AS rn, COUNT(*) OVER (PARTITION BY g) AS n FROM x)
SELECT g, AVG(v) FROM r WHERE rn IN ((n + 1) / 2, (n + 2) / 2) GROUP BY g""", [f"{c}.product_code"], 1)

c = C("E134")
check("X41", "E134 applications per 1,000 active customers and r15_e134 (active customers) by segment, January 2026", ["E134"],
      {"measures": [M("E134"), R("E134")], "dimensions": [f"{c}.segment"], "timeDimensions": td(c, "period_date", "2026-01-01", "2026-01-31")},
      f"""WITH ap AS (SELECT {seg('ap.customer_id', 'ap.received_date')} AS sg, COUNT(*) AS n
  FROM loan_applications ap JOIN customers c ON c.customer_id = ap.customer_id
  WHERE ap.received_date BETWEEN DATE '2026-01-01' AND DATE '2026-01-31' AND NOT {TEST} GROUP BY 1),
ac AS (SELECT {seg('ah.customer_id', "DATE '2026-01-31'")} AS sg, COUNT(DISTINCT ah.customer_id) AS n FROM ({active_hold('2026-01-31')}) ah GROUP BY 1)
SELECT COALESCE(ac.sg, ap.sg), 1000.0 * COALESCE(ap.n, 0) / ac.n, COALESCE(ac.n, 0) FROM ac FULL JOIN ap ON ap.sg = ac.sg""",
      [f"{c}.segment"], 2)

c = C("E135")
check("X42", "E135 collections as a share of scheduled amount due by product, June 2025 (payments by paid_date, installments by due_date)", ["E135"],
      {"measures": [M("E135")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "event_date", "2025-06-01", "2025-06-30")},
      f"""WITH col AS (SELECT l.product_code AS g, SUM({lcad('p.amount', 'p.paid_date')}) AS amt
  FROM loan_payments p JOIN loans l ON l.loan_id = p.loan_id
  WHERE p.status = 'posted' AND p.paid_date BETWEEN DATE '2025-06-01' AND DATE '2025-06-30' AND {NTL} GROUP BY 1),
inst AS (SELECT p.loan_id, p.installment_no, p.due_date, p.scheduled_amount FROM loan_payments p
  WHERE p.payment_id = (SELECT MIN(p2.payment_id) FROM loan_payments p2 WHERE p2.loan_id = p.loan_id AND p2.installment_no = p.installment_no)),
sch AS (SELECT l.product_code AS g, SUM({lcad('i.scheduled_amount', 'i.due_date')}) AS amt
  FROM inst i JOIN loans l ON l.loan_id = i.loan_id WHERE i.due_date BETWEEN DATE '2025-06-01' AND DATE '2025-06-30' AND {NTL} GROUP BY 1)
SELECT COALESCE(sch.g, col.g), 100.0 * COALESCE(col.amt, 0) / sch.amt FROM sch FULL JOIN col ON col.g = sch.g""",
      [f"{c}.product_code"], 1)

c = C("E136")
check("X43", "E136 net fee income per active customer by age band (fees: primary of the fee's loan or account on fee_date; active customers: own age on the month-end), November 2024", ["E136"],
      {"measures": [M("E136")], "dimensions": [f"{c}.age_band"], "timeDimensions": td(c, "period_date", "2024-11-01", "2024-11-30")},
      f"""WITH fe AS (SELECT {ageband("CASE WHEN f.source_type = 'loan' THEN " + primary('f.source_id') + " ELSE " + aprimary('f.source_id') + " END", 'f.fee_date')} AS ab,
         SUM({lcad('f.amount', 'f.fee_date', 'f.currency_code')}) AS amt
  FROM fees f WHERE f.status = 'charged' AND NOT f.waived AND f.fee_date BETWEEN DATE '2024-11-01' AND DATE '2024-11-30' AND {FEE_NT} GROUP BY 1),
ac AS (SELECT {ageband('ah.customer_id', "DATE '2024-11-30'")} AS ab, COUNT(DISTINCT ah.customer_id) AS n FROM ({active_hold('2024-11-30')}) ah GROUP BY 1)
SELECT COALESCE(ac.ab, fe.ab), COALESCE(fe.amt, 0) / ac.n FROM ac FULL JOIN fe ON fe.ab = ac.ab""",
      [f"{c}.age_band"], 1)

c = C("E137")
check("X44", "E137 interest income per active loan by branch, April 2025", ["E137"],
      {"measures": [M("E137")], "dimensions": [f"{c}.branch_id"], "timeDimensions": td(c, "period_date", "2025-04-01", "2025-04-30")},
      f"""WITH ii AS (SELECT {branch('l')} AS br, SUM({lcad('ia.amount', 'ia.accrual_month_end')}) AS amt
  FROM interest_accruals ia JOIN loans l ON l.loan_id = ia.loan_id WHERE ia.accrual_month_end = DATE '2025-04-30' AND {NTL} GROUP BY 1),
al AS (SELECT {branch('l')} AS br, COUNT(*) AS n FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id
  WHERE s.snapshot_date = DATE '2025-04-30' AND s.balance > 0 AND {NTL} GROUP BY 1)
SELECT COALESCE(al.br, ii.br), COALESCE(ii.amt, 0) / al.n FROM al FULL JOIN ii ON ii.br = al.br""",
      [f"{c}.branch_id"], 1)

c = C("E138")
check("X45", "E138 deposit balance per depositor by product (M40 by account, M42 customers once per product), snapshot 2025-06-30", ["E138"],
      {"measures": [M("E138")], "dimensions": [f"{c}.product_code"], "timeDimensions": td(c, "snapshot_date", "2025-06-30")},
      f"""WITH b AS (SELECT a.product_code AS g, SUM({lcad('s.balance', 's.snapshot_date', 'a.currency_code')}) AS bal
  FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id WHERE s.snapshot_date = DATE '2025-06-30' AND {NTA} GROUP BY 1),
d AS (SELECT a.product_code AS g, COUNT(DISTINCT h.customer_id) AS n
  FROM deposit_balance_snapshots s JOIN deposit_accounts a ON a.account_id = s.account_id JOIN account_holders h ON h.account_id = s.account_id
  WHERE s.snapshot_date = DATE '2025-06-30' AND s.status = 'open' AND s.balance > 0 AND {NTA} GROUP BY 1)
SELECT COALESCE(d.g, b.g), COALESCE(b.bal, 0) / d.n FROM d FULL JOIN b ON b.g = d.g""", [f"{c}.product_code"], 1)

c = C("E139")
check("X46", "E139 active loans per active borrower by segment (loans by the primary's segment, borrowers by their own), snapshot 2025-06-30", ["E139"],
      {"measures": [M("E139")], "dimensions": [f"{c}.segment"], "timeDimensions": td(c, "snapshot_date", "2025-06-30")},
      f"""WITH lo AS (SELECT {seg(primary('l.loan_id'), 's.snapshot_date')} AS sg, COUNT(*) AS n
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id WHERE s.snapshot_date = DATE '2025-06-30' AND s.balance > 0 AND {NTL} GROUP BY 1),
bo AS (SELECT {seg('b.customer_id', 's.snapshot_date')} AS sg, COUNT(DISTINCT b.customer_id) AS n
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN loan_borrowers b ON b.loan_id = s.loan_id
  WHERE s.snapshot_date = DATE '2025-06-30' AND s.balance > 0 AND {NTL} GROUP BY 1)
SELECT COALESCE(bo.sg, lo.sg), 1.0 * COALESCE(lo.n, 0) / bo.n FROM bo FULL JOIN lo ON lo.sg = bo.sg""", [f"{c}.segment"], 1)

c = C("E140")
check("X47", "E140 complaints per 1,000 active customers by region, March 2025", ["E140"],
      {"measures": [M("E140")], "dimensions": [f"{c}.region_code"], "timeDimensions": td(c, "period_date", "2025-03-01", "2025-03-31")},
      f"""WITH cp AS (SELECT {region('cp.customer_id')} AS r, COUNT(*) AS n FROM complaints cp JOIN customers c ON c.customer_id = cp.customer_id
  WHERE cp.opened_date BETWEEN DATE '2025-03-01' AND DATE '2025-03-31' AND NOT {TEST} GROUP BY 1),
ac AS (SELECT {region('ah.customer_id')} AS r, COUNT(DISTINCT ah.customer_id) AS n FROM ({active_hold('2025-03-31')}) ah GROUP BY 1)
SELECT COALESCE(ac.r, cp.r), 1000.0 * COALESCE(cp.n, 0) / ac.n FROM ac FULL JOIN cp ON cp.r = ac.r""", [f"{c}.region_code"], 1)


COLL = """(SELECT DISTINCT lc.loan_id, lc.collateral_type FROM loan_collateral lc
  UNION ALL SELECT l0.loan_id, 'none' FROM loans l0 WHERE NOT EXISTS (SELECT 1 FROM loan_collateral lc2 WHERE lc2.loan_id = l0.loan_id))"""
c = C("E001")
check("X48", "E001, E005 (MTG) by collateral type (a loan under each type it holds; 'none' without collateral), snapshot 2025-06-30", ["E001", "E005"],
      {"measures": [M("E001"), M("E005")], "dimensions": ["loan_collateral_types.collateral_type"], "timeDimensions": td(c, "snapshot_date", "2025-06-30")},
      f"""SELECT ct.collateral_type, SUM({lcad('s.balance', 's.snapshot_date')}), COUNT(*) FILTER (WHERE s.balance > 0)
FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN {COLL} ct ON ct.loan_id = s.loan_id
WHERE s.snapshot_date = DATE '2025-06-30' AND l.product_code = 'MTG' AND {NTL} GROUP BY 1""",
      ["loan_collateral_types.collateral_type"], 2)

c = C("E123")
check("X49", "E123 outstanding loan balance YoY by collateral type, 2025-06-30 vs 2024-06-30 (join fan-out handled per part)", ["E123"],
      {"measures": [M("E123")], "dimensions": ["loan_collateral_types.collateral_type"], "timeDimensions": td(c, "report_date", "2025-06-30")},
      f"""WITH v AS (SELECT ct.collateral_type AS g, s.snapshot_date AS d, SUM({lcad('s.balance', 's.snapshot_date')}) AS bal
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN {COLL} ct ON ct.loan_id = s.loan_id
  WHERE s.snapshot_date IN (DATE '2025-06-30', DATE '2024-06-30') AND {NTL} GROUP BY 1, 2)
SELECT COALESCE(cur.g, ear.g), 100.0 * (cur.bal - ear.bal) / NULLIF(ear.bal, 0)
FROM (SELECT * FROM v WHERE d = DATE '2025-06-30') cur FULL JOIN (SELECT * FROM v WHERE d = DATE '2024-06-30') ear ON ear.g = cur.g""",
      ["loan_collateral_types.collateral_type"], 1)

# ---------------------------------------------------------------------------
def kv(v):
    s = keyval(v)
    if s in ("True", "False"):
        return s.lower()
    return s[:10] if re.match(r"^\d{4}-\d{2}-\d{2}T", s) else s


def main():
    out, allok = [], True
    only = set(os.environ.get("ONLY", "").split(",")) - {""}
    for ck in CHECKS:
        if only and ck["id"] not in only:
            continue
        queries = ck["cube"] if isinstance(ck["cube"], list) else [ck["cube"]]
        kds = ck["key_dims"] if (ck["key_dims"] and isinstance(ck["key_dims"][0], list)) else [ck["key_dims"]] * len(queries)
        cube_rows, mnames, err, secs = {}, [], None, 0
        for q, kd in zip(queries, kds):
            d = load(q)
            if d.get("error"):
                err = d["error"]
                break
            secs += d["_secs"]
            off = len(mnames)
            mnames += q["measures"]
            for r in d["data"]:
                k = tuple(kv(r.get(x)) for x in kd) or ("all",)
                row = cube_rows.setdefault(k, {})
                for j, m in enumerate(q["measures"]):
                    row[off + j] = norm(r.get(m))
        if err:
            out.append(dict(id=ck["id"], title=ck["title"], eids=ck["eids"], status="CUBE ERROR " + err[:300]))
            allok = False
            print(ck["id"], "CUBE ERROR", err[:500])
            continue
        cube_rows = {k: [v.get(i) for i in range(len(mnames))] for k, v in cube_rows.items()}
        sql_rows = {}
        nk = len(kds[0])
        try:
            sql_out = psql(ck["sql"])
        except Exception as ex:
            out.append(dict(id=ck["id"], title=ck["title"], eids=ck["eids"], status="SQL ERROR " + str(getattr(ex, "stderr", ex))[:300]))
            allok = False
            print(ck["id"], "SQL ERROR", str(getattr(ex, "stderr", ex))[:500])
            continue
        for r in sql_out:
            k = tuple(r[:nk]) if nk else ("all",)
            sql_rows[k] = [norm(x) for x in r[nk if nk else 0:]]
        keys = sorted(set(cube_rows) | set(sql_rows))
        mism = []
        for k in keys:
            cv, sv = cube_rows.get(k), sql_rows.get(k)
            if cv is None or sv is None or len(cv) != len(sv) or not all(close(a, b) for a, b in zip(cv, sv)):
                mism.append((k, cv, sv))
        status = "MATCH" if not mism else f"MISMATCH ({len(mism)} of {len(keys)} rows)"
        allok &= not mism
        out.append(dict(id=ck["id"], title=ck["title"], eids=ck["eids"], cube_query=ck["cube"], sql=ck["sql"],
                        measures=mnames, status=status,
                        rows=[(list(k), [str(x) for x in (cube_rows.get(k) or [])], [str(x) for x in (sql_rows.get(k) or [])]) for k in keys],
                        mismatches=[(list(k), str(c), str(s)) for k, c, s in mism]))
        print(ck["id"], status, ck["title"][:90], f"({secs:.1f}s)", flush=True)
        for k, cv, sv in mism[:6]:
            print("    ", k, "cube", cv, "sql", sv)
    name = "ext_spot_checks_result.json" if not only else "ext_spot_checks_partial.json"
    json.dump(out, open(os.path.join(HERE, name), "w"), indent=1, default=str)
    print("ALL MATCH" if allok else "SOME CHECKS FAILED")


if __name__ == "__main__":
    main()
