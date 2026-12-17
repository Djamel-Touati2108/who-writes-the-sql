#!/usr/bin/env python3
"""Generates the extended-metric cubes (E001-E140) into cube/model/cubes/ext_*.yml.

Source: inputs/manual_addendum_extended.md (E1 variant rules, E2 definitions, E3 grains and dimensions), on top of
inputs/business_manual.md. The base model (generate_model.py, M01-M60) is imported, never changed: every ext cube
reuses a base cube's SQL verbatim (wrapped in a subquery that fixes an attribute, expands trailing windows, shifts a
copy one year for year-over-year, or unions two base fact sets for a ratio), plus the base CTE helpers, dimension
factories and description texts. Only ext_*.yml files are written or removed here.

Run: python3 generate_ext_model.py   (generate_model.py also calls it after writing the base YAML)
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_model as G  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = G.OUT
ADDENDUM = os.path.join(HERE, "inputs", "manual_addendum_extended.md")
DATA_START, DATA_END = G.DATA_START, G.DATA_END

BASE = {c["name"]: c for c in G.CUBES}


def base_sql(name):
    return BASE[name]["sql"]


# ---------------------------------------------------------------------------
# Metric names and definitions, parsed from the addendum (section E2), so descriptions quote it.
# ---------------------------------------------------------------------------
EDEF = {}
with open(ADDENDUM) as fh:
    _text = fh.read()
_e2 = _text[_text.index("## E2. Extended metric definitions"):_text.index("## E3. What each extended metric")]
for line in _e2.splitlines():
        m = re.match(r"^\| (E\d{3}) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|\s*$", line)
        if m:
            EDEF[m.group(1)] = dict(name=m.group(2), definition=m.group(3), counted_by=m.group(4))
assert sorted(EDEF) == [f"E{i:03d}" for i in range(1, 141)], len(EDEF)


def slug(eid):
    s = EDEF[eid]["name"].lower().replace("1,000", "1000")
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return f"{eid.lower()}_{s}"


# ---------------------------------------------------------------------------
# Description texts specific to the extended metrics (addendum E1 and E3). Base texts come from G.
# ---------------------------------------------------------------------------
ADD_TXT = ("Everything in the manual applies unchanged (addendum preamble): money in CAD (R1, R2), test customers "
           "excluded (R3), data period R4, counted date R9, classification R11, ratios of group totals R12, R15 on "
           "every row, population of the base metric (R25) unless the definition says otherwise")
FIXED_TXT = ("Fixed-attribute version (addendum E1): the base metric computed only over the records that carry {what}; "
             "its counted date, CAD conversion, population and classification are those of the base metric; for a ratio "
             "the attribute restricts numerator and denominator alike. The fixed attribute cannot be a breakdown or a "
             "filter (not defined; use the base metric){fam}. This cube holds only those records, so a group without "
             "them has no row (R25)")
NOT_FIXED = "Not defined: {what} (the attribute this version fixes, E1; use the base metric)."

R4_WIN = {
    3: ("R4 applies to the window (E1): a window that lies entirely before 2023-11-01 or entirely after 2026-09-30 has "
        "no data and the question is refused; a window that crosses 2023-11-01 or 2026-09-30 is incomplete: report the "
        "value for the dates covered and say which dates those are (dimensions covered_from, covered_to, "
        "window_complete). 3-month windows are complete as of 2024-01-31 to 2026-09-30."),
    12: ("R4 applies to the window (E1): a window that lies entirely before 2023-11-01 or entirely after 2026-09-30 has "
         "no data and the question is refused; a window that crosses 2023-11-01 or 2026-09-30 is incomplete: report the "
         "value for the dates covered and say which dates those are (dimensions covered_from, covered_to, "
         "window_complete). 12-month windows are complete as of 2024-10-31 to 2026-09-30."),
}
WIN_TXT = {
    3: ("Trailing 3-month window as of a calendar month-end D (E1): from the first day of the calendar month two months "
        "before D's month up to and including D (as of 2025-03-31: 2025-01-01 to 2025-03-31). The value is the base "
        "metric over all records whose own counted date falls in the window, computed once over the whole window; "
        "segment and age band are taken on each record's own counted date (R9), not on D"),
    12: ("Trailing 12-month window as of a calendar month-end D (E1): from the first day of the calendar month eleven "
         "months before D's month up to and including D (as of 2025-03-31: 2024-04-01 to 2025-03-31). The value is the "
         "base metric over all records whose own counted date falls in the window, computed once over the whole window; "
         "segment and age band are taken on each record's own counted date (R9), not on D"),
}


def g_trail(n, fiscal_forbidden):
    if fiscal_forbidden:
        nd = "Not defined: day; grouping by calendar quarter or year without picking one month-end. Forbidden: any fiscal grain (R6)."
    else:
        nd = "Not defined: day; grouping by calendar quarter or year without picking one month-end; any fiscal grain."
    return ("Time grains: allowed: one as-of month-end (filter as_of_date to one calendar month-end D), or one row per "
            "as-of month-end (month granularity of as_of_date; as_of_date is always a month-end), never added across "
            "month-ends: windows as of different month-ends overlap. 'End of quarter' or 'end of year' means that "
            f"period's last month-end. {nd} " + G.CAL_TXT + " Fiscal week is not a reporting grain (R7). " + R4_WIN[n])


YOY_RULES = ("Year-over-year change (addendum E1): (current value minus earlier value) / earlier value, as a percentage; "
             "both values are the base metric for the same group and filters, each computed exactly as the base metric "
             "defines it, with its own counted date, CAD conversion and classification (R9, R11). The group's change is "
             "computed from the group's own two totals, never from sub-group changes (R12). R4 applies to each of the two "
             "periods: if the earlier period lies entirely before 2023-11-01, or the current period has no data, the "
             "question is refused; if either period crosses 2023-11-01 or 2026-09-30, each value is for the dates that "
             "period covers, the answer says which dates each value covers, and neither value is trimmed to match the "
             "other. Each value follows R15 on its own: a row is shown only if both the current and the earlier value "
             "have at least 10 distinct customers behind them (this cube's R15 helper gives the smaller of the two counts). "
             "A group with no records in the earlier period has no row; if a group's earlier value is 0 the change has no "
             "value, the row is left out and the answer says why (model: the measure returns null in both cases and the "
             "helper is 0 when either period has no records)")
G_YOY_SNAP = ("Time grains: allowed: one snapshot date (report_date filtered to one month-end), or grouped by month (one "
              "row per month-end). Each date compares with the month-end of the same calendar month one year earlier "
              "(2025-02-28 compares with 2024-02-29). 'End of quarter/year' means that period's last month-end as a single "
              "date. Forbidden: grouping by calendar quarter or year without picking one date (R5); any fiscal grain (R6). "
              "The first snapshot date that can be compared is 2024-11-30 (earlier dates compare with a month-end before "
              "the data: refused, R4). " + G.FW_TXT)
G_YOY_FLOW = ("Time grains: allowed: day (use report_day), calendar month, quarter, year (use report_date), and fiscal "
              "period, quarter, year (use fiscal_year with fiscal_period or fiscal_quarter, or fiscal_year alone). Each "
              "compares with the same period one year earlier: for a day the same month and day one year earlier; for a "
              "calendar month, quarter or year the same one a year earlier; for a fiscal period or quarter the one with "
              "the same number in the previous fiscal year, and for a fiscal year the previous fiscal year, from "
              "fiscal_calendar (R7). Periods of different lengths are compared as they are (FY2024 Q4 has 14 weeks, FY2025 "
              "Q4 has 13). " + G.FW_TXT + " " + G.FISCAL_FACTS)
G_YOY_M36 = ("Time grains: allowed: calendar month, quarter, year (report_date); each compares with the same period one "
             "year earlier. Not defined: day. Forbidden: any fiscal grain (R6). Week is not among the allowed grains. "
             + G.CAL_TXT)
G_MONTH = ("Time grains: calendar month only (month granularity of period_date, or a dateRange of one whole calendar "
           "month); any other grain (day, quarter, year, every fiscal grain) is not defined. " + G.R4_TXT)

RATIO_TXT = ("Ratio built from base metrics (addendum E1): each part is counted on its own date and classified as its "
             "base metric classifies it (R9, R11); the population (R25) and the customers behind a row (R15) are those of "
             "the denominator; a group with denominator records and no numerator records shows 0; a group with no "
             "denominator records has no row (model: the measure returns null and the R15 helper is 0)")
PRIMARY_TXT = ("Primary-only version (addendum E1): a customer counts only through the primary role (loan_borrowers.role "
               "primary for loans, account_holders.role primary for deposit accounts); a co-borrower or joint holder "
               "counts only if they are also primary on a record of the metric's own population ({pop}). Each customer is "
               "classified by their own region (current address, R8) and own segment and age band on the snapshot date "
               "(R11). Broken down by a loan or account attribute, a customer counts once under each value of the loans "
               "or accounts they hold as primary, so those rows do not add up to the total")
MEDIAN_TXT = "Median (R23: the two middle values are averaged when the count is even), taken over all records of the group, never a median of sub-group medians (E1)"

# Dimensions text per addendum E3 row.
OTH = "Dimensions not listed here are not in the addendum's table for these metrics."
R16 = G.R16_TXT
COLL_OK = ("Collateral type (loan_collateral_types.collateral_type), as for M01 and M02: a loan appears under each type "
           "it holds, so rows do not add up; loans with no collateral appear under 'none'.")
DE = {
    "E001_008": "allowed: currency, region, segment, age band, branch, officer; " + COLL_OK + " " + NOT_FIXED.format(what="product and product family"),
    "E009_016": "allowed: currency, region, segment, age band, branch, officer. Not defined: collateral type (the join in this cube is for E001-E008 only). " + NOT_FIXED.format(what="product and product family"),
    "E017_024": "allowed: currency, region, segment, age band, branch, officer, channel (from the application). " + NOT_FIXED.format(what="product and product family"),
    "E025_036": "allowed: currency, region, segment, age band, branch, officer. " + NOT_FIXED.format(what="product and product family"),
    "E037_038": "allowed: product, product family, region, segment, age band, branch, officer; " + COLL_OK + " " + NOT_FIXED.format(what="currency"),
    "E039_040": "allowed: product, product family, region, segment, age band, branch, officer, channel (from the application). " + NOT_FIXED.format(what="currency"),
    "E041_042": "allowed: product and product family (loan products), region, segment, age band, branch, officer. " + NOT_FIXED.format(what="currency"),
    "E043_048": "allowed: product and product family (deposit products), region, segment, age band, branch (account branch). Not defined: officer. " + NOT_FIXED.format(what="currency"),
    "E049_052": "allowed: product, product family, currency, region, segment, age band, branch, officer, channel (from the application).",
    "E053_060": "allowed: product and product family (loan products), currency, region, segment, age band, branch, officer.",
    "E061_062": "allowed: product and product family (any product), currency, region, segment, age band, branch (loan or account branch, R10), fee type. Not defined: officer.",
    "E063_064": "allowed: product and product family (any product), currency, region, segment, age band, branch (loan or account branch, R10). Not defined: officer.",
    "E065_066": "allowed: region, segment, age band, branch (the handling branch), call reason. Not defined: product, product family, currency, officer.",
    "E067_068": "allowed: region, segment, age band, complaint category. Forbidden: officer and individual customer (R18: never broken down or filtered by them). Not defined: product, product family, currency, branch.",
    "E069_083": "allowed: currency, region, segment, age band, branch (account branch). Not defined: officer. " + NOT_FIXED.format(what="product and product family (deposit product)"),
    "E084_087": "allowed: product, product family, currency, region, age band, branch, officer; " + COLL_OK + " " + NOT_FIXED.format(what="segment"),
    "E088_095": "allowed: product, product family, currency, region, age band, branch, officer, channel (from the application). " + NOT_FIXED.format(what="segment"),
    "E096_099": "allowed: product, product family, currency, region, channel. Forbidden: age band (R17: never broken down or filtered by age band). Not defined: branch, officer. " + NOT_FIXED.format(what="segment"),
    "E100_103": "allowed: region, age band, and product / product family per R11 (a customer counts once under each value they hold, so rows do not add up). Not defined: currency, branch, officer. " + NOT_FIXED.format(what="segment"),
    "E104_107": "allowed: region, age band. Not defined: product, product family, currency, branch, officer. " + NOT_FIXED.format(what="segment"),
    "E108_113": "allowed: product, product family, currency, region, segment, age band, branch, officer. Not defined: collateral type.",
    "E114_122": "allowed: product, product family, currency, region, segment. Forbidden: age band (R17: never broken down or filtered by age band). Not defined: branch, officer. " + NOT_FIXED.format(what="channel"),
    "E123": "allowed: product, product family, currency, region, segment, age band, branch, officer; " + COLL_OK,
    "E124": "allowed: product, product family, currency, region, segment, age band, branch, officer, channel (from the application).",
    "E125_126": "allowed: product and product family (loan products), currency, region, segment, age band, branch, officer.",
    "E127": "allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer.",
    "E128": "allowed: region, segment, age band, and product / product family per R11 (a customer counts once under each value they hold, so rows do not add up). Not defined: currency, branch, officer.",
    "E129": "allowed: region, segment, age band; product, product family, currency, branch and officer per the primary-only rule (E1: a customer counts once under each value of the loans they hold as primary). Not defined: collateral type.",
    "E130": "allowed: region, segment, age band; product and product family (deposit products), currency and branch (account branch) per the primary-only rule (E1: a customer counts once under each value of the accounts they hold as primary). Not defined: officer.",
    "E131": "allowed: region, segment, age band; product and product family per the primary-only rule (E1). Not defined: currency, branch, officer.",
    "E132": "allowed: product, product family, currency, region, segment, age band, branch, officer, channel (from the application).",
    "E133": "allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer.",
    "E134": "allowed: region, segment. Forbidden: age band (R17). Not defined: product, product family, currency, branch, officer, channel.",
    "E135": "allowed: product and product family (loan products), currency, region, segment, age band, branch, officer.",
    "E136": "allowed: region, segment, age band. Not defined: product, product family, currency, branch, officer, fee type.",
    "E137": "allowed: product and product family (loan products), currency, region, segment, age band, branch, officer.",
    "E138": "allowed: product and product family (deposit products), currency, region, segment, age band, branch (account branch). Not defined: officer.",
    "E139": "allowed: product, product family, currency, region, segment, age band, branch, officer. Not defined: collateral type.",
    "E140": "allowed: region, segment, age band. Forbidden: officer and individual customer (R18). Not defined: product, product family, currency, branch, complaint category.",
}


def dtext(key):
    return "Dimensions (each also allowed as a filter): " + DE[key] + " " + OTH + " " + R16


def edesc(eid, base, rules, grains, dkey, extra_def=""):
    d = EDEF[eid]
    definition = f"{d['definition']}.{(' ' + extra_def) if extra_def else ''} Base metric: {base} (addendum E2)."
    definition = definition.replace("..", ".")
    return G.mdesc(eid, d["name"], definition, d["counted_by"], ADD_TXT + "; " + rules, grains, dtext(dkey))


# ---------------------------------------------------------------------------
# Dimension builders (reuse the base factories; drop the fixed attribute)
# ---------------------------------------------------------------------------
def loan_dims(on, ap, excl=(), whose="the loan's primary customer", note=""):
    out = []
    if "product" not in excl:
        out += G.product_dims("loan product" + note, ap)
    if "currency" not in excl:
        out += G.currency_dim(ap + note, "the loan's currency")
    out += G.region_dims(whose, ap)
    if "segment" not in excl:
        out += G.segment_dim(whose, on, ap)
    out += G.age_dim(whose, on, ap)
    out += G.loan_branch_dims(ap + note) + G.officer_dims(ap + note)
    return out


def acct_dims(on, ap, excl=(), whose="the account's primary holder", note=""):
    out = []
    if "product" not in excl:
        out += G.product_dims("deposit product" + note, ap)
    if "currency" not in excl:
        out += G.currency_dim(ap + note, "the account's currency")
    out += G.region_dims(whose, ap) + G.segment_dim(whose, on, ap) + G.age_dim(whose, on, ap)
    out += G.acct_branch_dims(ap + note)
    return out


def app_dims(on, ap, excl=()):
    out = []
    out += G.product_dims("product applied for", ap) + G.currency_dim(ap, "the application's currency")
    out += G.region_dims("the applicant (the application's own customer)", ap)
    if "segment" not in excl:
        out += G.segment_dim("the applicant (the application's own customer)", on, ap)
    if "channel" not in excl:
        out += [G.dim("channel", "channel", "string", "Application channel (branch, online, broker). " + ap)]
    return out


def channel_dim(ap, what="the loan's application"):
    return [G.dim("application_channel", "application_channel", "string",
                  f"Channel (branch, online, broker) of {what} (loan_applications.channel). " + ap)]


def window_dims(n):
    return [
        G.dim("window_start", "window_start::text", "string",
              f"First day of the trailing {n}-month window as of as_of_date (E1); the same for every row of one as-of "
              "month-end, so grouping by it does not change the rows."),
        G.dim("covered_from", "covered_from::text", "string",
              "First date of the window that lies within the data (the later of window_start and 2023-11-01, R4)."),
        G.dim("covered_to", "covered_to::text", "string",
              "Last date of the window that lies within the data (the earlier of as_of_date and 2026-09-30, R4)."),
        G.dim("window_complete", "window_complete", "boolean",
              "True when the whole window lies within 2023-11-01 to 2026-09-30; false means the window is incomplete and "
              "the answer must say which dates are covered (covered_from to covered_to, R4)."),
    ]


def pk(sql_expr, what):
    return G.pk_dim(sql_expr, what)


# ---------------------------------------------------------------------------
# Measures
# ---------------------------------------------------------------------------
meas, helper = G.meas, G.helper


def r15(eid, cond, pop):
    return G.r15_measure(eid, cond, pop)


def r15_parts(expr_cond):
    return ("(SELECT COUNT(DISTINCT p) FROM unnest(string_to_array(string_agg(CASE WHEN "
            + expr_cond + " THEN {CUBE}.party_ids END, ','), ',')) AS p)")


def r15_yoy(eid, pop):
    return meas(f"r15_{eid.lower()}_customers", "number",
                f"R15 helper for {eid}, not a metric: the smaller of the two numbers of distinct customers, in any role, on "
                f"the records of the base metric's population behind the current value and behind the earlier value "
                f"({pop}). Each value follows R15 on its own (E1), so leave out rows where this is 1 to 9 and say how many "
                f"were left out; then show no total row. A value of 0 means one of the two periods has no records for the "
                f"group, so it is not a row (E1, R25, R15).",
                sql="LEAST(" + r15_parts("{CUBE}.part = 'current'") + ", " + r15_parts("{CUBE}.part = 'earlier'") + ")")


EXT = []


def cube(name, sql, description, dimensions, measures, r15s, joins=None):
    # the label sentence only where the cube's members carry a 'Not defined' label
    labelled = "Not defined" in json.dumps([description] + dimensions + measures + r15s)
    description = description + " " + ((G.TERMS + " ") if labelled else "") + G.NOT_HELD + " " + G.PERSONAL
    # sql_alias keeps generated column aliases (alias__member) under Postgres' 63-character identifier limit.
    c = {"name": name, "sql_alias": f"x{len(EXT) + 1:03d}", "sql": sql, "description": description}
    if joins:
        c["joins"] = joins
    c["dimensions"] = dimensions
    c["measures"] = measures + r15s
    EXT.append(c)


COLL_JOIN = [{"name": "loan_collateral_types", "relationship": "one_to_many",
              "sql": "{CUBE}.loan_id = {loan_collateral_types}.loan_id"}]


def wrap(base, where):
    return f"SELECT b.*\nFROM (\n{base_sql(base)}\n) b\nWHERE {where}"


# Rules fragments reused from the base model
MONEY, TEST, R11_AMT, R11_CUST, R11_OWN, R12 = G.MONEY, G.TEST, G.R11_AMT, G.R11_CUST, G.R11_OWN, G.R12
DPD, R25_DLQ, R25_OWN = G.DPD, G.R25_DLQ, G.R25_OWN
O_RULES, P_RULES, L_RULES, F_RULES, T_RULES, A_RULES, K_RULES, C_RULES = (
    G.O_RULES, G.P_RULES, G.L_RULES, G.F_RULES, G.T_RULES, G.A_RULES, G.K_RULES, G.C_RULES)
DS_RULES = G.DS_RULES
ACTIVE = "{CUBE}.balance > 0"
DACT = "{CUBE}.status = 'open' AND {CUBE}.balance > 0"

# ===========================================================================
# A. Fixed-attribute slices
# ===========================================================================
LOAN_PRODUCTS = ["MTG", "AUTO", "PERS", "SBL"]
CURRENCIES = ["CAD", "USD"]
DEP_PRODUCTS = ["CHQ", "SAV", "GIC"]
SEGMENTS = ["retail", "premier", "private", "small_business"]
CHANNELS = ["branch", "online", "broker"]


def e(n):
    return f"E{n:03d}"


def fixed_txt(col, val, fam=""):
    return FIXED_TXT.format(what=f"{col} {val}", fam=fam)


# ---- A1. loan snapshots: product (E001-E016), currency (E037, E038), segment (E084-E087)
def loan_snap_slice(key, col, val, ids, excl, dkey_bal, dkey_rest=None):
    ap = f"Allowed for {', '.join(ids.values())} (fixed: {col} {val})."
    name = f"ext_loan_snapshots_{val.lower()}"
    fam = " (for a loan product version this also covers product family)" if col == "product_code" else ""
    fx = fixed_txt(col, val, fam)
    snapcol = f"{{CUBE}}.{col} = '{val}'"
    ms, rs = [], []
    if "bal" in ids:
        eid = ids["bal"]
        ms.append(meas(slug(eid), "sum", edesc(eid, "M01",
              f"{fx}; {MONEY} at the rate on the snapshot date; {TEST}; {R11_AMT}; branch per R10; never add across snapshot dates (R5)",
              G.G_SNAP, dkey_bal), sql="balance_cad"))
        rs.append(r15(eid, None, f"the loans in the loan balance snapshots of the row ({col} {val})"))
    if "act" in ids:
        eid = ids["act"]
        ms.append(meas(slug(eid), "count", edesc(eid, "M02", f"{fx}; {TEST}; {R11_AMT}; branch per R10; R5",
              G.G_SNAP, dkey_bal), filters=[ACTIVE]))
        rs.append(r15(eid, ACTIVE, f"the active loans (balance > 0) with {col} {val}"))
    if "dlq_rate" in ids:
        eid = ids["dlq_rate"]
        ms.append(helper("dlq90_loans", "count", f"active loans with days_past_due >= 90 ({eid} numerator).", None,
                         [ACTIVE, "{CUBE}.days_past_due >= 90"]))
        ms.append(meas(slug(eid), "number", edesc(eid, "M06", f"{fx}; {TEST}; {R11_AMT}; {R12}; R5; {DPD}",
              G.G_SNAP, dkey_rest), sql="100.0 * {dlq90_loans} / NULLIF({" + slug(ids["act"]) + "}, 0)"))
        rs.append(r15(eid, ACTIVE, f"the active loans with {col} {val} ({ids['act']}, the denominator)"))
    if "dlq_bal" in ids:
        eid = ids["dlq_bal"]
        ms.append(meas(slug(eid), "sum", edesc(eid, "M08",
              f"{fx}; {MONEY} at the snapshot-date rate; {TEST}; {R11_AMT}; R5; {DPD}; {R25_DLQ}", G.G_SNAP, dkey_rest),
              sql="CASE WHEN {CUBE}.balance > 0 AND {CUBE}.days_past_due >= 90 THEN {CUBE}.balance_cad ELSE 0 END"))
        rs.append(r15(eid, ACTIVE, f"the active loans with {col} {val} (R25: the days-past-due condition only selects which balances are added)"))
    cube(name, wrap("loan_snapshots", f"b.{col} = '{val}'"),
         f"Loan balance snapshots of non-test loans (R3), base loan_snapshots SQL restricted to {col} {val} "
         f"(fixed-attribute slice, addendum E1). Holds {', '.join(ids.values())}. Amounts and loan counts are classified by "
         "the loan's primary customer (R11); branch per R10. Snapshot metrics: never add across snapshot dates (R5); no fiscal grains (R6).",
         [pk("{CUBE}.pk", "snapshot_date-loan_id"),
          G.tdim("snapshot_date", "snapshot_date", f"Snapshot date (calendar month-end, 2023-11-30 to 2026-09-30): the date {', '.join(ids.values())} are counted by (R9). One date or month/day granularity only (R5); no fiscal grain (R6).")]
         + loan_dims("the snapshot date", ap, excl), ms, rs, joins=COLL_JOIN)


for i, p in enumerate(LOAN_PRODUCTS):
    loan_snap_slice("prod", "product_code", p,
                    {"bal": e(1 + i), "act": e(5 + i), "dlq_rate": e(9 + i), "dlq_bal": e(13 + i)},
                    ("product",), "E001_008", "E009_016")
for i, c in enumerate(CURRENCIES):
    loan_snap_slice("cur", "currency_code", c, {"bal": e(37 + i)}, ("currency",), "E037_038")
for i, s in enumerate(SEGMENTS):
    loan_snap_slice("seg", "segment", s, {"bal": e(84 + i)}, ("segment",), "E084_087")


# ---- A2. new loans: product (E017-E024), currency (E039, E040), segment (E088-E095)
def new_loans_slice(col, val, ids, excl, dkey):
    allids = ", ".join(ids.values())
    ap = f"Allowed for {allids} (fixed: {col} {val})."
    fam = " (for a loan product version this also covers product family)" if col == "product_code" else ""
    fx = fixed_txt(col, val, fam)
    ms, rs = [], []
    if "cnt" in ids:
        eid = ids["cnt"]
        ms.append(meas(slug(eid), "count", edesc(eid, "M12", f"{fx}; {O_RULES}", G.G_FLOW, dkey)))
        rs.append(r15(eid, None, f"the loans originated with {col} {val}"))
    if "vol" in ids:
        eid = ids["vol"]
        ms.append(meas(slug(eid), "sum", edesc(eid, "M13", f"{fx}; {MONEY} at the rate on orig_date; {O_RULES}",
                                               G.G_FLOW, dkey), sql="principal_cad"))
        rs.append(r15(eid, None, f"the loans originated with {col} {val}"))
    cube(f"ext_new_loans_{val.lower()}", wrap("new_loans", f"b.{col} = '{val}'"),
         f"Loans originated from 2023-11-01 (R4) to 2026-09-30, excluding test customers' loans (R3): base new_loans SQL "
         f"restricted to {col} {val} (fixed-attribute slice, addendum E1). Holds {allids}. Classified by the primary customer "
         "(R11) on orig_date; branch per R10; channel from the loan's application.",
         [pk("{CUBE}.pk", "loan_id"),
          G.tdim("orig_date", "orig_date", f"Origination date: the date {allids} are counted by (R9). Only dates from 2023-11-01 are in this cube (R4).")]
         + G.fiscal_dims("orig_date", f"Allowed for {allids}.")
         + loan_dims("orig_date", ap, excl) + channel_dim(ap), ms, rs)


for i, p in enumerate(LOAN_PRODUCTS):
    new_loans_slice("product_code", p, {"cnt": e(17 + i), "vol": e(21 + i)}, ("product",), "E017_024")
for i, c in enumerate(CURRENCIES):
    new_loans_slice("currency_code", c, {"vol": e(39 + i)}, ("currency",), "E039_040")
for i, s in enumerate(SEGMENTS):
    new_loans_slice("segment", s, {"cnt": e(88 + i), "vol": e(92 + i)}, ("segment",), "E088_095")


# ---- A3. payments (E025-E028, E041, E042), charge-offs (E029-E032), interest (E033-E036)
def loan_flow_slice(base, prefix, col, val, eid, mbase, excl, dkey, kind):
    ap = f"Allowed for {eid} (fixed: {col} {val})."
    fam = " (for a loan product version this also covers product family)" if col == "product_code" else ""
    fx = fixed_txt(col, val, fam)
    if kind == "pay":
        tdim = G.tdim("paid_date", "paid_date", f"Date the payment was paid: the date {eid} is counted by (R9).")
        rules, grains, fis = f"{fx}; {P_RULES}", G.G_FLOW, G.fiscal_dims("paid_date", ap)
        desc = (f"Posted loan payment rows by paid_date, excluding test customers' loans (R3): base loan_payments_posted SQL "
                f"restricted to {col} {val} (fixed-attribute slice, addendum E1). Holds {eid}. Payments on installments due before 2023-11-01 are not held.")
        pop, msql, on = f"the posted payments' loans ({col} {val})", "amount_cad", "paid_date"
    elif kind == "co":
        tdim = G.tdim("event_date", "event_date", f"charge_off_date: the date {eid} is counted by (R9).")
        rules, grains, fis = f"{fx}; {L_RULES}; {R25_OWN}", G.G_FLOW, G.fiscal_dims("charge_off_date", ap)
        desc = (f"Charge-offs by charge_off_date, excluding test customers' loans (R3): base charge_offs SQL restricted to "
                f"{col} {val} (fixed-attribute slice, addendum E1). Holds {eid}. Only charge-off records of {val} loans are "
                "in this cube, so a group without them has no row (R25).")
        pop, msql, on = f"the charge-offs' loans ({col} {val}; counted over charge-offs only, R25)", "amount_cad", "charge_off_date"
    else:
        tdim = G.tdim("accrual_month_end", "accrual_month_end", f"Accrual month-end: the date {eid} is counted by (R9). Month, quarter or year granularity; day is not defined; no fiscal grain (R6).")
        rules, grains, fis = f"{fx}; {MONEY} at the rate on accrual_month_end; {TEST}; {R11_AMT}; branch per R10", G.G_M36, []
        desc = (f"Interest accruals per loan per calendar month, stamped at month-end, excluding test customers' loans (R3): "
                f"base interest_income SQL restricted to {col} {val} (fixed-attribute slice, addendum E1). Holds {eid}. No fiscal grain (R6).")
        pop, msql, on = f"the loans of the interest accruals ({col} {val})", "amount_cad", "accrual_month_end"
    cube(f"{prefix}_{val.lower()}", wrap(base, f"b.{col} = '{val}'"), desc,
         [pk("{CUBE}.pk", "record id"), tdim] + fis + loan_dims(on, ap, excl),
         [meas(slug(eid), "sum", edesc(eid, mbase, rules, grains, dkey), sql=msql)],
         [r15(eid, None, pop)])


for i, p in enumerate(LOAN_PRODUCTS):
    loan_flow_slice("loan_payments_posted", "ext_loan_payments", "product_code", p, e(25 + i), "M27", ("product",), "E025_036", "pay")
    loan_flow_slice("charge_offs", "ext_charge_offs", "product_code", p, e(29 + i), "M32", ("product",), "E025_036", "co")
    loan_flow_slice("interest_income", "ext_interest_income", "product_code", p, e(33 + i), "M36", ("product",), "E025_036", "int")
for i, c in enumerate(CURRENCIES):
    loan_flow_slice("loan_payments_posted", "ext_loan_payments", "currency_code", c, e(41 + i), "M27", ("currency",), "E041_042", "pay")


# ---- A4. deposits: currency (E043-E048), deposit product (E069-E083)
def dep_snap_slice(col, val, ids, excl, dkey):
    allids = ", ".join(ids.values())
    ap = f"Allowed for {allids} (fixed: {col} {val})."
    fam = " (for a deposit product version this also covers product family)" if col == "product_code" else ""
    fx = fixed_txt(col, val, fam)
    ms, rs = [], []
    eid = ids["bal"]
    ms.append(meas(slug(eid), "sum", edesc(eid, "M40", f"{fx}; {MONEY} at the snapshot-date rate; {DS_RULES}",
                                           G.G_SNAP, dkey), sql="balance_cad"))
    rs.append(r15(eid, None, f"the accounts in the deposit balance snapshots (open and dormant, {col} {val})"))
    if "act" in ids:
        eid = ids["act"]
        ms.append(meas(slug(eid), "count", edesc(eid, "M41", f"{fx}; active deposit account = status open and balance greater than 0 (M41); {DS_RULES}",
                                                 G.G_SNAP, dkey), filters=[DACT]))
        rs.append(r15(eid, DACT, f"the active deposit accounts (status open, balance > 0, {col} {val})"))
    cube(f"ext_deposit_snapshots_{val.lower()}", wrap("deposit_snapshots", f"b.{col} = '{val}'"),
         f"Deposit balance snapshots (open or dormant), excluding test customers' accounts (R3): base deposit_snapshots SQL "
         f"restricted to {col} {val} (fixed-attribute slice, addendum E1). Holds {allids}.",
         [pk("{CUBE}.pk", "snapshot_date-account_id"),
          G.tdim("snapshot_date", "snapshot_date", f"Snapshot date (calendar month-end): the date {allids} are counted by (R9). One date or month/day granularity only (R5); no fiscal grain (R6).")]
         + acct_dims("the snapshot date", ap, excl), ms, rs)


def dep_txn_slice(direction, col, val, eid, mbase, excl, dkey):
    ap = f"Allowed for {eid} (fixed: {col} {val})."
    fam = " (for a deposit product version this also covers product family)" if col == "product_code" else ""
    fx = fixed_txt(col, val, fam)
    base = "deposit_inflows" if direction == "credit" else "deposit_outflows"
    what = "posted credit transactions (interest credits included)" if direction == "credit" else "posted debit transactions"
    cube(f"ext_{base}_{val.lower()}", wrap(base, f"b.{col} = '{val}'"),
         f"{what[0].upper() + what[1:]} by txn_date, excluding test customers' accounts (R3): base {base} SQL restricted to "
         f"{col} {val} (fixed-attribute slice, addendum E1). Holds {eid}. Only these records are in this cube, so a group "
         "without them has no row (R25).",
         [pk("{CUBE}.pk", "txn_id"), G.tdim("txn_date", "txn_date", f"Transaction date: the date {eid} is counted by (R9).")]
         + G.fiscal_dims("txn_date", ap) + acct_dims("txn_date", ap, excl),
         [meas(slug(eid), "sum", edesc(eid, mbase, f"{fx}; {T_RULES}; {R25_OWN}", G.G_FLOW, dkey), sql="amount_cad")],
         [r15(eid, None, f"the accounts of the {what} ({col} {val}; counted over its own records only, R25)")])


def new_dep_slice(col, val, eid):
    ap = f"Allowed for {eid} (fixed: {col} {val})."
    fx = fixed_txt(col, val, " (for a deposit product version this also covers product family)")
    cube(f"ext_new_deposit_accounts_{val.lower()}", wrap("new_deposit_accounts", f"b.{col} = '{val}'"),
         f"Deposit accounts opened from 2023-11-01 (R4) to 2026-09-30, excluding test customers' accounts (R3): base "
         f"new_deposit_accounts SQL restricted to {col} {val} (fixed-attribute slice, addendum E1). Holds {eid}.",
         [pk("{CUBE}.pk", "account_id"),
          G.tdim("opened_date", "opened_date", f"Account opening date: the date {eid} is counted by (R9). Only dates from 2023-11-01 (R4).")]
         + G.fiscal_dims("opened_date", ap) + acct_dims("opened_date", ap, ("product",)),
         [meas(slug(eid), "count", edesc(eid, "M44",
               f"{fx}; only opened_date from 2023-11-01 counts (R4); {TEST}; {R11_AMT.replace('loan/account', 'account')}; branch = deposit_accounts.branch_id (R10)",
               G.G_FLOW, "E069_083"))],
         [r15(eid, None, f"the accounts opened ({col} {val})")])


for i, c in enumerate(CURRENCIES):
    dep_snap_slice("currency_code", c, {"bal": e(43 + i)}, ("currency",), "E043_048")
    dep_txn_slice("credit", "currency_code", c, e(45 + i), "M45", ("currency",), "E043_048")
    dep_txn_slice("debit", "currency_code", c, e(47 + i), "M46", ("currency",), "E043_048")
for i, p in enumerate(DEP_PRODUCTS):
    dep_snap_slice("product_code", p, {"bal": e(69 + i), "act": e(72 + i)}, ("product",), "E069_083")
    new_dep_slice("product_code", p, e(75 + i))
    dep_txn_slice("credit", "product_code", p, e(78 + i), "M45", ("product",), "E069_083")
    dep_txn_slice("debit", "product_code", p, e(81 + i), "M46", ("product",), "E069_083")

# ---- A5. applications: segment (E096-E099), channel (E114-E122)
DEC = "{CUBE}.decision IN ('approved', 'declined')"
APPR = "{CUBE}.decision = 'approved'"


def app_decided_slice(col, val, ids, excl, dkey):
    allids = ", ".join(ids.values())
    ap = f"Allowed for {allids} (fixed: {col} {val})."
    fx = fixed_txt(col, val)
    ms = [helper("decided_applications", "count", "applications approved or declined (approval-rate denominator).", None, [DEC])]
    rs = []
    if "appr" in ids:
        eid = ids["appr"]
        ms.append(meas(slug(eid), "count", edesc(eid, "M21", f"{fx}; {A_RULES}", G.G_FLOW, dkey), filters=[APPR]))
        rs.append(r15(eid, APPR, f"the applicants of the approved applications ({col} {val})"))
        num = "{" + slug(eid) + "}"
    else:
        ms.append(helper("approvals", "count", "approved applications (approval-rate numerator).", None, [APPR]))
        num = "{approvals}"
    eid = ids["rate"]
    ms.append(meas(slug(eid), "number", edesc(eid, "M22", f"{fx}; {A_RULES}; {R12}", G.G_FLOW, dkey),
                   sql=f"100.0 * {num} / NULLIF({{decided_applications}}, 0)"))
    rs.append(r15(eid, DEC, f"the applicants of the decided (approved or declined) applications ({col} {val}; the denominator)"))
    cube(f"ext_applications_decided_{val.lower()}", wrap("applications_decided", f"b.{col} = '{val}'"),
         f"Loan applications with a decision_date, by decision_date, excluding test customers (R3): base applications_decided "
         f"SQL restricted to {col} {val} (fixed-attribute slice, addendum E1). Holds {allids}. No age band dimension (R17).",
         [pk("{CUBE}.pk", "application_id"),
          G.tdim("decision_date", "decision_date", f"loan_applications.decision_date: the date {allids} are counted by (R9).")]
         + G.fiscal_dims("decision_date", ap) + app_dims("decision_date", ap, excl), ms, rs)


for i, s in enumerate(SEGMENTS):
    app_decided_slice("segment", s, {"rate": e(96 + i)}, ("segment",), "E096_099")
for i, ch in enumerate(CHANNELS):
    eid = e(114 + i)
    ap = f"Allowed for {eid} (fixed: channel {ch})."
    cube(f"ext_applications_received_{ch}", wrap("applications_received", f"b.channel = '{ch}'"),
         f"Loan applications by received_date, excluding test customers (R3): base applications_received SQL restricted to "
         f"channel {ch} (fixed-attribute slice, addendum E1). Holds {eid}. No age band dimension (R17).",
         [pk("{CUBE}.pk", "application_id"),
          G.tdim("received_date", "received_date", f"Date the application was received: the date {eid} is counted by (R9).")]
         + G.fiscal_dims("received_date", ap) + app_dims("received_date", ap, ("channel",)),
         [meas(slug(eid), "count", edesc(eid, "M19", f"{fixed_txt('channel', ch)}; {A_RULES}", G.G_FLOW, "E114_122"))],
         [r15(eid, None, f"the applicants of the applications received (channel {ch})")])
    app_decided_slice("channel", ch, {"appr": e(117 + i), "rate": e(120 + i)}, ("channel",), "E114_122")

# ---- A6. active customers by segment (E100-E107)
for i, s in enumerate(SEGMENTS):
    ida, idm = e(100 + i), e(104 + i)
    ap = f"Allowed for {ida}, {idm} (fixed: segment {s})."
    fx = fixed_txt("segment", s)
    cube(f"ext_active_customers_{s}", wrap("active_customers", f"b.segment = '{s}'"),
         f"Active customers per month-end (any role, on an active loan or an active deposit account), excluding test "
         f"customers (R3): base active_customers SQL restricted to customers whose own segment on the snapshot date is {s} "
         f"(fixed-attribute slice, addendum E1). Holds {ida}, {idm}; each customer classified by their own attributes (R11).",
         [pk("{CUBE}.pk", "snapshot_date-customer_id-product_code"),
          G.tdim("snapshot_date", "snapshot_date", f"Snapshot date (calendar month-end): the date {ida}, {idm} are counted by (R9). One date or month/day granularity only (R5); no fiscal grain (R6)."),
          G.dim("product_code", "product_code", "string", f"Product code of the customer's active loans and active deposit accounts. Allowed for {ida} only, per R11 (a customer counts once under each value they hold, so rows do not add up). Not defined for {idm}."),
          G.dim("product_name", "product_name", "string", f"Product name of the customer's active loans and accounts. Allowed for {ida} only (R11); not defined for {idm}."),
          G.dim("product_family", "product_family", "string", f"Product family of the customer's active loans and accounts. Allowed for {ida} only (R11); not defined for {idm}.")]
         + G.region_dims("the customer themself", ap) + G.age_dim("the customer themself", "the snapshot date", ap),
         [meas(slug(ida), "count_distinct", edesc(ida, "M49", f"{fx}; active deposit account = status open and balance > 0 (M41); {TEST}; {R11_CUST}; R5",
                                                  G.G_SNAP, "E100_103"), sql="customer_id"),
          meas(slug(idm), "count_distinct", edesc(idm, "M51", f"{fx}; active deposit account as in M41; {TEST}; {R11_CUST}; R5",
                                                  G.G_SNAP, "E104_107"), sql="customer_id",
               filters=["{CUBE}.active_product_count >= 2"])],
         [r15(ida, None, "the customers counted in the row (a count of customers)"),
          r15(idm, "{CUBE}.active_product_count >= 2", "the customers counted in the row (a count of customers)")])

# ===========================================================================
# B. Trailing 3-month and 12-month versions (E049-E068)
# ===========================================================================


def trail_sql(base, date_col, n):
    return f"""SELECT b.*, b.pk || '@' || w.as_of_date::text AS tpk, w.as_of_date, w.window_start,
       GREATEST(w.window_start, DATE '{DATA_START}') AS covered_from,
       LEAST(w.as_of_date, DATE '{DATA_END}') AS covered_to,
       (w.window_start >= DATE '{DATA_START}' AND w.as_of_date <= DATE '{DATA_END}') AS window_complete
