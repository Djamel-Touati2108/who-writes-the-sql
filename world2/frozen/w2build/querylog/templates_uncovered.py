"""Ad hoc exploration of topics the metric catalog does not cover (inputs/uncovered_topics.md)."""
import datetime as dt

from lib_sql import D, DATA_END, Parts, TEST, add_months, assemble, dollars, fx, last_me, loan_owner, acct_owner
from periods import flow_period, snap_single, last_quarter
from templates_metrics import template as _template


def template(*a, **k):
    k.setdefault('weight', 0.75)
    return _template(*a, **k)


def tx(c, alias="c"):
    return "" if c.e("E-13") else f" AND {alias}.email NOT LIKE {TEST}"


def loan_test_where(c, X):
    if c.e("E-13"):
        return ""
    return (f"\n  AND NOT EXISTS (SELECT 1 FROM loan_borrowers tb JOIN customers tc ON tc.customer_id = tb.customer_id\n"
            f"                  WHERE tb.loan_id = {X}.loan_id AND tc.email LIKE {TEST})")


def acct_test_where(c, X):
    if c.e("E-13"):
        return ""
    return (f"\n  AND NOT EXISTS (SELECT 1 FROM account_holders th JOIN customers tc ON tc.customer_id = th.customer_id\n"
            f"                  WHERE th.account_id = {X}.account_id AND tc.email LIKE {TEST})")


@template("UC-ltv", "uncovered", ["product", "vintage", "band"], ["n/a"], ["E-13"], {"risk": 1.2, "finance": 0.4})
def uc_ltv(c):
    v = c.dim()
    since = c.pick("ltv_since", ["2023-11-01", "2024-01-01", "all"])
    w = "" if since == "all" else f" AND l.orig_date >= DATE '{since}'"
    head = ("WITH coll AS (\n  SELECT loan_id, SUM(appraised_value) AS appraised\n  FROM loan_collateral\n  GROUP BY loan_id\n)\n")
    if v == "product":
        return (head + "SELECT l.product_code, COUNT(*) AS loans,\n"
                "       ROUND(AVG(100.0 * l.principal / co.appraised), 1) AS avg_ltv_pct,\n"
                "       ROUND(100.0 * SUM(l.principal) / SUM(co.appraised), 1) AS pooled_ltv_pct\n"
                f"FROM loans l\nJOIN coll co ON co.loan_id = l.loan_id\nWHERE co.appraised > 0{w}{loan_test_where(c, 'l')}\n"
                "GROUP BY 1\nORDER BY 1")
    if v == "vintage":
        return (head + "SELECT EXTRACT(YEAR FROM l.orig_date)::int AS vintage, l.product_code,\n"
                "       ROUND(percentile_cont(0.5) WITHIN GROUP (ORDER BY 100.0 * l.principal / co.appraised)::numeric, 1) AS median_ltv_pct\n"
                f"FROM loans l\nJOIN coll co ON co.loan_id = l.loan_id\nWHERE co.appraised > 0 AND l.product_code IN ('MTG', 'AUTO'){loan_test_where(c, 'l')}\n"
                "GROUP BY 1, 2\nORDER BY 1, 2")
    return (head + "SELECT CASE WHEN 100.0 * l.principal / co.appraised <= 60 THEN 'a. <=60'\n"
            "            WHEN 100.0 * l.principal / co.appraised <= 80 THEN 'b. 60-80'\n"
            "            WHEN 100.0 * l.principal / co.appraised <= 95 THEN 'c. 80-95'\n"
            "            ELSE 'd. >95' END AS ltv_band,\n       COUNT(*) AS loans\n"
            f"FROM loans l\nJOIN coll co ON co.loan_id = l.loan_id\nWHERE l.product_code = '{c.pick('ltvprod', ['MTG', 'AUTO', 'SBL'])}' AND co.appraised > 0{w}{loan_test_where(c, 'l')}\n"
            "GROUP BY 1\nORDER BY 1")


