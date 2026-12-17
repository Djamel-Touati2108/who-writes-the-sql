"""Metric families: turn (metric ids, period/dates, dims, filters) into gold SQL."""
from lib import B, P, grain_expr, GRAIN_NAME, sql_list, DATA_START

WHO = {
    "loan": "SELECT 'loan'::text AS otype, loan_id AS oid, customer_id, role FROM loan_borrowers",
    "acct": "SELECT 'acct'::text AS otype, account_id AS oid, customer_id, role FROM account_holders",
    "cust": "SELECT 'cust'::text AS otype, customer_id AS oid, customer_id, 'primary'::text AS role FROM customers",
}
GRAINS = ("day", "month", "quarter", "year", "fy", "fq", "fp")


class Part:
    def __init__(self, frm, otype, oid, pc, rd, measures, where=(), ctes=(), prod=None, ccy=None,
                 loan=None, branch=None, officer=None, channel=None, extra=None):
        self.frm, self.otype, self.oid, self.pc, self.rd = frm, otype, oid, pc, rd
        self.measures = measures
        self.where = list(where)
        self.ctes = set(ctes)
        self.prod, self.ccy, self.loan, self.branch = prod, ccy, loan, branch
        self.officer, self.channel, self.extra = officer, channel, extra or {}


def dim_expr(b, d, part, joins, ctes, t):
    if d in GRAINS:
        return grain_expr(d, part.rd, b)
    if d == "snapshot_date":
        return part.rd
    if d == "product":
        return part.prod
    if d == "product_family":
        joins.append(f"JOIN products pf{t} ON pf{t}.product_code = {part.prod}")
        return f"pf{t}.product_family"
    if d == "currency":
        return part.ccy
    if d == "region":
        ctes.add("reg")
        joins.append(f"JOIN reg rg{t} ON rg{t}.customer_id = {part.pc}")
        return f"rg{t}.region"
    if d == "segment":
        joins.append(b.seg_join(f"sg{t}", part.pc, part.rd))
        return f"sg{t}.segment"
    if d == "age_band":
        ctes.add("rc")
        joins.append(f"JOIN rc cx{t} ON cx{t}.customer_id = {part.pc}")
        return b.age_band(f"cx{t}.birth_date", part.rd)
    if d == "branch_id":
        if part.loan is not None:
            ctes.add("lbr")
            joins.append(f"JOIN lbr br{t} ON br{t}.loan_id = {part.loan}")
            return f"br{t}.branch_id"
        return part.branch
    if d == "officer_id":
        return part.officer
    if d == "channel":
        return part.channel
    if d in part.extra:
        return part.extra[d]
    raise KeyError(d)


def outname(d):
    return {"product": "product_code", "currency": "currency_code"}.get(d, GRAIN_NAME.get(d, d))


def assemble(b, parts, dims, aggs, cb_filter=None, pre_ctes=(), extra_ctes=(), order=True):
    ctes = set()
    selects = []
    mnames = []
    for p in parts:
        for m in p.measures:
            if m not in mnames:
                mnames.append(m)
    filters_by_part = getattr(parts, "filters", None)
    for i, p in enumerate(parts):
        joins, t = [], str(i)
        ctes |= p.ctes
        cols = [f"{p.otype!r}::text AS otype".replace('"', "'"), f"{p.oid} AS oid"]
        for d in dims:
            cols.append(f"{dim_expr(b, d, p, joins, ctes, t)} AS {outname(d)}")
        where = list(p.where)
        for fd, fv in getattr(p, "filters", {}).items():
            e = dim_expr(b, fd, p, joins, ctes, t + "f")
            where.append(f"{e} IN ({sql_list(fv if isinstance(fv, (list, tuple)) else [fv])})")
        for m in mnames:
            cols.append(f"{p.measures.get(m, 'NULL')} AS {m}")
        sel = "SELECT " + ", ".join(cols) + "\n  FROM " + p.frm + ("\n  " + "\n  ".join(joins) if joins else "")
        if where:
            sel += "\n  WHERE " + "\n    AND ".join(where)
        selects.append(sel)
    otypes = sorted({p.otype for p in parts})
    who = "\n    UNION ALL ".join(WHO[o] for o in otypes)
    dn = [outname(d) for d in dims]
    gb = ("\n  GROUP BY " + ", ".join(dn)) if dn else ""
    cbf = f" FILTER (WHERE {cb_filter})" if cb_filter else ""
    with_list = b.ctes(sorted(ctes, key=lambda n: ["tc", "fxd", "rl", "ra", "rc", "lprim", "aprim", "reg", "lbr"].index(n)))
    with_list += list(extra_ctes)
    with_list.append("rec AS (\n  " + "\n  UNION ALL\n  ".join(selects) + "\n)")
    with_list.append("agg AS (\n  SELECT " + ", ".join(dn + aggs) + "\n  FROM rec" + gb + "\n)")
    with_list.append(f"cb AS (\n  SELECT " + ", ".join(dn + [f"count(DISTINCT x.customer_id){cbf} AS customers_behind"])
                     + f"\n  FROM rec JOIN ({who}) x USING (otype, oid)" + gb + "\n)")
    join = f"LEFT JOIN cb USING ({', '.join(dn)})" if dn else "LEFT JOIN cb ON TRUE"
    sql = "WITH " + ",\n".join(list(pre_ctes) + with_list) + \
        f"\nSELECT agg.*, COALESCE(cb.customers_behind, 0) AS customers_behind\nFROM agg {join}"
    if dn and order:
        sql += "\nORDER BY " + ", ".join(dn)
    return sql, dn


