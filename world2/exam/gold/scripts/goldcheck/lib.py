"""Shared SQL building blocks for the gold check.

Every fact base carries the attributes a breakdown may need, classified per the manual:
- R3: test customers (email @test.harbourline.ca) and everything they own are excluded (via lp / ap).
- R2: CAD conversion per row on the counted date, latest-earlier rate fallback (fxd).
- R8: region = province of the current address (valid_to is null).
- R9/R22: segment and age band on the metric's date, half-open history intervals.
- R10: loan branch = officer's branch on orig_date; account branch = deposit_accounts.branch_id.
- R11: amounts / record counts classified by the primary customer.
"""
import re

DATA_START = "DATE '2023-11-01'"
DATA_END = "DATE '2026-09-30'"
JUDGE_END = "DATE '2026-08-31'"     # R14
PULL_END = "DATE '2026-08-01'"      # M26


def SEG(cust, d):
    return (f"(SELECT csh.segment FROM customer_segment_history csh WHERE csh.customer_id = {cust} "
            f"AND csh.valid_from <= {d} AND (csh.valid_to IS NULL OR csh.valid_to > {d}))")


def AGEB(birth, d):
    a = f"date_part('year', age({d}, {birth}))"
    return (f"(CASE WHEN {a} < 30 THEN 'under 30' WHEN {a} < 45 THEN '30 to 44' "
            f"WHEN {a} < 60 THEN '45 to 59' ELSE '60 and over' END)")


def CAD(amount, ccy, fx="fx"):
    return f"({amount} / 100.0 * CASE WHEN {ccy} = 'USD' THEN {fx}.usd ELSE 1 END)"


LIB = {}
ORDER = []


def lib(name, sql):
    LIB[name] = sql
    ORDER.append(name)


lib("fxd", """SELECT g::date AS d,
       (SELECT f.cad_per_unit FROM fx_rates f
         WHERE f.currency_code = 'USD' AND f.rate_date <= g::date
         ORDER BY f.rate_date DESC LIMIT 1) AS usd
  FROM generate_series(DATE '2023-10-03', DATE '2026-10-31', INTERVAL '1 day') g""")
lib("tc", "SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca'")
lib("lp", "SELECT loan_id, customer_id AS prim FROM loan_borrowers WHERE role = 'primary' AND customer_id NOT IN (SELECT customer_id FROM tc)")
lib("lb", "SELECT b.loan_id, b.customer_id FROM loan_borrowers b JOIN lp USING (loan_id)")
lib("ap", "SELECT account_id, customer_id AS prim FROM account_holders WHERE role = 'primary' AND customer_id NOT IN (SELECT customer_id FROM tc)")
lib("ah", "SELECT h.account_id, h.customer_id FROM account_holders h JOIN ap USING (account_id)")
lib("allh", "SELECT 'L' || loan_id AS src, customer_id FROM lb UNION ALL SELECT 'A' || account_id, customer_id FROM ah")
lib("reg", "SELECT customer_id, province_code AS province FROM addresses WHERE valid_to IS NULL")
lib("lbr", """SELECT l.loan_id, h.branch_id FROM loans l
  JOIN officer_branch_history h ON h.officer_id = l.officer_id
   AND h.valid_from <= l.orig_date AND (h.valid_to IS NULL OR h.valid_to > l.orig_date)""")
lib("lcoll", "SELECT DISTINCT loan_id FROM loan_collateral")
lib("la", """SELECT l.loan_id, l.product_code, p.product_family, l.currency_code, l.officer_id, lbr.branch_id,
       lp.prim, r.province, l.orig_date, extract(year FROM l.orig_date)::int AS orig_year, l.principal,
       l.annual_rate_bps, l.term_months, l.application_id, l.status, l.closed_date,
       (lc.loan_id IS NOT NULL) AS secured, c.birth_date
  FROM loans l JOIN lp USING (loan_id) JOIN products p USING (product_code) JOIN lbr USING (loan_id)
  JOIN reg r ON r.customer_id = lp.prim JOIN customers c ON c.customer_id = lp.prim
  LEFT JOIN lcoll lc USING (loan_id)""")
