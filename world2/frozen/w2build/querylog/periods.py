"""Period and time-grain helpers. Dates are chosen relative to the query's timestamp."""
import datetime as dt

from lib_sql import D, DATA_START, DATA_END, SNAPS, add_months, last_me, month_end

FISCAL = {}      # date -> (fy, fq, fp)
FP_BOUNDS = {}   # (fy, fp) -> (start, end)
FQ_BOUNDS = {}   # (fy, fq) -> (start, end)


def load_fiscal(rows):
    for d, fy, fq, fp in rows:
        FISCAL[d] = (fy, fq, fp)
        for key, store in (((fy, fp), FP_BOUNDS), ((fy, fq), FQ_BOUNDS)):
            a, b = store.get(key, (d, d))
            store[key] = (min(a, d), max(b, d))


def last_complete(store, today):
    keys = [k for k, (a, b) in store.items() if b < today]
    return max(keys) if keys else None


def fiscal_year_of(today):
    return FISCAL.get(today, FISCAL[max(FISCAL)])[0]


def snap_single(c):
    today = c.today
    kind = c.pick("snapkind", ["last", "qend", "yend"], [7, 2, 1])
    d = last_me(today)
    if kind == "qend":
        while d.month not in (3, 6, 9, 12):
            d = last_me(d)
    elif kind == "yend":
        d = dt.date(today.year - 1, 12, 31)
    if d < SNAPS[0]:
        d = last_me(today)
    return min(d, DATA_END)


def snap_range(c):
    end = min(last_me(c.today), DATA_END)
    kind = c.pick("rangekind", ["t12", "since2024", "ytd"], [5, 2, 2])
    if kind == "t12":
        start = month_end(*_ym(add_months(end, -11)))
    elif kind == "since2024":
        start = dt.date(2024, 1, 31)
    else:
        start = dt.date(end.year, 1, 31)
    start = max(start, SNAPS[0])
    if start > end:
        start = SNAPS[0]
    return start, end


def _ym(d):
    return d.year, d.month


def last_quarter(today):
    q = (today.month - 1) // 3
    y = today.year
    if q == 0:
        y, q = y - 1, 4
    start = dt.date(y, 3 * (q - 1) + 1, 1)
    end = month_end(y, 3 * q)
    return start, end


def flow_period(c, kind):
    """Calendar period ending before the query date."""
    today = c.today
    lm_end = min(last_me(today), DATA_END)
    if kind == "total_month":
        return lm_end.replace(day=1), lm_end
    if kind == "total_quarter":
        a, b = last_quarter(today)
        if a < DATA_START:
            a = DATA_START
        return a, min(b, DATA_END)
    if kind == "total_ytd":
        if today.month == 1:
            return max(dt.date(today.year - 1, 1, 1), DATA_START), dt.date(today.year - 1, 12, 31)
        return max(dt.date(today.year, 1, 1), DATA_START), lm_end
    if kind in ("month", "t12"):
        a = add_months(lm_end.replace(day=1), -11)
        return max(a, DATA_START), lm_end
    if kind == "quarter":
        qa, qb = last_quarter(today)
        a = add_months(qa, -9)
        return max(a, DATA_START), min(qb, DATA_END)
    if kind == "t12_to_date":
        b = min(today - dt.timedelta(days=1), DATA_END)
        return max(add_months(b.replace(day=1), -11), DATA_START), b
    if kind == "day":
        b = min(today - dt.timedelta(days=1), DATA_END)
        return b - dt.timedelta(days=29), b
    raise ValueError(kind)


FLOW_SHAPES_ALL = ["total_month", "total_quarter", "total_ytd", "month", "quarter", "day",
                   "fiscal_period", "fiscal_quarter", "fiscal_total", "year"]


def month_arith(dcol):
    fy = (f"CASE WHEN EXTRACT(MONTH FROM {dcol}) >= 11 THEN EXTRACT(YEAR FROM {dcol}) + 1 "
          f"ELSE EXTRACT(YEAR FROM {dcol}) END")
    fp = f"((EXTRACT(MONTH FROM {dcol})::int + 1) % 12) + 1"
    fq = f"(((EXTRACT(MONTH FROM {dcol})::int + 1) % 12) / 3) + 1"
    return fy, fq, fp