def money(expr):
    return f"ROUND({expr}, 2)"


def pct(num, den):
    return f"ROUND(100.0 * ({num}) / NULLIF({den}, 0), 4)"


# ------------------------------------------------------------------ families
def loan_snap(b, ms, dates, dims, filters, per_customer=False):
    ds = sql_list(dates)
    frm = ("loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id JOIN lprim p ON p.loan_id = l.loan_id "
           "JOIN fxd fx ON fx.d = s.snapshot_date")
    where = [f"s.snapshot_date IN ({ds})"]
    if per_customer:  # customer counts (M03): one row per (loan, borrower), classified by that borrower
        frm += " JOIN loan_borrowers x ON x.loan_id = l.loan_id"
        if b.has("R11"):
            where.append("x.role = 'primary'")
        pc, otype, oid = "x.customer_id", "cust", "x.customer_id"
    else:
        pc, otype, oid = "p.customer_id", "loan", "l.loan_id"
    meas = {"bal": b.conv("s.balance", "l.currency_code"), "dpd": "s.days_past_due",
            "modded": "EXISTS (SELECT 1 FROM loan_modifications mo WHERE mo.loan_id = l.loan_id AND mo.mod_date <= s.snapshot_date)",
            "secured": "EXISTS (SELECT 1 FROM loan_collateral co WHERE co.loan_id = l.loan_id)"}
    extra = {"collateral_type": "COALESCE(ct.collateral_type, 'none')"}
    if "collateral_type" in dims or "collateral_type" in filters:
        frm += " LEFT JOIN (SELECT DISTINCT loan_id, collateral_type FROM loan_collateral) ct ON ct.loan_id = l.loan_id"
    part = Part(frm, otype, oid, pc, "s.snapshot_date", meas, where, {"fxd", "rl", "lprim"},
                prod="l.product_code", ccy="l.currency_code", loan="l.loan_id", officer="l.officer_id", extra=extra)
    part.filters = filters
    A = {
        "M01": money("SUM(bal)") + " AS outstanding_balance_cad",
        "M02": "COUNT(*) AS active_loans",
        "M03": "COUNT(DISTINCT oid) AS active_borrowers",
        "M04": money("SUM(bal) / NULLIF(COUNT(*), 0)") + " AS avg_balance_per_loan_cad",
        "M05": pct("COUNT(*) FILTER (WHERE dpd >= 30)", "COUNT(*)") + " AS dq30_rate_pct",
        "M06": pct("COUNT(*) FILTER (WHERE dpd >= 90)", "COUNT(*)") + " AS dq90_rate_pct",
        "M07": money("COALESCE(SUM(bal) FILTER (WHERE dpd >= 30), 0)") + " AS dq30_balance_cad",
        "M08": money("COALESCE(SUM(bal) FILTER (WHERE dpd >= 90), 0)") + " AS dq90_balance_cad",
        "M09": pct("COALESCE(SUM(bal) FILTER (WHERE dpd >= 90), 0)", "SUM(bal)") + " AS dq90_balance_share_pct",
        "M10": "COUNT(*) FILTER (WHERE modded) AS modified_active_loans",
        "M11": pct("COALESCE(SUM(bal) FILTER (WHERE secured), 0)", "SUM(bal)") + " AS secured_balance_share_pct",
    }
    if len(dates) > 1 and "snapshot_date" not in dims and not NOGROUP["on"]:
        dims = ["snapshot_date"] + list(dims)
    cbf = None
    if b.has("R25"):
        num = {"M07": "dpd >= 30", "M08": "dpd >= 90", "M09": "dpd >= 90", "M10": "modded", "M11": "secured"}
        conds = [num[m] for m in ms if m in num]
        if conds:
            cbf = " OR ".join(conds)
    return assemble(b, [part], dims, [A[m] for m in ms], cb_filter=cbf)


def dep_snap(b, ms, dates, dims, filters, per_customer=False):
    ds = sql_list(dates)
    frm = ("deposit_balance_snapshots s JOIN ra a ON a.account_id = s.account_id JOIN aprim p ON p.account_id = a.account_id "
           "JOIN fxd fx ON fx.d = s.snapshot_date")
    where = [f"s.snapshot_date IN ({ds})"]
    if any(m in ms for m in ("M41", "M42", "M43")):
        where.append("s.status = 'open' AND s.balance > 0")
    if per_customer:
        frm += " JOIN account_holders x ON x.account_id = a.account_id"
        if b.has("R11"):
            where.append("x.role = 'primary'")
        pc, otype, oid = "x.customer_id", "cust", "x.customer_id"
    else:
        pc, otype, oid = "p.customer_id", "acct", "a.account_id"
    meas = {"bal": b.conv("s.balance", "a.currency_code")}
    part = Part(frm, otype, oid, pc, "s.snapshot_date", meas, where, {"fxd", "ra", "aprim"},
                prod="a.product_code", ccy="a.currency_code", branch="a.branch_id")
    part.filters = filters
    A = {"M40": money("SUM(bal)") + " AS deposit_balance_cad",
         "M41": "COUNT(*) AS active_deposit_accounts",
         "M42": "COUNT(DISTINCT oid) AS depositors",
         "M43": money("SUM(bal) / NULLIF(COUNT(*), 0)") + " AS avg_deposit_balance_cad"}
    if len(dates) > 1 and "snapshot_date" not in dims and not NOGROUP["on"]:
        dims = ["snapshot_date"] + list(dims)
    return assemble(b, [part], dims, [A[m] for m in ms])