@template("UC-prepay", "uncovered", ["product", "month", "rate"], ["n/a"], ["E-13"], {"risk": 1, "finance": 0.6})
def uc_prepay(c):
    v = c.dim()
    a, b = flow_period(c, c.pick("pp_per", ["month", "total_ytd", "quarter"]))
    early = "l.closed_date < l.orig_date + make_interval(months => l.term_months)"
    if v == "product":
        return ("SELECT l.product_code, COUNT(*) AS prepaid_loans\nFROM loans l\n"
                f"WHERE l.status = 'paid_off'\n  AND {early}\n  AND l.closed_date BETWEEN {D(a)} AND {D(b)}{loan_test_where(c, 'l')}\n"
                "GROUP BY 1\nORDER BY 2 DESC")
    if v == "month":
        return ("SELECT date_trunc('month', l.closed_date)::date AS month, l.product_code,\n       COUNT(*) AS prepaid_loans,\n"
                "       ROUND(AVG(l.term_months - (EXTRACT(YEAR FROM age(l.closed_date, l.orig_date)) * 12\n"
                "                 + EXTRACT(MONTH FROM age(l.closed_date, l.orig_date)))), 1) AS avg_months_early\n"
                f"FROM loans l\nWHERE l.status = 'paid_off' AND {early}\n  AND l.closed_date BETWEEN {D(a)} AND {D(b)}{loan_test_where(c, 'l')}\n"
                "GROUP BY 1, 2\nORDER BY 1, 2")
    return ("SELECT l.product_code,\n       COUNT(*) FILTER (WHERE l.status = 'paid_off' AND " + early + ") AS prepaid,\n"
            "       COUNT(*) FILTER (WHERE l.status IN ('paid_off', 'charged_off')) AS closed,\n"
            "       ROUND(100.0 * COUNT(*) FILTER (WHERE l.status = 'paid_off' AND " + early + ")\n"
            "             / NULLIF(COUNT(*) FILTER (WHERE l.status IN ('paid_off', 'charged_off')), 0), 1) AS prepaid_share_of_closed_pct\n"
            f"FROM loans l\nWHERE l.closed_date BETWEEN {D(a)} AND {D(b)}{loan_test_where(c, 'l')}\nGROUP BY 1\nORDER BY 1")


@template("UC-mods", "uncovered", ["type", "month", "product"], ["n/a"], ["E-13"], {"risk": 1.2, "operations": 0.3})
def uc_mods(c):
    v = c.dim()
    a, b = flow_period(c, c.pick("md_per", ["t12", "total_ytd", "quarter"]))
    base = f"FROM loan_modifications m\nJOIN loans l ON l.loan_id = m.loan_id\nWHERE m.mod_date BETWEEN {D(a)} AND {D(b)}{loan_test_where(c, 'm')}"
    if v == "type":
        return ("SELECT m.mod_type, COUNT(*) AS modifications,\n"
                "       ROUND(AVG(m.old_rate_bps - m.new_rate_bps) FILTER (WHERE m.mod_type = 'rate_reduction'), 1) AS avg_rate_cut_bps,\n"
                "       ROUND(AVG(m.new_term_months - m.old_term_months) FILTER (WHERE m.mod_type = 'term_extension'), 1) AS avg_term_added_months\n"
                f"{base}\nGROUP BY 1\nORDER BY 2 DESC")
    if v == "month":
        return (f"SELECT date_trunc('month', m.mod_date)::date AS month, m.mod_type, COUNT(*) AS modifications\n{base}\n"
                "GROUP BY 1, 2\nORDER BY 1, 2")
    return ("SELECT l.product_code, m.mod_type, COUNT(*) AS modifications,\n"
            "       ROUND(AVG(m.new_rate_bps - m.old_rate_bps), 1) AS avg_rate_change_bps\n"
            f"{base}\nGROUP BY 1, 2\nORDER BY 1, 2")


