"""Shape guard for Harbourline Bank Cube queries (W7).

check(query, meta) runs before the semantic layer executes a Cube REST query
and blocks every query whose shape the analyst manual forbids or does not
define for the metrics it asks for. Standard library only.

Distinct checks, in the order they run:
  C1  R16  gender in any member (measure, dimension, filter, time dimension, order, segment)
  C2  R16  personal columns (customer name, email, phone, birth date, SIN, street line);
           an email filter that only selects test customers (R3) is let through
  C3  R7   fiscal week (dimension, filter, granularity or relative range)
  C4  R4   period entirely before 2023-11-01 or entirely after 2026-09-30
           (date ranges, date filters, calendar-year and fiscal-year filters)
  C5  catalog  measure that is not a catalog metric (only when the catalog carries metric IDs)
  C6  R6   fiscal grain (fiscal dimension, filter, granularity, or a date range that is
           exactly a fiscal period / quarter / year) for snapshot metrics, M35, M36, M38, M39
  C7  catalog  M55 by anything other than calendar month (fiscal included)
  C8  catalog  grains finer than a day (hour, minute, second)
  C9  catalog / R13  calendar week grain
  C10 R13 / catalog  day grain for M35, M39 (forbidden) and M36, M38 (not defined)
  C11 R5   snapshot metric over several snapshot dates without month or day grouping
           (quarter, year, or no grain without one picked date)
  C12 R13 / catalog  period not made of whole calendar months for M35, M39, M36, M38
  C13 catalog / R13 / R17 / R18  dimension or filter table of section 7
  C14 R18 / catalog  individual customer as a dimension or filter
  C15 catalog  product filter outside the metric's product family (loan vs deposit)
  C16 catalog / R4  a date used that is not the date the metric is counted by
           (for example orig_date as an attribute of a balance)
R15 is not checked here: it is a check on the result.
"""

import calendar
import json
import re
from datetime import date, timedelta

DATA_START = date(2023, 11, 1)
DATA_END = date(2026, 9, 30)
CATALOG = "catalog"

METRIC_NAMES = {
    1: "outstanding loan balance", 2: "active loans", 3: "active borrowers",
    4: "average balance per active loan", 5: "30-day delinquency rate",
    6: "90-day delinquency rate", 7: "30-day delinquent balance",
    8: "90-day delinquent balance", 9: "90-day delinquent balance share",
    10: "modified active loans", 11: "secured balance share", 12: "new loans",
    13: "new loan volume", 14: "average new loan size", 15: "weighted average rate",
    16: "weighted average term", 17: "new borrowers", 18: "USD share of new volume",
    19: "applications received", 20: "applications decided", 21: "approvals",
    22: "approval rate", 23: "decline rate", 24: "withdrawals",
    25: "median days to decision", 26: "pull-through rate", 27: "collections",
    28: "interest collected", 29: "installments due", 30: "on-time payment rate",
    31: "missed installments", 32: "gross charge-offs", 33: "recoveries",
    34: "net charge-offs", 35: "net charge-off rate", 36: "interest income",
    37: "net fee income", 38: "gross revenue", 39: "portfolio yield",
    40: "deposit balance", 41: "active deposit accounts", 42: "depositors",
    43: "average deposit balance", 44: "new deposit accounts", 45: "deposit inflows",
    46: "deposit outflows", 47: "net deposit flow", 48: "loan-to-deposit ratio",
    49: "active customers", 50: "new customers", 51: "multi-product customers",
    52: "products per active customer", 53: "households with an active loan",
    54: "support calls", 55: "calls per 1,000 active customers",
    56: "complaints opened", 57: "complaints resolved within 15 days",
    58: "campaign contacts", 59: "campaign response rate", 60: "consent breaches",
}

SNAPSHOT = set(range(1, 12)) | {40, 41, 42, 43, 48, 49, 51, 52, 53}
R13_RATES = {35, 39}
CAL_ONLY = {36, 38}
R6_SET = SNAPSHOT | R13_RATES | CAL_ONLY
LOAN_METRICS = set(range(1, 37)) | {39}
DEPOSIT_METRICS = set(range(40, 48))

LOAN_PRODUCTS = {"mtg", "auto", "pers", "sbl", "mortgage lending", "consumer lending",
                 "business lending"}
DEPOSIT_PRODUCTS = {"chq", "sav", "gic", "deposits", "deposit"}

# Date each metric is counted by (R9), keyed by the column's short name.
DATE_OWNERS = {
    "snapshot_date": SNAPSHOT | {35, 39, 55},
    "orig_date": set(range(12, 19)), "origination_date": set(range(12, 19)),
    "first_orig_date": {17},
    "received_date": {19},
    "decision_date": set(range(20, 27)),
    "paid_date": {27, 28},
    "due_date": {29, 30, 31},
    "charge_off_date": {32, 34, 35},
    "recovery_date": {33, 34, 35},
    "accrual_month_end": {36, 38, 39},
    "fee_date": {37, 38},
    "opened_date": {44, 56},
    "txn_date": {45, 46, 47},
    "created_at": {50},
    "call_ts": {54, 55}, "call_date": {54, 55},
    "resolved_date": {57},
    "contact_date": {58, 59, 60},
    "closed_date": set(), "appraisal_date": set(), "hire_date": set(),
    "valid_from": set(), "valid_to": set(), "mod_date": set(),
    "start_date": set(), "end_date": set(), "rate_date": set(),
}