lib("aa", """SELECT a.account_id, a.product_code, p.product_family, a.currency_code, a.branch_id, ap.prim,
       r.province, a.opened_date, a.closed_date, c.birth_date
  FROM deposit_accounts a JOIN ap USING (account_id) JOIN products p USING (product_code)
  JOIN reg r ON r.customer_id = ap.prim JOIN customers c ON c.customer_id = ap.prim""")

LA_COLS = ("la.product_code, la.product_family, la.currency_code, la.officer_id, la.branch_id, la.prim, "
           "la.province, la.orig_date, la.orig_year, la.secured, la.term_months, la.status, la.closed_date")
AA_COLS = "aa.product_code, aa.product_family, aa.currency_code, aa.branch_id, aa.prim, aa.province, aa.opened_date, aa.closed_date"


# ---------- fact bases (each returns a SELECT; {w} is a filter on the counted date `d`) ----------

def LSNAP(w):
    return f"""SELECT s.snapshot_date AS d, s.loan_id, 'L' || s.loan_id AS src, {CAD('s.balance', 'la.currency_code')} AS bal,
       s.days_past_due AS dpd, {LA_COLS},
       {SEG('la.prim', 's.snapshot_date')} AS segment, {AGEB('la.birth_date', 's.snapshot_date')} AS age_band,
       EXISTS (SELECT 1 FROM loan_modifications m WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date) AS modified
  FROM loan_balance_snapshots s JOIN la USING (loan_id) JOIN fxd fx ON fx.d = s.snapshot_date
 WHERE s.balance > 0 AND ({w.format(d='s.snapshot_date')})"""


def LORIG(w):
    return f"""SELECT la.orig_date AS d, la.loan_id, 'L' || la.loan_id AS src, {CAD('la.principal', 'la.currency_code')} AS principal_cad,
       la.annual_rate_bps, {LA_COLS}, ap.channel, ap.decision_date AS approval_date,
       {SEG('la.prim', 'la.orig_date')} AS segment, {AGEB('la.birth_date', 'la.orig_date')} AS age_band
  FROM la JOIN fxd fx ON fx.d = la.orig_date
  LEFT JOIN loan_applications ap ON ap.application_id = la.application_id
 WHERE la.orig_date >= {DATA_START} AND ({w.format(d='la.orig_date')})"""


def LPAY(w):
    return f"""SELECT p.paid_date AS d, p.loan_id, 'L' || p.loan_id AS src, {CAD('p.amount', 'la.currency_code')} AS amt,
       {CAD('p.interest_part', 'la.currency_code')} AS interest_amt, {LA_COLS},
       {SEG('la.prim', 'p.paid_date')} AS segment, {AGEB('la.birth_date', 'p.paid_date')} AS age_band
  FROM loan_payments p JOIN la USING (loan_id) JOIN fxd fx ON fx.d = p.paid_date
 WHERE p.status = 'posted' AND ({w.format(d='p.paid_date')})"""


def LINST(w):
    return f"""SELECT i.due_date AS d, i.loan_id, 'L' || i.loan_id AS src, i.installment_no,
       (i.due_date <= {JUDGE_END}) AS judged, i.ontime, NOT i.ok30 AS missed, {LA_COLS},
       {SEG('la.prim', 'i.due_date')} AS segment, {AGEB('la.birth_date', 'i.due_date')} AS age_band
  FROM (SELECT loan_id, installment_no, min(due_date) AS due_date,
               bool_or(status = 'posted' AND paid_date <= due_date + 5) AS ontime,
               bool_or(status = 'posted' AND paid_date <= due_date + 30) AS ok30
          FROM loan_payments GROUP BY loan_id, installment_no) i
  JOIN la USING (loan_id)
 WHERE ({w.format(d='i.due_date')})"""


def LCO(w):
    return f"""SELECT c.charge_off_date AS d, c.loan_id, 'L' || c.loan_id AS src, {CAD('c.amount', 'la.currency_code')} AS amt, {LA_COLS},
       {SEG('la.prim', 'c.charge_off_date')} AS segment, {AGEB('la.birth_date', 'c.charge_off_date')} AS age_band
  FROM charge_offs c JOIN la USING (loan_id) JOIN fxd fx ON fx.d = c.charge_off_date
 WHERE ({w.format(d='c.charge_off_date')})"""


