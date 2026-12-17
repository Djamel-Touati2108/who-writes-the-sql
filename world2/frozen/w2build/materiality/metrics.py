"""Metric definitions (version 1 of the manual) with each change switchable through cfg.

Each fact builder returns (extra_ctes, body): a record-level SELECT, one row per record of the metric's
population, with the counting date d, the entity `ent` used for customers_behind (loan_id; account_id+1e7;
customer_id+2e7), every allowed dimension, and the value columns. The aggregation (spec) turns records into
the reported number per group. Version 2 for a change = same SQL with only that change switched on.
"""
import numpy as np, pandas as pd
from lib import header, cls, fxj, cad

LOANDIMS = ["product", "family", "currency", "region", "segment", "age_band", "branch", "officer"]
DEPDIMS = ["product", "family", "currency", "region", "segment", "age_band", "branch"]
APPDIMS = ["product", "family", "currency", "region", "segment", "channel"]
CUSTDIMS = ["region", "segment", "age_band"]

# ------------------------------------------------------------------ facts


def f_lsnap(cfg):
    sel, j = cls("k", "la.pc", "s.snapshot_date", cfg)
    modf = "WHERE mod_type IN ('rate_reduction', 'term_extension')" if "E7" in cfg else ""
    extra = f""", mm AS (SELECT loan_id, min(mod_date) AS first_mod FROM loan_modifications {modf} GROUP BY 1),
sec AS (SELECT DISTINCT loan_id FROM loan_collateral)
"""
    body = f"""SELECT s.snapshot_date AS d, s.loan_id AS ent, la.product, la.family, la.currency, {sel},
  la.branch::text AS branch, la.officer_id::text AS officer,
  {cad('s.balance', 'la.currency', 'fx')} AS bal, (s.balance > 0) AS act, s.days_past_due AS dpd,
  coalesce(mm.first_mod <= s.snapshot_date, false) AS modified, (sec.loan_id IS NOT NULL) AS secured
FROM loan_balance_snapshots s JOIN la ON la.loan_id = s.loan_id
{fxj('fx', 's.snapshot_date', cfg)}
LEFT JOIN mm ON mm.loan_id = s.loan_id LEFT JOIN sec ON sec.loan_id = s.loan_id
{j}"""
    return extra, body


def f_lsnapcust(cfg):
    sel, j = cls("k", "lb.customer_id", "s.snapshot_date", cfg)
    body = f"""SELECT s.snapshot_date AS d, lb.customer_id + 20000000 AS ent, lb.customer_id AS cust, lb.role,
  la.product, la.family, la.currency, {sel}, la.branch::text AS branch, la.officer_id::text AS officer
FROM loan_balance_snapshots s JOIN la ON la.loan_id = s.loan_id
JOIN loan_borrowers lb ON lb.loan_id = s.loan_id
{j}
WHERE s.balance > 0"""
    return "", body


def f_dsnap(cfg):
    sel, j = cls("k", "aa.pc", "ds.snapshot_date", cfg)
    body = f"""SELECT ds.snapshot_date AS d, ds.account_id + 10000000 AS ent, aa.product, aa.family, aa.currency, {sel},
  aa.branch::text AS branch, {cad('ds.balance', 'aa.currency', 'fx')} AS bal,
  (ds.status = 'open' AND ds.balance > 0) AS act
FROM deposit_balance_snapshots ds JOIN aa ON aa.account_id = ds.account_id
{fxj('fx', 'ds.snapshot_date', cfg)}
{j}"""
    return "", body


def f_dsnapcust(cfg):
    sel, j = cls("k", "ah.customer_id", "ds.snapshot_date", cfg)
    body = f"""SELECT ds.snapshot_date AS d, ah.customer_id + 20000000 AS ent, ah.customer_id AS cust, ah.role,
  aa.product, aa.family, aa.currency, {sel}, aa.branch::text AS branch
FROM deposit_balance_snapshots ds JOIN aa ON aa.account_id = ds.account_id
JOIN account_holders ah ON ah.account_id = ds.account_id
{j}
WHERE ds.status = 'open' AND ds.balance > 0"""
    return "", body


def f_orig(cfg):
    sel, j = cls("k", "la.pc", "la.orig_date", cfg)
    body = f"""SELECT la.orig_date AS d, la.loan_id AS ent, la.product, la.family, la.currency, {sel},
  la.branch::text AS branch, la.officer_id::text AS officer, coalesce(la.channel, 'none') AS channel,
  {cad('la.principal', 'la.currency', 'fx')} AS prin, la.annual_rate_bps AS bps, la.term_months AS term
FROM la {fxj('fx', 'la.orig_date', cfg)}
{j}
WHERE la.orig_date >= date '2023-11-01'"""
    return "", body