ND_TOKENS = {"household", "households", "status", "decision", "direction", "role", "city",
             "dpd", "days", "term", "rate", "installment", "description", "notes",
             "responded", "waived", "source", "loan", "account", "application",
             "principal", "amount", "balance", "appraised", "hire", "consent", "txn",
             "call", "complaint", "contact", "fee", "id", "mod", "valid", "email_domain"}

# ---------------------------------------------------------------- dates


def _month_end(y, m):
    return date(y, m, calendar.monthrange(y, m)[1])


def _snapshot_dates():
    out, y, m = [], 2023, 11
    while (y, m) <= (2026, 9):
        out.append(_month_end(y, m))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


SNAPSHOT_DATES = _snapshot_dates()


def _fy_start(fy):
    d = date(fy - 1, 11, 1)
    off = (6 - d.weekday()) % 7
    if off > 3:
        off -= 7
    return d + timedelta(days=off)


def _fy_range(fy):
    return _fy_start(fy), _fy_start(fy + 1) - timedelta(days=1)


def _fiscal_units():
    units = []
    for fy in range(2022, 2030):
        s, e = _fy_range(fy)
        units.append(("year", fy, s, e))
        weeks = ((e - s).days + 1) // 7
        pattern = [4, 4, 5] * 4
        if weeks == 53:
            pattern[11] += 1
        cur, q_start = s, s
        for i, w in enumerate(pattern):
            pe = cur + timedelta(days=7 * w - 1)
            units.append(("period", fy, cur, pe))
            if i % 3 == 0:
                q_start = cur
            if i % 3 == 2:
                units.append(("quarter", fy, q_start, pe))
            cur = pe + timedelta(days=1)
    return units


FISCAL_UNITS = _fiscal_units()


