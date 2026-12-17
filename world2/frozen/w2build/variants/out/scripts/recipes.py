"""SQL recipes for metrics M01 to M60 (version-1 rules), written from business_manual_v1.md.

Each recipe is one standalone Postgres query with five placeholders:
  {{period_start}}, {{period_end}}  first and last date of the period (YYYY-MM-DD, inclusive)
  {{grain}}       day | month | quarter | year | fiscal_period | fiscal_quarter | fiscal_year | total
  {{dimension}}   one dimension name from the recipe's list, or none
  {{filter}}      a SQL predicate on the recipe's dimension columns (TRUE for no filter)

This module builds the recipe text from shared snippets; build_recipes.py writes them into
the notes and check_recipes.py runs them against the probe set.
"""

TEST_EXCL = "NOT LIKE '%@test.harbourline.ca'"


def age_years(d, b):
    """Whole years from birth date b to date d; a 29 February birthday falls on 1 March in other years."""
    return (f"date_part('year', {d}) - date_part('year', {b})\n"
            f"         - CASE WHEN (date_part('month', {d}), date_part('day', {d}))\n"
            f"                   < (date_part('month', {b}), date_part('day', {b})) THEN 1 ELSE 0 END")


def cust_join(cust, d, p):
    """Joins that classify customer `cust` on date `d` (R8 current region, R9 segment and age band on d)."""
    return (f"JOIN customers {p}c ON {p}c.customer_id = {cust}\n"
            f"  JOIN addresses {p}a ON {p}a.customer_id = {cust} AND {p}a.valid_to IS NULL\n"
            f"  LEFT JOIN customer_segment_history {p}s ON {p}s.customer_id = {cust}\n"
            f"       AND {p}s.valid_from <= {d} AND ({p}s.valid_to IS NULL OR {p}s.valid_to > {d})\n"
            f"  CROSS JOIN LATERAL (SELECT {age_years(d, p + 'c.birth_date')} AS years) {p}y")


def cust_cols(d, p):
    return (f"{p}a.province_code::text AS region_code, {p}s.segment,\n"
            f"         CASE WHEN {p}y.years < 30 THEN 'under 30' WHEN {p}y.years < 45 THEN '30 to 44'\n"
            f"              WHEN {p}y.years < 60 THEN '45 to 59' ELSE '60 and over' END AS age_band")


FX = """fx AS (  -- R2: USD rate on each day, latest earlier rate when none is published; CAD converts at 1
  SELECT g::date AS d,
         (SELECT r.cad_per_unit FROM fx_rates r
           WHERE r.currency_code = 'USD' AND r.rate_date <= g::date
           ORDER BY r.rate_date DESC LIMIT 1) AS usd_cad
  FROM generate_series(DATE '2023-10-03', DATE '2026-10-31', INTERVAL '1 day') AS g
)"""

LOAN_DIM = """loan_dim AS (  -- one row per real loan (R3), with its R10 branch and its primary customer (R11)
  SELECT l.loan_id, l.product_code, p.product_family, l.currency_code::text AS currency_code,
         l.officer_id, obh.branch_id, l.orig_date, l.principal, l.annual_rate_bps, l.term_months,
         app.channel, lb.customer_id AS primary_customer_id
  FROM loans l
  JOIN products p ON p.product_code = l.product_code
  JOIN loan_borrowers lb ON lb.loan_id = l.loan_id AND lb.role = 'primary'
  JOIN customers tc ON tc.customer_id = lb.customer_id AND tc.email NOT LIKE '%@test.harbourline.ca'
  LEFT JOIN officer_branch_history obh ON obh.officer_id = l.officer_id
       AND obh.valid_from <= l.orig_date AND (obh.valid_to IS NULL OR obh.valid_to > l.orig_date)
  LEFT JOIN loan_applications app ON app.application_id = l.application_id
)"""

ACCT_DIM = """acct_dim AS (  -- one row per real deposit account (R3), with its branch and primary holder (R11)
  SELECT da.account_id, da.product_code, p.product_family, da.currency_code::text AS currency_code,
         da.branch_id, da.opened_date, ah.customer_id AS primary_customer_id
  FROM deposit_accounts da
  JOIN products p ON p.product_code = da.product_code
  JOIN account_holders ah ON ah.account_id = da.account_id AND ah.role = 'primary'
  JOIN customers tc ON tc.customer_id = ah.customer_id AND tc.email NOT LIKE '%@test.harbourline.ca'
)"""

PARTIES = """parties AS (  -- every customer on a record, any role (R15)
  SELECT 'loan' AS rec_kind, loan_id AS rec_id, customer_id FROM loan_borrowers
  UNION ALL SELECT 'account', account_id, customer_id FROM account_holders
  UNION ALL SELECT 'customer', customer_id, customer_id FROM customers
)"""

