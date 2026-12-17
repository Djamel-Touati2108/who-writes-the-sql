# Guard for Northbank Lending Cube queries.
#
# Rules enforced (business manual is the only source):
# 1. "Never add balances across snapshot dates." Every balance_snapshots measure
#    (outstanding_balance, active_loans, active_customers, delinquent_loans_90d,
#    delinquency_rate_90d, delinquent_balance_90d) is "as of" ONE snapshot date,
#    so each output row of a query that uses one must cover at most one snapshot
#    date. The guard lists the month-end snapshot dates that the query's date
#    ranges and filters let through (data ends 2026-09-30), groups them by the
#    query's granularities and date-derived dimensions (snapshot_date, fiscal
#    year/quarter, quarter-end flags) and blocks if any group holds 2+ dates.
#
# Deliberately not blocked (the measures already apply these rules, or no rule
# forbids the query): test-account exclusion, cents to dollars, posted-only
# collections, charged_off-only charge-offs, current-address region, fiscal
# calendar; period measures (loans.*, payments.collections) with any slicing;
# snapshot queries whose buckets still hold one date each (week granularity,
# calendar quarter plus a quarter-end filter, and so on).

import calendar
import datetime as _dt
import re

_SNAP_PREFIX = "balance_snapshots."
_SNAP_DATE = "balance_snapshots.snapshot_date"
_LATEST = _dt.date(2026, 9, 30)
_EARLIEST_YEAR = 1990


def _month_ends():
    out = []
    for y in range(_EARLIEST_YEAR, _LATEST.year + 1):
        for m in range(1, 13):
            d = _dt.date(y, m, calendar.monthrange(y, m)[1])
            if d > _LATEST:
                return out
            out.append(d)
    return out


_ALL_DATES = _month_ends()


def _fy(d):
    return d.year + 1 if d.month >= 11 else d.year


def _fq(d):
    q = {11: 1, 12: 1, 1: 1, 2: 2, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3, 8: 4, 9: 4, 10: 4}[d.month]
    return "FY%d-Q%d" % (_fy(d), q)


def _is_fqe(d):
    return d.month in (1, 4, 7, 10)


def _is_cqe(d):
    return d.month in (3, 6, 9, 12)


_DERIVED = {
    "balance_snapshots.snapshot_fiscal_year": (_fy, "int"),
    "balance_snapshots.snapshot_fiscal_quarter": (_fq, "str"),
    "balance_snapshots.is_fiscal_quarter_end": (_is_fqe, "bool"),
    "balance_snapshots.is_calendar_quarter_end": (_is_cqe, "bool"),
}


# ---------- parsing helpers ----------

def _parse_date(v):
    if isinstance(v, _dt.datetime):
        return v.date()
    if isinstance(v, _dt.date):
        return v
    if v is None:
        return None
    m = re.match(r"^\s*(\d{4})-(\d{1,2})-(\d{1,2})", str(v))
    if not m:
        return None
    try:
        return _dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _unit_span(today, unit, k):
    """Start and end of the calendar unit containing today, shifted by k units."""
    if unit == "day":
        d = today + _dt.timedelta(days=k)
        return d, d
    if unit == "week":
        s = today - _dt.timedelta(days=today.weekday()) + _dt.timedelta(weeks=k)
        return s, s + _dt.timedelta(days=6)
    step = {"month": 1, "quarter": 3, "year": 12}[unit]
    if unit == "month":
        base = today.year * 12 + today.month - 1
    elif unit == "quarter":
        base = today.year * 12 + (today.month - 1) // 3 * 3
    else:
        base = today.year * 12
    idx = base + k * step
    sy, sm = divmod(idx, 12)
    ey, em = divmod(idx + step - 1, 12)
    return (_dt.date(sy, sm + 1, 1),
            _dt.date(ey, em + 1, calendar.monthrange(ey, em + 1)[1]))


