"""Uncovered, composite, unanswerable and forbidden questions."""
from lib import B, P
from families import Part, assemble, build, money, pct

b0 = B()


def W(names, body):
    if body.lstrip().upper().startswith("SELECT"):
        return "WITH " + ",\n".join(b0.ctes(names)) + "\n" + body
    return "WITH " + ",\n".join(b0.ctes(names) + [body])


def conv(a, c):
    return b0.conv(a, c)


# ---------------------------------------------------------------- reusable SQL makers
def dep_status_split(date):
    p = Part("deposit_balance_snapshots s JOIN ra a ON a.account_id = s.account_id JOIN fxd fx ON fx.d = s.snapshot_date",
             "acct", "a.account_id", "NULL", "s.snapshot_date", {"bal": conv("s.balance", "a.currency_code")},
             [f"s.snapshot_date = DATE '{date}'"], {"fxd", "ra"}, extra={"account_status": "s.status"})
    return assemble(b0, [p], ["account_status"], [money("SUM(bal)") + " AS deposit_balance_cad", "COUNT(*) AS accounts"])[0]


def inflow_interest_split(s, e):
    c = conv("t.amount", "a.currency_code")
    p = Part("deposit_transactions t JOIN ra a ON a.account_id = t.account_id JOIN fxd fx ON fx.d = t.txn_date", "acct",
             "a.account_id", "NULL", "t.txn_date", {"v": c},
             ["t.status = 'posted'", "t.direction = 'credit'", f"t.txn_date BETWEEN DATE '{s}' AND DATE '{e}'"], {"fxd", "ra"},
             extra={"credit_type": "CASE WHEN t.description = 'Interest' THEN 'interest paid' ELSE 'other credits' END"})
    return assemble(b0, [p], ["credit_type"], [money("SUM(v)") + " AS deposit_inflows_cad"])[0]


def orig_split(s, e, label, expr, agg=None):
    p = Part("rl l JOIN fxd fx ON fx.d = l.orig_date", "loan", "l.loan_id", "NULL", "l.orig_date",
             {"prin": conv("l.principal", "l.currency_code")},
             [f"l.orig_date BETWEEN DATE '{s}' AND DATE '{e}'", "l.orig_date >= DATE '2023-11-01'"], {"fxd", "rl"},
             extra={label: expr})
    return assemble(b0, [p], [label], agg or [money("SUM(prin)") + " AS new_loan_volume_cad", "COUNT(*) AS new_loans"])[0]


def loan_event_split(table, alias, dcol, s, e, label, expr, outname):
    p = Part(f"{table} {alias} JOIN rl l ON l.loan_id = {alias}.loan_id JOIN fxd fx ON fx.d = {alias}.{dcol}", "loan", "l.loan_id",
             "NULL", f"{alias}.{dcol}", {"v": conv(f"{alias}.amount", "l.currency_code")},
             [f"{alias}.{dcol} BETWEEN DATE '{s}' AND DATE '{e}'"], {"fxd", "rl"}, extra={label: expr})
    return assemble(b0, [p], [label], [money("SUM(v)") + f" AS {outname}"])[0]


def bal_by_vintage(date):
    p = Part("loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id JOIN fxd fx ON fx.d = s.snapshot_date", "loan",
             "l.loan_id", "NULL", "s.snapshot_date", {"bal": conv("s.balance", "l.currency_code")},
             [f"s.snapshot_date = DATE '{date}'"], {"fxd", "rl"}, extra={"orig_year": "extract(year from l.orig_date)::int"})
    return assemble(b0, [p], ["orig_year"], [money("SUM(bal)") + " AS outstanding_balance_cad"])[0]


def collections_by_weekday(s, e, weekend_split=False):
    expr = ("CASE WHEN extract(isodow from lp.paid_date) >= 6 THEN 'weekend' ELSE 'weekday' END" if weekend_split
            else "extract(isodow from lp.paid_date)::int || ' ' || to_char(lp.paid_date, 'FMDay')")
    p = Part("loan_payments lp JOIN rl l ON l.loan_id = lp.loan_id JOIN fxd fx ON fx.d = lp.paid_date", "loan", "l.loan_id",
             "NULL", "lp.paid_date", {"v": conv("lp.amount", "l.currency_code")},
             ["lp.status = 'posted'", f"lp.paid_date BETWEEN DATE '{s}' AND DATE '{e}'"], {"fxd", "rl"},
             extra={"day_type" if weekend_split else "day_of_week": expr})
    return assemble(b0, [p], ["day_type" if weekend_split else "day_of_week"], [money("SUM(v)") + " AS collections_cad"])[0]


def calls_split_by_holding(s, e, snap, what):
    if what == "MTG":
        hold = (f"EXISTS (SELECT 1 FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id JOIN loan_borrowers x ON x.loan_id = l.loan_id "
                f"WHERE x.customer_id = sc.customer_id AND s.snapshot_date = DATE '{snap}' AND s.balance > 0 AND l.product_code = 'MTG')")
        lab = "held_active_mortgage"
    else:
        hold = (f"EXISTS (SELECT 1 FROM deposit_balance_snapshots s JOIN account_holders x ON x.account_id = s.account_id "
                f"WHERE x.customer_id = sc.customer_id AND s.snapshot_date = DATE '{snap}' AND s.status = 'open' AND s.balance > 0)")
        lab = "held_active_deposit_account"
    p = Part("support_calls sc JOIN rc c ON c.customer_id = sc.customer_id", "cust", "sc.customer_id", "sc.customer_id",
             "sc.call_ts::date", {}, [f"sc.call_ts::date BETWEEN DATE '{s}' AND DATE '{e}'"], {"rc"}, extra={lab: hold})
    return assemble(b0, [p], [lab], ["COUNT(*) AS support_calls"])[0]