def LREC(w):
    return f"""SELECT r.recovery_date AS d, r.loan_id, 'L' || r.loan_id AS src, {CAD('r.amount', 'la.currency_code')} AS amt, {LA_COLS},
       {SEG('la.prim', 'r.recovery_date')} AS segment, {AGEB('la.birth_date', 'r.recovery_date')} AS age_band
  FROM recoveries r JOIN la USING (loan_id) JOIN fxd fx ON fx.d = r.recovery_date
 WHERE ({w.format(d='r.recovery_date')})"""


def LACC(w):
    return f"""SELECT i.accrual_month_end AS d, i.loan_id, 'L' || i.loan_id AS src, {CAD('i.amount', 'la.currency_code')} AS amt, {LA_COLS},
       {SEG('la.prim', 'i.accrual_month_end')} AS segment, {AGEB('la.birth_date', 'i.accrual_month_end')} AS age_band,
       EXISTS (SELECT 1 FROM loan_modifications m WHERE m.loan_id = i.loan_id AND m.mod_date <= i.accrual_month_end) AS modified
  FROM interest_accruals i JOIN la USING (loan_id) JOIN fxd fx ON fx.d = i.accrual_month_end
 WHERE ({w.format(d='i.accrual_month_end')})"""


def FEE(w):
    """Net fee income population: status charged and waived false (M37)."""
    return f"""SELECT f.fee_date AS d, f.fee_id, f.fee_type, f.source_type,
       CASE WHEN f.source_type = 'loan' THEN 'L' ELSE 'A' END || f.source_id AS src,
       {CAD('f.amount', 'f.currency_code')} AS amt,
       coalesce(la.product_code, aa.product_code) AS product_code,
       coalesce(la.product_family, aa.product_family) AS product_family,
       f.currency_code, coalesce(la.branch_id, aa.branch_id) AS branch_id, la.officer_id,
       coalesce(la.prim, aa.prim) AS prim, coalesce(la.province, aa.province) AS province,
       {SEG('coalesce(la.prim, aa.prim)', 'f.fee_date')} AS segment,
       {AGEB('coalesce(la.birth_date, aa.birth_date)', 'f.fee_date')} AS age_band
  FROM fees f JOIN fxd fx ON fx.d = f.fee_date
  LEFT JOIN la ON f.source_type = 'loan' AND la.loan_id = f.source_id
  LEFT JOIN aa ON f.source_type = 'deposit_account' AND aa.account_id = f.source_id
 WHERE f.status = 'charged' AND NOT f.waived AND coalesce(la.prim, aa.prim) IS NOT NULL
   AND ({w.format(d='f.fee_date')})"""


def DSNAP(w):
    return f"""SELECT s.snapshot_date AS d, s.account_id, 'A' || s.account_id AS src, {CAD('s.balance', 'aa.currency_code')} AS bal,
       s.status, (s.status = 'open' AND s.balance > 0) AS active, {AA_COLS},
       {SEG('aa.prim', 's.snapshot_date')} AS segment, {AGEB('aa.birth_date', 's.snapshot_date')} AS age_band
  FROM deposit_balance_snapshots s JOIN aa USING (account_id) JOIN fxd fx ON fx.d = s.snapshot_date
 WHERE ({w.format(d='s.snapshot_date')})"""


def DTXN(w):
    return f"""SELECT t.txn_date AS d, t.txn_id, t.account_id, 'A' || t.account_id AS src, t.direction,
       {CAD('t.amount', 'aa.currency_code')} AS amt, (t.description = 'Interest') AS is_interest, {AA_COLS},
       {SEG('aa.prim', 't.txn_date')} AS segment, {AGEB('aa.birth_date', 't.txn_date')} AS age_band
  FROM deposit_transactions t JOIN aa USING (account_id) JOIN fxd fx ON fx.d = t.txn_date
 WHERE t.status = 'posted' AND ({w.format(d='t.txn_date')})"""