def f_newborr(cfg):
    role = "WHERE lb.role = 'primary'" if "E28" in cfg else ""
    sel, j = cls("k", "cl.customer_id", "f.first_orig", cfg)
    extra = f""", cl AS (SELECT lb.customer_id, la.* FROM loan_borrowers lb JOIN la ON la.loan_id = lb.loan_id {role}),
f AS (SELECT customer_id, min(orig_date) AS first_orig FROM cl GROUP BY 1)
"""
    body = f"""SELECT f.first_orig AS d, cl.customer_id + 20000000 AS ent, cl.customer_id AS cust,
  cl.product, cl.family, cl.currency, {sel}, cl.branch::text AS branch, cl.officer_id::text AS officer,
  coalesce(cl.channel, 'none') AS channel
FROM f JOIN cl ON cl.customer_id = f.customer_id AND cl.orig_date = f.first_orig
{j}
WHERE f.first_orig >= date '2023-11-01'"""
    return extra, body


def _app_body(cfg, date, where, extra_cols=""):
    sel, j = cls("k", "a.customer_id", date, cfg)
    return f"""SELECT {date} AS d, a.customer_id + 20000000 AS ent, a.product_code AS product, p.product_family AS family,
  a.currency_code AS currency, {sel}, a.channel, a.decision{extra_cols}
FROM loan_applications a JOIN products p ON p.product_code = a.product_code
{j}
WHERE a.customer_id NOT IN (SELECT customer_id FROM test) AND {where}"""


def f_app_recv(cfg):
    w = "true"
    if "E9" in cfg:
        w = "NOT (a.decision = 'withdrawn' AND a.decision_date = a.received_date)"
    return "", _app_body(cfg, "a.received_date", w)


def f_app_decided(cfg):
    if "E22" in cfg:
        days = ("(SELECT count(*) FROM generate_series(a.received_date + 1, a.decision_date, interval '1 day') g "
                "WHERE extract(isodow FROM g) < 6)")
    else:
        days = "(a.decision_date - a.received_date)"
    return "", _app_body(cfg, "a.decision_date", "a.decision IN ('approved', 'declined')", f", {days} AS days")


def f_app_withdrawn(cfg):
    w = "a.decision = 'withdrawn'"
    if "E10" in cfg:
        w += " AND a.decision_date <> a.received_date"
    return "", _app_body(cfg, "a.decision_date", w)


def f_app_pull(cfg):
    if "E12" in cfg:
        pulled = "EXISTS (SELECT 1 FROM loans l WHERE l.application_id = a.application_id AND l.orig_date <= a.decision_date + 60)"
    else:
        pulled = "EXISTS (SELECT 1 FROM loans l WHERE l.application_id = a.application_id AND l.orig_date <= date '2026-09-30')"
    return "", _app_body(cfg, "a.decision_date", "a.decision = 'approved' AND a.decision_date <= date '2026-08-01'",
                         f", {pulled} AS pulled")


def f_pay(cfg):
    sel, j = cls("k", "la.pc", "p.paid_date", cfg)
    body = f"""SELECT p.paid_date AS d, p.loan_id AS ent, la.product, la.family, la.currency, {sel},
  la.branch::text AS branch, la.officer_id::text AS officer,
  {cad('p.amount', 'la.currency', 'fx')} AS amt, {cad('p.interest_part', 'la.currency', 'fx')} AS intr
FROM loan_payments p JOIN la ON la.loan_id = p.loan_id
{fxj('fx', 'p.paid_date', cfg)}
{j}
WHERE p.status = 'posted'"""
    return "", body


def f_inst(cfg, judged_only):
    ontime = 10 if "E18" in cfg else 5
    cutoff = "2026-07-31" if "C7" in cfg else "2026-08-31"
    sel, j = cls("k", "la.pc", "i.due_date", cfg)
    extra = f""", i AS (SELECT loan_id, installment_no, min(due_date) AS due_date,
    bool_or(status = 'posted' AND paid_date <= due_date + {ontime}) AS ontime,
    bool_or(status = 'posted' AND paid_date <= due_date + 30) AS paid30
  FROM loan_payments GROUP BY loan_id, installment_no)
"""
    w = f"WHERE i.due_date <= date '{cutoff}'" if judged_only else ""
    body = f"""SELECT i.due_date AS d, i.loan_id AS ent, la.product, la.family, la.currency, {sel},
  la.branch::text AS branch, la.officer_id::text AS officer, i.ontime, NOT i.paid30 AS missed
FROM i JOIN la ON la.loan_id = i.loan_id
{j}
{w}"""
    return extra, body


