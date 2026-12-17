"""Shared SQL building blocks for the Harbourline query-log generator.

Every helper takes a Ctx (see gen_querylog.py) so that the recipe's style and
planted errors decide which fragment is written. Error ids follow
inputs/error_catalog.json.
"""
import calendar
import datetime as dt

TEST = "'%@test.harbourline.ca'"
DATA_START = dt.date(2023, 11, 1)
DATA_END = dt.date(2026, 9, 30)


def D(d):
    return f"DATE '{d.isoformat()}'"


def month_end(y, m):
    return dt.date(y, m, calendar.monthrange(y, m)[1])


def add_months(d, n):
    y, m = d.year, d.month + n
    while m > 12:
        y, m = y + 1, m - 12
    while m < 1:
        y, m = y - 1, m + 12
    return dt.date(y, m, 1)


def last_me(d):
    return d.replace(day=1) - dt.timedelta(days=1)


SNAPS = []
_d = dt.date(2023, 11, 1)
while _d <= DATA_END:
    SNAPS.append(month_end(_d.year, _d.month))
    _d = add_months(_d, 1)


# ---------------------------------------------------------------- currency

FX_CTE = """fx_daily AS (
  SELECT g.d::date AS rate_day,
         (SELECT r.cad_per_unit FROM fx_rates r
           WHERE r.currency_code = 'USD' AND r.rate_date <= g.d::date
           ORDER BY r.rate_date DESC LIMIT 1) AS usd_cad
  FROM generate_series(DATE '2023-11-01', DATE '2026-09-30', INTERVAL '1 day') AS g(d)
)"""

FX_CTE_NEXT = """fx_daily AS (
  SELECT g.d::date AS rate_day,
         (SELECT r.cad_per_unit FROM fx_rates r
           WHERE r.currency_code = 'USD' AND r.rate_date >= g.d::date
           ORDER BY r.rate_date LIMIT 1) AS usd_cad
  FROM generate_series(DATE '2023-11-01', DATE '2026-09-30', INTERVAL '1 day') AS g(d)
)"""


class Parts:
    """Pieces of one SELECT."""

    def __init__(self):
        self.ctes = []
        self.joins = []
        self.where = []

    def cte(self, text):
        if text not in self.ctes:
            self.ctes.append(text)

    def join(self, text):
        if text not in self.joins:
            self.joins.append(text)


def fx(c, P, amt, cur, d, tag="fx", alt_date=None, big=False):
    """Return an expression in CAD cents for amount `amt` in currency `cur` counted on `d`.

    big=True means the row count is large, so the per-row LATERAL style is avoided.
    """
    if c.e("E-44"):
        return amt
    if c.e("E-46"):
        d = alt_date if (alt_date and c.rng_fixed("e46alt", 0.5)) else "DATE '2026-09-29'"
    if c.e("E-47"):
        P.join(f"LEFT JOIN fx_rates {tag} ON {tag}.currency_code = {cur} AND {tag}.rate_date = {d}")
        return f"CASE WHEN {cur} = 'CAD' THEN {amt} ELSE {amt} * {tag}.cad_per_unit END"
    if c.e("E-48"):
        P.join(f"JOIN fx_rates {tag} ON {tag}.currency_code = {cur} AND {tag}.rate_date = {d}")
        return f"{amt} * {tag}.cad_per_unit"
    if c.e("E-49"):
        P.join(f"LEFT JOIN fx_rates {tag} ON {tag}.currency_code = {cur} AND {tag}.rate_date = {d}")
        return f"{amt} * COALESCE({tag}.cad_per_unit, 1)"
    style = c.style["fx"]
    if big and style == "lateral":
        style = "cte"
    if c.e("E-50"):
        if style == "lateral":
            P.join(f"LEFT JOIN LATERAL (SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = {cur} "
                   f"AND r.rate_date >= {d} ORDER BY r.rate_date LIMIT 1) {tag} ON true")
            return f"{amt} * COALESCE({tag}.cad_per_unit, 1)"
        P.cte(FX_CTE_NEXT)
        P.join(f"JOIN fx_daily {tag} ON {tag}.rate_day = {d}")
        return f"CASE WHEN {cur} = 'USD' THEN {amt} * {tag}.usd_cad ELSE {amt} END"
    if style == "lateral":
        P.join(f"LEFT JOIN LATERAL (SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = {cur} "
               f"AND r.rate_date <= {d} ORDER BY r.rate_date DESC LIMIT 1) {tag} ON true")
        return f"{amt} * COALESCE({tag}.cad_per_unit, 1)"
    if "E-46" in c.E and d.startswith("DATE"):
        # a constant date cannot use the daily table join, use a scalar lookup
        return (f"CASE WHEN {cur} = 'USD' THEN {amt} * (SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = 'USD' "
                f"AND r.rate_date <= {d} ORDER BY r.rate_date DESC LIMIT 1) ELSE {amt} END")
    P.cte(FX_CTE)
    P.join(f"JOIN fx_daily {tag} ON {tag}.rate_day = {d}")
    return f"CASE WHEN {cur} = 'USD' THEN {amt} * {tag}.usd_cad ELSE {amt} END"


