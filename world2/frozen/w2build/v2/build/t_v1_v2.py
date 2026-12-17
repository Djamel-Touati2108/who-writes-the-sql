"""Run the same Cube queries against a server and save the results; compare v1 (4001) with v2 (4002).

usage: python3 t_v1_v2.py run <port> <outfile> | compare
"""
import json, sys
from cq import cube, close

Y25 = ["2025-01-01", "2025-12-31"]


def tq(cubename, dim, rng, measures, dims=None, gran=None):
    t = {"dimension": f"{cubename}.{dim}", "dateRange": rng}
    if gran:
        t["granularity"] = gran
    return {"measures": [f"{cubename}.{m}" for m in measures], "dimensions": [f"{cubename}.{d}" for d in (dims or [])],
            "timeDimensions": [t]}


D0930 = ["2026-09-30", "2026-09-30"]
D1231 = ["2025-12-31", "2025-12-31"]

# metric -> (query, expected: 'same' or 'changed')
QUERIES = {
    # unchanged metrics (only cosmetic edits or none): v2 must equal v1
    "M01 @2026-09-30": (tq("loan_snapshots", "snapshot_date", D0930, ["m01_outstanding_loan_balance"]), "same"),
    "M02 @2026-09-30": (tq("loan_snapshots", "snapshot_date", D0930, ["m02_active_loans"]), "same"),
    "M03 @2026-06-30": (tq("loan_snapshot_borrowers", "snapshot_date", ["2026-06-30", "2026-06-30"], ["m03_active_borrowers"]), "same"),
    "M04 @2026-09-30": (tq("loan_snapshots", "snapshot_date", D0930, ["m04_average_balance_per_active_loan"]), "same"),
    "M05,M06 @2025-12-31": (tq("loan_snapshots", "snapshot_date", D1231, ["m05_30_day_delinquency_rate", "m06_90_day_delinquency_rate"]), "same"),
    "M07,M08 @2025-12-31": (tq("loan_snapshots", "snapshot_date", D1231, ["m07_30_day_delinquent_balance", "m08_90_day_delinquent_balance"]), "same"),
    "M09 @2026-09-30": (tq("loan_snapshots", "snapshot_date", D0930, ["m09_90_day_delinquent_balance_share"]), "same"),
    "M11 @2025-12-31": (tq("loan_snapshots", "snapshot_date", D1231, ["m11_secured_balance_share"]), "same"),
    "M12,M13,M14 2025": (tq("new_loans", "orig_date", Y25, ["m12_new_loans", "m13_new_loan_volume", "m14_average_new_loan_size"]), "same"),
    "M15,M16,M18 2025": (tq("new_loans", "orig_date", Y25, ["m15_weighted_average_rate", "m16_weighted_average_term", "m18_usd_share_of_new_volume"]), "same"),
    "M12 by segment 2025": (tq("new_loans", "orig_date", Y25, ["m12_new_loans"], ["segment"]), "same"),
    "M20,M21,M22,M23 2025": (tq("applications_decided", "decision_date", Y25, ["m20_applications_decided", "m21_approvals", "m22_approval_rate", "m23_decline_rate"]), "same"),
    "M27,M28 2025": (tq("loan_payments_posted", "paid_date", Y25, ["m27_collections", "m28_interest_collected"]), "same"),
    "M29 2025": (tq("loan_installments", "due_date", Y25, ["m29_installments_due"]), "same"),
    "M40,M41,M43 @2026-09-30": (tq("deposit_snapshots", "snapshot_date", D0930, ["m40_deposit_balance", "m41_active_deposit_accounts", "m43_average_deposit_balance"]), "same"),
    "M42 @2026-09-30": (tq("deposit_snapshot_holders", "snapshot_date", D0930, ["m42_depositors"]), "same"),
    "M46 2025": (tq("deposit_outflows", "txn_date", Y25, ["m46_deposit_outflows"]), "same"),
    "M48 @2026-09-30": (tq("loan_to_deposit", "snapshot_date", D0930, ["m48_loan_to_deposit_ratio"]), "same"),
    "M49,M52 @2026-09-30": (tq("active_customers", "snapshot_date", D0930, ["m49_active_customers", "m52_products_per_active_customer"]), "same"),
    "M50 2025": (tq("new_customers", "created_at", Y25, ["m50_new_customers"]), "same"),
    "M54 2025": (tq("support_calls", "call_date", Y25, ["m54_support_calls"]), "same"),
    "M56 2025": (tq("complaints_opened", "opened_date", Y25, ["m56_complaints_opened"]), "same"),
    "M54 by segment 2025": (tq("support_calls", "call_date", Y25, ["m54_support_calls"], ["segment"]), "same"),
    # changed metrics: v2 is expected to differ from v1 (shows the change has an effect in the data)
    "M10 @2026-09-30": (tq("loan_snapshots", "snapshot_date", D0930, ["m10_modified_active_loans"]), "changed"),
    "M17 2025": (tq("new_borrowers", "first_orig_date", Y25, ["m17_new_borrowers"]), "changed"),
    # E9/E10: the data holds no same-day withdrawal (checked with SQL), so M19 and M24 keep their v1 values
    "M19 2025 (no same-day withdrawals in data)": (tq("applications_received", "received_date", Y25, ["m19_applications_received"]), "same"),
    "M24 2025 (no same-day withdrawals in data)": (tq("applications_decided", "decision_date", Y25, ["m24_withdrawals"]), "same"),
    "M25 2025": (tq("applications_decided", "decision_date", Y25, ["m25_median_days_to_decision"]), "changed"),
    "M26 2025": (tq("applications_decided", "decision_date", Y25, ["m26_pull_through_rate"]), "changed"),
    "M30 2025": (tq("loan_installments", "due_date", Y25, ["m30_on_time_payment_rate"]), "changed"),
    "M31 2026-08": (tq("loan_installments", "due_date", ["2026-08-01", "2026-08-31"], ["m31_missed_installments"]), "changed"),
    "M32 2025": (tq("charge_offs", "event_date", Y25, ["m32_gross_charge_offs"]), "changed"),
    "M33 2025": (tq("recoveries", "event_date", Y25, ["m33_recoveries"]), "changed"),
    "M34 2025": (tq("loan_losses", "event_date", Y25, ["m34_net_charge_offs"]), "changed"),
    "M35,M39 2025": (tq("loan_yield_ratios", "period_date", Y25, ["m35_net_charge_off_rate", "m39_portfolio_yield"]), "changed"),
    "M36 2025": (tq("interest_income", "accrual_month_end", Y25, ["m36_interest_income"]), "changed"),
    "M37 2025": (tq("fee_income", "fee_date", Y25, ["m37_net_fee_income"]), "changed"),
    "M38 2025": (tq("gross_revenue", "revenue_date", Y25, ["m38_gross_revenue"]), "changed"),
    "M44 Jan-Sep 2026": (tq("new_deposit_accounts", "opened_date", ["2026-01-01", "2026-09-30"], ["m44_new_deposit_accounts"]), "changed"),
    "M45 2025": (tq("deposit_inflows", "txn_date", Y25, ["m45_deposit_inflows"]), "changed"),
    "M47 2025": (tq("deposit_flows", "txn_date", Y25, ["m47_net_deposit_flow"]), "changed"),
    "M51 @2026-09-30": (tq("active_customers", "snapshot_date", D0930, ["m51_multi_product_customers"]), "changed"),
    "M53 @2026-09-30": (tq("households_with_active_loan", "snapshot_date", D0930, ["m53_households_with_an_active_loan"]), "changed"),
    "M55 2024-03": (tq("calls_per_active_customer", "period_date", ["2024-03-01", "2024-03-31"], ["m55_calls_per_1000_active_customers"]), "changed"),
    "M57 2025": (tq("complaints_resolved", "resolved_date", Y25, ["m57_complaints_resolved_within_56_days"]), "changed"),
    "M58,M59,M60 2025": (tq("campaign_contacts", "contact_date", Y25, ["m58_campaign_contacts", "m59_campaign_response_rate", "m60_consent_breaches"]), "changed"),
    "M02 by region @2024-06-30 (R8)": (tq("loan_snapshots", "snapshot_date", ["2024-06-30", "2024-06-30"], ["m02_active_loans"], ["region_code"]), "changed"),
    "M13 by branch 2025 (R10)": (tq("new_loans", "orig_date", Y25, ["m13_new_loan_volume"], ["branch_id"]), "changed"),
}
V1_NAMES = {"new_loans.r15": None,
            "complaints_resolved.m57_complaints_resolved_within_56_days": "complaints_resolved.m57_complaints_resolved_within_15_days"}


