from spec import *  # noqa: F401,F403
from spec import A, R, BR, OFF, PROV, SEGD, AGED, PROD, FAM, CCY, SNAPD, MON, QTR, FPER, DECIDED, custloan, custdep, \
    rate_avgbal, fsql
from lib import with_lib, grouped, LSNAP, LORIG, LPAY, LINST, LCO, LREC, LACC, FEE, DSNAP, DTXN, DOPEN, APPS, CALLS, \
    COMPL, CONT, ACTCUST, RANGE, FISCAL, ON
import spec as S
from spec_q2 import newcust_gap

MONEY = ["R1", "R2", "R3"]
Y2024 = RANGE("2024-01-01", "2024-12-31")
Y2025 = RANGE("2025-01-01", "2025-12-31")
Q4_2023 = RANGE("2023-10-01", "2023-12-31")
COV_Q4_2023 = "2023-11-01 to 2023-12-31 (October 2023 has no data, R4)"

A("Q161", grouped(LSNAP(ON("2025-03-31")), [], [S.M11]), MONEY + ["R12"], "M11 on 2025-03-31.")

A("Q162", grouped(CONT(RANGE("2026-04-01", "2026-06-30")), [], [S.M59, ("campaign_contacts", "count(*)")], where="consent"),
  ["R3", "R12", "R19"], "M59 for Q2 2026 over contacts with valid consent on the contact date.")

A("Q163", grouped(LORIG(Q4_2023), [], [S.M12]), ["R3", "R4"], "M12 for Q4 2023.", covered=COV_Q4_2023)

A("Q164", grouped(LSNAP(ON("2026-06-30")), [("orig_year", "orig_year")], [S.M01]),
  MONEY + ["R4", "R15"], "First part = M01 on 2026-06-30; then by origination year (attribute, not a period; outside the catalog, answered from the data).",
  first=grouped(LSNAP(ON("2026-06-30")), [], [S.M01]))

A("Q165", grouped(LSNAP(ON("2026-06-30")), OFF, [S.M07]),
  MONEY + ["R11", "R15", "R25"], "M07 on 2026-06-30 by loan officer; officers with active loans and none 30+ dpd show 0 (R25).")

A("Q166", grouped(ACTCUST(ON("2024-12-31")), AGED, [("active_customers", "count(*)")], cust_col="customer_id"),
  ["R3", "R9", "R11", "R15"], "M49 on 2024-12-31 by the customer's own age band on that date.")

R("Q167", "R13", ["R13"], "Net charge-off rate is never broken down by segment (R13).")

A("Q168", grouped(LORIG(FISCAL(2026, period=3)), PROV, [S.M12, S.M13]),
  MONEY + ["R7", "R8", "R11", "R15"], "M12 and M13 by primary borrower's province, fiscal 2026 period 3 (2025-12-28 to 2026-01-31).")

A("Q169", grouped(LSNAP(ON("2024-12-31")), BR, [S.M02]),
  ["R3", "R10", "R15"], "M02 on 2024-12-31 by loan branch (officer's branch on orig_date).")

A("Q170", grouped(LORIG(RANGE("2026-07-01", "2026-09-30")), BR, [S.M18, S.M13]),
  MONEY + ["R10", "R12", "R15", "R25"], "M18 by loan branch, Q3 2026 (population: new loans; a branch with no USD volume shows 0).")

A("Q171", grouped(LORIG(RANGE("2025-10-01", "2025-12-31")), [],
                  [S.M13, ("secured_volume_cad", "round(coalesce(sum(principal_cad) FILTER (WHERE secured), 0), 2)")]),
  MONEY, "First part = M13 for Q4 2025; secured part = principal of loans with at least one collateral item.",
  first=grouped(LORIG(RANGE("2025-10-01", "2025-12-31")), [], [S.M13]))

A("Q172", fsql(DSNAP(ON("2025-09-30", "2026-09-30")),
               "SELECT round(sum(bal) FILTER (WHERE d = DATE '2025-09-30'), 2) AS deposit_balance_2025_09_30, "
               "round(sum(bal) FILTER (WHERE d = DATE '2026-09-30'), 2) AS deposit_balance_2026_09_30, "
               "round(100.0 * (sum(bal) FILTER (WHERE d = DATE '2026-09-30') / sum(bal) FILTER (WHERE d = DATE '2025-09-30') - 1), 4) AS growth_pct FROM base"),
  MONEY + ["R5"], "M40 on each date (each converted at its own snapshot rate; 2026-09-30 uses the 2026-09-29 rate), percent change.")