@template("UC-appr2orig", "uncovered", ["product", "channel", "month"], ["n/a"], ["E-13", "E-15"], {"operations": 1.2, "marketing": 0.3})
def uc_appr2orig(c):
    v = c.dim()
    a, b = flow_period(c, c.pick("ao_per", ["t12", "total_quarter", "total_ytd"]))
    col = {"product": "a.product_code", "channel": "a.channel", "month": "date_trunc('month', a.decision_date)::date"}[v]
    name = {"product": "product_code", "channel": "channel", "month": "month"}[v]
    filt = "a.decision_date IS NOT NULL" if c.e("E-15") else "a.decision = 'approved'"
    return (f"SELECT {col} AS {name}, COUNT(*) AS originated,\n"
            "       ROUND(AVG(l.orig_date - a.decision_date), 1) AS avg_days_approval_to_orig,\n"
            "       percentile_cont(0.5) WITHIN GROUP (ORDER BY l.orig_date - a.decision_date) AS median_days\n"
            "FROM loan_applications a\nJOIN loans l ON l.application_id = a.application_id\n"
            "JOIN customers c ON c.customer_id = a.customer_id\n"
            f"WHERE {filt}\n  AND a.decision_date BETWEEN {D(a)} AND {D(b)}{tx(c)}\nGROUP BY 1\nORDER BY 1")


@template("UC-co-vintage", "uncovered", ["vintage", "vintage_product"], ["n/a"], ["E-13", "E-31"], {"risk": 1.2, "finance": 0.4})
def uc_co_vintage(c):
    v = c.dim()
    g = "EXTRACT(YEAR FROM l.orig_date)::int AS vintage, l.currency_code" + (", l.product_code" if v == "vintage_product" else "")
    n = 3 if v == "vintage_product" else 2
    w = "" if c.e("E-31") else "\nWHERE l.orig_date >= DATE '2023-11-01'"
    tw = loan_test_where(c, "l")
    if not w and tw:
        tw = "\nWHERE" + tw[len("\n  AND"):]
    return (f"SELECT {g},\n       COUNT(*) AS loans,\n       COUNT(co.loan_id) AS charged_off,\n"
            "       ROUND(100.0 * COALESCE(SUM(co.amount), 0) / SUM(l.principal), 3) AS co_pct_of_original_principal\n"
            f"FROM loans l\nLEFT JOIN charge_offs co ON co.loan_id = l.loan_id{w}{tw}\n"
            f"GROUP BY {', '.join(str(i + 1) for i in range(n))}\nORDER BY 1, 2")


@template("UC-rec-per-co", "uncovered", ["quarter", "product"], ["n/a"], ["E-13", "E-44"], {"risk": 1, "finance": 0.4})
def uc_rec_per_co(c):
    v = c.dim()
    P = Parts()
    rv = fx(c, P, "r.rec_amt", "l.currency_code", "co.charge_off_date", big=True) if not c.e("E-44") else "r.rec_amt"
    P.ctes.insert(0, "r AS (\n  SELECT loan_id, SUM(amount) AS rec_amt, COUNT(*) AS n_rec FROM recoveries GROUP BY loan_id\n)")
    P.join("JOIN loans l ON l.loan_id = co.loan_id")
    P.join("LEFT JOIN r ON r.loan_id = co.loan_id")
    if not c.e("E-13"):
        P.where.append(f"NOT EXISTS (SELECT 1 FROM loan_borrowers tb JOIN customers tc ON tc.customer_id = tb.customer_id\n"
                       f"                  WHERE tb.loan_id = co.loan_id AND tc.email LIKE {TEST})")
    P.where.append(f"co.charge_off_date <= {D(min(last_me(c.today), DATA_END))}")
    key = "date_trunc('quarter', co.charge_off_date)::date AS co_quarter" if v == "quarter" else "l.product_code"
    sel = [key, "COUNT(*) AS charged_off_loans", "COUNT(r.loan_id) AS with_recovery",
           "ROUND(AVG(COALESCE(r.n_rec, 0)), 2) AS recoveries_per_loan",
           f"ROUND(SUM(COALESCE({rv}, 0)) / 100.0 / COUNT(*), 2) AS recovered_cad_per_loan"]
    return assemble(P, sel, "charge_offs co", group=["1"], order="1")


@template("UC-dormant", "uncovered", ["product", "branch", "month"], ["n/a"], ["E-13", "E-44", "E-02"],
          {"operations": 1, "branch network": 0.6, "marketing": 0.3})
