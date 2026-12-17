"""Templates for the catalog metrics M01 to M60 and the three revenue definitions."""
import datetime as dt

from lib_sql import (opt_filter, CUSTOMER_DIMS, D, DATA_END, Parts, TEST, acct_dim, acct_owner, assemble, cust_dim,
                     cust_direct, dollars, fx, loan_dim, loan_owner, valid_on, age_band)
from periods import flow_time, snap_time, wrap_avg, wrap_predata, last_quarter

TEMPLATES = {}
CTE_SEP = ",\n"


def template(tid, metric, dims, shapes, errors, teams, weight=1.0, min_ts=None):
    def deco(fn):
        TEMPLATES[tid] = dict(id=tid, metric=metric, dims=dims, shapes=shapes, errors=set(errors),
                              teams=teams, weight=weight, fn=fn, min_ts=min_ts)
        return fn
    return deco


def finish(c, P, sel_time, grp_time, dim_expr, dim_alias, measures, frm, info=None, measure_alias=None,
           avg_wrap=False, dim_list=None):
    sel = list(sel_time)
    grp = list(grp_time)
    if dim_expr:
        sel.append(f"{dim_expr} AS {dim_alias}")
        grp.append(dim_expr)
    sel += measures
    ordinal = c.style["ordinal"]
    sql = assemble(P, sel, frm, group=grp or None, order="1" if sel_time or dim_expr else None, ordinal=ordinal)
    if avg_wrap:
        sql = assemble(P, sel, frm, group=grp or None, ordinal=ordinal)
        return sql
    if info and info.get("shape") == "predata" and measure_alias:
        sql = assemble(P, sel, frm, group=grp or None, ordinal=ordinal)
        return wrap_predata(sql, info, measure_alias)
    return sql


# =================================================================== loan snapshots

LS_ERRS_COMMON = ["E-01", "E-13", "E-14", "E-54", "E-05", "E-38", "E-39", "E-56", "E-57", "E-58", "E-59", "E-60",
                  "E-07", "E-08", "E-09", "E-25", "E-27", "E-30", "E-42", "E-44", "E-45", "E-46", "E-47", "E-48",
                  "E-49", "E-50"]

LOAN_DIMS = ["none", "product", "product_family", "currency", "region", "segment", "age_band", "branch", "officer"]


def loan_snapshot(c, metric):
    P = Parts()
    dim = c.dim()
    P.join("JOIN loans l ON l.loan_id = s.loan_id")
    sel_t, grp_t, info = snap_time(c, P, "s.snapshot_date", c.tmpl["shapes"])
    shape = info["shape"]
    opt_filter(c, P, "loan", "l")
    if metric == "M03":
        role = " AND lb.role = 'primary'" if c.e("E-55") else ""
        if c.e("E-62"):
            P.join(f"JOIN loan_borrowers lb ON lb.loan_id = s.loan_id{role}")
            P.join("JOIN customers c ON c.customer_id = lb.customer_id")
            if not c.e("E-13"):
                P.where.append(f"c.email NOT LIKE {TEST}")
            P.where.append("s.balance > 0")
            inner = assemble(P, ["DISTINCT ON (lb.customer_id) lb.customer_id", "l.product_code"],
                             "loan_balance_snapshots s", order="lb.customer_id, l.orig_date")
            return (f"SELECT product_code, COUNT(*) AS active_borrowers\nFROM (\n{inner}\n) t\n"
                    f"GROUP BY product_code\nORDER BY 1")
        P.join(f"JOIN loan_borrowers lb ON lb.loan_id = s.loan_id{role}")
        P.join("JOIN customers c ON c.customer_id = lb.customer_id")
        if not c.e("E-13"):
            P.where.append(f"c.email NOT LIKE {TEST}")
        cid = "lb.customer_id"
    else:
        cid = loan_owner(c, P, "s", need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim == "collateral_type":
        if c.e("E-04"):
            P.join("JOIN loan_collateral col ON col.loan_id = s.loan_id")
            dim_expr, dim_alias = "col.collateral_type", "collateral_type"
        else:
            P.join("LEFT JOIN (SELECT DISTINCT loan_id, collateral_type FROM loan_collateral) col ON col.loan_id = s.loan_id")
            dim_expr, dim_alias = "COALESCE(col.collateral_type, 'none')", "collateral_type"
    elif dim != "none":
        dim_expr, dim_alias = loan_dim(c, P, dim, "l", cid, "s.snapshot_date")
    if metric == "M11" and c.e("E-03"):
        P.join("LEFT JOIN loan_collateral col ON col.loan_id = s.loan_id")
    bal = None
    if metric in LS_MONEY:
        bal = fx(c, P, "s.balance", "l.currency_code", "s.snapshot_date", big=(shape != "single"))
    if c.e("E-25"):
        P.where.append("l.status = 'active'")
    else:
        P.where.append("s.balance > 0")
    cnt = "COUNT(DISTINCT s.loan_id)" if (c.style["count_distinct"] and not c.e("E-01")) else "COUNT(*)"
    m = {
        "M01": f"{dollars(c, f'SUM({bal})')} AS outstanding_balance_cad",
        "M02": f"{cnt} AS active_loans",
        "M03": "COUNT(DISTINCT lb.customer_id) AS active_borrowers",
        "M04": f"{dollars(c, f'SUM({bal}) / {cnt}')} AS avg_balance_per_loan_cad",
        "M05": f"ROUND(100.0 * COUNT(*) FILTER (WHERE s.days_past_due >= 30) / {cnt}, 2) AS dq30_rate_pct",
        "M06": f"ROUND(100.0 * COUNT(*) FILTER (WHERE s.days_past_due >= 90) / {cnt}, 2) AS dq90_rate_pct",
        "M07": f"{dollars(c, f'COALESCE(SUM({bal}) FILTER (WHERE s.days_past_due >= 30), 0)')} AS dq30_balance_cad",
        "M08": f"{dollars(c, f'COALESCE(SUM({bal}) FILTER (WHERE s.days_past_due >= 90), 0)')} AS dq90_balance_cad",
        "M09": f"ROUND(100.0 * COALESCE(SUM({bal}) FILTER (WHERE s.days_past_due >= 90), 0) / SUM({bal}), 2) AS dq90_balance_share_pct",
    }
    if metric == "M10":
        cond = "" if c.e("E-43") else " AND m.mod_date <= s.snapshot_date"
        m["M10"] = (f"COUNT(*) FILTER (WHERE EXISTS (SELECT 1 FROM loan_modifications m\n"
                    f"                                  WHERE m.loan_id = s.loan_id{cond})) AS modified_active_loans")
    if metric == "M11":
        if c.e("E-03"):
            m["M11"] = f"ROUND(100.0 * COALESCE(SUM({bal}) FILTER (WHERE col.loan_id IS NOT NULL), 0) / SUM({bal}), 2) AS secured_share_pct"
        else:
            m["M11"] = (f"ROUND(100.0 * COALESCE(SUM({bal}) FILTER (WHERE EXISTS (SELECT 1 FROM loan_collateral col WHERE col.loan_id = s.loan_id)), 0)\n"
                        f"             / SUM({bal}), 2) AS secured_share_pct")
    measure = m[metric]
    alias = measure.rsplit(" AS ", 1)[1]
    if c.e("E-61"):
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loan_balance_snapshots s", avg_wrap=True)
        return wrap_avg(inner, [], alias)
    if shape == "avg_me":
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loan_balance_snapshots s", avg_wrap=True)
        return wrap_avg(inner, [dim_alias] if dim_alias else [], alias)
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loan_balance_snapshots s", info, alias)


CURRENCY_ERRS = {"E-44", "E-45", "E-46", "E-47", "E-48", "E-49", "E-50", "E-51", "E-52", "E-53"}
LS_MONEY = {"M01", "M04", "M07", "M08", "M09", "M11"}


def _reg_loan_snapshot(metric, teams, extra_dims=(), extra_errs=(), shapes=None, weight=1.0, dims=None):
    shapes = shapes or ["single", "monthly", "quarter_sum", "fiscal_snap", "predata"]
    errs = LS_ERRS_COMMON + list(extra_errs)
    if metric not in LS_MONEY:
        errs = [e for e in errs if e not in CURRENCY_ERRS]
    if metric in ("M09", "M11"):
        errs = [e for e in errs if e != "E-45"]
    if metric == "M03":
        errs = [e for e in errs if e not in ("E-01", "E-14", "E-54")]
    dims = dims or (LOAN_DIMS + list(extra_dims))

    @template(f"LS-{metric}", metric, dims, shapes, errs, teams, weight)
    def _t(c, metric=metric):
        return loan_snapshot(c, metric)


_reg_loan_snapshot("M01", {"finance": 3, "risk": 2, "branch network": 3}, extra_dims=["collateral_type"],
                   extra_errs=["E-04", "E-28"], shapes=["single", "monthly", "quarter_sum", "avg_me", "fiscal_snap", "predata"])
_reg_loan_snapshot("M02", {"risk": 1, "branch network": 1.5, "finance": 0.5}, extra_dims=["collateral_type"],
                   extra_errs=["E-04", "E-28"], shapes=["single", "monthly", "quarter_sum", "avg_me", "fiscal_snap", "predata"])
_reg_loan_snapshot("M03", {"risk": 1, "marketing": 0.5, "branch network": 0.5},
                   extra_errs=["E-55", "E-62"], dims=["none", "product", "region", "segment", "age_band", "branch"],
                   shapes=["single", "monthly", "quarter_sum", "fiscal_snap"])
_reg_loan_snapshot("M04", {"finance": 1, "risk": 1, "branch network": 0.5}, extra_errs=["E-61"],
                   shapes=["single", "monthly", "fiscal_snap"])
_reg_loan_snapshot("M05", {"risk": 3, "branch network": 1}, extra_errs=["E-61"], shapes=["single", "monthly", "fiscal_snap"])
_reg_loan_snapshot("M06", {"risk": 3}, extra_errs=["E-61"], shapes=["single", "monthly", "fiscal_snap"])
_reg_loan_snapshot("M07", {"risk": 2}, shapes=["single", "monthly", "quarter_sum", "fiscal_snap"])
_reg_loan_snapshot("M08", {"risk": 2, "finance": 0.5}, shapes=["single", "monthly", "quarter_sum", "fiscal_snap"])
_reg_loan_snapshot("M09", {"risk": 2}, extra_errs=["E-61"], shapes=["single", "monthly", "fiscal_snap"])
_reg_loan_snapshot("M10", {"risk": 2}, extra_errs=["E-43"], shapes=["single", "monthly", "fiscal_snap"])
_reg_loan_snapshot("M11", {"risk": 2}, extra_errs=["E-03", "E-61"], shapes=["single", "monthly", "fiscal_snap"])


# =================================================================== deposit snapshots

DS_ERRS = ["E-02", "E-13", "E-14", "E-54", "E-05", "E-38", "E-39", "E-56", "E-57", "E-58", "E-59", "E-60",
           "E-26", "E-27", "E-30", "E-42", "E-44", "E-45", "E-46", "E-47", "E-48", "E-49", "E-50"]
DEP_DIMS = ["none", "product", "currency", "region", "segment", "age_band", "acct_branch"]


def dep_snapshot(c, metric):
    P = Parts()
    dim = c.dim()
    P.join("JOIN deposit_accounts da ON da.account_id = b.account_id")
    sel_t, grp_t, info = snap_time(c, P, "b.snapshot_date", c.tmpl["shapes"])
    shape = info["shape"]
    opt_filter(c, P, "acct", "da")
    if metric == "M42":
        role = " AND ah.role = 'primary'" if c.e("E-55") else ""
        P.join(f"JOIN account_holders ah ON ah.account_id = b.account_id{role}")
        P.join("JOIN customers c ON c.customer_id = ah.customer_id")
        if not c.e("E-13"):
            P.where.append(f"c.email NOT LIKE {TEST}")
        cid = "ah.customer_id"
    else:
        cid = acct_owner(c, P, "b", need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = acct_dim(c, P, dim.replace("acct_", ""), "da", cid, "b.snapshot_date")
    bal = None
    if metric in ("M40", "M43"):
        bal = fx(c, P, "b.balance", "da.currency_code", "b.snapshot_date", big=(shape != "single"))
    active = "b.status = 'open' AND b.balance > 0"
    if metric == "M40":
        if c.e("E-26"):
            P.where.append("b.status = 'open'")
        measure = f"{dollars(c, f'SUM({bal})')} AS deposit_balance_cad"
    elif metric == "M41":
        measure = "COUNT(*) AS active_deposit_accounts" if c.e("E-26") else f"COUNT(*) FILTER (WHERE {active}) AS active_deposit_accounts"
    elif metric == "M42":
        if not c.e("E-26"):
            P.where.append(active)
        measure = "COUNT(DISTINCT ah.customer_id) AS depositors"
    else:  # M43
        if c.e("E-26"):
            measure = f"{dollars(c, f'SUM({bal}) / COUNT(*)')} AS avg_deposit_balance_cad"
        else:
            P.where.append(active)
            measure = f"{dollars(c, f'SUM({bal}) / COUNT(*)')} AS avg_deposit_balance_cad"
    alias = measure.rsplit(" AS ", 1)[1]
    if shape == "avg_me" or c.e("E-61"):
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "deposit_balance_snapshots b", avg_wrap=True)
        return wrap_avg(inner, [] if c.e("E-61") else ([dim_alias] if dim_alias else []), alias)
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "deposit_balance_snapshots b", info, alias)