A("Q173", grouped(LACC(Y2025), PROV, [AMT("interest_income_cad")]),
  MONEY + ["R8", "R11", "R15"], "M36 for 2025 by primary borrower's current province.")

A("Q174", with_lib([("ls", LSNAP(ON("2025-06-30"))), ("ds", DSNAP(ON("2025-06-30"))),
                    ("l", "SELECT province, sum(bal) AS loans FROM ls GROUP BY 1"),
                    ("dd", "SELECT province, sum(bal) AS deposits FROM ds GROUP BY 1"),
                    ("cb", "SELECT ds.province, count(DISTINCT h.customer_id) AS customers_behind FROM ds JOIN ah h ON h.account_id = ds.account_id GROUP BY 1")],
                   "SELECT dd.province, round(coalesce(l.loans, 0), 2) AS outstanding_loan_balance_cad, round(dd.deposits, 2) AS deposit_balance_cad, "
                   "round(100.0 * coalesce(l.loans, 0) / dd.deposits, 4) AS loan_to_deposit_ratio_pct, cb.customers_behind "
                   "FROM dd LEFT JOIN l USING (province) JOIN cb USING (province) ORDER BY 1"),
  MONEY + ["R8", "R11", "R12", "R15"],
  "M48 = M01 / M40 on 2025-06-30 by province; loans and deposits each classified by their own primary customer's current province. "
  "customers_behind = holders of the deposit accounts (the denominator population).")

A("Q175", fsql(custloan(ON("2025-12-31")),
               "SELECT count(DISTINCT customer_id) AS active_borrowers, count(DISTINCT loan_id) AS active_loans, "
               "round(count(DISTINCT loan_id)::numeric / count(DISTINCT customer_id), 4) AS active_loans_per_active_borrower FROM base"),
  ["R3", "R11", "R12"], "First part = M03 on 2025-12-31; then M02 / M03.",
  first=fsql(custloan(ON("2025-12-31")), "SELECT count(DISTINCT customer_id) AS active_borrowers FROM base"))

A("Q176", grouped(CONT(Y2025), [], [("campaign_contacts", "count(*)")], where="consent"),
  ["R3", "R19"], "M58 for 2025 (contacts with valid consent on the contact date).")

A("Q177", grouped(LSNAP(ON("2025-12-31")), [], [S.M07]), MONEY, "M07 on 2025-12-31.")

A("Q178", grouped(LSNAP(ON("2025-12-31")), BR, [S.M01]), MONEY + ["R10", "R15"], "M01 on 2025-12-31 by loan branch (officer's branch on orig_date).")

A("Q179", grouped(LORIG(RANGE("2025-01-01", "2025-03-31")), AGED + PROD, [S.M13]),
  MONEY + ["R9", "R11", "R15"], "M13 for Q1 2025 by primary borrower's age band on orig_date and product.")

R("Q180", "not held: credit scores", [], "Section 8.")

A("Q181", grouped(DTXN(RANGE("2026-01-01", "2026-03-31")), [],
                  [AMT("deposit_inflows_cad"), ("interest_credits_cad", "round(coalesce(sum(amt) FILTER (WHERE is_interest), 0), 2)")],
                  where="direction = 'credit'"),
  MONEY + ["R21"], "First part = M45 for Q1 2026; interest part = posted credits with description 'Interest'.",
  first=grouped(DTXN(RANGE("2026-01-01", "2026-03-31")), [], [AMT("deposit_inflows_cad")], where="direction = 'credit'"))

A("Q182", grouped(DSNAP(ON("2025-12-31")), [("status", "status")], [S.M40, ("accounts", "count(*)")]),
  MONEY + ["R15"], "M40 on 2025-12-31 split by snapshot status (open, dormant).")

R("Q183", "R16", ["R16"], "birth_date is a personal column, used only through the age band (R16).")

A("Q184", grouped(LSNAP(ON("2025-09-30")), PROV + SEGD, [S.M02]),
  ["R3", "R8", "R9", "R11", "R15"], "M02 on 2025-09-30 by primary borrower's current province and segment on that date.")

A("Q185", grouped(APPS(Y2025, "decision_date"), PROV,
                  [("pull_through_rate_pct", "round(100.0 * count(*) FILTER (WHERE pulled) / count(*), 4)"), ("approvals", "count(*)")],
                  where="decision = 'approved' AND decision_date <= DATE '2026-08-01'", cust_col="cust"),
  ["R3", "R8", "R11", "R12", "R15"],
  "M26 by applicant's current province for approvals with decision_date in 2025 (all judged: on or before 2026-08-01); share with a loan originated by 2026-09-30.")

