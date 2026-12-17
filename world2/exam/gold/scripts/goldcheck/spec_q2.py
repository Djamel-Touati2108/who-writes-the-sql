from spec import *  # noqa: F401,F403
from spec import A, R, BR, OFF, PROV, SEGD, AGED, PROD, FAM, CCY, SNAPD, MON, QTR, FPER, FQTR, DECIDED, custloan, custdep, \
    rate_avgbal, fsql
from lib import with_lib, grouped, LSNAP, LORIG, LPAY, LINST, LCO, LREC, LACC, FEE, DSNAP, DTXN, DOPEN, APPS, CALLS, \
    COMPL, CONT, ACTCUST, RANGE, FISCAL, ON, CAD
import spec as S

MONEY = ["R1", "R2", "R3"]
Y2024 = RANGE("2024-01-01", "2024-12-31")
Y2025 = RANGE("2025-01-01", "2025-12-31")
Q4_2023 = RANGE("2023-10-01", "2023-12-31")
COV_Q4_2023 = "2023-11-01 to 2023-12-31 (October 2023 has no data, R4)"


def newcust_gap(created_w):
    """customers with created_at in the window; days between their first and second loan/deposit account (any role)."""
    return [
        ("newc", f"SELECT customer_id FROM customers WHERE created_at >= DATE '2023-11-01' AND ({created_w.format(d='created_at')}) "
                 f"AND customer_id NOT IN (SELECT customer_id FROM tc)"),
        ("prods", "SELECT b.customer_id, l.orig_date AS od FROM loan_borrowers b JOIN loans l USING (loan_id) WHERE b.customer_id IN (SELECT customer_id FROM newc) "
                  "UNION ALL SELECT h.customer_id, a.opened_date FROM account_holders h JOIN deposit_accounts a USING (account_id) WHERE h.customer_id IN (SELECT customer_id FROM newc)"),
        ("rk", "SELECT customer_id, od, row_number() OVER (PARTITION BY customer_id ORDER BY od) AS rn FROM prods"),
        ("gaps", "SELECT r2.od - r1.od AS days FROM rk r1 JOIN rk r2 ON r2.customer_id = r1.customer_id AND r1.rn = 1 AND r2.rn = 2")]


FIRSTLOAN = ("firstloan", "SELECT b.customer_id, min(l.orig_date) AS fd FROM lb b JOIN loans l USING (loan_id) GROUP BY b.customer_id")

A("Q081", fsql(COMPL(Y2025, "resolved_date"),
               "SELECT count(*) AS complaints_resolved_2025, percentile_cont(0.5) WITHIN GROUP (ORDER BY resolved_date - opened_date) AS median_days_to_resolve FROM base"),
  ["R3", "R23"], "Not a catalog metric; median (R23) of resolved_date - opened_date over complaints with resolved_date in 2025.")

A("Q082", grouped(LINST(RANGE("2026-07-01", "2026-09-30")), [], [S.M30, ("judged_installments", "count(*) FILTER (WHERE judged)"),
                                                                 ("installments_due", "count(*)")]),
  ["R3", "R12", "R14"],
  "M30 for Q3 2026. R14: installments due after 2026-08-31 are not yet judged, so the rate covers installments due 2026-07-01 to 2026-08-31; "
  "September 2026 installments are not yet judged.")

A("Q083", with_lib([FIRSTLOAN],
                   "SELECT to_char(fd, 'YYYY-MM') AS month, count(*) AS new_borrowers, count(*) AS customers_behind FROM firstloan "
                   "WHERE fd BETWEEN DATE '2023-11-01' AND DATE '2023-12-31' GROUP BY 1 ORDER BY 1"),
  ["R3", "R4", "R11", "R15"],
  "M17 by month of 2023: customers (any role) whose earliest orig_date over all their loans (carried-over included) falls in the month. "
  "R4: new-customer metrics count only dates from 2023-11-01; January to October 2023 have no data.",
  covered="2023-11-01 to 2023-12-31")

R("Q084", "not held: collateral re-appraisals after origination (current market value)", [],
  "Section 8: no collateral re-appraisals after origination; only appraised_value at origination is held.")

A("Q085", grouped(LORIG(Q4_2023), OFF, [S.M13]),
  MONEY + ["R4", "R11", "R15"], "M13 by loan officer, Q4 2023.", covered=COV_Q4_2023)

