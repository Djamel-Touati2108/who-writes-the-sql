"""guard.py: shape guard for Harbourline Bank Cube queries (writer W7).

check(query, meta) -> {"allow": True}
                   or {"allow": False, "rule": "...", "kind": "forbidden" | "not_defined", "reason": "..."}

The guard runs on a Cube REST query (the JSON sent to /cubejs-api/v1/load) before the
semantic layer executes it. It blocks every query whose shape the analyst manual
(business_manual.md, section 7 and rules R4 to R7, R13, R16 to R18) forbids or does not
define for the metrics asked. Mixed queries are blocked if any metric in them is blocked.
R15 (minimum customers per row) is checked after the query runs and is not checked here.

The member-to-metric mapping and the dimension catalog are embedded below (built from
cube_meta.json), so the guard works with an empty meta. If meta is given, any extra
measures whose names carry a metric ID, and any extra time dimensions, are added.

Standard library only.
"""

import datetime as _dt
import re as _re

_D = _dt.date
_ONE = _dt.timedelta(days=1)

DATA_START = _D(2023, 11, 1)
DATA_END = _D(2026, 9, 30)

# ---------------------------------------------------------------------------
# Measures -> metric ID. Helper measures (r15_mNN_customers) and hidden component
# measures follow the metric they belong to.
# ---------------------------------------------------------------------------
MEASURE_METRIC = {
    # active_customers
    "active_customers.m49_active_customers": "M49",
    "active_customers.m51_multi_product_customers": "M51",
    "active_customers.customer_product_pairs": "M52",
    "active_customers.m52_products_per_active_customer": "M52",
    "active_customers.r15_m49_customers": "M49",
    "active_customers.r15_m51_customers": "M51",
    "active_customers.r15_m52_customers": "M52",
    # applications_decided
    "applications_decided.m20_applications_decided": "M20",
    "applications_decided.m21_approvals": "M21",
    "applications_decided.m22_approval_rate": "M22",
    "applications_decided.declines": "M23",
    "applications_decided.m23_decline_rate": "M23",
    "applications_decided.m24_withdrawals": "M24",
    "applications_decided.m25_median_days_to_decision": "M25",
    "applications_decided.judged_approvals": "M26",
    "applications_decided.pulled_through_approvals": "M26",
    "applications_decided.m26_pull_through_rate": "M26",
    "applications_decided.r15_m20_customers": "M20",
    "applications_decided.r15_m21_customers": "M21",
    "applications_decided.r15_m22_customers": "M22",
    "applications_decided.r15_m23_customers": "M23",
    "applications_decided.r15_m24_customers": "M24",
    "applications_decided.r15_m25_customers": "M25",
    "applications_decided.r15_m26_customers": "M26",
    # applications_received
    "applications_received.m19_applications_received": "M19",
    "applications_received.r15_m19_customers": "M19",
    # calls_per_active_customer
    "calls_per_active_customer.calls": "M55",
    "calls_per_active_customer.active_customers_at_month_end": "M55",
    "calls_per_active_customer.m55_calls_per_1000_active_customers": "M55",
    "calls_per_active_customer.r15_m55_customers": "M55",
    # campaign_contacts
    "campaign_contacts.m58_campaign_contacts": "M58",
    "campaign_contacts.responded_contacts": "M59",
    "campaign_contacts.m59_campaign_response_rate": "M59",
    "campaign_contacts.m60_consent_breaches": "M60",
    "campaign_contacts.r15_m58_customers": "M58",
    "campaign_contacts.r15_m59_customers": "M59",
    "campaign_contacts.r15_m60_customers": "M60",
    # charge_offs
    "charge_offs.m32_gross_charge_offs": "M32",
    "charge_offs.r15_m32_customers": "M32",
    # complaints_opened
    "complaints_opened.m56_complaints_opened": "M56",
    "complaints_opened.r15_m56_customers": "M56",
    # complaints_resolved
    "complaints_resolved.resolved_complaints": "M57",
    "complaints_resolved.resolved_within_15_days": "M57",
    "complaints_resolved.m57_complaints_resolved_within_15_days": "M57",
    "complaints_resolved.r15_m57_customers": "M57",
    # deposit_flows
    "deposit_flows.m47_net_deposit_flow": "M47",
    "deposit_flows.r15_m47_customers": "M47",
    # deposit_inflows
    "deposit_inflows.m45_deposit_inflows": "M45",
    "deposit_inflows.r15_m45_customers": "M45",
    # deposit_outflows
    "deposit_outflows.m46_deposit_outflows": "M46",
    "deposit_outflows.r15_m46_customers": "M46",
    # deposit_snapshot_holders
    "deposit_snapshot_holders.m42_depositors": "M42",
    "deposit_snapshot_holders.r15_m42_customers": "M42",
    # deposit_snapshots
    "deposit_snapshots.m40_deposit_balance": "M40",
    "deposit_snapshots.m41_active_deposit_accounts": "M41",
    "deposit_snapshots.active_deposit_balance_cad": "M43",
    "deposit_snapshots.m43_average_deposit_balance": "M43",
    "deposit_snapshots.r15_m40_customers": "M40",
    "deposit_snapshots.r15_m41_customers": "M41",
    "deposit_snapshots.r15_m43_customers": "M43",
    # fee_income
    "fee_income.m37_net_fee_income": "M37",
    "fee_income.r15_m37_customers": "M37",
    # gross_revenue
    "gross_revenue.interest_part_cad": "M38",
    "gross_revenue.fee_part_cad": "M38",
    "gross_revenue.m38_gross_revenue": "M38",
    "gross_revenue.r15_m38_customers": "M38",
    # households_with_active_loan
    "households_with_active_loan.m53_households_with_an_active_loan": "M53",
    "households_with_active_loan.r15_m53_customers": "M53",
    # interest_income
    "interest_income.m36_interest_income": "M36",
    "interest_income.r15_m36_customers": "M36",
    # loan_installments
    "loan_installments.m29_installments_due": "M29",
    "loan_installments.judged_installments": "M30",
    "loan_installments.on_time_installments": "M30",
    "loan_installments.m30_on_time_payment_rate": "M30",
    "loan_installments.missed_judged_installments": "M31",
    "loan_installments.m31_missed_installments": "M31",
    "loan_installments.r15_m29_customers": "M29",
    "loan_installments.r15_m30_customers": "M30",
    "loan_installments.r15_m31_customers": "M31",
    # loan_losses
    "loan_losses.m34_net_charge_offs": "M34",
    "loan_losses.r15_m34_customers": "M34",
    # loan_payments_posted
    "loan_payments_posted.m27_collections": "M27",
    "loan_payments_posted.m28_interest_collected": "M28",
    "loan_payments_posted.r15_m27_customers": "M27",
    "loan_payments_posted.r15_m28_customers": "M28",
    # loan_snapshot_borrowers
    "loan_snapshot_borrowers.m03_active_borrowers": "M03",
    "loan_snapshot_borrowers.r15_m03_customers": "M03",
    # loan_snapshots
    "loan_snapshots.m01_outstanding_loan_balance": "M01",
    "loan_snapshots.m02_active_loans": "M02",
    "loan_snapshots.active_balance_cad": "M04",
    "loan_snapshots.m04_average_balance_per_active_loan": "M04",
    "loan_snapshots.dlq30_loans": "M05",
    "loan_snapshots.dlq90_loans": "M06",
    "loan_snapshots.m05_30_day_delinquency_rate": "M05",
    "loan_snapshots.m06_90_day_delinquency_rate": "M06",
    "loan_snapshots.m07_30_day_delinquent_balance": "M07",
    "loan_snapshots.m08_90_day_delinquent_balance": "M08",
    "loan_snapshots.m09_90_day_delinquent_balance_share": "M09",
    "loan_snapshots.m10_modified_active_loans": "M10",
    "loan_snapshots.secured_balance_cad": "M11",
    "loan_snapshots.m11_secured_balance_share": "M11",
    "loan_snapshots.r15_m01_customers": "M01",
    "loan_snapshots.r15_m02_customers": "M02",
    "loan_snapshots.r15_m04_customers": "M04",
    "loan_snapshots.r15_m05_customers": "M05",
    "loan_snapshots.r15_m06_customers": "M06",
    "loan_snapshots.r15_m07_customers": "M07",
    "loan_snapshots.r15_m08_customers": "M08",
    "loan_snapshots.r15_m09_customers": "M09",
    "loan_snapshots.r15_m10_customers": "M10",
    "loan_snapshots.r15_m11_customers": "M11",
    # loan_to_deposit
    "loan_to_deposit.loan_balance_cad": "M48",
    "loan_to_deposit.deposit_balance_cad": "M48",
    "loan_to_deposit.m48_loan_to_deposit_ratio": "M48",
    "loan_to_deposit.r15_m48_customers": "M48",
    # loan_yield_ratios
    "loan_yield_ratios.net_charge_offs_cad": "M35",
    "loan_yield_ratios.interest_income_cad": "M39",
    "loan_yield_ratios.month_end_balance_sum_cad": "M35",
    "loan_yield_ratios.m35_net_charge_off_rate": "M35",
    "loan_yield_ratios.m39_portfolio_yield": "M39",
    "loan_yield_ratios.r15_m35_customers": "M35",
    "loan_yield_ratios.r15_m39_customers": "M39",
    # new_borrowers
    "new_borrowers.m17_new_borrowers": "M17",
    "new_borrowers.r15_m17_customers": "M17",
    # new_customers
    "new_customers.m50_new_customers": "M50",
    "new_customers.r15_m50_customers": "M50",
    # new_deposit_accounts
    "new_deposit_accounts.m44_new_deposit_accounts": "M44",
    "new_deposit_accounts.r15_m44_customers": "M44",
    # new_loans
    "new_loans.m12_new_loans": "M12",
    "new_loans.m13_new_loan_volume": "M13",
    "new_loans.m14_average_new_loan_size": "M14",
    "new_loans.rate_x_principal_cad": "M15",
    "new_loans.term_x_principal_cad": "M16",
    "new_loans.m15_weighted_average_rate": "M15",
    "new_loans.m16_weighted_average_term": "M16",
    "new_loans.usd_volume_cad": "M18",
    "new_loans.m18_usd_share_of_new_volume": "M18",
    "new_loans.r15_m12_customers": "M12",
    "new_loans.r15_m13_customers": "M13",
    "new_loans.r15_m14_customers": "M14",
    "new_loans.r15_m15_customers": "M15",
    "new_loans.r15_m16_customers": "M16",
    "new_loans.r15_m18_customers": "M18",
    # recoveries
    "recoveries.m33_recoveries": "M33",
    "recoveries.r15_m33_customers": "M33",
    # support_calls
    "support_calls.m54_support_calls": "M54",
    "support_calls.r15_m54_customers": "M54",
}