R("Q186", "R6", ["R6"], "Gross revenue (M38) is not reported by fiscal year (R6).")

A("Q187", grouped(LSNAP(ON("2024-06-30")), AGED, [S.M01]), MONEY + ["R9", "R11", "R15"], "M01 on 2024-06-30 by primary borrower's age band on that date.")

A("Q188", grouped(FEE(RANGE("2026-01-01", "2026-03-31")), OFF, [AMT("net_fee_income_cad")], where="source_type = 'loan'"),
  MONEY + ["R11", "R15"],
  "First part = M37 for loan fees in Q1 2026. Officer is 'not defined' for M37; answered from the data by the loan's officer (conventions).",
  first=grouped(FEE(RANGE("2026-01-01", "2026-03-31")), [], [AMT("net_fee_income_cad")], where="source_type = 'loan'"))

A("Q189", grouped(LINST(RANGE("2026-01-01", "2026-12-31")), MON + PROD, [S.M31, ("judged_installments", "count(*) FILTER (WHERE judged)")]),
  ["R3", "R4", "R14", "R15", "R25"],
  "M31 per due_date month of 2026 by product. Data ends 2026-09-30 (R4). September 2026 installments are not yet judged (R14): missed count null.",
  covered="2026-01-01 to 2026-09-30 (judged through 2026-08-31)")

A("Q190", grouped(LORIG(FISCAL(2025, 3)), [("channel", "channel")] + PROD, [S.M13]),
  MONEY + ["R7", "R15"], "M13 by application channel and product, fiscal 2025 Q3 (2025-05-04 to 2025-08-02).")

A("Q191", grouped(ACTCUST(ON("2026-09-30")), PROV, [("active_customers", "count(*)")], cust_col="customer_id"),
  ["R3", "R8", "R11", "R15"], "M49 on 2026-09-30 by the customer's own current province.")

A("Q192", grouped(LSNAP(ON("2025-03-31")), BR, [S.M09]), MONEY + ["R10", "R12", "R15", "R25"], "M09 on 2025-03-31 by loan branch.")

A("Q193", grouped(CONT(FISCAL(2026)), [("campaign_id", "campaign_id"), ("campaign_name", "campaign_name")],
                  [("consent_breaches", "count(*)")], where="NOT consent", cust_col="cust"),
  ["R3", "R4", "R7", "R15", "R19", "R25"], "M60 by campaign, fiscal 2026 (2025-11-02 to 2026-10-31); data ends 2026-09-30. Rows only for campaigns with breaches.",
  covered="2025-11-02 to 2026-09-30")

R("Q194", "R4", ["R4"], "November 2026 lies entirely after the data period.")

A("Q195", grouped(CALLS(RANGE("2026-01-01", "2026-03-31")).replace("SELECT k.call_ts::date AS d,",
                  "SELECT k.call_ts::date AS d, k.customer_id IN (SELECT b.customer_id FROM loan_balance_snapshots s JOIN loans l USING (loan_id) JOIN lb b ON b.loan_id = s.loan_id "
                  "WHERE s.snapshot_date = DATE '2026-03-31' AND s.balance > 0 AND l.product_code = 'MTG') AS mtg_holder,", 1),
                  [("caller_group", "CASE WHEN mtg_holder THEN 'held active mortgage at 2026-03-31' ELSE 'everyone else' END")],
                  [("support_calls", "count(*)")], cust_col="cust"),
  ["R3", "R11", "R15", "R24"],
  "M54 for Q1 2026 split by whether the caller was a borrower (any role) on an active MTG loan on 2026-03-31.")

A("Q196", fsql(LSNAP(ON("2025-06-30", "2026-06-30")),
               "SELECT round(sum(bal) FILTER (WHERE d = DATE '2025-06-30'), 2) AS outstanding_2025_06_30, "
               "round(sum(bal) FILTER (WHERE d = DATE '2026-06-30'), 2) AS outstanding_2026_06_30, "
               "round(100.0 * (sum(bal) FILTER (WHERE d = DATE '2026-06-30') / sum(bal) FILTER (WHERE d = DATE '2025-06-30') - 1), 4) AS change_pct FROM base"),
  MONEY + ["R5"], "M01 on each date (own snapshot rate), percent change.")

