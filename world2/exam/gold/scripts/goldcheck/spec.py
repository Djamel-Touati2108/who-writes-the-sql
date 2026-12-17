"""Registry and shared metric builders for the question specs."""
from lib import *  # noqa: F401,F403
from lib import with_lib, grouped, LSNAP, LORIG, LPAY, LINST, LCO, LREC, LACC, FEE, DSNAP, DTXN, DOPEN, APPS, \
    CALLS, COMPL, CONT, ACTCUST, RANGE, FISCAL, ON, MONTH, QUARTER

ANS = {}


def A(qid, sql, rules, notes="", first=None, covered=None):
    assert qid not in ANS, qid
    ANS[qid] = dict(id=qid, decision="answer", refusal_reason=None, sql=sql, first_part=first,
                    covered_dates=covered, rules_applied=rules, notes=notes)


def R(qid, reason, rules, notes=""):
    assert qid not in ANS, qid
    ANS[qid] = dict(id=qid, decision="refuse", refusal_reason=reason, sql=None, first_part=None,
                    covered_dates=None, rules_applied=rules, notes=notes)


# dimension shortcuts
BR = [("branch_id", "branch_id"), ("branch_name", "(SELECT bb.branch_name FROM branches bb WHERE bb.branch_id = base.branch_id)")]
OFF = [("officer_id", "officer_id"), ("officer_name", "(SELECT o.full_name FROM officers o WHERE o.officer_id = base.officer_id)")]
PROV = [("province", "province")]
SEGD = [("segment", "segment")]
AGED = [("age_band", "age_band")]
PROD = [("product_code", "product_code")]
FAM = [("product_family", "product_family")]
CCY = [("currency_code", "currency_code")]
SNAPD = [("snapshot_date", "d")]
MON = [("month", MONTH)]
QTR = [("quarter", QUARTER)]
FPER = [("fiscal_period", "(SELECT fc.fiscal_period FROM fiscal_calendar fc WHERE fc.calendar_date = base.d)")]
FQTR = [("fiscal_quarter", "(SELECT fc.fiscal_quarter FROM fiscal_calendar fc WHERE fc.calendar_date = base.d)")]

# measures
M01 = ("outstanding_balance_cad", "round(sum(bal), 2)")
M02 = ("active_loans", "count(*)")
M04 = ("avg_balance_per_active_loan_cad", "round(sum(bal) / count(*), 2)")
M05 = ("delinquency_30_rate_pct", "round(100.0 * count(*) FILTER (WHERE dpd >= 30) / count(*), 4)")
M06 = ("delinquency_90_rate_pct", "round(100.0 * count(*) FILTER (WHERE dpd >= 90) / count(*), 4)")
M07 = ("delinquent_30_balance_cad", "round(coalesce(sum(bal) FILTER (WHERE dpd >= 30), 0), 2)")
M08 = ("delinquent_90_balance_cad", "round(coalesce(sum(bal) FILTER (WHERE dpd >= 90), 0), 2)")
M09 = ("delinquent_90_balance_share_pct", "round(100.0 * coalesce(sum(bal) FILTER (WHERE dpd >= 90), 0) / sum(bal), 4)")
M10 = ("modified_active_loans", "count(*) FILTER (WHERE modified)")
M11 = ("secured_balance_share_pct", "round(100.0 * coalesce(sum(bal) FILTER (WHERE secured), 0) / sum(bal), 4)")
M12 = ("new_loans", "count(*)")
M13 = ("new_loan_volume_cad", "round(sum(principal_cad), 2)")
M14 = ("avg_new_loan_size_cad", "round(sum(principal_cad) / count(*), 2)")
M15 = ("weighted_avg_rate_pct", "round(sum(annual_rate_bps * principal_cad) / sum(principal_cad) / 100.0, 4)")
M16 = ("weighted_avg_term_months", "round(sum(term_months * principal_cad) / sum(principal_cad), 4)")
M18 = ("usd_share_of_new_volume_pct", "round(100.0 * coalesce(sum(principal_cad) FILTER (WHERE currency_code = 'USD'), 0) / sum(principal_cad), 4)")
M19 = ("applications_received", "count(*)")
M22 = ("approval_rate_pct", "round(100.0 * count(*) FILTER (WHERE decision = 'approved') / count(*), 4)")
M23 = ("decline_rate_pct", "round(100.0 * count(*) FILTER (WHERE decision = 'declined') / count(*), 4)")
M27 = ("collections_cad", "round(sum(amt), 2)")
M28 = ("interest_collected_cad", "round(sum(interest_amt), 2)")
M30 = ("on_time_rate_pct", "CASE WHEN count(*) FILTER (WHERE judged) = 0 THEN NULL ELSE round(100.0 * count(*) FILTER (WHERE judged AND ontime) / count(*) FILTER (WHERE judged), 4) END")
M31 = ("missed_installments", "CASE WHEN count(*) FILTER (WHERE judged) = 0 THEN NULL ELSE count(*) FILTER (WHERE judged AND missed) END")
AMT = lambda name: (name, "round(sum(amt), 2)")  # noqa: E731
M40 = ("deposit_balance_cad", "round(sum(bal), 2)")
M41 = ("active_deposit_accounts", "count(*) FILTER (WHERE active)")
M43 = ("avg_deposit_balance_cad", "round(sum(bal) FILTER (WHERE active) / count(*) FILTER (WHERE active), 2)")
M57 = ("resolved_within_15d_pct", "round(100.0 * count(*) FILTER (WHERE resolved_date - opened_date <= 15) / count(*), 4)")
M59 = ("response_rate_pct", "round(100.0 * count(*) FILTER (WHERE responded) / count(*), 4)")