for _m, _teams, _x, _shapes in [
    ("M40", {"finance": 2, "branch network": 2, "marketing": 0.5}, ["E-28"], ["single", "monthly", "quarter_sum", "avg_me", "fiscal_snap", "predata"]),
    ("M41", {"operations": 1, "branch network": 1}, ["E-28"], ["single", "monthly", "quarter_sum", "avg_me", "fiscal_snap"]),
    ("M42", {"marketing": 1, "branch network": 0.5}, ["E-55"], ["single", "monthly", "quarter_sum", "fiscal_snap"]),
    ("M43", {"branch network": 1, "finance": 0.5}, ["E-61"], ["single", "monthly", "fiscal_snap"]),
]:
    def _mk(m):
        errs = DS_ERRS + _x
        if m in ("M41", "M42"):
            errs = [e for e in errs if e not in CURRENCY_ERRS]
        if m == "M42":
            errs = [e for e in errs if e not in ("E-02", "E-14", "E-54")]

        @template(f"DS-{m}", m, DEP_DIMS, _shapes, errs, _teams)
        def _t(c, metric=m):
            return dep_snapshot(c, metric)
    _mk(_m)


# =================================================================== loan-to-deposit ratio

@template("LDR-M48", "M48", ["none", "currency", "region", "segment"], ["single", "monthly"],
          ["E-01", "E-02", "E-13", "E-26", "E-44", "E-47", "E-49", "E-56", "E-57", "E-25"], {"finance": 2, "risk": 0.3})
def t_ldr(c):
    dim = c.dim()
    shape = c.shape(c.tmpl["shapes"])
    from periods import snap_single, snap_range
    if shape == "single":
        d = snap_single(c)
        lf, df = f"s.snapshot_date = {D(d)}", f"b.snapshot_date = {D(d)}"
    else:
        a, b = snap_range(c)
        lf, df = f"s.snapshot_date BETWEEN {D(a)} AND {D(b)}", f"b.snapshot_date BETWEEN {D(a)} AND {D(b)}"
    Pl, Pd = Parts(), Parts()
    Pl.join("JOIN loans l ON l.loan_id = s.loan_id")
    need = dim in CUSTOMER_DIMS
    cidl = loan_owner(c, Pl, "s", need_customer=need)
    Pd.join("JOIN deposit_accounts da ON da.account_id = b.account_id")
    cidd = acct_owner(c, Pd, "b", need_customer=need)
    dl = dd = None
    if dim == "currency":
        dl, dd = "l.currency_code", "da.currency_code"
    elif dim != "none":
        dl, _ = cust_dim(c, Pl, dim, cidl, "s.snapshot_date")
        dd, _ = cust_dim(c, Pd, dim, cidd, "b.snapshot_date")
    lbal = fx(c, Pl, "s.balance", "l.currency_code", "s.snapshot_date", big=True)
    dbal = fx(c, Pd, "b.balance", "da.currency_code", "b.snapshot_date", big=True)
    Pl.where.insert(0, lf)
    Pl.where.append("l.status = 'active'" if c.e("E-25") else "s.balance > 0")
    Pd.where.insert(0, df)
    if c.e("E-26"):
        Pd.where.append("b.status = 'open'")
    ctes = []
    for P in (Pl, Pd):
        for x in P.ctes:
            if x not in ctes:
                ctes.append(x)
        P.ctes = []
    lsel = ["s.snapshot_date"] + ([f"{dl} AS grp"] if dl else []) + [f"SUM({lbal}) AS loan_cents"]
    dsel = ["b.snapshot_date"] + ([f"{dd} AS grp"] if dd else []) + [f"SUM({dbal}) AS dep_cents"]
    ng = 2 if dl else 1
    lq = assemble(Pl, lsel, "loan_balance_snapshots s", group=[str(i + 1) for i in range(ng)])
    dq = assemble(Pd, dsel, "deposit_balance_snapshots b", group=[str(i + 1) for i in range(ng)])
    ind = lambda s: "  " + s.replace("\n", "\n  ")
    ctes += [f"lo AS (\n{ind(lq)}\n)", f"de AS (\n{ind(dq)}\n)"]
    on = "de.snapshot_date = lo.snapshot_date" + (" AND de.grp = lo.grp" if dl else "")
    gcol = "lo.grp AS " + {"currency": "currency_code", "region": "province", "segment": "segment"}[dim] + ",\n       " if dl else ""
    return (f"WITH {CTE_SEP.join(ctes)}\n"
            f"SELECT lo.snapshot_date,\n       {gcol}ROUND(lo.loan_cents / 100.0, 2) AS loans_cad,\n"
            f"       ROUND(de.dep_cents / 100.0, 2) AS deposits_cad,\n"
            f"       ROUND(100.0 * lo.loan_cents / NULLIF(de.dep_cents, 0), 1) AS loan_to_deposit_pct\n"
            f"FROM lo\nJOIN de ON {on}\nORDER BY 1" + (", 2" if dl else ""))


# =================================================================== originations

ORIG_ERRS = ["E-01", "E-13", "E-14", "E-54", "E-05", "E-38", "E-39", "E-56", "E-57", "E-58", "E-59", "E-60",
             "E-07", "E-08", "E-09", "E-31", "E-29", "E-41", "E-42", "E-44", "E-45", "E-46", "E-47", "E-48", "E-49", "E-50"]
ORIG_DIMS = ["none", "product", "product_family", "currency", "region", "segment", "age_band", "branch", "officer", "channel"]
FLOW_SHAPES = ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_period", "fiscal_quarter",
               "fiscal_total", "year", "year_all", "cross_floor", "predata"]