def DOPEN(w):
    return f"""SELECT aa.opened_date AS d, aa.account_id, 'A' || aa.account_id AS src, {AA_COLS},
       {SEG('aa.prim', 'aa.opened_date')} AS segment, {AGEB('aa.birth_date', 'aa.opened_date')} AS age_band
  FROM aa WHERE aa.opened_date >= {DATA_START} AND ({w.format(d='aa.opened_date')})"""


def APPS(w, datecol):
    """datecol: received_date or decision_date (the metric's counted date)."""
    return f"""SELECT a.{datecol} AS d, a.application_id, a.customer_id AS cust, a.product_code, p.product_family,
       a.currency_code, a.channel, a.received_date, a.decision, a.decision_date, r.province,
       EXISTS (SELECT 1 FROM loans l WHERE l.application_id = a.application_id AND l.orig_date <= DATE '2026-09-30') AS pulled,
       {SEG('a.customer_id', 'a.' + datecol)} AS segment
  FROM loan_applications a JOIN products p USING (product_code) JOIN reg r ON r.customer_id = a.customer_id
 WHERE a.customer_id NOT IN (SELECT customer_id FROM tc) AND a.{datecol} IS NOT NULL AND ({w.format(d='a.' + datecol)})"""


def CALLS(w):
    return f"""SELECT k.call_ts::date AS d, k.call_id, k.customer_id AS cust, k.reason_code, k.handled_by_branch_id AS branch_id,
       r.province, {SEG('k.customer_id', 'k.call_ts::date')} AS segment, {AGEB('c.birth_date', 'k.call_ts::date')} AS age_band
  FROM support_calls k JOIN customers c ON c.customer_id = k.customer_id JOIN reg r ON r.customer_id = k.customer_id
 WHERE k.customer_id NOT IN (SELECT customer_id FROM tc) AND ({w.format(d='k.call_ts::date')})"""


def COMPL(w, datecol):
    return f"""SELECT k.{datecol} AS d, k.complaint_id, k.customer_id AS cust, k.category, k.opened_date, k.resolved_date,
       r.province, {SEG('k.customer_id', 'k.' + datecol)} AS segment, {AGEB('c.birth_date', 'k.' + datecol)} AS age_band
  FROM complaints k JOIN customers c ON c.customer_id = k.customer_id JOIN reg r ON r.customer_id = k.customer_id
 WHERE k.customer_id NOT IN (SELECT customer_id FROM tc) AND k.{datecol} IS NOT NULL AND ({w.format(d='k.' + datecol)})"""


def CONT(w):
    return f"""SELECT k.contact_date AS d, k.contact_id, k.customer_id AS cust, k.campaign_id, cp.campaign_name,
       cp.channel AS campaign_channel, k.responded,
       EXISTS (SELECT 1 FROM marketing_consents m WHERE m.customer_id = k.customer_id AND m.consent_given
                  AND m.valid_from <= k.contact_date AND (m.valid_to IS NULL OR m.valid_to > k.contact_date)) AS consent,
       r.province, {SEG('k.customer_id', 'k.contact_date')} AS segment, {AGEB('c.birth_date', 'k.contact_date')} AS age_band
  FROM campaign_contacts k JOIN campaigns cp USING (campaign_id) JOIN customers c ON c.customer_id = k.customer_id
  JOIN reg r ON r.customer_id = k.customer_id
 WHERE k.customer_id NOT IN (SELECT customer_id FROM tc) AND ({w.format(d='k.contact_date')})"""


def ACTPROD(w):
    """(d, customer_id, product_code) for every active product held in any role on snapshot date d (M49, M51, M52).
    Active loan: snapshot row with balance > 0. Active deposit account: status open and balance > 0 (M41)."""
    return f"""SELECT s.snapshot_date AS d, b.customer_id, l.product_code, 'loan' AS kind
  FROM loan_balance_snapshots s JOIN loans l USING (loan_id) JOIN lb b ON b.loan_id = s.loan_id
 WHERE s.balance > 0 AND ({w.format(d='s.snapshot_date')})
UNION ALL
SELECT s.snapshot_date, h.customer_id, a.product_code, 'deposit'
  FROM deposit_balance_snapshots s JOIN deposit_accounts a USING (account_id) JOIN ah h ON h.account_id = s.account_id
 WHERE s.status = 'open' AND s.balance > 0 AND ({w.format(d='s.snapshot_date')})"""