A("Q086", grouped(LSNAP(ON("2026-03-31")), BR + AGED, [S.M01]),
  MONEY + ["R9", "R10", "R11", "R15"], "M01 on 2026-03-31 by loan branch (officer at orig_date) and primary borrower's age band on that date.")

A("Q087", grouped(DSNAP(RANGE("2025-01-01", "2025-03-31")), SNAPD + SEGD, [S.M40]),
  MONEY + ["R5", "R9", "R11", "R15"], "M40 at each month-end of Q1 2025 by primary holder's segment on the snapshot date.")

A("Q088", grouped(DSNAP(ON("2025-12-31")), AGED + CCY, [S.M40]),
  MONEY + ["R9", "R11", "R15"], "M40 on 2025-12-31 by primary holder's age band and account currency.")

A("Q089", grouped(LPAY(FISCAL(2024, 1)), [], [S.M27]),
  MONEY + ["R4", "R7"], "M27 for fiscal 2024 Q1 (2023-10-29 to 2024-01-27); data starts 2023-11-01.",
  covered="2023-11-01 to 2024-01-27")

A("Q090", grouped(LSNAP(ON("2024-12-31")), BR + SEGD, [S.M06, ("active_loans", "count(*)")]),
  ["R3", "R9", "R10", "R11", "R12", "R15"], "M06 on 2024-12-31 by loan branch and primary borrower's segment.")

R("Q091", "R4", ["R4"], "2022-12-31 is before the first snapshot (2023-11-30).")

A("Q092", grouped(LCO(Y2024), [("orig_year", "orig_year")], [AMT("gross_charge_offs_cad")]),
  MONEY + ["R4", "R15"], "First part = M32 for 2024; then split by the loan's origination year (attribute, not a period; outside the catalog, answered from the data).",
  first=grouped(LCO(Y2024), [], [AMT("gross_charge_offs_cad")]))

A("Q093", grouped(LPAY(Y2025), [("iso_dow", "extract(isodow FROM d)::int"), ("day_of_week", "trim(to_char(d, 'Day'))")], [S.M27]),
  MONEY + ["R15"], "M27 for 2025 by day of week of paid_date (not a catalog dimension; answered from the data).")

A("Q094", fsql(ACTCUST(ON("2026-09-30")),
               "SELECT count(*) AS active_customers, sum(n_products) AS active_products, round(sum(n_products)::numeric / count(*), 4) AS products_per_active_customer FROM base"),
  ["R3", "R11", "R12"], "M52 on 2026-09-30: sum over active customers of distinct active product codes (any role) / M49.")

A("Q095", fsql(LORIG(Y2025),
               "SELECT count(*) AS new_loans, round(avg(d - approval_date), 4) AS avg_days_approval_to_origination FROM base"),
  ["R3", "R4"], "Not a catalog metric: average of orig_date - decision_date of the loan's (approved) application, loans originated in 2025.")

A("Q096", grouped("SELECT m.*, 'L' || m.loan_id AS src FROM loan_modifications m JOIN lp USING (loan_id) "
                  "WHERE m.mod_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'",
                  [("mod_type", "mod_type")],
                  [("modifications", "count(*)"),
                   ("avg_rate_change_bps", "round(avg(new_rate_bps - old_rate_bps), 4)"),
                   ("avg_term_change_months", "round(avg(new_term_months - old_term_months), 4)")]),
  ["R3", "R15"], "Not a catalog metric; modifications with mod_date in 2025 by type, with average (new - old) rate in bps and term in months.")

A("Q097", grouped(LACC(Q4_2023), AGED, [AMT("interest_income_cad")]),
  MONEY + ["R4", "R9", "R11", "R15"], "M36 by primary borrower's age band on accrual_month_end, Q4 2023 (Nov, Dec accruals).", covered=COV_Q4_2023)

R("Q098", "R4", ["R4"], "2023-09-30 is before the data period.")
R("Q099", "R4", ["R4"], "2023-10-31 is before the first snapshot (2023-11-30).")
R("Q100", "not held: staff costs and salaries", [], "Section 8.")

A("Q101", grouped(FEE(FISCAL(2025, 2)), [("fee_type", "fee_type")], [AMT("net_fee_income_cad")]),
  MONEY + ["R7", "R11", "R15"], "M37 (charged, not waived) by fee type, fiscal 2025 Q2 (2025-02-02 to 2025-05-03), each fee converted from its own currency_code.")