def f_losses(cfg):
    """Charge-offs (+) and recoveries (-), each on its own date (M32, M33, M34)."""
    s1, j1 = cls("k", "la.pc", "c.charge_off_date", cfg)
    s2, j2 = cls("k", "la.pc", "r.recovery_date", cfg)
    body = f"""SELECT c.charge_off_date AS d, c.loan_id AS ent, la.product, la.family, la.currency, {s1},
  la.branch::text AS branch, la.officer_id::text AS officer, 'chargeoff' AS part,
  {cad('c.amount', 'la.currency', 'fx')} AS amt
FROM charge_offs c JOIN la ON la.loan_id = c.loan_id
{fxj('fx', 'c.charge_off_date', cfg, monthly_avg=True)}
{j1}
UNION ALL
SELECT r.recovery_date AS d, r.loan_id AS ent, la.product, la.family, la.currency, {s2},
  la.branch::text AS branch, la.officer_id::text AS officer, 'recovery' AS part,
  {cad('r.amount', 'la.currency', 'fx')} AS amt
FROM recoveries r JOIN la ON la.loan_id = r.loan_id
{fxj('fx', 'r.recovery_date', cfg, monthly_avg=True)}
{j2}"""
    return "", body


def f_accr(cfg):
    sel, j = cls("k", "la.pc", "ia.accrual_month_end", cfg)
    extra, w = "", ""
    if "E14" in cfg:
        extra = """, nonaccr AS (SELECT loan_id, snapshot_date FROM loan_balance_snapshots WHERE days_past_due >= 90)
"""
        w = "WHERE NOT EXISTS (SELECT 1 FROM nonaccr n WHERE n.loan_id = ia.loan_id AND n.snapshot_date = ia.accrual_month_end)"
    body = f"""SELECT ia.accrual_month_end AS d, ia.loan_id AS ent, la.product, la.family, la.currency, {sel},
  la.branch::text AS branch, la.officer_id::text AS officer, 'accrual' AS part,
  {cad('ia.amount', 'la.currency', 'fx')} AS amt
FROM interest_accruals ia JOIN la ON la.loan_id = ia.loan_id
{fxj('fx', 'ia.accrual_month_end', cfg, monthly_avg=True)}
{j}
{w}"""
    return extra, body


def f_fees(cfg):
    sl, jl = cls("k", "la.pc", "f.fee_date", cfg)
    sa, ja = cls("k", "aa.pc", "f.fee_date", cfg)
    w = "f.status = 'charged' AND NOT f.waived"
    if "E20" in cfg:
        w += " AND f.fee_type <> 'prepayment_penalty'"
    body = f"""SELECT f.fee_date AS d, la.loan_id AS ent, la.product, la.family, f.currency_code AS currency, {sl},
  la.branch::text AS branch, f.fee_type, 'fee' AS part, {cad('f.amount', 'f.currency_code', 'fx')} AS amt
FROM fees f JOIN la ON f.source_type = 'loan' AND la.loan_id = f.source_id
{fxj('fx', 'f.fee_date', cfg, monthly_avg=True)}
{jl}
WHERE {w}
UNION ALL
SELECT f.fee_date AS d, aa.account_id + 10000000 AS ent, aa.product, aa.family, f.currency_code AS currency, {sa},
  aa.branch::text AS branch, f.fee_type, 'fee' AS part, {cad('f.amount', 'f.currency_code', 'fx')} AS amt
FROM fees f JOIN aa ON f.source_type = 'deposit_account' AND aa.account_id = f.source_id
{fxj('fx', 'f.fee_date', cfg, monthly_avg=True)}
{ja}
WHERE {w}"""
    return "", body


def f_dopen(cfg):
    sel, j = cls("k", "aa.pc", "aa.opened_date", cfg)
    w = "aa.opened_date >= date '2023-11-01'"
    if "E24" in cfg:
        w += " AND NOT (aa.closed_date IS NOT NULL AND aa.closed_date - aa.opened_date <= 30)"
    body = f"""SELECT aa.opened_date AS d, aa.account_id + 10000000 AS ent, aa.product, aa.family, aa.currency, {sel},
  aa.branch::text AS branch
FROM aa {j}
WHERE {w}"""
    return "", body


def f_dtxn(cfg):
    sel, j = cls("k", "aa.pc", "t.txn_date", cfg)
    w = "t.status = 'posted'"
    if "E5" in cfg:
        w += " AND NOT (t.direction = 'credit' AND t.description = 'Interest')"
    # aggregate per account and day first (same classification for all of them)
    extra = f""", t AS (SELECT account_id, txn_date,
    sum(amount) FILTER (WHERE direction = 'credit') AS cr, sum(amount) FILTER (WHERE direction = 'debit') AS dr
  FROM deposit_transactions t WHERE {w} GROUP BY 1, 2)
"""
    body = f"""SELECT t.txn_date AS d, t.account_id + 10000000 AS ent, aa.product, aa.family, aa.currency, {sel},
  aa.branch::text AS branch, {cad('coalesce(t.cr, 0)', 'aa.currency', 'fx')} AS cr, {cad('coalesce(t.dr, 0)', 'aa.currency', 'fx')} AS dr,
  t.cr IS NOT NULL AS has_cr, t.dr IS NOT NULL AS has_dr
FROM t JOIN aa ON aa.account_id = t.account_id
{fxj('fx', 't.txn_date', cfg)}
{j}"""
    return extra, body