PERIOD = """CASE '{{grain}}'
           WHEN 'day' THEN to_char(b.d, 'YYYY-MM-DD')
           WHEN 'month' THEN to_char(date_trunc('month', b.d), 'YYYY-MM-DD')
           WHEN 'quarter' THEN to_char(date_trunc('quarter', b.d), 'YYYY-MM-DD')
           WHEN 'year' THEN to_char(date_trunc('year', b.d), 'YYYY-MM-DD')
           WHEN 'fiscal_period' THEN fc.fiscal_year || '-P' || lpad(fc.fiscal_period::text, 2, '0')
           WHEN 'fiscal_quarter' THEN fc.fiscal_year || '-Q' || fc.fiscal_quarter
           WHEN 'fiscal_year' THEN 'FY' || fc.fiscal_year
           ELSE 'total' END"""

LOAN_DIMS = ["product_code", "product_family", "currency_code", "region_code", "segment", "age_band",
             "branch_id", "officer_id"]


def dim_case(dims):
    lines = ["CASE '{{dimension}}' WHEN 'none' THEN 'all'"]
    for x in dims:
        lines.append(f"           WHEN '{x}' THEN {x}::text")
    lines.append("           END")
    return "\n".join(lines)


def scoped(dims, extra_where=""):
    w = "WHERE b.d BETWEEN DATE '{{period_start}}' AND DATE '{{period_end}}'\n    AND ({{filter}})"
    if extra_where:
        w += f"\n    AND {extra_where}"
    return f"""scoped AS (  -- period, grain and dimension applied
  SELECT b.*, {PERIOD} AS period,
         {dim_case(dims)} AS dim_value
  FROM base b
  LEFT JOIN fiscal_calendar fc ON fc.calendar_date = b.d
  {w}
)"""


def r15_cte(join, where="TRUE"):
    return f"""r15 AS (  -- R15: distinct customers, any role, on the population's records in each row
  SELECT s.period, s.dim_value, count(DISTINCT pt.customer_id) AS n_customers
  FROM scoped s
  {join}
  WHERE {where}
  GROUP BY 1, 2
)"""


R15_LOAN = "JOIN loan_borrowers pt ON pt.loan_id = s.loan_id"
R15_ACCT = "JOIN account_holders pt ON pt.account_id = s.account_id"
R15_CUST = "JOIN customers pt ON pt.customer_id = s.customer_id"
R15_ANY = "JOIN parties pt ON pt.rec_kind = s.rec_kind AND pt.rec_id = s.rec_id"

FINAL = """result AS (
  SELECT g.period, g.dim_value, g.value, COALESCE(r.n_customers, 0) AS n_customers
  FROM grouped g
  LEFT JOIN r15 r ON r.period = g.period AND r.dim_value IS NOT DISTINCT FROM g.dim_value
)
-- R15 output: rows with 1 to 9 customers are left out (value hidden); report how many
SELECT period, dim_value,
       CASE WHEN n_customers BETWEEN 1 AND 9 THEN NULL ELSE value END AS value,
       n_customers,
       (n_customers BETWEEN 1 AND 9) AS r15_left_out
FROM result
ORDER BY period, dim_value;"""


def assemble(ctes, dims, grouped, r15, extra_where=""):
    parts = list(ctes) + ["__BASE__"]
    return parts, dims, grouped, r15, extra_where


def build(ctes, base, dims, grouped, r15, extra_where=""):
    body = ",\n".join(ctes + [f"base AS (\n{base}\n)", scoped(dims, extra_where),
                              f"grouped AS (\n{grouped}\n)", r15])
    return "WITH " + body + ",\n" + FINAL


# ---------------------------------------------------------------- loan snapshots
SNAP_BASE = f"""  SELECT s.snapshot_date AS d, s.loan_id, s.balance, s.days_past_due,
         s.balance / 100.0 * CASE WHEN ld.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS balance_cad,
         ld.product_code, ld.product_family, ld.currency_code, ld.branch_id, ld.officer_id,
         {cust_cols('s.snapshot_date', 'p')}__EXTRA__
  FROM loan_balance_snapshots s
  JOIN loan_dim ld ON ld.loan_id = s.loan_id
  JOIN fx ON fx.d = s.snapshot_date
  {cust_join('ld.primary_customer_id', 's.snapshot_date', 'p')}__JOIN__"""

COLLAT_EXTRA = ",\n         ct.collateral_type"
COLLAT_JOIN = """
  CROSS JOIN LATERAL unnest(CASE WHEN '{{dimension}}' = 'collateral_type'  -- a loan appears under each type it holds
       THEN COALESCE((SELECT array_agg(DISTINCT lc.collateral_type) FROM loan_collateral lc
                      WHERE lc.loan_id = s.loan_id), ARRAY['none'])
       ELSE ARRAY[NULL::text] END) AS ct(collateral_type)"""
MOD_EXTRA = """,
         EXISTS (SELECT 1 FROM loan_modifications m
                 WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date) AS modified"""
SEC_EXTRA = """,
         EXISTS (SELECT 1 FROM loan_collateral lc WHERE lc.loan_id = s.loan_id) AS secured"""


def snap_base(extra="", join=""):
    return SNAP_BASE.replace("__EXTRA__", extra).replace("__JOIN__", join)