def originations(c, metric):
    P = Parts()
    dim = c.dim()
    cid = loan_owner(c, P, "l", need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = loan_dim(c, P, dim, "l", cid, "l.orig_date")
    sel_t, grp_t, info = flow_time(c, P, "l.orig_date", c.tmpl["shapes"], floor="orig")
    shape = info["shape"]
    if metric != "M18":
        opt_filter(c, P, "loan", "l")
    if c.e("E-51") and shape.startswith("total") or c.e("E-51") and shape == "fiscal_total":
        end = info.get("end") or c.today
        rate = (f"(SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = 'USD' AND r.rate_date <= {D(min(end, DATA_END))} "
                f"ORDER BY r.rate_date DESC LIMIT 1)")
        p = None
        measure = (f"ROUND(SUM(l.principal) FILTER (WHERE l.currency_code = 'CAD') / 100.0\n"
                   f"       + COALESCE(SUM(l.principal) FILTER (WHERE l.currency_code = 'USD'), 0) / 100.0 * {rate}, 2) AS new_volume_cad")
    elif metric == "M12":
        p = "l.principal"
    else:
        p = fx(c, P, "l.principal", "l.currency_code", "l.orig_date")
    w = "l.principal" if c.e("E-53") else p
    m = {
        "M12": "COUNT(*) AS new_loans",
        "M13": f"{dollars(c, f'SUM({p})')} AS new_volume_cad" if p else None,
        "M14": f"{dollars(c, f'SUM({p}) / COUNT(*)')} AS avg_new_loan_cad",
        "M15": f"ROUND(SUM(l.annual_rate_bps * {w}) / SUM({w}) / 100.0, 3) AS wavg_rate_pct",
        "M16": f"ROUND(SUM(l.term_months * {w}) / SUM({w}), 1) AS wavg_term_months",
        "M18": f"ROUND(100.0 * COALESCE(SUM({p}) FILTER (WHERE l.currency_code = 'USD'), 0) / SUM({p}), 2) AS usd_share_pct",
    }
    measure = m[metric] if not (metric == "M13" and p is None) else measure
    alias = measure.rsplit(" AS ", 1)[1]
    if c.e("E-61"):
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loans l", avg_wrap=True)
        return wrap_avg(inner, [], alias)
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loans l", info, alias)


for _m, _teams, _x in [
    ("M12", {"finance": 2, "branch network": 2, "risk": 0.5, "marketing": 0.5}, []),
    ("M13", {"finance": 3, "branch network": 2}, ["E-51"]),
    ("M14", {"finance": 1, "branch network": 0.5}, ["E-61"]),
    ("M15", {"finance": 2, "risk": 0.5}, ["E-53", "E-61"]),
    ("M16", {"finance": 1}, ["E-53"]),
    ("M18", {"finance": 1}, ["E-61"]),
]:
    def _mk(m, teams, x):
        dims = ORIG_DIMS if m != "M18" else [d for d in ORIG_DIMS if d != "currency"]
        errs = ORIG_ERRS + x
        if m in ("M15", "M16", "M18"):
            errs = [e for e in errs if e not in ("E-42", "E-45")]
        if m == "M12":
            errs = [e for e in errs if e not in CURRENCY_ERRS]

        @template(f"OR-{m}", m, dims, FLOW_SHAPES if m in ("M12", "M13") else [s for s in FLOW_SHAPES if s != "predata"],
                  errs, teams)
        def _t(c, metric=m):
            return originations(c, metric)
    _mk(_m, _teams, _x)


# =================================================================== new borrowers M17

@template("NB-M17", "M17", ["none", "product", "region", "segment", "age_band"],
          ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_quarter", "cross_floor"],
          ["E-32", "E-55", "E-62", "E-13", "E-31", "E-56", "E-57", "E-58", "E-29"],
          {"marketing": 2, "risk": 0.5, "finance": 0.3})
def t_new_borrowers(c):
    dim = c.dim()
    P = Parts()
    cond = []
    if c.e("E-32"):
        cond.append("l.orig_date >= DATE '2023-11-01'")
    if c.e("E-55"):
        cond.append("lb.role = 'primary'")
    w = ("\n  WHERE " + " AND ".join(cond)) if cond else ""
    P.cte(f"first_loan AS (\n  SELECT lb.customer_id, MIN(l.orig_date) AS first_orig\n  FROM loan_borrowers lb\n"
          f"  JOIN loans l ON l.loan_id = lb.loan_id{w}\n  GROUP BY lb.customer_id\n)")
    P.join("JOIN customers c ON c.customer_id = f.customer_id")
    if not c.e("E-13"):
        P.where.append(f"c.email NOT LIKE {TEST}")
    sel_t, grp_t, info = flow_time(c, P, "f.first_orig", c.tmpl["shapes"], floor="orig")
    if not c.e("E-31") and "f.first_orig >= DATE '2023-11-01'" not in P.where:
        P.where.append("f.first_orig >= DATE '2023-11-01'")
    if dim == "product":
        if c.e("E-62"):
            P.join("JOIN LATERAL (SELECT l2.product_code FROM loan_borrowers lb2 JOIN loans l2 ON l2.loan_id = lb2.loan_id\n"
                   "              WHERE lb2.customer_id = f.customer_id AND l2.orig_date = f.first_orig\n"
                   "              ORDER BY l2.loan_id LIMIT 1) fp ON true")
            dim_expr = "fp.product_code"
        else:
            P.join("JOIN loan_borrowers lb2 ON lb2.customer_id = f.customer_id")
            P.join("JOIN loans l2 ON l2.loan_id = lb2.loan_id AND l2.orig_date = f.first_orig")
            dim_expr = "l2.product_code"
        dim_alias = "product_code"
    elif dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "f.customer_id", "f.first_orig")
    else:
        dim_expr = dim_alias = None
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, ["COUNT(DISTINCT f.customer_id) AS new_borrowers"],
                  "first_loan f", info, "new_borrowers")


# =================================================================== applications

APP_DIMS = ["none", "product", "currency", "region", "segment", "channel"]
APP_SHAPES = ["total_month", "total_quarter", "total_ytd", "month", "quarter", "day", "fiscal_period", "fiscal_quarter",
              "fiscal_total", "year"]


def applications(c, metric):
    P = Parts()
    dim = c.dim()
    cust_direct(c, P, "a.customer_id")
    dcol = "a.received_date" if metric == "M19" else "a.decision_date"
    sel_t, grp_t, info = flow_time(c, P, dcol, c.tmpl["shapes"])
    opt_filter(c, P, "app", "a")
    dim_expr = dim_alias = None
    if dim in ("product", "currency", "channel"):
        dim_expr, dim_alias = {"product": ("a.product_code", "product_code"), "currency": ("a.currency_code", "currency_code"),
                               "channel": ("a.channel", "channel")}[dim]
    elif dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "a.customer_id", dcol)
    decided = "a.decision IN ('approved', 'declined')"
    if c.e("E-15"):
        decided = "a.decision <> 'pending'" if c.rng_fixed("e15alt", 0.4) else "a.decision_date IS NOT NULL"
    if metric == "M19":
        measure = "COUNT(*) AS applications_received"
    elif metric == "M20":
        P.where.append(decided)
        measure = "COUNT(*) AS applications_decided"
    elif metric == "M21":
        P.where.append("a.decision = 'approved'")
        measure = "COUNT(*) AS approvals"
    elif metric == "M22":
        P.where.append(decided)
        measure = "ROUND(100.0 * COUNT(*) FILTER (WHERE a.decision = 'approved') / COUNT(*), 2) AS approval_rate_pct"
    elif metric == "M23":
        P.where.append(decided)
        measure = "ROUND(100.0 * COUNT(*) FILTER (WHERE a.decision = 'declined') / COUNT(*), 2) AS decline_rate_pct"
    elif metric == "M24":
        P.where.append("a.decision = 'withdrawn'")
        measure = "COUNT(*) AS withdrawals"
    else:  # M25
        P.where.append(decided)
        measure = "percentile_cont(0.5) WITHIN GROUP (ORDER BY a.decision_date - a.received_date) AS median_days_to_decision"
    alias = measure.rsplit(" AS ", 1)[1]
    if c.e("E-61"):
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loan_applications a", avg_wrap=True)
        return wrap_avg(inner, [], alias)
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loan_applications a", info, alias)


for _m, _teams, _x in [
    ("M19", {"marketing": 2, "operations": 2}, ["E-42"]),
    ("M20", {"operations": 2}, ["E-15"]),
    ("M21", {"marketing": 1, "operations": 1}, []),
    ("M22", {"marketing": 2, "operations": 1, "risk": 0.5}, ["E-15", "E-61"]),
    ("M23", {"operations": 1, "risk": 0.5}, ["E-15", "E-61"]),
    ("M24", {"operations": 1}, []),
    ("M25", {"operations": 2}, ["E-15"]),
]:
    def _mk(m, teams, x):
        shapes = APP_SHAPES + (["predata"] if m == "M19" else []) + ["year_all"]

        @template(f"AP-{m}", m, APP_DIMS, shapes, ["E-13", "E-56", "E-57", "E-58", "E-05", "E-29", "E-41"] + x, teams)
        def _t(c, metric=m):
            return applications(c, metric)
    _mk(_m, _teams, _x)


@template("AP-M26", "M26", ["none", "product", "channel"], ["month", "quarter", "total_ytd", "fiscal_quarter", "t12_to_date"],
          ["E-35", "E-13", "E-61"], {"operations": 2, "marketing": 0.5})