FROM (
{base_sql(base)}
) b
CROSS JOIN LATERAL (
  SELECT (date_trunc('month', b.{date_col}) + (k + 1) * INTERVAL '1 month' - INTERVAL '1 day')::date AS as_of_date,
         (date_trunc('month', b.{date_col}) + (k - {n - 1}) * INTERVAL '1 month')::date AS window_start
  FROM generate_series(0, {n - 1}) AS k
) w"""


TRAIL = [
    # base cube, date column, short name, [(3m id, 12m id, base metric, kind)], dims fn, dkey, fiscal forbidden, desc
    ("new_loans", "orig_date", "new_loans", [(49, 50, "M12", "count"), (51, 52, "M13", "principal")], "E049_052", False),
    ("loan_payments_posted", "paid_date", "collections", [(53, 54, "M27", "amount")], "E053_060", False),
    ("charge_offs", "event_date", "charge_offs", [(55, 56, "M32", "amount")], "E053_060", False),
    ("loan_losses", "event_date", "net_charge_offs", [(57, 58, "M34", "signed")], "E053_060", False),
    ("interest_income", "accrual_month_end", "interest_income", [(59, 60, "M36", "amount")], "E053_060", True),
    ("fee_income", "fee_date", "net_fee_income", [(61, 62, "M37", "amount")], "E061_062", False),
    ("gross_revenue", "revenue_date", "gross_revenue", [(63, 64, "M38", "amount")], "E063_064", True),
    ("support_calls", "call_date", "support_calls", [(65, 66, "M54", "count")], "E065_066", False),
    ("complaints_opened", "opened_date", "complaints_opened", [(67, 68, "M56", "count")], "E067_068", False),
]
TRAIL_RULES = {
    "new_loans": f"{MONEY} at the rate on orig_date; {O_RULES}",
    "loan_payments_posted": P_RULES,
    "charge_offs": f"{L_RULES}; {R25_OWN} (counted over charge-offs in the window)",
    "loan_losses": f"{L_RULES}; each part (charge-offs, recoveries) on its own date in the window; population: charge-offs and recoveries in the window",
    "interest_income": f"{MONEY} at the rate on accrual_month_end; {TEST}; {R11_AMT}; branch per R10; the window's month-ends",
    "fee_income": F_RULES + "; a fee converts from its own currency_code (R2)",
    "gross_revenue": f"{MONEY} at each part's own date (a fee converts from its own currency_code, interest from the loan's currency, R2); {TEST}; classified by the primary customer of the loan or account, each part on its own date (R9, R11); branch per R10",
    "support_calls": f"{TEST}; {R11_OWN}; branch = handling branch (R10); call date = date part of call_ts, Toronto local time (R24)",
    "complaints_opened": C_RULES,
}
TRAIL_POP = {
    "new_loans": "the loans originated in the window",
    "loan_payments_posted": "the posted payments' loans in the window",
    "charge_offs": "the charge-offs' loans in the window (counted over charge-offs only, R25)",
    "loan_losses": "the loans of the charge-offs and recoveries in the window",
    "interest_income": "the loans of the interest accruals in the window",
    "fee_income": "the loans and deposit accounts of the net fees in the window",
    "gross_revenue": "the loans and deposit accounts of the interest accruals and net fees in the window",
    "support_calls": "the calling customers in the window",
    "complaints_opened": "the customers of the complaints opened in the window",
}


def trail_dims(base, ap):
    if base == "new_loans":
        return loan_dims("each loan's own orig_date", ap) + channel_dim(ap)
    if base in ("loan_payments_posted", "charge_offs", "loan_losses", "interest_income"):
        return loan_dims("each record's own counted date", ap)
    if base in ("fee_income", "gross_revenue"):
        whose = "the primary customer of the loan or account"
        d = (G.product_dims("product of the loan or deposit account (any product)", ap)
             + G.currency_dim(ap, "the loan's, account's or fee's currency")
             + G.region_dims(whose, ap) + G.segment_dim(whose, "each record's own date", ap)
             + G.age_dim(whose, "each record's own date", ap)
             + [G.dim("branch_id", "branch_id", "number", "Branch: loan branch (officer's branch on orig_date, R10) for loan records; deposit_accounts.branch_id for account fees. " + ap),
                G.dim("branch_name", "branch_name", "string", "Branch name (loan branch per R10 or account branch). " + ap)])
        if base == "fee_income":
            d += [G.dim("fee_type", "fee_type", "string", "Fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer). " + ap)]
        return d
    if base == "support_calls":
        return (G.region_dims("the calling customer", ap) + G.segment_dim("the calling customer", "each call's own date", ap)
                + G.age_dim("the calling customer", "each call's own date", ap)
                + [G.dim("branch_id", "branch_id", "number", "Branch that handled the call (R10). " + ap),
                   G.dim("branch_name", "branch_name", "string", "Name of the branch that handled the call (R10). " + ap),
                   G.dim("reason_code", "reason_code", "string", "Call reason (ACCOUNT_UPDATE, BALANCE, CARD, COMPLAINT, FRAUD, LOAN, ONLINE_ACCESS, OTHER, PAYMENT). " + ap)])
    if base == "complaints_opened":
        return (G.region_dims("the complaint's own customer", ap)
                + G.segment_dim("the complaint's own customer", "each complaint's own opened_date", ap)
                + G.age_dim("the complaint's own customer", "each complaint's own opened_date", ap)
                + [G.dim("category", "category", "string", "Complaint category (account_access, branch_experience, fees, fraud_dispute, loan_servicing, other, service_quality). " + ap)])
    raise KeyError(base)


for base, date_col, short, specs, dkey, fis_forb in TRAIL:
    for n in (3, 12):
        ids = [e(s[0] if n == 3 else s[1]) for s in specs]
        allids = ", ".join(ids)
        ap = f"Allowed for {allids}."
        ms, rs = [], []
        for spec, eid in zip(specs, ids):
            _, _, mbase, kind = spec
            rules = f"{WIN_TXT[n]}; {TRAIL_RULES[base]}"
            grains = g_trail(n, fis_forb)
            if kind == "count":
                ms.append(meas(slug(eid), "count", edesc(eid, mbase, rules, grains, dkey)))
            elif kind == "principal":
                ms.append(meas(slug(eid), "sum", edesc(eid, mbase, rules, grains, dkey), sql="principal_cad"))
            elif kind == "signed":
                ms.append(meas(slug(eid), "sum", edesc(eid, mbase, rules, grains, dkey),
                               sql="CASE WHEN {CUBE}.kind = 'charge_off' THEN {CUBE}.amount_cad ELSE -{CUBE}.amount_cad END"))
            else:
                ms.append(meas(slug(eid), "sum", edesc(eid, mbase, rules, grains, dkey), sql="amount_cad"))
            rs.append(r15(eid, None, TRAIL_POP[base]))
        cube(f"ext_trailing_{n}m_{short}", trail_sql(base, date_col, n),
             f"Trailing {n}-month window (addendum E1) over the base {base} fact set (same SQL), excluding test customers (R3): "
             f"each record appears once for every calendar month-end D (as_of_date) whose {n}-month window contains its own "
             f"counted date ({date_col}), so filtering one as_of_date gives the whole window. Holds {allids}. Segment and age "
             "band are those of each record's own date (R9). Never add across as-of month-ends.",
             [pk("{CUBE}.tpk", f"record id @ as_of_date"),
              G.tdim("as_of_date", "as_of_date",
                     f"As-of calendar month-end D of the trailing {n}-month window (E1). Filter one month-end, or use month "
                     "granularity for one row per month-end; never add across month-ends (windows overlap). Quarter or year "
                     "granularity (without picking one month-end) and day are not defined. As-of dates run past 2026-09-30 "
                     "while the window still overlaps the data (incomplete, R4).")]
             + window_dims(n) + trail_dims(base, ap), ms, rs)

# ===========================================================================
# C. 60-day and 120-day versions (E108-E113)
# ===========================================================================
ids = [e(i) for i in range(108, 114)]
ap = f"Allowed for {', '.join(ids)} (collateral type not defined)."
SR = f"{TEST}; {R11_AMT}; branch per R10; R5; {DPD}"
cube("ext_loan_snapshots_dpd", base_sql("loan_snapshots"),
     "Loan balance snapshots of non-test loans (R3), base loan_snapshots SQL unchanged, for the 60-day and 120-day versions "
     "of M05, M07 and M09 (addendum E1: the threshold replaces 30 or 90 days; nothing else changes). Holds E108-E113. "
     "Classified by the loan's primary customer (R11); branch per R10. Never add across snapshot dates (R5); no fiscal grains (R6).",
     [pk("{CUBE}.pk", "snapshot_date-loan_id"),
      G.tdim("snapshot_date", "snapshot_date", "Snapshot date (calendar month-end): the date E108-E113 are counted by (R9). One date or month/day granularity only (R5); no fiscal grain (R6).")]
     + loan_dims("the snapshot date", ap),
     [helper("active_loans", "count", "M02: loans with balance > 0 (E108, E109 denominator).", None, [ACTIVE]),
      helper("outstanding_balance_cad", "sum", "M01 in CAD (E112, E113 denominator).", "balance_cad"),
      helper("dlq60_loans", "count", "active loans with days_past_due >= 60.", None, [ACTIVE, "{CUBE}.days_past_due >= 60"]),
      helper("dlq120_loans", "count", "active loans with days_past_due >= 120.", None, [ACTIVE, "{CUBE}.days_past_due >= 120"]),
      meas(slug("E108"), "number", edesc("E108", "M05", f"{SR}; {R12}; 'active loans' = balance > 0 on the snapshot date, as in M02", G.G_SNAP, "E108_113"),
           sql="100.0 * {dlq60_loans} / NULLIF({active_loans}, 0)"),
      meas(slug("E109"), "number", edesc("E109", "M05", f"{SR}; {R12}; 'active loans' = balance > 0 on the snapshot date, as in M02", G.G_SNAP, "E108_113", "Threshold 120 days or more."),
           sql="100.0 * {dlq120_loans} / NULLIF({active_loans}, 0)"),
      meas(slug("E110"), "sum", edesc("E110", "M07", f"{MONEY} at the snapshot-date rate; {SR}; {R25_DLQ}", G.G_SNAP, "E108_113"),
           sql="CASE WHEN {CUBE}.balance > 0 AND {CUBE}.days_past_due >= 60 THEN {CUBE}.balance_cad ELSE 0 END"),
      meas(slug("E111"), "sum", edesc("E111", "M07", f"{MONEY} at the snapshot-date rate; {SR}; {R25_DLQ}", G.G_SNAP, "E108_113", "Balance of active loans with days_past_due of 120 or more."),
           sql="CASE WHEN {CUBE}.balance > 0 AND {CUBE}.days_past_due >= 120 THEN {CUBE}.balance_cad ELSE 0 END"),
      meas(slug("E112"), "number", edesc("E112", "M09", f"{MONEY}; {SR}; {R12}; {G.R25_NUM}", G.G_SNAP, "E108_113"),
           sql="100.0 * {" + slug("E110") + "} / NULLIF({outstanding_balance_cad}, 0)"),
      meas(slug("E113"), "number", edesc("E113", "M09", f"{MONEY}; {SR}; {R12}; {G.R25_NUM}", G.G_SNAP, "E108_113"),
           sql="100.0 * {" + slug("E111") + "} / NULLIF({outstanding_balance_cad}, 0)")],
     [r15("E108", ACTIVE, "the active loans (M02, the denominator)"),
      r15("E109", ACTIVE, "the active loans (M02, the denominator)"),
      r15("E110", ACTIVE, "the active loans (R25: the days-past-due condition only selects which balances are added)"),
      r15("E111", ACTIVE, "the active loans (R25: the days-past-due condition only selects which balances are added)"),
      r15("E112", None, "the loans in M01 (the denominator)"),
      r15("E113", None, "the loans in M01 (the denominator)")])

# ===========================================================================
# D. Year-over-year change (E123-E128)
# ===========================================================================


def yoy_sql(base, date_col, kind):
    """kind: 'snap' (month-end to same month-end a year later, earlier copies kept only up to 2026-09-30),
    'month_end' (month-ends, all kept), 'flow' (dates; report_day null for an earlier 29 February)."""
    if kind == "flow":
        later = f"(b.{date_col} + INTERVAL '1 year')::date"
        day_cur = f"b.{date_col}"
        day_earl = f"CASE WHEN EXTRACT(MONTH FROM b.{date_col}) = 2 AND EXTRACT(DAY FROM b.{date_col}) = 29 THEN NULL ELSE {later} END"
        cols_cur = (f", {day_cur} AS report_day, b.fiscal_year AS report_fiscal_year, "
                    "b.fiscal_quarter AS report_fiscal_quarter, b.fiscal_period AS report_fiscal_period")
        cols_earl = f", {day_earl}, b.fiscal_year + 1, b.fiscal_quarter, b.fiscal_period"
        where = ""
    else:
        later = f"(date_trunc('month', b.{date_col}) + INTERVAL '13 months' - INTERVAL '1 day')::date"
        cols_cur = cols_earl = ""
        where = f"\nWHERE {later} <= DATE '{DATA_END}'" if kind == "snap" else ""
    return f"""WITH base AS (
{base_sql(base)}
)
SELECT 'current' AS part, 'current-' || b.pk AS ypk, b.*, b.{date_col} AS report_date{cols_cur}
FROM base b
UNION ALL
SELECT 'earlier', 'earlier-' || b.pk, b.*, {later}{cols_earl}
FROM base b{where}"""


def yoy_fiscal_dims(ap):
    ap = ap + " " + G.FISCAL_FACTS + " " + G.CAL_TXT
    return [
        G.dim("fiscal_year", "report_fiscal_year", "number",
              "Reporting fiscal year (from fiscal_calendar, R7): for the current part the fiscal year of the record's own "
              "date; for the earlier part that fiscal year + 1, so a fiscal year compares with the previous fiscal year. " + ap),
        G.dim("fiscal_quarter", "report_fiscal_quarter", "number",
              "Fiscal quarter (1-4) of the record's own date (same number for both parts, so a fiscal quarter compares "
              "with the one with the same number in the previous fiscal year); always group or filter together with fiscal_year. " + ap),
        G.dim("fiscal_period", "report_fiscal_period", "number",
              "Fiscal period (1-12) of the record's own date (same number for both parts, so a fiscal period compares with "
              "the one with the same number in the previous fiscal year); always group or filter together with fiscal_year. " + ap),
    ]


YOY_TD = {
    "snap": ("Reporting snapshot date D (calendar month-end): current part = the snapshot on D; earlier part = the snapshot "
             "on the month-end of the same calendar month one year earlier, placed on D (E1). One date or month "
             "granularity only (R5); no fiscal grain (R6)."),
    "month_end": ("Reporting month-end: current part = accruals at that month-end; earlier part = accruals at the month-end "
                  "of the same month one year earlier, placed one year later (E1). Use month, quarter or year granularity; "
                  "day is not defined; no fiscal grain (R6)."),
    "flow": ("Reporting date for calendar month, quarter and year: current part = the record's own counted date; earlier "
             "part = that date plus one year, so each month, quarter or year compares with the same one a year earlier "
             "(E1). For day granularity use report_day instead (an earlier 29 February has no same day one year later)."),
}


def yoy_cube(eid, base, date_col, kind, mbase, val_kind, dims, dkey, grains, rules, pop, coll=False):
    ap = f"Allowed for {eid}."
    tds = [G.tdim("report_date", "report_date", YOY_TD[kind])]
    if kind == "flow":
        tds.append(G.tdim("report_day", "report_day",
                          "Reporting day for day granularity only: current part = the record's own date; earlier part = "
                          "the same month and day one year later (E1); an earlier record dated 29 February has no such "
                          "day and is left out here. Do not use for month, quarter or year (use report_date)."))
    if val_kind == "count_distinct":
        comps = [helper("current_value", "count_distinct", f"{mbase} for the reporting period (current part of {eid}).",
                        "customer_id", ["{CUBE}.part = 'current'"]),
                 helper("earlier_value", "count_distinct", f"{mbase} for the same period one year earlier (earlier part of {eid}).",
                        "customer_id", ["{CUBE}.part = 'earlier'"])]
    else:
        comps = [helper("current_value", "sum", f"{mbase} in CAD for the reporting period (current part of {eid}).",
                        val_kind, ["{CUBE}.part = 'current'"]),
                 helper("earlier_value", "sum", f"{mbase} in CAD for the same period one year earlier (earlier part of {eid}).",
                        val_kind, ["{CUBE}.part = 'earlier'"])]
    m = meas(slug(eid), "number", edesc(eid, mbase, f"{YOY_RULES}; {rules}", grains, dkey),
             sql="100.0 * ({current_value} - {earlier_value}) / NULLIF({earlier_value}, 0)")
    cube(f"ext_yoy_{slug(eid)[5:].replace('_year_over_year_change', '')}", yoy_sql(base, date_col, kind),
         f"Year-over-year change of {mbase} (addendum E1): the base {base} fact set (same SQL) twice, once as the current "
         "part on its own date and once as the earlier part placed one year later, each record keeping its own CAD "
         f"conversion and classification on its own date (R9, R11). Holds {eid}.",
         [pk("{CUBE}.ypk", "part-record id")] + tds + (yoy_fiscal_dims(ap) if kind == "flow" else []) + dims(ap),
         comps + [m], [r15_yoy(eid, pop)], joins=COLL_JOIN if coll else None)


yoy_cube("E123", "loan_snapshots", "snapshot_date", "snap", "M01", "balance_cad",
         lambda ap: loan_dims("each part's own snapshot date", ap), "E123", G_YOY_SNAP,
         f"{MONEY} at each snapshot date's rate; {TEST}; {R11_AMT}; branch per R10; R5", "the loans in the loan balance snapshots", coll=True)
yoy_cube("E124", "new_loans", "orig_date", "flow", "M13", "principal_cad",
         lambda ap: loan_dims("each loan's own orig_date", ap) + channel_dim(ap), "E124", G_YOY_FLOW,
         f"{MONEY} at the rate on orig_date; {O_RULES} (both values)", "the loans originated")
yoy_cube("E125", "loan_payments_posted", "paid_date", "flow", "M27", "amount_cad",
         lambda ap: loan_dims("each payment's own paid_date", ap), "E125_126", G_YOY_FLOW, P_RULES, "the posted payments' loans")
yoy_cube("E126", "interest_income", "accrual_month_end", "month_end", "M36", "amount_cad",
         lambda ap: loan_dims("each accrual's own month-end", ap), "E125_126", G_YOY_M36,
         f"{MONEY} at the rate on accrual_month_end; {TEST}; {R11_AMT}; branch per R10", "the loans of the interest accruals")
yoy_cube("E127", "deposit_snapshots", "snapshot_date", "snap", "M40", "balance_cad",
         lambda ap: acct_dims("each part's own snapshot date", ap), "E127", G_YOY_SNAP,
         f"{MONEY} at each snapshot date's rate; {DS_RULES}", "the accounts in the deposit balance snapshots (open and dormant)")
yoy_cube("E128", "active_customers", "snapshot_date", "snap", "M49", "count_distinct",
         lambda ap: ([G.dim("product_code", "product_code", "string", "Product code of the customer's active loans and active deposit accounts, per R11 (a customer counts once under each value they hold, so rows do not add up). " + ap),
                      G.dim("product_name", "product_name", "string", "Product name; same grouping as product_code (R11). " + ap),
                      G.dim("product_family", "product_family", "string", "Product family of the customer's active products (R11). " + ap)]
                     + G.region_dims("the customer themself", ap) + G.segment_dim("the customer themself", "each part's own snapshot date", ap)
                     + G.age_dim("the customer themself", "each part's own snapshot date", ap)),
         "E128", G_YOY_SNAP, f"active deposit account = status open and balance > 0 (M41); {TEST}; {R11_CUST}; R5",
         "the customers counted (a count of customers)")

# ===========================================================================
# E. Primary-only versions (E129-E131)
# ===========================================================================
ap = "Allowed for E129, per the primary-only rule (E1)."
cube("ext_primary_borrowers", wrap("loan_snapshot_borrowers", "b.role = 'primary'"),
     "Primary borrowers on active loans (balance > 0) per month-end, excluding test customers (R3): base "
     "loan_snapshot_borrowers SQL restricted to loan_borrowers.role primary (addendum E1). Holds E129. Each customer is "
     "classified by their own region, segment and age band (R11).",
     [pk("{CUBE}.pk", "snapshot_date-loan_id-customer_id"),
      G.tdim("snapshot_date", "snapshot_date", "Snapshot date (calendar month-end): the date E129 is counted by (R9). One date or month/day granularity only (R5); no fiscal grain (R6).")]
     + loan_dims("the snapshot date", ap, whose="the customer themself",
                 note="; a customer counts once under each value of the loans they hold as primary (E1)"),
     [meas(slug("E129"), "count_distinct", edesc("E129", "M03", PRIMARY_TXT.format(pop="an active loan") + f"; {TEST}; R5",
                                                 G.G_SNAP, "E129"), sql="customer_id")],
     [r15("E129", None, "the customers counted in the row (a count of customers)")])

ap = "Allowed for E130, per the primary-only rule (E1)."
cube("ext_primary_depositors", wrap("deposit_snapshot_holders", "b.role = 'primary'"),
     "Primary holders of active deposit accounts (status open, balance > 0) per month-end, excluding test customers (R3): "
     "base deposit_snapshot_holders SQL restricted to account_holders.role primary (addendum E1). Holds E130.",
     [pk("{CUBE}.pk", "snapshot_date-account_id-customer_id"),
      G.tdim("snapshot_date", "snapshot_date", "Snapshot date (calendar month-end): the date E130 is counted by (R9). One date or month/day granularity only (R5); no fiscal grain (R6).")]
     + acct_dims("the snapshot date", ap, whose="the customer themself",
                 note="; a customer counts once under each value of the accounts they hold as primary (E1)"),
     [meas(slug("E130"), "count_distinct", edesc("E130", "M42", PRIMARY_TXT.format(pop="an active deposit account: status open and balance > 0, M41") + f"; {TEST}; R5",
                                                 G.G_SNAP, "E130"), sql="customer_id")],
     [r15("E130", None, "the customers counted in the row (a count of customers)")])

ap = "Allowed for E131."
sql = G.with_ctes(["loan_attr", "acct_attr"], ["""active_primary AS (
  SELECT s.snapshot_date, la.primary_customer_id AS customer_id, la.product_code
  FROM public.loan_balance_snapshots s
  JOIN loan_attr la ON la.loan_id = s.loan_id
  WHERE s.balance > 0
  UNION
  SELECT ds.snapshot_date, aa.primary_customer_id, aa.product_code
  FROM public.deposit_balance_snapshots ds
  JOIN acct_attr aa ON aa.account_id = ds.account_id
  WHERE ds.status = 'open' AND ds.balance > 0
)"""]) + f"""SELECT ap.snapshot_date::text || '-' || ap.customer_id::text || '-' || ap.product_code AS pk,
       ap.customer_id::text AS party_ids,
       ap.snapshot_date, ap.customer_id, ap.product_code, pr.product_name, pr.product_family,
       cu.region_code, cu.region_name, sh.segment,
       {G.age_band('cu.birth_date', 'ap.snapshot_date')} AS age_band
