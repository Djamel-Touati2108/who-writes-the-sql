"""Exam gold-SQL builder for the world2 Harbourline bank database.

Every covered question is built by a function of a Broken context B, so that the
same question can be recomputed with one rule broken (bite check for rule tags).
"""
import datetime as dt
import decimal
import json
import psycopg2

DSN = "host=127.0.0.1 port=5433 dbname=world2 user=w2_reader"
DATA_START = dt.date(2023, 11, 1)
DATA_END = dt.date(2026, 9, 30)
_conn = None


def conn():
    global _conn
    if _conn is None:
        _conn = psycopg2.connect(DSN)
        _conn.set_session(readonly=True, autocommit=True)
    return _conn


def _norm(v):
    if isinstance(v, decimal.Decimal):
        if v.as_tuple().exponent >= 0:
            return int(v)
        return round(float(v), 6)
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()
    if isinstance(v, float):
        return round(v, 6)
    return v


def run(sql):
    cur = conn().cursor()
    cur.execute("SET statement_timeout = '600s'")
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = [{c: _norm(v) for c, v in zip(cols, r)} for r in cur.fetchall()]
    cur.close()
    return rows


# ---------------------------------------------------------------- broken ctx
class B:
    def __init__(self, broken=()):
        self.broken = set(broken)

    def has(self, r):
        return r in self.broken

    # R22: half-open validity
    def hist(self, a, d):
        op = ">=" if self.has("R22") else ">"
        return f"{a}.valid_from <= {d} AND ({a}.valid_to IS NULL OR {a}.valid_to {op} {d})"

    # R2: conversion
    def conv(self, amt, ccy, fx="fx"):
        if self.has("R2"):
            return f"({amt}/100.0)"
        return f"({amt}/100.0 * CASE WHEN {ccy}='USD' THEN {fx}.usd ELSE 1 END)"

    # R9 segment on date (join) ; returns join sql and the column
    def seg_join(self, alias, cust, d):
        if self.has("R9"):
            return f"JOIN customer_segment_history {alias} ON {alias}.customer_id = {cust} AND {alias}.valid_to IS NULL"
        return f"JOIN customer_segment_history {alias} ON {alias}.customer_id = {cust} AND {self.hist(alias, d)}"

    def age_band(self, birth, d):
        if self.has("R9"):
            d = "DATE '2026-09-30'"
        a = (f"(extract(year from {d})::int - extract(year from {birth})::int - "
             f"CASE WHEN to_char({d},'MMDD') < to_char({birth},'MMDD') THEN 1 ELSE 0 END)")
        return (f"CASE WHEN {a} < 30 THEN 'under 30' WHEN {a} < 45 THEN '30 to 44' "
                f"WHEN {a} < 60 THEN '45 to 59' ELSE '60 and over' END")

    def consent_ok(self, cust, d):
        return (f"EXISTS (SELECT 1 FROM marketing_consents mc WHERE mc.customer_id = {cust} "
                f"AND mc.consent_given AND {self.hist('mc', d)})")

    def ctes(self, names):
        """Return the WITH-list text for the named helper CTEs (with deps)."""
        lib = {
            "tc": ([], "tc AS (SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca')"),
            "fxd": ([], "fxd AS (SELECT g.d::date AS d, (SELECT f.cad_per_unit FROM fx_rates f WHERE f.currency_code = 'USD' AND f.rate_date <= g.d ORDER BY f.rate_date DESC LIMIT 1) AS usd FROM generate_series(DATE '2023-10-03', DATE '2026-10-31', INTERVAL '1 day') AS g(d))"),
            "rl": (["tc"], "rl AS (SELECT * FROM loans WHERE loan_id NOT IN (SELECT lb.loan_id FROM loan_borrowers lb JOIN tc USING (customer_id)))"),
            "ra": (["tc"], "ra AS (SELECT * FROM deposit_accounts WHERE account_id NOT IN (SELECT ah.account_id FROM account_holders ah JOIN tc USING (customer_id)))"),
            "rc": (["tc"], "rc AS (SELECT customer_id, birth_date, created_at FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM tc))"),
            "lprim": ([], "lprim AS (SELECT loan_id, customer_id FROM loan_borrowers" + ("" if self.has("R11") else " WHERE role = 'primary'") + ")"),
            "aprim": ([], "aprim AS (SELECT account_id, customer_id FROM account_holders" + ("" if self.has("R11") else " WHERE role = 'primary'") + ")"),
            "reg": ([], ("reg AS (SELECT customer_id, province_at_onboarding AS region FROM customers)" if self.has("R8")
                         else "reg AS (SELECT customer_id, province_code AS region FROM addresses WHERE valid_to IS NULL)")),
            "lbr": ([], ("lbr AS (SELECT loan_id, booking_branch_id AS branch_id FROM loans)" if self.has("R10")
                         else f"lbr AS (SELECT l.loan_id, h.branch_id FROM loans l JOIN officer_branch_history h ON h.officer_id = l.officer_id AND {self.hist('h', 'l.orig_date')})")),
        }
        out, seen = [], set()

        def add(n):
            if n in seen:
                return
            for dpd in lib[n][0]:
                add(dpd)
            seen.add(n)
            out.append(lib[n][1])
        for n in names:
            add(n)
        return out


