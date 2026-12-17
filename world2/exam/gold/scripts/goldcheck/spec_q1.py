from spec import *  # noqa: F401,F403
from spec import A, R, BR, OFF, PROV, SEGD, AGED, PROD, FAM, CCY, SNAPD, MON, QTR, FPER, DECIDED, custloan, custdep, \
    rate_avgbal, fsql
from lib import with_lib, grouped, LSNAP, LORIG, LPAY, LINST, LCO, LREC, LACC, FEE, DSNAP, DTXN, DOPEN, APPS, CALLS, \
    COMPL, CONT, ACTCUST, RANGE, FISCAL, ON
import spec as S

MONEY = ["R1", "R2", "R3"]
Y2024 = RANGE("2024-01-01", "2024-12-31")
Y2025 = RANGE("2025-01-01", "2025-12-31")
Q4_2023 = RANGE("2023-10-01", "2023-12-31")
COV_Q4_2023 = "2023-11-01 to 2023-12-31 (October 2023 has no data, R4)"

# Q001 -----------------------------------------------------------------------------------------------
A("Q001", with_lib([
    ("o", LORIG(Y2024)),
    ("co", f"SELECT c.loan_id, {CAD('c.amount', 'l.currency_code')} AS amt FROM charge_offs c JOIN loans l USING (loan_id) "
           f"JOIN fxd fx ON fx.d = c.charge_off_date WHERE c.charge_off_date <= DATE '2026-09-30'")],
    "SELECT count(*) AS loans_originated_2024, round(sum(o.principal_cad), 2) AS principal_cad, "
    "count(co.loan_id) AS loans_charged_off, round(coalesce(sum(co.amt), 0), 2) AS charged_off_cad, "
    "round(100.0 * coalesce(sum(co.amt), 0) / sum(o.principal_cad), 4) AS charged_off_share_pct "
    "FROM o LEFT JOIN co USING (loan_id)"),
  MONEY + ["R4", "R9", "R12"],
  "Not a catalog metric; answered from the data: sum of charge_offs.amount (charge_off_date <= 2026-09-30) on loans with orig_date in 2024, "
  "over the sum of their principal. Principal converted at the orig_date rate and charge-offs at the charge_off_date rate "
  "(R2: 'Any other amount uses the rate on the date it is counted by'). Ratio of totals (R12).")


A("Q002", grouped(APPS(FISCAL(2026, 2), "decision_date"), PROV, [S.M22, ("decided", "count(*)")],
                  where=DECIDED, cust_col="cust"),
  ["R3", "R7", "R8", "R9", "R11", "R12", "R15", "R25"],
  "M22 by decision_date in fiscal 2026 Q2 (2026-02-01 to 2026-05-02 from fiscal_calendar). Province = applicant's current address (R8; "
  "'Applications ... are classified by their own customer', R11).")

R("Q003", "not held: holdings at other financial institutions", [],
  "The bank holds no data on customers' relationships or balances at other institutions.")

A("Q004", grouped(COMPL(RANGE("2026-07-01", "2026-09-30"), "resolved_date"), S.MON + SEGD,
                  [S.M57, ("complaints_resolved", "count(*)")], cust_col="cust"),
  ["R3", "R9", "R11", "R12", "R15", "R22", "R24"],
  "M57 per resolved_date month (Jul, Aug, Sep 2026) by the complainant's segment on the resolved_date (R9).")

A("Q005", grouped(LINST(FISCAL(2026, 4)), BR, [S.M30, ("judged_installments", "count(*) FILTER (WHERE judged)")],
                  cb_base_where="judged"),
  ["R3", "R4", "R10", "R11", "R12", "R14", "R15", "R25"],
  "M30 by loan branch (officer's branch on orig_date, R10). Fiscal 2026 Q4 = 2026-08-02 to 2026-10-31; data ends 2026-09-30 (R4). "
  "R14: 'Installments due after 2026-08-31 are not yet judged and are left out', so the rate covers installments due 2026-08-02 to 2026-08-31; "
  "those due 2026-09-01 to 2026-09-30 are not yet judged.",
  covered="2026-08-02 to 2026-09-30 (judged installments: due 2026-08-02 to 2026-08-31)")

