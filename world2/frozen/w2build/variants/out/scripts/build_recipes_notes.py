"""Build out/prose_v1 (notes_v1 unchanged) and out/recipes_v1 (notes_v1 with a SQL recipe per metric note)."""
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recipes import R  # noqa: E402

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INP = os.path.join(OUT, "..", "inputs")

SNAPSHOT = {f"M{i:02d}" for i in list(range(1, 12)) + [40, 41, 42, 43, 48, 49, 51, 52, 53]}
UNITS = {
    "count": "a count", "money": "CAD dollars", "pct": "a percentage",
}
NUM_UNITS = {"M04": "CAD dollars per active loan", "M14": "CAD dollars per new loan", "M43": "CAD dollars per active account",
             "M16": "months", "M25": "days", "M52": "distinct products per active customer",
             "M55": "calls per 1,000 active customers", "M15": "a percentage (annual rate)"}
KIND = {}
PCT = {"M05", "M06", "M09", "M11", "M18", "M22", "M23", "M26", "M30", "M35", "M39", "M48", "M57", "M59"}
MONEY = {"M01", "M07", "M08", "M13", "M27", "M28", "M32", "M33", "M34", "M36", "M37", "M38", "M40", "M45", "M46", "M47"}

DIM_TEXT = {
    "product_code": "`product_code` (product)", "product_family": "`product_family`",
    "currency_code": "`currency_code` (CAD or USD)", "region_code": "`region_code` (region, R8)",
    "segment": "`segment`", "age_band": "`age_band`", "branch_id": "`branch_id` (branch, R10)",
    "officer_id": "`officer_id`", "collateral_type": "`collateral_type` (a loan appears under each type it holds; 'none' for no collateral)",
    "channel": "`channel` (application channel)", "fee_type": "`fee_type`", "reason_code": "`reason_code` (call reason)",
    "category": "`category` (complaint category)", "campaign_id": "`campaign_id`", "campaign_channel": "`campaign_channel`",
}


def unit(m):
    if m in NUM_UNITS:
        return NUM_UNITS[m]
    if m in PCT:
        return "a percentage"
    if m in MONEY:
        return "CAD dollars"
    return "a count"


def grain_text(m):
    if m in SNAPSHOT:
        return ("`day` (one row per snapshot date in the period, labelled by the date) or `month` (one row per "
                "month-end, labelled by the month's first day). For one snapshot date, set both period dates to it; "
                "\"end of quarter\" or \"end of year\" is that period's last month-end. Do not use `quarter`, `year`, "
                "`total` or a fiscal grain: they would add balances across snapshot dates (R5) or are forbidden (R6).")
    if m in ("M35", "M39"):
        return ("`month`, `quarter` or `year` (calendar), labelled by the period's first day. Set the period dates to "
                "whole calendar months. No fiscal grain (R6) and no day (R13).")
    if m in ("M36", "M38"):
        return ("`month`, `quarter` or `year` (calendar), labelled by the period's first day, or `total` for one row "
                "over the whole period. No fiscal grain (R6); day is not defined.")
    if m == "M55":
        return "`month` only, labelled by the month's first day. Set the period dates to whole calendar months."
    return ("`day`, `month`, `quarter` or `year` (calendar, labelled by the period's first day); `fiscal_period`, "
            "`fiscal_quarter` or `fiscal_year` (labelled like 2026-P01, 2025-Q1, FY2024); or `total` (one row for the "
            "whole period).")


EXTRA = {
    "M26": "A row whose approvals all have `decision_date` from 2026-08-02 has no value and `n_customers` 0: those approvals are not yet judged; say so.",
    "M30": "A row whose installments are all due after 2026-08-31 has no value and `n_customers` 0: they are not yet judged (R14); say so.",
    "M31": "A row whose installments are all due after 2026-08-31 has no value and `n_customers` 0: they are not yet judged (R14); say so.",
    "M35": "A group with month-end balances and no charge-offs or recoveries shows 0.",
    "M39": "A group with month-end balances and no interest shows 0.",
    "M07": "A group with active loans and none delinquent shows 0 (R25).",
    "M08": "A group with active loans and none delinquent shows 0 (R25).",
    "M09": "A group with balances and none 90 days delinquent shows 0 (R25).",
    "M10": "A group with active loans and none modified shows 0 (R25).",
    "M11": "A group with balances and no secured balance shows 0 (R25).",
    "M18": "A group with new loans and no USD loans shows 0 (R25).",
    "M32": "A group with no charge-offs has no row (R25).",
    "M33": "A group with no recoveries has no row (R25).",
    "M45": "A group with no posted credits has no row (R25).",
    "M46": "A group with no posted debits has no row (R25).",
}


def section(m, sql):
    dims = re.findall(r"WHEN '(\w+)' THEN \1::text", sql)
    dim_list = ", ".join(DIM_TEXT[d] for d in dims) if dims else "none: this metric is reported by time only"
    lines = [
        "## SQL recipe",
        "",
        f"One query computes {m} under every rule above. Replace the placeholders before running it:",
        "",
        "- `{{period_start}}`, `{{period_end}}`: first and last date of the period, inclusive (YYYY-MM-DD). For a fiscal "
        "grain, use the first and last dates of the fiscal years asked, from `fiscal_calendar`, cut to the data (R4).",
        f"- `{{{{grain}}}}`: {grain_text(m)}",
        f"- `{{{{dimension}}}}`: `none`, or one of {dim_list}.",
        "- `{{filter}}`: `TRUE`, or a condition on the same dimension columns, for example `product_code IN ('SBL')`.",
        "",
        f"Output: one row per period and dimension value. `period` is the period label, `dim_value` the dimension value "
        f"(`all` with no dimension), `value` the metric ({unit(m)}), `n_customers` the R15 count of customers behind "
        f"the row, and `r15_left_out` is true for a row with 1 to 9 customers: its value is hidden; leave the row out, say "
        f"how many rows were left out and show no total row.",
    ]
    if m in EXTRA:
        lines += ["", EXTRA[m]]
    lines += ["", "```sql", sql, "```", ""]
    return "\n".join(lines)


def main():
    src = os.path.join(INP, "notes_v1")
    for name in ("prose_v1", "recipes_v1"):
        dst = os.path.join(OUT, name)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    for m, sql in sorted(R.items()):
        p = os.path.join(OUT, "recipes_v1", "metrics", f"{m}.md")
        text = open(p).read().rstrip("\n") + "\n\n" + section(m, sql)
        open(p, "w").write(text)
    print("recipes written:", len(R))


if __name__ == "__main__":
    main()
