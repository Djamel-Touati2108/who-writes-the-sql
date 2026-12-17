"""C8 (R8): region from the address valid on the metric's date instead of the current address.

For each cube: drop the current-address join and region columns from the cust CTE (and the
cu.region_* pass-through in loan_attr / acct_attr); in each output SELECT, join the address valid on
the classifying date for the classifying customer (the pairs listed in C8's region_by_date, the
same customer and date the cube uses for segment) and output ad.province_code / pvd.province_name.
"""
import re

CUST_COLS = ",\n         a.province_code AS region_code, pv.province_name AS region_name"
CUST_JOINS = ("  LEFT JOIN public.addresses a ON a.customer_id = c.customer_id AND a.valid_to IS NULL\n"
              "  LEFT JOIN public.provinces pv ON pv.province_code = a.province_code\n")
PASS = "cu.region_code, cu.region_name, cu.birth_date"

NEW_OUT = "ad.province_code AS region_code, pvd.province_name AS region_name"
OUT_PATTERNS = [
    ("COALESCE(la.region_code, aa.region_code) AS region_code", "ad.province_code AS region_code"),
    ("COALESCE(la.region_name, aa.region_name) AS region_name", "pvd.province_name AS region_name"),
    ("cu.region_code, cu.region_name", NEW_OUT),
    ("la.region_code, la.region_name", NEW_OUT),
    ("aa.region_code, aa.region_name", NEW_OUT),
]


def addr_join(cust, date):
    return (f"LEFT JOIN public.addresses ad ON ad.customer_id = {cust} AND {date} >= ad.valid_from "
            f"AND (ad.valid_to IS NULL OR {date} < ad.valid_to)\n"
            f"LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code")


def restructure(item, e, cube):
    sql = cube["sql"]
    pairs = next(r["classifying_customer_and_date"] for r in item["region_by_date"] if r["path"] == e["path"])
    assert sql.count(CUST_COLS) == 1 and sql.count(CUST_JOINS) == 1, "cust CTE pattern"
    sql = sql.replace(CUST_COLS, "").replace(CUST_JOINS, "")
    n_pass = sql.count(PASS)
    sql = sql.replace(PASS, "cu.birth_date")
    # split off the CTEs: the output SELECTs start at the first line beginning with 'SELECT' at column 0
    lines = sql.split("\n")
    first_out = next(i for i, l in enumerate(lines) if l.startswith("SELECT"))
    head, body = "\n".join(lines[:first_out]), "\n".join(lines[first_out:])
    n_out = 0
    for old, new in OUT_PATTERNS:
        n_out += body.count(old)
        body = body.replace(old, new)
    assert n_out >= 1, "no region output found"
    assert "region_code" not in head, "region left in CTEs"
    # insert the address join after the segment join of each (customer, date) branch
    blines = body.split("\n")
    out = []
    used = 0
    for l in blines:
        out.append(l)
        m = re.match(r"LEFT JOIN public\.customer_segment_history (sh\d?) ON \1\.customer_id = (.+?) AND (.+?) >= \1\.valid_from", l)
        if m:
            cust, date = m.group(2), m.group(3)
            assert {"customer": cust, "date": date} in pairs, (cust, date, pairs)
            out.append(addr_join(cust, date))
            used += 1
    if used == 0:
        # no segment join in this cube (loan_yield_ratios): append to the single output SELECT
        assert len(pairs) == 1 and body.count("\nSELECT") == 0
        out.append(addr_join(pairs[0]["customer"], pairs[0]["date"]))
        used = 1
    assert used == len(pairs), (used, pairs)
    cube["sql"] = head + "\n" + "\n".join(out)
    return f"cust CTE region dropped; {n_pass} pass-through(s) dropped; {n_out} output expr(s) replaced; {used} address join(s) added for {pairs}"