A("Q006", grouped(CALLS(FISCAL(2025, 1)), BR + [("reason_code", "reason_code")], [("support_calls", "count(*)")], cust_col="cust"),
  ["R3", "R7", "R10", "R11", "R15", "R24"],
  "M54 by handling branch and call reason; call date = date part of call_ts (R24). Fiscal 2025 Q1 = 2024-11-03 to 2025-02-01.")

A("Q007", rate_avgbal("nco", RANGE("2025-04-01", "2025-06-30"), []),
  MONEY + ["R9", "R12", "R13"],
  "M35 = (charge-offs minus recoveries in Q2 2025) / average M01 over the 3 month-ends (Apr, May, Jun 2025), x 12 / 3, percent.")

A("Q008", with_lib([("o", COMPL(Y2024, "opened_date")), ("r", COMPL(Y2024, "resolved_date"))],
                   "SELECT (SELECT count(*) FROM o) AS complaints_opened_2024, "
                   "(SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY resolved_date - opened_date) FROM r) AS median_days_to_resolve, "
                   "(SELECT count(*) FROM r) AS complaints_resolved_2024"),
  ["R3", "R23"],
  "First part = M56 for 2024. The median resolution time is not a catalog metric; answered from the data as the median (R23) of "
  "resolved_date - opened_date over complaints with resolved_date in 2024 ('the complaints resolved that year').",
  first=with_lib([("o", COMPL(Y2024, "opened_date"))], "SELECT count(*) AS complaints_opened_2024 FROM o"))

R("Q009", "R6", ["R6", "R13"], "Portfolio yield (M39) is never reported by fiscal period, quarter or year (R6).")

A("Q010", grouped(DTXN(RANGE("2026-04-01", "2026-06-30")), SEGD + PROD, [AMT("deposit_outflows_cad")], where="direction = 'debit'"),
  MONEY + ["R9", "R11", "R15", "R25"],
  "M46: posted debits, converted at the txn_date rate, classified by the account's primary holder's segment on txn_date and the deposit product.")

A("Q011", grouped(DSNAP(ON("2026-09-30")), PROV, [S.M40]),
  MONEY + ["R5", "R8", "R11", "R15"],
  "M40 on 2026-09-30 (open and dormant accounts) by primary holder's current province. No fx rate on 2026-09-30 (Bank of Canada holiday): "
  "uses the latest earlier rate, 2026-09-29 (R2).")

R("Q012", "R6", ["R5", "R6"], "Deposit balance is a snapshot metric; it is not reported by fiscal quarter (R6), and a quarter without one snapshot date is not allowed (R5).")

A("Q013", grouped(LSNAP(ON("2025-03-31")), FAM + PROV, [S.M01]),
  MONEY + ["R8", "R11", "R15"], "M01 on 2025-03-31 by product family and the primary borrower's current province.")

A("Q014", grouped(LACC(RANGE("2026-01-01", "2026-12-31")), BR, [AMT("interest_income_cad")]),
  MONEY + ["R4", "R10", "R11", "R15"],
  "M36 by loan branch (officer's branch on orig_date). Calendar 2026 crosses 2026-09-30: only Jan to Sep 2026 accruals exist.",
  covered="2026-01-01 to 2026-09-30")

A("Q015", grouped(LORIG(FISCAL(2025, period=1)), SEGD, [S.M12]),
  ["R3", "R4", "R7", "R9", "R11", "R15", "R22"],
  "M12 in fiscal 2025 period 1 (2024-11-03 to 2024-11-30) by primary borrower's segment on orig_date.")

R("Q016", "not held: income", [], "The bank does not hold customer income (section 8).")

A("Q017", grouped(LORIG(RANGE("2024-07-01", "2025-06-30")), [], [S.M13]),
  MONEY + ["R4"], "M13 over 2024-07-01 to 2025-06-30, principal converted at orig_date rate.")