def dollars(c, expr, rnd=True):
    """SUM-ed CAD cents expression to dollars."""
    if c.e("E-45"):
        return expr
    if c.style["round"] and rnd:
        return f"ROUND({expr} / 100.0, 2)"
    return f"{expr} / 100.0"


# ---------------------------------------------------------------- test customers

def loan_owner(c, P, X, need_customer=False):
    """Join the loan alias X to its primary borrower (lb) and customer (c).

    Returns the customer-id expression used for classification, or None when the
    customer join was dropped.
    """
    style = c.style["test"]
    if c.e("E-01"):
        style = "join"
    if need_customer or c.e("E-54"):
        style = "join"
    if c.e("E-14") and not need_customer:
        return None
    if style == "join":
        if c.e("E-54"):
            P.join(f"JOIN (SELECT DISTINCT ON (loan_id) loan_id, customer_id FROM loan_borrowers ORDER BY loan_id, customer_id) lb ON lb.loan_id = {X}.loan_id")
        elif c.e("E-01"):
            P.join(f"JOIN loan_borrowers lb ON lb.loan_id = {X}.loan_id")
        else:
            P.join(f"JOIN loan_borrowers lb ON lb.loan_id = {X}.loan_id AND lb.role = 'primary'")
        P.join("JOIN customers c ON c.customer_id = lb.customer_id")
        if not c.e("E-13"):
            P.where.append(f"c.email NOT LIKE {TEST}")
        return "lb.customer_id"
    if style == "not_exists":
        if not c.e("E-13"):
            P.where.append(f"NOT EXISTS (SELECT 1 FROM loan_borrowers tb JOIN customers tc ON tc.customer_id = tb.customer_id\n"
                           f"                  WHERE tb.loan_id = {X}.loan_id AND tc.email LIKE {TEST})")
        return None
    # cte style
    if not c.e("E-13"):
        P.cte(f"test_loans AS (\n  SELECT DISTINCT lb.loan_id FROM loan_borrowers lb JOIN customers c ON c.customer_id = lb.customer_id\n  WHERE c.email LIKE {TEST}\n)")
        P.where.append(f"{X}.loan_id NOT IN (SELECT loan_id FROM test_loans)")
    return None


def acct_owner(c, P, X, need_customer=False):
    style = c.style["test"]
    if c.e("E-02") or need_customer or c.e("E-54"):
        style = "join"
    if c.e("E-14") and not need_customer:
        return None
    if style == "join":
        if c.e("E-02"):
            P.join(f"JOIN account_holders ah ON ah.account_id = {X}.account_id")
        elif c.e("E-54"):
            P.join(f"JOIN (SELECT DISTINCT ON (account_id) account_id, customer_id FROM account_holders ORDER BY account_id, customer_id) ah ON ah.account_id = {X}.account_id")
        else:
            P.join(f"JOIN account_holders ah ON ah.account_id = {X}.account_id AND ah.role = 'primary'")
        P.join("JOIN customers c ON c.customer_id = ah.customer_id")
        if not c.e("E-13"):
            P.where.append(f"c.email NOT LIKE {TEST}")
        return "ah.customer_id"
    if style == "not_exists":
        if not c.e("E-13"):
            P.where.append(f"NOT EXISTS (SELECT 1 FROM account_holders th JOIN customers tc ON tc.customer_id = th.customer_id\n"
                           f"                  WHERE th.account_id = {X}.account_id AND tc.email LIKE {TEST})")
        return None
    if not c.e("E-13"):
        P.cte(f"test_accounts AS (\n  SELECT DISTINCT ah.account_id FROM account_holders ah JOIN customers c ON c.customer_id = ah.customer_id\n  WHERE c.email LIKE {TEST}\n)")
        P.where.append(f"{X}.account_id NOT IN (SELECT account_id FROM test_accounts)")
    return None