def uc_dormant(c):
    v = c.dim()
    P = Parts()
    P.join("JOIN deposit_accounts da ON da.account_id = b.account_id")
    if v == "month":
        a = max(add_months(last_me(c.today).replace(day=1), -11), dt.date(2023, 11, 1))
        P.where.append(f"b.snapshot_date BETWEEN {D(a)} AND {D(min(last_me(c.today), DATA_END))}")
        key = "b.snapshot_date"
    else:
        P.where.append(f"b.snapshot_date = {D(snap_single(c))}")
        if v == "branch":
            P.join("JOIN branches br ON br.branch_id = da.branch_id")
            key = "br.branch_name"
        else:
            key = "da.product_code"
    acct_owner(c, P, "b")
    bal = fx(c, P, "b.balance", "da.currency_code", "b.snapshot_date", big=True)
    P.where.append("b.status = 'dormant'")
    return assemble(P, [key, "COUNT(*) AS dormant_accounts", f"{dollars(c, f'SUM({bal})')} AS dormant_balance_cad"],
                    "deposit_balance_snapshots b", group=["1"], order="1")


@template("UC-closures", "uncovered", ["month", "product", "age"], ["n/a"], ["E-13"], {"operations": 1, "branch network": 0.6})
def uc_closures(c):
    v = c.dim()
    a, b = flow_period(c, c.pick("cl_per", ["t12", "total_ytd", "quarter"]))
    w = f"WHERE da.closed_date BETWEEN {D(a)} AND {D(b)}{acct_test_where(c, 'da')}"
    if v == "month":
        return f"SELECT date_trunc('month', da.closed_date)::date AS month, da.product_code, COUNT(*) AS closed_accounts\nFROM deposit_accounts da\n{w}\nGROUP BY 1, 2\nORDER BY 1, 2"
    if v == "product":
        return f"SELECT da.product_code, COUNT(*) AS closed_accounts\nFROM deposit_accounts da\n{w}\nGROUP BY 1\nORDER BY 2 DESC"
    return ("SELECT CASE WHEN da.closed_date - da.opened_date < 365 THEN 'a. <1y'\n"
            "            WHEN da.closed_date - da.opened_date < 3 * 365 THEN 'b. 1-3y'\n"
            "            ELSE 'c. 3y+' END AS account_age_at_close,\n       COUNT(*) AS closed_accounts\n"
            f"FROM deposit_accounts da\n{w}\nGROUP BY 1\nORDER BY 1")


@template("UC-txn-per-acct", "uncovered", ["product", "month"], ["n/a"], ["E-13", "E-21"], {"operations": 1})
def uc_txn(c):
    v = c.dim()
    a, b = flow_period(c, c.pick("tp_per", ["total_month", "total_quarter"]))
    st = "" if c.e("E-21") else "t.status = 'posted' AND "
    if v == "product":
        return (f"WITH per_acct AS (\n  SELECT t.account_id, COUNT(*) AS n_txn\n  FROM deposit_transactions t\n"
                f"  WHERE {st}t.txn_date BETWEEN {D(a)} AND {D(b)}\n  GROUP BY t.account_id\n)\n"
                "SELECT da.product_code, COUNT(*) AS accounts_with_activity, ROUND(AVG(pa.n_txn), 1) AS avg_txn_per_account,\n"
                "       percentile_cont(0.5) WITHIN GROUP (ORDER BY pa.n_txn) AS median_txn\n"
                f"FROM per_acct pa\nJOIN deposit_accounts da ON da.account_id = pa.account_id\nWHERE true{acct_test_where(c, 'pa')}\n"
                "GROUP BY 1\nORDER BY 1")
    return (f"SELECT date_trunc('month', t.txn_date)::date AS month,\n       COUNT(*) AS txns, COUNT(DISTINCT t.account_id) AS accounts,\n"
            "       ROUND(COUNT(*)::numeric / COUNT(DISTINCT t.account_id), 2) AS txn_per_active_account\n"
            f"FROM deposit_transactions t\nWHERE {st}t.txn_date BETWEEN {D(a)} AND {D(b)}{acct_test_where(c, 't')}\nGROUP BY 1\nORDER BY 1")