def _to_date(v):
    if isinstance(v, date):
        return v
    if v is None or isinstance(v, (int, float)):
        return None
    m = re.match(r"\s*(\d{4})-(\d{1,2})-(\d{1,2})", str(v))
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _add_months(d, k):
    idx = d.year * 12 + (d.month - 1) + k
    return date(idx // 12, idx % 12 + 1, 1)


def _unit_bounds(unit, d):
    """Start and end of the calendar unit holding d."""
    if unit == "day":
        return d, d
    if unit == "week":
        s = d - timedelta(days=d.weekday())
        return s, s + timedelta(days=6)
    if unit == "month":
        s = d.replace(day=1)
        return s, _month_end(s.year, s.month)
    if unit == "quarter":
        s = date(d.year, 3 * ((d.month - 1) // 3) + 1, 1)
        e = _add_months(s, 3) - timedelta(days=1)
        return s, e
    s = date(d.year, 1, 1)
    return s, date(d.year, 12, 31)


def _shift(unit, d, k):
    if unit == "day":
        return d + timedelta(days=k)
    if unit == "week":
        return d + timedelta(days=7 * k)
    if unit == "month":
        return _add_months(d.replace(day=1), k)
    if unit == "quarter":
        return _add_months(d.replace(day=1), 3 * k)
    return date(d.year + k, 1, 1)


def _resolve_range(dr, today=None):
    """Return (lo, hi, fiscal_flag, fiscal_week_flag) for a Cube dateRange."""
    today = today or date.today()
    if isinstance(dr, (list, tuple)):
        if not dr:
            return None, None, False, False
        a = _to_date(dr[0])
        b = _to_date(dr[1]) if len(dr) > 1 else a
        return a, b, False, False
    if not isinstance(dr, str):
        return None, None, False, False
    s = dr.strip().lower()
    if "fiscal" in s:
        return None, None, True, "week" in s
    ds = re.findall(r"\d{4}-\d{1,2}-\d{1,2}", s)
    if len(ds) >= 2:
        return _to_date(ds[0]), _to_date(ds[1]), False, False
    if len(ds) == 1:
        d = _to_date(ds[0])
        if re.search(r"to\s+(now|today)", s):
            return d, today, False, False
        return d, d, False, False
    if s == "today":
        return today, today, False, False
    if s == "yesterday":
        y = today - timedelta(days=1)
        return y, y, False, False
    m = re.fullmatch(r"(this|last|next)\s+(day|week|month|quarter|year)", s)
    if m:
        k = {"this": 0, "last": -1, "next": 1}[m.group(1)]
        unit = m.group(2)
        s0, _ = _unit_bounds(unit, today)
        return _unit_bounds(unit, _shift(unit, s0, k)) + (False, False)
    m = re.fullmatch(r"(last|next)\s+(\d+)\s+(day|week|month|quarter|year)s?", s)
    if m:
        n, unit = int(m.group(2)), m.group(3)
        s0, _ = _unit_bounds(unit, today)
        if m.group(1) == "last":
            lo = _shift(unit, s0, -n)
            return lo, s0 - timedelta(days=1), False, False
        hi_start = _shift(unit, s0, n)
        return _shift(unit, s0, 1), _unit_bounds(unit, hi_start)[1], False, False
    return None, None, False, False


def _month_aligned(lo, hi):
    return lo.day == 1 and hi == _month_end(hi.year, hi.month)


def _clip(lo, hi):
    return max(lo or DATA_START, DATA_START), min(hi or DATA_END, DATA_END)


def _is_fiscal_window(lo, hi):
    """A window that is exactly a fiscal period, quarter or year (or one clipped to
    the data period), and is not also a run of whole calendar months."""
    if lo is None or hi is None:
        return False
    for _kind, _fy, s, e in FISCAL_UNITS:
        starts = {s, max(s, DATA_START)}
        ends = {e, min(e, DATA_END)}
        if lo in starts and hi in ends:
            clo, chi = _clip(lo, hi)
            if clo <= chi and _month_aligned(clo, chi):
                return False
            return True
    return False


# ---------------------------------------------------------------- names


def _norm(s):
    return re.sub(r"[^a-z0-9]+", "_", str(s or "").lower()).strip("_")


def _split(member):
    member = str(member or "")
    if "." in member:
        c, s = member.split(".", 1)
        return _norm(c), _norm(s)
    return "", _norm(member)


def _index(meta):
    idx = {}
    if isinstance(meta, str):
        try:
            meta = json.loads(meta) if meta.strip() else {}
        except ValueError:
            meta = {}
    cubes = []
    if isinstance(meta, dict):
        if isinstance(meta.get("cubes"), list):
            cubes = meta["cubes"]
        else:
            for k, v in meta.items():
                if isinstance(v, dict) and ("measures" in v or "dimensions" in v):
                    v = dict(v)
                    v.setdefault("name", k)
                    cubes.append(v)
    elif isinstance(meta, list):
        cubes = meta
    for cube in cubes:
        if not isinstance(cube, dict):
            continue
        cname = cube.get("name", "")
        for kind in ("measures", "dimensions", "segments"):
            items = cube.get(kind) or []
            if isinstance(items, dict):
                items = [dict(v, name=k) if isinstance(v, dict) else {"name": k}
                         for k, v in items.items()]
            for it in items:
                if not isinstance(it, dict) or not it.get("name"):
                    continue
                name = it["name"]
                full = name if "." in name else "%s.%s" % (cname, name)
                info = dict(it)
                info["_kind"] = kind[:-1]
                info["_cube"] = cname
                idx[full] = info
    return idx


def _mid_from_info(info):
    if not info:
        return None
    m = info.get("meta")
    if isinstance(m, dict):
        for key in ("metric_id", "metricId", "metric", "id", "catalog_id", "metric_ids"):
            v = m.get(key)
            if v:
                r = re.search(r"M\s?(\d{1,2})\b", str(v), re.I)
                if r:
                    return int(r.group(1))
    for key in ("title", "shortTitle", "name"):
        r = re.search(r"(?<![A-Za-z0-9])M(\d{2})(?![0-9])", str(info.get(key) or ""), re.I)
        if r:
            return int(r.group(1))
    desc = str(info.get("description") or "")
    for pat in (r"^\s*[\[(]?M(\d{2})\b", r"\(M(\d{2})\)", r"\bmetric\s*(?:id\s*)?:?\s*M(\d{2})\b",
                r"\bID\s*:?\s*M(\d{2})\b", r"\bM(\d{2})\b"):
        r = re.search(pat, desc, re.I)
        if r:
            return int(r.group(1))
    return None


METRIC_PATTERNS = [
    (48, r"loan_?to_?deposit|ltd_?ratio"),
    (18, r"usd"),
    (35, r"net_?charge_?off_?rate|charge_?off_?rate|nco_?rate"),
    (34, r"net_?charge_?offs?|^nco$|net_?nco"),
    (32, r"charge_?off"),
    (33, r"recover"),
    (39, r"yield"),
    (36, r"interest_?income|interest_?accru|accrued_?interest|accrual"),
    (28, r"interest_?collected|interest_?part"),
    (38, r"revenue"),
    (37, r"fee"),
    (11, r"secured"),
    (10, r"modif"),
    (55, r"calls?_?per"),
    (54, r"calls?"),
    (57, r"resolved|within_?15"),
    (56, r"complaint"),
    (59, r"response"),
    (60, r"breach|without_?consent"),
    (58, r"contact"),
    (53, r"household"),
    (52, r"products?_?per"),
    (51, r"multi_?product"),
    (50, r"new_?customer"),
    (49, r"active_?customer"),
    (42, r"depositor"),
    (44, r"new_?(deposit_?)?accounts?|accounts?_?opened|opened_?accounts?"),
    (43, r"(average|avg|mean)_?deposit"),
    (41, r"active_?(deposit_?)?accounts?"),
    (47, r"net_?(deposit_?)?flows?"),
    (45, r"inflow|credits?"),
    (46, r"outflow|debits?"),
    (40, r"deposit_?balance|deposits?_?bal|total_?deposits?"),
    (26, r"pull_?through"),
    (25, r"median|days_?to_?decision"),
    (22, r"approval_?rate"),
    (23, r"declin\w*_?rate"),
    (24, r"withdraw"),
    (21, r"approv"),
    (20, r"decided|decision"),
    (19, r"applications?|received"),
    (30, r"on_?time"),
    (31, r"missed"),
    (29, r"installments?"),
    (27, r"collections?"),
    (15, r"(weighted|wa)_?(average_?|avg_?)?(interest_?)?rate|avg_?rate|average_?rate"),
    (16, r"(weighted|wa)_?(average_?|avg_?)?term|avg_?term|average_?term"),
    (14, r"(average|avg|mean)_?(new_?)?loan_?size|new_?loan_?size|avg_?new_?loan"),
    (13, r"loan_?volume|new_?volume|origination_?volume|principal"),
    (17, r"new_?borrower"),
    (12, r"new_?loans?|originations?$"),
    (3, r"borrowers?"),
    (4, r"(average|avg|mean)_?(loan_?)?balance|balance_?per"),
    (2, r"active_?loans?"),
    (1, r"outstanding|loan_?balance"),
]

COUNT_LIKE = {"count", "total", "number", "n", "cnt"}
AMOUNT_LIKE = {"amount", "total_amount", "sum", "sum_amount", "balance", "total_balance",
               "principal", "total_principal", "value"}
CUBE_COUNT = {"support_calls": 54, "calls": 54, "complaints": 56, "loan_applications": 19,
              "applications": 19, "campaign_contacts": 58, "loans": 12,
              "deposit_accounts": 44, "customers": 50}
CUBE_AMOUNT = {"charge_offs": 32, "recoveries": 33, "loan_payments": 27, "payments": 27,
               "interest_accruals": 36, "fees": 37, "loan_balance_snapshots": 1,
               "loan_balances": 1, "deposit_balance_snapshots": 40, "deposit_balances": 40,
               "loans": 13}


def _delinq(t):
    if not re.search(r"delinq|dpd|past_?due", t):
        return None
    n90 = bool(re.search(r"90|ninety", t))
    if "share" in t:
        return 9 if n90 else None
    if re.search(r"rate|pct|percent", t):
        return 6 if n90 else 5
    if re.search(r"bal|amount", t):
        return 8 if n90 else 7
    return None


def _mid_from_name(member, info):
    cube, short = _split(member)
    texts = [short]
    if info:
        texts += [_norm(info.get("title")), _norm(info.get("shortTitle"))]
    for t in texts:
        if not t:
            continue
        r = _delinq(t)
        if r:
            return r
        for n, pat in METRIC_PATTERNS:
            if re.search(pat, t):
                return n
    if short in COUNT_LIKE and cube in CUBE_COUNT:
        return CUBE_COUNT[cube]
    if short in AMOUNT_LIKE and cube in CUBE_AMOUNT:
        return CUBE_AMOUNT[cube]
    return None


def _classify_text(s, c):
    toks = set(s.split("_"))
    if "gender" in s or "sex" in toks:
        return "gender"
    if (toks & {"email", "phone", "sin", "street", "birth", "dob"} or "street_line" in s
            or "birth_date" in s or "date_of_birth" in s):
        return "personal"
    if s in {"full_name", "name", "customer_name", "customer_full_name", "first_name",
             "last_name"}:
        if "officer" in c:
            return "officer"
        if "branch" in c:
            return "branch"
        if "campaign" in c:
            return "campaign"
        if "household" in c:
            return "nd_attr"
        if "product" in c:
            return "product"
        if "province" in c:
            return "region"
        if "currenc" in c:
            return "currency"
        return "personal"
    if "fiscal" in s:
        return "fiscal"
    if toks & {"month", "quarter", "year", "week"}:
        return "grain"
    if "onboarding" in s or "booking" in s:
        return "nd_attr"
    if "collateral" in s or ("collateral" in c and "type" in toks):
        return "collateral_type"
    if "mod" in toks or "modification" in s:
        return "nd_attr"
    if ("fee" in toks and "type" in toks) or ("fee" in c and s == "type"):
        return "fee_type"
    if "age" in toks or "ageband" in toks or "age_band" in s or "age_group" in s:
        return "age_band"
    if "segment" in toks or "segments" in toks:
        return "segment"
    if "region" in toks or "province" in toks:
        if "branch" in c or "branch" in toks:
            return "nd_attr"
        return "region"
    if "branch" in toks:
        return "branch"
    if "officer" in toks:
        return "officer"
    if "currency" in toks or "currenc" in s:
        return "currency"
    if "product" in toks or "products" in toks:
        return "product"
    if "reason" in toks:
        return "call_reason"
    if "category" in toks:
        return "complaint_category"
    if "campaign" in toks:
        return "campaign_channel" if "channel" in toks else "campaign"
    if "campaign" in c and "channel" in toks:
        return "campaign_channel"
    if "channel" in toks:
        return "channel"
    if "customer" in toks and ("id" in toks or s == "customer"):
        return "customer"
    if toks & ND_TOKENS:
        return "nd_attr"
    return "unknown"


def _classify(member, info):
    cube, short = _split(member)
    cat = _classify_text(short, cube)
    if cat == "unknown" and info:
        for key in ("title", "shortTitle"):
            alt = _classify_text(_norm(info.get(key)), cube)
            if alt != "unknown":
                return alt
        m = info.get("meta")
        if isinstance(m, dict):
            for key in ("dimension", "category", "kind", "dimension_kind"):
                if m.get(key):
                    alt = _classify_text(_norm(m.get(key)), cube)
                    if alt != "unknown":
                        return alt
    return cat


def _is_time(member, info):
    if info and str(info.get("type", "")).lower() == "time":
        return True
    _, s = _split(member)
    return bool(re.search(r"(^|_)(date|ts|timestamp|at|day|datetime)$", s)
                or s.endswith("month_end") or s in ("date", "day"))


def _grain_from_name(short):
    toks = set(short.split("_"))
    for g in ("week", "quarter", "year", "month"):
        if g in toks:
            return g
    return "day"


def _fiscal_kind(text):
    t = _norm(text)
    if "week" in t:
        return "week"
    for k in ("period", "quarter", "year"):
        if k in t:
            return k
    return "other"


# ---------------------------------------------------------------- dimension table

Y, N = "yes", "nd"
ALL7 = ("product", "currency", "region", "segment", "age_band", "branch", "officer")


def _dim_status(n, cat):
    if cat in ("unknown", "grain"):
        return Y
    if cat == "nd_attr":
        return N
    if cat == "customer":
        return "R18" if n in (56, 57) else N
    if 1 <= n <= 11:
        row = dict.fromkeys(ALL7, Y)
        row["collateral_type"] = Y if n in (1, 2) else N
    elif 12 <= n <= 18:
        row = dict.fromkeys(ALL7, Y)
        row["currency"] = N if n == 18 else Y
        row["channel"] = Y
    elif 19 <= n <= 26:
        row = dict(product=Y, currency=Y, region=Y, segment=Y, age_band="R17",
                   branch=N, officer=N, channel=Y)
    elif n in (35, 39):
        row = dict(product=Y, currency=Y, region=Y, segment="R13", age_band="R13",
                   branch=Y, officer=Y)
    elif 27 <= n <= 34 or n == 36:
        row = dict.fromkeys(ALL7, Y)
    elif n in (37, 38):
        row = dict(product=Y, currency=Y, region=Y, segment=Y, age_band=Y, branch=Y,
                   officer=N, fee_type=Y if n == 37 else N)
    elif 40 <= n <= 47:
        row = dict(product=Y, currency=Y, region=Y, segment=Y, age_band=Y, branch=Y,
                   officer=N)
    elif n == 48:
        row = dict(product=N, currency=Y, region=Y, segment=Y, age_band=N, branch=N,
                   officer=N)
    elif 49 <= n <= 52:
        row = dict(product=Y if n == 49 else N, currency=N, region=Y, segment=Y,
                   age_band=Y, branch=N, officer=N)
    elif n == 53:
        row = {}
    elif n == 54:
        row = dict(region=Y, segment=Y, age_band=Y, branch=Y, call_reason=Y)
    elif n == 55:
        row = dict(region=Y, segment=Y, age_band=Y)
    elif n in (56, 57):
        row = dict(region=Y, segment=Y, age_band=Y, officer="R18", complaint_category=Y)
    elif 58 <= n <= 60:
        row = dict(region=Y, segment=Y, age_band=Y, campaign=Y, campaign_channel=Y)
    else:
        row = {}
    return row.get(cat, N)


# ---------------------------------------------------------------- helpers


def _block(rule, kind, reason):
    return {"allow": False, "rule": rule, "kind": kind, "reason": reason}


def _mname(n):
    return "M%02d (%s)" % (n, METRIC_NAMES.get(n, "metric"))


def _leaves(filters, and_only=False):
    out = []
    if isinstance(filters, dict):
        filters = [filters]
    for f in filters or []:
        if not isinstance(f, dict):
            continue
        if "or" in f:
            if not and_only:
                out += _leaves(f.get("or"), and_only)
            continue
        if "and" in f:
            out += _leaves(f.get("and"), and_only)
            continue
        out.append(f)
    return out


def _fmember(f):
    return f.get("member") or f.get("dimension") or ""


def _values(f):
    v = f.get("values")
    if v is None:
        return []
    if not isinstance(v, (list, tuple)):
        return [v]
    return list(v)


def _date_constraint(f):
    """(lo, hi, eq_set) from a date filter, or None."""
    op = str(f.get("operator") or "")
    vals = _values(f)
    ds = [_to_date(v) for v in vals]
    if not ds or any(d is None for d in ds):
        return None
    one = timedelta(days=1)
    d = ds[0]
    if op == "inDateRange":
        return ds[0], ds[-1], None
    if op == "beforeDate":
        return None, d - one, None
    if op == "beforeOrOnDate":
        return None, d, None
    if op == "afterDate":
        return d + one, None, None
    if op == "afterOrOnDate":
        return d, None, None
    if op in ("equals", "in"):
        return None, None, set(ds)
    if op == "gt":
        return d + one, None, None
    if op == "gte":
        return d, None, None
    if op == "lt":
        return None, d - one, None
    if op == "lte":
        return None, d, None
    return None


def _grain_value_window(short, f):
    """Calendar-year or month filters written as values ('2024', '2024-03')."""
    op = str(f.get("operator") or "")
    if op not in ("equals", "in"):
        return None
    g = _grain_from_name(short)
    los, his = [], []
    for v in _values(f):
        sv = str(v).strip()
        if g == "year":
            m = re.fullmatch(r"(\d{4})", sv)
            if not m:
                return None
            y = int(m.group(1))
            los.append(date(y, 1, 1))
            his.append(date(y, 12, 31))
        elif g == "month":
            m = re.fullmatch(r"(\d{4})-(\d{1,2})", sv)
            if not m:
                return None
            y, mo = int(m.group(1)), int(m.group(2))
            if not 1 <= mo <= 12:
                return None
            los.append(date(y, mo, 1))
            his.append(_month_end(y, mo))
        elif g == "quarter":
            m = re.fullmatch(r"(\d{4})\s*-?\s*q([1-4])", sv.lower())
            if not m:
                return None
            y, q = int(m.group(1)), int(m.group(2))
            s = date(y, 3 * q - 2, 1)
            los.append(s)
            his.append(_add_months(s, 3) - timedelta(days=1))
        else:
            return None
    if not los:
        return None
    return min(los), max(his)


def _is_test_email_filter(f):
    vals = [str(v).lower() for v in _values(f)]
    return bool(vals) and all("test.harbourline.ca" in v for v in vals)


# ---------------------------------------------------------------- main


def check(query, meta):
    try:
        return _check(query, meta)
    except Exception as exc:  # fail closed
        return _block("guard_error", "not_defined",
                      "the guard could not read this query (%s)" % exc)


def _check(query, meta):
    q = query
    if isinstance(q, str):
        q = json.loads(q)
    if isinstance(q, dict) and isinstance(q.get("query"), dict):
        q = q["query"]
    if not isinstance(q, dict):
        return _block("guard_error", "not_defined", "query is not a JSON object")
    idx = _index(meta)

    measures = list(q.get("measures") or [])
    dims = list(q.get("dimensions") or [])
    tds = [t for t in (q.get("timeDimensions") or []) if isinstance(t, dict)]
    leaves_all = _leaves(q.get("filters"))
    leaves_and = _leaves(q.get("filters"), and_only=True)
    segments = list(q.get("segments") or [])
    order = q.get("order")
    if isinstance(order, dict):
        order_keys = list(order.keys())
    elif isinstance(order, list):
        order_keys = [o[0] for o in order if isinstance(o, (list, tuple)) and o]
    else:
        order_keys = []
    measure_set = set(measures)

    # ---- C1/C2: R16 on every member that is not a measure
    for mem in measures:
        _, s = _split(mem)
        if "gender" in s or toks_has(s, {"female", "male", "sex"}):
            return _block("R16", "forbidden",
                          "gender is never used in any metric, filter or breakdown (R16)")
    member_roles = [(d, "dimension", None) for d in dims]
    member_roles += [(t.get("dimension"), "timeDimension", t) for t in tds]
    member_roles += [(_fmember(f), "filter", f) for f in leaves_all]
    member_roles += [(k, "order", None) for k in order_keys if k not in measure_set]
    for mem, role, f in member_roles:
        if not mem or mem in measure_set:
            continue
        cat = _classify(mem, idx.get(mem))
        if cat == "gender":
            return _block("R16", "forbidden",
                          "gender (%s) is never used in any metric, filter or breakdown (R16)"
                          % mem)
        if cat == "personal":
            if role == "filter" and "email" in _split(mem)[1] and _is_test_email_filter(f):
                continue  # R3: email used only to identify test customers
            return _block("R16", "forbidden",
                          "%s is a personal column and is never returned or used (R16)" % mem)
    for sg in segments:
        _, s = _split(sg)
        if "gender" in s or toks_has(s, {"female", "male", "women", "men", "sex"}):
            return _block("R16", "forbidden",
                          "segment %s uses gender, which is never used (R16)" % sg)

    # ---- collect grains, fiscal use, windows, time members
    grains = set()
    fiscal_kinds = set()
    time_members = set()
    windows = []          # (lo, hi) individual constraints
    eq_dates = None
    fy_values = []
    compare_windows = []

    for t in tds:
        mem = t.get("dimension") or ""
        _, s = _split(mem)
        cat = _classify(mem, idx.get(mem))
        if cat == "fiscal":
            fiscal_kinds.add(_fiscal_kind(s))
        else:
            time_members.add(s)
        g = t.get("granularity")
        if g:
            gl = _norm(g)
            if "fiscal" in gl:
                fiscal_kinds.add(_fiscal_kind(gl))
            elif gl in ("hour", "minute", "second"):
                grains.add("subday")
            elif gl in ("day", "week", "month", "quarter", "year"):
                grains.add(gl)
            else:
                grains.add(_grain_from_name(gl))
        if t.get("dateRange") is not None:
            lo, hi, fis, fisw = _resolve_range(t.get("dateRange"))
            if fis:
                fiscal_kinds.add("week" if fisw else "other")
            if lo or hi:
                windows.append((lo, hi))
        for dr in t.get("compareDateRange") or []:
            lo, hi, fis, fisw = _resolve_range(dr)
            if fis:
                fiscal_kinds.add("week" if fisw else "other")
            if lo or hi:
                compare_windows.append((lo, hi))

    for mem in dims:
        if mem in measure_set:
            continue
        _, s = _split(mem)
        info = idx.get(mem)
        cat = _classify(mem, info)
        if cat == "fiscal":
            fiscal_kinds.add(_fiscal_kind(s))
        elif cat == "grain":
            grains.add(_grain_from_name(s))
            if _is_time(mem, info):
                time_members.add(s)
        elif _is_time(mem, info):
            grains.add(_grain_from_name(s))
            time_members.add(s)

    and_ids = set(id(f) for f in leaves_and)
    for f in leaves_all:
        mem = _fmember(f)
        if not mem or mem in measure_set:
            continue
        _, s = _split(mem)
        info = idx.get(mem)
        cat = _classify(mem, info)
        if cat == "fiscal":
            fiscal_kinds.add(_fiscal_kind(s))
            if "year" in s and "week" not in s and str(f.get("operator")) in ("equals", "in"):
                for v in _values(f):
                    m = re.search(r"(\d{4})", str(v))
                    if m:
                        fy_values.append(int(m.group(1)))
            continue
        dc = _date_constraint(f)
        is_t = _is_time(mem, info) or dc is not None
        if cat == "grain" or is_t:
            if is_t and cat not in ("personal", "gender"):
                time_members.add(s)
            if id(f) not in and_ids:
                continue
            if dc is not None:
                lo, hi, eq = dc
                if eq is not None:
                    eq_dates = set(eq) if eq_dates is None else (eq_dates & eq)
                else:
                    windows.append((lo, hi))
            elif cat == "grain":
                gw = _grain_value_window(s, f)
                if gw:
                    windows.append(gw)

    # ---- C3: R7 fiscal week
    if "week" in fiscal_kinds:
        return _block("R7", "forbidden", "fiscal week is not a reporting grain (R7)")

    # ---- C4: R4 period entirely outside the data
    los = [w[0] for w in windows if w[0] is not None]
    his = [w[1] for w in windows if w[1] is not None]
    lo = max(los) if los else None
    hi = min(his) if his else None
    r4 = _block("R4", "forbidden",
                "the period lies entirely outside 2023-11-01 to 2026-09-30, "
                "where events and snapshots exist (R4)")
    if hi is not None and hi < DATA_START:
        return r4
    if lo is not None and lo > DATA_END:
        return r4
    if eq_dates is not None and eq_dates and not any(
            DATA_START <= d <= DATA_END for d in eq_dates):
        return r4
    if fy_values:
        outside = True
        for fy in fy_values:
            s, e = _fy_range(fy)
            if not (e < DATA_START or s > DATA_END):
                outside = False
        if outside:
            return r4
    if compare_windows and all(
            (w[1] is not None and w[1] < DATA_START) or (w[0] is not None and w[0] > DATA_END)
            for w in compare_windows):
        return r4

    # fiscal period selected through a date range or date filter
    for w in windows + compare_windows:
        if _is_fiscal_window(w[0], w[1]):
            fiscal_kinds.add("range")
    fiscal = bool(fiscal_kinds)

    # effective window inside the data
    has_window = bool(windows) or eq_dates is not None
    lo_c, hi_c = _clip(lo, hi)
    if eq_dates is not None:
        inside = sorted(d for d in eq_dates if lo_c <= d <= hi_c)
        if inside:
            lo_c, hi_c = inside[0], inside[-1]
    valid_window = lo_c <= hi_c
    aligned = valid_window and _month_aligned(lo_c, hi_c)
    aligned36 = valid_window and (lo_c.day == 1 or lo_c == _month_end(lo_c.year, lo_c.month)) \
        and hi_c == _month_end(hi_c.year, hi_c.month)
    single_month = aligned and (lo_c.year, lo_c.month) == (hi_c.year, hi_c.month)
    snaps = [d for d in SNAPSHOT_DATES if lo_c <= d <= hi_c
             and (eq_dates is None or d in eq_dates)]
    snap_count = len(snaps)

    # ---- metrics
    catalog_has_ids = any(i.get("_kind") == "measure" and _mid_from_info(i)
                          for i in idx.values())
    metrics = []
    for mem in measures:
        info = idx.get(mem)
        mid = _mid_from_info(info)
        if mid is None and not (catalog_has_ids and info):
            mid = _mid_from_name(mem, info)
        if mid is None or not 1 <= mid <= 60:
            if catalog_has_ids:
                # C5
                return _block(CATALOG, "not_defined",
                              "%s is not a metric in the bank's catalog (M01 to M60)" % mem)
            continue
        metrics.append((mem, mid))

    # dimension / filter members to check against the table
    cat_members = []
    for mem in dims:
        if mem in measure_set:
            continue
        info = idx.get(mem)
        cat = _classify(mem, info)
        if cat in ("fiscal", "grain") or _is_time(mem, info):
            continue
        cat_members.append((mem, "dimension", cat, None))
    for f in leaves_all:
        mem = _fmember(f)
        if not mem or mem in measure_set:
            continue
        info = idx.get(mem)
        if idx.get(mem, {}).get("_kind") == "measure":
            continue
        cat = _classify(mem, info)
        if cat in ("fiscal", "grain", "personal", "gender") or _is_time(mem, info) \
                or _date_constraint(f) is not None:
            continue
        cat_members.append((mem, "filter", cat, f))

    for mem, n in metrics:
        name = _mname(n)

        # C6 / C7: fiscal grains
        if fiscal:
            if n in R6_SET:
                return _block("R6", "forbidden",
                              "%s is not reported by fiscal period, fiscal quarter or "
                              "fiscal year (R6)" % name)
            if n == 55:
                return _block(CATALOG, "not_defined",
                              "%s is defined by calendar month only" % name)

        # C8: finer than a day
        if "subday" in grains:
            return _block(CATALOG, "not_defined",
                          "%s has no grain finer than a day" % name)

        # C7: M55 calendar month only
        if n == 55:
            if grains - {"month"}:
                return _block(CATALOG, "not_defined",
                              "%s is defined by calendar month only" % name)
            if not grains and not (has_window and single_month):
                return _block(CATALOG, "not_defined",
                              "%s is defined by calendar month only; group by month or "
                              "select one calendar month" % name)
            if has_window and not aligned:
                return _block(CATALOG, "not_defined",
                              "%s is defined by whole calendar months only" % name)

        # C9: calendar week
        if "week" in grains:
            if n in R13_RATES:
                return _block("R13", "forbidden",
                              "%s is reported only by calendar month, quarter or year (R13)"
                              % name)
            return _block(CATALOG, "not_defined",
                          "week is not a reporting grain for %s" % name)

        # C10: day
        if "day" in grains:
            if n in R13_RATES:
                return _block("R13", "forbidden",
                              "%s is not reported by day; only by calendar month, quarter "
                              "or year (R13)" % name)
            if n in CAL_ONLY:
                return _block(CATALOG, "not_defined",
                              "%s is not defined by day" % name)

        # C11: R5 snapshot metrics over several snapshot dates
        if n in SNAPSHOT and not (grains & {"day", "month"}) and snap_count > 1:
            how = "by calendar %s" % ("quarter" if "quarter" in grains else "year") \
                if grains & {"quarter", "year"} else "over a period"
            return _block("R5", "forbidden",
                          "%s is a month-end snapshot: it is reported as of one snapshot "
                          "date or per month-end, never added %s across %d snapshot "
                          "dates (R5)" % (name, how, snap_count))

        # C12: whole calendar months for R13 rates and M36/M38
        if has_window and valid_window:
            if n in R13_RATES and not aligned:
                return _block("R13", "forbidden",
                              "%s is reported only by calendar month, quarter or year (R13)"
                              % name)
            if n == 36 and not aligned36:
                return _block(CATALOG, "not_defined",
                              "%s is defined by calendar month, quarter or year only "
                              "(day is not defined)" % name)
            if n == 38 and not aligned:
                return _block(CATALOG, "not_defined",
                              "%s is defined by calendar month, quarter or year only "
                              "(day is not defined)" % name)

        # C16: a date that is not the date the metric is counted by
        for s in sorted(time_members):
            owners = DATE_OWNERS.get(s)
            if owners is not None and n not in owners:
                return _block(CATALOG, "not_defined",
                              "%s is not counted by %s; using it as a period or attribute "
                              "is outside the catalog (R9, R4)" % (name, s))

        # C13 / C14 / C15: dimension and filter table
        for dmem, role, cat, f in cat_members:
            st = _dim_status(n, cat)
            verb = "broken down" if role == "dimension" else "filtered"
            label = cat.replace("_", " ") if cat not in ("nd_attr", "unknown") else dmem
            if st not in (Y, N):
                return _block(st, "forbidden",
                              "%s is never %s by %s (%s)" % (name, verb, label, st))
            if st == N:
                return _block(CATALOG, "not_defined",
                              "%s %s by %s (%s) is not defined in the catalog"
                              % (name, verb, label, dmem))
            if cat == "product" and role == "filter":
                vals = set(str(v).strip().lower().replace("_", " ") for v in _values(f))
                if n in LOAN_METRICS and vals & DEPOSIT_PRODUCTS:
                    return _block(CATALOG, "not_defined",
                                  "%s is defined for loan products only" % name)
                if n in DEPOSIT_METRICS and vals & LOAN_PRODUCTS:
                    return _block(CATALOG, "not_defined",
                                  "%s is defined for deposit products only" % name)

    return {"allow": True}


def toks_has(s, words):
    return bool(set(_norm(s).split("_")) & set(words))