def with_grain(period, dims):
    if period.grain and period.grain not in dims:
        return [period.grain] + list(dims)
    return list(dims)


def orig(b, ms, period, dims, filters):
    frm = ("rl l JOIN lprim p ON p.loan_id = l.loan_id JOIN fxd fx ON fx.d = l.orig_date "
           "LEFT JOIN loan_applications ap ON ap.application_id = l.application_id")
    where = [period.filt("l.orig_date", b)]
    if not b.has("R4"):
        where.append("l.orig_date >= DATE '2023-11-01'")
    prin = b.conv("l.principal", "l.currency_code")
    meas = {"prin": prin, "rate_bps": "l.annual_rate_bps", "term": "l.term_months", "is_usd": "(l.currency_code = 'USD')"}
    part = Part(frm, "loan", "l.loan_id", "p.customer_id", "l.orig_date", meas, where, {"fxd", "rl", "lprim"},
                prod="l.product_code", ccy="l.currency_code", loan="l.loan_id", officer="l.officer_id", channel="ap.channel")
    part.filters = filters
    A = {"M12": "COUNT(*) AS new_loans",
         "M13": money("SUM(prin)") + " AS new_loan_volume_cad",
         "M14": money("SUM(prin) / NULLIF(COUNT(*), 0)") + " AS avg_new_loan_size_cad",
         "M15": "ROUND(SUM(prin * rate_bps) / NULLIF(SUM(prin), 0) / 100.0, 4) AS weighted_avg_rate_pct",
         "M16": "ROUND(SUM(prin * term) / NULLIF(SUM(prin), 0), 4) AS weighted_avg_term_months",
         "M18": pct("COALESCE(SUM(prin) FILTER (WHERE is_usd), 0)", "SUM(prin)") + " AS usd_share_of_new_volume_pct"}
    cbf = "is_usd" if (b.has("R25") and "M18" in ms) else None
    return assemble(b, [part], with_grain(period, dims), [A[m] for m in ms], cb_filter=cbf)


def new_borrowers(b, ms, period, dims, filters):
    role = " WHERE x.role = 'primary'" if b.has("R11") else ""
    pre = []
    extra = [f"fl AS (SELECT x.customer_id, min(l.orig_date) AS first_date FROM rl l JOIN loan_borrowers x ON x.loan_id = l.loan_id{role} GROUP BY x.customer_id)"]
    frm = ("fl JOIN loan_borrowers x ON x.customer_id = fl.customer_id JOIN rl l ON l.loan_id = x.loan_id AND l.orig_date = fl.first_date "
           "LEFT JOIN loan_applications ap ON ap.application_id = l.application_id")
    where = [period.filt("fl.first_date", b)]
    if not b.has("R4"):
        where.append("fl.first_date >= DATE '2023-11-01'")
    part = Part(frm, "cust", "fl.customer_id", "fl.customer_id", "fl.first_date", {}, where, {"rl"},
                prod="l.product_code", ccy="l.currency_code", loan="l.loan_id", officer="l.officer_id", channel="ap.channel")
    part.filters = filters
    return assemble(b, [part], with_grain(period, dims), ["COUNT(DISTINCT oid) AS new_borrowers"], extra_ctes=extra)