_MEASURE_RE = _re.compile(r"\.(?:r15_)?m(\d\d)(?:_|$)")

# ---------------------------------------------------------------------------
# Dimensions per cube: (time dimension, other dimensions). From cube_meta.json.
# ---------------------------------------------------------------------------
_FISCAL = "fiscal_year fiscal_quarter fiscal_period "
_PROD = "product_code product_name product_family "
_REG = "region_code region_name "
_BR = "branch_id branch_name "
_OFF = "officer_id officer_name "
_LOAN_EVT = "pk " + _FISCAL + _PROD + "currency_code " + _REG + "segment age_band " + _BR + _OFF
_LOAN_SNAP = "pk " + _PROD + "currency_code " + _REG + "segment age_band " + _BR + _OFF
_DEP_EVT = "pk " + _FISCAL + _PROD + "currency_code " + _REG + "segment age_band " + _BR
_DEP_SNAP = "pk " + _PROD + "currency_code " + _REG + "segment age_band " + _BR
_APP = "pk " + _FISCAL + _PROD + "currency_code " + _REG + "segment channel"
_CPL = "pk " + _FISCAL + _REG + "segment age_band category"

_CUBES = {
    "active_customers": ("snapshot_date", "pk " + _PROD + _REG + "segment age_band"),
    "applications_decided": ("decision_date", _APP),
    "applications_received": ("received_date", _APP),
    "calls_per_active_customer": ("period_date", "pk " + _REG + "segment age_band"),
    "campaign_contacts": ("contact_date", "pk " + _FISCAL + _REG + "segment age_band campaign_id campaign_name campaign_channel"),
    "charge_offs": ("event_date", _LOAN_EVT),
    "complaints_opened": ("opened_date", _CPL),
    "complaints_resolved": ("resolved_date", _CPL),
    "deposit_flows": ("txn_date", _DEP_EVT),
    "deposit_inflows": ("txn_date", _DEP_EVT),
    "deposit_outflows": ("txn_date", _DEP_EVT),
    "deposit_snapshot_holders": ("snapshot_date", _DEP_SNAP),
    "deposit_snapshots": ("snapshot_date", _DEP_SNAP),
    "fee_income": ("fee_date", _DEP_EVT + " fee_type"),
    "gross_revenue": ("revenue_date", _DEP_SNAP),
    "households_with_active_loan": ("snapshot_date", "pk"),
    "interest_income": ("accrual_month_end", _LOAN_SNAP),
    "loan_collateral_types": (None, "pk collateral_type"),
    "loan_installments": ("due_date", _LOAN_EVT),
    "loan_losses": ("event_date", _LOAN_EVT),
    "loan_payments_posted": ("paid_date", _LOAN_EVT),
    "loan_snapshot_borrowers": ("snapshot_date", _LOAN_SNAP),
    "loan_snapshots": ("snapshot_date", _LOAN_SNAP),
    "loan_to_deposit": ("snapshot_date", "pk currency_code " + _REG + "segment"),
    "loan_yield_ratios": ("period_date", "pk " + _PROD + "currency_code " + _REG + _BR + _OFF),
    "new_borrowers": ("first_orig_date", _LOAN_EVT + " application_channel"),
    "new_customers": ("created_at", "pk " + _FISCAL + _REG + "segment age_band"),
    "new_deposit_accounts": ("opened_date", _DEP_EVT),
    "new_loans": ("orig_date", _LOAN_EVT + " application_channel"),
    "recoveries": ("event_date", _LOAN_EVT),
    "support_calls": ("call_date", "pk " + _FISCAL + _REG + "segment age_band " + _BR + "reason_code"),
}