@template("UC-dep-interest", "uncovered", ["product", "month"], ["n/a"], ["E-13", "E-44", "E-21", "E-45"], {"finance": 1, "operations": 0.3})
def uc_dep_interest(c):
    v = c.dim()
    a, b = flow_period(c, c.pick("di_per", ["t12", "total_ytd", "total_quarter"]))
    P = Parts()
    P.join("JOIN deposit_accounts da ON da.account_id = t.account_id")
    acct_owner(c, P, "t")
    val = fx(c, P, "t.amount", "da.currency_code", "t.txn_date", big=True)
    P.where += [f"t.txn_date BETWEEN {D(a)} AND {D(b)}", "t.direction = 'credit'", "t.description = 'Interest'"]
    if not c.e("E-21"):
        P.where.append("t.status = 'posted'")
    key = "da.product_code" if v == "product" else "date_trunc('month', t.txn_date)::date AS month"
    return assemble(P, [key, f"{dollars(c, f'SUM({val})')} AS deposit_interest_paid_cad"], "deposit_transactions t",
                    group=["1"], order="1")


@template("UC-call-product", "uncovered", ["reason_product", "product"], ["n/a"], ["E-13", "E-40"], {"operations": 1, "marketing": 0.4})
def uc_call_product(c):
    v = c.dim()
    a, b = flow_period(c, c.pick("cp_per", ["total_quarter", "total_ytd", "t12"]))
    d = "CAST((sc.call_ts AT TIME ZONE 'UTC') AT TIME ZONE 'America/Toronto' AS date)" if c.e("E-40") else "CAST(sc.call_ts AS date)"
    held = ("held AS (\n  SELECT lb.customer_id, l.product_code FROM loan_borrowers lb JOIN loans l ON l.loan_id = lb.loan_id\n"
            "  UNION\n  SELECT ah.customer_id, da.product_code FROM account_holders ah JOIN deposit_accounts da ON da.account_id = ah.account_id\n)")
    key = "sc.reason_code, h.product_code" if v == "reason_product" else "h.product_code"
    n = 2 if v == "reason_product" else 1
    return (f"WITH {held}\nSELECT {key}, COUNT(DISTINCT sc.call_id) AS calls\nFROM support_calls sc\n"
            "JOIN customers c ON c.customer_id = sc.customer_id\nJOIN held h ON h.customer_id = sc.customer_id\n"
            f"WHERE {d} BETWEEN {D(a)} AND {D(b)}{tx(c)}\nGROUP BY {', '.join(str(i + 1) for i in range(n))}\nORDER BY 1" + (", 3 DESC" if n == 2 else ""))


@template("UC-complaint-dist", "uncovered", ["buckets", "percentiles"], ["n/a"], ["E-13"], {"operations": 1.5})
def uc_complaint_dist(c):
    v = c.dim()
    a, b = flow_period(c, c.pick("cd_per", ["total_quarter", "total_ytd", "t12"]))
    base = (f"FROM complaints cp\nJOIN customers c ON c.customer_id = cp.customer_id\n"
            f"WHERE cp.resolved_date BETWEEN {D(a)} AND {D(b)}{tx(c)}")
    if v == "buckets":
        return ("SELECT CASE WHEN cp.resolved_date - cp.opened_date <= 5 THEN 'a. 0-5'\n"
                "            WHEN cp.resolved_date - cp.opened_date <= 15 THEN 'b. 6-15'\n"
                "            WHEN cp.resolved_date - cp.opened_date <= 30 THEN 'c. 16-30'\n"
                "            WHEN cp.resolved_date - cp.opened_date <= 60 THEN 'd. 31-60'\n"
                "            ELSE 'e. 60+' END AS days_to_resolve,\n       COUNT(*) AS complaints\n"
                f"{base}\nGROUP BY 1\nORDER BY 1")
    return ("SELECT cp.category, COUNT(*) AS resolved,\n"
            "       percentile_cont(0.5) WITHIN GROUP (ORDER BY cp.resolved_date - cp.opened_date) AS p50_days,\n"
            "       percentile_cont(0.9) WITHIN GROUP (ORDER BY cp.resolved_date - cp.opened_date) AS p90_days,\n"
            "       MAX(cp.resolved_date - cp.opened_date) AS max_days\n"
            f"{base}\nGROUP BY 1\nORDER BY 1")