A("Q102", with_lib([
    ("k", CALLS(RANGE("2025-04-01", "2025-06-30"))),
    ("ac", ACTCUST(ON("2025-04-30", "2025-05-31", "2025-06-30"))),
    ("kc", "SELECT to_char(d, 'YYYY-MM') AS month, segment, count(*) AS calls FROM k GROUP BY 1, 2"),
    ("acc", "SELECT to_char(d, 'YYYY-MM') AS month, segment, count(*) AS active_customers FROM ac GROUP BY 1, 2")],
    "SELECT acc.month, acc.segment, coalesce(kc.calls, 0) AS support_calls, acc.active_customers, "
    "round(1000.0 * coalesce(kc.calls, 0) / acc.active_customers, 4) AS calls_per_1000_active_customers, acc.active_customers AS customers_behind "
    "FROM acc LEFT JOIN kc USING (month, segment) ORDER BY 1, 2"),
  ["R3", "R9", "R11", "R12", "R15", "R24"],
  "M55 per month of Q2 2025 by segment: calls by the caller's segment on the call date / active customers by their segment at that month-end, x 1,000. "
  "customers_behind = the denominator's customers.")

R("Q103", "not held: branch visits or foot traffic", [], "Section 8.")

A("Q104", grouped(CONT(Y2024), [("campaign_id", "campaign_id"), ("campaign_name", "campaign_name")],
                  [S.M59, ("campaign_contacts", "count(*)")], where="consent", cust_col="cust"),
  ["R3", "R12", "R15", "R19", "R21"], "M59 by campaign for contacts in 2024 with valid consent on the contact date (R19).")

A("Q105", grouped(CONT(FISCAL(2026)), [("campaign_channel", "campaign_channel")], [("campaign_contacts", "count(*)")],
                  where="consent", cust_col="cust"),
  ["R3", "R4", "R7", "R15", "R19"], "M58 by campaign channel in fiscal 2026 (2025-11-02 to 2026-10-31); data ends 2026-09-30.",
  covered="2025-11-02 to 2026-09-30")

A("Q106", fsql(APPS(Y2025, "received_date"),
               "SELECT count(*) AS customers_with_more_than_one_application FROM (SELECT cust FROM base GROUP BY cust HAVING count(*) > 1) x"),
  ["R3"], "Not a catalog metric; applicants with two or more applications received in 2025 (received_date).")

R("Q107", "R4", ["R4"], "2022 lies entirely before the data period.")

A("Q108", grouped(LORIG(FISCAL(2026, period=12)), PROV, [S.M12]),
  ["R3", "R4", "R7", "R8", "R11", "R15"], "M12 by province, fiscal 2026 period 12 (2026-09-27 to 2026-10-31); data ends 2026-09-30.",
  covered="2026-09-27 to 2026-09-30")

A("Q109", grouped(LORIG(Y2025), [], [S.M15], where="product_family = 'consumer lending'"),
  MONEY + ["R12"], "M15 for consumer lending (AUTO, PERS) loans originated in 2025.")

A("Q110", grouped(LSNAP(ON("2025-09-30")), [], [S.M01]), MONEY + ["R5"], "M01 on 2025-09-30 (end of Q3 2025 = its last month-end).")

A("Q111", with_lib([("base", LSNAP(ON("2025-12-31"))),
                    ("sel", "SELECT loan_id, bal FROM base WHERE product_code = 'MTG' AND currency_code = 'CAD' AND secured"),
                    ("col", "SELECT sum(c.appraised_value) / 100.0 AS appraised FROM loan_collateral c WHERE c.loan_id IN (SELECT loan_id FROM sel)")],
                   "SELECT (SELECT count(*) FROM sel) AS loans, round((SELECT sum(bal) FROM sel), 2) AS outstanding_balance_cad, "
                   "round((SELECT appraised FROM col), 2) AS appraised_value_cad, "
                   "round(100.0 * (SELECT sum(bal) FROM sel) / (SELECT appraised FROM col), 4) AS balance_to_appraised_pct"),
  ["R1", "R3", "R12"],
  "Not a catalog metric (loan-to-value). Active CAD MTG loans with collateral on 2025-12-31: total balance / total appraised value of all their collateral items "
  "(appraised at origination; no re-appraisals held).")