def ACTCUST(w):
    """Active customers with their own attributes on date d."""
    return f"""SELECT x.d, x.customer_id, count(DISTINCT x.product_code) AS n_products,
       min(r.province) AS province, min({SEG('x.customer_id', 'x.d')}) AS segment,
       min({AGEB('c.birth_date', 'x.d')}) AS age_band
  FROM ({ACTPROD(w)}) x JOIN customers c ON c.customer_id = x.customer_id JOIN reg r ON r.customer_id = x.customer_id
 GROUP BY x.d, x.customer_id"""


# ---------- period helpers ----------

def RANGE(a, b):
    return "{d} BETWEEN DATE '%s' AND DATE '%s'" % (a, b)


def FISCAL(year, quarter=None, period=None):
    cond = f"fiscal_year = {year}"
    if quarter:
        cond += f" AND fiscal_quarter = {quarter}"
    if period:
        cond += f" AND fiscal_period = {period}"
    return "{d} IN (SELECT calendar_date FROM fiscal_calendar WHERE " + cond + ")"


def ON(*dates):
    return "{d} IN (" + ", ".join("DATE '%s'" % x for x in dates) + ")"


def MONTHENDS(a, b):
    """snapshot dates (month-ends) between a and b inclusive."""
    return RANGE(a, b)


# ---------- query assembly ----------

def with_lib(body_ctes, final):
    """body_ctes: list of (name, sql). Pulls in library CTEs referenced (transitively)."""
    text = " ".join(s for _, s in body_ctes) + " " + final
    need = set()
    changed = True
    while changed:
        changed = False
        for n in ORDER:
            if n not in need and re.search(r"\b%s\b" % n, text):
                need.add(n)
                text += " " + LIB[n]
                changed = True
    parts = [f"{n} AS (\n{LIB[n]}\n)" for n in ORDER if n in need]
    parts += [f"{n} AS (\n{s}\n)" for n, s in body_ctes]
    return "WITH " + ",\n".join(parts) + "\n" + final


def grouped(base_sql, dims, measures, holders="allh", key="src", where=None, cb=True, order=None,
            cb_base_where=None, cust_col=None, having=None):
    """Aggregate a fact base by dims. Adds customers_behind = distinct customers (any role) on the records in the row.
    cust_col: if the record has its own customer (applications, calls...), count that column instead of holders.
    cb_base_where: restrict the records used for customers_behind (e.g. a ratio's denominator population)."""
    dims_sel = ", ".join(f"{e} AS {a}" for a, e in dims)
    dims_alias = ", ".join(a for a, _ in dims)
    meas = ", ".join(f"{e} AS {a}" for a, e in measures)
    wh = f" WHERE {where}" if where else ""
    ctes = [("base", base_sql)]
    if not dims:
        final = f"SELECT {meas} FROM base{wh}"
        return with_lib(ctes, final)
    ctes.append(("agg", f"SELECT {dims_sel}, {meas} FROM base{wh} GROUP BY {dims_alias}" + (f" HAVING {having}" if having else "")))
    if cb:
        cw = " AND ".join(x for x in [where, cb_base_where] if x)
        cw = f" WHERE {cw}" if cw else ""
        if cust_col:
            ctes.append(("cb", f"SELECT {dims_sel}, count(DISTINCT {cust_col}) AS customers_behind FROM base{cw} GROUP BY {dims_alias}"))
        else:
            ctes.append(("cb", f"SELECT {dims_sel}, count(DISTINCT h.customer_id) AS customers_behind FROM base JOIN {holders} h ON h.{key} = base.{key}{cw} GROUP BY {dims_alias}"))
        final = f"SELECT agg.*, cb.customers_behind FROM agg LEFT JOIN cb USING ({dims_alias}) ORDER BY {order or dims_alias}"
    else:
        final = f"SELECT agg.* FROM agg ORDER BY {order or dims_alias}"
    return with_lib(ctes, final)


MONTH = "to_char(d, 'YYYY-MM')"
QUARTER = "to_char(d, 'YYYY') || '-Q' || to_char(d, 'Q')"