FROM active_primary ap
JOIN cust cu ON cu.customer_id = ap.customer_id
LEFT JOIN public.products pr ON pr.product_code = ap.product_code
{G.seg_join('sh', 'ap.customer_id', 'ap.snapshot_date')}"""
cube("ext_active_primary_customers", sql,
     "Active primary customers per month-end: customers who are the primary borrower on an active loan (balance > 0) or "
     "the primary holder of an active deposit account (status open, balance > 0), one row per customer and product held as "
     "primary, excluding test customers (R3). Same CTEs as the base model (loan_attr, acct_attr: primary customer per R11). Holds E131.",
     [pk("{CUBE}.pk", "snapshot_date-customer_id-product_code"),
      G.tdim("snapshot_date", "snapshot_date", "Snapshot date (calendar month-end): the date E131 is counted by (R9). One date or month/day granularity only (R5); no fiscal grain (R6)."),
      G.dim("product_code", "product_code", "string", "Product code of the active loans and active deposit accounts the customer holds as primary (E1: a customer counts once under each value, so rows do not add up). " + ap),
      G.dim("product_name", "product_name", "string", "Product name; same grouping as product_code (E1). " + ap),
      G.dim("product_family", "product_family", "string", "Product family of the products held as primary (E1). " + ap)]
     + G.region_dims("the customer themself", ap) + G.segment_dim("the customer themself", "the snapshot date", ap)
     + G.age_dim("the customer themself", "the snapshot date", ap),
     [meas(slug("E131"), "count_distinct", edesc("E131", "M49", PRIMARY_TXT.format(pop="either an active loan or an active deposit account") + f"; {TEST}; R5",
                                                 G.G_SNAP, "E131"), sql="customer_id")],
     [r15("E131", None, "the customers counted in the row (a count of customers)")])

# ===========================================================================
# F. Medians (E132, E133)
# ===========================================================================
ap = "Allowed for E132."
cube("ext_new_loans_median", base_sql("new_loans"),
     "Loans originated from 2023-11-01 (R4) to 2026-09-30, excluding test customers' loans (R3), base new_loans SQL "
     "unchanged. Holds E132. Classified by the primary customer (R11) on orig_date; branch per R10; channel from the loan's application.",
     [pk("{CUBE}.pk", "loan_id"),
      G.tdim("orig_date", "orig_date", "Origination date: the date E132 is counted by (R9). Only dates from 2023-11-01 (R4).")]
     + G.fiscal_dims("orig_date", ap) + loan_dims("orig_date", ap) + channel_dim(ap),
     [meas(slug("E132"), "number", edesc("E132", "M12 (its loans) and M13 (principal in CAD)",
           f"{MEDIAN_TXT}; {MONEY} at the rate on orig_date; each loan counts once; {O_RULES}", G.G_FLOW, "E132"),
           sql="PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY {CUBE}.principal_cad)")],
     [r15("E132", None, "the loans originated (the loans of M12)")])

ap = "Allowed for E133."
cube("ext_active_deposit_accounts", wrap("deposit_snapshots", "b.status = 'open' AND b.balance > 0"),
     "Active deposit accounts (M41: status open and balance > 0) per month-end, excluding test customers' accounts (R3): "
     "base deposit_snapshots SQL restricted to the M41 population, so a group without active accounts has no row. Holds E133.",
     [pk("{CUBE}.pk", "snapshot_date-account_id"),
      G.tdim("snapshot_date", "snapshot_date", "Snapshot date (calendar month-end): the date E133 is counted by (R9). One date or month/day granularity only (R5); no fiscal grain (R6).")]
     + acct_dims("the snapshot date", ap),
     [meas(slug("E133"), "number", edesc("E133", "M41 (its accounts) and M40 (balance in CAD)",
           f"{MEDIAN_TXT}; {MONEY} at the snapshot-date rate; each account counts once; {DS_RULES}", G.G_SNAP, "E133"),
           sql="PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY {CUBE}.balance_cad)")],
     [r15("E133", None, "the active deposit accounts (M41)")])

# ===========================================================================
# G. Ratios built from base metrics (E134-E140)
# ===========================================================================
ACTIVE_CUST = f"""SELECT DISTINCT y.snapshot_date, y.customer_id, y.region_code, y.region_name, y.segment, y.age_band
  FROM (
{base_sql('active_customers')}
  ) y"""


def per_active_customer(eid, num_base, num_date, num_kind, num_val, label, dims, mbase, num_rules, dkey, scale, unit):
    sql = f"""SELECT '{num_kind}-' || n.pk AS pk, n.party_ids, '{num_kind}' AS kind, n.{num_date} AS period_date,
       {num_val} AS amount_cad, n.region_code, n.region_name, n.segment{', n.age_band' if 'age' in dims else ''}