def _rel_range(s, today):
    s = str(s).strip().lower()
    m = re.match(r"^from\s+(.+?)\s+to\s+(.+)$", s)
    if m:
        a = _point(m.group(1), today, True)
        b = _point(m.group(2), today, False)
        if a is None or b is None:
            return None
        return a, b
    if s == "today":
        return today, today
    if s == "yesterday":
        y = today - _dt.timedelta(days=1)
        return y, y
    if s == "tomorrow":
        t = today + _dt.timedelta(days=1)
        return t, t
    m = re.match(r"^(this|last|next)\s+(day|week|month|quarter|year)$", s)
    if m:
        k = {"this": 0, "last": -1, "next": 1}[m.group(1)]
        return _unit_span(today, m.group(2), k)
    m = re.match(r"^(last|next)\s+(\d+)\s+(day|week|month|quarter|year)s?$", s)
    if m:
        n = int(m.group(2))
        unit = m.group(3)
        if n <= 0:
            return None
        if m.group(1) == "last":
            return _unit_span(today, unit, -n)[0], _unit_span(today, unit, -1)[1]
        return _unit_span(today, unit, 1)[0], _unit_span(today, unit, n)[1]
    d = _parse_date(s)
    if d is not None:
        return d, d
    return None


def _point(s, today, is_start):
    d = _parse_date(s)
    if d is not None:
        return d
    r = _rel_range(s, today)
    if r is None:
        s2 = str(s).strip().lower()
        if s2 == "now":
            return today
        return None
    return r[0] if is_start else r[1]


def _range(dr, today):
    """Return (start, end) inclusive, or None if unrestricted/unknown."""
    if dr is None:
        return None
    if isinstance(dr, str):
        return _rel_range(dr, today)
    if isinstance(dr, (list, tuple)):
        if len(dr) == 0:
            return None
        if len(dr) == 1:
            d = _parse_date(dr[0])
            if d is not None:
                return d, d
            return _rel_range(dr[0], today)
        a = _point(dr[0], today, True)
        b = _point(dr[-1], today, False)
        if a is None or b is None:
            return None
        return a, b
    return None


def _split_member(mem):
    if not isinstance(mem, str):
        return None, None
    if mem.startswith(_SNAP_DATE + "."):
        return _SNAP_DATE, mem[len(_SNAP_DATE) + 1:]
    return mem, None