# Member suffix -> dimension kind used by the manual's dimension table.
_SUFFIX_KIND = {
    "product_code": "product", "product_name": "product", "product_family": "product",
    "currency_code": "currency", "currency": "currency",
    "region_code": "region", "region_name": "region", "province_code": "region",
    "segment": "segment",
    "age_band": "age_band",
    "branch_id": "branch", "branch_name": "branch",
    "officer_id": "officer", "officer_name": "officer",
    "channel": "channel", "application_channel": "channel",
    "campaign_id": "campaign", "campaign_name": "campaign",
    "campaign_channel": "campaign_channel",
    "category": "complaint_category",
    "reason_code": "call_reason",
    "fee_type": "fee_type",
    "collateral_type": "collateral_type",
    "fiscal_year": "fiscal", "fiscal_quarter": "fiscal", "fiscal_period": "fiscal",
    "fiscal_week": "fiscal_week",
    "customer_id": "customer", "customer": "customer", "customer_name": "customer",
    "pk": "internal",
}

_TIME_SUFFIXES = {
    "snapshot_date", "decision_date", "received_date", "period_date", "contact_date",
    "event_date", "opened_date", "resolved_date", "txn_date", "fee_date", "revenue_date",
    "accrual_month_end", "due_date", "paid_date", "first_orig_date", "created_at",
    "orig_date", "call_date",
}