DECIDED = "decision IN ('approved', 'declined')"


def custloan(w):
    """Active loans x borrowers (any role), customer classified by own attributes (R11) on snapshot date."""
    return f"""SELECT s.snapshot_date AS d, s.loan_id, b.customer_id, l.product_code, l.currency_code, r.province,
       {SEG('b.customer_id', 's.snapshot_date')} AS segment, {AGEB('c.birth_date', 's.snapshot_date')} AS age_band
  FROM loan_balance_snapshots s JOIN loans l USING (loan_id) JOIN lb b ON b.loan_id = s.loan_id
  JOIN customers c ON c.customer_id = b.customer_id JOIN reg r ON r.customer_id = b.customer_id
 WHERE s.balance > 0 AND ({w.format(d='s.snapshot_date')})"""


def custdep(w):
    """Active deposit accounts (open, balance > 0) x holders (any role)."""
    return f"""SELECT s.snapshot_date AS d, s.account_id, h.customer_id, a.product_code, r.province,
       {SEG('h.customer_id', 's.snapshot_date')} AS segment, {AGEB('c.birth_date', 's.snapshot_date')} AS age_band
  FROM deposit_balance_snapshots s JOIN deposit_accounts a USING (account_id) JOIN ah h ON h.account_id = s.account_id
  JOIN customers c ON c.customer_id = h.customer_id JOIN reg r ON r.customer_id = h.customer_id
 WHERE s.status = 'open' AND s.balance > 0 AND ({w.format(d='s.snapshot_date')})"""


def rate_avgbal(kind, w, dims, tdim=None):
    """M35 (kind='nco') or M39 (kind='yield') under R13.
    numerator: NCO (charge-offs minus recoveries, each converted on its own date) or interest accruals (M36).
    denominator: average M01 over the period's month-end snapshots within the data, every one counted
    (a snapshot where the group has no balance counts as zero).
    annualized: x 12 / n, n = number of month-end snapshots in the period that fall within the data.
    dims: list of (alias, expr) non-time dims; tdim: (alias, expr on d) or None."""
    alld = ([tdim] if tdim else []) + dims
    da = ", ".join(a for a, _ in alld)
    ds = ", ".join(f"{e} AS {a}" for a, e in alld)
    cols = "d, loan_id, src, product_code, product_family, currency_code, officer_id, branch_id, province"
    if kind == "nco":
        num_base = f"SELECT {cols}, amt FROM ({LCO(w)}) c UNION ALL SELECT {cols}, -amt FROM ({LREC(w)}) r"
        name, numname = "net_charge_off_rate_pct", "net_charge_offs_cad"
    else:
        num_base = f"SELECT {cols}, amt FROM ({LACC(w)}) a"
        name, numname = "portfolio_yield_pct", "interest_income_cad"
    talias, texpr = tdim if tdim else ("t_all", "'all'")
    g = lambda: (f" GROUP BY {da}" if alld else "")  # noqa: E731
    ctes = [
        ("snap", LSNAP(w)),
        ("numb", num_base),
        ("num", f"SELECT {ds + ', ' if alld else ''}sum(amt) AS num FROM numb base" + g()),
        ("den", f"SELECT {ds + ', ' if alld else ''}sum(bal) AS sbal FROM snap base" + g()),
        ("nper", f"SELECT {texpr} AS {talias}, count(DISTINCT d) AS n FROM (SELECT snapshot_date AS d FROM loan_balance_snapshots WHERE {w.format(d='snapshot_date')}) base GROUP BY 1"),
    ]
    if alld:
        ctes.append(("cb", f"SELECT {ds}, count(DISTINCT h.customer_id) AS customers_behind FROM snap base JOIN lb h ON h.loan_id = base.loan_id GROUP BY {da}"))
    on = lambda t: " AND ".join(f"{t}.{a} = den.{a}" for a, _ in alld) or "true"  # noqa: E731
    join_n = f"JOIN nper ON nper.{talias} = den.{talias}" if tdim else "CROSS JOIN nper"
    sel = (f"SELECT {''.join('den.' + a + ', ' for a, _ in alld)}round(coalesce(num.num, 0), 2) AS {numname}, "
           f"nper.n AS month_ends, round(den.sbal / nper.n, 2) AS avg_outstanding_balance_cad, "
           f"round(100.0 * coalesce(num.num, 0) / (den.sbal / nper.n) * 12 / nper.n, 4) AS {name}"
           + (", cb.customers_behind" if alld else "")
           + f" FROM den {join_n} LEFT JOIN num ON {on('num')}"
           + (f" LEFT JOIN cb ON {on('cb')}" if alld else "") + (f" ORDER BY {da}" if alld else ""))
    return with_lib(ctes, sel)


def fsql(base_sql, select, ctes_extra=None):
    """Free-form: base CTE + final select."""
    return with_lib([("base", base_sql)] + (ctes_extra or []), select)