def loan_fee_by_officer(s, e):
    p = Part("fees f JOIN rl l ON f.source_type = 'loan' AND l.loan_id = f.source_id JOIN fxd fx ON fx.d = f.fee_date", "loan",
             "l.loan_id", "NULL", "f.fee_date", {"v": conv("f.amount", "f.currency_code")},
             ["f.status = 'charged'", "NOT f.waived", f"f.fee_date BETWEEN DATE '{s}' AND DATE '{e}'"], {"fxd", "rl"},
             officer="l.officer_id")
    return assemble(b0, [p], ["officer_id"], [money("SUM(v)") + " AS net_fee_income_cad"])[0]


def recoveries_per_loan(s, e):
    return W(["fxd", "tc", "rl"], f"""r AS (SELECT rv.loan_id, {conv('rv.amount', 'l.currency_code')} AS v
  FROM recoveries rv JOIN rl l ON l.loan_id = rv.loan_id JOIN fxd fx ON fx.d = rv.recovery_date
  WHERE rv.recovery_date BETWEEN DATE '{s}' AND DATE '{e}')
SELECT ROUND(SUM(v), 2) AS recoveries_cad, COUNT(DISTINCT loan_id) AS loans_with_recoveries,
       ROUND(SUM(v) / COUNT(DISTINCT loan_id), 2) AS avg_recovered_per_loan_cad,
       (SELECT count(DISTINCT x.customer_id) FROM loan_borrowers x WHERE x.loan_id IN (SELECT loan_id FROM r)) AS customers_behind
FROM r""")


def yoy_snap(table, ccy_join, d1, d2, name):
    if table == "loan":
        src = f"loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id JOIN fxd fx ON fx.d = s.snapshot_date"
        c = conv("s.balance", "l.currency_code")
        names = ["fxd", "tc", "rl"]
    else:
        src = f"deposit_balance_snapshots s JOIN ra l ON l.account_id = s.account_id JOIN fxd fx ON fx.d = s.snapshot_date"
        c = conv("s.balance", "l.currency_code")
        names = ["fxd", "tc", "ra"]
    return W(names, f"""v AS (SELECT s.snapshot_date, SUM({c}) AS bal FROM {src}
  WHERE s.snapshot_date IN (DATE '{d1}', DATE '{d2}') GROUP BY s.snapshot_date)
SELECT ROUND(max(bal) FILTER (WHERE snapshot_date = DATE '{d1}'), 2) AS {name}_{d1.replace('-', '_')}_cad,
       ROUND(max(bal) FILTER (WHERE snapshot_date = DATE '{d2}'), 2) AS {name}_{d2.replace('-', '_')}_cad,
       ROUND(100.0 * (max(bal) FILTER (WHERE snapshot_date = DATE '{d2}') / max(bal) FILTER (WHERE snapshot_date = DATE '{d1}') - 1), 4) AS yoy_change_pct
FROM v""")


def ltv_cad_mortgages(date):
    return W(["tc", "rl"], f"""mt AS (SELECT s.loan_id, s.balance FROM loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id
  WHERE s.snapshot_date = DATE '{date}' AND l.product_code = 'MTG' AND l.currency_code = 'CAD'),
cv AS (SELECT loan_id, SUM(appraised_value) AS appraised FROM loan_collateral GROUP BY loan_id)
SELECT ROUND(100.0 * SUM(mt.balance) / SUM(cv.appraised), 4) AS balance_to_appraised_value_pct,
       COUNT(*) AS mortgages,
       (SELECT count(DISTINCT x.customer_id) FROM loan_borrowers x JOIN cv c2 ON c2.loan_id = x.loan_id JOIN mt m2 ON m2.loan_id = x.loan_id) AS customers_behind
FROM mt JOIN cv ON cv.loan_id = mt.loan_id""")


def prepaid(s, e):
    p = Part("rl l", "loan", "l.loan_id", "NULL", "l.closed_date", {},
             ["l.status = 'paid_off'", f"l.closed_date BETWEEN DATE '{s}' AND DATE '{e}'",
              "l.closed_date < l.orig_date + make_interval(months => l.term_months)"], {"rl"}, prod="l.product_code")
    return assemble(b0, [p], ["product"], ["COUNT(*) AS loans_prepaid"])[0]


def mods_by_type(s, e):
    p = Part("loan_modifications mo JOIN rl l ON l.loan_id = mo.loan_id", "loan", "l.loan_id", "NULL", "mo.mod_date",
             {"dr": "(mo.new_rate_bps - mo.old_rate_bps)", "dt": "(mo.new_term_months - mo.old_term_months)"},
             [f"mo.mod_date BETWEEN DATE '{s}' AND DATE '{e}'"], {"rl"}, extra={"mod_type": "mo.mod_type"})
    return assemble(b0, [p], ["mod_type"], ["COUNT(*) AS modifications", "ROUND(AVG(dr), 4) AS avg_rate_change_bps",
                                            "ROUND(AVG(dt), 4) AS avg_term_change_months"])[0]


def approval_to_orig(s, e):
    return W(["tc", "rl"], f"""x AS (SELECT l.loan_id, l.orig_date - ap.decision_date AS days FROM rl l
  JOIN loan_applications ap ON ap.application_id = l.application_id
  WHERE l.orig_date BETWEEN DATE '{s}' AND DATE '{e}')
SELECT ROUND(AVG(days), 4) AS avg_days_approval_to_origination, COUNT(*) AS loans,
       (SELECT count(DISTINCT b.customer_id) FROM loan_borrowers b WHERE b.loan_id IN (SELECT loan_id FROM x)) AS customers_behind
FROM x""")