FROM (
{base_sql(num_base)}
) n
UNION ALL
SELECT 'active-' || a.snapshot_date::text || '-' || a.customer_id::text, a.customer_id::text, 'active', a.snapshot_date,
       NULL::numeric, a.region_code, a.region_name, a.segment{', a.age_band' if 'age' in dims else ''}
FROM ({ACTIVE_CUST}) a"""
    ap = f"Allowed for {eid}."
    d = G.region_dims("the customer (numerator record's own customer, or the active customer)", ap)
    d += G.segment_dim("the customer", "each part's own date (the numerator record's date, or the month-end)", ap)
    if "age" in dims:
        d += G.age_dim("the customer", "each part's own date (the numerator record's date, or the month-end)", ap)
    if num_kind == "fee":
        num = helper("numerator_value", "sum", f"{label} in the calendar month (numerator of {eid}).", "amount_cad", ["{CUBE}.kind = 'fee'"])
        expr = "COALESCE({numerator_value}, 0) / NULLIF({active_customers_at_month_end}, 0)"
    else:
        num = helper("numerator_value", "count", f"{label} in the calendar month (numerator of {eid}).", None, [f"{{CUBE}}.kind = '{num_kind}'"])
        expr = f"{scale} * {{numerator_value}} / NULLIF({{active_customers_at_month_end}}, 0)"
    cube(f"ext_{slug(eid)[5:]}", sql,
         f"{label} (by its own date, as in {mbase}) and active customers (M49 population at month-end) side by side, each "
         f"part classified on its own date (R9) as its base metric classifies it (R11), excluding test customers (R3). "
         f"Holds {eid}. Calendar month only.",
         [pk("{CUBE}.pk", "kind-id"),
          G.tdim("period_date", "period_date", f"{label}: its own counted date; active customers: the snapshot month-end. Use month granularity only: {eid} is defined only by calendar month.")]
         + d,
         [num, helper("active_customers_at_month_end", "count", f"M49 at the month-end (one row per active customer), denominator of {eid}.", None, ["{CUBE}.kind = 'active'"]),
          meas(slug(eid), "number", edesc(eid, f"{mbase} / M49", f"{RATIO_TXT}; {num_rules}; active customers: any role, active deposit account as in M41, each customer classified by their own region and their segment and age band on the month-end; {R12}; {unit}",
                                          G_MONTH, dkey), sql=expr)],
         [r15(eid, "{CUBE}.kind = 'active'", f"the active customers at the month-end (M49, the denominator)")])


per_active_customer("E134", "applications_received", "received_date", "application", "NULL::numeric",
                    "Applications received (M19)", ("region", "segment"), "M19",
                    f"applications by received_date, {A_RULES}", "E134", "1000.0", "times 1,000")
per_active_customer("E136", "fee_income", "fee_date", "fee", "n.amount_cad",
                    "Net fee income (M37)", ("region", "segment", "age"), "M37",
                    F_RULES + "; a fee converts from its own currency_code (R2); " + MONEY, "E136", "1.0", "in CAD per customer")
per_active_customer("E140", "complaints_opened", "opened_date", "complaint", "NULL::numeric",
                    "Complaints opened (M56)", ("region", "segment", "age"), "M56",
                    f"complaints by opened_date, {C_RULES}", "E140", "1000.0", "times 1,000")

# E137: interest income per active loan
LOANCOLS = "product_code, product_name, product_family, currency_code, region_code, region_name, branch_id, branch_name, officer_id, officer_name, segment, age_band"


def cols(alias):
    return ", ".join(f"{alias}.{c.strip()}" for c in LOANCOLS.split(","))


ap = "Allowed for E137."
sql = f"""SELECT 'interest-' || i.pk AS pk, i.party_ids, 'interest' AS kind, i.accrual_month_end AS period_date, i.amount_cad,
       {cols('i')}