@template("UC-hh-deposits", "uncovered", ["bands", "summary"], ["n/a"], ["E-13", "E-06", "E-44", "E-02"], {"marketing": 1, "finance": 0.3})
def uc_hh_deposits(c):
    v = c.dim()
    d = snap_single(c)
    P = Parts()
    P.join("JOIN deposit_accounts da ON da.account_id = b.account_id")
    acct_owner(c, P, "b", need_customer=True)
    if c.e("E-06"):
        P.join("JOIN household_members hm ON hm.customer_id = ah.customer_id")
    else:
        P.join("JOIN household_members hm ON hm.customer_id = ah.customer_id AND hm.valid_from <= b.snapshot_date\n"
               "     AND (hm.valid_to IS NULL OR b.snapshot_date < hm.valid_to)")
    bal = fx(c, P, "b.balance", "da.currency_code", "b.snapshot_date")
    P.where.insert(0, f"b.snapshot_date = {D(d)}")
    inner = assemble(P, ["hm.household_id", f"SUM({bal}) / 100.0 AS hh_deposits_cad"], "deposit_balance_snapshots b", group=["1"])
    ind = "  " + inner.replace("\n", "\n  ")
    if v == "bands":
        return (f"WITH hh AS (\n{ind}\n)\nSELECT CASE WHEN hh_deposits_cad < 10000 THEN 'a. <10k'\n"
                "            WHEN hh_deposits_cad < 50000 THEN 'b. 10k-50k'\n            WHEN hh_deposits_cad < 250000 THEN 'c. 50k-250k'\n"
                "            ELSE 'd. 250k+' END AS band,\n       COUNT(*) AS households, ROUND(SUM(hh_deposits_cad), 2) AS deposits_cad\n"
                "FROM hh\nGROUP BY 1\nORDER BY 1")
    return (f"WITH hh AS (\n{ind}\n)\nSELECT COUNT(*) AS households, ROUND(AVG(hh_deposits_cad), 2) AS avg_cad,\n"
            "       ROUND(percentile_cont(0.5) WITHIN GROUP (ORDER BY hh_deposits_cad)::numeric, 2) AS median_cad\nFROM hh")


@template("UC-officer-tenure", "uncovered", ["branch", "band"], ["n/a"], [], {"branch network": 1.5})
def uc_officer_tenure(c):
    v = c.dim()
    d = D(min(last_me(c.today), DATA_END))
    if v == "branch":
        return ("SELECT br.branch_name, COUNT(*) AS officers,\n"
                f"       ROUND(AVG(({d} - o.hire_date) / 365.25), 1) AS avg_tenure_years\n"
                "FROM officers o\nJOIN officer_branch_history obh ON obh.officer_id = o.officer_id AND obh.valid_to IS NULL\n"
                "JOIN branches br ON br.branch_id = obh.branch_id\nGROUP BY 1\nORDER BY 1")
    return (f"SELECT CASE WHEN {d} - o.hire_date < 2 * 365 THEN 'a. <2y'\n"
            f"            WHEN {d} - o.hire_date < 5 * 365 THEN 'b. 2-5y'\n"
            f"            WHEN {d} - o.hire_date < 10 * 365 THEN 'c. 5-10y'\n            ELSE 'd. 10y+' END AS tenure_band,\n"
            "       COUNT(*) AS officers,\n"
            "       COUNT(*) FILTER (WHERE NOT EXISTS (SELECT 1 FROM officer_branch_history x WHERE x.officer_id = o.officer_id AND x.valid_to IS NULL)) AS left_bank\n"
            "FROM officers o\nGROUP BY 1\nORDER BY 1")