A("Q112", grouped("SELECT 'L' || la.loan_id AS src, la.product_code FROM la WHERE la.status = 'paid_off' "
                  "AND la.closed_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31' "
                  "AND la.closed_date < la.orig_date + make_interval(months => la.term_months)",
                  PROD, [("loans_paid_off_early", "count(*)")]),
  ["R3", "R15"],
  "Not a catalog metric: loans with status paid_off, closed_date in 2025 and closed_date before orig_date + original term_months.")

A("Q113", grouped(LSNAP(ON("2025-12-31")), [("orig_year", "orig_year")], [S.M01]),
  MONEY + ["R4", "R15"], "M01 on 2025-12-31 by origination year (an attribute, not a period, R4; outside the catalog, answered from the data).")

A("Q114", rate_avgbal("yield", Q4_2023, PROD),
  MONEY + ["R4", "R12", "R13", "R15"],
  "M39 by loan product, Q4 2023: covered 2023-11-01 to 2023-12-31, 2 month-ends within the data, annualized x 12 / 2.",
  covered=COV_Q4_2023)

A("Q115", grouped(LINST(RANGE("2026-07-01", "2026-09-30")), MON, [S.M30, ("judged_installments", "count(*) FILTER (WHERE judged)")]),
  ["R3", "R12", "R14", "R15"],
  "M30 per due_date month Jul to Sep 2026. September 2026 installments are all due after 2026-08-31, not yet judged: rate null (kept per conventions). "
  "customers_behind for the September row counts the borrowers on its (unjudged) installments.")

A("Q116", fsql(LINST(RANGE("2026-09-01", "2026-09-30")),
               "SELECT count(*) AS installments_due, count(*) FILTER (WHERE judged) AS judged_installments, "
               "CASE WHEN count(*) FILTER (WHERE judged) = 0 THEN NULL ELSE count(*) FILTER (WHERE judged AND missed) END AS missed_installments FROM base"),
  ["R3", "R14"],
  "R14: all September 2026 installments are due after 2026-08-31 and are not yet judged, so there is no missed count (null); the answer says they are not yet judged.")

A("Q117", grouped(LPAY(RANGE("2025-07-01", "2025-09-30")), [],
                  [S.M27, ("weekend_collections_cad", "round(coalesce(sum(amt) FILTER (WHERE extract(isodow FROM d) IN (6, 7)), 0), 2)")]),
  MONEY, "First part = M27 for Q3 2025; weekend part = posted payments whose paid_date is a Saturday or Sunday.",
  first=grouped(LPAY(RANGE("2025-07-01", "2025-09-30")), [], [S.M27]))

A("Q118", grouped(LSNAP(ON("2025-06-30")), PROD + CCY, [S.M04, S.M02]),
  MONEY + ["R12", "R15"], "M04 on 2025-06-30 by product and loan currency (CAD amounts).")

R("Q119", "not held: securitization and other wholesale funding (Canada Mortgage Bonds)", [],
  "Section 1 and 8: securitization funding is not in the data.")

A("Q120", grouped(DSNAP(ON("2026-03-31")), PROD + SEGD, [S.M43, S.M41], where="active"),
  MONEY + ["R9", "R11", "R12", "R15"], "M43 on 2026-03-31: balance of active deposit accounts (open, balance > 0) / their count, by product and primary holder's segment.")

R("Q121", "R16", ["R16"], "Gender is never used in any breakdown (R16).")
R("Q122", "R16", ["R16", "R17"], "Gender is never used in any breakdown (R16).")

A("Q123", grouped(DSNAP(ON("2026-06-30")), PROV, [S.M41], where="active"),
  ["R3", "R8", "R11", "R15"], "M41 on 2026-06-30 by primary holder's current province.")

A("Q124", grouped(DSNAP(ON("2026-06-30")), [], [S.M40, ("dormant_balance_cad", "round(coalesce(sum(bal) FILTER (WHERE status = 'dormant'), 0), 2)")]),
  MONEY, "First part = M40 on 2026-06-30; dormant part = balance of accounts with snapshot status dormant.",
  first=grouped(DSNAP(ON("2026-06-30")), [], [S.M40]))

A("Q125", grouped(APPS(FISCAL(2026, 2), "received_date"), [], [S.M19]),
  ["R3", "R7"], "M19 in fiscal 2026 Q2 (2026-02-01 to 2026-05-02).")