def t_pullthrough(c):
    P = Parts()
    dim = c.dim()
    cust_direct(c, P, "a.customer_id")
    P.join("LEFT JOIN loans l ON l.application_id = a.application_id AND l.orig_date <= DATE '2026-09-30'")
    sel_t, grp_t, info = flow_time(c, P, "a.decision_date", c.tmpl["shapes"])
    P.where.append("a.decision = 'approved'")
    end = info.get("end")
    if not c.e("E-35") and (end is None or end > dt.date(2026, 8, 1)):
        P.where.append("a.decision_date <= DATE '2026-08-01'")
    dim_expr, dim_alias = {"none": (None, None), "product": ("a.product_code", "product_code"),
                           "channel": ("a.channel", "channel")}[dim]
    measure = "ROUND(100.0 * COUNT(l.loan_id) / COUNT(*), 2) AS pull_through_pct"
    if c.e("E-61"):
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loan_applications a", avg_wrap=True)
        return wrap_avg(inner, [], "pull_through_pct")
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loan_applications a", info)


# =================================================================== payments

PAY_ERRS = ["E-01", "E-13", "E-14", "E-54", "E-56", "E-57", "E-58", "E-59", "E-60", "E-07", "E-08", "E-29", "E-41",
            "E-42", "E-44", "E-45", "E-46", "E-47", "E-48", "E-49", "E-50", "E-16", "E-51"]
PAY_DIMS = ["none", "product", "currency", "region", "segment", "age_band", "branch", "officer"]


def collections(c, metric):
    P = Parts()
    dim = c.dim()
    P.join("JOIN loans l ON l.loan_id = p.loan_id")
    cid = loan_owner(c, P, "p", need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = loan_dim(c, P, dim, "l", cid, "p.paid_date")
    sel_t, grp_t, info = flow_time(c, P, "p.paid_date", c.tmpl["shapes"])
    P.where.append("p.paid_date IS NOT NULL" if c.e("E-16") else "p.status = 'posted'")
    opt_filter(c, P, "loan", "l")
    col = "p.amount" if metric == "M27" else "p.interest_part"
    alias = "collections_cad" if metric == "M27" else "interest_collected_cad"
    if c.e("E-51") and info["shape"].startswith("total"):
        rate = (f"(SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = 'USD' AND r.rate_date <= {D(info['end'])} "
                f"ORDER BY r.rate_date DESC LIMIT 1)")
        measure = (f"ROUND(SUM({col}) FILTER (WHERE l.currency_code = 'CAD') / 100.0\n"
                   f"       + COALESCE(SUM({col}) FILTER (WHERE l.currency_code = 'USD'), 0) / 100.0 * {rate}, 2) AS {alias}")
    else:
        v = fx(c, P, col, "l.currency_code", "p.paid_date", alt_date="p.due_date", big=info["shape"] in ("month", "quarter", "year", "year_all"))
        measure = f"{dollars(c, f'SUM({v})')} AS {alias}"
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "loan_payments p", info, alias)


TOTAL_SHAPES = ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_period", "fiscal_quarter",
                "fiscal_total", "day", "year", "year_all", "predata"]


@template("PY-M27", "M27", PAY_DIMS, TOTAL_SHAPES, PAY_ERRS, {"finance": 3, "branch network": 1, "risk": 0.5})
def t_m27(c):
    return collections(c, "M27")


@template("PY-M28", "M28", PAY_DIMS, TOTAL_SHAPES, PAY_ERRS, {"finance": 2})
def t_m28(c):
    return collections(c, "M28")


INST_DIMS = ["none", "product", "region", "segment", "age_band", "branch"]


def installments(c, metric):
    P = Parts()
    dim = c.dim()
    if c.e("E-18"):
        frm = "loan_payments i"
    else:
        P.cte("inst AS (\n  SELECT p.loan_id, p.installment_no, MIN(p.due_date) AS due_date\n  FROM loan_payments p\n"
              "  GROUP BY p.loan_id, p.installment_no\n)")
        frm = "inst i"
    P.join("JOIN loans l ON l.loan_id = i.loan_id")
    cid = loan_owner(c, P, "i", need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = loan_dim(c, P, dim, "l", cid, "i.due_date")
    sel_t, grp_t, info = flow_time(c, P, "i.due_date", c.tmpl["shapes"])
    end = info.get("end")
    if metric in ("M30", "M31") and not c.e("E-33") and (end is None or end > dt.date(2026, 8, 31)):
        P.where.append("i.due_date <= DATE '2026-08-31'")
    posted = "" if c.e("E-17") else " AND q.status = 'posted'"
    if metric == "M29":
        measure = "COUNT(*) AS installments_due"
        if not c.e("E-18") and c.rng_fixed("m29_simple", 0.5):
            # simpler style: distinct pairs straight from loan_payments
            P2 = Parts()
            P2.join("JOIN loans l ON l.loan_id = p.loan_id")
            cid = loan_owner(c, P2, "p", need_customer=dim in CUSTOMER_DIMS)
            if dim != "none":
                dim_expr, dim_alias = loan_dim(c, P2, dim, "l", cid, "p.due_date")
            sel_t, grp_t, info = flow_time(c, P2, "p.due_date", c.tmpl["shapes"])
            return finish(c, P2, sel_t, grp_t, dim_expr, dim_alias,
                          ["COUNT(DISTINCT (p.loan_id, p.installment_no)) AS installments_due"], "loan_payments p", info)
    elif metric == "M30":
        win = "i.due_date + 5"
        if c.e("E-34"):
            win = "i.due_date + 30" if c.rng_fixed("e34", 0.5) else None
        cmp_ = f"q.paid_date <= {win}" if win else "q.paid_date < i.due_date + 5"
        measure = (f"ROUND(100.0 * COUNT(*) FILTER (WHERE EXISTS (\n"
                   f"         SELECT 1 FROM loan_payments q WHERE q.loan_id = i.loan_id AND q.installment_no = i.installment_no{posted}\n"
                   f"           AND {cmp_})) / COUNT(*), 2) AS on_time_rate_pct")
    else:
        win = "i.due_date + 30"
        if c.e("E-34"):
            win = "i.due_date + 5"
        measure = (f"COUNT(*) FILTER (WHERE NOT EXISTS (\n"
                   f"         SELECT 1 FROM loan_payments q WHERE q.loan_id = i.loan_id AND q.installment_no = i.installment_no{posted}\n"
                   f"           AND q.paid_date <= {win})) AS missed_installments")
    alias = measure.rsplit(" AS ", 1)[1]
    if c.e("E-61"):
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], frm, avg_wrap=True)
        return wrap_avg(inner, [], alias)
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], frm, info, alias)


INST_SHAPES = ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_period", "fiscal_quarter", "fiscal_total", "t12_to_date"]
INST_ERRS = ["E-01", "E-13", "E-14", "E-54", "E-56", "E-57", "E-58", "E-60", "E-07", "E-08", "E-29", "E-18"]


@template("IN-M29", "M29", INST_DIMS, INST_SHAPES, INST_ERRS, {"risk": 1, "operations": 1})
def t_m29(c):
    return installments(c, "M29")


@template("IN-M30", "M30", INST_DIMS, INST_SHAPES, INST_ERRS + ["E-17", "E-33", "E-34", "E-61"],
          {"risk": 3, "operations": 1})
def t_m30(c):
    return installments(c, "M30")


@template("IN-M31", "M31", INST_DIMS, INST_SHAPES, INST_ERRS + ["E-17", "E-33", "E-34"], {"risk": 3, "operations": 1})
def t_m31(c):
    return installments(c, "M31")


# =================================================================== losses

LOSS_DIMS = ["none", "product", "currency", "region", "segment", "age_band", "branch"]
LOSS_ERRS = ["E-01", "E-13", "E-14", "E-54", "E-56", "E-57", "E-58", "E-07", "E-08", "E-09", "E-29", "E-41",
             "E-44", "E-45", "E-46", "E-47", "E-48", "E-49", "E-50"]
LOSS_SHAPES = ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_quarter", "fiscal_total", "year", "year_all"]


def losses(c, metric):
    P = Parts()
    dim = c.dim()
    if metric == "M32":
        frm, X, dcol, amt, alias = "charge_offs co", "co", "co.charge_off_date", "co.amount", "gross_charge_offs_cad"
        cls = dcol
    elif metric == "M33":
        frm, X, dcol, amt, alias = "recoveries rc", "rc", "rc.recovery_date", "rc.amount", "recoveries_cad"
        cls = dcol
    else:
        cls_col = "co2.charge_off_date" if c.e("E-64") else "rc.recovery_date"
        join64 = "\n  JOIN charge_offs co2 ON co2.loan_id = rc.loan_id" if c.e("E-64") else ""
        P.cte("nco AS (\n  SELECT co.loan_id, co.charge_off_date AS d, co.charge_off_date AS class_date, co.amount AS amt FROM charge_offs co\n"
              f"  UNION ALL\n  SELECT rc.loan_id, rc.recovery_date, {cls_col}, -rc.amount FROM recoveries rc{join64}\n)")
        frm, X, dcol, amt, alias = "nco x", "x", "x.d", "x.amt", "net_charge_offs_cad"
        cls = "x.class_date"
    P.join(f"JOIN loans l ON l.loan_id = {X}.loan_id")
    cid = loan_owner(c, P, X, need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = loan_dim(c, P, dim, "l", cid, cls)
    sel_t, grp_t, info = flow_time(c, P, dcol, c.tmpl["shapes"])
    opt_filter(c, P, "loan", "l")
    v = fx(c, P, amt, "l.currency_code", dcol)
    measure = f"{dollars(c, f'SUM({v})')} AS {alias}"
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], frm, info, alias)


@template("LO-M32", "M32", LOSS_DIMS, LOSS_SHAPES, LOSS_ERRS, {"risk": 2, "finance": 1})
def t_m32(c):
    return losses(c, "M32")


@template("LO-M33", "M33", LOSS_DIMS, LOSS_SHAPES, LOSS_ERRS, {"risk": 1, "finance": 1})
def t_m33(c):
    return losses(c, "M33")