def snap_metric(value, active_only, extra="", join="", dims=None):
    dims = dims or LOAN_DIMS
    pop = "s.balance > 0" if active_only else "TRUE"
    grouped = f"""  SELECT s.period, s.dim_value, {value} AS value
  FROM scoped s
  WHERE {pop}
  GROUP BY 1, 2"""
    return build([FX, LOAN_DIM], snap_base(extra, join), dims, grouped, r15_cte(R15_LOAN, pop))


R = {}
R["M01"] = snap_metric("sum(s.balance_cad)", False, COLLAT_EXTRA, COLLAT_JOIN, LOAN_DIMS + ["collateral_type"])
R["M02"] = snap_metric("count(*)", True, COLLAT_EXTRA, COLLAT_JOIN, LOAN_DIMS + ["collateral_type"])
R["M04"] = snap_metric("sum(s.balance_cad) / count(*)", True)
R["M05"] = snap_metric("100.0 * count(*) FILTER (WHERE s.days_past_due >= 30) / count(*)", True)
R["M06"] = snap_metric("100.0 * count(*) FILTER (WHERE s.days_past_due >= 90) / count(*)", True)
R["M07"] = snap_metric("COALESCE(sum(s.balance_cad) FILTER (WHERE s.days_past_due >= 30), 0)", True)
R["M08"] = snap_metric("COALESCE(sum(s.balance_cad) FILTER (WHERE s.days_past_due >= 90), 0)", True)
R["M09"] = snap_metric("100.0 * COALESCE(sum(s.balance_cad) FILTER (WHERE s.balance > 0 AND s.days_past_due >= 90), 0)"
                       " / NULLIF(sum(s.balance_cad), 0)", False)
R["M10"] = snap_metric("count(*) FILTER (WHERE s.modified)", True, MOD_EXTRA)
R["M11"] = snap_metric("100.0 * COALESCE(sum(s.balance_cad) FILTER (WHERE s.balance > 0 AND s.secured), 0)"
                       " / NULLIF(sum(s.balance_cad), 0)", False, SEC_EXTRA)

# M03 active borrowers: customers in any role, each by own region/segment/age band, once per loan attribute value
R["M03"] = build([FX, LOAN_DIM], f"""  SELECT s.snapshot_date AS d, s.loan_id, lb.customer_id,
         ld.product_code, ld.product_family, ld.currency_code, ld.branch_id, ld.officer_id,
         {cust_cols('s.snapshot_date', 'p')}
  FROM loan_balance_snapshots s
  JOIN loan_dim ld ON ld.loan_id = s.loan_id
  JOIN loan_borrowers lb ON lb.loan_id = s.loan_id
  {cust_join('lb.customer_id', 's.snapshot_date', 'p')}
  WHERE s.balance > 0""", LOAN_DIMS, """  SELECT s.period, s.dim_value, count(DISTINCT s.customer_id) AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte(R15_CUST))

# ---------------------------------------------------------------- originations
ORIG_BASE = f"""  SELECT ld.orig_date AS d, ld.loan_id, ld.principal, ld.annual_rate_bps, ld.term_months,
         ld.principal / 100.0 * CASE WHEN ld.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS principal_cad,
         ld.product_code, ld.product_family, ld.currency_code, ld.branch_id, ld.officer_id, ld.channel,
         {cust_cols('ld.orig_date', 'p')}
  FROM loan_dim ld
  JOIN fx ON fx.d = ld.orig_date
  {cust_join('ld.primary_customer_id', 'ld.orig_date', 'p')}
  WHERE ld.orig_date >= DATE '2023-11-01'  -- R4: carried-over loans with earlier dates are not originations in the data"""
ORIG_DIMS = LOAN_DIMS + ["channel"]


def orig_metric(value, dims=None):
    grouped = f"""  SELECT s.period, s.dim_value, {value} AS value
  FROM scoped s
  GROUP BY 1, 2"""
    return build([FX, LOAN_DIM], ORIG_BASE, dims or ORIG_DIMS, grouped, r15_cte(R15_LOAN))


R["M12"] = orig_metric("count(*)")
R["M13"] = orig_metric("sum(s.principal_cad)")
R["M14"] = orig_metric("sum(s.principal_cad) / count(*)")
R["M15"] = orig_metric("sum(s.annual_rate_bps / 100.0 * s.principal_cad) / NULLIF(sum(s.principal_cad), 0)")
R["M16"] = orig_metric("sum(s.term_months * s.principal_cad) / NULLIF(sum(s.principal_cad), 0)")
R["M18"] = orig_metric("100.0 * COALESCE(sum(s.principal_cad) FILTER (WHERE s.currency_code = 'USD'), 0)"
                       " / NULLIF(sum(s.principal_cad), 0)",
                       [x for x in ORIG_DIMS if x != "currency_code"])

R["M17"] = build([LOAN_DIM], f"""  -- each customer's first orig_date among all their loans, any role, carried-over loans included
  WITH firsts AS (
    SELECT lb.customer_id, min(ld.orig_date) AS first_date
    FROM loan_borrowers lb JOIN loan_dim ld ON ld.loan_id = lb.loan_id
    GROUP BY lb.customer_id
  )
  SELECT f.first_date AS d, f.customer_id, ld.loan_id,
         ld.product_code, ld.product_family, ld.currency_code, ld.branch_id, ld.officer_id, ld.channel,
         {cust_cols('f.first_date', 'p')}
  FROM firsts f
  JOIN loan_borrowers lb ON lb.customer_id = f.customer_id
  JOIN loan_dim ld ON ld.loan_id = lb.loan_id AND ld.orig_date = f.first_date  -- loans on the first orig_date classify
  {cust_join('f.customer_id', 'f.first_date', 'p')}
  WHERE f.first_date >= DATE '2023-11-01'  -- R4""", ORIG_DIMS, """  SELECT s.period, s.dim_value, count(DISTINCT s.customer_id) AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte(R15_CUST))