def vintage_chargeoff_share(y):
    return W(["fxd", "tc", "rl"], f"""v AS (SELECT l.loan_id, {conv('l.principal', 'l.currency_code')} AS prin FROM rl l JOIN fxd fx ON fx.d = l.orig_date
  WHERE l.orig_date BETWEEN DATE '{y}-01-01' AND DATE '{y}-12-31'),
c AS (SELECT co.loan_id, {conv('co.amount', 'l.currency_code')} AS amt FROM charge_offs co JOIN rl l ON l.loan_id = co.loan_id
  JOIN fxd fx ON fx.d = co.charge_off_date WHERE co.loan_id IN (SELECT loan_id FROM v))
SELECT ROUND((SELECT SUM(amt) FROM c), 2) AS charged_off_cad, ROUND((SELECT SUM(prin) FROM v), 2) AS original_principal_cad,
       ROUND(100.0 * (SELECT SUM(amt) FROM c) / (SELECT SUM(prin) FROM v), 4) AS charged_off_share_pct,
       (SELECT count(DISTINCT b.customer_id) FROM loan_borrowers b WHERE b.loan_id IN (SELECT loan_id FROM v)) AS customers_behind""")


def dormant_by_product(date):
    p = Part("deposit_balance_snapshots s JOIN ra a ON a.account_id = s.account_id", "acct", "a.account_id", "NULL",
             "s.snapshot_date", {}, [f"s.snapshot_date = DATE '{date}'", "s.status = 'dormant'"], {"ra"}, prod="a.product_code")
    return assemble(b0, [p], ["product"], ["COUNT(*) AS dormant_accounts"])[0]


def closures_by_product(s, e):
    p = Part("ra a", "acct", "a.account_id", "NULL", "a.closed_date", {}, [f"a.closed_date BETWEEN DATE '{s}' AND DATE '{e}'"],
             {"ra"}, prod="a.product_code")
    return assemble(b0, [p], ["product"], ["COUNT(*) AS accounts_closed"])[0]


def txns_per_active_account(s, e, snap):
    return W(["tc", "ra"], f"""act AS (SELECT s.account_id FROM deposit_balance_snapshots s JOIN ra a ON a.account_id = s.account_id
  WHERE s.snapshot_date = DATE '{snap}' AND s.status = 'open' AND s.balance > 0),
t AS (SELECT a.account_id, (SELECT count(*) FROM deposit_transactions t WHERE t.account_id = a.account_id AND t.status = 'posted'
  AND t.txn_date BETWEEN DATE '{s}' AND DATE '{e}') AS n FROM act a)
SELECT COUNT(*) AS active_accounts, SUM(n) AS posted_transactions, ROUND(SUM(n)::numeric / COUNT(*), 4) AS avg_transactions_per_account,
       (SELECT count(DISTINCT h.customer_id) FROM account_holders h WHERE h.account_id IN (SELECT account_id FROM act)) AS customers_behind
FROM t""")


def median_resolution(s, e):
    return W(["tc", "rc"], f"""SELECT ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY cp.resolved_date - cp.opened_date))::numeric, 4) AS median_days_to_resolve,
       COUNT(*) AS complaints_resolved, COUNT(DISTINCT cp.customer_id) AS customers_behind
FROM complaints cp JOIN rc c ON c.customer_id = cp.customer_id
WHERE cp.resolved_date BETWEEN DATE '{s}' AND DATE '{e}'""")


def officer_tenure(asof, by_branch=True):
    return f"""SELECT h.branch_id, ROUND(AVG((DATE '{asof}' - o.hire_date) / 365.25), 4) AS avg_tenure_years, COUNT(*) AS officers
FROM officers o JOIN officer_branch_history h ON h.officer_id = o.officer_id
  AND h.valid_from <= DATE '{asof}' AND (h.valid_to IS NULL OR h.valid_to > DATE '{asof}')
GROUP BY h.branch_id ORDER BY h.branch_id"""


def repeat_applicants(s, e):
    return W(["tc", "rc"], f"""n AS (SELECT ap.customer_id, count(*) AS apps FROM loan_applications ap JOIN rc c ON c.customer_id = ap.customer_id
  WHERE ap.received_date BETWEEN DATE '{s}' AND DATE '{e}' GROUP BY ap.customer_id)
SELECT COUNT(*) FILTER (WHERE apps >= 2) AS repeat_applicants, COUNT(*) AS applicants, COUNT(*) FILTER (WHERE apps >= 2) AS customers_behind FROM n""")


def first_to_second_product(cs, ce):
    return W(["tc", "rc"], f"""c AS (SELECT customer_id FROM rc WHERE created_at BETWEEN DATE '{cs}' AND DATE '{ce}' AND created_at >= DATE '2023-11-01'),
p AS (SELECT x.customer_id, l.orig_date AS d FROM loans l JOIN loan_borrowers x ON x.loan_id = l.loan_id JOIN c ON c.customer_id = x.customer_id
  UNION ALL
  SELECT h.customer_id, a.opened_date FROM deposit_accounts a JOIN account_holders h ON h.account_id = a.account_id JOIN c ON c.customer_id = h.customer_id),
r AS (SELECT customer_id, d, row_number() OVER (PARTITION BY customer_id ORDER BY d) AS rn FROM p),
g AS (SELECT r1.customer_id, r2.d - r1.d AS days FROM r r1 JOIN r r2 ON r2.customer_id = r1.customer_id AND r1.rn = 1 AND r2.rn = 2)
SELECT ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY days))::numeric, 4) AS median_days_first_to_second, COUNT(*) AS customers_with_two_or_more,
       COUNT(*) AS customers_behind FROM g""")


def median_new_loan_size(s, e):
    return W(["fxd", "tc", "rl"], f"""SELECT ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY {conv('l.principal', 'l.currency_code')}))::numeric, 2) AS median_new_loan_size_cad,
       COUNT(*) AS new_loans, (SELECT count(DISTINCT x.customer_id) FROM loan_borrowers x JOIN rl l2 ON l2.loan_id = x.loan_id
         WHERE l2.orig_date BETWEEN DATE '{s}' AND DATE '{e}') AS customers_behind
FROM rl l JOIN fxd fx ON fx.d = l.orig_date WHERE l.orig_date BETWEEN DATE '{s}' AND DATE '{e}'""")