def f_newcust(cfg):
    sel, j = cls("k", "cu.customer_id", "cu.created_at", cfg)
    body = f"""SELECT cu.created_at AS d, cu.customer_id + 20000000 AS ent, cu.customer_id AS cust, {sel}
FROM customers cu {j}
WHERE cu.created_at >= date '2023-11-01' AND cu.customer_id NOT IN (SELECT customer_id FROM test)"""
    return "", body


def f_calls(cfg):
    sel, j = cls("k", "sc.customer_id", "sc.call_ts::date", cfg)
    body = f"""SELECT sc.call_ts::date AS d, sc.customer_id + 20000000 AS ent, {sel},
  sc.handled_by_branch_id::text AS branch, sc.reason_code AS reason
FROM support_calls sc {j}
WHERE sc.customer_id NOT IN (SELECT customer_id FROM test)"""
    return "", body


def f_compl_open(cfg):
    sel, j = cls("k", "cp.customer_id", "cp.opened_date", cfg)
    body = f"""SELECT cp.opened_date AS d, cp.customer_id + 20000000 AS ent, {sel}, cp.category
FROM complaints cp {j}
WHERE cp.customer_id NOT IN (SELECT customer_id FROM test)"""
    return "", body


def f_compl_res(cfg):
    days = 56 if "E3" in cfg else 15
    sel, j = cls("k", "cp.customer_id", "cp.resolved_date", cfg)
    body = f"""SELECT cp.resolved_date AS d, cp.customer_id + 20000000 AS ent, {sel}, cp.category,
  (cp.resolved_date - cp.opened_date <= {days}) AS within
FROM complaints cp {j}
WHERE cp.resolved_date IS NOT NULL AND cp.customer_id NOT IN (SELECT customer_id FROM test)"""
    return "", body


def f_contacts(cfg):
    sel, j = cls("k", "cc.customer_id", "cc.contact_date", cfg)
    consent = ("EXISTS (SELECT 1 FROM marketing_consents m WHERE m.customer_id = cc.customer_id AND m.consent_given "
               "AND m.valid_from <= cc.contact_date AND (m.valid_to IS NULL OR cc.contact_date < m.valid_to))")
    if "C6" in cfg:
        ok = f"(ca.channel IN ('mail', 'in_branch') OR {consent})"
    else:
        ok = consent
    body = f"""SELECT cc.contact_date AS d, cc.customer_id + 20000000 AS ent, {sel},
  cc.campaign_id::text AS campaign, ca.channel AS campaign_channel, cc.responded, {ok} AS counted
FROM campaign_contacts cc JOIN campaigns ca ON ca.campaign_id = cc.campaign_id
{j}
WHERE cc.customer_id NOT IN (SELECT customer_id FROM test)"""
    return "", body


def f_hh(cfg):
    if "E26" in cfg:
        join, hh = "LEFT JOIN", "coalesce('H' || hm.household_id, 'C' || lb.customer_id)"
    else:
        join, hh = "JOIN", "'H' || hm.household_id"
    body = f"""SELECT DISTINCT s.snapshot_date AS d, lb.customer_id + 20000000 AS ent, {hh} AS hh
FROM loan_balance_snapshots s JOIN la ON la.loan_id = s.loan_id
JOIN loan_borrowers lb ON lb.loan_id = s.loan_id
{join} household_members hm ON hm.customer_id = lb.customer_id AND hm.valid_from <= s.snapshot_date
     AND (hm.valid_to IS NULL OR s.snapshot_date < hm.valid_to)
WHERE s.balance > 0"""
    return "", body


FACTS = {
    "lsnap": f_lsnap, "lsnapcust": f_lsnapcust, "dsnap": f_dsnap, "dsnapcust": f_dsnapcust, "orig": f_orig,
    "newborr": f_newborr, "app_recv": f_app_recv, "app_decided": f_app_decided, "app_withdrawn": f_app_withdrawn,
    "app_pull": f_app_pull, "pay": f_pay, "inst_all": lambda c: f_inst(c, False), "inst_judged": lambda c: f_inst(c, True),
    "losses": f_losses, "accr": f_accr, "fees": f_fees, "dopen": f_dopen, "dtxn": f_dtxn, "newcust": f_newcust,
    "calls": f_calls, "compl_open": f_compl_open, "compl_res": f_compl_res, "contacts": f_contacts, "hh": f_hh,
}


def fact_sql(name, cfg):
    extra, body = FACTS[name](cfg)
    return header(cfg) + extra + body


def fact_cte(name, cfg):
    """The same fact wrapped as CTE `f`, for building example aggregate SQL."""
    extra, body = FACTS[name](cfg)
    return header(cfg) + extra + ", f AS (\n" + body + "\n)\n"


# ------------------------------------------------------------------ metric specs
# kind: snapshot | calendar | month | flow.   facts: list of fact names (concatenated with a 'src' column).
# prep(df, cfg) -> df adds columns / filters that do not depend on any change (version-dependent logic is in SQL,
# except R13's annualization (C5) and M55's denominator date (E30), which are in prep/f and switch on cfg).