FROM (
{base_sql('interest_income')}
) i
UNION ALL
SELECT 'loan-' || s.pk, s.party_ids, 'active_loan', s.snapshot_date, NULL::numeric,
       {cols('s')}
FROM (
{base_sql('loan_snapshots')}
) s
WHERE s.balance > 0"""
cube("ext_interest_income_per_active_loan", sql,
     "Interest accruals (M36, at accrual_month_end) and active loans (M02, balance > 0 at the snapshot month-end) side by "
     "side, excluding test customers' loans (R3); both parts are classified by the loan's primary customer on the "
     "month-end (R11); branch per R10. Holds E137. Calendar month only.",
     [pk("{CUBE}.pk", "kind-id"),
      G.tdim("period_date", "period_date", "accrual_month_end for interest, snapshot_date for active loans: both the calendar month's end. Use month granularity only: E137 is defined only by calendar month.")]
     + loan_dims("the month-end", ap),
     [helper("interest_income_cad", "sum", "M36 in CAD at the month-end (numerator of E137).", "amount_cad", ["{CUBE}.kind = 'interest'"]),
      helper("active_loans", "count", "M02 at the month-end (denominator of E137).", None, ["{CUBE}.kind = 'active_loan'"]),
      meas(slug("E137"), "number", edesc("E137", "M36 / M02",
           f"{RATIO_TXT}; {MONEY} (interest at the rate on accrual_month_end); {TEST}; {R11_AMT}; branch per R10; {R12}; in CAD per loan",
           G_MONTH, "E137"), sql="COALESCE({interest_income_cad}, 0) / NULLIF({active_loans}, 0)")],
     [r15("E137", "{CUBE}.kind = 'active_loan'", "the active loans at the month-end (M02, the denominator)")])

# E138: deposit balance per depositor (M40 / M42)
DEPCOLS = "product_code, product_name, product_family, currency_code, branch_id, branch_name, region_code, region_name, segment, age_band"
ap = "Allowed for E138."
sql = f"""SELECT 'balance-' || d.pk AS pk, d.party_ids, 'balance' AS kind, d.snapshot_date, d.balance_cad, NULL::integer AS customer_id,
       {', '.join('d.' + c.strip() for c in DEPCOLS.split(','))}