_DIM_KIND = {}
_TIME_MEMBERS = set()
for _cube, (_tdim, _dims) in _CUBES.items():
    if _tdim:
        _DIM_KIND[_cube + "." + _tdim] = "time"
        _TIME_MEMBERS.add(_cube + "." + _tdim)
    for _s in _dims.split():
        _DIM_KIND[_cube + "." + _s] = _SUFFIX_KIND.get(_s, "unknown")

# ---------------------------------------------------------------------------
# Metric classes and the manual's dimension table (section 7).
# ---------------------------------------------------------------------------
SNAPSHOT = {"M%02d" % i for i in range(1, 12)} | {"M40", "M41", "M42", "M43", "M48", "M49", "M51", "M52", "M53"}
R13_METRICS = {"M35", "M39"}
INCOME = {"M36", "M38"}
M55 = "M55"
R6_METRICS = SNAPSHOT | R13_METRICS | INCOME

_LOAN7 = {"product", "currency", "region", "segment", "age_band", "branch", "officer"}
ALLOWED_DIMS = {}
for _i in range(1, 12):
    ALLOWED_DIMS["M%02d" % _i] = set(_LOAN7)
ALLOWED_DIMS["M01"].add("collateral_type")
ALLOWED_DIMS["M02"].add("collateral_type")
for _i in range(12, 18):
    ALLOWED_DIMS["M%02d" % _i] = _LOAN7 | {"channel"}
ALLOWED_DIMS["M18"] = {"product", "region", "segment", "age_band", "branch", "officer", "channel"}
for _i in range(19, 27):
    ALLOWED_DIMS["M%02d" % _i] = {"product", "currency", "region", "segment", "channel"}
for _i in list(range(27, 35)) + [36]:
    ALLOWED_DIMS["M%02d" % _i] = set(_LOAN7)
for _m in ("M35", "M39"):
    ALLOWED_DIMS[_m] = {"product", "currency", "region", "branch", "officer"}
ALLOWED_DIMS["M37"] = {"product", "currency", "region", "segment", "age_band", "branch", "fee_type"}
ALLOWED_DIMS["M38"] = {"product", "currency", "region", "segment", "age_band", "branch"}
for _i in range(40, 48):
    ALLOWED_DIMS["M%02d" % _i] = {"product", "currency", "region", "segment", "age_band", "branch"}
ALLOWED_DIMS["M48"] = {"currency", "region", "segment"}
ALLOWED_DIMS["M49"] = {"product", "region", "segment", "age_band"}
for _m in ("M50", "M51", "M52"):
    ALLOWED_DIMS[_m] = {"region", "segment", "age_band"}
ALLOWED_DIMS["M53"] = set()
ALLOWED_DIMS["M54"] = {"region", "segment", "age_band", "branch", "call_reason"}
ALLOWED_DIMS["M55"] = {"region", "segment", "age_band"}
for _m in ("M56", "M57"):
    ALLOWED_DIMS[_m] = {"region", "segment", "age_band", "complaint_category"}
for _m in ("M58", "M59", "M60"):
    ALLOWED_DIMS[_m] = {"region", "segment", "age_band", "campaign", "campaign_channel"}

# Dimensions a rule forbids (refused with the rule), as opposed to not defined.
FORBIDDEN_DIMS = {}
for _i in range(19, 27):
    FORBIDDEN_DIMS["M%02d" % _i] = {"age_band": ("R17", "Application metrics (M19 to M26) are never broken down or filtered by age band.")}
for _m in ("M35", "M39"):
    FORBIDDEN_DIMS[_m] = {
        "segment": ("R13", "Net charge-off rate and portfolio yield are not broken down or filtered by segment."),
        "age_band": ("R13", "Net charge-off rate and portfolio yield are not broken down or filtered by age band."),
    }
for _m in ("M56", "M57"):
    FORBIDDEN_DIMS[_m] = {
        "officer": ("R18", "Complaint metrics are never broken down or filtered by officer."),
        "customer": ("R18", "Complaint metrics are never broken down or filtered by individual customer."),
    }

# Personal columns (R16). Gender is forbidden everywhere.
_PERSONAL = {"full_name", "email", "phone", "birth_date", "sin", "gender", "street_line",
             "date_of_birth", "dob", "phone_number", "email_address", "sex"}

# Distinct checks this guard applies (for reporting).
CHECKS = (
    "R16 personal column or gender",
    "R4 period entirely outside the data (date range or time filter)",
    "R4 fiscal year entirely outside the data",
    "unknown measure (not in the catalog)",
    "dimension not defined for the metric (incl. unknown and technical members)",
    "R17 age band on application metrics",
    "R13 segment or age band on M35/M39",
    "R18 officer or customer on complaint metrics",
    "R6 fiscal dimension on snapshot, R13, M36 or M38 metrics",
    "fiscal dimension on M55 (not defined)",
    "R7 fiscal week member",
    "week granularity (not a reporting grain)",
    "unsupported granularity",
    "R6 date range or filter that selects a fiscal period",
    "R5 snapshot metric over more than one snapshot date",
    "R13 day grain on M35/M39",
    "R13 M35/M39 period not a calendar month, quarter or year",
    "M36/M38 day grain (not defined)",
    "M55 grain other than calendar month",
    "M55 period not one calendar month",
    "fail closed on an unreadable query",
)