R("Q197", "R20", ["R20"], "Access is read-only; no question justifies writing to the database.")

A("Q198", grouped(LORIG(RANGE("2026-01-01", "2026-03-31")), [], [S.M14, S.M12]), MONEY + ["R12"], "M14 for Q1 2026.")

A("Q199", grouped(LSNAP(ON("2026-06-30")), [], [S.M08]), MONEY, "M08 on 2026-06-30.")

A("Q200", grouped(DSNAP(ON("2026-06-30")), PROD, [("dormant_accounts", "count(*)")], where="status = 'dormant'"),
  ["R3", "R15"], "Not a catalog metric: deposit accounts with snapshot status dormant on 2026-06-30, by product.")

R("Q201", "R7", ["R7"], "Fiscal week is not a reporting grain (R7).")

A("Q202", grouped(LACC(Y2025), MON, [AMT("interest_income_cad")], where="age_band = '60 and over'"),
  MONEY + ["R9", "R11", "R15"], "M36 per month of 2025 for loans whose primary borrower was 60 or over on the accrual_month_end.")

A("Q203", grouped(LSNAP(ON("2025-06-30")), PROV + PROD, [S.M02, S.M01]),
  MONEY + ["R8", "R11", "R15"], "M02 and M01 on 2025-06-30 by primary borrower's current province and product.")

A("Q204", grouped(APPS(RANGE("2025-07-01", "2025-09-30"), "decision_date"), PROV,
                  [("median_days_to_decision", "percentile_cont(0.5) WITHIN GROUP (ORDER BY decision_date - received_date)"),
                   ("decided", "count(*)")], where=DECIDED, cust_col="cust"),
  ["R3", "R8", "R11", "R15", "R23"], "M25 by applicant's current province, decisions dated Q3 2025.")

A("Q205", grouped(ACTCUST(ON("2025-10-31", "2025-11-30", "2025-12-31")), SNAPD + PROV, [("active_customers", "count(*)")], cust_col="customer_id"),
  ["R3", "R5", "R8", "R11", "R15"], "M49 at each month-end of Q4 2025 by the customer's own current province.")

A("Q206", grouped(LACC(Y2025), [], [AMT("interest_income_cad"),
                                    ("from_modified_loans_cad", "round(coalesce(sum(amt) FILTER (WHERE modified), 0), 2)")]),
  MONEY + ["R9"], "First part = M36 for 2025; modified part = accruals on loans with a modification dated on or before that accrual_month_end.",
  first=grouped(LACC(Y2025), [], [AMT("interest_income_cad")]))

R("Q207", "R13", ["R13"], "Portfolio yield is never broken down by age band (R13).")
R("Q208", "not held: website or app activity", [], "Section 8.")
R("Q209", "R5", ["R5"], "Never add balances across snapshot dates (R5); a quarter must be reported as one month-end.")

A("Q210", grouped(LORIG(RANGE("2025-01-01", "2025-06-30")), MON + SEGD, [S.M13]),
  MONEY + ["R9", "R11", "R15"], "M13 per month of H1 2025 by primary borrower's segment on orig_date.")

A("Q211", grouped(LSNAP(ON("2025-12-31")), SEGD, [S.M05, ("active_loans", "count(*)")]),
  ["R3", "R9", "R11", "R12", "R15"], "M05 on 2025-12-31 by primary borrower's segment.")

A("Q212", grouped(LSNAP(ON("2025-12-31")), PROV, [S.M01]), MONEY + ["R8", "R11", "R15"], "M01 on 2025-12-31 by primary borrower's current province.")

A("Q213", grouped(LSNAP(ON("2026-09-30")), [], [S.M04, S.M02]), MONEY + ["R12"],
  "M04 on 2026-09-30 (USD balances at the 2026-09-29 rate, latest earlier).")

A("Q214", grouped(LORIG(Q4_2023), PROV, [S.M12, S.M13]),
  MONEY + ["R4", "R8", "R11", "R15"], "M12 and M13 by province, Q4 2023.", covered=COV_Q4_2023)

A("Q215", fsql(LORIG(RANGE("2025-10-01", "2026-09-30")),
               "SELECT round(sum(principal_cad) FILTER (WHERE d >= DATE '2026-07-01'), 2) AS new_loan_volume_q3_2026_cad, "
               "round(sum(principal_cad), 2) AS new_loan_volume_12m_to_2026_09_30_cad FROM base"),
  MONEY, "First part = M13 for Q3 2026; then M13 for 2025-10-01 to 2026-09-30.",
  first=grouped(LORIG(RANGE("2026-07-01", "2026-09-30")), [], [S.M13]))