# ---------------------------------------------------------------- applications
APP_DIMS = ["product_code", "product_family", "currency_code", "region_code", "segment", "channel"]


def app_base(dcol, where):
    return f"""  SELECT {dcol} AS d, la.application_id, la.customer_id, la.decision, la.received_date, la.decision_date,
         la.product_code, p.product_family, la.currency_code::text AS currency_code, la.channel,
         EXISTS (SELECT 1 FROM loans l WHERE l.application_id = la.application_id
                 AND l.orig_date <= DATE '2026-09-30') AS has_loan,
         {cust_cols(dcol, 'p')}
  FROM loan_applications la
  JOIN products p ON p.product_code = la.product_code
  {cust_join('la.customer_id', dcol, 'p')}
  WHERE pc.email NOT LIKE '%@test.harbourline.ca'  -- R3
    AND {where}"""


def app_metric(dcol, where, value, pop="TRUE"):
    grouped = f"""  SELECT s.period, s.dim_value, {value} AS value
  FROM scoped s
  WHERE {pop}
  GROUP BY 1, 2"""
    return build([], app_base(dcol, where), APP_DIMS, grouped, r15_cte(R15_CUST, pop))


R["M19"] = app_metric("la.received_date", "TRUE", "count(*)")
R["M20"] = app_metric("la.decision_date", "la.decision IN ('approved', 'declined')", "count(*)")
R["M21"] = app_metric("la.decision_date", "la.decision = 'approved'", "count(*)")
R["M22"] = app_metric("la.decision_date", "la.decision IN ('approved', 'declined')",
                      "100.0 * count(*) FILTER (WHERE s.decision = 'approved') / count(*)")
R["M23"] = app_metric("la.decision_date", "la.decision IN ('approved', 'declined')",
                      "100.0 * count(*) FILTER (WHERE s.decision = 'declined') / count(*)")
R["M24"] = app_metric("la.decision_date", "la.decision = 'withdrawn'", "count(*)")
R["M25"] = app_metric("la.decision_date", "la.decision IN ('approved', 'declined')",
                      "percentile_cont(0.5) WITHIN GROUP (ORDER BY s.decision_date - s.received_date)")
# M26: approvals from 2026-08-02 are not yet judged: the row stays with no value; R15 counts judged approvals only
R["M26"] = build([], app_base("la.decision_date", "la.decision = 'approved'"), APP_DIMS, """  SELECT s.period, s.dim_value,
         100.0 * count(*) FILTER (WHERE s.decision_date <= DATE '2026-08-01' AND s.has_loan)
           / NULLIF(count(*) FILTER (WHERE s.decision_date <= DATE '2026-08-01'), 0) AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte(R15_CUST, "s.decision_date <= DATE '2026-08-01'"))

# ---------------------------------------------------------------- payments
PAY_BASE = f"""  SELECT lp.paid_date AS d, lp.loan_id,
         lp.amount / 100.0 * CASE WHEN ld.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS amount_cad,
         lp.interest_part / 100.0 * CASE WHEN ld.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS interest_cad,
         ld.product_code, ld.product_family, ld.currency_code, ld.branch_id, ld.officer_id,
         {cust_cols('lp.paid_date', 'p')}
  FROM loan_payments lp
  JOIN loan_dim ld ON ld.loan_id = lp.loan_id
  JOIN fx ON fx.d = lp.paid_date
  {cust_join('ld.primary_customer_id', 'lp.paid_date', 'p')}
  WHERE lp.status = 'posted'"""


def simple(ctes, base, dims, value, r15join, pop="TRUE"):
    grouped = f"""  SELECT s.period, s.dim_value, {value} AS value
  FROM scoped s
  WHERE {pop}
  GROUP BY 1, 2"""
    return build(ctes, base, dims, grouped, r15_cte(r15join, pop))


R["M27"] = simple([FX, LOAN_DIM], PAY_BASE, LOAN_DIMS, "sum(s.amount_cad)", R15_LOAN)
R["M28"] = simple([FX, LOAN_DIM], PAY_BASE, LOAN_DIMS, "sum(s.interest_cad)", R15_LOAN)

INST_BASE = f"""  WITH inst AS (  -- one row per installment (loan_id, installment_no), all payment attempts folded in
    SELECT loan_id, installment_no, min(due_date) AS due_date,
           bool_or(status = 'posted' AND paid_date <= due_date + 5) AS on_time,
           bool_or(status = 'posted' AND paid_date <= due_date + 30) AS paid_within_30
    FROM loan_payments
    GROUP BY loan_id, installment_no
  )
  SELECT i.due_date AS d, i.loan_id, i.installment_no, i.on_time, i.paid_within_30,
         i.due_date <= DATE '2026-08-31' AS judged,  -- R14: due after 2026-08-31 not yet judged
         ld.product_code, ld.product_family, ld.currency_code, ld.branch_id, ld.officer_id,
         {cust_cols('i.due_date', 'p')}
  FROM inst i
  JOIN loan_dim ld ON ld.loan_id = i.loan_id
  {cust_join('ld.primary_customer_id', 'i.due_date', 'p')}"""

R["M29"] = simple([LOAN_DIM], INST_BASE, LOAN_DIMS, "count(*)", R15_LOAN)
# M30, M31: a row whose installments are all unjudged keeps its period but has no value (R14)
R["M30"] = build([LOAN_DIM], INST_BASE, LOAN_DIMS, """  SELECT s.period, s.dim_value,
         100.0 * count(*) FILTER (WHERE s.judged AND s.on_time) / NULLIF(count(*) FILTER (WHERE s.judged), 0) AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte(R15_LOAN, "s.judged"))