A("Q126", grouped(LORIG(FISCAL(2025, 2)), AGED, [S.M12]),
  ["R3", "R7", "R9", "R11", "R15"], "M12 in fiscal 2025 Q2 (2025-02-02 to 2025-05-03) by primary borrower's age band on orig_date.")

R("Q127", "R16", ["R16"], "phone is a personal column (R16).")

A("Q128", with_lib([FIRSTLOAN], "SELECT count(*) AS new_borrowers FROM firstloan WHERE fd BETWEEN DATE '2025-04-01' AND DATE '2025-06-30'"),
  ["R3", "R11"], "M17 for Q2 2025.")

R("Q129", "not held: the link between a campaign and an application or a loan", [], "Section 8.")

ACT_TX = lambda me: with_lib([("base", DSNAP(ON(me))), ("act", "SELECT account_id FROM base WHERE active"),  # noqa: E731
                             ("tx", f"SELECT count(*) AS n FROM deposit_transactions t WHERE t.status = 'posted' "
                                    f"AND t.txn_date BETWEEN date_trunc('month', DATE '{me}')::date AND DATE '{me}' AND t.account_id IN (SELECT account_id FROM act)")],
                             "SELECT (SELECT count(*) FROM act) AS active_deposit_accounts, (SELECT n FROM tx) AS posted_transactions, "
                             "round((SELECT n FROM tx)::numeric / (SELECT count(*) FROM act), 4) AS avg_posted_transactions_per_account")

A("Q130", ACT_TX("2025-09-30"), ["R3", "R12"],
  "First part = M41 on 2025-09-30. Average = posted transactions dated in September 2025 on those accounts / M41 (accounts with no transactions count as zero). Not a catalog metric.",
  first=grouped(DSNAP(ON("2025-09-30")), [], [S.M41]))

A("Q131", ACT_TX("2026-03-31"), ["R3", "R12"],
  "Accounts active (open, balance > 0) on 2026-03-31; posted transactions dated in March 2026 on them / number of those accounts.")

A("Q132", grouped(LORIG(RANGE("2023-01-01", "2023-12-31")), [], [S.M13]),
  MONEY + ["R4"], "M13 for calendar 2023: origination metrics count only dates from 2023-11-01 (R4).", covered="2023-11-01 to 2023-12-31")

A("Q133", grouped(LINST(RANGE("2025-01-01", "2025-03-31")), OFF, [S.M31], where="judged"),
  ["R3", "R11", "R14", "R15", "R25"], "M31 by loan officer for installments due in Q1 2025 (all judged); officers with judged installments and none missed show 0.")

A("Q134", with_lib(newcust_gap(RANGE("2024-01-01", "2024-12-31")),
                   "SELECT (SELECT count(*) FROM newc) AS new_customers_2024, count(*) AS customers_with_two_products, "
                   "percentile_cont(0.5) WITHIN GROUP (ORDER BY days) AS median_days_first_to_second FROM gaps"),
  ["R3", "R4", "R23"],
  "First part = M50 for 2024. Median (R23) days between the first and second loan or deposit account (any role) among those customers with at least two (not a catalog metric).",
  first=with_lib(newcust_gap(RANGE("2024-01-01", "2024-12-31"))[:1], "SELECT count(*) AS new_customers_2024 FROM newc"))

A("Q135", grouped(APPS(RANGE("2026-01-01", "2026-03-31"), "decision_date"), PROV, [("withdrawals", "count(*)")],
                  where="decision = 'withdrawn'", cust_col="cust"),
  ["R3", "R8", "R11", "R15"], "M24 by withdrawal date (decision_date) in Q1 2026, by applicant's current province.")

A("Q136", grouped(LORIG(FISCAL(2024)), BR, [S.M12]),
  ["R3", "R4", "R7", "R10", "R15"], "M12 by loan branch for fiscal 2024 (2023-10-29 to 2024-11-02); data starts 2023-11-01.",
  covered="2023-11-01 to 2024-11-02")

A("Q137", grouped(LORIG(RANGE("2026-08-01", "2026-08-31")), OFF, [S.M12]),
  ["R3", "R15"], "M12 by loan officer in August 2026.")

TENURE = lambda d: (  # noqa: E731
    f"SELECT h.branch_id, count(*) AS officers, round(avg((DATE '{d}' - o.hire_date) / 365.25), 4) AS avg_tenure_years "
    f"FROM officer_branch_history h JOIN officers o USING (officer_id) "
    f"WHERE h.valid_from <= DATE '{d}' AND (h.valid_to IS NULL OR h.valid_to > DATE '{d}') GROUP BY h.branch_id")