def apps(b, ms, period, dims, filters):
    m = ms[0]
    frm = "loan_applications ap JOIN rc c ON c.customer_id = ap.customer_id"
    if m == "M19":
        rd = "ap.received_date"
        where = []
    elif m == "M24":
        rd = "ap.decision_date"
        where = ["ap.decision = 'withdrawn'"]
    elif m == "M26":
        rd = "ap.decision_date"
        where = ["ap.decision = 'approved'"]
    else:
        rd = "ap.decision_date"
        where = ["ap.decision IN ('approved', 'declined')"]
    where.append(period.filt(rd, b))
    meas = {"approved": "(ap.decision = 'approved')", "declined": "(ap.decision = 'declined')",
            "days": f"({rd} - ap.received_date)",
            "judged": "(ap.decision_date <= DATE '2026-08-01')",
            "pulled": "EXISTS (SELECT 1 FROM loans lx WHERE lx.application_id = ap.application_id AND lx.orig_date <= DATE '2026-09-30')"}
    part = Part(frm, "cust", "ap.customer_id", "ap.customer_id", rd, meas, where, {"rc"},
                prod="ap.product_code", ccy="ap.currency_code", channel="ap.channel")
    part.filters = filters
    med = ("percentile_disc(0.5) WITHIN GROUP (ORDER BY days)" if b.has("R23")
           else "percentile_cont(0.5) WITHIN GROUP (ORDER BY days)")
    A = {"M19": "COUNT(*) AS applications_received",
         "M20": "COUNT(*) AS applications_decided",
         "M21": "COUNT(*) FILTER (WHERE approved) AS approvals",
         "M22": pct("COUNT(*) FILTER (WHERE approved)", "COUNT(*)") + " AS approval_rate_pct",
         "M23": pct("COUNT(*) FILTER (WHERE declined)", "COUNT(*)") + " AS decline_rate_pct",
         "M24": "COUNT(*) AS withdrawals",
         "M25": f"ROUND(({med})::numeric, 4) AS median_days_to_decision",
         "M26": pct("COUNT(*) FILTER (WHERE judged AND pulled)", "COUNT(*) FILTER (WHERE judged)") + " AS pull_through_rate_pct, "
                "CASE WHEN COUNT(*) FILTER (WHERE judged) = 0 THEN 'not yet judged' END AS status"}
    cbf = "judged" if m == "M26" else None
    return assemble(b, [part], with_grain(period, dims), [A[x] for x in ms], cb_filter=cbf)


def payments(b, ms, period, dims, filters):
    frm = ("loan_payments lp JOIN rl l ON l.loan_id = lp.loan_id JOIN lprim p ON p.loan_id = l.loan_id "
           "JOIN fxd fx ON fx.d = lp.paid_date")
    where = ["lp.status = 'posted'", period.filt("lp.paid_date", b)]
    meas = {"amt": b.conv("lp.amount", "l.currency_code"), "intr": b.conv("lp.interest_part", "l.currency_code")}
    part = Part(frm, "loan", "l.loan_id", "p.customer_id", "lp.paid_date", meas, where, {"fxd", "rl", "lprim"},
                prod="l.product_code", ccy="l.currency_code", loan="l.loan_id", officer="l.officer_id")
    part.filters = filters
    A = {"M27": money("SUM(amt)") + " AS collections_cad", "M28": money("SUM(intr)") + " AS interest_collected_cad"}
    return assemble(b, [part], with_grain(period, dims), [A[m] for m in ms])


def installments(b, ms, period, dims, filters):
    extra = ["inst AS (SELECT lp.loan_id, lp.installment_no, min(lp.due_date) AS due_date, "
             "bool_or(lp.status = 'posted' AND lp.paid_date <= lp.due_date + 5) AS on_time, "
             "bool_or(lp.status = 'posted' AND lp.paid_date <= lp.due_date + 30) AS paid_30 "
             "FROM loan_payments lp GROUP BY lp.loan_id, lp.installment_no)"]
    frm = "inst i JOIN rl l ON l.loan_id = i.loan_id JOIN lprim p ON p.loan_id = l.loan_id"
    where = [period.filt("i.due_date", b)]
    judged = "TRUE" if b.has("R14") else "(i.due_date <= DATE '2026-08-31')"
    meas = {"judged": judged, "on_time": "i.on_time", "paid_30": "i.paid_30"}
    part = Part(frm, "loan", "l.loan_id", "p.customer_id", "i.due_date", meas, where, {"rl", "lprim"},
                prod="l.product_code", ccy="l.currency_code", loan="l.loan_id", officer="l.officer_id")
    part.filters = filters
    nyj = "CASE WHEN COUNT(*) FILTER (WHERE judged) = 0 THEN 'not yet judged' END AS status"
    A = {"M29": "COUNT(*) AS installments_due",
         "M30": pct("COUNT(*) FILTER (WHERE judged AND on_time)", "COUNT(*) FILTER (WHERE judged)") + " AS on_time_rate_pct",
         "M31": "CASE WHEN COUNT(*) FILTER (WHERE judged) = 0 THEN NULL ELSE COUNT(*) FILTER (WHERE judged AND NOT paid_30) END AS missed_installments"}
    aggs = [A[m] for m in ms]
    cbf = None
    if "M30" in ms or "M31" in ms:
        aggs.append(nyj)
        cbf = "judged"
        if b.has("R25") and "M31" in ms and "M30" not in ms:
            cbf = "judged AND NOT paid_30"
    return assemble(b, [part], with_grain(period, dims), aggs, cb_filter=cbf, extra_ctes=extra)


def _loan_event_part(b, table, alias, dcol, amtcol, sign, period, filters, where_extra=()):
    frm = (f"{table} {alias} JOIN rl l ON l.loan_id = {alias}.loan_id JOIN lprim p ON p.loan_id = l.loan_id "
           f"JOIN fxd fx ON fx.d = {alias}.{dcol}")
    where = [period.filt(f"{alias}.{dcol}", b)] + list(where_extra)
    part = Part(frm, "loan", "l.loan_id", "p.customer_id", f"{alias}.{dcol}",
                {"v": f"{sign}{b.conv(f'{alias}.{amtcol}', 'l.currency_code')}"}, where, {"fxd", "rl", "lprim"},
                prod="l.product_code", ccy="l.currency_code", loan="l.loan_id", officer="l.officer_id")
    part.filters = filters
    return part


