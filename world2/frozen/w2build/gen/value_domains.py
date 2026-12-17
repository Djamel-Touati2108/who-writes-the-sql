#!/usr/bin/env python3
"""Write value_domains.md for world2, as Part B4 specifies.

Profiles only the listed code columns, the min and max of every non-personal date
column, and the list of snapshot dates. It never profiles free text (notes,
descriptions, names), personal columns (birth_date included) or IDs.
"""
import os

import psycopg2

HERE = os.path.dirname(os.path.abspath(__file__))
DSN = "host=127.0.0.1 port=5433 user=postgres dbname=world2"

CODE_COLUMNS = [
    ("Currencies", "currencies", "currency_code"),
    ("Provinces", "provinces", "province_code"),
    ("Segments", "customer_segment_history", "segment"),
    ("Segments", "customers", "segment_at_onboarding"),
    ("Channels", "loan_applications", "channel"),
    ("Decisions", "loan_applications", "decision"),
    ("Statuses", "loans", "status"),
    ("Statuses", "loan_payments", "status"),
    ("Statuses", "fees", "status"),
    ("Statuses", "deposit_balance_snapshots", "status"),
    ("Statuses", "deposit_transactions", "status"),
    ("Roles", "loan_borrowers", "role"),
    ("Roles", "account_holders", "role"),
    ("Directions", "deposit_transactions", "direction"),
    ("Modification types", "loan_modifications", "mod_type"),
    ("Collateral types", "loan_collateral", "collateral_type"),
    ("Fee types", "fees", "fee_type"),
    ("Fee source types", "fees", "source_type"),
    ("Call reason codes", "support_calls", "reason_code"),
    ("Complaint categories", "complaints", "category"),
    ("Campaign channels", "campaigns", "channel"),
]
PERSONAL_DATES = {("customers", "birth_date")}


def main():
    conn = psycopg2.connect(DSN)
    cur = conn.cursor()
    out = ["# world2 value domains", ""]
    out.append("Distinct values of the listed code columns, the range of every non-personal date column, "
               "and the snapshot dates. Free text, personal columns and IDs are not profiled.")
    out.append("")
    out.append("## Products")
    out.append("")
    out.append("| product_code | product_name | product_family |")
    out.append("| --- | --- | --- |")
    cur.execute("SELECT product_code, product_name, product_family FROM products ORDER BY product_code")
    for a, b, c in cur.fetchall():
        out.append(f"| {a} | {b} | {c} |")
    out.append("")
    out.append("## Currencies")
    out.append("")
    cur.execute("SELECT currency_code, currency_name FROM currencies ORDER BY 1")
    out.append("| currency_code | currency_name |")
    out.append("| --- | --- |")
    for a, b in cur.fetchall():
        out.append(f"| {a} | {b} |")
    out.append("")
    out.append("## Provinces and territories")
    out.append("")
    cur.execute("SELECT province_code, province_name FROM provinces ORDER BY 1")
    out.append("| province_code | province_name |")
    out.append("| --- | --- |")
    for a, b in cur.fetchall():
        out.append(f"| {a} | {b} |")
    out.append("")
    out.append("## Code columns")
    out.append("")
    out.append("| group | table.column | distinct values |")
    out.append("| --- | --- | --- |")
    for group, t, c in CODE_COLUMNS:
        if t in ("currencies", "provinces"):
            continue
        cur.execute(f"SELECT DISTINCT {c} FROM {t} WHERE {c} IS NOT NULL ORDER BY 1")
        vals = ", ".join(str(v[0]) for v in cur.fetchall())
        out.append(f"| {group} | {t}.{c} | {vals} |")
    out.append("")
    out.append("## Date columns (min and max)")
    out.append("")
    out.append("| table.column | min | max | null values |")
    out.append("| --- | --- | --- | --- |")
    cur.execute("""SELECT table_name, column_name FROM information_schema.columns
                   WHERE table_schema = 'public' AND data_type IN ('date', 'timestamp without time zone')
                   ORDER BY table_name, ordinal_position""")
    for t, c in cur.fetchall():
        if (t, c) in PERSONAL_DATES:
            continue
        cur.execute(f"SELECT MIN({c}), MAX({c}), COUNT(*) FILTER (WHERE {c} IS NULL) > 0 FROM {t}")
        mn, mx, hasnull = cur.fetchone()
        out.append(f"| {t}.{c} | {mn} | {mx} | {'yes' if hasnull else 'no'} |")
    out.append("")
    out.append("## Snapshot dates")
    out.append("")
    for t in ("loan_balance_snapshots", "deposit_balance_snapshots"):
        cur.execute(f"SELECT DISTINCT snapshot_date FROM {t} ORDER BY 1")
        ds = [str(r[0]) for r in cur.fetchall()]
        out.append(f"{t}.snapshot_date ({len(ds)} dates): " + ", ".join(ds))
        out.append("")
    cur.execute("SELECT DISTINCT accrual_month_end FROM interest_accruals ORDER BY 1")
    ds = [str(r[0]) for r in cur.fetchall()]
    out.append(f"interest_accruals.accrual_month_end ({len(ds)} dates): " + ", ".join(ds))
    out.append("")
    with open(os.path.join(HERE, "value_domains.md"), "w") as f:
        f.write("\n".join(out))
    cur.close()
    conn.close()
    print("wrote value_domains.md")


if __name__ == "__main__":
    main()