FROM (
{base_sql('deposit_snapshots')}
) d
UNION ALL
SELECT 'holder-' || h.pk, h.party_ids, 'holder', h.snapshot_date, NULL::numeric, h.customer_id,
       {', '.join('h.' + c.strip() for c in DEPCOLS.split(','))}
FROM (
{base_sql('deposit_snapshot_holders')}
) h"""
cube("ext_deposit_balance_per_depositor", sql,
     "Deposit balance snapshots (M40, open and dormant, classified by the account's primary holder) and holders of active "
     "deposit accounts (M42, any role, each classified by their own attributes) side by side on the same snapshot date, "
     "excluding test customers (R3). Holds E138.",
     [pk("{CUBE}.pk", "kind-id"),
      G.tdim("snapshot_date", "snapshot_date", "Snapshot date (calendar month-end): both parts are on the same date (R9). One date or month/day granularity only (R5); no fiscal grain (R6).")]
     + acct_dims("the snapshot date", ap, whose="the account's primary holder (balances) or the customer themself (depositors)",
                 note="; for the depositor count a customer counts once under each value they hold (R11)"),
     [helper("deposit_balance_cad", "sum", "M40 in CAD (numerator of E138).", "balance_cad", ["{CUBE}.kind = 'balance'"]),
      helper("depositors", "count_distinct", "M42 (denominator of E138).", "customer_id", ["{CUBE}.kind = 'holder'"]),
      meas(slug("E138"), "number", edesc("E138", "M40 / M42",
           f"{RATIO_TXT}; {MONEY} at the snapshot-date rate; M40 classified by the account's primary holder, M42 counts distinct customers in any role on active deposit accounts (M41), each by their own attributes; {TEST}; {R12}; R5; in CAD per depositor",
           G.G_SNAP, "E138"), sql="COALESCE({deposit_balance_cad}, 0) / NULLIF({depositors}, 0)")],
     [r15("E138", "{CUBE}.kind = 'holder'", "the depositors (M42, the denominator; a count of customers)")])

# E139: active loans per active borrower (M02 / M03)
LCOLS2 = "product_code, product_name, product_family, currency_code, branch_id, branch_name, officer_id, officer_name, region_code, region_name, segment, age_band"
ap = "Allowed for E139."
sql = f"""SELECT 'loan-' || s.pk AS pk, s.party_ids, 'active_loan' AS kind, s.snapshot_date, NULL::integer AS customer_id,
       {', '.join('s.' + c.strip() for c in LCOLS2.split(','))}