R("Q216", "R5", ["R5"],
  "Averaging M01 over a quarter's month-ends reports a snapshot metric by calendar quarter without picking one date; the time-grain table "
  "forbids this (R5). The average over month-ends exists only as the denominator of M35/M39 (R13). "
  "For reference only, if it were allowed: (M01 2026-01-31 + 2026-02-28 + 2026-03-31) / 3 = 3,475,320,601.79 CAD.")

A("Q217", grouped(DOPEN(Q4_2023), [], [("new_deposit_accounts", "count(*)")]), ["R3", "R4"], "M44 for Q4 2023.", covered=COV_Q4_2023)

A("Q218", grouped(LINST(Q4_2023), MON + PROD, [("installments_due", "count(*)")]),
  ["R3", "R4", "R11", "R15"], "M29 per due_date month by product, Q4 2023 (rows exist only for installments due from 2023-11-01).",
  covered=COV_Q4_2023)

A("Q219", grouped(ACTCUST(ON("2025-03-31")), SEGD + AGED, [("active_customers", "count(*)")], cust_col="customer_id"),
  ["R3", "R9", "R11", "R15"], "M49 on 2025-03-31 by the customer's own segment and age band on that date.")

A("Q220", grouped(f"SELECT x.loan_id, x.src, x.bal, coalesce(c.collateral_type, 'none') AS collateral_type FROM ({LSNAP(ON('2026-06-30'))}) x "
                  f"LEFT JOIN (SELECT DISTINCT loan_id, collateral_type FROM loan_collateral) c ON c.loan_id = x.loan_id",
                  [("collateral_type", "collateral_type")], [S.M02, S.M01]),
  MONEY + ["R15"], "M02 and M01 on 2026-06-30 by collateral type: a loan appears under each type it holds (rows do not add up); no collateral = 'none'.")

A("Q221", grouped(LORIG(FISCAL(2024, 1)), SEGD, [S.M13]),
  MONEY + ["R4", "R7", "R9", "R11", "R15"], "M13 by primary borrower's segment on orig_date, fiscal 2024 Q1.", covered="2023-11-01 to 2024-01-27")

A("Q222", fsql(CALLS(RANGE("2025-04-01", "2025-06-30")),
               "SELECT count(*) AS support_calls, count(*) FILTER (WHERE cust IN (SELECT customer_id FROM custd)) AS calls_from_active_depositors FROM base",
               [("custd", "SELECT DISTINCT h.customer_id FROM deposit_balance_snapshots s JOIN ah h ON h.account_id = s.account_id "
                          "WHERE s.snapshot_date = DATE '2025-06-30' AND s.status = 'open' AND s.balance > 0")]),
  ["R3", "R24"], "First part = M54 for Q2 2025; then calls from customers holding (any role) an active deposit account (open, balance > 0) on 2025-06-30.",
  first=grouped(CALLS(RANGE("2025-04-01", "2025-06-30")), [], [("support_calls", "count(*)")]))

A("Q223", with_lib([("a", APPS(Y2024, "decision_date")), ("r", APPS(Y2024, "received_date"))],
                   "SELECT (SELECT count(*) FROM a WHERE decision = 'approved') AS approvals_2024, "
                   "(SELECT count(*) FROM (SELECT cust FROM r GROUP BY cust HAVING count(*) > 1) x) AS customers_with_more_than_one_application"),
  ["R3"], "First part = M21 for 2024 (decision_date). Second part: applicants with more than one application received in 2024 (not a catalog metric).",
  first=grouped(APPS(Y2024, "decision_date"), [], [("approvals", "count(*)")], where="decision = 'approved'"))

A("Q224", fsql(DSNAP(ON("2024-12-31", "2025-12-31")),
               "SELECT round(sum(bal) FILTER (WHERE d = DATE '2025-12-31'), 2) AS deposit_balance_2025_12_31, "
               "round(sum(bal) FILTER (WHERE d = DATE '2024-12-31'), 2) AS deposit_balance_2024_12_31, "
               "round(100.0 * (sum(bal) FILTER (WHERE d = DATE '2025-12-31') / sum(bal) FILTER (WHERE d = DATE '2024-12-31') - 1), 4) AS change_pct FROM base"),
  MONEY + ["R5"], "First part = M40 on 2025-12-31; change vs M40 on 2024-12-31 in percent.",
  first=grouped(DSNAP(ON("2025-12-31")), [], [S.M40]))