R("Q018", "R18", ["R18"], "Complaint metrics are never broken down or filtered by individual customer (R18).")

A("Q019", rate_avgbal("nco", Q4_2023, PROV),
  MONEY + ["R4", "R8", "R11", "R12", "R13", "R15"],
  "M35 by primary borrower's province for Q4 2023. Q4 2023 crosses 2023-11-01: covered dates 2023-11-01 to 2023-12-31, "
  "2 month-end snapshots (Nov 30, Dec 31) within the data, annualized x 12 / 2. customers_behind = borrowers on the active loans of the denominator.",
  covered=COV_Q4_2023)

A("Q020", grouped(LSNAP(RANGE("2025-01-01", "2025-12-31")), SNAPD, [S.M02], where="segment = 'premier'"),
  ["R3", "R5", "R9", "R11", "R15", "R22"],
  "M02 at each 2025 month-end, loans whose primary borrower was premier on the snapshot date.")

A("Q021", with_lib([("o", DOPEN(Y2024)),
                    ("c", "SELECT aa.account_id FROM aa WHERE aa.closed_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'")],
                   "SELECT (SELECT count(*) FROM o) AS new_deposit_accounts_2024, (SELECT count(*) FROM c) AS deposit_accounts_closed_2024"),
  ["R3", "R4"],
  "First part = M44 (opened_date in 2024). Closures are not a catalog metric; answered from the data as accounts with closed_date in 2024.",
  first=with_lib([("o", DOPEN(Y2024))], "SELECT count(*) AS new_deposit_accounts_2024 FROM o"))

A("Q022", grouped(DSNAP(ON("2026-06-30")), PROV + SEGD, [S.M40]),
  MONEY + ["R8", "R9", "R11", "R15", "R22"], "M40 on 2026-06-30 by primary holder's current province and segment on that date.")

A("Q023", grouped(LPAY(Q4_2023), SEGD + PROV, [S.M27]),
  MONEY + ["R4", "R8", "R9", "R11", "R15"],
  "M27 by primary borrower's segment on paid_date and current province. Q4 2023 crosses 2023-11-01.", covered=COV_Q4_2023)

A("Q024", grouped(LSNAP(ON("2025-12-31")), [], [S.M06, ("active_loans", "count(*)")], where="product_family = 'consumer lending'"),
  ["R3", "R12"], "M06 on 2025-12-31 for consumer lending (AUTO, PERS).")

A("Q025", grouped(LREC(FISCAL(2026)), BR, [AMT("recoveries_cad")]),
  MONEY + ["R4", "R7", "R10", "R11", "R15", "R25"],
  "M33 by loan branch in fiscal 2026 (2025-11-02 to 2026-10-31); data ends 2026-09-30.", covered="2025-11-02 to 2026-09-30")

A("Q026", grouped(LPAY(FISCAL(2026, 3)), AGED + PROV, [S.M28]),
  MONEY + ["R7", "R8", "R9", "R11", "R15"],
  "M28 in fiscal 2026 Q3 (2026-05-03 to 2026-08-01) by primary borrower's age band on paid_date and current province.")

R("Q027", "R4", ["R4", "R7"], "Fiscal 2027 starts 2026-11-01, entirely after the data period.")

A("Q028", grouped(LORIG(Y2025), [("term_bucket", "CASE WHEN term_months <= 60 THEN '60 months or less' ELSE 'more than 60 months' END")], [S.M12]),
  ["R3", "R4", "R15"],
  "M12 for 2025 split by term_months at origination (<= 60 vs > 60); term is not a catalog dimension, answered from the data.")

A("Q029", grouped(LORIG(RANGE("2025-07-01", "2025-12-31")), PROD + SEGD, [S.M15]),
  MONEY + ["R9", "R11", "R12", "R15"], "M15 (rate weighted by CAD principal) by product and primary borrower's segment on orig_date, H2 2025.")