@template("LO-M34", "M34", LOSS_DIMS, LOSS_SHAPES, LOSS_ERRS + ["E-64"], {"risk": 2, "finance": 2})
def t_m34(c):
    return losses(c, "M34")


def rate_metric(c, metric):
    """M35 net charge-off rate and M39 portfolio yield (R13)."""
    dim = c.dim()
    grain = c.pick("grain", ["month", "quarter", "year"], [2, 4, 1])
    if c.e("E-30"):
        grain = "fiscal"
    today = c.today
    from lib_sql import last_me, add_months, month_end
    end = min(last_me(today), DATA_END)
    if grain == "quarter":
        qa, qb = last_quarter(today)
        a, b = add_months(qa, -9 if c.pick("rq", [0, 1]) else -3), qb
    elif grain == "month":
        a, b = add_months(end.replace(day=1), -11), end
    elif grain == "year":
        a, b = dt.date(2024, 1, 1), min(dt.date(today.year - 1, 12, 31), DATA_END)
        if b < a:
            b = end
    else:
        a, b = dt.date(2024, 11, 1) if today > dt.date(2025, 3, 1) else dt.date(2023, 11, 1), end
    a = max(a, dt.date(2023, 11, 1))
    if grain == "fiscal":
        per = lambda col: f"(SELECT fc.fiscal_year * 100 + fc.fiscal_quarter FROM fiscal_calendar fc WHERE fc.calendar_date = {col})"
    else:
        per = lambda col: f"date_trunc('{grain}', {col})::date"
    Pn, Pb = Parts(), Parts()
    # numerator
    if metric == "M35":
        Pn.cte("x AS (\n  SELECT co.loan_id, co.charge_off_date AS d, co.amount AS amt FROM charge_offs co\n"
               "  UNION ALL\n  SELECT rc.loan_id, rc.recovery_date, -rc.amount FROM recoveries rc\n)")
        nfrm, X, dcol, amt = "x", "x", "x.d", "x.amt"
    else:
        nfrm, X, dcol, amt = "interest_accruals a", "a", "a.accrual_month_end", "a.amount"
    Pn.join(f"JOIN loans l ON l.loan_id = {X}.loan_id")
    if metric == "M39" and c.e("E-11"):
        Pn.join("JOIN loan_balance_snapshots s ON s.loan_id = a.loan_id AND s.snapshot_date = a.accrual_month_end")
    if metric == "M39" and c.e("E-10"):
        Pn.join("JOIN loan_balance_snapshots s ON s.loan_id = a.loan_id")
        Pn.where.append(f"s.snapshot_date BETWEEN {D(a)} AND {D(b)}")
    loan_owner(c, Pn, X)
    dn = None
    if dim != "none":
        dn, _ = loan_dim(c, Pn, dim, "l", None, dcol)
    nv = fx(c, Pn, amt, "l.currency_code", dcol, big=True)
    Pn.where.insert(0, f"{dcol} BETWEEN {D(a)} AND {D(b)}")
    Pb.join("JOIN loans l ON l.loan_id = s.loan_id")
    loan_owner(c, Pb, "s")
    db = None
    if dim != "none":
        db, _ = loan_dim(c, Pb, dim, "l", None, "s.snapshot_date")
    bv = fx(c, Pb, "s.balance", "l.currency_code", "s.snapshot_date", big=True)
    Pb.where.insert(0, f"s.snapshot_date BETWEEN {D(a)} AND {D(b)}")
    ctes = []
    for P in (Pn, Pb):
        for x in P.ctes:
            if x not in ctes:
                ctes.append(x)
        P.ctes = []
    nsel = [f"{per(dcol)} AS period"] + ([f"{dn} AS grp"] if dn else []) + [f"SUM({nv}) AS num_cents"]
    bsel = [f"{per('s.snapshot_date')} AS period"] + ([f"{db} AS grp"] if db else []) + \
           [f"SUM({bv}) AS bal_cents", "COUNT(DISTINCT s.snapshot_date) AS own_me"]
    ng = 2 if dn else 1
    ind = lambda s: "  " + s.replace("\n", "\n  ")
    nq = assemble(Pn, nsel, nfrm if metric == "M39" else "x", group=[str(i + 1) for i in range(ng)])
    bq = assemble(Pb, bsel, "loan_balance_snapshots s", group=[str(i + 1) for i in range(ng)])
    mq = (f"SELECT {per('d.snapshot_date')} AS period, COUNT(*) AS n_me\n"
          f"FROM (SELECT DISTINCT snapshot_date FROM loan_balance_snapshots WHERE snapshot_date BETWEEN {D(a)} AND {D(b)}) d\nGROUP BY 1")
    ctes += [f"num AS (\n{ind(nq)}\n)", f"bal AS (\n{ind(bq)}\n)", f"months AS (\n{ind(mq)}\n)"]
    on = "n.period = b.period" + (" AND n.grp = b.grp" if dn else "")
    n_den = "b.own_me" if c.e("E-37") else "mo.n_me"
    if c.e("E-36"):
        if c.rng_fixed("e36", 0.5):
            rate = f"100.0 * COALESCE(n.num_cents, 0) / (b.bal_cents / {n_den})"
        else:
            rate = f"100.0 * (COALESCE(n.num_cents, 0) * 12.0 / 12) / (b.bal_cents / {n_den})"
    else:
        rate = f"100.0 * (COALESCE(n.num_cents, 0) * 12.0 / mo.n_me) / (b.bal_cents / {n_den})"
    name = "nco_rate_annualized_pct" if metric == "M35" else "portfolio_yield_pct"
    gsel = "b.grp AS " + {"product": "product_code", "currency": "currency_code", "branch": "branch", "region": "province"}.get(dim, dim) + ", " if dn else ""
    return (f"WITH {CTE_SEP.join(ctes)}\n"
            f"SELECT b.period, {gsel}ROUND({rate}, 3) AS {name}\n"
            f"FROM bal b\nJOIN months mo ON mo.period = b.period\nLEFT JOIN num n ON {on}\nORDER BY 1" + (", 2" if dn else ""))


RATE_ERRS = ["E-36", "E-37", "E-01", "E-13", "E-14", "E-44", "E-49", "E-07", "E-08", "E-30"]


@template("RT-M35", "M35", ["none", "product", "currency", "branch"], ["n/a"], RATE_ERRS, {"risk": 3, "finance": 2})
def t_m35(c):
    return rate_metric(c, "M35")


@template("RT-M39", "M39", ["none", "product", "currency", "branch"], ["n/a"], RATE_ERRS + ["E-10", "E-11"],
          {"finance": 2, "risk": 1})
def t_m39(c):
    return rate_metric(c, "M39")


# =================================================================== interest income M36

@template("II-M36", "M36", ["none", "product", "product_family", "currency", "region", "segment", "branch"],
          ["total_month", "total_quarter", "total_ytd", "month", "quarter", "year", "fiscal_snap"],
          ["E-01", "E-13", "E-14", "E-54", "E-56", "E-57", "E-58", "E-07", "E-08", "E-11", "E-30", "E-44", "E-45",
           "E-46", "E-47", "E-48", "E-49", "E-50", "E-51"], {"finance": 3, "risk": 0.3})
def t_m36(c):
    P = Parts()
    dim = c.dim()
    P.join("JOIN loans l ON l.loan_id = a.loan_id")
    if c.e("E-11"):
        P.join("JOIN loan_balance_snapshots s ON s.loan_id = a.loan_id AND s.snapshot_date = a.accrual_month_end")
    cid = loan_owner(c, P, "a", need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = loan_dim(c, P, dim, "l", cid, "a.accrual_month_end")
    shape = c.shape(c.tmpl["shapes"])
    if shape == "fiscal_snap":
        sel_t, grp_t, info = snap_time(c, P, "a.accrual_month_end", ["fiscal_snap"])
    else:
        sel_t, grp_t, info = flow_time(c, P, "a.accrual_month_end", [shape])
    if c.e("E-51") and shape.startswith("total"):
        rate = (f"(SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = 'USD' AND r.rate_date <= {D(info['end'])} "
                f"ORDER BY r.rate_date DESC LIMIT 1)")
        measure = (f"ROUND(SUM(a.amount) FILTER (WHERE l.currency_code = 'CAD') / 100.0\n"
                   f"       + COALESCE(SUM(a.amount) FILTER (WHERE l.currency_code = 'USD'), 0) / 100.0 * {rate}, 2) AS interest_income_cad")
    else:
        v = fx(c, P, "a.amount", "l.currency_code", "a.accrual_month_end", big=shape not in ("total_month",))
        measure = f"{dollars(c, f'SUM({v})')} AS interest_income_cad"
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "interest_accruals a", info)


# =================================================================== fees M37 and revenue

def fee_owner(c, P, need_customer=False):
    st = "" if c.e("E-12") else "f.source_type = 'loan' AND "
    sd = "" if c.e("E-12") else "f.source_type = 'deposit_account' AND "
    if c.e("E-14") and not need_customer:
        return None
    P.join(f"LEFT JOIN loan_borrowers lb ON {st}lb.loan_id = f.source_id AND lb.role = 'primary'")
    P.join(f"LEFT JOIN account_holders ah ON {sd}ah.account_id = f.source_id AND ah.role = 'primary'")
    P.join("JOIN customers c ON c.customer_id = COALESCE(lb.customer_id, ah.customer_id)")
    if not c.e("E-13"):
        P.where.append(f"c.email NOT LIKE {TEST}")
    return "c.customer_id"


def fee_filter(c, P, kind="net"):
    if kind == "net":
        if c.e("E-19"):
            P.where.append("NOT f.waived")
        elif c.e("E-20"):
            P.where.append("f.status = 'charged'")
        else:
            P.where.append("f.status = 'charged' AND NOT f.waived")
    elif kind == "fin_old":
        P.where.append("f.status = 'charged'")