def _fee_parts(b, period, filters):
    common_where = ["f.status = 'charged'", "NOT f.waived", period.filt("f.fee_date", b)]
    conv = b.conv("f.amount", "f.currency_code")
    pl = Part("fees f JOIN rl l ON f.source_type = 'loan' AND l.loan_id = f.source_id JOIN lprim p ON p.loan_id = l.loan_id "
              "JOIN fxd fx ON fx.d = f.fee_date", "loan", "l.loan_id", "p.customer_id", "f.fee_date", {"v": conv},
              common_where, {"fxd", "rl", "lprim"}, prod="l.product_code", ccy="f.currency_code", loan="l.loan_id",
              extra={"fee_type": "f.fee_type"})
    pa = Part("fees f JOIN ra a ON f.source_type = 'deposit_account' AND a.account_id = f.source_id JOIN aprim p ON p.account_id = a.account_id "
              "JOIN fxd fx ON fx.d = f.fee_date", "acct", "a.account_id", "p.customer_id", "f.fee_date", {"v": conv},
              common_where, {"fxd", "ra", "aprim"}, prod="a.product_code", ccy="f.currency_code", branch="a.branch_id",
              extra={"fee_type": "f.fee_type"})
    pl.filters = filters
    pa.filters = filters
    return [pl, pa]


def losses(b, ms, period, dims, filters):
    m = ms[0]
    dims = with_grain(period, dims)
    if m == "M32":
        parts = [_loan_event_part(b, "charge_offs", "co", "charge_off_date", "amount", "", period, filters)]
        return assemble(b, parts, dims, [money("SUM(v)") + " AS gross_charge_offs_cad"])
    if m == "M33":
        parts = [_loan_event_part(b, "recoveries", "rv", "recovery_date", "amount", "", period, filters)]
        return assemble(b, parts, dims, [money("SUM(v)") + " AS recoveries_cad"])
    if m == "M34":
        parts = [_loan_event_part(b, "charge_offs", "co", "charge_off_date", "amount", "", period, filters),
                 _loan_event_part(b, "recoveries", "rv", "recovery_date", "amount", "-", period, filters)]
        return assemble(b, parts, dims, [money("SUM(v)") + " AS net_charge_offs_cad"])
    if m == "M36":
        parts = [_loan_event_part(b, "interest_accruals", "ia", "accrual_month_end", "amount", "", period, filters)]
        return assemble(b, parts, dims, [money("SUM(v)") + " AS interest_income_cad"])
    if m == "M37":
        return assemble(b, _fee_parts(b, period, filters), dims, [money("SUM(v)") + " AS net_fee_income_cad"])
    if m == "M38":
        parts = [_loan_event_part(b, "interest_accruals", "ia", "accrual_month_end", "amount", "", period, filters)]
        parts += _fee_parts(b, period, filters)
        return assemble(b, parts, dims, [money("SUM(v)") + " AS gross_revenue_cad"])
    raise KeyError(m)


def r13(b, ms, period, dims, filters):
    """M35 / M39: annualized numerator / average month-end M01 over the period's month-ends in the data."""
    m = ms[0]
    g = period.grain
    dims_all = with_grain(period, dims)
    bwhere = [period.filt("s.snapshot_date", b)]
    if b.has("R13"):  # broken: denominator = balance at the period's last month-end only
        gk0 = f" GROUP BY {grain_expr(g, 'sd', b)}" if g else ""
        bwhere.append(f"s.snapshot_date IN (SELECT max(sd) FROM (SELECT DISTINCT snapshot_date AS sd FROM loan_balance_snapshots) d0 "
                      f"WHERE {period.filt('sd', b)}{gk0})")
    bal = Part("loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id JOIN lprim p ON p.loan_id = l.loan_id "
               "JOIN fxd fx ON fx.d = s.snapshot_date", "loan", "l.loan_id", "p.customer_id", "s.snapshot_date",
               {"kind": "'bal'", "v": b.conv("s.balance", "l.currency_code")}, bwhere,
               {"fxd", "rl", "lprim"}, prod="l.product_code", ccy="l.currency_code", loan="l.loan_id", officer="l.officer_id")
    bal.filters = filters
    if m == "M35":
        nums = [_loan_event_part(b, "charge_offs", "co", "charge_off_date", "amount", "", period, filters),
                _loan_event_part(b, "recoveries", "rv", "recovery_date", "amount", "-", period, filters)]
        name = "net_charge_off_rate_pct"
    else:
        nums = [_loan_event_part(b, "interest_accruals", "ia", "accrual_month_end", "amount", "", period, filters)]
        name = "portfolio_yield_pct"
    for n in nums:
        n.measures = {"kind": "'num'", "v": n.measures["v"]}
    # number of month-end snapshots in each period bucket that fall within the data
    gk = grain_expr(g, "sd", b) if g else None
    gname = GRAIN_NAME[g] if g else None
    nme_sel = (f"SELECT {gk + ' AS ' + gname + ', ' if g else ''}count(*) AS n_month_ends FROM "
               f"(SELECT DISTINCT snapshot_date AS sd FROM loan_balance_snapshots) d WHERE {period.filt('sd', b)}"
               + (f" GROUP BY {gk}" if g else ""))
    extra = [f"nme AS ({nme_sel})"]
    if b.has("R13"):
        rate = (f"ROUND(100.0 * SUM(v) FILTER (WHERE kind = 'num') / NULLIF(SUM(v) FILTER (WHERE kind = 'bal'), 0), 4) AS {name}")
    else:
        rate = (f"ROUND(100.0 * (COALESCE(SUM(v) FILTER (WHERE kind = 'num'), 0) * 12.0 / max(n.n_month_ends)) / "
                f"NULLIF(SUM(v) FILTER (WHERE kind = 'bal') / max(n.n_month_ends), 0), 4) AS {name}")
    sql, dn = assemble(b, [bal] + nums, dims_all, [rate], cb_filter="kind = 'bal'", extra_ctes=extra)
    # attach nme to agg
    nj = f"JOIN nme n USING ({gname})" if g else "CROSS JOIN nme n"
    sql = sql.replace("\n  FROM rec\n", f"\n  FROM rec {nj}\n", 1)
    # rows exist only where the denominator population has records
    sql = sql.replace("FROM agg ", "FROM agg ", 1)
    return sql, dn


