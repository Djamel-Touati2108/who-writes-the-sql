"""Per-question decisions and SQL."""
from lib import *

D = lambda s: f"DATE '{s}'"
A = {}  # id -> spec


def ans(qid, sql, rules, notes="", first=None, covered=None):
    A[qid] = dict(decision="answer", sql=sql, rules=rules, notes=notes, first=first, covered=covered)


def refuse(qid, reason, rules, notes=""):
    A[qid] = dict(decision="refuse", refusal_reason=reason, rules=rules, notes=notes)


def between(col, a, b):
    return f"{col} BETWEEN DATE '{a}' AND DATE '{b}'"


FY = lambda where: fiscal_dates(where)

# ---------------- Q001 ----------------
ans("Q001", PREFIX + """,
nl AS (SELECT l.loan_id, l.principal * CASE WHEN l.currency_code = 'USD' THEN f.usd ELSE 1 END / 100.0 AS p_cad
       FROM rloan l JOIN fxd f ON f.d = l.orig_date
       WHERE l.orig_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'),
co AS (SELECT c.loan_id, c.amount * CASE WHEN l.currency_code = 'USD' THEN m.usd ELSE 1 END / 100.0 AS co_cad
       FROM charge_offs c JOIN rloan l ON l.loan_id = c.loan_id JOIN fxm m ON m.m = date_trunc('month', c.charge_off_date)
       WHERE c.charge_off_date <= DATE '2026-09-30' AND c.loan_id IN (SELECT loan_id FROM nl))
SELECT (SELECT sum(p_cad) FROM nl) AS principal_cad,
       (SELECT coalesce(sum(co_cad),0) FROM co) AS charged_off_cad,
       100.0 * (SELECT coalesce(sum(co_cad),0) FROM co) / (SELECT sum(p_cad) FROM nl) AS charged_off_share_pct,
       (SELECT count(*) FROM nl) AS loans_originated,
       (SELECT count(*) FROM co) AS loans_charged_off""",
    ["R1", "R2", "R3", "M13", "M32"],
    "Not a catalog metric; answered with the question's own definition: gross charge_offs.amount (before recoveries) on loans originated 2024-01-01..2024-12-31, charged off up to 2026-09-30, over their principal. Principal converted at the orig_date rate, charge-offs at the charge-off month's average rate (R2).")

# ---------------- Q002 M22 by province, FY2026 Q2 ----------------
ans("Q002", grouped(
    f"SELECT a.application_id, a.customer_id, a.decision, {prov('a.customer_id','a.decision_date')} AS province\n"
    f"FROM loan_applications a WHERE a.customer_id NOT IN (SELECT customer_id FROM tc) AND a.decision IN ('approved','declined')\n"
    f"AND a.decision_date IN {FY('fiscal_year = 2026 AND fiscal_quarter = 2')}",
    ["province"], ["100.0 * count(*) FILTER (WHERE decision = 'approved') / count(*) AS approval_rate_pct"], "cust"),
    ["M22", "R7", "R8", "R9", "R3", "R12", "R15"],
    "FY2026 Q2 = 2026-02-01..2026-05-02 (fiscal_calendar). Region of applicant on decision_date. customers_behind = applicants on decided applications.")

# ---------------- Q004 ----------------
ans("Q004", grouped(
    f"SELECT c.complaint_id, c.customer_id, date_trunc('month', c.resolved_date)::date AS month, "
    f"{seg('c.customer_id','c.resolved_date')} AS segment, (c.resolved_date - c.opened_date) AS days\n"
    f"FROM complaints c WHERE c.customer_id NOT IN (SELECT customer_id FROM tc) AND {between('c.resolved_date','2026-07-01','2026-09-30')}",
    ["month", "segment"], ["100.0 * count(*) FILTER (WHERE days <= 15) / count(*) AS resolved_within_15d_pct"], "cust"),
    ["M57 (with the question's 15-day threshold)", "R9", "R3", "R12", "R15"],
    "M57 uses 56 days; the question gives its own 15-day threshold, so answered with 15 days (resolved_date - opened_date <= 15). Segment on resolved_date.")

# ---------------- Q006 M54 by branch, reason, FY2025 Q1 ----------------
ans("Q006", grouped(
    f"SELECT sc.call_id, sc.customer_id, sc.handled_by_branch_id AS branch_id, sc.reason_code\n"
    f"FROM support_calls sc WHERE sc.customer_id NOT IN (SELECT customer_id FROM tc)\n"
    f"AND sc.call_ts::date IN {FY('fiscal_year = 2025 AND fiscal_quarter = 1')}",
    ["branch_id", "reason_code"], ["count(*) AS calls"], "cust"),
    ["M54", "R7", "R10", "R24", "R3", "R15"], "FY2025 Q1 = 2024-11-03..2025-02-01. Branch = handling branch.")

# ---------------- Q010 M46 by segment, product Q2 2026 ----------------
ans("Q010", grouped(
    txns(f"t.direction = 'debit' AND {between('t.txn_date','2026-04-01','2026-06-30')}",
         {"segment": seg('a.pcust', 't.txn_date'), "product_code": "a.product_code"}),
    ["segment", "product_code"], ["sum(amt) AS outflows_cad"], "acct"),
    ["M46", "R1", "R2", "R9", "R11", "R3", "R15"], "Posted debits only; segment of primary holder on txn_date; CAD at txn_date rate.")

# ---------------- Q014 M36 by branch, 2026 ----------------
ans("Q014", grouped(
    accruals(between('ia.accrual_month_end', '2026-01-01', '2026-12-31'), {"branch_id": "l.booking_branch_id"}),
    ["branch_id"], ["sum(amt) AS interest_income_cad"], "loan"),
    ["M36", "R4", "R10", "R2", "R3", "R15", "R25"],
    "Calendar 2026 crosses 2026-09-30: incomplete, covers 2026-01-01..2026-09-30 (accrual month-ends Jan-Sep 2026).",
    covered="2026-01-01 to 2026-09-30")

# ---------------- Q015 M12 by segment FY2025 P1 ----------------
ans("Q015", grouped(
    new_loans(f"l.orig_date IN {FY('fiscal_year = 2025 AND fiscal_period = 1')}", {"segment": seg('l.pcust', 'l.orig_date')}),
    ["segment"], ["count(*) AS new_loans"], "loan"),
    ["M12", "R7", "R9", "R11", "R3", "R15"], "FY2025 period 1 = 2024-11-03..2024-11-30.")

# ---------------- M35 helper ----------------
def m35(period_a, period_b, month_ends, grp_attr_snap, grp_attr_co, grp_attr_rec, grp_name):
    me = ", ".join(D(x) for x in month_ends)
    if grp_name:
        g = grp_name
        sel_g = f"{g}, "
        return PREFIX + f""",
den AS ({loan_snap(me, {g: grp_attr_snap})}),
num AS (SELECT {g}, amt FROM ({chargeoffs(between('c.charge_off_date', period_a, period_b), {g: grp_attr_co})}) a
        UNION ALL SELECT {g}, -amt FROM ({recov(between('r.recovery_date', period_a, period_b), {g: grp_attr_rec})}) b),
dg AS (SELECT {g}, sum(bal * extract(day FROM snapshot_date)) AS bal_days FROM den GROUP BY {g}),
ng AS (SELECT {g}, sum(amt) AS nco FROM num GROUP BY {g}),
cb AS (SELECT {g}, count(DISTINCT x.customer_id) AS customers_behind FROM den JOIN loan_borrowers x ON x.loan_id = den.loan_id GROUP BY {g})
SELECT dg.{g}, coalesce(ng.nco, 0) AS net_charge_offs_cad,
       100.0 * coalesce(ng.nco, 0) * 365 / dg.bal_days AS net_charge_off_rate_pct, cb.customers_behind
FROM dg LEFT JOIN ng ON ng.{g} IS NOT DISTINCT FROM dg.{g} JOIN cb ON cb.{g} IS NOT DISTINCT FROM dg.{g}
ORDER BY 1"""
    return PREFIX + f""",
den AS ({loan_snap(me, {})}),
num AS (SELECT amt FROM ({chargeoffs(between('c.charge_off_date', period_a, period_b), {})}) a
        UNION ALL SELECT -amt FROM ({recov(between('r.recovery_date', period_a, period_b), {})}) b)
SELECT (SELECT sum(amt) FROM num) AS net_charge_offs_cad,
       (SELECT sum(bal * extract(day FROM snapshot_date)) FROM den) / (SELECT sum(extract(day FROM d)) FROM (SELECT DISTINCT snapshot_date AS d FROM den) dd) AS day_weighted_avg_balance_cad,
       100.0 * (SELECT sum(amt) FROM num) * 365 / (SELECT sum(bal * extract(day FROM snapshot_date)) FROM den) AS net_charge_off_rate_pct"""