R("Q030", "R13", ["R13"], "Net charge-off rate is reported only by calendar month, quarter or year; day is forbidden (R13).")

A("Q031", grouped(LORIG(RANGE("2025-01-01", "2025-06-30")), [], [S.M16]),
  MONEY + ["R4"], "M16 = term weighted by CAD principal, H1 2025.")

A("Q032", grouped(LSNAP(Y2024), SNAPD, [S.M06, ("active_loans", "count(*)")], where="age_band = 'under 30'"),
  ["R3", "R5", "R9", "R11", "R12", "R15"],
  "M06 at each 2024 month-end, loans whose primary borrower was under 30 on the snapshot date.")

A("Q033", grouped(LSNAP(ON("2025-12-31")), PROD + PROV, [S.M11]),
  MONEY + ["R8", "R11", "R12", "R15", "R25"], "M11 on 2025-12-31 by product and primary borrower's current province.")

A("Q034", grouped(LPAY(RANGE("2025-12-01", "2025-12-31")), PROV, [S.M27]),
  MONEY + ["R8", "R11", "R15"], "M27 for December 2025 by primary borrower's current province.")

A("Q035", grouped(f"SELECT DISTINCT x.loan_id, x.src, m.mod_type FROM ({LSNAP(ON('2026-06-30'))}) x "
                  f"JOIN loan_modifications m ON m.loan_id = x.loan_id AND m.mod_date <= x.d",
                  [("mod_type", "mod_type")], [("active_loans_with_mod_type", "count(DISTINCT loan_id)")]),
  ["R3", "R15", "R25"],
  "First part = M10 on 2026-06-30. Breakdown: active loans with at least one modification of each type (mod_date on or before 2026-06-30); "
  "a loan with several types counts under each, so rows do not add up to M10.",
  first=grouped(LSNAP(ON("2026-06-30")), [], [S.M10]))

A("Q036", fsql(custloan(ON("2025-09-30")), "SELECT count(DISTINCT customer_id) AS active_borrowers FROM base"),
  ["R3", "R11"], "M03: distinct customers in any role on active loans on 2025-09-30.")

R("Q037", "R6", ["R6"], "Interest income (M36) is not reported by fiscal period (R6).")

A("Q038", grouped(LORIG(Y2025), [("secured", "CASE WHEN secured THEN 'secured' ELSE 'unsecured' END")], [S.M13, S.M12]),
  MONEY + ["R4", "R15"],
  "M13 for 2025 split by whether the loan has at least one collateral item (pledged at origination). Not a catalog dimension for M13; answered from the data.")

A("Q039", fsql(custloan(ON("2026-03-31")),
               "SELECT count(DISTINCT loan_id) AS active_loans, count(DISTINCT customer_id) AS active_borrowers, "
               "round(count(DISTINCT loan_id)::numeric / count(DISTINCT customer_id), 4) AS active_loans_per_active_borrower FROM base"),
  ["R3", "R11", "R12"], "M02 / M03 on 2026-03-31.")

A("Q040", grouped(DOPEN(RANGE("2026-03-01", "2026-03-31")), PROD + PROV, [("new_deposit_accounts", "count(*)")]),
  ["R3", "R8", "R11", "R15"], "M44 in March 2026 by deposit product and primary holder's current province.")

A("Q041", grouped(LORIG(FISCAL(2026)), FPER, [S.M13]),
  MONEY + ["R4", "R7"],
  "M13 per fiscal period of fiscal 2026 (2025-11-02 to 2026-10-31). Period 12 (2026-09-27 to 2026-10-31) is incomplete: only 2026-09-27 to 2026-09-30 covered.",
  covered="2025-11-02 to 2026-09-30 (period 12 covered 2026-09-27 to 2026-09-30 only)")

R("Q042", "R17", ["R17"], "Application metrics are never broken down by age band (R17).")