def _days_in_month(d):
    d = pd.to_datetime(d)
    return d.dt.days_in_month.astype(float)


def prep_lsnap(df, cfg):
    df["act"] = df["act"].astype(int)
    df["bal_act"] = df["bal"] * df["act"]
    df["n30"] = ((df["dpd"] >= 30) & (df["act"] == 1)).astype(int)
    df["n90"] = ((df["dpd"] >= 90) & (df["act"] == 1)).astype(int)
    df["b30"] = df["bal_act"] * (df["dpd"] >= 30)
    df["b90"] = df["bal_act"] * (df["dpd"] >= 90)
    df["nmod"] = (df["modified"] & (df["act"] == 1)).astype(int)
    df["bsec"] = df["bal_act"] * df["secured"]
    return df


def prep_one(df, cfg):
    df["one"] = 1
    return df


def prep_orig(df, cfg):
    df["one"] = 1
    df["rate_w"] = df["prin"] * df["bps"]
    df["term_w"] = df["prin"] * df["term"]
    df["usd_prin"] = df["prin"] * (df["currency"] == "USD")
    return df


def prep_dsnap(df, cfg):
    df["actn"] = df["act"].astype(int)
    df["bal_act"] = df["bal"] * df["actn"]
    return df


def prep_m49(df, cfg):
    return df


def prep_m51(df, cfg):
    key = "family" if "E16" in cfg else "product"
    n = df.groupby(["d", "cust"])[key].nunique().rename("nk").reset_index()
    c = df.drop_duplicates(["d", "cust"])[["d", "cust", "ent", "region", "segment", "age_band"]]
    c = c.merge(n, on=["d", "cust"])
    c["multi"] = c["nk"] >= 2
    return c


def prep_m52(df, cfg):
    df = df.drop_duplicates(["d", "cust", "product"]).copy()
    codes = {p: i for i, p in enumerate(sorted(df["product"].unique()))}
    df["cp"] = df["cust"].astype(np.int64) * 10 + df["product"].map(codes)
    return df


def prep_app_dec(df, cfg):
    df["one"] = 1
    df["appr"] = (df["decision"] == "approved").astype(int)
    df["decl"] = (df["decision"] == "declined").astype(int)
    return df


def prep_pull(df, cfg):
    df["one"] = 1
    df["pulled"] = df["pulled"].astype(int)
    return df


def prep_inst(df, cfg):
    df["one"] = 1
    df["ontime"] = df["ontime"].fillna(False).astype(int)
    df["missed"] = df["missed"].fillna(True).astype(int)
    return df


def prep_losses(df, cfg):
    df["net"] = np.where(df["part"] == "recovery", -df["amt"], df["amt"])
    df["co"] = np.where(df["part"] == "chargeoff", df["amt"], 0.0)
    df["rec"] = np.where(df["part"] == "recovery", df["amt"], 0.0)
    return df


def prep_ratio_r13(df, cfg):
    """M35/M39: numerator rows (part chargeoff/recovery/accrual) + denominator rows (part 'bal')."""
    df["num"] = 0.0
    m = df["part"].isin(["chargeoff", "accrual"])
    df.loc[m, "num"] = df.loc[m, "amt"]
    m = df["part"] == "recovery"
    df.loc[m, "num"] = -df.loc[m, "amt"]
    isbal = df["part"] == "bal"
    df["isbal"] = isbal
    df["den"] = np.where(isbal, df["amt"], 0.0)
    days = _days_in_month(df["d"])
    df["den_w"] = np.where(isbal, df["amt"] * days, 0.0)
    return df


def f_r13(s, cfg):
    if "C5" in cfg:  # actual/365, day-weighted average balance
        return 100.0 * s["num"] * 365.0 / s["den_w"]
    return 100.0 * s["num"] * 12.0 / s["den"]   # x12 / n  over  sum(bal)/n


def prep_txn(df, cfg):
    df["net"] = df["cr"] - df["dr"]
    return df


def prep_m48(df, cfg):
    df["isdep"] = df["src"] == "dsnap"
    df["lbal"] = np.where(df["isdep"], 0.0, df["bal"])
    df["dbal"] = np.where(df["isdep"], df["bal"], 0.0)
    return df


def prep_m55(df, cfg):
    """Numerator: calls (src calls). Denominator: M49 customers at month-end (src lsnapcust/dsnapcust)."""
    isden = df["src"] != "calls"
    df["isden"] = isden
    df["ncall"] = (~isden).astype(int)
    if "E30" in cfg:  # denominator from previous month-end: move each month-end to the next month
        dd = pd.to_datetime(df.loc[isden, "d"]) + pd.offsets.MonthEnd(1)
        df.loc[isden, "d"] = dd.dt.date.values
    # keep months within the data
    df = df[pd.to_datetime(df["d"]) <= pd.Timestamp("2026-09-30")].copy()
    df["dcust"] = np.where(isden.loc[df.index], df["ent"], np.nan)
    return df