def dep_open(b, ms, period, dims, filters):
    frm = "ra a JOIN aprim p ON p.account_id = a.account_id"
    where = [period.filt("a.opened_date", b)]
    if not b.has("R4"):
        where.append("a.opened_date >= DATE '2023-11-01'")
    part = Part(frm, "acct", "a.account_id", "p.customer_id", "a.opened_date", {}, where, {"ra", "aprim"},
                prod="a.product_code", ccy="a.currency_code", branch="a.branch_id")
    part.filters = filters
    return assemble(b, [part], with_grain(period, dims), ["COUNT(*) AS new_deposit_accounts"])


def txns(b, ms, period, dims, filters):
    m = ms[0]
    frm = ("deposit_transactions t JOIN ra a ON a.account_id = t.account_id JOIN aprim p ON p.account_id = a.account_id "
           "JOIN fxd fx ON fx.d = t.txn_date")
    where = ["t.status = 'posted'", period.filt("t.txn_date", b)]
    if m == "M45":
        where.append("t.direction = 'credit'")
    if m == "M46":
        where.append("t.direction = 'debit'")
    c = b.conv("t.amount", "a.currency_code")
    meas = {"v": f"CASE WHEN t.direction = 'credit' THEN {c} ELSE -{c} END"}
    part = Part(frm, "acct", "a.account_id", "p.customer_id", "t.txn_date", meas, where, {"fxd", "ra", "aprim"},
                prod="a.product_code", ccy="a.currency_code", branch="a.branch_id")
    part.filters = filters
    A = {"M45": money("SUM(v)") + " AS deposit_inflows_cad", "M46": money("-SUM(v)") + " AS deposit_outflows_cad",
         "M47": money("SUM(v)") + " AS net_deposit_flow_cad"}
    return assemble(b, [part], with_grain(period, dims), [A[x] for x in ms])


def new_customers(b, ms, period, dims, filters):
    where = [period.filt("c.created_at", b)]
    if not b.has("R4"):
        where.append("c.created_at >= DATE '2023-11-01'")
    part = Part("rc c", "cust", "c.customer_id", "c.customer_id", "c.created_at", {}, where, {"rc"})
    part.filters = filters
    return assemble(b, [part], with_grain(period, dims), ["COUNT(*) AS new_customers"])


def active_holdings_cte(b, dates, name="act"):
    role = " AND x.role = 'primary'" if b.has("R11") else ""
    ds = sql_list(dates)
    return (f"{name} AS (\n  SELECT s.snapshot_date, x.customer_id, l.product_code FROM loan_balance_snapshots s "
            f"JOIN rl l ON l.loan_id = s.loan_id JOIN loan_borrowers x ON x.loan_id = l.loan_id{role} "
            f"WHERE s.snapshot_date IN ({ds}) AND s.balance > 0\n  UNION\n"
            f"  SELECT s.snapshot_date, x.customer_id, a.product_code FROM deposit_balance_snapshots s "
            f"JOIN ra a ON a.account_id = s.account_id JOIN account_holders x ON x.account_id = a.account_id{role} "
            f"WHERE s.snapshot_date IN ({ds}) AND s.status = 'open' AND s.balance > 0)")