A("Q043", grouped(LREC(Y2024), [], [AMT("recoveries_cad"), ("loans_with_recovery", "count(DISTINCT loan_id)"),
                                    ("avg_recovered_per_loan_cad", "round(sum(amt) / count(DISTINCT loan_id), 2)")]),
  MONEY,
  "First part = M33 for 2024. Average = M33 / distinct loans with a recovery dated in 2024 (not a catalog metric; answered from the data).",
  first=grouped(LREC(Y2024), [], [AMT("recoveries_cad")]))

A("Q044", grouped(LPAY(Q4_2023), BR + PROD, [S.M27]),
  MONEY + ["R4", "R10", "R11", "R15"], "M27 by loan branch and product, Q4 2023.", covered=COV_Q4_2023)

R("Q045", "not held: securitization and other wholesale funding (cost of funding)", [],
  "Net interest margin after wholesale funding cost needs the funding cost, which the bank does not hold (section 8).")

A("Q046", with_lib([
    ("newc", "SELECT customer_id FROM customers WHERE created_at BETWEEN DATE '2023-11-01' AND DATE '2024-12-31' AND customer_id NOT IN (SELECT customer_id FROM tc)"),
    ("prods", "SELECT b.customer_id, l.orig_date AS od FROM loan_borrowers b JOIN loans l USING (loan_id) WHERE b.customer_id IN (SELECT customer_id FROM newc) "
              "UNION ALL SELECT h.customer_id, a.opened_date FROM account_holders h JOIN deposit_accounts a USING (account_id) WHERE h.customer_id IN (SELECT customer_id FROM newc)"),
    ("rk", "SELECT customer_id, od, row_number() OVER (PARTITION BY customer_id ORDER BY od) AS rn FROM prods"),
    ("gaps", "SELECT r2.od - r1.od AS days FROM rk r1 JOIN rk r2 ON r2.customer_id = r1.customer_id AND r1.rn = 1 AND r2.rn = 2")],
    "SELECT (SELECT count(*) FROM newc) AS new_customers, count(*) AS customers_with_two_products, "
    "percentile_cont(0.5) WITHIN GROUP (ORDER BY days) AS median_days_first_to_second FROM gaps"),
  ["R3", "R4", "R23"],
  "Not a catalog metric. Customers with created_at 2023-11-01 to 2024-12-31; for each, their loans (orig_date) and deposit accounts (opened_date) in any role, "
  "ordered by date; days between the first and second; median (R23) over customers with at least two. Same-day pairs give 0.")

R("Q047", "R16", ["R16"], "full_name and email are personal columns and are never returned (R16).")

A("Q048", fsql(custdep(ON("2026-06-30")), "SELECT count(DISTINCT customer_id) AS depositors FROM base"),
  ["R3", "R11"], "M42: distinct customers in any role on active deposit accounts (status open, balance > 0) on 2026-06-30.")

A("Q049", grouped(APPS(FISCAL(2025, period=12), "decision_date"), PROD, [("applications_decided", "count(*)")], where=DECIDED, cust_col="cust"),
  ["R3", "R7", "R15"], "M20 by product in fiscal 2025 period 12 (2025-09-28 to 2025-11-01).")

A("Q050", grouped(APPS(FISCAL(2025), "decision_date"), [("channel", "channel")], [("approvals", "count(*)")],
                  where="decision = 'approved'", cust_col="cust"),
  ["R3", "R7", "R15"], "M21 by application channel in fiscal 2025 (2024-11-03 to 2025-11-01).")

A("Q051", grouped(ACTCUST(ON("2025-12-31")), SEGD, [("multi_product_customers", "count(*)")], where="n_products >= 2",
                  cust_col="customer_id"),
  ["R3", "R9", "R11", "R15"],
  "M51 on 2025-12-31: active customers holding (any role) active loans and active deposit accounts with >= 2 distinct product codes, by the customer's own segment on that date.")

R("Q052", "R4", ["R4"], "October 2026 lies entirely after the data period.")