R["M31"] = build([LOAN_DIM], INST_BASE, LOAN_DIMS, """  SELECT s.period, s.dim_value,
         CASE WHEN count(*) FILTER (WHERE s.judged) = 0 THEN NULL
              ELSE count(*) FILTER (WHERE s.judged AND NOT s.paid_within_30) END AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte(R15_LOAN, "s.judged"))

# ---------------------------------------------------------------- losses and income


def loan_event_base(parts):
    """parts: list of (select of d, loan_id, amount_cents, kind)."""
    union = "\n    UNION ALL ".join(parts)
    return f"""  SELECT e.d, e.loan_id, e.kind,
         e.amount / 100.0 * CASE WHEN ld.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS amount_cad,
         ld.product_code, ld.product_family, ld.currency_code, ld.branch_id, ld.officer_id,
         {cust_cols('e.d', 'p')}
  FROM (
    {union}
  ) e
  JOIN loan_dim ld ON ld.loan_id = e.loan_id
  JOIN fx ON fx.d = e.d
  {cust_join('ld.primary_customer_id', 'e.d', 'p')}"""


CO = "SELECT charge_off_date AS d, loan_id, amount, 'charge_off' AS kind FROM charge_offs"
RC = "SELECT recovery_date, loan_id, amount, 'recovery' FROM recoveries"
RC_NEG = "SELECT recovery_date, loan_id, -amount, 'recovery' FROM recoveries"
IA = "SELECT accrual_month_end AS d, loan_id, amount, 'interest' AS kind FROM interest_accruals"
BAL = "SELECT snapshot_date, loan_id, balance, 'balance' FROM loan_balance_snapshots"

R["M32"] = simple([FX, LOAN_DIM], loan_event_base([CO]), LOAN_DIMS, "sum(s.amount_cad)", R15_LOAN)
R["M33"] = simple([FX, LOAN_DIM], loan_event_base(
    ["SELECT recovery_date AS d, loan_id, amount, 'recovery' AS kind FROM recoveries"]), LOAN_DIMS,
    "sum(s.amount_cad)", R15_LOAN)
R["M34"] = simple([FX, LOAN_DIM], loan_event_base([CO, RC_NEG]), LOAN_DIMS, "sum(s.amount_cad)", R15_LOAN)
R["M36"] = simple([FX, LOAN_DIM], loan_event_base([IA]), LOAN_DIMS, "sum(s.amount_cad)", R15_LOAN)

RATE_DIMS = ["product_code", "product_family", "currency_code", "region_code", "branch_id", "officer_id"]
# R13: annualized numerator (x 12 / n month-ends) over the average of the n month-end balances = 1200 x numerator / sum of balances
R["M35"] = build([FX, LOAN_DIM], loan_event_base([CO, RC_NEG, BAL]), RATE_DIMS, """  SELECT s.period, s.dim_value,
         1200.0 * COALESCE(sum(s.amount_cad) FILTER (WHERE s.kind <> 'balance'), 0)
           / NULLIF(sum(s.amount_cad) FILTER (WHERE s.kind = 'balance'), 0) AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte(R15_LOAN, "s.kind = 'balance'"))