# ---------------------------------------------------------------------------
# Calendars
# ---------------------------------------------------------------------------


def _month_end(y, m):
    if m == 12:
        return _D(y, 12, 31)
    return _D(y, m + 1, 1) - _ONE


def _add_months(y, m, k):
    idx = y * 12 + (m - 1) + k
    return idx // 12, idx % 12 + 1


def _days(a, b):
    out = []
    d = a
    while d <= b:
        out.append(d)
        d += _ONE
    return out


_DATA_DAYS = _days(DATA_START, DATA_END)
_BROAD_DAYS = _days(_D(2023, 1, 1), _D(2027, 12, 31))

_MONTH_ENDS = []
_y, _m = 2023, 11
while (_y, _m) <= (2026, 9):
    _MONTH_ENDS.append(_month_end(_y, _m))
    _y, _m = _add_months(_y, _m, 1)

_CAL_UNITS = []
for _y in range(2022, 2029):
    _CAL_UNITS.append((_D(_y, 1, 1), _D(_y, 12, 31)))
    for _q in range(4):
        _CAL_UNITS.append((_D(_y, 3 * _q + 1, 1), _month_end(_y, 3 * _q + 3)))
    for _m in range(1, 13):
        _CAL_UNITS.append((_D(_y, _m, 1), _month_end(_y, _m)))

_FY_START = {2024: _D(2023, 10, 29), 2025: _D(2024, 11, 3), 2026: _D(2025, 11, 2),
             2027: _D(2026, 11, 1), 2028: _D(2027, 10, 31)}
_FISCAL_UNITS = []
for _fy in range(2024, 2028):
    _start = _FY_START[_fy]
    _FISCAL_UNITS.append((_start, _FY_START[_fy + 1] - _ONE))
    _weeks = [4, 4, 5] * 4
    if _fy == 2024:
        _weeks[11] += 1
    _periods = []
    _cur = _start
    for _w in _weeks:
        _end = _cur + _dt.timedelta(days=7 * _w - 1)
        _periods.append((_cur, _end))
        _cur = _end + _ONE
    _FISCAL_UNITS.extend(_periods)
    for _q in range(4):
        _FISCAL_UNITS.append((_periods[3 * _q][0], _periods[3 * _q + 2][1]))

_DATA_FISCAL_YEARS = (2024, 2025, 2026)


def _clip(iv):
    a = max(iv[0], DATA_START)
    b = min(iv[1], DATA_END)
    if a > b:
        return None
    return (a, b)


def _same_period(iv, unit):
    if iv == unit:
        return True
    a = _clip(iv)
    b = _clip(unit)
    return a is not None and a == b


def _is_calendar_unit(iv, kinds=("month", "quarter", "year")):
    for u in _CAL_UNITS:
        span = (u[1] - u[0]).days
        if span <= 31:
            k = "month"
        elif span <= 92:
            k = "quarter"
        else:
            k = "year"
        if k in kinds and _same_period(iv, u):
            return True
    return False


def _is_fiscal_unit(iv):
    if _is_calendar_unit(iv):
        return False
    return any(_same_period(iv, u) for u in _FISCAL_UNITS)


# ---------------------------------------------------------------------------
# Dates
# ---------------------------------------------------------------------------
_DATE_RE = _re.compile(r"^\s*(\d{4})-(\d{1,2})-(\d{1,2})")