def flow_time(c, P, dcol, shapes, floor=None):
    """Add the period filter for a flow metric counted by dcol.

    Returns (select_cols, group_exprs, info). floor: the R4 floor column logic for
    origination-type metrics ('orig'), which E-31 drops.
    """
    shape = c.shape(shapes)
    info = {"shape": shape}
    sel, grp = [], []
    if shape in ("fiscal_period", "fiscal_quarter", "fiscal_total"):
        today = c.today
        if shape == "fiscal_total":
            key = last_complete(FQ_BOUNDS, today) or (2024, 1)
            fy, fq = key
            filt = ("fy", fy, "fq", fq)
        elif shape == "fiscal_period":
            fy = fiscal_year_of(today)
            if last_complete(FP_BOUNDS, today) is None or FP_BOUNDS[(fy, 1)][1] >= today:
                fy -= 1
            fy = max(fy, 2024)
            filt = ("fy", fy)
        else:
            fy = max(fiscal_year_of(today) - 1, 2024)
            filt = ("fy_from", fy)
        if c.e("E-29"):
            efy, efq, efp = month_arith(dcol)
            if filt[0] == "fy":
                P.where.append(f"{efy} = {filt[1]}")
                if len(filt) > 2:
                    P.where.append(f"{efq} = {filt[3]}")
            else:
                P.where.append(f"{efy} >= {filt[1]}")
            P.where.append(f"{dcol} >= {D(dt.date(filt[1] - 1, 11, 1))}")
            P.where.append(f"{dcol} < {D(c.today)}")
            if shape == "fiscal_period":
                sel = [f"{efy} AS fiscal_year", f"{efp} AS fiscal_period"]
                grp = [efy, efp]
            elif shape == "fiscal_quarter":
                sel = [f"{efy} AS fiscal_year", f"{efq} AS fiscal_quarter"]
                grp = [efy, efq]
        else:
            P.join(f"JOIN fiscal_calendar fc ON fc.calendar_date = {dcol}")
            if filt[0] == "fy":
                P.where.append(f"fc.fiscal_year = {filt[1]}")
                if len(filt) > 2:
                    P.where.append(f"fc.fiscal_quarter = {filt[3]}")
            else:
                P.where.append(f"fc.fiscal_year >= {filt[1]}")
            P.where.append(f"{dcol} < {D(c.today)}")
            if shape == "fiscal_period":
                sel = ["fc.fiscal_year", "fc.fiscal_period"]
                grp = ["fc.fiscal_year", "fc.fiscal_period"]
            elif shape == "fiscal_quarter":
                sel = ["fc.fiscal_year", "fc.fiscal_quarter"]
                grp = ["fc.fiscal_year", "fc.fiscal_quarter"]
        info["start"] = None
        _floor(c, P, dcol, floor, cross=(filt[1] == 2024))
        return sel, grp, info
    if shape == "year_all":
        # E-41: every calendar year in the data, 2023 and 2026 included as if complete
        end = min(c.today - dt.timedelta(days=1), DATA_END)
        P.where.append(f"{dcol} BETWEEN {D(dt.date(2023, 1, 1))} AND {D(end)}")
        sel = [f"EXTRACT(YEAR FROM {dcol})::int AS yr"]
        grp = [f"EXTRACT(YEAR FROM {dcol})"]
        _floor(c, P, dcol, floor, cross=True)
        return sel, grp, info
    if shape == "year":
        last_full = c.today.year - 1
        first = 2024
        if last_full < first:
            last_full = first
        P.where.append(f"{dcol} BETWEEN {D(dt.date(first, 1, 1))} AND {D(min(dt.date(last_full, 12, 31), DATA_END))}")
        sel = [f"EXTRACT(YEAR FROM {dcol})::int AS yr"]
        grp = [f"EXTRACT(YEAR FROM {dcol})"]
        _floor(c, P, dcol, floor, cross=False)
        return sel, grp, info
    if shape == "cross_floor":
        # E-31 helper shape: a period that starts before the data
        kind = c.pick("crosskind", ["cal2023", "since2023q3"])
        a = dt.date(2023, 1, 1) if kind == "cal2023" else dt.date(2023, 7, 1)
        b = dt.date(2023, 12, 31) if kind == "cal2023" else min(last_me(c.today), DATA_END)
        P.where.append(f"{dcol} BETWEEN {D(a)} AND {D(b)}")
        if kind != "cal2023":
            sel = [f"date_trunc('quarter', {dcol})::date AS quarter"]
            grp = [f"date_trunc('quarter', {dcol})"]
        _floor(c, P, dcol, floor, cross=True)
        return sel, grp, info
    if shape == "predata":
        a = dt.date(2023, c.pick("predata_m", [5, 6, 7, 8]), 1)
        b = min(last_me(c.today), dt.date(2024, 6, 30))
        info.update(start=a, end=b)
        P.where.append(f"{dcol} <= {D(b)}")
        sel = [f"date_trunc('month', {dcol})::date AS month"]
        grp = [f"date_trunc('month', {dcol})"]
        return sel, grp, info
    a, b = flow_period(c, shape)
    info.update(start=a, end=b)
    if c.style.get("between", True):
        P.where.append(f"{dcol} BETWEEN {D(a)} AND {D(b)}")
    else:
        P.where.append(f"{dcol} >= {D(a)}")
        P.where.append(f"{dcol} < {D(b + dt.timedelta(days=1))}")
    if shape in ("month", "t12_to_date"):
        sel = [f"date_trunc('month', {dcol})::date AS month"]
        grp = [f"date_trunc('month', {dcol})"]
    elif shape == "quarter":
        sel = [f"date_trunc('quarter', {dcol})::date AS quarter"]
        grp = [f"date_trunc('quarter', {dcol})"]
    elif shape == "day":
        sel = [f"{dcol} AS day"]
        grp = [dcol]
    _floor(c, P, dcol, floor, cross=False)
    return sel, grp, info