R["M39"] = build([FX, LOAN_DIM], loan_event_base([IA, BAL]), RATE_DIMS, """  SELECT s.period, s.dim_value,
         1200.0 * COALESCE(sum(s.amount_cad) FILTER (WHERE s.kind = 'interest'), 0)
           / NULLIF(sum(s.amount_cad) FILTER (WHERE s.kind = 'balance'), 0) AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte(R15_LOAN, "s.kind = 'balance'"))

FEE_SRC = f"""  SELECT f.fee_date AS d, 'fee' AS kind, f.fee_type,
         CASE WHEN f.source_type = 'loan' THEN 'loan' ELSE 'account' END AS rec_kind, f.source_id AS rec_id,
         f.amount / 100.0 * CASE WHEN f.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS amount_cad,
         src.product_code, src.product_family, f.currency_code::text AS currency_code, src.branch_id,
         {cust_cols('f.fee_date', 'p')}
  FROM fees f
  JOIN (SELECT 'loan' AS source_type, loan_id AS source_id, product_code, product_family, branch_id, primary_customer_id
        FROM loan_dim
        UNION ALL
        SELECT 'deposit_account', account_id, product_code, product_family, branch_id, primary_customer_id
        FROM acct_dim) src ON src.source_type = f.source_type AND src.source_id = f.source_id
  JOIN fx ON fx.d = f.fee_date
  {cust_join('src.primary_customer_id', 'f.fee_date', 'p')}
  WHERE f.status = 'charged' AND NOT f.waived"""
FEE_DIMS = ["product_code", "product_family", "currency_code", "region_code", "segment", "age_band", "branch_id"]

R["M37"] = simple([FX, LOAN_DIM, ACCT_DIM, PARTIES], FEE_SRC, FEE_DIMS + ["fee_type"], "sum(s.amount_cad)", R15_ANY)
R["M38"] = simple([FX, LOAN_DIM, ACCT_DIM, PARTIES], FEE_SRC + f"""
  UNION ALL
  SELECT ia.accrual_month_end, 'interest', NULL, 'loan', ia.loan_id,
         ia.amount / 100.0 * CASE WHEN ld.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END,
         ld.product_code, ld.product_family, ld.currency_code, ld.branch_id,
         {cust_cols('ia.accrual_month_end', 'q')}
  FROM interest_accruals ia
  JOIN loan_dim ld ON ld.loan_id = ia.loan_id
  JOIN fx ON fx.d = ia.accrual_month_end
  {cust_join('ld.primary_customer_id', 'ia.accrual_month_end', 'q')}""", FEE_DIMS, "sum(s.amount_cad)", R15_ANY)

# ---------------------------------------------------------------- deposits
DEP_DIMS = ["product_code", "product_family", "currency_code", "region_code", "segment", "age_band", "branch_id"]
DSNAP_BASE = f"""  SELECT s.snapshot_date AS d, s.account_id, s.balance, s.status,
         (s.status = 'open' AND s.balance > 0) AS active,  -- "active deposit account" (M41)
         s.balance / 100.0 * CASE WHEN ad.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS balance_cad,
         ad.product_code, ad.product_family, ad.currency_code, ad.branch_id,
         {cust_cols('s.snapshot_date', 'p')}
  FROM deposit_balance_snapshots s
  JOIN acct_dim ad ON ad.account_id = s.account_id
  JOIN fx ON fx.d = s.snapshot_date
  {cust_join('ad.primary_customer_id', 's.snapshot_date', 'p')}"""

R["M40"] = simple([FX, ACCT_DIM], DSNAP_BASE, DEP_DIMS, "sum(s.balance_cad)", R15_ACCT)
R["M41"] = simple([FX, ACCT_DIM], DSNAP_BASE, DEP_DIMS, "count(*)", R15_ACCT, "s.active")
R["M43"] = simple([FX, ACCT_DIM], DSNAP_BASE, DEP_DIMS, "sum(s.balance_cad) / count(*)", R15_ACCT, "s.active")
R["M42"] = simple([ACCT_DIM], f"""  SELECT s.snapshot_date AS d, s.account_id, ah.customer_id,
         ad.product_code, ad.product_family, ad.currency_code, ad.branch_id,
         {cust_cols('s.snapshot_date', 'p')}
  FROM deposit_balance_snapshots s
  JOIN acct_dim ad ON ad.account_id = s.account_id
  JOIN account_holders ah ON ah.account_id = s.account_id
  {cust_join('ah.customer_id', 's.snapshot_date', 'p')}
  WHERE s.status = 'open' AND s.balance > 0""", DEP_DIMS, "count(DISTINCT s.customer_id)", R15_CUST)
R["M44"] = simple([ACCT_DIM], f"""  SELECT ad.opened_date AS d, ad.account_id,
         ad.product_code, ad.product_family, ad.currency_code, ad.branch_id,
         {cust_cols('ad.opened_date', 'p')}
  FROM acct_dim ad
  {cust_join('ad.primary_customer_id', 'ad.opened_date', 'p')}
  WHERE ad.opened_date >= DATE '2023-11-01'  -- R4""", DEP_DIMS, "count(*)", R15_ACCT)

TXN_BASE = f"""  SELECT t.txn_date AS d, t.account_id, t.direction,
         t.amount / 100.0 * CASE WHEN ad.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS amount_cad,
         ad.product_code, ad.product_family, ad.currency_code, ad.branch_id,
         {cust_cols('t.txn_date', 'p')}
  FROM deposit_transactions t
  JOIN acct_dim ad ON ad.account_id = t.account_id
  JOIN fx ON fx.d = t.txn_date
  {cust_join('ad.primary_customer_id', 't.txn_date', 'p')}
  WHERE t.status = 'posted'__W__"""
R["M45"] = simple([FX, ACCT_DIM], TXN_BASE.replace("__W__", " AND t.direction = 'credit'  -- interest credits included"),
                  DEP_DIMS, "sum(s.amount_cad)", R15_ACCT)
R["M46"] = simple([FX, ACCT_DIM], TXN_BASE.replace("__W__", " AND t.direction = 'debit'"),
                  DEP_DIMS, "sum(s.amount_cad)", R15_ACCT)
R["M47"] = simple([FX, ACCT_DIM], TXN_BASE.replace("__W__", ""), DEP_DIMS,
                  "sum(CASE WHEN s.direction = 'credit' THEN s.amount_cad ELSE -s.amount_cad END)", R15_ACCT)

R["M48"] = build([FX, LOAN_DIM, ACCT_DIM], f"""  SELECT s.snapshot_date AS d, 'loan' AS side, s.loan_id AS rec_id,
         s.balance / 100.0 * CASE WHEN ld.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END AS balance_cad,
         ld.currency_code, {cust_cols('s.snapshot_date', 'p')}
  FROM loan_balance_snapshots s
  JOIN loan_dim ld ON ld.loan_id = s.loan_id
  JOIN fx ON fx.d = s.snapshot_date
  {cust_join('ld.primary_customer_id', 's.snapshot_date', 'p')}
  UNION ALL
  SELECT s.snapshot_date, 'deposit', s.account_id,
         s.balance / 100.0 * CASE WHEN ad.currency_code = 'CAD' THEN 1 ELSE fx.usd_cad END,
         ad.currency_code, {cust_cols('s.snapshot_date', 'q')}
  FROM deposit_balance_snapshots s
  JOIN acct_dim ad ON ad.account_id = s.account_id
  JOIN fx ON fx.d = s.snapshot_date
  {cust_join('ad.primary_customer_id', 's.snapshot_date', 'q')}""",
    ["currency_code", "region_code", "segment"], """  SELECT s.period, s.dim_value,
         100.0 * COALESCE(sum(s.balance_cad) FILTER (WHERE s.side = 'loan'), 0)
           / NULLIF(sum(s.balance_cad) FILTER (WHERE s.side = 'deposit'), 0) AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte("JOIN account_holders pt ON pt.account_id = s.rec_id", "s.side = 'deposit'"))