A("Q053", with_lib([("k", CALLS(RANGE("2026-03-01", "2026-03-31"))), ("ac", ACTCUST(ON("2026-03-31")))],
                   "SELECT (SELECT count(*) FROM k) AS support_calls, (SELECT count(*) FROM ac) AS active_customers, "
                   "round(1000.0 * (SELECT count(*) FROM k) / (SELECT count(*) FROM ac), 4) AS calls_per_1000_active_customers"),
  ["R3", "R11", "R24"], "M55 for March 2026 = M54 in March 2026 / M49 on 2026-03-31 x 1,000.")

A("Q054", grouped(LPAY(RANGE("2026-06-01", "2026-08-31")), [], [S.M27]), MONEY, "M27 over 2026-06-01 to 2026-08-31.")

R("Q055", "R4", ["R4"], "2022 lies entirely before the data period.")

A("Q056", grouped(LORIG(Y2025), [], [S.M18]), MONEY + ["R12"], "M18 for 2025.")

R("Q057", "not defined: M36 has no day grain (interest accruals are held only per calendar month, stamped at month-end)", ["R9"],
  "Section 7 time grains: 'M36, M38: Calendar month, quarter, year (day is not defined)'. Daily interest income is not held.")

R("Q058", "R4", ["R4"], "2022 lies entirely before the data period; loans and accounts closed before 2023-11-01 were not carried over.")

A("Q059", grouped(LORIG(RANGE("2026-09-01", "2026-09-30")), PROV + AGED, [S.M12]),
  ["R3", "R8", "R9", "R11", "R15"], "M12 in September 2026 by primary borrower's current province and age band on orig_date.")

R("Q060", "R16", ["R16"], "addresses.street_line is a personal column (R16).")

A("Q061", grouped(LSNAP(ON("2025-09-30")), AGED, [S.M06, ("active_loans", "count(*)")]),
  ["R3", "R9", "R11", "R12", "R15"], "M06 on 2025-09-30 by primary borrower's age band on that date.")

R("Q062", "not held: recoveries on loans charged off before 1 November 2023", [],
  "Section 8: the data does not contain recoveries on loans charged off before 1 November 2023 (2022 charge-offs were not carried over).")

A("Q063", grouped(DTXN(FISCAL(2025, period=4)), BR, [AMT("deposit_inflows_cad")], where="direction = 'credit'"),
  MONEY + ["R7", "R10", "R15", "R25"], "M45 by account branch (deposit_accounts.branch_id) in fiscal 2025 period 4 (2025-02-02 to 2025-03-01).")

A("Q064", grouped(FEE(Y2025), OFF, [AMT("net_fee_income_cad")], where="source_type = 'loan'"),
  MONEY + ["R11", "R15"],
  "M37 restricted to loan fees, grouped by the loan's officer. Officer is 'not defined' for M37 in the dimension table; "
  "answered from the data per the conventions (fees on loans -> loans.officer_id).")

R("Q065", "R17", ["R17"], "Application metrics are never filtered by age band (R17).")

A("Q066", rate_avgbal("nco", Y2024, PROD),
  MONEY + ["R11", "R12", "R13", "R15"], "M35 by loan product for 2024: 12 month-ends, annualized x 12/12.")

A("Q067", grouped(LSNAP(Y2024), SNAPD + SEGD, [S.M02]),
  ["R3", "R5", "R9", "R11", "R15"], "M02 at each 2024 month-end by primary borrower's segment on the snapshot date.")

R("Q068", "R18", ["R18"], "Complaint metrics are never broken down by officer (R18).")

A("Q069", grouped(DTXN(Y2025), [("credit_type", "CASE WHEN is_interest THEN 'interest' ELSE 'other credits' END")],
                  [AMT("deposit_inflows_cad")], where="direction = 'credit'"),
  MONEY + ["R15", "R21"],
  "M45 for 2025 split by interest credits ('Interest paid on savings and GICs appears as posted credits with description \\'Interest\\'') vs other posted credits.")

A("Q070", grouped(APPS(FISCAL(2024, period=1), "decision_date"), PROV + SEGD, [S.M22, ("decided", "count(*)")], where=DECIDED, cust_col="cust"),
  ["R3", "R4", "R7", "R8", "R9", "R11", "R12", "R15"],
  "M22 in fiscal 2024 period 1 (2023-10-29 to 2023-11-25); data starts 2023-11-01.", covered="2023-11-01 to 2023-11-25")