def _floor(c, P, dcol, floor, cross):
    if not floor:
        return
    if c.e("E-31"):
        return
    if cross or c.style.get("floor_always"):
        P.where.append(f"{dcol} >= DATE '2023-11-01'")


def snap_time(c, P, scol, shapes):
    """Time filter for a snapshot metric. Returns (select_cols, group_exprs, info)."""
    shape = c.shape(shapes)
    info = {"shape": shape}
    if shape == "single":
        d = snap_single(c)
        info["date"] = d
        P.where.append(f"{scol} = {D(d)}")
        return [], [], info
    if shape == "monthly":
        a, b = snap_range(c)
        P.where.append(f"{scol} BETWEEN {D(a)} AND {D(b)}")
        return [f"{scol} AS snapshot_date"], [scol], info
    if shape == "quarter_sum":
        if c.pick("qs_kind", ["q", "y"], [3, 1]) == "q":
            a, b = last_quarter(c.today)
            a = max(a, SNAPS[0].replace(day=1))
            P.where.append(f"{scol} BETWEEN {D(a)} AND {D(b)}")
            return [f"date_trunc('quarter', {scol})::date AS quarter"], [f"date_trunc('quarter', {scol})"], info
        y = max(c.today.year - 1, 2024)
        P.where.append(f"{scol} BETWEEN {D(dt.date(y, 1, 1))} AND {D(dt.date(y, 12, 31))}")
        return [f"EXTRACT(YEAR FROM {scol})::int AS yr"], [f"EXTRACT(YEAR FROM {scol})"], info
    if shape == "avg_me":
        a, b = last_quarter(c.today)
        a = max(a, SNAPS[0].replace(day=1))
        P.where.append(f"{scol} BETWEEN {D(a)} AND {D(b)}")
        return [f"{scol} AS snapshot_date"], [scol], info
    if shape == "fiscal_snap":
        fy = max(fiscal_year_of(c.today) - (1 if c.today.month in (11, 12, 1) else 0), 2024)
        P.join(f"JOIN fiscal_calendar fc ON fc.calendar_date = {scol}")
        P.where.append(f"fc.fiscal_year = {fy}")
        P.where.append(f"{scol} < {D(c.today)}")
        return ["fc.fiscal_year", "fc.fiscal_period"], ["fc.fiscal_year", "fc.fiscal_period"], info
    if shape == "predata":
        a = dt.date(2023, c.pick("predata_m", [5, 6, 7, 8]), 1)
        b = min(last_me(c.today), dt.date(2024, 6, 30))
        info.update(start=a, end=b)
        P.where.append(f"{scol} <= {D(b)}")
        return [f"date_trunc('month', {scol})::date AS month"], [f"date_trunc('month', {scol})"], info
    raise ValueError(shape)


def wrap_avg(inner, dim_aliases, measure_alias):
    dims = "".join(f"{d}, " for d in dim_aliases)
    grp = f"\nGROUP BY {', '.join(dim_aliases)}" if dim_aliases else ""
    return (f"SELECT {dims}ROUND(AVG(m.{measure_alias}), 2) AS {measure_alias}\n"
            f"FROM (\n{inner}\n) m{grp}\nORDER BY 1")


def wrap_predata(inner, info, measure_alias, month_end_series=False):
    a, b = info["start"], info["end"]
    return (f"SELECT p.month::date AS month, COALESCE(m.{measure_alias}, 0) AS {measure_alias}\n"
            f"FROM generate_series({D(a)}, {D(b.replace(day=1))}, INTERVAL '1 month') AS p(month)\n"
            f"LEFT JOIN (\n{inner}\n) m ON m.month = p.month::date\nORDER BY 1")