FROM (
{base_sql('loan_snapshots')}
) s
WHERE s.balance > 0
UNION ALL
SELECT 'borrower-' || b.pk, b.party_ids, 'borrower', b.snapshot_date, b.customer_id,
       {', '.join('b.' + c.strip() for c in LCOLS2.split(','))}
FROM (
{base_sql('loan_snapshot_borrowers')}
) b"""
cube("ext_loans_per_active_borrower", sql,
     "Active loans (M02, classified by the loan's primary customer) and borrowers on active loans (M03, any role, each "
     "classified by their own attributes) side by side on the same snapshot date, excluding test customers (R3). Holds E139.",
     [pk("{CUBE}.pk", "kind-id"),
      G.tdim("snapshot_date", "snapshot_date", "Snapshot date (calendar month-end): both parts are on the same date (R9). One date or month/day granularity only (R5); no fiscal grain (R6).")]
     + loan_dims("the snapshot date", ap, whose="the loan's primary customer (loans) or the customer themself (borrowers)",
                 note="; for the borrower count a customer counts once under each value they hold (R11)"),
     [helper("active_loans", "count", "M02 (numerator of E139).", None, ["{CUBE}.kind = 'active_loan'"]),
      helper("active_borrowers", "count_distinct", "M03 (denominator of E139).", "customer_id", ["{CUBE}.kind = 'borrower'"]),
      meas(slug("E139"), "number", edesc("E139", "M02 / M03",
           f"{RATIO_TXT}; M02 classified by the loan's primary customer, M03 counts distinct customers in any role, each by their own attributes; {TEST}; {R12}; R5",
           G.G_SNAP, "E139"), sql="1.0 * COALESCE({active_loans}, 0) / NULLIF({active_borrowers}, 0)")],
     [r15("E139", "{CUBE}.kind = 'borrower'", "the active borrowers (M03, the denominator; a count of customers)")])

# E135: collections as a share of scheduled amount due
ap = "Allowed for E135 (loan products)."
sql_sched = G.with_ctes(["fx", "loan_attr"], ["""first_row AS (
  SELECT DISTINCT ON (p.loan_id, p.installment_no) p.loan_id, p.installment_no, p.due_date, p.scheduled_amount
  FROM public.loan_payments p
  ORDER BY p.loan_id, p.installment_no, p.payment_id
)"""]) + f"""SELECT i.loan_id::text || '-' || i.installment_no::text AS pk, la.party_ids AS party_ids,
       i.due_date, {G.cad('i.scheduled_amount', 'la.currency_code')} AS amount_cad,
       {G.LOAN_SELECT},
       sh.segment, {G.age_band('la.birth_date', 'i.due_date')} AS age_band,
       {G.FISCAL_COLS}