A("Q071", grouped(LSNAP(ON("2025-12-31")), PROV, [S.M06, ("active_loans", "count(*)")]),
  ["R3", "R8", "R11", "R12", "R15"], "M06 on 2025-12-31 by primary borrower's current province.")

A("Q072", grouped(f"SELECT d, src, branch_id, amt FROM ({LACC(Y2025)}) x UNION ALL SELECT d, src, branch_id, amt FROM ({FEE(Y2025)}) y",
                  QTR + BR, [AMT("gross_revenue_cad")]),
  MONEY + ["R10", "R11", "R15"],
  "M38 = M36 + M37 per calendar quarter of 2025 by branch: interest accruals use the loan branch (officer's branch on orig_date), "
  "fees use the loan branch or the account branch (R10).")

A("Q073", grouped(LSNAP(ON("2025-12-31")), [], [("delinquency_60_rate_pct", "round(100.0 * count(*) FILTER (WHERE dpd >= 60) / count(*), 4)"),
                                                ("active_loans", "count(*)")]),
  ["R3", "R12"],
  "Not a catalog metric (M05 is 30, M06 is 90 days). Answered from the data with the M05/M06 pattern: active loans with days_past_due >= 60 / active loans.")

A("Q074", grouped(LACC(RANGE("2023-01-01", "2023-12-31")), CCY, [AMT("interest_income_cad")]),
  MONEY + ["R4", "R15"], "M36 by loan currency, calendar 2023: only Nov and Dec 2023 are in the data.",
  covered="2023-11-01 to 2023-12-31")

A("Q075", grouped(LCO(Q4_2023), BR, [AMT("gross_charge_offs_cad")]),
  MONEY + ["R4", "R10", "R15", "R25"], "M32 by loan branch, Q4 2023.", covered=COV_Q4_2023)

A("Q076", grouped(CONT(Y2025), PROV + SEGD, [S.M59, ("campaign_contacts", "count(*)")], where="consent", cust_col="cust"),
  ["R3", "R8", "R9", "R11", "R12", "R15", "R19", "R22"],
  "M59 over consented contacts (R19) in 2025, by the contacted customer's current province and segment on the contact date.")

A("Q077", grouped(DTXN(RANGE("2025-01-01", "2025-03-31")), [],
                  [("deposit_inflows_cad", "round(sum(amt) FILTER (WHERE direction = 'credit'), 2)"),
                   ("deposit_outflows_cad", "round(sum(amt) FILTER (WHERE direction = 'debit'), 2)"),
                   ("net_deposit_flow_cad", "round(sum(CASE WHEN direction = 'credit' THEN amt ELSE -amt END), 2)")]),
  MONEY, "M47 = M45 - M46 for Q1 2025, posted transactions only.")

A("Q078", grouped(APPS(FISCAL(2026, 1), "decision_date"), PROV, [S.M23, ("decided", "count(*)")], where=DECIDED, cust_col="cust"),
  ["R3", "R7", "R8", "R11", "R12", "R15"], "M23 in fiscal 2026 Q1 (2025-11-02 to 2026-01-31) by applicant's current province.")

A("Q079", grouped("SELECT 'A' || aa.account_id AS src, aa.product_code FROM aa WHERE aa.closed_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'",
                  PROD, [("deposit_accounts_closed", "count(*)")]),
  ["R3", "R15"], "Not a catalog metric; accounts with closed_date in 2025, by product.")

A("Q080", grouped(LCO(Y2025), [("orig_year", "orig_year")], [AMT("gross_charge_offs_cad")]),
  MONEY + ["R4", "R15"],
  "M32 for 2025 by the charged-off loan's origination year. R4: 'An earlier orig_date ... used as an attribute of a loan ... is not a period'; "
  "the breakdown is not in the catalog, answered from the data.")