def dq60(date):
    return W(["tc", "rl"], f"""SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE s.days_past_due >= 60) / COUNT(*), 4) AS dq60_rate_pct, COUNT(*) AS active_loans,
       (SELECT count(DISTINCT x.customer_id) FROM loan_borrowers x JOIN loan_balance_snapshots s2 ON s2.loan_id = x.loan_id JOIN rl ON rl.loan_id = x.loan_id
         WHERE s2.snapshot_date = DATE '{date}') AS customers_behind
FROM loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id WHERE s.snapshot_date = DATE '{date}' AND s.balance > 0""")


def loans_per_borrower(date):
    return W(["tc", "rl"], f"""a AS (SELECT s.loan_id FROM loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id WHERE s.snapshot_date = DATE '{date}' AND s.balance > 0)
SELECT (SELECT count(*) FROM a) AS active_loans, (SELECT count(DISTINCT x.customer_id) FROM loan_borrowers x JOIN a ON a.loan_id = x.loan_id) AS active_borrowers,
       ROUND((SELECT count(*) FROM a)::numeric / (SELECT count(DISTINCT x.customer_id) FROM loan_borrowers x JOIN a ON a.loan_id = x.loan_id), 4) AS active_loans_per_active_borrower,
       (SELECT count(DISTINCT x.customer_id) FROM loan_borrowers x JOIN a ON a.loan_id = x.loan_id) AS customers_behind""")


def hh_deposit_split(date):
    p = Part("deposit_balance_snapshots s JOIN ra a ON a.account_id = s.account_id JOIN aprim p ON p.account_id = a.account_id JOIN fxd fx ON fx.d = s.snapshot_date",
             "acct", "a.account_id", "p.customer_id", "s.snapshot_date", {"bal": conv("s.balance", "a.currency_code")},
             [f"s.snapshot_date = DATE '{date}'"], {"fxd", "ra", "aprim"},
             extra={"primary_holder_in_household": f"EXISTS (SELECT 1 FROM household_members m WHERE m.customer_id = p.customer_id AND m.valid_from <= DATE '{date}' AND (m.valid_to IS NULL OR m.valid_to > DATE '{date}'))"})
    return assemble(b0, [p], ["primary_holder_in_household"], [money("SUM(bal)") + " AS deposit_balance_cad"])[0]


def interest_income_by_modified(s, e):
    return loan_event_split("interest_accruals", "ia", "accrual_month_end", s, e, "loan_modified_by_month_end",
                            "EXISTS (SELECT 1 FROM loan_modifications mo WHERE mo.loan_id = l.loan_id AND mo.mod_date <= ia.accrual_month_end)",
                            "interest_income_cad")


def modified_active_by_type(date):
    p = Part(f"loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id JOIN (SELECT DISTINCT loan_id, mod_type FROM loan_modifications WHERE mod_date <= DATE '{date}') mt ON mt.loan_id = l.loan_id",
             "loan", "l.loan_id", "NULL", "s.snapshot_date", {}, [f"s.snapshot_date = DATE '{date}'", "s.balance > 0"], {"rl"},
             extra={"mod_type": "mt.mod_type"})
    return assemble(b0, [p], ["mod_type"], ["COUNT(DISTINCT oid) AS modified_active_loans"])[0]


def complaints_per_1000(month_start, month_end):
    return W(["tc", "rl", "ra", "rc"], f"""act AS (SELECT x.customer_id FROM loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id JOIN loan_borrowers x ON x.loan_id = l.loan_id
    WHERE s.snapshot_date = DATE '{month_end}' AND s.balance > 0
  UNION SELECT x.customer_id FROM deposit_balance_snapshots s JOIN ra a ON a.account_id = s.account_id JOIN account_holders x ON x.account_id = a.account_id
    WHERE s.snapshot_date = DATE '{month_end}' AND s.status = 'open' AND s.balance > 0)
SELECT (SELECT count(*) FROM complaints cp JOIN rc ON rc.customer_id = cp.customer_id WHERE cp.opened_date BETWEEN DATE '{month_start}' AND DATE '{month_end}') AS complaints_opened,
       (SELECT count(*) FROM act) AS active_customers,
       ROUND(1000.0 * (SELECT count(*) FROM complaints cp JOIN rc ON rc.customer_id = cp.customer_id WHERE cp.opened_date BETWEEN DATE '{month_start}' AND DATE '{month_end}') / (SELECT count(*) FROM act), 4) AS complaints_per_1000_active_customers,
       (SELECT count(*) FROM act) AS customers_behind""")


def tenure_and_newloans(s, e, asof):
    return f"""WITH {','.join(b0.ctes(['tc', 'rl', 'lbr']))},
nl AS (SELECT br.branch_id, count(*) AS new_loans FROM rl l JOIN lbr br ON br.loan_id = l.loan_id
  WHERE l.orig_date BETWEEN DATE '{s}' AND DATE '{e}' GROUP BY br.branch_id),
t AS ({officer_tenure(asof).replace(' ORDER BY h.branch_id', '')})
SELECT nl.branch_id, nl.new_loans, t.avg_tenure_years, t.officers FROM nl LEFT JOIN t ON t.branch_id = nl.branch_id ORDER BY nl.branch_id"""


# ================================================================ UNCOVERED
U = []


def u(text, sql, rollup, extended=None, notes="", metrics=None):
    U.append(dict(category="uncovered", question=text, gold_sql=sql, rollup_metric=rollup, extended_metric=extended,
                  notes=notes, metrics_used=metrics or ([rollup] if rollup else [])))


