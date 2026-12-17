"""One SQL rewrite per change (changes.json ids). Each takes (sql, qid, part) and returns the
rewritten SQL. A rewrite that finds nothing to change raises, so a change listed for a question
can never be silently skipped."""
import re


class NoMatch(Exception):
    pass


def sub(sql, old, new, count=None):
    n = sql.count(old)
    if n == 0 or (count is not None and n != count):
        raise NoMatch(f"expected {count or '>=1'} x {old[:80]!r}, found {n}")
    return sql.replace(old, new)


def rsub(sql, pat, repl, flags=0, count=None):
    new, n = re.subn(pat, repl, sql, flags=flags)
    if n == 0 or (count is not None and n != count):
        raise NoMatch(f"pattern {pat[:80]!r}: {n} matches")
    return new


# ---------------------------------------------------------------- rule changes

def C1(sql, qid, part):
    """R3: test customers also @qa.harbourline.ca, case-insensitive."""
    return sub(sql, "email LIKE '%@test.harbourline.ca'",
               "(lower(email) LIKE '%@test.harbourline.ca' OR lower(email) LIKE '%@qa.harbourline.ca')")


FXM = ("fxm AS (SELECT date_trunc('month', rate_date)::date AS m, AVG(cad_per_unit) AS usd "
       "FROM fx_rates WHERE currency_code = 'USD' GROUP BY 1),\n")


def C2(sql, qid, part):
    """R2: accruals, fees, charge-offs and recoveries convert at the plain mean of the month's USD rates."""
    n_total = 0
    for col in ("co.charge_off_date", "rv.recovery_date", "ia.accrual_month_end", "f.fee_date"):
        old = f"JOIN fxd fx ON fx.d = {col}"
        n_total += sql.count(old)
        sql = sql.replace(old, f"JOIN fxm fx ON fx.m = date_trunc('month', {col})::date")
    if n_total == 0:
        raise NoMatch("no accrual/fee/charge-off/recovery conversion found")
    return rsub(sql, r"^WITH ", "WITH " + FXM, count=1)


def C5(sql, qid, part):
    """R13: actual/365 annualization and day-weighted average balance."""
    sql = sub(sql, "SELECT count(*) AS n_month_ends FROM (SELECT DISTINCT snapshot_date AS sd FROM loan_balance_snapshots) d",
              "SELECT count(*) AS n_month_ends, SUM(EXTRACT(day FROM sd)) AS n_days FROM (SELECT DISTINCT snapshot_date AS sd FROM loan_balance_snapshots) d", 1)
    sql = sub(sql, "'bal' AS kind, (s.balance/100.0 * CASE WHEN l.currency_code='USD' THEN fx.usd ELSE 1 END) AS v",
              "'bal' AS kind, (s.balance/100.0 * CASE WHEN l.currency_code='USD' THEN fx.usd ELSE 1 END) * EXTRACT(day FROM s.snapshot_date) AS v", 1)
    sql = sub(sql, "* 12.0 / max(n.n_month_ends))", "* 365.0 / max(n.n_days))", 1)
    sql = sub(sql, "FILTER (WHERE kind = 'bal') / max(n.n_month_ends), 0)", "FILTER (WHERE kind = 'bal') / max(n.n_days), 0)", 1)
    return sql


def C6(sql, qid, part):
    """R19: consent checked only for email and phone contacts."""
    consent = "EXISTS (SELECT 1 FROM marketing_consents mc WHERE"
    if f"AND NOT {consent}" in sql:   # M60 breaches
        return sub(sql, f"AND NOT {consent}", f"AND cm.channel IN ('email', 'phone') AND NOT {consent}", 1)
    sql = sub(sql, f"AND {consent}", f"AND (cm.channel IN ('mail', 'in_branch') OR {consent}", 1)
    # close the added parenthesis at the end of that consent line
    return rsub(sql, r"(AND \(cm\.channel IN \('mail', 'in_branch'\) OR EXISTS \(SELECT 1 FROM marketing_consents mc[^\n]*\))\n",
                r"\1)\n", count=1)


def C7(sql, qid, part):
    """R14: installments due after 2026-07-31 are not yet judged."""
    return sub(sql, "(i.due_date <= DATE '2026-08-31') AS judged", "(i.due_date <= DATE '2026-07-31') AS judged", 1)