def cust_direct(c, P, cid):
    """Tables that carry their own customer_id (applications, calls, complaints, contacts)."""
    P.join(f"JOIN customers c ON c.customer_id = {cid}")
    if not c.e("E-13"):
        P.where.append(f"c.email NOT LIKE {TEST}")


# ---------------------------------------------------------------- dimensions

def valid_on(c, h, d, kind="hist"):
    """Validity predicate of history alias h on date expression d."""
    if c.e("E-38"):
        return f"{d} BETWEEN {h}.valid_from AND COALESCE({h}.valid_to, DATE '9999-12-31')"
    if c.e("E-39") and kind == "hist":
        return f"{h}.valid_from <= {d} AND {d} < {h}.valid_to"
    return f"{h}.valid_from <= {d} AND ({h}.valid_to IS NULL OR {d} < {h}.valid_to)"


def age_expr(c, d):
    if c.e("E-60"):
        if c.rng_fixed("e60form", 0.5):
            return "EXTRACT(YEAR FROM age(DATE '2026-09-30', c.birth_date))"
        return f"(EXTRACT(YEAR FROM {d}) - EXTRACT(YEAR FROM c.birth_date))"
    return f"EXTRACT(YEAR FROM age({d}, c.birth_date))"


def age_band(c, d):
    a = age_expr(c, d)
    return (f"CASE WHEN {a} < 30 THEN 'under 30'\n"
            f"            WHEN {a} < 45 THEN '30 to 44'\n"
            f"            WHEN {a} < 60 THEN '45 to 59'\n"
            f"            ELSE '60 and over' END")


def cust_dim(c, P, dim, cid, d):
    """Customer attribute dims. Needs customers c joined for age and onboarding columns."""
    if dim == "segment":
        if c.e("E-56"):
            return "c.segment_at_onboarding", "segment"
        if c.e("E-05"):
            P.join(f"JOIN customer_segment_history h ON h.customer_id = {cid}")
        elif c.e("E-58"):
            P.join(f"JOIN customer_segment_history h ON h.customer_id = {cid} AND h.valid_to IS NULL")
        else:
            P.join(f"JOIN customer_segment_history h ON h.customer_id = {cid} AND {valid_on(c, 'h', d)}")
        return "h.segment", "segment"
    if dim == "region":
        if c.e("E-57"):
            return "c.province_at_onboarding", "province"
        if c.e("E-59"):
            P.join(f"JOIN addresses ad ON ad.customer_id = {cid} AND ad.valid_from <= {d} AND (ad.valid_to IS NULL OR {d} < ad.valid_to)")
        else:
            P.join(f"JOIN addresses ad ON ad.customer_id = {cid} AND ad.valid_to IS NULL")
        return "ad.province_code", "province"
    if dim == "age_band":
        return age_band(c, d), "age_band"
    raise ValueError(dim)


def loan_branch(c, P, l="l"):
    if c.e("E-07"):
        P.join(f"JOIN branches br ON br.branch_id = {l}.booking_branch_id")
        return "br.branch_name"
    if c.e("E-08"):
        P.join(f"JOIN officer_branch_history obh ON obh.officer_id = {l}.officer_id AND obh.valid_to IS NULL")
    elif c.e("E-09"):
        P.join(f"JOIN officer_branch_history obh ON obh.officer_id = {l}.officer_id")
    else:
        P.join(f"JOIN officer_branch_history obh ON obh.officer_id = {l}.officer_id AND {valid_on(c, 'obh', l + '.orig_date', 'obh')}")
    P.join("JOIN branches br ON br.branch_id = obh.branch_id")
    return "br.branch_name"