FROM first_row i
JOIN loan_attr la ON la.loan_id = i.loan_id
LEFT JOIN fx ON fx.rate_date = i.due_date
{G.seg_join('sh', 'la.primary_customer_id', 'i.due_date')}
{G.fiscal_join('fc', 'i.due_date')}"""
FCOLS = LOANCOLS + ", fiscal_year, fiscal_quarter, fiscal_period"
sql = f"""SELECT 'payment-' || p.pk AS pk, p.party_ids, 'payment' AS kind, p.paid_date AS event_date, p.amount_cad,
       {', '.join('p.' + c.strip() for c in FCOLS.split(','))}
FROM (
{base_sql('loan_payments_posted')}
) p
UNION ALL
SELECT 'scheduled-' || s.pk, s.party_ids, 'scheduled', s.due_date, s.amount_cad,
       {', '.join('s.' + c.strip() for c in FCOLS.split(','))}
FROM (
{sql_sched}
) s"""
cube("ext_collections_vs_scheduled", sql,
     "Posted loan payments (M27, by paid_date) and the distinct installments due (M29's installments, by due_date, each "
     "with the scheduled_amount of its row with the lowest payment_id, converted at the rate on due_date) side by side, "
     "excluding test customers' loans (R3); each part classified by the loan's primary customer on its own date (R9, R11); "
     "branch per R10. Holds E135.",
     [pk("{CUBE}.pk", "kind-id"),
      G.tdim("event_date", "event_date", "paid_date for payments, due_date for scheduled amounts: each part's own date (R9).")]
     + G.fiscal_dims("each part's own date", ap) + loan_dims("each part's own date", ap),
     [helper("collections_cad", "sum", "M27 in CAD (numerator of E135).", "amount_cad", ["{CUBE}.kind = 'payment'"]),
      helper("scheduled_due_cad", "sum", "sum of scheduled_amount (CAD) over the installments due (denominator of E135).", "amount_cad", ["{CUBE}.kind = 'scheduled'"]),
      meas(slug("E135"), "number", edesc("E135", "M27 / scheduled amount of M29's installments",
           f"{RATIO_TXT}; {MONEY} (payments at the rate on paid_date, scheduled amounts at the rate on due_date); posted payments only; each installment counts once; the share can be above 100; {TEST}; {R11_AMT}; branch per R10; {R12}",
           G.G_FLOW, "E135"), sql="100.0 * COALESCE({collections_cad}, 0) / NULLIF({scheduled_due_cad}, 0)")],
     [r15("E135", "{CUBE}.kind = 'scheduled'", "the loans of the installments due (the denominator)")])

# ---------------------------------------------------------------------------
METRICS = sorted(m["name"][:4].upper() for c in EXT for m in c["measures"]
                 if re.match(r"^e\d{3}_", m["name"]))
assert METRICS == [f"E{i:03d}" for i in range(1, 141)], [x for x in METRICS]
assert len({c["name"] for c in EXT}) == len(EXT)
assert not ({c["name"] for c in EXT} & set(BASE))
for _c in EXT:  # member aliases: sql_alias + '__' + member (+ '_quarter' for a time granularity) must fit in 63 characters
    for _m in _c["measures"] + _c["dimensions"]:
        assert len(_c["sql_alias"]) + 2 + len(_m["name"]) + (8 if _m.get("type") == "time" else 0) <= 63, (_c["name"], _m["name"])


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.startswith("ext_") and f.endswith(".yml"):
            os.remove(os.path.join(OUT, f))
    for c in EXT:
        with open(os.path.join(OUT, c["name"] + ".yml"), "w") as fh:
            G.yaml.dump({"cubes": [c]}, fh, Dumper=G.LitDumper, sort_keys=False, width=10000, allow_unicode=True)
    n_r15 = sum(1 for c in EXT for m in c["measures"] if m["name"].startswith("r15_e"))
    n_hidden = sum(1 for c in EXT for m in c["measures"] if m.get("public") is False)
    print(len(EXT), "ext cubes;", len(METRICS), "extended metric measures;", n_r15, "R15 helpers;", n_hidden, "hidden components")


if __name__ == "__main__":
    main()