# region date per JOIN reg rgN, in order of appearance
C8_DATES = {
    "Q002": ["ap.decision_date"], "Q078": ["ap.decision_date"], "Q135": ["ap.decision_date"],
    "Q185": ["ap.decision_date"], "Q204": ["ap.decision_date"],
    "Q011": ["s.snapshot_date"], "Q022": ["s.snapshot_date"], "Q123": ["s.snapshot_date"],
    "Q071": ["s.snapshot_date"], "Q153": ["s.snapshot_date"], "Q184": ["s.snapshot_date"],
    "Q203": ["s.snapshot_date"], "Q212": ["s.snapshot_date"],
    "Q174": ["s.snapshot_date", "s.snapshot_date"],
    "Q019": ["s.snapshot_date", "co.charge_off_date", "rv.recovery_date"],
    "Q023": ["lp.paid_date"], "Q026": ["lp.paid_date"], "Q034": ["lp.paid_date"], "Q225": ["lp.paid_date"],
    "Q059": ["l.orig_date"],
    "Q191": ["h.snapshot_date"], "Q205": ["h.snapshot_date"],
}


def C8(sql, qid, part):
    """R8: region is the address valid on the metric's date."""
    sql = sub(sql, "reg AS (SELECT customer_id, province_code AS region FROM addresses WHERE valid_to IS NULL),",
              "reg AS (SELECT customer_id, province_code AS region, valid_from, valid_to FROM addresses),", 1)
    dates = list(C8_DATES[qid])
    joins = re.findall(r"JOIN reg (rg\d+) ON \1\.customer_id = (\S+)\n", sql)
    if len(joins) != len(dates):
        raise NoMatch(f"{qid}: {len(joins)} reg joins, {len(dates)} dates")
    for (alias, cust), d in zip(joins, dates):
        old = f"JOIN reg {alias} ON {alias}.customer_id = {cust}\n"
        new = (f"JOIN reg {alias} ON {alias}.customer_id = {cust} AND {alias}.valid_from <= {d} "
               f"AND ({alias}.valid_to IS NULL OR {alias}.valid_to > {d})\n")
        sql = sub(sql, old, new, 1)
    return sql


def C9(sql, qid, part):
    """R10: a loan's branch is its booking branch."""
    return sub(sql,
               "lbr AS (SELECT l.loan_id, h.branch_id FROM loans l JOIN officer_branch_history h ON h.officer_id = l.officer_id AND h.valid_from <= l.orig_date AND (h.valid_to IS NULL OR h.valid_to > l.orig_date))",
               "lbr AS (SELECT l.loan_id, l.booking_branch_id AS branch_id FROM loans l)", 1)


# ---------------------------------------------------------------- metric edits

def E5(sql, qid, part):
    """M45 (and M47) leave out interest credits."""
    if qid == "Q077":  # M47 net flow
        return sub(sql, "  WHERE t.status = 'posted'\n",
                   "  WHERE t.status = 'posted'\n    AND NOT (t.direction = 'credit' AND t.description IS NOT DISTINCT FROM 'Interest')\n", 1)
    if (qid, part) in (("Q069", "main"), ("Q181", "full_answer")):
        # interest credits are no longer inflows: inflows are the other credits; interest share of inflows is 0
        sql = sub(sql, "    AND t.direction = 'credit'\n",
                  "    AND t.direction = 'credit'\n    AND t.description IS DISTINCT FROM 'Interest'\n", 1)
        sql = sub(sql, "SELECT agg.*, COALESCE(cb.customers_behind, 0) AS customers_behind\nFROM agg LEFT JOIN cb USING (credit_type)\nORDER BY credit_type",
                  "SELECT * FROM (\nSELECT agg.*, COALESCE(cb.customers_behind, 0) AS customers_behind\nFROM agg LEFT JOIN cb USING (credit_type)\n"
                  "UNION ALL SELECT 'interest paid', 0.00, 0\n) z\nORDER BY credit_type", 1)
        return sql
    return sub(sql, "    AND t.direction = 'credit'\n",
               "    AND t.direction = 'credit'\n    AND t.description IS DISTINCT FROM 'Interest'\n", 1)