def run(port, out):
    res = {}
    for k, (qry, exp) in QUERIES.items():
        qq = json.loads(json.dumps(qry))
        if port == 4001:
            qq["measures"] = [V1_NAMES.get(m, m) for m in qq["measures"]]
        rows = cube(qq, port=port)
        norm = {}
        for r in rows:
            key = "|".join(str(r.get(d)) for d in qq["dimensions"]) or "total"
            for m in qq["measures"]:
                norm[key + ":" + m.split(".")[1].replace("_15_days", "_56_days")] = r.get(m)
        res[k] = norm
        print(k, json.dumps(norm)[:160])
    json.dump(res, open(out, "w"), indent=1)


def comp():
    a, b = json.load(open("v1_values.json")), json.load(open("v2_values.json"))
    out = []
    for k, (qry, exp) in QUERIES.items():
        x, y = a[k], b[k]
        same = set(x) == set(y) and all(close(x[i], y[i], 1e-9) for i in x)
        ok = same if exp == "same" else not same
        out.append({"query": k, "expected": exp, "ok": ok, "v1": x if len(x) <= 4 else f"{len(x)} values", "v2": y if len(y) <= 4 else f"{len(y)} values"})
        print(f"{'OK ' if ok else 'BAD'} {exp:7s} {k}: v1={json.dumps(x)[:120]} v2={json.dumps(y)[:120]}")
    json.dump(out, open("t_v1_v2.json", "w"), indent=1)
    print(sum(o["ok"] for o in out), "of", len(out), "as expected;",
          sum(1 for o in out if o["expected"] == "same" and o["ok"]), "unchanged queries equal")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), sys.argv[3])
    else:
        comp()