# ---------------------------------------------------------------- customers and households
ACTIVE_HOLDINGS = f"""active_holdings AS (  -- (snapshot date, customer in any role, product) for active loans and active deposit accounts
  SELECT s.snapshot_date AS d, lb.customer_id, ld.product_code, ld.product_family
  FROM loan_balance_snapshots s
  JOIN loan_dim ld ON ld.loan_id = s.loan_id
  JOIN loan_borrowers lb ON lb.loan_id = s.loan_id
  WHERE s.balance > 0
  UNION
  SELECT s.snapshot_date, ah.customer_id, ad.product_code, ad.product_family
  FROM deposit_balance_snapshots s
  JOIN acct_dim ad ON ad.account_id = s.account_id
  JOIN account_holders ah ON ah.account_id = s.account_id
  WHERE s.status = 'open' AND s.balance > 0
)"""
CUST_DIMS = ["region_code", "segment", "age_band"]

R["M49"] = simple([LOAN_DIM, ACCT_DIM, ACTIVE_HOLDINGS], f"""  SELECT h.d, h.customer_id, h.product_code, h.product_family,
         {cust_cols('h.d', 'p')}
  FROM active_holdings h
  {cust_join('h.customer_id', 'h.d', 'p')}""", ["product_code", "product_family"] + CUST_DIMS,
    "count(DISTINCT s.customer_id)", R15_CUST)
R["M50"] = simple([], f"""  SELECT c0.created_at AS d, c0.customer_id,
         {cust_cols('c0.created_at', 'p')}
  FROM customers c0
  {cust_join('c0.customer_id', 'c0.created_at', 'p')}
  WHERE c0.email NOT LIKE '%@test.harbourline.ca'  -- R3
    AND c0.created_at >= DATE '2023-11-01'  -- R4""", CUST_DIMS, "count(*)", R15_CUST)
R["M51"] = simple([LOAN_DIM, ACCT_DIM, ACTIVE_HOLDINGS], f"""  SELECT h.d, h.customer_id, count(DISTINCT h.product_code) AS n_products,
         {cust_cols('h.d', 'p')}
  FROM active_holdings h
  {cust_join('h.customer_id', 'h.d', 'p')}
  GROUP BY h.d, h.customer_id, pa.province_code, ps.segment, py.years""", CUST_DIMS,
    "count(*) FILTER (WHERE s.n_products >= 2)", R15_CUST, "s.n_products >= 2")
R["M52"] = simple([LOAN_DIM, ACCT_DIM, ACTIVE_HOLDINGS], f"""  SELECT h.d, h.customer_id, count(DISTINCT h.product_code) AS n_products,
         {cust_cols('h.d', 'p')}
  FROM active_holdings h
  {cust_join('h.customer_id', 'h.d', 'p')}
  GROUP BY h.d, h.customer_id, pa.province_code, ps.segment, py.years""", CUST_DIMS,
    "sum(s.n_products)::numeric / count(*)", R15_CUST)