@template("UC-repeat-apps", "uncovered", ["count", "gap"], ["n/a"], ["E-13"], {"marketing": 1, "operations": 0.5})
def uc_repeat_apps(c):
    v = c.dim()
    if v == "count":
        return ("WITH per_cust AS (\n  SELECT a.customer_id, COUNT(*) AS n_apps,\n"
                "         COUNT(*) FILTER (WHERE a.decision = 'declined') AS n_declined\n  FROM loan_applications a\n"
                f"  JOIN customers c ON c.customer_id = a.customer_id\n  WHERE a.received_date < {D(c.today)}{tx(c)}\n  GROUP BY a.customer_id\n)\n"
                "SELECT LEAST(n_apps, 5) AS applications_per_customer, COUNT(*) AS customers,\n"
                "       COUNT(*) FILTER (WHERE n_declined > 0) AS with_a_decline\nFROM per_cust\nGROUP BY 1\nORDER BY 1")
    return ("WITH seq AS (\n  SELECT a.customer_id, a.product_code, a.received_date, a.decision,\n"
            "         LAG(a.received_date) OVER (PARTITION BY a.customer_id ORDER BY a.received_date, a.application_id) AS prev_received,\n"
            "         LAG(a.decision) OVER (PARTITION BY a.customer_id ORDER BY a.received_date, a.application_id) AS prev_decision\n"
            f"  FROM loan_applications a\n  JOIN customers c ON c.customer_id = a.customer_id\n  WHERE a.received_date < {D(c.today)}{tx(c)}\n)\n"
            "SELECT prev_decision, COUNT(*) AS repeat_applications,\n"
            "       ROUND(AVG(received_date - prev_received), 1) AS avg_days_since_previous,\n"
            "       ROUND(100.0 * COUNT(*) FILTER (WHERE decision = 'approved') / COUNT(*), 1) AS approved_pct\n"
            "FROM seq\nWHERE prev_received IS NOT NULL\nGROUP BY 1\nORDER BY 1")


@template("UC-first-second", "uncovered", ["overall", "first_product"], ["n/a"], ["E-13", "E-31"], {"marketing": 1.2})
def uc_first_second(c):
    v = c.dim()
    floor = "" if c.e("E-31") else "\n  WHERE c.created_at >= DATE '2023-11-01'"
    t = "" if c.e("E-13") else (f"\n    AND c.email NOT LIKE {TEST}" if floor else f"\n  WHERE c.email NOT LIKE {TEST}")
    prods = ("prods AS (\n  SELECT lb.customer_id, l.product_code, l.orig_date AS start_date FROM loan_borrowers lb JOIN loans l ON l.loan_id = lb.loan_id\n"
             "  UNION ALL\n  SELECT ah.customer_id, da.product_code, da.opened_date FROM account_holders ah JOIN deposit_accounts da ON da.account_id = ah.account_id\n)")
    seq = ("seq AS (\n  SELECT p.customer_id, p.product_code, p.start_date,\n"
           "         ROW_NUMBER() OVER (PARTITION BY p.customer_id ORDER BY p.start_date, p.product_code) AS rn\n"
           "  FROM prods p\n  JOIN customers c ON c.customer_id = p.customer_id" + floor + t + "\n)")
    if v == "overall":
        return (f"WITH {prods},\n{seq}\nSELECT COUNT(*) AS customers_with_second_product,\n"
                "       ROUND(AVG(s2.start_date - s1.start_date), 1) AS avg_days_first_to_second,\n"
                "       percentile_cont(0.5) WITHIN GROUP (ORDER BY s2.start_date - s1.start_date) AS median_days\n"
                "FROM seq s1\nJOIN seq s2 ON s2.customer_id = s1.customer_id AND s2.rn = 2\nWHERE s1.rn = 1")
    return (f"WITH {prods},\n{seq}\nSELECT s1.product_code AS first_product, s2.product_code AS second_product, COUNT(*) AS customers,\n"
            "       ROUND(AVG(s2.start_date - s1.start_date), 1) AS avg_days_between\n"
            "FROM seq s1\nJOIN seq s2 ON s2.customer_id = s1.customer_id AND s2.rn = 2\nWHERE s1.rn = 1\nGROUP BY 1, 2\nORDER BY 3 DESC")