@template("FE-M37", "M37", ["none", "fee_type", "product", "source_type", "region", "segment"],
          ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_period", "fiscal_quarter",
           "fiscal_total", "year_all"],
          ["E-19", "E-20", "E-12", "E-52", "E-13", "E-14", "E-44", "E-45", "E-47", "E-49", "E-51", "E-56", "E-57",
           "E-29", "E-41"], {"finance": 3, "branch network": 1, "marketing": 0.3})
def t_m37(c):
    P = Parts()
    dim = c.dim()
    if c.e("E-52"):
        dim = "none"
    cid = fee_owner(c, P, need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    st = "" if c.e("E-12") else "f.source_type = 'loan' AND "
    sd = "" if c.e("E-12") else "f.source_type = 'deposit_account' AND "
    if dim == "fee_type":
        dim_expr, dim_alias = "f.fee_type", "fee_type"
    elif dim == "source_type":
        dim_expr, dim_alias = "f.source_type", "source_type"
    elif dim == "product":
        P.join(f"LEFT JOIN loans l ON {st}l.loan_id = f.source_id")
        P.join(f"LEFT JOIN deposit_accounts da ON {sd}da.account_id = f.source_id")
        dim_expr, dim_alias = "COALESCE(l.product_code, da.product_code)", "product_code"
    elif dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, cid, "f.fee_date")
    sel_t, grp_t, info = flow_time(c, P, "f.fee_date", c.tmpl["shapes"])
    fee_filter(c, P)
    if c.e("E-52"):
        P.join("JOIN loans l ON f.source_type = 'loan' AND l.loan_id = f.source_id")
        v = fx(c, P, "f.amount", "l.currency_code", "f.fee_date", big=True)
    elif c.e("E-51") and info["shape"].startswith("total"):
        rate = (f"(SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = 'USD' AND r.rate_date <= {D(info['end'])} "
                f"ORDER BY r.rate_date DESC LIMIT 1)")
        measure = (f"ROUND(SUM(f.amount) FILTER (WHERE f.currency_code = 'CAD') / 100.0\n"
                   f"       + COALESCE(SUM(f.amount) FILTER (WHERE f.currency_code = 'USD'), 0) / 100.0 * {rate}, 2) AS net_fee_income_cad")
        return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "fees f", info)
    else:
        v = fx(c, P, "f.amount", "f.currency_code", "f.fee_date", big=True)
    measure = f"{dollars(c, f'SUM({v})')} AS {'loan_fee_income_cad' if c.e('E-52') else 'net_fee_income_cad'}"
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "fees f", info)


def revenue(c, kind):
    """Gross revenue: correct M38, old finance and old marketing definitions."""
    grains = {"correct": ["month", "quarter", "year", "total_quarter", "total_ytd"],
              "fin_old": ["month", "quarter", "fiscal_period", "fiscal_quarter", "fiscal_total", "total_ytd", "total_quarter"],
              "mkt_old": ["month", "quarter", "total_month", "total_quarter", "total_ytd"]}[kind]
    shape = c.shape(grains)
    Pi, Pf = Parts(), Parts()
    # fee part
    fee_owner(c, Pf)
    if kind == "correct":
        fee_filter(c, Pf, "net")
    elif kind == "fin_old":
        fee_filter(c, Pf, "fin_old")
    st, gt, info = flow_time(c, Pf, "f.fee_date", [shape])
    fv = fx(c, Pf, "f.amount", "f.currency_code", "f.fee_date", big=True)
    per_expr = st[0].rsplit(" AS ", 1)[0] if st else None
    if kind == "mkt_old":
        sel = ([*st] if st else []) + [f"{dollars(c, f'SUM({fv})')} AS revenue_cad"]
        return assemble(Pf, sel, "fees f", group=gt or None, order="1" if st else None, ordinal=c.style["ordinal"])
    # interest part
    if kind == "correct":
        Pi.join("JOIN loans l ON l.loan_id = a.loan_id")
        if c.e("E-11"):
            Pi.join("JOIN loan_balance_snapshots s ON s.loan_id = a.loan_id AND s.snapshot_date = a.accrual_month_end")
        loan_owner(c, Pi, "a")
        st2, gt2, _ = flow_time(c, Pi, "a.accrual_month_end", [shape])
        iv = fx(c, Pi, "a.amount", "l.currency_code", "a.accrual_month_end", big=True)
        ifrm = "interest_accruals a"
    else:
        Pi.join("JOIN loans l ON l.loan_id = p.loan_id")
        loan_owner(c, Pi, "p")
        st2, gt2, _ = flow_time(c, Pi, "p.paid_date", [shape])
        Pi.where.append("p.paid_date IS NOT NULL" if c.e("E-16") else "p.status = 'posted'")
        iv = fx(c, Pi, "p.interest_part", "l.currency_code", "p.paid_date", big=True)
        ifrm = "loan_payments p"
    ctes = []
    for P in (Pi, Pf):
        for x in P.ctes:
            if x not in ctes:
                ctes.append(x)
        P.ctes = []
    ind = lambda s: "  " + s.replace("\n", "\n  ")
    n = len(st)
    keys = [s.rsplit(" AS ", 1)[-1] if " AS " in s else s.split(".")[-1] for s in st]
    iq = assemble(Pi, st2 + ["SUM(" + iv + ") AS interest_cents"], ifrm, group=gt2 or None)
    fq = assemble(Pf, st + ["SUM(" + fv + ") AS fee_cents"], "fees f", group=gt or None)
    ctes += [f"interest AS (\n{ind(iq)}\n)", f"fee AS (\n{ind(fq)}\n)"]
    if n:
        on = " AND ".join(f"fe.{k} = i.{k}" for k in keys)
        kcols = ", ".join(f"COALESCE(i.{k}, fe.{k}) AS {k}" for k in keys)
        div = "" if c.e("E-45") else " / 100.0"
        body = (f"SELECT {kcols},\n       ROUND(COALESCE(i.interest_cents, 0){div}, 2) AS interest_cad,\n"
                f"       ROUND(COALESCE(fe.fee_cents, 0){div}, 2) AS fees_cad,\n"
                f"       ROUND((COALESCE(i.interest_cents, 0) + COALESCE(fe.fee_cents, 0)){div}, 2) AS gross_revenue_cad\n"
                f"FROM interest i\nFULL OUTER JOIN fee fe ON {on}\nORDER BY 1" + (", 2" if n > 1 else ""))
    else:
        div = "" if c.e("E-45") else " / 100.0"
        body = (f"SELECT ROUND(i.interest_cents{div}, 2) AS interest_cad,\n       ROUND(fe.fee_cents{div}, 2) AS fees_cad,\n"
                f"       ROUND((i.interest_cents + fe.fee_cents){div}, 2) AS gross_revenue_cad\nFROM interest i CROSS JOIN fee fe")
    return f"WITH {CTE_SEP.join(ctes)}\n{body}"


@template("RV-correct", "revenue_correct", ["none"], ["n/a"], ["E-11", "E-20", "E-13"],
          {"finance": 0.8, "risk": 0.15})
def t_rev_correct(c):
    return revenue(c, "correct")


@template("RV-fin-old", "revenue_finance_old", ["none"], ["n/a"], ["E-44", "E-13", "E-14", "E-29", "E-16", "E-45", "E-49"],
          {"finance": 12, "branch network": 0.3})
def t_rev_fin(c):
    return revenue(c, "fin_old")


@template("RV-mkt-old", "revenue_marketing_old", ["none"], ["n/a"], ["E-44", "E-13", "E-14", "E-45"], {"marketing": 6})
def t_rev_mkt(c):
    return revenue(c, "mkt_old")


# =================================================================== deposit flows

@template("DF-M44", "M44", ["none", "product", "currency", "region", "segment", "age_band", "acct_branch"],
          ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_period", "fiscal_quarter",
           "cross_floor", "year_all", "predata"],
          ["E-31", "E-13", "E-14", "E-56", "E-57", "E-58", "E-60", "E-29", "E-41", "E-42", "E-02"],
          {"marketing": 2, "branch network": 2, "operations": 1})
def t_m44(c):
    P = Parts()
    dim = c.dim()
    cid = acct_owner(c, P, "da", need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = acct_dim(c, P, dim.replace("acct_", ""), "da", cid, "da.opened_date")
    sel_t, grp_t, info = flow_time(c, P, "da.opened_date", c.tmpl["shapes"], floor="orig")
    cnt = "COUNT(*)" if (c.e("E-02") or not c.style["count_distinct"]) else "COUNT(DISTINCT da.account_id)"
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [f"{cnt} AS new_deposit_accounts"], "deposit_accounts da",
                  info, "new_deposit_accounts")