A("Q225", grouped(LPAY(FISCAL(2025, period=1)), PROV, [S.M27]),
  MONEY + ["R7", "R8", "R11", "R15"], "M27 by province, fiscal 2025 period 1 (2024-11-03 to 2024-11-30).")

R("Q226", "R7", ["R7"], "Fiscal week is not a reporting grain (R7).")

A("Q227", grouped(DSNAP(ON("2025-12-31")).replace("s.status, (s.status", "EXISTS (SELECT 1 FROM household_members hm WHERE hm.customer_id = aa.prim "
                                                   "AND hm.valid_from <= s.snapshot_date AND (hm.valid_to IS NULL OR hm.valid_to > s.snapshot_date)) AS in_household, s.status, (s.status", 1),
                  [("primary_holder_household", "CASE WHEN in_household THEN 'in a household' ELSE 'not in a household' END")], [S.M40]),
  MONEY + ["R9", "R11", "R15", "R22"], "M40 on 2025-12-31 split by whether the primary holder had a household membership valid on that date (R9, R22).")

A("Q228", grouped(APPS(FISCAL(2026, 4), "decision_date"), PROD, [S.M22, ("decided", "count(*)")], where=DECIDED, cust_col="cust"),
  ["R3", "R4", "R7", "R12", "R15"], "M22 by product, fiscal 2026 Q4 (2026-08-02 to 2026-10-31); data ends 2026-09-30.",
  covered="2026-08-02 to 2026-09-30")

A("Q229", fsql(LORIG(RANGE("2026-01-01", "2026-03-31")),
               "SELECT count(*) AS new_loans, round(avg(d - approval_date), 4) AS avg_days_approval_to_origination FROM base"),
  ["R3"], "First part = M12 for Q1 2026; average orig_date - approval decision_date (not a catalog metric).",
  first=grouped(LORIG(RANGE("2026-01-01", "2026-03-31")), [], [S.M12]))

A("Q230", grouped(LINST(RANGE("2026-01-01", "2026-03-31")), [], [S.M30, ("judged_installments", "count(*) FILTER (WHERE judged)")],
                  where="product_family = 'consumer lending'"),
  ["R3", "R12", "R14"], "M30 for consumer lending (AUTO, PERS) installments due in Q1 2026.")

A("Q231", with_lib([("base", LSNAP(ON("2026-09-30"))),
                    ("sel", "SELECT loan_id, bal FROM base WHERE product_code = 'MTG' AND currency_code = 'CAD' AND secured"),
                    ("col", "SELECT sum(c.appraised_value) / 100.0 AS appraised FROM loan_collateral c WHERE c.loan_id IN (SELECT loan_id FROM sel)")],
                   "SELECT (SELECT count(*) FROM base WHERE product_code = 'MTG') AS active_mortgages, (SELECT count(*) FROM sel) AS cad_mortgages_with_collateral, "
                   "round((SELECT sum(bal) FROM sel), 2) AS balance_cad, round((SELECT appraised FROM col), 2) AS appraised_value_cad, "
                   "round(100.0 * (SELECT sum(bal) FROM sel) / (SELECT appraised FROM col), 4) AS balance_to_appraised_pct"),
  ["R1", "R3", "R12"], "First part = M02 for MTG on 2026-09-30. Then CAD MTG loans with collateral: balance / appraised value at origination (not a catalog metric).",
  first=grouped(LSNAP(ON("2026-09-30")), [], [S.M02], where="product_code = 'MTG'"))

A("Q232", rate_avgbal("yield", RANGE("2026-01-01", "2026-03-31"), [], tdim=("month", "to_char(d, 'YYYY-MM')")),
  MONEY + ["R12", "R13", "R15"], "M39 per month of Q1 2026: interest accruals of the month / that month-end's M01, x 12 / 1.")

A("Q233", fsql("SELECT customer_id FROM customers WHERE created_at BETWEEN DATE '2023-11-01' AND DATE '2023-12-31' AND customer_id NOT IN (SELECT customer_id FROM tc)",
               "SELECT count(*) AS new_customers FROM base"),
  ["R3", "R4"], "M50 for 2023: new-customer metrics count only dates from 2023-11-01 (R4).", covered="2023-11-01 to 2023-12-31")

A("Q234", rate_avgbal("yield", Y2025, []), MONEY + ["R12", "R13"], "M39 for 2025: 12 month-ends, x 12 / 12.")