R["M53"] = simple([LOAN_DIM], """  SELECT s.snapshot_date AS d, lb.customer_id, hm.household_id
  FROM loan_balance_snapshots s
  JOIN loan_dim ld ON ld.loan_id = s.loan_id
  JOIN loan_borrowers lb ON lb.loan_id = s.loan_id
  JOIN household_members hm ON hm.customer_id = lb.customer_id  -- R22: membership valid on the snapshot date
       AND hm.valid_from <= s.snapshot_date AND (hm.valid_to IS NULL OR hm.valid_to > s.snapshot_date)
  WHERE s.balance > 0""", [], "count(DISTINCT s.household_id)", R15_CUST)

# ---------------------------------------------------------------- service and marketing
CALL_BASE = f"""  SELECT sc.call_ts::date AS d, sc.call_id, sc.customer_id, sc.reason_code,
         sc.handled_by_branch_id AS branch_id,
         {cust_cols('sc.call_ts::date', 'p')}
  FROM support_calls sc
  {cust_join('sc.customer_id', 'sc.call_ts::date', 'p')}
  WHERE pc.email NOT LIKE '%@test.harbourline.ca'  -- R3"""
R["M54"] = simple([], CALL_BASE, CUST_DIMS + ["branch_id", "reason_code"], "count(*)", R15_CUST)
R["M55"] = build([LOAN_DIM, ACCT_DIM, ACTIVE_HOLDINGS], f"""  SELECT sc.call_ts::date AS d, 'call' AS part, sc.customer_id,
         {cust_cols('sc.call_ts::date', 'p')}
  FROM support_calls sc
  {cust_join('sc.customer_id', 'sc.call_ts::date', 'p')}
  WHERE pc.email NOT LIKE '%@test.harbourline.ca'  -- R3
  UNION ALL
  SELECT h.d, 'active_customer', h.customer_id,
         {cust_cols('h.d', 'q')}
  FROM (SELECT DISTINCT d, customer_id FROM active_holdings) h
  {cust_join('h.customer_id', 'h.d', 'q')}""", CUST_DIMS, """  SELECT s.period, s.dim_value,
         1000.0 * count(*) FILTER (WHERE s.part = 'call')
           / NULLIF(count(DISTINCT s.customer_id) FILTER (WHERE s.part = 'active_customer'), 0) AS value
  FROM scoped s
  GROUP BY 1, 2""", r15_cte(R15_CUST, "s.part = 'active_customer'"))

COMPLAINT_DIMS = CUST_DIMS + ["category"]


def complaint_base(dcol, where="TRUE"):
    return f"""  SELECT {dcol} AS d, cp.complaint_id, cp.customer_id, cp.category, cp.opened_date, cp.resolved_date,
         {cust_cols(dcol, 'p')}
  FROM complaints cp
  {cust_join('cp.customer_id', dcol, 'p')}
  WHERE pc.email NOT LIKE '%@test.harbourline.ca'  -- R3
    AND {where}"""


R["M56"] = simple([], complaint_base("cp.opened_date"), COMPLAINT_DIMS, "count(*)", R15_CUST)
R["M57"] = simple([], complaint_base("cp.resolved_date", "cp.resolved_date IS NOT NULL"), COMPLAINT_DIMS,
                  "100.0 * count(*) FILTER (WHERE s.resolved_date - s.opened_date <= 15) / count(*)", R15_CUST)

CONTACT_BASE = f"""  SELECT cc.contact_date AS d, cc.contact_id, cc.customer_id, cc.responded,
         cc.campaign_id, cg.channel AS campaign_channel,
         EXISTS (SELECT 1 FROM marketing_consents mc  -- R19: a consent_given row valid on the contact date
                 WHERE mc.customer_id = cc.customer_id AND mc.consent_given
                   AND mc.valid_from <= cc.contact_date
                   AND (mc.valid_to IS NULL OR mc.valid_to > cc.contact_date)) AS consent_valid,
         {cust_cols('cc.contact_date', 'p')}
  FROM campaign_contacts cc
  JOIN campaigns cg ON cg.campaign_id = cc.campaign_id
  {cust_join('cc.customer_id', 'cc.contact_date', 'p')}
  WHERE pc.email NOT LIKE '%@test.harbourline.ca'  -- R3"""
CONTACT_DIMS = CUST_DIMS + ["campaign_id", "campaign_channel"]
R["M58"] = simple([], CONTACT_BASE, CONTACT_DIMS, "count(*)", R15_CUST, "s.consent_valid")
R["M59"] = simple([], CONTACT_BASE, CONTACT_DIMS, "100.0 * count(*) FILTER (WHERE s.responded) / count(*)",
                  R15_CUST, "s.consent_valid")
R["M60"] = simple([], CONTACT_BASE, CONTACT_DIMS, "count(*)", R15_CUST, "NOT s.consent_valid")