def dep_flow(c, metric):
    P = Parts()
    dim = c.dim()
    P.join("JOIN deposit_accounts da ON da.account_id = t.account_id")
    cid = acct_owner(c, P, "t", need_customer=dim in CUSTOMER_DIMS)
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = acct_dim(c, P, dim.replace("acct_", ""), "da", cid, "t.txn_date")
    sel_t, grp_t, info = flow_time(c, P, "t.txn_date", c.tmpl["shapes"])
    opt_filter(c, P, "acct", "da")
    if not c.e("E-21"):
        P.where.append("t.status = 'posted'")
    if metric == "M45":
        P.where.append("t.direction = 'credit'")
        if c.e("E-22"):
            P.where.append("t.description <> 'Interest'")
    elif metric == "M46":
        P.where.append("t.direction = 'debit'")
    if c.e("E-51") and info["shape"].startswith("total") and metric != "M47":
        rate = (f"(SELECT r.cad_per_unit FROM fx_rates r WHERE r.currency_code = 'USD' AND r.rate_date <= {D(info['end'])} "
                f"ORDER BY r.rate_date DESC LIMIT 1)")
        alias = "inflows_cad" if metric == "M45" else "outflows_cad"
        measure = (f"ROUND(SUM(t.amount) FILTER (WHERE da.currency_code = 'CAD') / 100.0\n"
                   f"       + COALESCE(SUM(t.amount) FILTER (WHERE da.currency_code = 'USD'), 0) / 100.0 * {rate}, 2) AS {alias}")
        return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "deposit_transactions t", info)
    v = fx(c, P, "t.amount", "da.currency_code", "t.txn_date", big=True)
    if metric == "M45":
        measure = f"{dollars(c, f'SUM({v})')} AS inflows_cad"
    elif metric == "M46":
        measure = f"{dollars(c, f'SUM({v})')} AS outflows_cad"
    else:
        if c.e("E-22"):
            P.where.append("NOT (t.direction = 'credit' AND t.description = 'Interest')")
        signed = f"SUM(CASE WHEN t.direction = 'credit' THEN {v} ELSE -({v}) END)"
        measure = f"{dollars(c, signed)} AS net_flow_cad"
    alias = measure.rsplit(" AS ", 1)[1]
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [measure], "deposit_transactions t", info, alias)


DF_DIMS = ["none", "product", "currency", "region", "segment", "acct_branch"]
DF_SHAPES = ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_period", "fiscal_total", "day"]
DF_ERRS = ["E-02", "E-13", "E-14", "E-21", "E-56", "E-57", "E-58", "E-29", "E-44", "E-45", "E-47", "E-48", "E-49", "E-50", "E-51"]


@template("DF-M45", "M45", DF_DIMS, DF_SHAPES, DF_ERRS + ["E-22"], {"finance": 1, "branch network": 0.5})
def t_m45(c):
    return dep_flow(c, "M45")


@template("DF-M46", "M46", DF_DIMS, DF_SHAPES, DF_ERRS, {"finance": 1, "operations": 0.5})
def t_m46(c):
    return dep_flow(c, "M46")


@template("DF-M47", "M47", DF_DIMS, DF_SHAPES, [e for e in DF_ERRS if e != "E-51"] + ["E-22"], {"finance": 1, "branch network": 0.5})
def t_m47(c):
    return dep_flow(c, "M47")


# =================================================================== customers

def active_cte(c, dates_sql, with_date=False):
    role_l = " AND lb.role = 'primary'" if c.e("E-55") else ""
    role_d = " AND ah.role = 'primary'" if c.e("E-55") else ""
    lfilt = "l.status = 'active'" if c.e("E-25") else "s.balance > 0"
    ljoin = "\n  JOIN loans l ON l.loan_id = s.loan_id" if c.e("E-25") else ""
    dfilt = "" if c.e("E-26") else " AND b.status = 'open' AND b.balance > 0"
    sd = "s.snapshot_date, " if with_date else ""
    bd = "b.snapshot_date, " if with_date else ""
    return (f"active AS (\n  SELECT {sd}lb.customer_id\n  FROM loan_balance_snapshots s{ljoin}\n"
            f"  JOIN loan_borrowers lb ON lb.loan_id = s.loan_id{role_l}\n"
            f"  WHERE s.snapshot_date {dates_sql} AND {lfilt}\n"
            f"  UNION\n  SELECT {bd}ah.customer_id\n  FROM deposit_balance_snapshots b\n"
            f"  JOIN account_holders ah ON ah.account_id = b.account_id{role_d}\n"
            f"  WHERE b.snapshot_date {dates_sql}{dfilt}\n)")


@template("CU-M49", "M49", ["none", "region", "segment", "age_band"], ["single", "monthly", "quarter_sum", "avg_me"],
          ["E-55", "E-25", "E-26", "E-13", "E-27", "E-28", "E-56", "E-57", "E-58", "E-59", "E-60", "E-05", "E-39"],
          {"marketing": 2, "branch network": 1, "operations": 0.5})
def t_m49(c):
    from periods import snap_single, snap_range
    dim = c.dim()
    shape = c.shape(c.tmpl["shapes"])
    P = Parts()
    if shape == "single":
        d = snap_single(c)
        P.cte(active_cte(c, f"= {D(d)}"))
        dd = D(d)
        sel_t, grp_t = [], []
    else:
        if shape == "monthly":
            a, b = snap_range(c)
        else:
            a, b = last_quarter(c.today)
        P.cte(active_cte(c, f"BETWEEN {D(a)} AND {D(b)}", with_date=True))
        dd = "x.snapshot_date"
        if shape == "quarter_sum":
            sel_t, grp_t = ["date_trunc('quarter', x.snapshot_date)::date AS quarter"], ["date_trunc('quarter', x.snapshot_date)"]
        else:
            sel_t, grp_t = ["x.snapshot_date"], ["x.snapshot_date"]
    P.join("JOIN customers c ON c.customer_id = x.customer_id")
    if not c.e("E-13"):
        P.where.append(f"c.email NOT LIKE {TEST}")
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "x.customer_id", dd)
    meas = "COUNT(DISTINCT x.customer_id) AS active_customers" if shape != "quarter_sum" else "COUNT(*) AS active_customers"
    if shape == "avg_me":
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [meas], "active x", avg_wrap=True)
        return wrap_avg(inner, [dim_alias] if dim_alias else [], "active_customers")
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [meas], "active x")


@template("CU-M50", "M50", ["none", "region", "segment", "age_band"],
          ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_period", "fiscal_quarter", "cross_floor", "year_all"],
          ["E-31", "E-13", "E-56", "E-57", "E-58", "E-60", "E-29", "E-41"], {"marketing": 3, "branch network": 0.5})
def t_m50(c):
    P = Parts()
    dim = c.dim()
    if not c.e("E-13"):
        P.where.append(f"c.email NOT LIKE {TEST}")
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "c.customer_id", "c.created_at")
    sel_t, grp_t, info = flow_time(c, P, "c.created_at", c.tmpl["shapes"], floor="orig")
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, ["COUNT(*) AS new_customers"], "customers c", info)


def holdings_cte(c, d):
    lfilt = "l.status = 'active'" if c.e("E-25") else "s.balance > 0"
    dfilt = "" if c.e("E-26") else " AND b.status = 'open' AND b.balance > 0"
    role_l = " AND lb.role = 'primary'" if c.e("E-55") else ""
    role_d = " AND ah.role = 'primary'" if c.e("E-55") else ""
    return (f"holdings AS (\n  SELECT lb.customer_id, l.product_code\n  FROM loan_balance_snapshots s\n"
            f"  JOIN loans l ON l.loan_id = s.loan_id\n  JOIN loan_borrowers lb ON lb.loan_id = s.loan_id{role_l}\n"
            f"  WHERE s.snapshot_date = {D(d)} AND {lfilt}\n  UNION\n"
            f"  SELECT ah.customer_id, da.product_code\n  FROM deposit_balance_snapshots b\n"
            f"  JOIN deposit_accounts da ON da.account_id = b.account_id\n"
            f"  JOIN account_holders ah ON ah.account_id = b.account_id{role_d}\n"
            f"  WHERE b.snapshot_date = {D(d)}{dfilt}\n)")


@template("CU-M51", "M51", ["none", "region", "segment", "age_band"], ["single"],
          ["E-55", "E-25", "E-26", "E-13", "E-56", "E-57", "E-58", "E-60"], {"marketing": 2, "branch network": 0.5})
def t_m51(c):
    from periods import snap_single
    d = snap_single(c)
    dim = c.dim()
    P = Parts()
    P.cte(holdings_cte(c, d))
    P.cte("per_cust AS (\n  SELECT customer_id, COUNT(DISTINCT product_code) AS n_products FROM holdings GROUP BY customer_id\n)")
    P.join("JOIN customers c ON c.customer_id = pc.customer_id")
    if not c.e("E-13"):
        P.where.append(f"c.email NOT LIKE {TEST}")
    P.where.append("pc.n_products >= 2")
    dim_expr = dim_alias = None
    if dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "pc.customer_id", D(d))
    return finish(c, P, [], [], dim_expr, dim_alias, ["COUNT(*) AS multi_product_customers"], "per_cust pc")


@template("CU-M52", "M52", ["none", "region", "segment", "age_band"], ["single"],
          ["E-55", "E-25", "E-26", "E-13", "E-56", "E-57", "E-58", "E-60", "E-61"], {"marketing": 2})
def t_m52(c):
    from periods import snap_single
    d = snap_single(c)
    dim = c.dim()
    P = Parts()
    P.cte(holdings_cte(c, d))
    P.cte("per_cust AS (\n  SELECT customer_id, COUNT(DISTINCT product_code) AS n_products FROM holdings GROUP BY customer_id\n)")
    P.join("JOIN customers c ON c.customer_id = pc.customer_id")
    if not c.e("E-13"):
        P.where.append(f"c.email NOT LIKE {TEST}")
    dim_expr = dim_alias = None
    if dim != "none" or c.e("E-61"):
        dim_expr, dim_alias = cust_dim(c, P, dim if dim != "none" else "region", "pc.customer_id", D(d))
    meas = "ROUND(SUM(pc.n_products)::numeric / COUNT(*), 3) AS products_per_customer"
    if c.e("E-61"):
        inner = finish(c, P, [], [], dim_expr, dim_alias, [meas], "per_cust pc", avg_wrap=True)
        return wrap_avg(inner, [], "products_per_customer")
    return finish(c, P, [], [], dim_expr, dim_alias, [meas], "per_cust pc")


@template("CU-M53", "M53", ["none"], ["single", "monthly"], ["E-06", "E-38", "E-39", "E-55", "E-13", "E-25"],
          {"risk": 1, "marketing": 1})