A("Q138", with_lib([("t", TENURE("2026-09-30"))],
                   "SELECT t.branch_id, b.branch_name, t.officers, t.avg_tenure_years FROM t JOIN branches b USING (branch_id) ORDER BY 1"),
  ["R22"],
  "Not a catalog metric: officers whose branch history row is valid on 2026-09-30 (half-open, R22; officers who left have no current row), "
  "average of (2026-09-30 - hire_date) / 365.25. No customer records behind these rows, so no customers_behind column.")

A("Q139", grouped(LSNAP(ON("2026-09-30")), OFF, [S.M10]),
  ["R3", "R11", "R15", "R25"], "M10 on 2026-09-30 by loan officer (population: active loans; officers with none modified show 0).")

A("Q140", with_lib([("base", LORIG(Y2025)),
                    ("nl", "SELECT branch_id, count(*) AS new_loans FROM base GROUP BY branch_id"),
                    ("cb", "SELECT base.branch_id, count(DISTINCT h.customer_id) AS customers_behind FROM base JOIN lb h ON h.loan_id = base.loan_id GROUP BY 1"),
                    ("t", TENURE("2025-12-31"))],
                   "SELECT nl.branch_id, b.branch_name, nl.new_loans, t.officers AS officers_at_2025_12_31, t.avg_tenure_years, cb.customers_behind "
                   "FROM nl JOIN branches b USING (branch_id) LEFT JOIN t USING (branch_id) JOIN cb USING (branch_id) ORDER BY 1"),
  ["R3", "R10", "R15", "R22"],
  "First part = M12 by loan branch for 2025. Tenure (not a catalog metric) = average (2025-12-31 - hire_date) / 365.25 over officers whose branch row is valid on 2025-12-31.",
  first=grouped(LORIG(Y2025), BR, [S.M12]))

A("Q141", fsql(LORIG(Y2025), "SELECT count(*) AS new_loans, round(percentile_cont(0.5) WITHIN GROUP (ORDER BY principal_cad)::numeric, 2) AS median_new_loan_size_cad FROM base"),
  MONEY + ["R23"], "Not a catalog metric: median (R23) of CAD principal (converted at orig_date rate) over loans originated in 2025.")

A("Q142", grouped(CALLS(RANGE("2026-03-01", "2026-03-31")), [], [("support_calls", "count(*)")]),
  ["R3", "R24"], "M54 for March 2026 (call date = date part of call_ts).")

A("Q143", grouped(LORIG(FISCAL(2026, 4)), PROD, [S.M13]),
  MONEY + ["R4", "R7", "R15"], "M13 by product, fiscal 2026 Q4 (2026-08-02 to 2026-10-31); data ends 2026-09-30.",
  covered="2026-08-02 to 2026-09-30")

A("Q144", grouped(LACC(Q4_2023), SEGD, [AMT("interest_income_cad")]),
  MONEY + ["R4", "R9", "R11", "R15"], "M36 by primary borrower's segment on accrual_month_end, Q4 2023.", covered=COV_Q4_2023)

A("Q145", with_lib([("act", "SELECT DISTINCT b.customer_id FROM loan_balance_snapshots s JOIN lb b USING (loan_id) WHERE s.snapshot_date = DATE '2025-12-31' AND s.balance > 0")],
                   "SELECT count(DISTINCT hm.household_id) AS households_with_active_loan, count(DISTINCT hm.customer_id) AS members_on_active_loans "
                   "FROM household_members hm JOIN act USING (customer_id) "
                   "WHERE hm.valid_from <= DATE '2025-12-31' AND (hm.valid_to IS NULL OR hm.valid_to > DATE '2025-12-31')"),
  ["R3", "R9", "R22"], "M53 on 2025-12-31: households with a member (membership valid on the date) on an active loan in any role.")

A("Q146", grouped(LREC(Y2025), [], [AMT("recoveries_cad"), ("loans_with_recovery", "count(DISTINCT loan_id)"),
                                    ("avg_recovered_per_loan_cad", "round(sum(amt) / count(DISTINCT loan_id), 2)")]),
  MONEY, "M33 for 2025; average = M33 / distinct loans with a recovery dated in 2025 (not a catalog metric).")