def loan_dim(c, P, dim, l, cid, d):
    """Any dimension for a loan-level record. cid may be None when no customer join exists."""
    if dim == "product":
        return f"{l}.product_code", "product_code"
    if dim == "product_family":
        P.join(f"JOIN products pr ON pr.product_code = {l}.product_code")
        return "pr.product_family", "product_family"
    if dim == "currency":
        return f"{l}.currency_code", "currency_code"
    if dim == "branch":
        return loan_branch(c, P, l), "branch"
    if dim == "officer":
        P.join(f"JOIN officers o ON o.officer_id = {l}.officer_id")
        return "o.full_name", "officer"
    if dim == "channel":
        P.join(f"JOIN loan_applications ap ON ap.application_id = {l}.application_id")
        return "ap.channel", "channel"
    return cust_dim(c, P, dim, cid, d)


def acct_dim(c, P, dim, a, cid, d):
    if dim == "product":
        return f"{a}.product_code", "product_code"
    if dim == "currency":
        return f"{a}.currency_code", "currency_code"
    if dim == "branch":
        P.join(f"JOIN branches br ON br.branch_id = {a}.branch_id")
        return "br.branch_name", "branch"
    return cust_dim(c, P, dim, cid, d)


CUSTOMER_DIMS = {"segment", "region", "age_band"}


# ---------------------------------------------------------------- assembly

def assemble(P, select, frm, group=None, order=None, having=None, ordinal=False, limit=None):
    out = []
    if P.ctes:
        out.append("WITH " + ",\n".join(P.ctes))
    out.append("SELECT " + ",\n       ".join(select))
    out.append("FROM " + frm)
    out += P.joins
    if P.where:
        out.append("WHERE " + "\n  AND ".join(P.where))
    if group:
        if ordinal:
            out.append("GROUP BY " + ", ".join(str(i + 1) for i in range(len(group))))
        else:
            out.append("GROUP BY " + ", ".join(group))
    if having:
        out.append("HAVING " + having)
    if order:
        out.append("ORDER BY " + order)
    if limit:
        out.append(f"LIMIT {limit}")
    return "\n".join(out)


KEYWORDS = ["SELECT", "FROM", "WHERE", "GROUP BY", "ORDER BY", "HAVING", "LEFT JOIN LATERAL", "JOIN LATERAL",
            "LEFT JOIN", "JOIN", "ON", "AND", "OR", "NOT", "EXISTS", "IN", "AS", "WITH", "CASE", "WHEN", "THEN",
            "ELSE", "END", "SUM", "COUNT", "DISTINCT", "AVG", "ROUND", "COALESCE", "FILTER", "BETWEEN", "IS NULL",
            "IS NOT NULL", "LIMIT", "DESC", "NULLIF", "EXTRACT", "YEAR", "MONTH", "INTERVAL", "LIKE", "UNION ALL",
            "MIN", "MAX", "true", "false", "DATE", "CAST", "OVER", "PARTITION BY"]


def lower_keywords(sql):
    import re
    parts = re.split(r"('(?:[^']|'')*')", sql)
    pat = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k in KEYWORDS), key=len, reverse=True)) + r")\b")
    for i in range(0, len(parts), 2):
        parts[i] = pat.sub(lambda m: m.group(0).lower(), parts[i])
    return "".join(parts)


FILTERS = {
    "loan": (["none", "{a}.product_code = 'MTG'", "{a}.product_code IN ('AUTO', 'PERS')", "{a}.product_code = 'SBL'",
              "{a}.currency_code = 'USD'", "{a}.product_code <> 'MTG'"], [12, 2, 2, 1, 1, 1]),
    "acct": (["none", "{a}.product_code IN ('CHQ', 'SAV')", "{a}.product_code = 'GIC'", "{a}.currency_code = 'USD'"], [12, 2, 1, 1]),
    "app": (["none", "{a}.channel = 'online'", "{a}.product_code = 'MTG'", "{a}.channel IN ('branch', 'broker')"], [12, 2, 2, 1]),
}


def opt_filter(c, P, kind, a):
    """Small, recipe-fixed extra filter (product, currency or channel) that analysts add and drop between runs."""
    opts, w = FILTERS[kind]
    f = c.pick("filter", opts, w)
    if f != "none":
        P.where.append(f.format(a=a))