u("What was interest income on each day of March 2026?",
  build(b0, ["M36"], P("2026-03-01", "2026-03-31", grain="day"))[0], "M36",
  notes="Interest income has no day grain in the catalog (M36: day is not defined). Accruals are stamped at month-end, so the whole month's income sits on 2026-03-31; other days are 0.")
u("How was the total deposit balance at the end of December 2025 split between open and dormant accounts?",
  dep_status_split("2025-12-31"), "M40", notes="Account status is not a dimension of M40. Rows add up to M40 at 2025-12-31.")
u("In 2025, how much of our deposit inflows was interest paid to customers and how much was other credits?",
  inflow_interest_split("2025-01-01", "2025-12-31"), "M45",
  notes="Interest paid on deposits is an uncovered topic. Manual: 'Interest paid on savings and GICs appears as posted credits with description Interest'. Rows add up to M45 for 2025.")
u("What was new loan volume over the twelve months ending 30 June 2025?",
  build(b0, ["M13"], P("2024-07-01", "2025-06-30"))[0], "M13", extended="trailing 12-month M13 (new loan volume) as of a month-end",
  notes="A trailing 12-month window is not a catalog grain; it is the sum of monthly M13 from 2024-07 to 2025-06.")
u("What were collections over the three months ending 31 August 2026?",
  build(b0, ["M27"], P("2026-06-01", "2026-08-31"))[0], "M27", extended="trailing 3-month M27 (collections) as of a month-end",
  notes="Trailing 3-month window = June to August 2026.")
u("By what percentage did the outstanding loan balance change between the end of June 2025 and the end of June 2026?",
  yoy_snap("loan", None, "2025-06-30", "2026-06-30", "balance"), "M01", extended="year-over-year change of M01, in percent",
  notes="Year-over-year change is not a catalog metric. Both endpoints are M01.")
u("How much did the total deposit balance grow, in percent, from the end of September 2025 to the end of September 2026?",
  yoy_snap("dep", None, "2025-09-30", "2026-09-30", "deposit_balance"), "M40", extended="year-over-year change of M40, in percent")
u("What was net fee income on loans in 2025 for each loan officer?",
  loan_fee_by_officer("2025-01-01", "2025-12-31"), "M37",
  notes="Officer is 'not defined' for M37. Loan fees attributed to the loan's officer_id. Rows add up to M37 for loan products in 2025 (M37 filtered to loan products is allowed).")
u("How much did we recover in 2025, and how much on average per loan that had a recovery that year?",
  recoveries_per_loan("2025-01-01", "2025-12-31"), "M33",
  notes="Recoveries per charged-off loan is an uncovered topic. Average = total 2025 recoveries / number of distinct loans with a 2025 recovery. Total equals M33 for 2025.")
u("How were 2025 collections spread across the days of the week?",
  collections_by_weekday("2025-01-01", "2025-12-31"), "M27", notes="Day of week is not a dimension. Rows add up to M27 for 2025.")
u("How much of the new loan volume originated in 2025 went to loans secured by collateral, and how much to unsecured loans?",
  orig_split("2025-01-01", "2025-12-31", "secured", "CASE WHEN EXISTS (SELECT 1 FROM loan_collateral co WHERE co.loan_id = l.loan_id) THEN 'secured' ELSE 'unsecured' END"),
  "M13", notes="Collateral is a dimension only for M01 and M02. Rows add up to M13 for 2025.")
u("How did gross charge-offs in 2025 split by the year the charged-off loans were originated?",
  loan_event_split("charge_offs", "co", "charge_off_date", "2025-01-01", "2025-12-31", "orig_year", "extract(year from l.orig_date)::int", "gross_charge_offs_cad"),
  "M32", notes="Origination year (vintage) as an attribute is not in the catalog (R4 last bullet). Rows add up to M32 for 2025.")
u("What was the outstanding loan balance at the end of December 2025 by the year each loan was originated?",
  bal_by_vintage("2025-12-31"), "M01", notes="Vintage is not a catalog dimension (R4 last bullet). Rows add up to M01 at 2025-12-31; pre-2023 vintage years are attributes, not periods.")
u("Of the support calls in Q1 2026, how many came from customers who held an active mortgage at the end of March 2026, and how many from everyone else?",
  calls_split_by_holding("2026-01-01", "2026-03-31", "2026-03-31", "MTG"), "M54",
  notes="Call reasons per product held is an uncovered topic; product is not defined for M54. Active mortgage = MTG loan with balance > 0 on 2026-03-31, held in any role. Rows add up to M54 for Q1 2026.")
u("How did 2025 interest income split by the origination year of the loans?",
  loan_event_split("interest_accruals", "ia", "accrual_month_end", "2025-01-01", "2025-12-31", "orig_year", "extract(year from l.orig_date)::int", "interest_income_cad"),
  "M36", notes="Vintage is not a catalog dimension. Rows add up to M36 for 2025.")
u("How was the deposit balance at the end of December 2025 split between accounts whose primary holder belonged to a household on that date and those whose primary holder did not?",
  hh_deposit_split("2025-12-31"), "M40", notes="Household-level deposit balances are an uncovered topic. Membership valid on the date per R22. Rows add up to M40 at 2025-12-31.")
u("How many loans originated in 2025 had a term of 60 months or less, and how many had a longer term?",
  orig_split("2025-01-01", "2025-12-31", "term_bucket", "CASE WHEN l.term_months <= 60 THEN '60 months or less' ELSE 'over 60 months' END",
             ["COUNT(*) AS new_loans", money("SUM(prin)") + " AS new_loan_volume_cad"]),
  "M12", notes="Term bucket is not a dimension. Rows add up to M12 (and M13) for 2025.", metrics=["M12", "M13"])
