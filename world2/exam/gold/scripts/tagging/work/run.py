import sys, json
sys.path.insert(0, '.')
from lib import *
from specs import S

def cust_special(kind):
    if kind == "M17_2023" or kind == "M17_Q2_2025":
        a, b = ("2023-11-01", "2023-12-31") if kind == "M17_2023" else ("2025-04-01", "2025-06-30")
        rows = q(f"""with f as (select b.customer_id, min(l.orig_date) fo from loan_borrowers b join loans l using(loan_id)
               where b.customer_id not in {TEST} group by 1)
             select to_char(fo,'YYYY-MM'), count(*) from f where fo between '{a}' and '{b}' group by 1""")
        if kind == "M17_Q2_2025":
            rows = [("all", sum(r[1] for r in rows))]
        # also: what if R4 ignored (all 2023)?
        return {"rows": len(rows), "min_cust": min(r[1] for r in rows), "rows_lt10": sum(r[1] < 10 for r in rows), "detail": rows}
    if kind == "M50":
        r = q(f"select count(*) filter (where created_at>='2023-11-01'), count(*) from customers where customer_id not in {TEST} and created_at between '2023-01-01' and '2023-12-31'")
        return {"rows": 1, "min_cust": r[0][0], "rows_lt10": 0, "detail": r}
    if kind == "M53":
        r = q(f"""select count(distinct hm.household_id) from loan_balance_snapshots s join loan_borrowers b using(loan_id)
              join household_members hm on hm.customer_id=b.customer_id and hm.valid_from<='2025-12-31' and (hm.valid_to is null or hm.valid_to>'2025-12-31')
              where s.snapshot_date='2025-12-31' and s.balance>0 and b.customer_id not in {TEST}""")
        return {"rows": 1, "min_cust": r[0][0], "rows_lt10": 0, "detail": r}
    if kind == "Q220":
        rows = q(f"""with a as (select s.loan_id, s.balance, l.currency_code from loan_balance_snapshots s join loans l using(loan_id)
                  join loan_borrowers p on p.loan_id=l.loan_id and p.role='primary'
                  where s.snapshot_date='2026-06-30' and p.customer_id not in {TEST}),
             t as (select a.*, coalesce(c.collateral_type,'none') ct from a left join (select distinct loan_id, collateral_type from loan_collateral) c using(loan_id))
             select ct, count(distinct b.customer_id), count(*) filter (where currency_code='USD') from t join loan_borrowers b using(loan_id) group by 1""")
        return {"rows": len(rows), "min_cust": min(r[1] for r in rows), "rows_lt10": sum(r[1] < 10 for r in rows), "usd": sum(r[2] for r in rows), "detail": rows}

out = {}
for s in S:
    res = {}
    if s["chk"]:
        c = s["chk"]
        res["main"] = check(c["src"], c["where_pre"], c["where"], c["dims"], c["num"], c["pop"])
    for i, c in enumerate(s["extra"] or []):
        res[f"x{i}"] = check(c["src"], c["where_pre"], c["where"], c["dims"], c["num"], c["pop"])
    cu = s["cust"]
    if isinstance(cu, dict):
        Ds = [cu["D"]] if s["id"] not in ("Q205", "Q102") else (["2025-10-31", "2025-11-30", "2025-12-31"] if s["id"] == "Q205" else ["2025-04-30", "2025-05-31", "2025-06-30"])
        rr = [cust_count_check(d, cu["dims"], cu.get("loans", True), cu.get("deps", True), cu.get("multi", False)) for d in Ds]
        res["cust"] = {"rows": sum(r["rows"] for r in rr), "min_cust": min(r["min_cust"] for r in rr), "rows_lt10": sum(r["rows_lt10"] for r in rr)}
    elif isinstance(cu, str):
        res["cust"] = cust_special(cu)
    out[s["id"]] = res
    print(s["id"], s["metrics"], json.dumps(res, default=str), flush=True)
json.dump(out, open("checks.json", "w"), default=str, indent=1)