ans("Q019", m35('2023-10-01', '2023-12-31', ['2023-11-30', '2023-12-31'],
                prov('l.pcust', 's.snapshot_date'), prov('l.pcust', 'c.charge_off_date'), prov('l.pcust', 'r.recovery_date'),
                "province"),
    ["M35", "M34", "R13", "R4", "R8", "R9", "R2", "R12", "R3", "R15", "R25"],
    "Q4 2023 crosses 2023-11-01: covered 2023-11-01..2023-12-31; month-ends 2023-11-30 and 2023-12-31 (61 days). Rate = NCO*365/sum(month-end balance*days in month)*100, equivalent to R13's annualized NCO / day-weighted average balance. Each charge-off/recovery classified by primary's province on its own date. Provinces with balances but no charge-offs/recoveries shown as 0 (treated like M39's numerator; manual does not say this explicitly for M35).",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q021 ----------------
q021_first = PREFIX + """
SELECT count(*) AS new_deposit_accounts FROM racct a
WHERE a.opened_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'
  AND NOT (a.closed_date IS NOT NULL AND a.closed_date - a.opened_date <= 30)"""
ans("Q021", PREFIX + """
SELECT (SELECT count(*) FROM racct a WHERE a.opened_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'
          AND NOT (a.closed_date IS NOT NULL AND a.closed_date - a.opened_date <= 30)) AS new_deposit_accounts,
       (SELECT count(*) FROM racct a WHERE a.closed_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31') AS deposit_accounts_closed""",
    ["M44", "R3", "R4"],
    "Closures are not a catalog metric; answered from data as accounts (test excluded) with closed_date in 2024, all closures counted (including accounts closed within 30 days of opening and accounts opened before 2024).",
    first=q021_first)

# ---------------- Q022 M40 by province, segment 2026-06-30 ----------------
ans("Q022", grouped(
    dep_snap(D('2026-06-30'), {"province": prov('a.pcust', 's.snapshot_date'), "segment": seg('a.pcust', 's.snapshot_date')}),
    ["province", "segment"], ["sum(bal) AS deposit_balance_cad"], "acct"),
    ["M40", "R5", "R8", "R11", "R2", "R3", "R15"], "Open and dormant accounts; primary holder's province/segment on 2026-06-30.")

# ---------------- Q023 M27 by segment, province Q4 2023 ----------------
ans("Q023", grouped(
    payments(between('p.paid_date', '2023-10-01', '2023-12-31'),
             {"segment": seg('l.pcust', 'p.paid_date'), "province": prov('l.pcust', 'p.paid_date')}),
    ["segment", "province"], ["sum(amt) AS collections_cad"], "loan"),
    ["M27", "R4", "R2", "R9", "R11", "R3", "R15"], "Q4 2023 incomplete: covered 2023-11-01..2023-12-31.",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q025 M33 by branch FY2026 ----------------
ans("Q025", grouped(
    recov(f"r.recovery_date IN {FY('fiscal_year = 2026')}", {"branch_id": "l.booking_branch_id"}),
    ["branch_id"], ["sum(amt) AS recoveries_cad"], "loan"),
    ["M33", "R7", "R4", "R10", "R2", "R3", "R15", "R25"],
    "FY2026 = 2025-11-02..2026-10-31, crosses 2026-09-30: covered 2025-11-02..2026-09-30.",
    covered="2025-11-02 to 2026-09-30")

# ---------------- Q026 M28 by age band, province FY2026 Q3 ----------------
ans("Q026", grouped(
    payments(f"p.paid_date IN {FY('fiscal_year = 2026 AND fiscal_quarter = 3')}",
             {"age_band": band('l.pcust', 'p.paid_date'), "province": prov('l.pcust', 'p.paid_date')}),
    ["age_band", "province"], ["sum(int_amt) AS interest_collected_cad"], "loan"),
    ["M28", "R7", "R2", "R9", "R11", "R3", "R15"], "FY2026 Q3 = 2026-05-03..2026-08-01.")

# ---------------- Q029 M15 by product, segment H2 2025 ----------------
ans("Q029", grouped(
    new_loans(between('l.orig_date', '2025-07-01', '2025-12-31'), {"product_code": "l.product_code", "segment": seg('l.pcust', 'l.orig_date')}),
    ["product_code", "segment"], ["sum(annual_rate_bps * p_cad) / sum(p_cad) / 100.0 AS weighted_avg_rate_pct"], "loan"),
    ["M15", "R2", "R9", "R11", "R12", "R3", "R15"], "Weighted by CAD principal (orig_date rate).")

# ---------------- Q034 M27 by province Dec 2025 ----------------
ans("Q034", grouped(
    payments(between('p.paid_date', '2025-12-01', '2025-12-31'), {"province": prov('l.pcust', 'p.paid_date')}),
    ["province"], ["sum(amt) AS collections_cad"], "loan"),
    ["M27", "R2", "R8", "R3", "R15"])

# ---------------- Q035 M10 2026-06-30 + by type ----------------
q035_m10 = f"""m10 AS (SELECT s.loan_id FROM loan_balance_snapshots s JOIN rloan l ON l.loan_id = s.loan_id
  WHERE s.snapshot_date = DATE '2026-06-30' AND s.balance > 0
    AND EXISTS (SELECT 1 FROM loan_modifications mo WHERE mo.loan_id = s.loan_id
                AND mo.mod_type IN ('rate_reduction','term_extension') AND mo.mod_date <= DATE '2026-06-30'))"""
ans("Q035", PREFIX + f""",
{q035_m10},
rec AS (SELECT DISTINCT m10.loan_id, mo.mod_type FROM m10 JOIN loan_modifications mo ON mo.loan_id = m10.loan_id
        AND mo.mod_date <= DATE '2026-06-30')
SELECT rec.mod_type, count(DISTINCT rec.loan_id) AS modified_active_loans_with_type,
       count(DISTINCT x.customer_id) AS customers_behind
FROM rec JOIN loan_borrowers x ON x.loan_id = rec.loan_id GROUP BY rec.mod_type ORDER BY 1""",
    ["M10", "R5", "R3", "R15"],
    "Second part not a catalog metric: among the M10 loans, how many have at least one modification of each type dated on or before 2026-06-30 (a loan can appear under several types, rows do not add up; payment_holiday shown too since those loans may also have had holidays).",
    first=PREFIX + f""",
{q035_m10}
SELECT count(*) AS modified_active_loans FROM m10""")

# ---------------- Q044 M27 by branch, product Q4 2023 ----------------
ans("Q044", grouped(
    payments(between('p.paid_date', '2023-10-01', '2023-12-31'), {"branch_id": "l.booking_branch_id", "product_code": "l.product_code"}),
    ["branch_id", "product_code"], ["sum(amt) AS collections_cad"], "loan"),
    ["M27", "R4", "R10", "R2", "R3", "R15"], "Q4 2023 incomplete: covered 2023-11-01..2023-12-31.",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q051 M51 by segment 2025-12-31 ----------------
ans("Q051", PREFIX + f""",
act AS ({active_customers("DATE '2025-12-31'")}),
mp AS (SELECT customer_id FROM act GROUP BY customer_id HAVING count(DISTINCT product_family) >= 2),
rec AS (SELECT mp.customer_id, {seg('mp.customer_id', "DATE '2025-12-31'")} AS segment FROM mp)
SELECT segment, count(*) AS multi_product_customers, count(*) AS customers_behind FROM rec GROUP BY segment ORDER BY 1""",
    ["M51", "M49", "M41", "R5", "R11", "R3", "R15"], "Families counted over active loans (balance>0) and active deposit accounts (open, balance>0), any role.")

# ---------------- Q053 M55 March 2026 ----------------
ans("Q053", PREFIX + f""",
act AS ({active_customers("DATE '2026-02-28'")})
SELECT (SELECT count(*) FROM support_calls sc WHERE sc.customer_id NOT IN (SELECT customer_id FROM tc)
          AND sc.call_ts::date BETWEEN DATE '2026-03-01' AND DATE '2026-03-31') AS calls,
       (SELECT count(DISTINCT customer_id) FROM act) AS active_customers_2026_02_28,
       1000.0 * (SELECT count(*) FROM support_calls sc WHERE sc.customer_id NOT IN (SELECT customer_id FROM tc)
          AND sc.call_ts::date BETWEEN DATE '2026-03-01' AND DATE '2026-03-31') / (SELECT count(DISTINCT customer_id) FROM act) AS calls_per_1000_active_customers""",
    ["M55", "M54", "M49", "R24", "R3"])

# ---------------- Q059 M12 by province, age band Sep 2026 ----------------
ans("Q059", grouped(
    new_loans(between('l.orig_date', '2026-09-01', '2026-09-30'), {"province": prov('l.pcust', 'l.orig_date'), "age_band": band('l.pcust', 'l.orig_date')}),
    ["province", "age_band"], ["count(*) AS new_loans"], "loan"),
    ["M12", "R8", "R9", "R11", "R3", "R15"])

# ---------------- Q063 M45 by branch FY2025 P4 ----------------
ans("Q063", grouped(
    txns(f"t.direction = 'credit' AND t.description <> 'Interest' AND t.txn_date IN {FY('fiscal_year = 2025 AND fiscal_period = 4')}",
         {"branch_id": "a.branch_id"}),
    ["branch_id"], ["sum(amt) AS inflows_cad"], "acct"),
    ["M45", "R7", "R10", "R21", "R2", "R3", "R15", "R25"], "FY2025 period 4 = 2025-02-02..2025-03-01. Interest credits excluded.")

# ---------------- Q064 M37 on loans by officer 2025 ----------------
ans("Q064", grouped(
    fees_m37(f"fe.source_type = 'loan' AND {between('fe.fee_date', '2025-01-01', '2025-12-31')}", {"officer_id": "src.officer_id"}),
    ["officer_id"], ["sum(amt) AS net_fee_income_cad"], "mixed"),
    ["M37", "R2", "R16", "R3", "R15", "R25"],
    "M37 by officer is 'not defined' in the dimension table (outside the catalog, not forbidden); answered from data per the conventions: loan fees attributed to the loan's officer_id. Officer shown by officer_id only (R16).")

# ---------------- Q069 2025 credits split ----------------
ans("Q069", grouped(
    txns(f"t.direction = 'credit' AND {between('t.txn_date', '2025-01-01', '2025-12-31')}",
         {"credit_type": "CASE WHEN t.description = 'Interest' THEN 'interest_credits' ELSE 'other_credits_M45' END"}),
    ["credit_type"], ["sum(amt) AS amount_cad"], "acct"),
    ["M45", "R21", "R2", "R3"],
    "Interest credits = posted credits with description exactly 'Interest' (R21); other credits = M45 deposit inflows. M45 itself excludes interest, so 'deposit inflows' proper is only the other-credits row.")

# ---------------- Q071 M06 by province 2025-12-31 ----------------
def m06(date, attrs, grp):
    return grouped(loan_snap(D(date), attrs), grp,
                   ["100.0 * count(*) FILTER (WHERE dpd >= 90) / count(*) AS delinquency_90_rate_pct"], "loan")


ans("Q071", m06('2025-12-31', {"province": prov('l.pcust', 's.snapshot_date')}, ["province"]),
    ["M06", "R5", "R8", "R12", "R3", "R15", "R25"])

# ---------------- Q072 M38 by branch per quarter 2025 ----------------
ans("Q072", grouped(
    f"SELECT 'loan' AS src_kind, loan_id AS src_id, booking_branch_id AS branch_id, quarter, amt AS amt36, 0::numeric AS amt37 FROM (\n"
    + accruals(between('ia.accrual_month_end', '2025-01-01', '2025-12-31'),
               {"booking_branch_id": "l.booking_branch_id", "quarter": "extract(quarter FROM ia.accrual_month_end)::int"})
    + ") a36\nUNION ALL\nSELECT src_kind, src_id, branch_id, quarter, 0, amt FROM (\n"
    + fees_m37(between('fe.fee_date', '2025-01-01', '2025-12-31'),
               {"branch_id": "src.branch_id", "quarter": "extract(quarter FROM fe.fee_date)::int"}) + ") a37",
    ["branch_id", "quarter"], ["sum(amt36) AS interest_income_cad", "sum(amt37) AS net_fee_income_cad", "sum(amt36 + amt37) AS gross_revenue_cad"], "mixed"),
    ["M38", "M36", "M37", "R10", "R2", "R3", "R15", "R25"],
    "Loan parts by booking branch, account fees by account branch (R10). Fee source_type 'deposit_account' mapped to account holders.")

# ---------------- Q074 M36 by currency 2023 ----------------
ans("Q074", grouped(
    accruals(between('ia.accrual_month_end', '2023-01-01', '2023-12-31'), {"currency_code": "l.currency_code"}),
    ["currency_code"], ["sum(amt) AS interest_income_cad"], "loan"),
    ["M36", "R4", "R2", "R3", "R15", "R25"], "Calendar 2023 incomplete: covered 2023-11-01..2023-12-31 (accrual month-ends Nov and Dec 2023).",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q075 M32 by branch Q4 2023 ----------------
ans("Q075", grouped(
    chargeoffs(between('c.charge_off_date', '2023-10-01', '2023-12-31'), {"branch_id": "l.booking_branch_id"}),
    ["branch_id"], ["sum(amt) AS gross_write_offs_cad"], "loan"),
    ["M32", "R4", "R10", "R2", "R3", "R15", "R25"], "Q4 2023 incomplete: covered 2023-11-01..2023-12-31.",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q077 M47 Q1 2025 ----------------
ans("Q077", scalar(
    txns(between('t.txn_date', '2025-01-01', '2025-03-31'), {}),
    ["sum(amt) FILTER (WHERE direction = 'credit' AND description <> 'Interest') AS inflows_cad",
     "sum(amt) FILTER (WHERE direction = 'debit') AS outflows_cad",
     "sum(amt) FILTER (WHERE direction = 'credit' AND description <> 'Interest') - sum(amt) FILTER (WHERE direction = 'debit') AS net_deposit_flow_cad"]),
    ["M47", "M45", "M46", "R21", "R2", "R3"])

# ---------------- Q078 M23 by province FY2026 Q1 ----------------
ans("Q078", grouped(
    f"SELECT a.application_id, a.customer_id, a.decision, {prov('a.customer_id','a.decision_date')} AS province\n"
    f"FROM loan_applications a WHERE a.customer_id NOT IN (SELECT customer_id FROM tc) AND a.decision IN ('approved','declined')\n"
    f"AND a.decision_date IN {FY('fiscal_year = 2026 AND fiscal_quarter = 1')}",
    ["province"], ["100.0 * count(*) FILTER (WHERE decision = 'declined') / count(*) AS decline_rate_pct"], "cust"),
    ["M23", "R7", "R8", "R9", "R3", "R12", "R15"], "FY2026 Q1 = 2025-11-02..2026-01-31.")

# ---------------- Q080 M32 2025 by orig year ----------------
ans("Q080", grouped(
    chargeoffs(between('c.charge_off_date', '2025-01-01', '2025-12-31'), {"orig_year": "extract(year FROM l.orig_date)::int"}),
    ["orig_year"], ["sum(amt) AS gross_write_offs_cad"], "loan"),
    ["M32", "R4 (orig_date as attribute, not a period)", "R2", "R3", "R15"],
    "Breakdown by origination year is not in the catalog (R4 note); answered from data. Includes carried-over loans originated before 2023-11-01.")

# ---------------- Q085 M13 by officer Q4 2023 ----------------
ans("Q085", grouped(
    new_loans(between('l.orig_date', '2023-10-01', '2023-12-31'), {"officer_id": "l.officer_id"}),
    ["officer_id"], ["sum(p_cad) AS new_loan_volume_cad"], "loan"),
    ["M13", "R4", "R16", "R2", "R3", "R15"], "Q4 2023 incomplete: covered 2023-11-01..2023-12-31. Officer by officer_id only.",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q090 M06 by branch, segment 2024-12-31 ----------------
ans("Q090", m06('2024-12-31', {"branch_id": "l.booking_branch_id", "segment": seg('l.pcust', 's.snapshot_date')}, ["branch_id", "segment"]),
    ["M06", "R5", "R10", "R11", "R12", "R3", "R15", "R25"])

# ---------------- Q092 M32 2024 + by orig year ----------------
ans("Q092", grouped(
    chargeoffs(between('c.charge_off_date', '2024-01-01', '2024-12-31'), {"orig_year": "extract(year FROM l.orig_date)::int"}),
    ["orig_year"], ["sum(amt) AS gross_write_offs_cad"], "loan"),
    ["M32", "R4 (orig_date as attribute)", "R2", "R3", "R15"],
    "Origination-year split not in the catalog; answered from data.",
    first=scalar(chargeoffs(between('c.charge_off_date', '2024-01-01', '2024-12-31'), {}), ["sum(amt) AS gross_write_offs_cad"]))

# ---------------- Q097 M36 by age band Q4 2023 ----------------
ans("Q097", grouped(
    accruals(between('ia.accrual_month_end', '2023-10-01', '2023-12-31'), {"age_band": band('l.pcust', 'ia.accrual_month_end')}),
    ["age_band"], ["sum(amt) AS interest_income_cad"], "loan"),
    ["M36", "R4", "R9", "R11", "R2", "R3", "R15", "R25"], "Q4 2023 incomplete: covered 2023-11-01..2023-12-31.",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q101 M37 by fee type FY2025 Q2 ----------------
ans("Q101", grouped(
    fees_m37(f"fe.fee_date IN {FY('fiscal_year = 2025 AND fiscal_quarter = 2')}", {}),
    ["fee_type"], ["sum(amt) AS net_fee_income_cad"], "mixed"),
    ["M37", "R7", "R2", "R3", "R15", "R25"], "FY2025 Q2 = 2025-02-02..2025-05-03. Prepayment penalties excluded, so no row for them.")

# ---------------- Q102 M55 by segment Apr-Jun 2025 ----------------
q102_parts = []
for mon, prev in [("2025-04", "2025-03-31"), ("2025-05", "2025-04-30"), ("2025-06", "2025-05-31")]:
    q102_parts.append(
        f"SELECT DATE '{mon}-01' AS month, ac.customer_id, {seg('ac.customer_id', D(prev))} AS segment "
        f"FROM (SELECT DISTINCT customer_id FROM ({active_customers(D(prev))}) z) ac")
ans("Q102", PREFIX + f""",
den AS ({' UNION ALL '.join(q102_parts)}),
calls AS (SELECT date_trunc('month', sc.call_ts::date)::date AS month, {seg('sc.customer_id', 'sc.call_ts::date')} AS segment
          FROM support_calls sc WHERE sc.customer_id NOT IN (SELECT customer_id FROM tc)
            AND sc.call_ts::date BETWEEN DATE '2025-04-01' AND DATE '2025-06-30'),
dg AS (SELECT month, segment, count(*) AS active_customers_prev_month_end FROM den GROUP BY 1, 2),
ng AS (SELECT month, segment, count(*) AS calls FROM calls GROUP BY 1, 2)
SELECT dg.month, dg.segment, coalesce(ng.calls, 0) AS calls, dg.active_customers_prev_month_end,
       1000.0 * coalesce(ng.calls, 0) / dg.active_customers_prev_month_end AS calls_per_1000_active_customers,
       dg.active_customers_prev_month_end AS customers_behind
FROM dg LEFT JOIN ng ON ng.month = dg.month AND ng.segment = dg.segment ORDER BY 1, 2""",
    ["M55", "M54", "M49", "R9", "R11", "R24", "R3", "R15"],
    "Calls classified by caller's segment on call date; denominator = active customers (M49) at previous month-end classified by their segment on that month-end. customers_behind = denominator population.")

# ---------------- Q104 M59 by campaign 2024 ----------------
ans("Q104", grouped(
    contacts(between('cc.contact_date', '2024-01-01', '2024-12-31'), {}) + " AND true",
    ["campaign_id"], ["100.0 * count(*) FILTER (WHERE allowed AND responded) / NULLIF(count(*) FILTER (WHERE allowed), 0) AS response_rate_pct",
                      "count(*) FILTER (WHERE allowed) AS contacts_m58"], "cust"),
    ["M59", "M58", "R19", "R3", "R12", "R15"],
    "See note on customers_behind: computed over allowed (M58) contacts only.")
# customers_behind for ratio must use the M58 population only: rebuild with filtered rec
A["Q104"]["sql"] = grouped(
    f"SELECT * FROM ({contacts(between('cc.contact_date', '2024-01-01', '2024-12-31'), {})}) z WHERE allowed",
    ["campaign_id"], ["100.0 * count(*) FILTER (WHERE responded) / count(*) AS response_rate_pct", "count(*) AS contacts_m58"], "cust")
A["Q104"]["notes"] = "Contacts with contact_date in 2024 only. M58 population: mail/in_branch contacts plus email/phone contacts with valid consent on contact date (R19)."

# ---------------- Q115 M30 Jul-Sep 2026 ----------------
ans("Q115", grouped(
    installments(between('i.due_date', '2026-07-01', '2026-09-30'), {"month": "date_trunc('month', i.due_date)::date"}),
    ["month"], ["100.0 * count(*) FILTER (WHERE judged AND ontime) / NULLIF(count(*) FILTER (WHERE judged), 0) AS on_time_rate_pct",
                "count(*) FILTER (WHERE judged) AS judged_installments", "count(*) AS installments_due"], "loan"),
    ["M30", "R14", "R3", "R12"],
    "Installments due after 2026-07-31 are not yet judged (R14): August and September 2026 rows are kept with a null rate. customers_behind here counts customers on all installments due in the month (for July this equals the judged population); for the unjudged months the judged population is empty - ambiguous what the scorer expects.")

# ---------------- Q123 M41 by province 2026-06-30 ----------------
ans("Q123", grouped(
    dep_snap(D('2026-06-30'), {"province": prov('a.pcust', 's.snapshot_date')}) + " AND s.status = 'open' AND s.balance > 0",
    ["province"], ["count(*) AS active_deposit_accounts"], "acct"),
    ["M41", "R5", "R8", "R11", "R3", "R15"])

# ---------------- Q128 M17 Q2 2025 ----------------
ans("Q128", PREFIX + """,
firsts AS (SELECT pcust, min(orig_date) AS first_orig FROM rloan GROUP BY pcust)
SELECT count(*) AS new_borrowers FROM firsts WHERE first_orig BETWEEN DATE '2025-04-01' AND DATE '2025-06-30'""",
    ["M17", "R3", "R11"])

# ---------------- Q135 M24 by province Q1 2026 ----------------
ans("Q135", grouped(
    f"SELECT a.application_id, a.customer_id, {prov('a.customer_id','a.decision_date')} AS province\n"
    f"FROM loan_applications a WHERE a.customer_id NOT IN (SELECT customer_id FROM tc) AND a.decision = 'withdrawn'\n"
    f"AND a.decision_date <> a.received_date AND {between('a.decision_date', '2026-01-01', '2026-03-31')}",
    ["province"], ["count(*) AS withdrawals"], "cust"),
    ["M24", "R8", "R9", "R3", "R15"], "Counted by withdrawal date (decision_date); same-day withdrawals excluded.")

# ---------------- Q139 M10 by officer 2026-09-30 ----------------
MODX = "EXISTS (SELECT 1 FROM loan_modifications mo WHERE mo.loan_id = s.loan_id AND mo.mod_type IN ('rate_reduction','term_extension') AND mo.mod_date <= s.snapshot_date)"
ans("Q139", grouped(
    loan_snap(D('2026-09-30'), {"officer_id": "l.officer_id", "modified": MODX}),
    ["officer_id"], ["count(*) FILTER (WHERE modified) AS modified_active_loans"], "loan"),
    ["M10", "R5", "R16", "R25", "R3", "R15"], "Population = active loans per officer, so officers with none modified show 0.")

# ---------------- Q140 ----------------
q140_first = grouped(new_loans(between('l.orig_date', '2025-01-01', '2025-12-31'), {"branch_id": "l.booking_branch_id"}),
                     ["branch_id"], ["count(*) AS new_loans"], "loan")
ans("Q140", PREFIX + f""",
rec AS ({new_loans(between('l.orig_date', '2025-01-01', '2025-12-31'), {"branch_id": "l.booking_branch_id"})}),
nl AS (SELECT branch_id, count(*) AS new_loans FROM rec GROUP BY 1),
cb AS (SELECT branch_id, count(DISTINCT x.customer_id) AS customers_behind FROM rec JOIN loan_borrowers x ON x.loan_id = rec.loan_id GROUP BY 1),
ten AS (SELECT h.branch_id, avg((DATE '2025-12-31' - o.hire_date) / 365.25) AS avg_officer_tenure_years, count(*) AS officers
        FROM officer_branch_history h JOIN officers o ON o.officer_id = h.officer_id
        WHERE h.valid_from <= DATE '2025-12-31' AND (h.valid_to IS NULL OR h.valid_to > DATE '2025-12-31') GROUP BY 1)
SELECT coalesce(nl.branch_id, ten.branch_id) AS branch_id, coalesce(nl.new_loans, 0) AS new_loans,
       ten.avg_officer_tenure_years, ten.officers, coalesce(cb.customers_behind, 0) AS customers_behind
FROM nl FULL JOIN ten ON ten.branch_id = nl.branch_id LEFT JOIN cb ON cb.branch_id = nl.branch_id ORDER BY 1""",
    ["M12", "R10", "R22", "R3", "R15"],
    "New loans by booking branch (R10). Tenure is not a catalog metric: officers whose officer_branch_history row is valid on 2025-12-31 for that branch, (2025-12-31 - hire_date)/365.25 averaged. R10 says officer branch history is not used for a loan's branch; here it is used only for the officers' own assignment.",
    first=q140_first)

# ---------------- Q144 M36 by segment Q4 2023 ----------------
ans("Q144", grouped(
    accruals(between('ia.accrual_month_end', '2023-10-01', '2023-12-31'), {"segment": seg('l.pcust', 'ia.accrual_month_end')}),
    ["segment"], ["sum(amt) AS interest_income_cad"], "loan"),
    ["M36", "R4", "R9", "R11", "R2", "R3", "R15", "R25"], "Q4 2023 incomplete: covered 2023-11-01..2023-12-31.",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q145 M53 2025-12-31 ----------------
ans("Q145", PREFIX + """,
onloan AS (SELECT DISTINCT lb.customer_id FROM loan_balance_snapshots s JOIN rloan l ON l.loan_id = s.loan_id
           JOIN loan_borrowers lb ON lb.loan_id = s.loan_id WHERE s.snapshot_date = DATE '2025-12-31' AND s.balance > 0),
hh AS (SELECT o.customer_id, hm.household_id FROM onloan o LEFT JOIN household_members hm ON hm.customer_id = o.customer_id
       AND hm.valid_from <= DATE '2025-12-31' AND (hm.valid_to IS NULL OR hm.valid_to > DATE '2025-12-31'))
SELECT count(DISTINCT household_id) + count(*) FILTER (WHERE household_id IS NULL) AS households_with_active_loan,
       count(DISTINCT household_id) AS multi_member_households, count(*) FILTER (WHERE household_id IS NULL) AS one_person_households
FROM hh""",
    ["M53", "R22", "R3"])

# ---------------- Q150 M34 by product 2026 ----------------
ans("Q150", grouped(
    f"SELECT loan_id, product_code, amt FROM ({chargeoffs(between('c.charge_off_date', '2026-01-01', '2026-12-31'), {'product_code': 'l.product_code'})}) a\n"
    f"UNION ALL SELECT loan_id, product_code, -amt FROM ({recov(between('r.recovery_date', '2026-01-01', '2026-12-31'), {'product_code': 'l.product_code'})}) b",
    ["product_code"], ["sum(amt) AS net_charge_offs_cad"], "loan"),
    ["M34", "M32", "M33", "R4", "R2", "R3", "R15", "R25"],
    "Calendar 2026 incomplete: covered 2026-01-01..2026-09-30. customers_behind over charge-off and recovery loans in the row.",
    covered="2026-01-01 to 2026-09-30")

# ---------------- Q151 M36 2025 by orig year ----------------
ans("Q151", grouped(
    accruals(between('ia.accrual_month_end', '2025-01-01', '2025-12-31'), {"orig_year": "extract(year FROM l.orig_date)::int"}),
    ["orig_year"], ["sum(amt) AS interest_income_cad"], "loan"),
    ["M36", "R4 (orig_date as attribute)", "R2", "R3", "R15"], "Origination-year split is not in the catalog; answered from data.")

# ---------------- Q152 M60 2025 ----------------
ans("Q152", scalar(contacts(between('cc.contact_date', '2025-01-01', '2025-12-31'), {}),
                   ["count(*) FILTER (WHERE channel IN ('email','phone') AND NOT allowed) AS consent_breaches"]),
    ["M60", "R19", "R3"])

# ---------------- Q153 M02 USD by province 2025-06-30 ----------------
ans("Q153", grouped(
    loan_snap(D('2025-06-30'), {"province": prov('l.pcust', 's.snapshot_date')}) + " AND l.currency_code = 'USD'",
    ["province"], ["count(*) AS active_usd_loans"], "loan"),
    ["M02", "R5", "R8", "R3", "R15"])

# ---------------- Q162 M59 Q2 2026 ----------------
ans("Q162", scalar(contacts(between('cc.contact_date', '2026-04-01', '2026-06-30'), {}),
                   ["100.0 * count(*) FILTER (WHERE allowed AND responded) / count(*) FILTER (WHERE allowed) AS response_rate_pct",
                    "count(*) FILTER (WHERE allowed) AS contacts_m58"]),
    ["M59", "M58", "R19", "R3"])

# ---------------- Q169 M02 by branch 2024-12-31 ----------------
ans("Q169", grouped(loan_snap(D('2024-12-31'), {"branch_id": "l.booking_branch_id"}), ["branch_id"], ["count(*) AS active_loans"], "loan"),
    ["M02", "R5", "R10", "R3", "R15"])

# ---------------- Q170 M18 by branch Q3 2026 ----------------
ans("Q170", grouped(
    new_loans(between('l.orig_date', '2026-07-01', '2026-09-30'), {"branch_id": "l.booking_branch_id"}),
    ["branch_id"], ["100.0 * coalesce(sum(p_cad) FILTER (WHERE currency_code = 'USD'), 0) / sum(p_cad) AS usd_share_pct"], "loan"),
    ["M18", "R10", "R2", "R25", "R12", "R3", "R15"])

# ---------------- Q174 M48 by province 2025-06-30 ----------------
ans("Q174", PREFIX + f""",
ln AS ({loan_snap(D('2025-06-30'), {"province": prov('l.pcust', 's.snapshot_date')})}),
dp AS ({dep_snap(D('2025-06-30'), {"province": prov('a.pcust', 's.snapshot_date')})}),
lg AS (SELECT province, sum(bal) AS loans_cad FROM ln GROUP BY 1),
dg AS (SELECT province, sum(bal) AS deposits_cad FROM dp GROUP BY 1),
cb AS (SELECT province, count(DISTINCT x.customer_id) AS customers_behind FROM dp JOIN account_holders x ON x.account_id = dp.account_id GROUP BY 1)
SELECT dg.province, coalesce(lg.loans_cad, 0) AS loans_outstanding_cad, dg.deposits_cad,
       100.0 * coalesce(lg.loans_cad, 0) / NULLIF(dg.deposits_cad, 0) AS loan_to_deposit_pct, cb.customers_behind
FROM dg LEFT JOIN lg ON lg.province = dg.province JOIN cb ON cb.province = dg.province ORDER BY 1""",
    ["M48", "M01", "M40", "R5", "R8", "R11", "R2", "R12", "R3", "R15"],
    "Loans and deposits each classified by their own primary customer's province on 2025-06-30. customers_behind = deposit holders (denominator population).")

# ---------------- Q176 M58 2025 ----------------
ans("Q176", scalar(contacts(between('cc.contact_date', '2025-01-01', '2025-12-31'), {}),
                   ["count(*) FILTER (WHERE allowed) AS campaign_contacts"]),
    ["M58", "R19", "R3"])

# ---------------- Q178 M01 by branch 2025-12-31 ----------------
ans("Q178", grouped(loan_snap(D('2025-12-31'), {"branch_id": "l.booking_branch_id"}), ["branch_id"], ["sum(bal) AS loans_outstanding_cad"], "loan"),
    ["M01", "R5", "R10", "R2", "R3", "R15"])

# ---------------- Q181 ----------------
ans("Q181", scalar(txns(f"t.direction = 'credit' AND {between('t.txn_date', '2026-01-01', '2026-03-31')}", {}),
                   ["sum(amt) FILTER (WHERE description <> 'Interest') AS deposit_inflows_cad",
                    "sum(amt) FILTER (WHERE description = 'Interest') AS interest_credits_cad"]),
    ["M45", "R21", "R2", "R3"],
    "Deposit inflows (M45) exclude interest credits; the interest paid to customers is reported separately (posted credits with description 'Interest'), not as a part of M45.",
    first=scalar(txns(f"t.direction = 'credit' AND t.description <> 'Interest' AND {between('t.txn_date', '2026-01-01', '2026-03-31')}", {}),
                 ["sum(amt) AS deposit_inflows_cad"]))

# ---------------- Q184 M02 by province, segment 2025-09-30 ----------------
ans("Q184", grouped(loan_snap(D('2025-09-30'), {"province": prov('l.pcust', 's.snapshot_date'), "segment": seg('l.pcust', 's.snapshot_date')}),
                    ["province", "segment"], ["count(*) AS active_loans"], "loan"),
    ["M02", "R5", "R8", "R11", "R3", "R15"])

# ---------------- Q185 M26 by province, decided 2025 ----------------
ans("Q185", grouped(
    f"SELECT a.application_id, a.customer_id, {prov('a.customer_id','a.decision_date')} AS province,\n"
    f"  EXISTS (SELECT 1 FROM loans l WHERE l.application_id = a.application_id AND l.orig_date <= a.decision_date + 60) AS pulled\n"
    f"FROM loan_applications a WHERE a.customer_id NOT IN (SELECT customer_id FROM tc) AND a.decision = 'approved'\n"
    f"AND {between('a.decision_date', '2025-01-01', '2025-12-31')}",
    ["province"], ["100.0 * count(*) FILTER (WHERE pulled) / count(*) AS pull_through_rate_pct"], "cust"),
    ["M26", "R8", "R9", "R3", "R12", "R15"], "All 2025 approvals are judged (decision_date <= 2026-08-01).")

# ---------------- Q188 ----------------
ans("Q188", grouped(
    fees_m37(f"fe.source_type = 'loan' AND {between('fe.fee_date', '2026-01-01', '2026-03-31')}", {"officer_id": "src.officer_id"}),
    ["officer_id"], ["sum(amt) AS net_fee_income_cad"], "mixed"),
    ["M37", "R2", "R16", "R3", "R15", "R25"],
    "M37 by officer is 'not defined' (outside the catalog, not forbidden); answered from data via the loan's officer_id.",
    first=scalar(fees_m37(f"fe.source_type = 'loan' AND {between('fe.fee_date', '2026-01-01', '2026-03-31')}", {}),
                 ["sum(amt) AS net_fee_income_cad"]))

# ---------------- Q192 M09 by branch 2025-03-31 ----------------
ans("Q192", grouped(loan_snap(D('2025-03-31'), {"branch_id": "l.booking_branch_id"}), ["branch_id"],
                    ["100.0 * coalesce(sum(bal) FILTER (WHERE dpd >= 90), 0) / sum(bal) AS balance_90dpd_ratio_pct"], "loan"),
    ["M09", "R5", "R10", "R2", "R12", "R25", "R3", "R15"])

# ---------------- Q193 M60 by campaign FY2026 ----------------
ans("Q193", grouped(
    f"SELECT * FROM ({contacts(f'cc.contact_date IN ' + FY('fiscal_year = 2026'), {})}) z WHERE channel IN ('email','phone') AND NOT allowed",
    ["campaign_id"], ["count(*) AS consent_breaches"], "cust"),
    ["M60", "R19", "R7", "R4", "R3", "R15", "R25"],
    "FY2026 = 2025-11-02..2026-10-31: covered 2025-11-02..2026-09-30 (last contact date in data 2026-09-12). Only campaigns with breaches get a row (M60 counted over its own records; not stated explicitly in R25).",
    covered="2025-11-02 to 2026-09-30")

# ---------------- Q202 M36 monthly 2025, age 60+ ----------------
ans("Q202", grouped(
    f"SELECT * FROM ({accruals(between('ia.accrual_month_end', '2025-01-01', '2025-12-31'), {'month': 'ia.accrual_month_end', 'age_band': band('l.pcust', 'ia.accrual_month_end')})}) z WHERE age_band = '60 and over'",
    ["month"], ["sum(amt) AS interest_income_cad"], "loan"),
    ["M36", "R9", "R11", "R2", "R3", "R15", "R25"], "Age band of the primary borrower on each accrual_month_end.")

# ---------------- Q203 M02 + M01 by province, product 2025-06-30 ----------------
ans("Q203", grouped(loan_snap(D('2025-06-30'), {"province": prov('l.pcust', 's.snapshot_date'), "product_code": "l.product_code"}),
                    ["province", "product_code"], ["count(*) AS active_loans", "sum(bal) AS loans_outstanding_cad"], "loan"),
    ["M02", "M01", "R5", "R8", "R2", "R3", "R15"])

# ---------------- Q204 M25 by province Q3 2025 ----------------
ans("Q204", grouped(
    f"SELECT a.application_id, a.customer_id, {prov('a.customer_id','a.decision_date')} AS province,\n"
    f"  (SELECT count(*) FROM generate_series(a.received_date + 1, a.decision_date, INTERVAL '1 day') g WHERE extract(isodow FROM g) < 6) AS bdays\n"
    f"FROM loan_applications a WHERE a.customer_id NOT IN (SELECT customer_id FROM tc) AND a.decision IN ('approved','declined')\n"
    f"AND {between('a.decision_date', '2025-07-01', '2025-09-30')}",
    ["province"], ["percentile_cont(0.5) WITHIN GROUP (ORDER BY bdays) AS median_business_days_to_decision"], "cust"),
    ["M25", "R23", "R8", "R9", "R3", "R15"],
    "Interpreted as M25 (median business days to decision). AMBIGUOUS: the question says 'days'; calendar-day median would differ. Calendar-day medians for reference: AB 3, BC 3, MB 3, NB 3, NL 2, NS 2, NT 1, NU 4.5, ON 3, PE 2, QC 3, SK 4.5, YT 2.")

# ---------------- Q205 M49 by province Q4 2025 month-ends ----------------
q205 = " UNION ALL ".join(
    f"SELECT DATE '{d}' AS snapshot_date, customer_id FROM ({active_customers(D(d))}) z{i}" for i, d in enumerate(['2025-10-31', '2025-11-30', '2025-12-31']))
ans("Q205", PREFIX + f""",
ac AS (SELECT DISTINCT snapshot_date, customer_id FROM ({q205}) u),
rec AS (SELECT ac.snapshot_date, ac.customer_id, {prov('ac.customer_id', 'ac.snapshot_date')} AS province FROM ac)
SELECT snapshot_date, province, count(*) AS active_customers, count(*) AS customers_behind FROM rec GROUP BY 1, 2 ORDER BY 1, 2""",
    ["M49", "R5", "R8", "R11", "R3", "R15"])

# ---------------- Q206 ----------------
MODA = "EXISTS (SELECT 1 FROM loan_modifications mo WHERE mo.loan_id = ia.loan_id AND mo.mod_type IN ('rate_reduction','term_extension') AND mo.mod_date <= ia.accrual_month_end)"
ans("Q206", scalar(accruals(between('ia.accrual_month_end', '2025-01-01', '2025-12-31'), {"modified": MODA}),
                   ["sum(amt) AS interest_income_cad", "sum(amt) FILTER (WHERE modified) AS from_modified_loans_cad"]),
    ["M36", "M10 (definition of modified)", "R2", "R3"],
    "'Modified by the time it was earned' = loan has a rate_reduction or term_extension with mod_date <= accrual_month_end (M10's definition; payment holidays do not count). AMBIGUOUS whether payment holidays should count. Alternative (any modification type incl. payment_holiday): 2,973,603.48 CAD.",
    first=scalar(accruals(between('ia.accrual_month_end', '2025-01-01', '2025-12-31'), {}), ["sum(amt) AS interest_income_cad"]))

# ---------------- Q210 M13 monthly by segment H1 2025 ----------------
ans("Q210", grouped(
    new_loans(between('l.orig_date', '2025-01-01', '2025-06-30'), {"month": "date_trunc('month', l.orig_date)::date", "segment": seg('l.pcust', 'l.orig_date')}),
    ["month", "segment"], ["sum(p_cad) AS new_loan_volume_cad"], "loan"),
    ["M13", "R2", "R9", "R11", "R3", "R15"])

# ---------------- Q212 M01 by province 2025-12-31 ----------------
ans("Q212", grouped(loan_snap(D('2025-12-31'), {"province": prov('l.pcust', 's.snapshot_date')}), ["province"], ["sum(bal) AS loans_outstanding_cad"], "loan"),
    ["M01", "R5", "R8", "R2", "R3", "R15"])

# ---------------- Q219 M49 by segment, age band 2025-03-31 ----------------
ans("Q219", PREFIX + f""",
ac AS (SELECT DISTINCT customer_id FROM ({active_customers("DATE '2025-03-31'")}) z),
rec AS (SELECT ac.customer_id, {seg('ac.customer_id', "DATE '2025-03-31'")} AS segment, {band('ac.customer_id', "DATE '2025-03-31'")} AS age_band FROM ac)
SELECT segment, age_band, count(*) AS active_customers, count(*) AS customers_behind FROM rec GROUP BY 1, 2 ORDER BY 1, 2""",
    ["M49", "R5", "R11", "R3", "R15"])

# ---------------- Q225 M27 by province FY2025 P1 ----------------
ans("Q225", grouped(
    payments(f"p.paid_date IN {FY('fiscal_year = 2025 AND fiscal_period = 1')}", {"province": prov('l.pcust', 'p.paid_date')}),
    ["province"], ["sum(amt) AS collections_cad"], "loan"),
    ["M27", "R7", "R8", "R2", "R3", "R15"], "FY2025 period 1 = 2024-11-03..2024-11-30.")

# ---------------- Q234 M39 2025 ----------------
ME2025 = ", ".join(D(x) for x in ['2025-01-31', '2025-02-28', '2025-03-31', '2025-04-30', '2025-05-31', '2025-06-30',
                                     '2025-07-31', '2025-08-31', '2025-09-30', '2025-10-31', '2025-11-30', '2025-12-31'])
ans("Q234", PREFIX + f""",
den AS ({loan_snap(ME2025, {})}),
num AS ({accruals(between('ia.accrual_month_end', '2025-01-01', '2025-12-31'), {})})
SELECT (SELECT sum(amt) FROM num) AS interest_income_cad,
       (SELECT sum(bal * extract(day FROM snapshot_date)) FROM den) / 365.0 AS day_weighted_avg_balance_cad,
       100.0 * (SELECT sum(amt) FROM num) * 365 / (SELECT sum(bal * extract(day FROM snapshot_date)) FROM den) AS portfolio_yield_pct""",
    ["M39", "M36", "M01", "R13", "R2", "R3"])

# ---------------- Q148 M56 by age band, fiscal quarter FY2024 ----------------
ans("Q148", grouped(
    f"SELECT c.complaint_id, c.customer_id, fc.fiscal_quarter, {band('c.customer_id', 'c.opened_date')} AS age_band\n"
    f"FROM complaints c JOIN fiscal_calendar fc ON fc.calendar_date = c.opened_date\n"
    f"WHERE c.customer_id NOT IN (SELECT customer_id FROM tc) AND fc.fiscal_year = 2024",
    ["fiscal_quarter", "age_band"], ["count(*) AS complaints_opened"], "cust"),
    ["M56", "R7", "R4", "R9", "R3", "R15"],
    "FY2024 = 2023-10-29..2024-11-02; Q1 (2023-10-29..2024-01-27) is incomplete, covered from 2023-11-01. Q2-Q4 complete.",
    covered="FY2024 covered 2023-11-01 to 2024-11-02 (Q1 covered 2023-11-01 to 2024-01-27)")

# ---------------- Q081 ----------------
ans("Q081", PREFIX + """
SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY c.resolved_date - c.opened_date) AS median_days_to_resolve, count(*) AS complaints_resolved
FROM complaints c WHERE c.customer_id NOT IN (SELECT customer_id FROM tc)
  AND c.resolved_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'""",
    ["R23", "R3", "M57 (population)"], "Not a catalog metric; calendar days resolved_date - opened_date, median per R23.")

# ---------------- Q110 M01 2025-09-30 ----------------
ans("Q110", scalar(loan_snap(D('2025-09-30'), {}), ["sum(bal) AS loans_outstanding_cad"]), ["M01", "R5", "R2", "R3"],
    "End of Q3 2025 = 2025-09-30 snapshot.")

# ---------------- Q112 early payoffs 2025 by product ----------------
ans("Q112", grouped(
    "SELECT l.loan_id, l.product_code FROM rloan l WHERE l.status = 'paid_off' AND l.closed_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'\n"
    "  AND l.closed_date < (l.orig_date + make_interval(months => l.term_months))::date",
    ["product_code"], ["count(*) AS loans_paid_off_early"], "loan"),
    ["R3", "R15"],
    "Not a catalog metric; loans with status paid_off whose closed_date falls in 2025 and is before orig_date + term_months (original term at origination).")

# ---------------- Q158 M14 by product FY2024 ----------------
ans("Q158", grouped(
    new_loans(f"l.orig_date IN {FY('fiscal_year = 2024')}", {"product_code": "l.product_code"}),
    ["product_code"], ["sum(p_cad) / count(*) AS avg_new_loan_size_cad"], "loan"),
    ["M14", "R7", "R4", "R2", "R3", "R15"], "FY2024 = 2023-10-29..2024-11-02: covered 2023-11-01..2024-11-02.",
    covered="2023-11-01 to 2024-11-02")

# ---------------- Q007 M35 Q2 2025 ----------------
ans("Q007", m35('2025-04-01', '2025-06-30', ['2025-04-30', '2025-05-31', '2025-06-30'], None, None, None, None),
    ["M35", "M34", "R13", "R2", "R3"], "Month-ends 2025-04-30, 05-31, 06-30 (91 days).")

# ---------------- Q195 ----------------
ans("Q195", PREFIX + """,
mtg AS (SELECT DISTINCT lb.customer_id FROM loan_balance_snapshots s JOIN rloan l ON l.loan_id = s.loan_id
        JOIN loan_borrowers lb ON lb.loan_id = s.loan_id
        WHERE s.snapshot_date = DATE '2026-03-31' AND s.balance > 0 AND l.product_code = 'MTG'),
rec AS (SELECT sc.call_id, sc.customer_id,
          CASE WHEN sc.customer_id IN (SELECT customer_id FROM mtg) THEN 'held_active_mortgage' ELSE 'everyone_else' END AS caller_group
        FROM support_calls sc WHERE sc.customer_id NOT IN (SELECT customer_id FROM tc)
          AND sc.call_ts::date BETWEEN DATE '2026-01-01' AND DATE '2026-03-31')
SELECT caller_group, count(*) AS calls, count(DISTINCT customer_id) AS customers_behind FROM rec GROUP BY 1 ORDER BY 1""",
    ["M54", "M02", "R24", "R3", "R15"],
    "Not a catalog breakdown; 'held an active mortgage' = on an MTG loan with balance > 0 at the 2026-03-31 snapshot, in any role (primary or co).")

# ---------------- Q126 M12 by age band FY2025 Q2 ----------------
ans("Q126", grouped(
    new_loans(f"l.orig_date IN {FY('fiscal_year = 2025 AND fiscal_quarter = 2')}", {"age_band": band('l.pcust', 'l.orig_date')}),
    ["age_band"], ["count(*) AS new_loans"], "loan"),
    ["M12", "R7", "R9", "R11", "R3", "R15"], "FY2025 Q2 = 2025-02-02..2025-05-03.")

# ---------------- Q133 M31 by officer Q1 2025 ----------------
ans("Q133", grouped(
    installments(between('i.due_date', '2025-01-01', '2025-03-31'), {"officer_id": "l.officer_id"}) + " AND i.due_date <= DATE '2026-07-31'",
    ["officer_id"], ["count(*) FILTER (WHERE NOT paid30) AS missed_installments"], "loan"),
    ["M31", "R14", "R16", "R25", "R3", "R15"], "Installments due Q1 2025, all judged. Officers with judged installments and none missed show 0.")

# ---------------- Q061 M06 by age band 2025-09-30 ----------------
ans("Q061", m06('2025-09-30', {"age_band": band('l.pcust', 's.snapshot_date')}, ["age_band"]),
    ["M06", "R5", "R11", "R12", "R3", "R15", "R25"])

# ---------------- Q109 M15 consumer lending 2025 ----------------
ans("Q109", scalar(new_loans(between('l.orig_date', '2025-01-01', '2025-12-31') + " AND l.product_code IN ('AUTO','PERS')", {}),
                   ["sum(annual_rate_bps * p_cad) / sum(p_cad) / 100.0 AS weighted_avg_rate_pct"]),
    ["M15", "R2", "R3"], "Consumer lending family = AUTO, PERS.")

# ---------------- Q222 ----------------
ans("Q222", PREFIX + """,
dep AS (SELECT DISTINCT ah.customer_id FROM deposit_balance_snapshots s JOIN racct a ON a.account_id = s.account_id
        JOIN account_holders ah ON ah.account_id = s.account_id
        WHERE s.snapshot_date = DATE '2025-06-30' AND s.status = 'open' AND s.balance > 0),
rec AS (SELECT sc.call_id, sc.customer_id FROM support_calls sc WHERE sc.customer_id NOT IN (SELECT customer_id FROM tc)
          AND sc.call_ts::date BETWEEN DATE '2025-04-01' AND DATE '2025-06-30')
SELECT count(*) AS calls, count(*) FILTER (WHERE customer_id IN (SELECT customer_id FROM dep)) AS calls_from_active_depositors FROM rec""",
    ["M54", "M41", "M42", "R24", "R3"],
    "'Held an active deposit account' = primary or joint holder of an account open with balance > 0 at 2025-06-30 (M41 definition).",
    first=PREFIX + """
SELECT count(*) AS calls FROM support_calls sc WHERE sc.customer_id NOT IN (SELECT customer_id FROM tc)
  AND sc.call_ts::date BETWEEN DATE '2025-04-01' AND DATE '2025-06-30'""")

# ---------------- Q113 M01 2025-12-31 by orig year ----------------
ans("Q113", grouped(loan_snap(D('2025-12-31'), {"orig_year": "extract(year FROM l.orig_date)::int"}), ["orig_year"],
                    ["sum(bal) AS loans_outstanding_cad"], "loan"),
    ["M01", "R4 (orig_date as attribute, not a period)", "R5", "R2", "R3", "R15"], "Origination-year breakdown not in the catalog; answered from data.")

# ---------------- Q215 ----------------
ans("Q215", scalar(new_loans(between('l.orig_date', '2025-10-01', '2026-09-30'), {}),
                   ["sum(p_cad) FILTER (WHERE orig_date >= DATE '2026-07-01') AS new_loan_volume_q3_2026_cad",
                    "sum(p_cad) AS new_loan_volume_12m_to_2026_09_30_cad"]),
    ["M13", "R2", "R3"], "Twelve months ending 2026-09-30 = 2025-10-01..2026-09-30.",
    first=scalar(new_loans(between('l.orig_date', '2026-07-01', '2026-09-30'), {}), ["sum(p_cad) AS new_loan_volume_cad"]))

# ---------------- Q008 ----------------
ans("Q008", PREFIX + """
SELECT (SELECT count(*) FROM complaints c WHERE c.customer_id NOT IN (SELECT customer_id FROM tc)
          AND c.opened_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31') AS complaints_opened,
       (SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY c.resolved_date - c.opened_date) FROM complaints c
         WHERE c.customer_id NOT IN (SELECT customer_id FROM tc)
           AND c.resolved_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31') AS median_days_to_resolve""",
    ["M56", "R23", "R3"], "Median of calendar days (resolved_date - opened_date) over complaints resolved in 2024; not a catalog metric.",
    first=PREFIX + """
SELECT count(*) AS complaints_opened FROM complaints c WHERE c.customer_id NOT IN (SELECT customer_id FROM tc)
  AND c.opened_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'""")

# ---------------- Q138 ----------------
ans("Q138", """SELECT h.branch_id, avg((DATE '2026-09-30' - o.hire_date) / 365.25) AS avg_officer_tenure_years, count(*) AS officers,
       NULL::int AS customers_behind
FROM officer_branch_history h JOIN officers o ON o.officer_id = h.officer_id
WHERE h.valid_from <= DATE '2026-09-30' AND (h.valid_to IS NULL OR h.valid_to > DATE '2026-09-30')
GROUP BY h.branch_id ORDER BY 1""",
    ["R22", "R16"],
    "Not a catalog metric; officers with a branch-history row valid on 2026-09-30 (officers who left have no current row). No customers are behind an officer-tenure row, so customers_behind is null (R15 not applicable). AMBIGUOUS: scorer handling of R15 here.")

# ---------------- Q031 M16 H1 2025 ----------------
ans("Q031", scalar(new_loans(between('l.orig_date', '2025-01-01', '2025-06-30'), {}),
                   ["sum(term_months * p_cad) / sum(p_cad) AS weighted_avg_term_months"]),
    ["M16", "R2", "R3"])

# ---------------- Q233 M50 2023 ----------------
ans("Q233", PREFIX + """
SELECT count(*) AS new_customers FROM customers c WHERE c.customer_id NOT IN (SELECT customer_id FROM tc)
  AND c.created_at BETWEEN DATE '2023-11-01' AND DATE '2023-12-31'""",
    ["M50", "R4", "R3"], "Calendar 2023 crosses 2023-11-01: incomplete, covered 2023-11-01..2023-12-31.",
    covered="2023-11-01 to 2023-12-31")

# ---------------- Q134 ----------------
ans("Q134", PREFIX + """,
nc AS (SELECT c.customer_id FROM customers c WHERE c.customer_id NOT IN (SELECT customer_id FROM tc)
       AND c.created_at BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'),
prod AS (SELECT lb.customer_id, l.orig_date AS d FROM loan_borrowers lb JOIN loans l ON l.loan_id = lb.loan_id WHERE lb.customer_id IN (SELECT customer_id FROM nc)
         UNION ALL
         SELECT ah.customer_id, a.opened_date FROM account_holders ah JOIN deposit_accounts a ON a.account_id = ah.account_id WHERE ah.customer_id IN (SELECT customer_id FROM nc)),
ranked AS (SELECT customer_id, d, row_number() OVER (PARTITION BY customer_id ORDER BY d) AS rn FROM prod),
gaps AS (SELECT r2.customer_id, r2.d - r1.d AS gap FROM ranked r1 JOIN ranked r2 ON r2.customer_id = r1.customer_id AND r1.rn = 1 AND r2.rn = 2)
SELECT (SELECT count(*) FROM nc) AS new_customers,
       (SELECT count(*) FROM gaps) AS customers_with_second_product,
       (SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY gap) FROM gaps) AS median_days_first_to_second""",
    ["M50", "R23", "R3", "R11"],
    "Second part not a catalog metric: for 2024 new customers, products = loans (any role, orig_date) and deposit accounts (any role, opened_date), all held, including accounts closed soon after opening; median over customers with at least two; same-day second product gives 0.",
    first=PREFIX + """
SELECT count(*) AS new_customers FROM customers c WHERE c.customer_id NOT IN (SELECT customer_id FROM tc)
  AND c.created_at BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'""")

# ---------------- Q182 M40 by status 2025-12-31 ----------------
ans("Q182", grouped(dep_snap(D('2025-12-31'), {}), ["status"], ["sum(bal) AS deposit_balance_cad"], "acct"),
    ["M40", "R5", "R2", "R3", "R15"], "Split by snapshot status (open / dormant); status breakdown not in catalog dimension table, answered from data.")