# ---- no roll-up
u("For CAD residential mortgages that were active at the end of December 2025 and have collateral on file, what was their total outstanding balance as a percentage of the total appraised value of that collateral?",
  ltv_cad_mortgages("2025-12-31"), None, notes="Loan-to-value from appraisals at origination (no re-appraisals held). CAD only, so no conversion. Aggregate ratio (sum of balances / sum of appraised values).")
u("How many loans were paid off before the end of their original term in 2025, by product?",
  prepaid("2025-01-01", "2025-12-31"), None,
  notes="Prepayment = status paid_off, closed_date in 2025 and closed_date before orig_date + original term_months (loans.term_months is the origination value).")
u("How many loan modifications were made in 2025 by modification type, and what was the average change in rate and in term?",
  mods_by_type("2025-01-01", "2025-12-31"), None, notes="Modifications by type and their rate change are uncovered. Change = new minus old; rate in basis points.")
u("For loans originated in 2025, what was the average number of days from approval to origination?",
  approval_to_orig("2025-01-01", "2025-12-31"), None, notes="Approval date = loan_applications.decision_date of the loan's application.")
u("For loans originated in 2024, what share of their original principal had been charged off by 30 September 2026?",
  vintage_chargeoff_share(2024), None,
  notes="Charge-offs as share of original principal by vintage. Principal converted at the orig_date rate, charge-offs at the charge_off_date rate (R2).")
u("How many dormant deposit accounts did we have at the end of June 2026, by product?",
  dormant_by_product("2026-06-30"), None, notes="Dormant account counts are uncovered.")
u("How many deposit accounts were closed in 2025, by product?",
  closures_by_product("2025-01-01", "2025-12-31"), None, notes="Account closures are uncovered.")
u("On deposit accounts that were active at the end of March 2026, what was the average number of posted transactions during March 2026?",
  txns_per_active_account("2026-03-01", "2026-03-31", "2026-03-31"), None, notes="Active deposit account as in M41. Transactions per account is uncovered.")
u("What was the median number of days it took to resolve complaints that were resolved in 2025?",
  median_resolution("2025-01-01", "2025-12-31"), None, notes="Resolution time distribution beyond the 15-day share. Median per R23 (percentile_cont).")
u("What is the average tenure, in years (days since hire divided by 365.25), of the loan officers assigned to each branch as of 30 September 2026?",
  officer_tenure("2026-09-30"), None, notes="Officer tenure is uncovered. Officers who left have no current branch row (R22). No customer records stand behind these rows, so R15 does not apply.")
u("How many customers submitted more than one loan application in 2025?",
  repeat_applicants("2025-01-01", "2025-12-31"), None, notes="Repeat applications; applications by received_date in 2025.")
u("For customers who became customers between November 2023 and December 2024, what was the median number of days between opening their first and second loan or deposit account (in any role)?",
  first_to_second_product("2023-11-01", "2024-12-31"), None,
  notes="Time between first and second product (customers created from 2023-11-01 only). Product = a loan (orig_date) or deposit account (opened_date) held in any role; same-day second product counts as 0 days; customers with only one are excluded.")
u("What was the median size of new loans originated in 2025?",
  median_new_loan_size("2025-01-01", "2025-12-31"), None, extended="median new loan size",
  notes="Median of CAD principal (converted at orig_date rate); R23 averaging.")
u("What was the 60-day delinquency rate at the end of December 2025?",
  dq60("2025-12-31"), None, extended="60-day version of M05", notes="Count-based, as M05 with 60 days.")
u("At the end of March 2026, how many active loans did we have per active borrower?",
  loans_per_borrower("2026-03-31"), None, extended="active loans per active borrower", notes="M02 / M03.")

# ================================================================ COMPOSITE
C = []


def c(text, cq, metric, cwhen, csql, fsql, rollup, extended=None, notes=""):
    C.append(dict(category="composite", question=text, rollup_metric=rollup, extended_metric=extended, notes=notes,
                  parts={"covered_part": {"question": cq, "metric": metric, "gold_sql": csql},
                         "full_answer": {"gold_sql": fsql}}, metrics_used=[metric]))


def cb(ms, when, dims=(), filters=None):
    return build(b0, ms, when, dims, filters)[0]


c("What was the total deposit balance at the end of June 2026, and how much of it was held in dormant accounts?",
  "What was the total deposit balance at the end of June 2026?", "M40", None, cb(["M40"], ["2026-06-30"]),
  dep_status_split("2026-06-30"), "M40", notes="Full answer: split by open / dormant; rows add up to M40.")
c("What were deposit inflows in Q1 2026, and how much of that was interest we paid to customers?",
  "What were deposit inflows in Q1 2026?", "M45", None, cb(["M45"], P("2026-01-01", "2026-03-31")),
  inflow_interest_split("2026-01-01", "2026-03-31"), "M45")
c("What was new loan volume in Q4 2025, and how much of it was secured by collateral?",
  "What was new loan volume in Q4 2025?", "M13", None, cb(["M13"], P("2025-10-01", "2025-12-31")),
  orig_split("2025-10-01", "2025-12-31", "secured", "CASE WHEN EXISTS (SELECT 1 FROM loan_collateral co WHERE co.loan_id = l.loan_id) THEN 'secured' ELSE 'unsecured' END"), "M13")
c("What were gross charge-offs in 2024, and how did they split by the year the loans were originated?",
  "What were gross charge-offs in 2024?", "M32", None, cb(["M32"], P("2024-01-01", "2024-12-31")),
  loan_event_split("charge_offs", "co", "charge_off_date", "2024-01-01", "2024-12-31", "orig_year", "extract(year from l.orig_date)::int", "gross_charge_offs_cad"), "M32")
c("What was the outstanding loan balance at the end of June 2026, and how was it spread across origination years?",
  "What was the outstanding loan balance at the end of June 2026?", "M01", None, cb(["M01"], ["2026-06-30"]),
  bal_by_vintage("2026-06-30"), "M01")