def f_m55(s, cfg):
    return 1000.0 * s["ncall"] / s["nden"].replace(0, np.nan)


def prep_contacts(df, cfg):
    df["one"] = 1
    df["counted"] = df["counted"].astype(bool)
    df["breach"] = ~df["counted"]
    df["resp"] = (df["responded"] & df["counted"]).astype(int)
    df["cnt"] = df["counted"].astype(int)
    df["brn"] = df["breach"].astype(int)
    return df


def prep_compl(df, cfg):
    df["one"] = 1
    if "within" in df:
        df["within"] = df["within"].astype(int)
    return df


S = lambda cols, f, **kw: dict(sum=cols, f=f, **kw)

METRICS = {
    # loan snapshots
    "M01": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS + ["collateral"], spec=S(["bal"], lambda s: s["bal"]), sqlv="sum(f.bal)"),
    "M02": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS + ["collateral"], spec=S(["act"], lambda s: s["act"]), sqlv="count(*) FILTER (WHERE f.act)"),
    "M03": dict(facts=["lsnapcust"], prep=None, kind="snapshot", dims=LOANDIMS, spec=dict(nuniq={"n": "cust"}, f=lambda s: s["n"]), sqlv="count(DISTINCT f.cust)"),
    "M04": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS, spec=S(["bal_act", "act"], lambda s: s["bal_act"] / s["act"]), sqlv="sum(f.bal) FILTER (WHERE f.act) / count(*) FILTER (WHERE f.act)"),
    "M05": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS, spec=S(["n30", "act"], lambda s: 100 * s["n30"] / s["act"])),
    "M06": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS, spec=S(["n90", "act"], lambda s: 100 * s["n90"] / s["act"])),
    "M07": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS, spec=S(["b30"], lambda s: s["b30"])),
    "M08": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS, spec=S(["b90"], lambda s: s["b90"])),
    "M09": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS, spec=S(["b90", "bal"], lambda s: 100 * s["b90"] / s["bal"]), sqlv="100 * sum(f.bal) FILTER (WHERE f.dpd >= 90) / sum(f.bal)"),
    "M10": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS, spec=S(["nmod"], lambda s: s["nmod"]), sqlv="count(*) FILTER (WHERE f.act AND f.modified)"),
    "M11": dict(facts=["lsnap"], prep=prep_lsnap, kind="snapshot", dims=LOANDIMS, spec=S(["bsec", "bal"], lambda s: 100 * s["bsec"] / s["bal"])),
    # originations
    "M12": dict(facts=["orig"], prep=prep_orig, kind="flow", dims=LOANDIMS + ["channel"], spec=S(["one"], lambda s: s["one"]), sqlv="count(*)"),
    "M13": dict(facts=["orig"], prep=prep_orig, kind="flow", dims=LOANDIMS + ["channel"], spec=S(["prin"], lambda s: s["prin"])),
    "M14": dict(facts=["orig"], prep=prep_orig, kind="flow", dims=LOANDIMS + ["channel"], spec=S(["prin", "one"], lambda s: s["prin"] / s["one"]), sqlv="sum(f.prin) / count(*)"),
    "M15": dict(facts=["orig"], prep=prep_orig, kind="flow", dims=LOANDIMS + ["channel"], spec=S(["rate_w", "prin"], lambda s: s["rate_w"] / s["prin"] / 100), sqlv="sum(f.prin * f.bps) / sum(f.prin) / 100"),
    "M16": dict(facts=["orig"], prep=prep_orig, kind="flow", dims=LOANDIMS + ["channel"], spec=S(["term_w", "prin"], lambda s: s["term_w"] / s["prin"]), sqlv="sum(f.prin * f.term) / sum(f.prin)"),
    "M17": dict(facts=["newborr"], prep=None, kind="flow", dims=LOANDIMS + ["channel"], spec=dict(nuniq={"n": "cust"}, f=lambda s: s["n"]), sqlv="count(DISTINCT f.cust)"),
    "M18": dict(facts=["orig"], prep=prep_orig, kind="flow", dims=[d for d in LOANDIMS if d != "currency"] + ["channel"], spec=S(["usd_prin", "prin"], lambda s: 100 * s["usd_prin"] / s["prin"]), sqlv="100 * sum(f.prin) FILTER (WHERE f.currency = 'USD') / sum(f.prin)"),
    # applications
    "M19": dict(facts=["app_recv"], prep=prep_one, kind="flow", dims=APPDIMS, spec=S(["one"], lambda s: s["one"]), sqlv="count(*)"),
    "M20": dict(facts=["app_decided"], prep=prep_app_dec, kind="flow", dims=APPDIMS, spec=S(["one"], lambda s: s["one"]), sqlv="count(*)"),
    "M21": dict(facts=["app_decided"], prep=prep_app_dec, kind="flow", dims=APPDIMS, spec=S(["appr"], lambda s: s["appr"]), pop_filter="appr", sqlv="count(*) FILTER (WHERE f.decision = 'approved')"),
    "M22": dict(facts=["app_decided"], prep=prep_app_dec, kind="flow", dims=APPDIMS, spec=S(["appr", "one"], lambda s: 100 * s["appr"] / s["one"])),
    "M23": dict(facts=["app_decided"], prep=prep_app_dec, kind="flow", dims=APPDIMS, spec=S(["decl", "one"], lambda s: 100 * s["decl"] / s["one"]), sqlv="100.0 * count(*) FILTER (WHERE f.decision = 'declined') / count(*)"),
    "M24": dict(facts=["app_withdrawn"], prep=prep_one, kind="flow", dims=APPDIMS, spec=S(["one"], lambda s: s["one"]), sqlv="count(*)"),
    "M25": dict(facts=["app_decided"], prep=prep_app_dec, kind="flow", dims=APPDIMS, spec=dict(median="days", f=lambda s: s["median"]), sqlv="percentile_cont(0.5) WITHIN GROUP (ORDER BY f.days)"),
    "M26": dict(facts=["app_pull"], prep=prep_pull, kind="flow", dims=APPDIMS, spec=S(["pulled", "one"], lambda s: 100 * s["pulled"] / s["one"]), sqlv="100.0 * count(*) FILTER (WHERE f.pulled) / count(*)"),
    # payments
    "M27": dict(facts=["pay"], prep=None, kind="flow", dims=LOANDIMS, spec=S(["amt"], lambda s: s["amt"])),
    "M28": dict(facts=["pay"], prep=None, kind="flow", dims=LOANDIMS, spec=S(["intr"], lambda s: s["intr"])),
    "M29": dict(facts=["inst_all"], prep=prep_inst, kind="flow", dims=LOANDIMS, spec=S(["one"], lambda s: s["one"]), sqlv="count(*)"),
    "M30": dict(facts=["inst_judged"], prep=prep_inst, kind="flow", dims=LOANDIMS, spec=S(["ontime", "one"], lambda s: 100 * s["ontime"] / s["one"]), sqlv="100.0 * count(*) FILTER (WHERE f.ontime) / count(*)"),
    "M31": dict(facts=["inst_judged"], prep=prep_inst, kind="flow", dims=LOANDIMS, spec=S(["missed"], lambda s: s["missed"]), sqlv="count(*) FILTER (WHERE f.missed)"),
    # losses and income
    "M32": dict(facts=["losses"], prep=prep_losses, kind="flow", dims=LOANDIMS, spec=S(["co"], lambda s: s["co"]), part="chargeoff", sqlv="sum(f.amt)"),
    "M33": dict(facts=["losses"], prep=prep_losses, kind="flow", dims=LOANDIMS, spec=S(["rec"], lambda s: s["rec"]), part="recovery", sqlv="sum(f.amt)"),
    "M34": dict(facts=["losses"], prep=prep_losses, kind="flow", dims=LOANDIMS, spec=S(["net"], lambda s: s["net"]), sqlv="sum(CASE WHEN f.part = 'recovery' THEN -f.amt ELSE f.amt END)"),
    "M35": dict(facts=["losses", "lsnap"], prep=prep_ratio_r13, kind="calendar", dims=["product", "family", "currency", "region", "branch", "officer"], spec=dict(sum=["num", "den", "den_w"], f=None, pop="isbal"), r13=True),
    "M36": dict(facts=["accr"], prep=None, kind="calendar", dims=LOANDIMS, spec=S(["amt"], lambda s: s["amt"]), sqlv="sum(f.amt)"),
    "M37": dict(facts=["fees"], prep=None, kind="flow", dims=["product", "family", "currency", "region", "segment", "age_band", "branch", "fee_type"], spec=S(["amt"], lambda s: s["amt"]), sqlv="sum(f.amt)"),
    "M38": dict(facts=["accr", "fees"], prep=None, kind="calendar", dims=["product", "family", "currency", "region", "segment", "age_band", "branch"], spec=S(["amt"], lambda s: s["amt"]), sqlv="sum(f.amt)"),
    "M39": dict(facts=["accr", "lsnap"], prep=prep_ratio_r13, kind="calendar", dims=["product", "family", "currency", "region", "branch", "officer"], spec=dict(sum=["num", "den", "den_w"], f=None, pop="isbal"), r13=True),
    # deposits
    "M40": dict(facts=["dsnap"], prep=prep_dsnap, kind="snapshot", dims=DEPDIMS, spec=S(["bal"], lambda s: s["bal"])),
    "M41": dict(facts=["dsnap"], prep=prep_dsnap, kind="snapshot", dims=DEPDIMS, spec=S(["actn"], lambda s: s["actn"]), pop_filter="act"),
    "M42": dict(facts=["dsnapcust"], prep=None, kind="snapshot", dims=DEPDIMS, spec=dict(nuniq={"n": "cust"}, f=lambda s: s["n"]), sqlv="count(DISTINCT f.cust)"),
    "M43": dict(facts=["dsnap"], prep=prep_dsnap, kind="snapshot", dims=DEPDIMS, spec=S(["bal_act", "actn"], lambda s: s["bal_act"] / s["actn"]), pop_filter="act"),
    "M44": dict(facts=["dopen"], prep=prep_one, kind="flow", dims=DEPDIMS, spec=S(["one"], lambda s: s["one"]), sqlv="count(*)"),
    "M45": dict(facts=["dtxn"], prep=prep_txn, kind="flow", dims=DEPDIMS, spec=S(["cr"], lambda s: s["cr"]), pop_filter="has_cr", sqlv="sum(f.cr)"),
    "M46": dict(facts=["dtxn"], prep=prep_txn, kind="flow", dims=DEPDIMS, spec=S(["dr"], lambda s: s["dr"]), pop_filter="has_dr", sqlv="sum(f.dr)"),
    "M47": dict(facts=["dtxn"], prep=prep_txn, kind="flow", dims=DEPDIMS, spec=S(["net"], lambda s: s["net"]), sqlv="sum(f.cr) - sum(f.dr)"),
    "M48": dict(facts=["lsnap", "dsnap"], prep=prep_m48, kind="snapshot", dims=["currency", "region", "segment"], spec=S(["lbal", "dbal"], lambda s: 100 * s["lbal"] / s["dbal"], pop="isdep")),
    # customers and households
    "M49": dict(facts=["lsnapcust", "dsnapcust"], prep=None, kind="snapshot", dims=["product", "family", "region", "segment", "age_band"], spec=dict(nuniq={"n": "cust"}, f=lambda s: s["n"])),
    "M50": dict(facts=["newcust"], prep=None, kind="flow", dims=CUSTDIMS, spec=dict(nuniq={"n": "cust"}, f=lambda s: s["n"]), sqlv="count(DISTINCT f.cust)"),
    "M51": dict(facts=["lsnapcust", "dsnapcust"], prep=prep_m51, kind="snapshot", dims=CUSTDIMS, spec=dict(nuniq={"n": "cust"}, nuniq_where={"n": "multi"}, f=lambda s: s["n"], pop="multi")),
    "M52": dict(facts=["lsnapcust", "dsnapcust"], prep=prep_m52, kind="snapshot", dims=CUSTDIMS, spec=dict(nuniq={"cp": "cp", "n": "cust"}, f=lambda s: s["cp"] / s["n"])),
    "M53": dict(facts=["hh"], prep=None, kind="snapshot", dims=[], spec=dict(nuniq={"n": "hh"}, f=lambda s: s["n"]), sqlv="count(DISTINCT f.hh)"),
    # service and marketing
    "M54": dict(facts=["calls"], prep=prep_one, kind="flow", dims=["region", "segment", "age_band", "branch", "reason"], spec=S(["one"], lambda s: s["one"])),
    "M55": dict(facts=["calls", "lsnapcust", "dsnapcust"], prep=prep_m55, kind="month", dims=CUSTDIMS, spec=dict(sum=["ncall"], nuniq={"nden": "dcust"}, f=None, pop="isden"), m55=True),
    "M56": dict(facts=["compl_open"], prep=prep_compl, kind="flow", dims=["region", "segment", "age_band", "category"], spec=S(["one"], lambda s: s["one"]), sqlv="count(*)"),
    "M57": dict(facts=["compl_res"], prep=prep_compl, kind="flow", dims=["region", "segment", "age_band", "category"], spec=S(["within", "one"], lambda s: 100 * s["within"] / s["one"]), sqlv="100.0 * count(*) FILTER (WHERE f.within) / count(*)"),
    "M58": dict(facts=["contacts"], prep=prep_contacts, kind="flow", dims=["region", "segment", "age_band", "campaign", "campaign_channel"], spec=S(["cnt"], lambda s: s["cnt"]), pop_filter="counted", sqlv="count(*) FILTER (WHERE f.counted)"),
    "M59": dict(facts=["contacts"], prep=prep_contacts, kind="flow", dims=["region", "segment", "age_band", "campaign", "campaign_channel"], spec=S(["resp", "cnt"], lambda s: 100 * s["resp"] / s["cnt"]), pop_filter="counted", sqlv="100.0 * count(*) FILTER (WHERE f.counted AND f.responded) / count(*) FILTER (WHERE f.counted)"),
    "M60": dict(facts=["contacts"], prep=prep_contacts, kind="flow", dims=["region", "segment", "age_band", "campaign", "campaign_channel"], spec=S(["brn"], lambda s: s["brn"]), pop_filter="breach", sqlv="count(*) FILTER (WHERE NOT f.counted)"),
}