def E7(sql, qid, part):
    """M10: only rate_reduction and term_extension count."""
    if (qid, part) == ("Q035", "full_answer"):
        return sub(sql, "    AND s.balance > 0\n",
                   "    AND s.balance > 0\n    AND EXISTS (SELECT 1 FROM loan_modifications m2 WHERE m2.loan_id = l.loan_id AND m2.mod_date <= DATE '2026-06-30' AND m2.mod_type IN ('rate_reduction', 'term_extension'))\n", 1)
    return sub(sql, "mo.mod_date <= s.snapshot_date) AS modded",
               "mo.mod_date <= s.snapshot_date AND mo.mod_type IN ('rate_reduction', 'term_extension')) AS modded", 1)


SAME_DAY_WD = "NOT (ap.decision = 'withdrawn' AND ap.decision_date = ap.received_date)"


def E9(sql, qid, part):
    """M19: same-day withdrawals are duplicate submissions."""
    if qid == "Q106":
        return sub(sql, "WHERE ap.received_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' GROUP BY",
                   f"WHERE ap.received_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' AND {SAME_DAY_WD} GROUP BY", 1)
    if (qid, part) == ("Q223", "full_answer"):
        return sub(sql, "AND a.received_date IS NOT NULL AND",
                   "AND a.received_date IS NOT NULL AND NOT (a.decision = 'withdrawn' AND a.decision_date = a.received_date) AND", 1)
    return rsub(sql, r"(\n  WHERE ap\.received_date [^\n]*)", r"\1\n    AND " + SAME_DAY_WD, count=1)


def E10(sql, qid, part):
    """M24: same-day withdrawals are duplicate submissions."""
    return sub(sql, "  WHERE ap.decision = 'withdrawn'\n", f"  WHERE ap.decision = 'withdrawn'\n    AND {SAME_DAY_WD}\n", 1)


def E12(sql, qid, part):
    """M26: loan originated within 60 days of the decision."""
    return sub(sql, "lx.application_id = ap.application_id AND lx.orig_date <= DATE '2026-09-30') AS pulled",
               "lx.application_id = ap.application_id AND lx.orig_date <= ap.decision_date + 60) AS pulled", 1)


NON_ACCRUAL = ("    AND NOT EXISTS (SELECT 1 FROM loan_balance_snapshots nas WHERE nas.loan_id = ia.loan_id "
               "AND nas.snapshot_date = ia.accrual_month_end AND nas.days_past_due >= 90)")


def E14(sql, qid, part):
    """M36 (M38, M39): leave out accruals of non-accrual loans (90+ dpd on that month-end snapshot)."""
    return rsub(sql, r"(FROM interest_accruals ia[^\n]*\n(?:  JOIN[^\n]*\n)*  WHERE ia\.accrual_month_end [^\n]*)",
                lambda m: m.group(1) + "\n" + NON_ACCRUAL, count=1)


def E16(sql, qid, part):
    """M51: two or more distinct product families."""
    return sub(sql, "pcu AS (SELECT snapshot_date, customer_id, count(DISTINCT product_code) AS n_products FROM act GROUP BY snapshot_date, customer_id)",
               "pcu AS (SELECT snapshot_date, customer_id, count(DISTINCT pr.product_family) AS n_products FROM act JOIN products pr USING (product_code) GROUP BY snapshot_date, customer_id)", 1)


def E18(sql, qid, part):
    """M30: on time = posted on or before due_date + 10 days."""
    return sub(sql, "lp.paid_date <= lp.due_date + 5) AS on_time", "lp.paid_date <= lp.due_date + 10) AS on_time", 1)


def E20(sql, qid, part):
    """M37 (M38): leave out prepayment_penalty fees."""
    return sub(sql, "    AND NOT f.waived\n", "    AND NOT f.waived\n    AND f.fee_type <> 'prepayment_penalty'\n")


def E22(sql, qid, part):
    """M25: business days (Mon-Fri dates after received_date up to and including decision_date)."""
    return sub(sql, "(ap.decision_date - ap.received_date) AS days",
               "(SELECT count(*) FROM generate_series(ap.received_date + 1, ap.decision_date, INTERVAL '1 day') AS bd(d) WHERE extract(isodow FROM bd.d) < 6) AS days", 1)