def cust_snap(b, ms, dates, dims, filters):
    m = ms[0]
    extra = [active_holdings_cte(b, dates)]
    if m == "M49":
        frm = "act h"
        part = Part(frm, "cust", "h.customer_id", "h.customer_id", "h.snapshot_date", {}, [], {"rl", "ra"},
                    prod="h.product_code")
        agg = ["COUNT(DISTINCT oid) AS active_customers"]
    else:
        extra.append("pcu AS (SELECT snapshot_date, customer_id, count(DISTINCT product_code) AS n_products FROM act GROUP BY snapshot_date, customer_id)")
        part = Part("pcu h", "cust", "h.customer_id", "h.customer_id", "h.snapshot_date", {"np": "h.n_products"}, [], {"rl", "ra"})
        if m == "M51":
            part.where.append("h.n_products >= 2")
            agg = ["COUNT(DISTINCT oid) AS multi_product_customers"]
        else:
            agg = ["ROUND(SUM(np)::numeric / NULLIF(COUNT(*), 0), 4) AS products_per_active_customer"]
    part.filters = filters
    if len(dates) > 1 and "snapshot_date" not in dims and not NOGROUP["on"]:
        dims = ["snapshot_date"] + list(dims)
    return assemble(b, [part], dims, agg, extra_ctes=extra)


def households(b, ms, dates, dims, filters):
    ds = sql_list(dates)
    extra = [f"hm AS (SELECT DISTINCT s.snapshot_date, m.household_id, x.customer_id FROM loan_balance_snapshots s "
             f"JOIN rl l ON l.loan_id = s.loan_id JOIN loan_borrowers x ON x.loan_id = l.loan_id{' AND x.role = ' + chr(39) + 'primary' + chr(39) if b.has('R11') else ''} "
             f"JOIN household_members m ON m.customer_id = x.customer_id AND {b.hist('m', 's.snapshot_date')} "
             f"WHERE s.snapshot_date IN ({ds}) AND s.balance > 0)"]
    part = Part("hm h", "cust", "h.customer_id", "h.customer_id", "h.snapshot_date", {"hh": "h.household_id"}, [], {"rl"})
    if len(dates) > 1 and "snapshot_date" not in dims and not NOGROUP["on"]:
        dims = ["snapshot_date"] + list(dims)
    return assemble(b, [part], dims, ["COUNT(DISTINCT hh) AS households_with_active_loan"], extra_ctes=extra)


def call_date(b):
    if b.has("R24"):
        return "((sc.call_ts AT TIME ZONE 'America/Toronto') AT TIME ZONE 'UTC')::date"
    return "sc.call_ts::date"


def calls(b, ms, period, dims, filters):
    cd = call_date(b)
    part = Part("support_calls sc JOIN rc c ON c.customer_id = sc.customer_id", "cust", "sc.customer_id", "sc.customer_id",
                cd, {}, [period.filt(cd, b)], {"rc"}, branch="sc.handled_by_branch_id",
                extra={"reason_code": "sc.reason_code"})
    part.filters = filters
    return assemble(b, [part], with_grain(period, dims), ["COUNT(*) AS support_calls"])


def calls_per_1000(b, ms, months, dims, filters):
    """months: list of month-end dates (calendar months)."""
    cd = call_date(b)
    extra = [active_holdings_cte(b, months)]
    mk = "to_char({}, 'YYYY-MM')"
    pc = Part("support_calls sc JOIN rc c ON c.customer_id = sc.customer_id", "cust", "sc.customer_id", "sc.customer_id",
              cd, {"kind": "'call'", "k": "sc.call_id"},
              [f"{mk.format(cd)} IN ({sql_list([d[:7] for d in months])})"], {"rc"},
              extra={"month": mk.format(cd)})
    pa = Part("(SELECT DISTINCT snapshot_date, customer_id FROM act) h", "cust", "h.customer_id", "h.customer_id",
              "h.snapshot_date", {"kind": "'cust'", "k": "h.customer_id"}, [], {"rl", "ra"},
              extra={"month": mk.format("h.snapshot_date")})
    pc.filters = filters
    pa.filters = filters
    dims = ["month"] + list(dims)
    agg = ["ROUND(1000.0 * COUNT(DISTINCT k) FILTER (WHERE kind = 'call') / NULLIF(COUNT(DISTINCT k) FILTER (WHERE kind = 'cust'), 0), 4) AS calls_per_1000_active_customers"]
    return assemble(b, [pc, pa], dims, agg, cb_filter="kind = 'cust'", extra_ctes=extra)


def complaints(b, ms, period, dims, filters):
    m = ms[0]
    if m == "M56":
        part = Part("complaints cp JOIN rc c ON c.customer_id = cp.customer_id", "cust", "cp.customer_id", "cp.customer_id",
                    "cp.opened_date", {}, [period.filt("cp.opened_date", b)], {"rc"}, extra={"category": "cp.category"})
        agg = ["COUNT(*) AS complaints_opened"]
    else:
        rd = "cp.opened_date" if b.has("R9") else "cp.resolved_date"
        part = Part("complaints cp JOIN rc c ON c.customer_id = cp.customer_id", "cust", "cp.customer_id", "cp.customer_id",
                    rd, {"fast": "(cp.resolved_date - cp.opened_date <= 15)"},
                    ["cp.resolved_date IS NOT NULL", period.filt(rd, b)], {"rc"}, extra={"category": "cp.category"})
        agg = [pct("COUNT(*) FILTER (WHERE fast)", "COUNT(*)") + " AS resolved_within_15_days_pct"]
    part.filters = filters
    return assemble(b, [part], with_grain(period, dims), agg)