def t_m53(c):
    P = Parts()
    sel_t, grp_t, info = snap_time(c, P, "s.snapshot_date", c.tmpl["shapes"])
    role = " AND lb.role = 'primary'" if c.e("E-55") else ""
    P.joins.insert(0, f"JOIN loan_borrowers lb ON lb.loan_id = s.loan_id{role}")
    P.join("JOIN customers c ON c.customer_id = lb.customer_id")
    if c.e("E-06"):
        P.join("JOIN household_members hm ON hm.customer_id = lb.customer_id")
    else:
        P.join(f"JOIN household_members hm ON hm.customer_id = lb.customer_id AND {valid_on(c, 'hm', 's.snapshot_date')}")
    if c.e("E-25"):
        P.join("JOIN loans l ON l.loan_id = s.loan_id")
        P.where.append("l.status = 'active'")
    else:
        P.where.append("s.balance > 0")
    if not c.e("E-13"):
        P.where.append(f"c.email NOT LIKE {TEST}")
    return finish(c, P, sel_t, grp_t, None, None, ["COUNT(DISTINCT hm.household_id) AS households_with_active_loan"],
                  "loan_balance_snapshots s", info)


# =================================================================== service

@template("SV-M54", "M54", ["none", "reason", "call_branch", "region", "segment", "age_band"],
          ["total_month", "total_quarter", "total_ytd", "month", "quarter", "day", "fiscal_period", "fiscal_quarter",
           "year_all", "predata"],
          ["E-40", "E-63", "E-13", "E-56", "E-57", "E-58", "E-59", "E-60", "E-29", "E-41", "E-42"],
          {"operations": 3, "branch network": 2})
def t_m54(c):
    P = Parts()
    dim = c.dim()
    cust_direct(c, P, "sc.customer_id")
    if c.e("E-40"):
        dcol = "CAST((sc.call_ts AT TIME ZONE 'UTC') AT TIME ZONE 'America/Toronto' AS date)"
    else:
        dcol = "CAST(sc.call_ts AS date)" if c.style["cast"] else "sc.call_ts::date"
    dim_expr = dim_alias = None
    if dim == "reason":
        dim_expr, dim_alias = "sc.reason_code", "reason_code"
    elif dim == "call_branch":
        if c.e("E-63"):
            P.join("JOIN account_holders ah ON ah.customer_id = sc.customer_id")
            P.join("JOIN deposit_accounts da ON da.account_id = ah.account_id")
            P.join("JOIN branches br ON br.branch_id = da.branch_id")
        else:
            P.join("JOIN branches br ON br.branch_id = sc.handled_by_branch_id")
        dim_expr, dim_alias = "br.branch_name", "branch"
    elif dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "sc.customer_id", dcol)
    sel_t, grp_t, info = flow_time(c, P, dcol, c.tmpl["shapes"])
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, ["COUNT(*) AS support_calls"], "support_calls sc", info,
                  "support_calls")


@template("SV-M55", "M55", ["none"], ["n/a"], ["E-40", "E-13", "E-55", "E-26"], {"operations": 2})
def t_m55(c):
    from lib_sql import last_me, add_months
    end = min(last_me(c.today), DATA_END)
    a = max(add_months(end.replace(day=1), -c.pick("m55n", [5, 11])), dt.date(2023, 11, 1))
    if c.e("E-40"):
        dcol = "CAST((sc.call_ts AT TIME ZONE 'UTC') AT TIME ZONE 'America/Toronto' AS date)"
    else:
        dcol = "CAST(sc.call_ts AS date)"
    tf = "" if c.e("E-13") else f"\n  WHERE c.email NOT LIKE {TEST}"
    tf2 = "" if c.e("E-13") else f" AND c.email NOT LIKE {TEST}"
    act = active_cte(c, f"BETWEEN {D(a)} AND {D(end)}", with_date=True)
    return (f"WITH calls AS (\n  SELECT date_trunc('month', {dcol})::date AS month, COUNT(*) AS n_calls\n"
            f"  FROM support_calls sc\n  JOIN customers c ON c.customer_id = sc.customer_id\n"
            f"  WHERE {dcol} BETWEEN {D(a)} AND {D(end)}{tf2}\n  GROUP BY 1\n),\n{act},\n"
            f"act AS (\n  SELECT date_trunc('month', x.snapshot_date)::date AS month, COUNT(DISTINCT x.customer_id) AS n_active\n"
            f"  FROM active x\n  JOIN customers c ON c.customer_id = x.customer_id{tf}\n  GROUP BY 1\n)\n"
            f"SELECT k.month, k.n_calls, a.n_active, ROUND(1000.0 * k.n_calls / a.n_active, 2) AS calls_per_1000_active\n"
            f"FROM calls k\nJOIN act a ON a.month = k.month\nORDER BY 1")


CMP_DIMS = ["none", "category", "region", "segment", "age_band"]


@template("SV-M56", "M56", CMP_DIMS,
          ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_period", "fiscal_quarter", "year_all"],
          ["E-13", "E-56", "E-57", "E-58", "E-59", "E-60", "E-29", "E-41"], {"operations": 3, "branch network": 0.5})
def t_m56(c):
    P = Parts()
    dim = c.dim()
    cust_direct(c, P, "cp.customer_id")
    dim_expr = dim_alias = None
    if dim == "category":
        dim_expr, dim_alias = "cp.category", "category"
    elif dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "cp.customer_id", "cp.opened_date")
    sel_t, grp_t, info = flow_time(c, P, "cp.opened_date", c.tmpl["shapes"])
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, ["COUNT(*) AS complaints_opened"], "complaints cp", info)


@template("SV-M57", "M57", CMP_DIMS, ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_quarter"],
          ["E-13", "E-56", "E-57", "E-58", "E-60", "E-61", "E-29"], {"operations": 3})
def t_m57(c):
    P = Parts()
    dim = c.dim()
    cust_direct(c, P, "cp.customer_id")
    dim_expr = dim_alias = None
    if dim == "category" or (c.e("E-61") and dim == "none"):
        dim_expr, dim_alias = "cp.category", "category"
    elif dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "cp.customer_id", "cp.resolved_date")
    sel_t, grp_t, info = flow_time(c, P, "cp.resolved_date", c.tmpl["shapes"])
    meas = "ROUND(100.0 * COUNT(*) FILTER (WHERE cp.resolved_date - cp.opened_date <= 15) / COUNT(*), 2) AS resolved_within_15d_pct"
    if c.e("E-61"):
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [meas], "complaints cp", avg_wrap=True)
        return wrap_avg(inner, [], "resolved_within_15d_pct")
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [meas], "complaints cp", info)


CAMP_DIMS = ["none", "campaign", "campaign_channel", "region", "segment", "age_band"]
CAMP_SHAPES = ["total_month", "total_quarter", "total_ytd", "month", "quarter", "fiscal_quarter"]


def campaign(c, metric):
    P = Parts()
    dim = c.dim()
    if c.e("E-61") and dim == "none":
        dim = "campaign"
    cust_direct(c, P, "cc.customer_id")
    if dim in ("campaign", "campaign_channel") or c.style.get("camp_join"):
        P.join("JOIN campaigns cp ON cp.campaign_id = cc.campaign_id")
    dim_expr = dim_alias = None
    if dim == "campaign":
        dim_expr, dim_alias = "cp.campaign_name", "campaign_name"
    elif dim == "campaign_channel":
        dim_expr, dim_alias = "cp.channel", "campaign_channel"
    elif dim != "none":
        dim_expr, dim_alias = cust_dim(c, P, dim, "cc.customer_id", "cc.contact_date")
    sel_t, grp_t, info = flow_time(c, P, "cc.contact_date", c.tmpl["shapes"])
    if c.e("E-24"):
        test = "EXISTS (SELECT 1 FROM marketing_consents mc WHERE mc.customer_id = cc.customer_id)"
    else:
        test = (f"EXISTS (SELECT 1 FROM marketing_consents mc\n"
                f"              WHERE mc.customer_id = cc.customer_id AND mc.consent_given\n"
                f"                AND {valid_on(c, 'mc', 'cc.contact_date')})")
    if not c.e("E-23"):
        P.where.append(("NOT " if metric == "M60" else "") + test)
    if metric == "M58":
        meas = "COUNT(*) AS campaign_contacts"
    elif metric == "M59":
        meas = "ROUND(100.0 * COUNT(*) FILTER (WHERE cc.responded) / COUNT(*), 2) AS response_rate_pct"
    else:
        meas = "COUNT(*) AS consent_breaches"
    if c.e("E-61"):
        inner = finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [meas], "campaign_contacts cc", avg_wrap=True)
        return wrap_avg(inner, [], "response_rate_pct")
    return finish(c, P, sel_t, grp_t, dim_expr, dim_alias, [meas], "campaign_contacts cc", info)


CAMP_ERRS = ["E-23", "E-24", "E-38", "E-39", "E-13", "E-56", "E-57", "E-58", "E-60", "E-29"]


@template("MK-M58", "M58", CAMP_DIMS, CAMP_SHAPES, CAMP_ERRS, {"marketing": 3})
def t_m58(c):
    return campaign(c, "M58")


@template("MK-M59", "M59", CAMP_DIMS, CAMP_SHAPES, CAMP_ERRS + ["E-61"], {"marketing": 3})
def t_m59(c):
    return campaign(c, "M59")


@template("MK-M60", "M60", CAMP_DIMS, CAMP_SHAPES, ["E-24", "E-38", "E-39", "E-13", "E-56", "E-57"], {"marketing": 1, "risk": 0.3})
def t_m60(c):
    return campaign(c, "M60")