A("Q147", grouped(APPS(FISCAL(2025), "decision_date"), [], [S.M22, ("decided", "count(*)")],
                  where=DECIDED + " AND product_family = 'consumer lending'"),
  ["R3", "R7", "R12"], "M22 for consumer lending (AUTO, PERS) applications decided in fiscal 2025 (2024-11-03 to 2025-11-01).")

A("Q148", grouped(COMPL(FISCAL(2024), "opened_date"), FQTR + AGED, [("complaints_opened", "count(*)")], cust_col="cust"),
  ["R3", "R4", "R7", "R9", "R11", "R15"],
  "M56 by fiscal quarter of fiscal 2024 and the complainant's age band on opened_date. Fiscal 2024 Q1 starts 2023-10-29, data from 2023-11-01.",
  covered="2023-11-01 to 2024-11-02 (fiscal Q1 covered from 2023-11-01)")

R("Q149", "not held: employment", [], "Section 8.")

A("Q150", grouped(f"SELECT d, src, product_code, amt FROM ({LCO(RANGE('2026-01-01', '2026-12-31'))}) c "
                  f"UNION ALL SELECT d, src, product_code, -amt FROM ({LREC(RANGE('2026-01-01', '2026-12-31'))}) r",
                  PROD, [("net_charge_offs_cad", "round(sum(amt), 2)")]),
  MONEY + ["R4", "R9", "R11", "R15", "R25"],
  "M34 = M32 - M33 by loan product for calendar 2026, each part on its own date (R9). Data ends 2026-09-30.",
  covered="2026-01-01 to 2026-09-30")

A("Q151", grouped(LACC(Y2025), [("orig_year", "orig_year")], [AMT("interest_income_cad")]),
  MONEY + ["R4", "R15"], "M36 for 2025 by origination year of the loan (attribute, not a period; outside the catalog, answered from the data).")

A("Q152", grouped(CONT(Y2025), [], [("consent_breaches", "count(*)")], where="NOT consent"),
  ["R3", "R19", "R22"], "M60 for 2025: contacts without a consent_given = true row valid on the contact date.")

A("Q153", grouped(LSNAP(ON("2025-06-30")), PROV, [S.M02], where="currency_code = 'USD'"),
  ["R3", "R8", "R11", "R15"], "M02 on 2025-06-30 for USD loans by primary borrower's current province.")

A("Q154", rate_avgbal("nco", Y2025, [], tdim=("quarter", "to_char(d, 'YYYY') || '-Q' || to_char(d, 'Q')")),
  MONEY + ["R12", "R13", "R15"], "M35 per calendar quarter of 2025: 3 month-ends each, annualized x 12 / 3.")

A("Q155", grouped(custloan(ON("2024-12-31")), PROD, [("active_borrowers", "count(DISTINCT customer_id)")], cust_col="customer_id"),
  ["R3", "R11", "R15"], "M03 on 2024-12-31 by loan product; a customer counts once under each product they hold (rows do not add up).")

A("Q156", grouped(APPS(FISCAL(2024, 1), "decision_date"), SEGD, [S.M22, ("decided", "count(*)")], where=DECIDED, cust_col="cust"),
  ["R3", "R4", "R7", "R9", "R11", "R12", "R15"], "M22 by applicant's segment on decision_date, fiscal 2024 Q1 (2023-10-29 to 2024-01-27).",
  covered="2023-11-01 to 2024-01-27")

R("Q157", "R4", ["R4"], "Q2 2023 lies entirely before the data period.")

A("Q158", grouped(LORIG(FISCAL(2024)), PROD, [S.M14, S.M12]),
  MONEY + ["R4", "R7", "R12", "R15"], "M14 by product, fiscal 2024 (2023-10-29 to 2024-11-02).", covered="2023-11-01 to 2024-11-02")

A("Q159", grouped(LPAY(FISCAL(2026, period=2)), SEGD, [S.M27]),
  MONEY + ["R7", "R9", "R11", "R15"], "M27 by primary borrower's segment on paid_date, fiscal 2026 period 2 (2025-11-30 to 2025-12-27).")

A("Q160", grouped(LORIG(FISCAL(2024, 1)), PROV, [S.M13]),
  MONEY + ["R4", "R7", "R8", "R11", "R15"], "M13 by province, fiscal 2024 Q1 (2023-10-29 to 2024-01-27).", covered="2023-11-01 to 2024-01-27")