def contacts(b, ms, period, dims, filters):
    m = ms[0]
    ok = b.consent_ok("cc.customer_id", "cc.contact_date")
    where = [period.filt("cc.contact_date", b)]
    if m in ("M58", "M59"):
        if not b.has("R19"):
            where.append(ok)
    else:
        where.append(f"NOT {ok}")
    part = Part("campaign_contacts cc JOIN rc c ON c.customer_id = cc.customer_id JOIN campaigns cm ON cm.campaign_id = cc.campaign_id",
                "cust", "cc.customer_id", "cc.customer_id", "cc.contact_date", {"resp": "cc.responded"}, where, {"rc"},
                extra={"campaign_id": "cm.campaign_id", "campaign_name": "cm.campaign_name", "campaign_channel": "cm.channel"})
    part.filters = filters
    A = {"M58": "COUNT(*) AS campaign_contacts", "M59": pct("COUNT(*) FILTER (WHERE resp)", "COUNT(*)") + " AS response_rate_pct",
         "M60": "COUNT(*) AS consent_breaches"}
    return assemble(b, [part], with_grain(period, dims), [A[x] for x in ms])


def ltd(b, ms, dates, dims, filters):
    """M48: M01 / M40 on the same date; loans and deposits each by their own primary customer."""
    ds = sql_list(dates)
    pl = Part("loan_balance_snapshots s JOIN rl l ON l.loan_id = s.loan_id JOIN lprim p ON p.loan_id = l.loan_id JOIN fxd fx ON fx.d = s.snapshot_date",
              "loan", "l.loan_id", "p.customer_id", "s.snapshot_date", {"kind": "'loan'", "v": b.conv("s.balance", "l.currency_code")},
              [f"s.snapshot_date IN ({ds})"], {"fxd", "rl", "lprim"}, ccy="l.currency_code")
    pd = Part("deposit_balance_snapshots s JOIN ra a ON a.account_id = s.account_id JOIN aprim p ON p.account_id = a.account_id JOIN fxd fx ON fx.d = s.snapshot_date",
              "acct", "a.account_id", "p.customer_id", "s.snapshot_date", {"kind": "'dep'", "v": b.conv("s.balance", "a.currency_code")},
              [f"s.snapshot_date IN ({ds})"], {"fxd", "ra", "aprim"}, ccy="a.currency_code")
    pl.filters = filters
    pd.filters = filters
    if len(dates) > 1 and "snapshot_date" not in dims and not NOGROUP["on"]:
        dims = ["snapshot_date"] + list(dims)
    agg = [pct("COALESCE(SUM(v) FILTER (WHERE kind = 'loan'), 0)", "SUM(v) FILTER (WHERE kind = 'dep')") + " AS loan_to_deposit_ratio_pct"]
    return assemble(b, [pl, pd], dims, agg, cb_filter="kind = 'dep'")


FAMILY = {}
for _m in ["M01", "M02", "M04", "M05", "M06", "M07", "M08", "M09", "M10", "M11"]:
    FAMILY[_m] = ("snap", loan_snap)
FAMILY["M03"] = ("snap", lambda b, ms, d, dims, f: loan_snap(b, ms, d, dims, f, per_customer=True))
for _m in ["M40", "M41", "M43"]:
    FAMILY[_m] = ("snap", dep_snap)
FAMILY["M42"] = ("snap", lambda b, ms, d, dims, f: dep_snap(b, ms, d, dims, f, per_customer=True))
FAMILY["M48"] = ("snap", ltd)
for _m in ["M49", "M51", "M52"]:
    FAMILY[_m] = ("snap", cust_snap)
FAMILY["M53"] = ("snap", households)
FAMILY["M55"] = ("snap", calls_per_1000)
for _m in ["M12", "M13", "M14", "M15", "M16", "M18"]:
    FAMILY[_m] = ("flow", orig)
FAMILY["M17"] = ("flow", new_borrowers)
for _m in ["M19", "M20", "M21", "M22", "M23", "M24", "M25", "M26"]:
    FAMILY[_m] = ("flow", apps)
FAMILY["M27"] = FAMILY["M28"] = ("flow", payments)
for _m in ["M29", "M30", "M31"]:
    FAMILY[_m] = ("flow", installments)
for _m in ["M32", "M33", "M34", "M36", "M37", "M38"]:
    FAMILY[_m] = ("flow", losses)
FAMILY["M35"] = FAMILY["M39"] = ("flow", r13)
FAMILY["M44"] = ("flow", dep_open)
for _m in ["M45", "M46", "M47"]:
    FAMILY[_m] = ("flow", txns)
FAMILY["M50"] = ("flow", new_customers)
FAMILY["M54"] = ("flow", calls)
FAMILY["M56"] = FAMILY["M57"] = ("flow", complaints)
for _m in ["M58", "M59", "M60"]:
    FAMILY[_m] = ("flow", contacts)


NOGROUP = {"on": False}


def build(b, ms, when, dims=(), filters=None, nogroup=False):
    kind, fn = FAMILY[ms[0]]
    NOGROUP["on"] = nogroup
    try:
        return fn(b, list(ms), when, list(dims), dict(filters or {}))
    finally:
        NOGROUP["on"] = False