def E24(sql, qid, part):
    """M44: leave out accounts closed within 30 days of opening."""
    if (qid, part) == ("Q021", "full_answer"):
        return sub(sql, "FROM aa WHERE aa.opened_date >= DATE '2023-11-01' AND",
                   "FROM aa WHERE aa.opened_date >= DATE '2023-11-01' AND NOT (aa.closed_date IS NOT NULL AND aa.closed_date - aa.opened_date <= 30) AND", 1)
    return sub(sql, "    AND a.opened_date >= DATE '2023-11-01'\n",
               "    AND a.opened_date >= DATE '2023-11-01'\n    AND NOT (a.closed_date IS NOT NULL AND a.closed_date - a.opened_date <= 30)\n", 1)


def E26(sql, qid, part):
    """M53: borrowers in no household count as one-person households."""
    old = ("hm AS (SELECT DISTINCT s.snapshot_date, m.household_id, x.customer_id FROM loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id "
           "JOIN loan_borrowers x ON x.loan_id = l.loan_id JOIN household_members m ON m.customer_id = x.customer_id AND m.valid_from <= s.snapshot_date "
           "AND (m.valid_to IS NULL OR m.valid_to > s.snapshot_date) WHERE s.snapshot_date IN ('2025-12-31') AND s.balance > 0),")
    new = ("ab AS (SELECT DISTINCT s.snapshot_date, x.customer_id FROM loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id "
           "JOIN loan_borrowers x ON x.loan_id = l.loan_id WHERE s.snapshot_date IN ('2025-12-31') AND s.balance > 0),\n"
           "hm AS (SELECT ab.snapshot_date, COALESCE('H' || m.household_id::text, 'C' || ab.customer_id::text) AS household_id, ab.customer_id FROM ab "
           "LEFT JOIN household_members m ON m.customer_id = ab.customer_id AND m.valid_from <= ab.snapshot_date AND (m.valid_to IS NULL OR m.valid_to > ab.snapshot_date)),")
    return sub(sql, old, new, 1)


def E28(sql, qid, part):
    """M17: primary borrowers only, first loan held as primary."""
    sql = sub(sql, "fl AS (SELECT x.customer_id, min(l.orig_date) AS first_date FROM rl l JOIN loan_borrowers x ON x.loan_id = l.loan_id GROUP BY x.customer_id)",
              "fl AS (SELECT x.customer_id, min(l.orig_date) AS first_date FROM rl l JOIN loan_borrowers x ON x.loan_id = l.loan_id AND x.role = 'primary' GROUP BY x.customer_id)", 1)
    return sub(sql, "FROM fl JOIN loan_borrowers x ON x.customer_id = fl.customer_id JOIN rl l",
               "FROM fl JOIN loan_borrowers x ON x.customer_id = fl.customer_id AND x.role = 'primary' JOIN rl l", 1)


E30_PREV = {"Q053": ({"'2026-03-31'": "'2026-02-28'"}),
            "Q102": ({"'2025-04-30', '2025-05-31', '2025-06-30'": "'2025-03-31', '2025-04-30', '2025-05-31'"})}


def E30(sql, qid, part):
    """M55: denominator is M49 at the previous month-end."""
    for old, new in E30_PREV[qid].items():
        sql = sub(sql, f"WHERE s.snapshot_date IN ({old})", f"WHERE s.snapshot_date IN ({new})", 2)
    return sub(sql, "to_char(h.snapshot_date, 'YYYY-MM') AS month", "to_char(h.snapshot_date + 1, 'YYYY-MM') AS month", 1)


SQL_CHANGES = {k: v for k, v in globals().items() if re.fullmatch(r"[CE]\d+", k) and callable(v)}
# apply order (rule changes first, then metric edits); order does not matter for these rewrites
ORDER = ["C1", "C2", "C5", "C6", "C7", "C8", "C9", "E5", "E7", "E9", "E10", "E12", "E14", "E16", "E18",
         "E20", "E22", "E24", "E26", "E28", "E30"]


def apply(sql, changes, qid, part):
    for c in ORDER:
        if c in changes:
            sql = SQL_CHANGES[c](sql, qid, part)
    return sql