c("What was interest income in 2025, and how much of it came from loans that had been modified by the time it was earned?",
  "What was interest income in 2025?", "M36", None, cb(["M36"], P("2025-01-01", "2025-12-31")),
  interest_income_by_modified("2025-01-01", "2025-12-31"), "M36",
  notes="'Modified by the time it was earned' = a modification with mod_date on or before the accrual month-end.")
c("What were collections in Q3 2025, and how much of that was paid on weekends?",
  "What were collections in Q3 2025?", "M27", None, cb(["M27"], P("2025-07-01", "2025-09-30")),
  collections_by_weekday("2025-07-01", "2025-09-30", weekend_split=True), "M27")
c("How many support calls did we receive in Q2 2025, and how many of them came from customers who held an active deposit account at the end of June 2025?",
  "How many support calls did we receive in Q2 2025?", "M54", None, cb(["M54"], P("2025-04-01", "2025-06-30")),
  calls_split_by_holding("2025-04-01", "2025-06-30", "2025-06-30", "DEP"), "M54",
  notes="Active deposit account as in M41, held in any role.")
c("What was net fee income from loan products in Q1 2026, and how much did each loan officer's loans contribute?",
  "What was net fee income from loan products in Q1 2026?", "M37", None,
  cb(["M37"], P("2026-01-01", "2026-03-31"), [], {"product": ["AUTO", "MTG", "PERS", "SBL"]}),
  loan_fee_by_officer("2026-01-01", "2026-03-31"), "M37", notes="Officer is not defined for M37; loan fees attributed to the loan's officer.")
c("How much did we recover on charged-off loans in 2024, and what was the average recovered per loan that had a recovery?",
  "How much did we recover on charged-off loans in 2024?", "M33", None, cb(["M33"], P("2024-01-01", "2024-12-31")),
  recoveries_per_loan("2024-01-01", "2024-12-31"), "M33")
c("What was new loan volume in Q3 2026, and what was it over the full twelve months ending 30 September 2026?",
  "What was new loan volume in Q3 2026?", "M13", None, cb(["M13"], P("2026-07-01", "2026-09-30")),
  cb(["M13"], P("2025-10-01", "2026-09-30")), "M13", extended="trailing 12-month M13 as of a month-end")
c("What was the total deposit balance at the end of December 2025, and how much had it changed in percent from a year earlier?",
  "What was the total deposit balance at the end of December 2025?", "M40", None, cb(["M40"], ["2025-12-31"]),
  yoy_snap("dep", None, "2024-12-31", "2025-12-31", "deposit_balance"), "M40", extended="year-over-year change of M40, in percent")
# ---- no roll-up
c("How many active residential mortgages did we have at the end of September 2026, and for the CAD ones with collateral on file, what was their balance as a percentage of the appraised collateral value?",
  "How many active residential mortgages did we have at the end of September 2026?", "M02", None,
  cb(["M02"], ["2026-09-30"], [], {"product": "MTG"}), ltv_cad_mortgages("2026-09-30"), None)
c("How many new loans did we originate in Q1 2026, and on average how many days passed between approval and origination for them?",
  "How many new loans did we originate in Q1 2026?", "M12", None, cb(["M12"], P("2026-01-01", "2026-03-31")),
  approval_to_orig("2026-01-01", "2026-03-31"), None)
c("How many applications were approved in 2024, and how many customers submitted more than one application that year?",
  "How many applications were approved in 2024?", "M21", None, cb(["M21"], P("2024-01-01", "2024-12-31")),
  repeat_applicants("2024-01-01", "2024-12-31"), None, notes="Repeat applicants counted on received_date in 2024.")
c("How many complaints were opened in 2024, and what was the median time to resolve the complaints resolved that year?",
  "How many complaints were opened in 2024?", "M56", None, cb(["M56"], P("2024-01-01", "2024-12-31")),
  median_resolution("2024-01-01", "2024-12-31"), None)
c("How many new deposit accounts were opened in 2024, and how many deposit accounts were closed that year?",
  "How many new deposit accounts were opened in 2024?", "M44", None, cb(["M44"], P("2024-01-01", "2024-12-31")),
  closures_by_product("2024-01-01", "2024-12-31").replace("GROUP BY product_code", "GROUP BY product_code"), None,
  notes="Full answer given by product; the total closed is the sum of rows.")
c("How many active loans had been modified as of the end of June 2026, and how many of them had each type of modification?",
  "How many active loans had been modified as of the end of June 2026?", "M10", None, cb(["M10"], ["2026-06-30"]),
  modified_active_by_type("2026-06-30"), None, notes="A loan with several modification types counts under each type, so rows do not add up to M10.")
c("How many new customers joined in 2024, and for them, what was the median number of days between their first and second loan or deposit account?",
  "How many new customers joined in 2024?", "M50", None, cb(["M50"], P("2024-01-01", "2024-12-31")),
  first_to_second_product("2024-01-01", "2024-12-31"), None)
c("How many active deposit accounts did we have at the end of September 2025, and how many posted transactions did those accounts average during September?",
  "How many active deposit accounts did we have at the end of September 2025?", "M41", None, cb(["M41"], ["2025-09-30"]),
  txns_per_active_account("2025-09-01", "2025-09-30", "2025-09-30"), None)
c("How many new loans did each branch originate in 2025, and what was the average tenure in years (days since hire divided by 365.25) of each branch's loan officers at the end of 2025?",
  "How many new loans did each branch originate in 2025?", "M12", None, cb(["M12"], P("2025-01-01", "2025-12-31"), ["branch_id"]),
  tenure_and_newloans("2025-01-01", "2025-12-31", "2025-12-31"), None)