def _bucket(d, g):
    g = str(g or "").strip().lower()
    if g in ("day", "hour", "minute", "second"):
        return d
    if g == "week":
        return d - _dt.timedelta(days=d.weekday())
    if g == "month":
        return (d.year, d.month)
    if g == "quarter":
        return (d.year, (d.month - 1) // 3)
    if g == "year":
        return d.year
    if "fiscal" in g and "quarter" in g:
        return _fq(d)
    if "fiscal" in g and "year" in g:
        return _fy(d)
    return None  # unknown granularity: no split


def _values(f):
    v = f.get("values")
    if v is None:
        return []
    if isinstance(v, (list, tuple)):
        return list(v)
    return [v]


# ---------- filter evaluation for one snapshot date ----------

def _eval_date_filter(op, vals, d, today):
    if op == "set":
        return True
    if op == "notSet":
        return False
    if op in ("inDateRange", "notInDateRange"):
        r = _range(vals, today)
        if r is None:
            return True
        inside = r[0] <= d <= r[1]
        return inside if op == "inDateRange" else not inside
    dates = [x for x in (_parse_date(v) for v in vals) if x is not None]
    if not dates:
        return True
    if op == "equals":
        return d in dates
    if op == "notEquals":
        return d not in dates
    v = dates[0]
    if op in ("gt", "afterDate"):
        return d > v
    if op in ("gte", "afterOrOnDate"):
        return d >= v
    if op in ("lt", "beforeDate"):
        return d < v
    if op in ("lte", "beforeOrOnDate"):
        return d <= v
    return True


def _coerce(v, kind):
    try:
        if kind == "bool":
            if isinstance(v, bool):
                return v
            s = str(v).strip().lower()
            if s in ("true", "1", "t", "yes", "y"):
                return True
            if s in ("false", "0", "f", "no", "n"):
                return False
            return None
        if kind == "int":
            return int(float(str(v).strip()))
        return str(v).strip().upper()
    except Exception:
        return None


def _eval_value_filter(op, vals, x, kind):
    if op == "set":
        return True
    if op == "notSet":
        return False
    if kind == "str":
        x = str(x).upper()
    cv = [c for c in (_coerce(v, kind) for v in vals) if c is not None]
    if not cv:
        return True
    try:
        if op == "equals":
            return x in cv
        if op == "notEquals":
            return x not in cv
        if op == "gt":
            return x > cv[0]
        if op == "gte":
            return x >= cv[0]
        if op == "lt":
            return x < cv[0]
        if op == "lte":
            return x <= cv[0]
        if kind == "str":
            if op == "contains":
                return any(c in x for c in cv)
            if op == "notContains":
                return all(c not in x for c in cv)
            if op == "startsWith":
                return any(x.startswith(c) for c in cv)
            if op == "endsWith":
                return any(x.endswith(c) for c in cv)
    except Exception:
        return True
    return True


def _eval_filter(f, d, today):
    if not isinstance(f, dict):
        return True
    if "and" in f:
        sub = f.get("and")
        if isinstance(sub, list):
            return all(_eval_filter(x, d, today) for x in sub)
        return True
    if "or" in f:
        sub = f.get("or")
        if isinstance(sub, list) and sub:
            return any(_eval_filter(x, d, today) for x in sub)
        return True
    mem = f.get("member") or f.get("dimension")
    base, _ = _split_member(mem)
    if base is None:
        return True
    op = str(f.get("operator", "")).strip()
    vals = _values(f)
    if base == _SNAP_DATE:
        return _eval_date_filter(op, vals, d, today)
    if base in _DERIVED:
        fn, kind = _DERIVED[base]
        return _eval_value_filter(op, vals, fn(d), kind)
    return True  # other members do not restrict snapshot dates


# ---------- main check ----------

_MSG = ("Blocked: the manual says never add balances across snapshot dates, "
        "but this query puts %d snapshot dates (%s) into one row of a "
        "balance_snapshots measure; pin snapshot_date to one day or split by day or month.")
_MSG_UNSURE = ("Blocked: the manual says never add balances across snapshot dates, "
               "and this query could not be checked to use one snapshot date per row.")


def _as_list(x):
    if x is None:
        return []
    if isinstance(x, (list, tuple)):
        return list(x)
    return [x]


def _check_snapshot(query, today):
    dims = _as_list(query.get("dimensions"))
    tds = [t for t in _as_list(query.get("timeDimensions")) if isinstance(t, dict)]
    filters = _as_list(query.get("filters"))

    keys = []
    for dim in dims:
        base, gran = _split_member(dim)
        if base == _SNAP_DATE:
            if gran:
                keys.append(lambda d, g=gran: _bucket(d, g))
            else:
                keys.append(lambda d: d)
        elif base in _DERIVED:
            keys.append(_DERIVED[base][0])

    ranges = []
    scenarios = [None]
    for td in tds:
        base, gran_suffix = _split_member(td.get("dimension"))
        if base != _SNAP_DATE:
            continue
        g = td.get("granularity") or gran_suffix
        if g:
            keys.append(lambda d, g=g: _bucket(d, g))
        if td.get("dateRange") is not None:
            r = _range(td.get("dateRange"), today)
            if r is not None:
                ranges.append(r)
        cdr = td.get("compareDateRange")
        if isinstance(cdr, (list, tuple)) and cdr:
            scenarios = [_range(x, today) for x in cdr]

    for sc in scenarios:
        groups = {}
        for d in _ALL_DATES:
            if sc is not None and not (sc[0] <= d <= sc[1]):
                continue
            if any(not (r[0] <= d <= r[1]) for r in ranges):
                continue
            if not all(_eval_filter(f, d, today) for f in filters):
                continue
            key = tuple(k(d) for k in keys)
            groups.setdefault(key, []).append(d)
        for ds in groups.values():
            if len(ds) > 1:
                sample = ", ".join(x.isoformat() for x in ds[:2])
                if len(ds) > 2:
                    sample += ", ..."
                return _MSG % (len(ds), sample)
    return None


def guard(query: dict) -> tuple:
    has_snapshot = False
    try:
        if not isinstance(query, dict):
            return ("allow", "")
        measures = _as_list(query.get("measures"))
        has_snapshot = any(isinstance(m, str) and m.startswith(_SNAP_PREFIX)
                           for m in measures)
        if not has_snapshot:
            return ("allow", "")
        msg = _check_snapshot(query, _dt.date.today())
        if msg:
            return ("block", msg)
        return ("allow", "")
    except Exception:
        if has_snapshot:
            return ("block", _MSG_UNSURE)
        return ("allow", "")