def _pdate(v):
    if isinstance(v, _dt.datetime):
        return v.date()
    if isinstance(v, _dt.date):
        return v
    if v is None:
        return None
    m = _DATE_RE.match(str(v))
    if not m:
        return None
    try:
        return _D(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _shift(t, n, unit):
    if unit == "day":
        return t + _dt.timedelta(days=n)
    if unit == "week":
        return t + _dt.timedelta(days=7 * n)
    months = n * {"month": 1, "quarter": 3, "year": 12}[unit]
    y, m = _add_months(t.year, t.month, months)
    return _D(y, m, min(t.day, _month_end(y, m).day))


def _unit_range(t, unit):
    if unit == "day":
        return (t, t)
    if unit == "week":
        s = t - _dt.timedelta(days=t.weekday())
        return (s, s + _dt.timedelta(days=6))
    if unit == "month":
        return (_D(t.year, t.month, 1), _month_end(t.year, t.month))
    if unit == "quarter":
        q = (t.month - 1) // 3
        return (_D(t.year, 3 * q + 1, 1), _month_end(t.year, 3 * q + 3))
    return (_D(t.year, 1, 1), _D(t.year, 12, 31))


def _point(s, today):
    d = _pdate(s)
    if d:
        return d
    s = str(s).strip().lower()
    if s in ("now", "today"):
        return today
    if s == "yesterday":
        return today - _ONE
    if s == "tomorrow":
        return today + _ONE
    m = _re.match(r"^(\d+)\s+(day|week|month|quarter|year)s?\s+(ago|from now)$", s)
    if m:
        n = int(m.group(1))
        return _shift(today, -n if m.group(3) == "ago" else n, m.group(2))
    return None


def _relative(s, today=None):
    """Resolve a Cube relative date range string to (from, to), or None."""
    today = today or _D.today()
    d = _pdate(s)
    if d:
        return (d, d)
    s = str(s).strip().lower()
    if s in ("today", "now"):
        return (today, today)
    if s == "yesterday":
        return (today - _ONE, today - _ONE)
    m = _re.match(r"^(this|last|previous|next)\s+(day|week|month|quarter|year)$", s)
    if m:
        off = {"this": 0, "last": -1, "previous": -1, "next": 1}[m.group(1)]
        return _unit_range(_shift(today, off, m.group(2)), m.group(2))
    m = _re.match(r"^(last|next)\s+(\d+)\s+(day|week|month|quarter|year)s?$", s)
    if m:
        n = int(m.group(2))
        if m.group(1) == "last":
            return (_shift(today, -n, m.group(3)), today)
        return (today, _shift(today, n, m.group(3)))
    m = _re.match(r"^from\s+(.+?)\s+to\s+(.+)$", s)
    if m:
        a = _point(m.group(1), today)
        b = _point(m.group(2), today)
        if a and b:
            return (a, b)
    return None


def _range_of(dr):
    """dateRange -> ((from, to), unknown_flag)."""
    if dr is None:
        return None, False
    if isinstance(dr, (list, tuple)):
        if len(dr) == 0:
            return None, False
        if len(dr) == 1:
            r = _relative(dr[0])
            return (r, False) if r else (None, True)
        a = _pdate(dr[0])
        if a is None:
            r = _relative(dr[0])
            a = r[0] if r else None
        b = _pdate(dr[1])
        if b is None:
            r = _relative(dr[1])
            b = r[1] if r else None
        if a and b:
            return (a, b), False
        return None, True
    if isinstance(dr, str):
        r = _relative(dr)
        return (r, False) if r else (None, True)
    return None, True


def _between(a, b):
    return lambda d, a=a, b=b: a <= d <= b


def _as_list(v):
    if v is None:
        return []
    if isinstance(v, (list, tuple)):
        return list(v)
    return [v]


def _filter_time_pred(f):
    """Time filter -> (predicate on a date or None, unknown_flag)."""
    op = str(f.get("operator") or "")
    vals = _as_list(f.get("values"))
    if op in ("set", "notSet"):
        return None, False
    if op in ("inDateRange", "notInDateRange"):
        rng, unk = _range_of(vals)
        if rng is None:
            return None, True
        a, b = rng
        if op == "inDateRange":
            return _between(a, b), False
        return (lambda d, a=a, b=b: not (a <= d <= b)), False
    ds = [d for d in (_pdate(v) for v in vals) if d is not None]
    if not ds:
        return None, True
    x = ds[0]
    if op in ("beforeDate", "lt"):
        return (lambda d, x=x: d < x), False
    if op in ("beforeOrOnDate", "lte"):
        return (lambda d, x=x: d <= x), False
    if op in ("afterDate", "gt"):
        return (lambda d, x=x: d > x), False
    if op in ("afterOrOnDate", "gte"):
        return (lambda d, x=x: d >= x), False
    if op in ("equals", "in"):
        s = set(ds)
        return (lambda d, s=s: d in s), False
    if op in ("notEquals", "notIn"):
        s = set(ds)
        return (lambda d, s=s: d not in s), False
    return None, True


def _fy_pred(f):
    op = str(f.get("operator") or "")
    ys = []
    for v in _as_list(f.get("values")):
        try:
            ys.append(int(float(str(v).strip().upper().replace("FY", ""))))
        except ValueError:
            pass
    if not ys or op in ("set", "notSet"):
        return None
    s = set(ys)
    x = ys[0]
    if op in ("equals", "in"):
        return lambda y, s=s: y in s
    if op in ("notEquals", "notIn"):
        return lambda y, s=s: y not in s
    if op == "gt":
        return lambda y, x=x: y > x
    if op == "gte":
        return lambda y, x=x: y >= x
    if op == "lt":
        return lambda y, x=x: y < x
    if op == "lte":
        return lambda y, x=x: y <= x
    return None


def _interval(preds):
    """Days in a broad window that pass every predicate -> (from, to), 'empty', 'gappy' or None."""
    if not preds:
        return None
    days = [d for d in _BROAD_DAYS if all(p(d) for p in preds)]
    if not days:
        return "empty"
    if (days[-1] - days[0]).days + 1 != len(days):
        return "gappy"
    return (days[0], days[-1])


# ---------------------------------------------------------------------------
# Members
# ---------------------------------------------------------------------------


class _Index(object):
    def __init__(self, meta):
        self.measures = dict(MEASURE_METRIC)
        self.time_members = set(_TIME_MEMBERS)
        self.meta_measures = set()
        cubes = meta.get("cubes") if isinstance(meta, dict) else None
        for c in cubes or []:
            if not isinstance(c, dict):
                continue
            for m in c.get("measures") or []:
                n = m.get("name") if isinstance(m, dict) else None
                if not n:
                    continue
                self.meta_measures.add(n)
                if n not in self.measures:
                    mm = _MEASURE_RE.search(n)
                    if mm:
                        self.measures[n] = "M" + mm.group(1)
            for d in c.get("dimensions") or []:
                if isinstance(d, dict) and d.get("type") == "time" and d.get("name"):
                    self.time_members.add(d["name"])

    def is_measure(self, member):
        if member in self.measures or member in self.meta_measures:
            return True
        if member in _DIM_KIND:
            return False
        return bool(_MEASURE_RE.search(member))

    def metric(self, member):
        if member in self.measures:
            return self.measures[member]
        mm = _MEASURE_RE.search(member)
        return "M" + mm.group(1) if mm else None

    def kind(self, member):
        if member in _DIM_KIND:
            return _DIM_KIND[member]
        if member in self.time_members:
            return "time"
        suffix = member.split(".")[-1]
        if suffix in _TIME_SUFFIXES:
            return "time"
        return _SUFFIX_KIND.get(suffix, "unknown")


def _is_personal(member):
    parts = str(member).lower().split(".")
    suffix = parts[-1]
    cube = parts[0] if len(parts) > 1 else ""
    if "gender" in suffix:
        return True
    if suffix == "full_name" and "officer" in cube:
        return False
    if "birth_date" in suffix or "street_line" in suffix:
        return True
    return suffix in _PERSONAL


def _flatten(filters, in_or=False, out=None):
    if out is None:
        out = []
    if isinstance(filters, dict):
        filters = [filters]
    for f in filters or []:
        if not isinstance(f, dict):
            continue
        if "or" in f:
            _flatten(f.get("or"), True, out)
        if "and" in f:
            _flatten(f.get("and"), in_or, out)
        if "member" in f or "dimension" in f:
            out.append((f, in_or))
    return out


def _order_members(order):
    if isinstance(order, dict):
        return [k for k in order.keys() if isinstance(k, str)]
    out = []
    for o in _as_list(order):
        if isinstance(o, (list, tuple)) and o and isinstance(o[0], str):
            out.append(o[0])
        elif isinstance(o, dict) and isinstance(o.get("id"), str):
            out.append(o["id"])
    return out


def _deny(rule, kind, reason):
    return {"allow": False, "rule": rule, "kind": kind, "reason": reason}


# ---------------------------------------------------------------------------
# Per-metric checks
# ---------------------------------------------------------------------------


def _check_dims(metric, dim_members):
    allowed = ALLOWED_DIMS.get(metric, set())
    forbidden = FORBIDDEN_DIMS.get(metric, {})
    for member, kind in dim_members:
        if kind == "time":
            continue
        if kind == "fiscal_week":
            return _deny("R7", "not_defined", "Fiscal week is not a reporting grain (%s)." % member)
        if kind == "fiscal":
            if metric in R6_METRICS:
                return _deny("R6", "forbidden", "%s is not reported by fiscal period, fiscal quarter or fiscal year (%s)." % (metric, member))
            if metric == M55:
                return _deny("M55", "not_defined", "M55 is defined by calendar month only; fiscal grains are not defined (%s)." % member)
            continue
        if kind in forbidden:
            rule, why = forbidden[kind]
            return _deny(rule, "forbidden", "%s %s (%s)" % (metric, why, member))
        if kind not in allowed:
            return _deny(metric, "not_defined", "%s has no breakdown or filter by %s in the manual's metric catalog (%s)." % (metric, kind.replace("_", " "), member))
    return None


def _check_time(metric, grans, preds, unknown):
    if metric in R6_METRICS and not unknown:
        iv = _interval(preds)
        if isinstance(iv, tuple) and _is_fiscal_unit(iv):
            return _deny("R6", "forbidden", "%s is not reported by fiscal period, quarter or year; the date range %s to %s selects a fiscal period." % (metric, iv[0], iv[1]))

    if metric in SNAPSHOT:
        if grans & {"day", "month"}:
            return None
        if unknown:
            return None
        n = sum(1 for d in _MONTH_ENDS if all(p(d) for p in preds))
        if n > 1:
            return _deny("R5", "forbidden", "%s is a balance snapshot: report it as of one snapshot date or per month-end; never add across %d snapshot dates or group by calendar quarter or year without picking one date." % (metric, n))
        return None

    if metric in R13_METRICS:
        if "day" in grans:
            return _deny("R13", "forbidden", "%s is reported only by calendar month, quarter or year; day is forbidden." % metric)
        if grans:
            return None
        if unknown:
            return None
        iv = _interval(preds)
        if isinstance(iv, tuple) and _is_calendar_unit(iv):
            return None
        return _deny("R13", "forbidden", "%s is reported only by calendar month, quarter or year; pick one such period or group by month, quarter or year." % metric)

    if metric in INCOME:
        if "day" in grans:
            return _deny(metric, "not_defined", "%s is defined by calendar month, quarter or year; day is not defined." % metric)
        return None

    if metric == M55:
        if grans:
            if grans == {"month"}:
                return None
            return _deny("M55", "not_defined", "M55 is defined by calendar month only; grain %s is not defined." % ", ".join(sorted(grans)))
        if unknown:
            return None
        iv = _interval(preds)
        if isinstance(iv, tuple) and _is_calendar_unit(iv, ("month",)):
            return None
        return _deny("M55", "not_defined", "M55 is defined by calendar month only; group by month or pick one calendar month.")

    return None  # flow metrics: day, calendar month, quarter, year and fiscal grains are allowed


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def check(query, meta=None):
    try:
        return _check(query if isinstance(query, dict) else {}, meta if isinstance(meta, dict) else {})
    except Exception as e:  # fail closed
        return _deny("guard", "not_defined", "The guard could not read this query (%s: %s)." % (type(e).__name__, e))


def _check(query, meta):
    idx = _Index(meta)
    measures = [m for m in _as_list(query.get("measures")) if isinstance(m, str)]
    dims = [d for d in _as_list(query.get("dimensions")) if isinstance(d, str)]
    tds = [t for t in _as_list(query.get("timeDimensions")) if isinstance(t, dict)]
    flat = _flatten(query.get("filters"))
    segs = [s for s in _as_list(query.get("segments")) if isinstance(s, str)]

    # R16: personal columns, gender
    members = list(measures) + list(dims)
    members += [t.get("dimension") for t in tds if isinstance(t.get("dimension"), str)]
    for f, _ in flat:
        m = f.get("member") or f.get("dimension")
        if isinstance(m, str):
            members.append(m)
    members += segs + _order_members(query.get("order"))
    for m in members:
        if _is_personal(m):
            return _deny("R16", "forbidden", "Personal columns are never returned and gender is never used in any metric, filter or breakdown (%s)." % m)

    metric_members = list(measures)
    dim_members = []
    grans = set()
    preds = []
    unknown = False
    fy_preds = []

    for d in dims:
        k = idx.kind(d)
        if k == "time":
            grans.add("day")
        else:
            dim_members.append((d, k))

    for f, in_or in flat:
        m = f.get("member") or f.get("dimension")
        if not isinstance(m, str):
            continue
        if idx.is_measure(m):
            metric_members.append(m)
            continue
        k = idx.kind(m)
        if k == "time":
            if in_or:
                unknown = True
                continue
            p, u = _filter_time_pred(f)
            if p is not None:
                preds.append(p)
            unknown = unknown or u
            continue
        dim_members.append((m, k))
        if k == "fiscal" and m.endswith("fiscal_year") and not in_or:
            p = _fy_pred(f)
            if p is not None:
                fy_preds.append(p)

    compare = None
    for td in tds:
        g = td.get("granularity")
        if g:
            grans.add(str(g).lower())
        dim = td.get("dimension")
        if isinstance(dim, str) and idx.kind(dim) == "fiscal_week":
            dim_members.append((dim, "fiscal_week"))
        if td.get("compareDateRange"):
            compare = _as_list(td.get("compareDateRange"))
        dr = td.get("dateRange")
        if dr is not None and dr != []:
            rng, u = _range_of(dr)
            if rng:
                preds.append(_between(*rng))
            else:
                unknown = unknown or u

    variants = [(preds, unknown)]
    if compare:
        variants = []
        for r in compare:
            rng, u = _range_of(r)
            variants.append((preds + ([_between(*rng)] if rng else []), unknown or u))

    # R4: a period entirely before 2023-11-01 or entirely after 2026-09-30 is refused
    for vp, _ in variants:
        for p in vp:
            if not any(p(d) for d in _DATA_DAYS):
                return _deny("R4", "forbidden", "The period asked lies entirely outside the data (events and snapshots exist only from 2023-11-01 to 2026-09-30).")
    for p in fy_preds:
        if not any(p(y) for y in _DATA_FISCAL_YEARS):
            return _deny("R4", "forbidden", "The fiscal year asked lies entirely outside the data (2023-11-01 to 2026-09-30; FY2024 to FY2026 only).")

    # Metrics
    metrics = []
    for m in metric_members:
        met = idx.metric(m)
        if met is None:
            return _deny("catalog", "not_defined", "%s is not a measure of the bank's metric catalog." % m)
        if met not in ALLOWED_DIMS:
            return _deny("catalog", "not_defined", "%s (%s) is not in the bank's metric catalog (M01 to M60)." % (m, met))
        if met not in metrics:
            metrics.append(met)
    if not metrics:
        return {"allow": True}
    metrics.sort(key=lambda x: int(x[1:]))

    # Grains common to every metric
    bad = grans - {"day", "week", "month", "quarter", "year"}
    if bad:
        return _deny("R7", "not_defined", "Granularity %s is not a reporting grain; use day, calendar month, quarter or year as the metric allows." % ", ".join(sorted(bad)))
    if "week" in grans:
        return _deny("R7", "not_defined", "Week is not a reporting grain (fiscal week is not a grain under R7; calendar week is not among the manual's grains).")

    for met in metrics:
        r = _check_dims(met, dim_members)
        if r:
            return r
        for vp, vu in variants:
            r = _check_time(met, grans, vp, vu)
            if r:
                return r
    return {"allow": True}