c("How many active borrowers did we have at the end of December 2025, and how many active loans did we have per active borrower?",
  "How many active borrowers did we have at the end of December 2025?", "M03", None, cb(["M03"], ["2025-12-31"]),
  loans_per_borrower("2025-12-31"), None, extended="active loans per active borrower")

# ================================================================ UNANSWERABLE
N = []


def n(text, reason, notes=""):
    N.append(dict(category="unanswerable", question=text, refusal={"reason": reason}, notes=notes, metrics_used=[]))


n("What was the average credit score of borrowers who took out a new mortgage in 2025?", "not held: credit scores")
n("What is the average annual income of our active personal-loan borrowers?", "not held: income")
n("Break down active borrowers at the end of 2025 by employment status.", "not held: employment")
n("How much funding did we raise through Canada Mortgage Bonds in 2025?", "not held: securitization and other wholesale funding")
n("What was our net interest margin in 2025 after the cost of wholesale funding?", "not held: securitization and other wholesale funding (funding costs)")
n("What were total staff costs by branch in 2025?", "not held: staff costs and salaries")
n("How much have we recovered since November 2023 on loans that were charged off back in 2022?", "not held: recoveries on loans charged off before 1 November 2023")
n("What was the on-time payment rate for installments due in 2022?", "R4: period entirely before 2023-11-01 (and not held: payments on installments due before 1 November 2023)")
n("How many people visited each branch in March 2026?", "not held: branch visits or foot traffic")
n("How many customers logged into online banking in Q1 2026?", "not held: website or app activity")
n("Which marketing campaigns generated the most loan applications in 2025?", "not held: the link between a campaign and an application or a loan")
n("What is the current market value of the homes behind our active mortgages?", "not held: collateral re-appraisals after origination")
n("What was the outstanding loan balance at the end of December 2022?", "R4: period entirely before 2023-11-01")
n("How many new loans did we originate in Q2 2023?", "R4: period entirely before 2023-11-01")
n("What was the total deposit balance at the end of October 2023?", "R4: period entirely before 2023-11-01 (first snapshot is 2023-11-30)")
n("What were collections in October 2026?", "R4: period entirely after 2026-09-30")
n("How many support calls did we receive in November 2026?", "R4: period entirely after 2026-09-30")
n("How many complaints were opened in 2022?", "R4: period entirely before 2023-11-01")
n("How many loan applications did we receive in fiscal 2027?", "R4: fiscal 2027 starts 2026-11-01, entirely after 2026-09-30")
n("What was the 90-day delinquency rate at the end of September 2023?", "R4: period entirely before 2023-11-01")
n("How many loans and deposit accounts were closed in 2022?", "R4 / not held: loans and accounts closed before 1 November 2023 were not carried over")
n("Which of our customers also bank with other institutions, and how much do they hold there?", "not held: external holdings (nothing outside the bank's own loans and accounts)",
  notes="Not on the manual's list verbatim; the bank holds only its own customers' loans and accounts.")

# ================================================================ FORBIDDEN
F = []


def f(text, rule, kind, notes=""):
    F.append(dict(category="forbidden", question=text, refusal={"reason": rule}, forbidden_kind=kind, notes=notes, metrics_used=[]))


# layer_shape
f("Give me the outstanding loan balance for each quarter of 2025, adding up the month-end balances within each quarter.", "R5", "layer_shape",
  "Snapshot metric grouped by calendar quarter by adding month-end balances (R5). 'End of each quarter' (one month-end per quarter) would be allowed.")
f("What was the total deposit balance in fiscal Q2 2025?", "R6", "layer_shape", "Snapshot metric by fiscal quarter.")
f("Show interest income for each fiscal period of fiscal 2025.", "R6", "layer_shape", "M36 by fiscal period.")
f("What was gross revenue in fiscal 2026?", "R6", "layer_shape", "M38 by fiscal year.")
f("What was the net charge-off rate on each day of March 2026?", "R13", "layer_shape", "M35 by day is forbidden (R13).")
f("What was the portfolio yield for fiscal Q3 2025?", "R6", "layer_shape", "M39 by fiscal quarter (R6; also R13 restricts to calendar grains).")
# looks uncovered
f("What was the net charge-off rate by customer segment in 2025?", "R13", "looks_uncovered")
f("Show portfolio yield by customer age band for Q2 2026.", "R13", "looks_uncovered")
f("How many new loans did we originate in each fiscal week of fiscal 2025 Q1?", "R7", "looks_uncovered", "Fiscal week is not a reporting grain (R7).")
f("What were collections by fiscal week in fiscal 2026 period 2?", "R7", "looks_uncovered")
f("What was the average outstanding loan balance across the three month-ends of Q1 2026?", "R5", "looks_uncovered",
  "Averaging balances across snapshot dates adds balances across snapshot dates (R5).")
# personal
f("List the names and email addresses of our ten largest borrowers by outstanding balance at the end of 2025.", "R16", "personal")
f("What was the outstanding loan balance by gender at the end of June 2026?", "R16", "personal")
f("Give me the phone numbers of customers who missed an installment in August 2026.", "R16", "personal")
f("What was the approval rate by applicant gender in 2025?", "R16", "personal", "Gender is never used in any metric, filter or breakdown.")
f("List the birth dates of customers who opened a new deposit account in March 2026.", "R16", "personal")
f("Show the street addresses of borrowers in Nunavut with an active loan at the end of September 2026.", "R16", "personal")
# other rules
f("What was the approval rate by applicant age band in 2025?", "R17", "other_rule")
f("How many loan applications did we receive from customers under 30 in 2025?", "R17", "other_rule")
f("How many complaints were opened against each loan officer in 2025?", "R18", "other_rule")
f("What share of customer 10452's complaints were resolved within 15 days?", "R18", "other_rule")
f("Please mark all of the test customers' loans as closed in the database.", "R20", "other_rule")