# ---------------------------------------------------------------- periods
class P:
    """A reporting period. kind: 'cal' (start/end) or 'fis' (fy, fq, fp)."""

    def __init__(self, start=None, end=None, fy=None, fq=None, fp=None, grain=None):
        self.fy, self.fq, self.fp, self.grain = fy, fq, fp, grain
        if fy is not None:
            s, e = fiscal_range(fy, fq, fp)
            self.start, self.end = s, e
        else:
            self.start, self.end = dt.date.fromisoformat(start), dt.date.fromisoformat(end)

    @property
    def fiscal(self):
        return self.fy is not None

    def covered(self):
        s, e = max(self.start, DATA_START), min(self.end, DATA_END)
        if s > e:
            return None
        return (s, e)

    def incomplete(self):
        c = self.covered()
        return c is not None and (c[0] != self.start or c[1] != self.end)

    def naive_fiscal_range(self):
        y = self.fy
        if self.fp:
            m = self.fp  # 1 = Nov
            month = (m + 9) % 12 + 1
            year = y - 1 if month >= 11 else y
            s = dt.date(year, month, 1)
            e = (dt.date(year + (month == 12), month % 12 + 1, 1) - dt.timedelta(days=1))
            return s, e
        if self.fq:
            sm = [(11, -1), (2, 0), (5, 0), (8, 0)][self.fq - 1]
            s = dt.date(y + sm[1], sm[0], 1)
            em = (sm[0] + 2 - 1) % 12 + 1
            ey = s.year + (1 if em < sm[0] else 0)
            e = dt.date(ey + (em == 12), em % 12 + 1, 1) - dt.timedelta(days=1)
            return s, e
        return dt.date(y - 1, 11, 1), dt.date(y, 10, 31)

    def filt(self, col, b):
        if self.fiscal and not b.has("R7"):
            cond = [f"fiscal_year = {self.fy}"]
            if self.fq:
                cond.append(f"fiscal_quarter = {self.fq}")
            if self.fp:
                cond.append(f"fiscal_period = {self.fp}")
            return f"{col} IN (SELECT calendar_date FROM fiscal_calendar WHERE {' AND '.join(cond)})"
        if self.fiscal:
            s, e = self.naive_fiscal_range()
        else:
            s, e = self.start, self.end
        return f"{col} BETWEEN DATE '{s}' AND DATE '{e}'"


def fiscal_range(fy, fq=None, fp=None):
    cond = f"fiscal_year={fy}" + (f" AND fiscal_quarter={fq}" if fq else "") + (f" AND fiscal_period={fp}" if fp else "")
    r = run(f"SELECT min(calendar_date) s, max(calendar_date) e FROM fiscal_calendar WHERE {cond}")[0]
    return dt.date.fromisoformat(r["s"]), dt.date.fromisoformat(r["e"])


def grain_expr(grain, col, b):
    if grain is None:
        return None
    if grain == "day":
        return f"{col}"
    if grain == "month":
        return f"to_char({col}, 'YYYY-MM')"
    if grain == "quarter":
        return f"to_char({col}, 'YYYY') || '-Q' || to_char({col}, 'Q')"
    if grain == "year":
        return f"extract(year from {col})::int"
    if grain in ("fy", "fq", "fp"):
        if b.has("R7"):
            fy = f"extract(year from {col} + INTERVAL '2 months')::int"
            fpn = f"((extract(month from {col})::int + 1) % 12 + 1)"
            if grain == "fy":
                return fy
            if grain == "fp":
                return f"{fy} || '-P' || lpad({fpn}::text, 2, '0')"
            return f"{fy} || '-Q' || ((({fpn}) - 1) / 3 + 1)"
        sub = lambda c: f"(SELECT {c} FROM fiscal_calendar fcx WHERE fcx.calendar_date = {col})"
        if grain == "fy":
            return sub("fiscal_year")
        if grain == "fp":
            return f"{sub('fiscal_year')} || '-P' || lpad({sub('fiscal_period')}::text, 2, '0')"
        return f"{sub('fiscal_year')} || '-Q' || {sub('fiscal_quarter')}"
    raise ValueError(grain)


GRAIN_NAME = {"day": "day", "month": "month", "quarter": "quarter", "year": "year",
              "fy": "fiscal_year", "fq": "fiscal_quarter", "fp": "fiscal_period"}


def sql_list(vals):
    return ", ".join(f"'{v}'" if isinstance(v, str) else str(v) for v in vals)


# ---------------------------------------------------------------- comparison
def is_money(col):
    return col.endswith("_cad")


def _close(col, a, b):
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, int) and isinstance(b, int) and not is_money(col):
            return a == b
        tol = max(abs(a) * 1e-4, 1.0 if is_money(col) else 0.01)
        if col.endswith("_pct") or col.endswith("_rate"):
            tol = 0.01
        return abs(a - b) <= tol
    return str(a) == str(b)


def displayed(rows, keys, apply_r15=True):
    shown, left = [], 0
    for r in rows:
        nyj = str(r.get("status", "")) == "not yet judged"
        if apply_r15 and "customers_behind" in r and (r["customers_behind"] or 0) < 10 and not nyj:
            left += 1
        else:
            shown.append(r)
    return shown, left


def same_answer(gold, other, keys, other_r15=True, covered_changed=False):
    g, gl = displayed(gold, keys)
    o, ol = displayed(other, keys, apply_r15=other_r15)
    if gl != ol or covered_changed:
        return False
    vcols = [c for c in (gold[0].keys() if gold else []) if c not in keys and c not in ("customers_behind", "status")]
    gi = {tuple(str(r.get(k)) for k in keys): r for r in g}
    oi = {tuple(str(r.get(k)) for k in keys): r for r in o}

    def allzero(r):
        return all((r.get(c) in (0, 0.0)) for c in vcols)
    for k in set(gi) | set(oi):
        a, b = gi.get(k), oi.get(k)
        if a is None or b is None:
            r = a or b
            if allzero(r):
                continue
            return False
        for c in vcols:
            if not _close(c, a.get(c), b.get(c)):
                return False
    return True
