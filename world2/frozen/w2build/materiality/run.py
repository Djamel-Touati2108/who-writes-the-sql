"""Materiality runner.

python3 run.py                 # all changes
python3 run.py E5 C7           # only these changes (results merged into out/materiality.json)
"""
import os, sys, json, time, hashlib, pickle, gc
import numpy as np, pandas as pd
import lib
from lib import fetch, add_grains, probes_for, compare_probes, GRAINS
from metrics import METRICS, FACTS, fact_sql, fact_cte

HERE = lib.HERE
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "out")
os.makedirs(WORK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

CH = json.load(open(os.path.join(HERE, "inputs", "changes.json")))
CHANGES = {c["id"]: c for c in CH["metric_edits"] + CH["rule_changes"]}

_fact_mem = {}


def load_fact(name, cfg):
    sql = fact_sql(name, cfg)
    h = hashlib.sha1(sql.encode()).hexdigest()[:16]
    if h in _fact_mem:
        return _fact_mem[h]
    p = os.path.join(WORK, f"fact_{name}_{h}.pkl")
    if os.path.exists(p):
        df = pd.read_pickle(p)
    else:
        t = time.time()
        df = fetch(sql)
        for c in df.columns:
            if df[c].dtype == object and c not in ("d",):
                if df[c].map(lambda x: isinstance(x, (str, type(None)))).all():
                    df[c] = df[c].astype("category")
        for c in ("bal", "amt", "prin", "cr", "dr"):
            if c in df.columns:
                df[c] = df[c].astype(float)
        df.to_pickle(p)
        print(f"   fetched {name} {len(df)} rows in {time.time()-t:.1f}s", flush=True)
    if len(_fact_mem) > 6:
        _fact_mem.clear(); gc.collect()
    _fact_mem[h] = df
    return df


def metric_frame(mid, cfg):
    m = METRICS[mid]
    parts = []
    for fn in m["facts"]:
        df = load_fact(fn, cfg).copy()
        df["src"] = fn
        if m.get("r13") and fn == "lsnap":
            df = df.assign(part="bal", amt=df["bal"])
        parts.append(df)
    df = pd.concat(parts, ignore_index=True) if len(parts) > 1 else parts[0]
    for c in df.columns:
        if c in ("product", "family", "currency", "region", "segment", "age_band", "branch", "officer", "channel",
                 "fee_type", "reason", "category", "campaign", "campaign_channel", "part", "src"):
            df[c] = df[c].astype(object).where(df[c].notna(), None)
    if m.get("prep"):
        df = m["prep"](df, cfg)
    if m.get("part"):
        df = df[df["part"] == m["part"]]
    if m.get("pop_filter"):
        df = df[df[m["pop_filter"]].astype(bool)]
    df = add_grains(df.copy(), m["kind"])
    return df


def spec_for(mid, cfg):
    m = METRICS[mid]
    spec = dict(m["spec"])
    if m.get("r13"):
        from metrics import f_r13
        spec["f"] = lambda s: f_r13(s, cfg)
    if m.get("m55"):
        from metrics import f_m55
        spec["f"] = lambda s: f_m55(s, cfg)
    return spec


def run_metric(mid, cfg):
    cfg = frozenset(cfg)
    tag = "v1" if not cfg else "_".join(sorted(cfg))
    p = os.path.join(WORK, f"probes_{mid}_{tag}.pkl")
    if os.path.exists(p):
        return pickle.load(open(p, "rb"))
    t = time.time()
    m = METRICS[mid]
    df = metric_frame(mid, cfg)
    res = probes_for(mid, df, spec_for(mid, cfg), GRAINS[m["kind"]], [d for d in m["dims"] if d != "collateral"] +
                     (["collateral"] if "collateral" in m["dims"] else []))
    pickle.dump(res, open(p, "wb"))
    print(f"  {mid} {tag}: {len(res)} probes in {time.time()-t:.1f}s", flush=True)
    return res


# ------------------------------------------------------------------ example SQL

def example_sql(mid, cfg):
    m = METRICS[mid]
    fn = m["facts"][0]
    base = fact_cte(fn, cfg)
    if m["kind"] == "snapshot":
        per = "f.d"
    else:
        per = "date_trunc('month', f.d)::date"
    ec = (", ec AS (SELECT loan_id AS ent, customer_id FROM loan_borrowers UNION ALL "
          "SELECT account_id + 10000000, customer_id FROM account_holders UNION ALL "
          "SELECT customer_id + 20000000, customer_id FROM customers)\n")
    if m.get("sqlv") and len(m["facts"]) == 1:
        where = ""
        if m.get("part"):
            where = f"WHERE f.part = '{m['part']}' "
        if m.get("pop_filter"):
            where = "WHERE " + SQLWHERE[m["pop_filter"]] + " "
        return (base + ec +
                f"SELECT v.period, v.value, c.customers_behind\n"
                f"FROM (SELECT {per} AS period, {m['sqlv']} AS value FROM f {where}GROUP BY 1) v\n"
                f"JOIN (SELECT {per} AS period, count(DISTINCT ec.customer_id) AS customers_behind FROM f JOIN ec ON ec.ent = f.ent {where}GROUP BY 1) c\n"
                f"  USING (period) ORDER BY 1;  -- total by period; add a dimension column to GROUP BY for breakdowns")
    # multi-fact metrics: give each record-level fact and the aggregation rule
    txt = []
    for fn in m["facts"]:
        txt.append(f"-- fact {fn}\n" + fact_sql(fn, cfg) + ";")
    txt.append("-- aggregation (run.py / metrics.py): " + AGG_NOTE.get(mid, "see metrics.py spec") +
               "; customers_behind = distinct customers (any role) of the population records in the row")
    return "\n".join(txt)


SQLWHERE = {"appr": "f.decision = 'approved'", "act": "f.act", "has_cr": "f.has_cr", "has_dr": "f.has_dr",
            "counted": "f.counted", "breach": "NOT f.counted"}

AGG_NOTE = {
    "M35": "value = 100 * (sum chargeoff amt - sum recovery amt) * 12 / sum(month-end balances) [v1 R13]; "
           "with C5: 100 * net * 365 / sum(month-end balance * days in its month)",
    "M39": "value = 100 * sum(accrual amt) * 12 / sum(month-end balances) [v1 R13]; with C5: 100 * accruals * 365 / sum(balance * days in month)",
    "M38": "value = sum(amt) over accrual rows (calendar month of accrual_month_end) plus fee rows (fee_date)",
    "M48": "value = 100 * sum(loan bal) / sum(deposit bal) on the same snapshot date",
    "M49": "value = count(DISTINCT cust) over the union of both facts",
    "M51": "per (d, cust) count distinct product (v1) or product family (E16) over the union; value = customers with 2 or more",
    "M52": "value = count of distinct (cust, product) pairs / count(DISTINCT cust) over the union",
    "M55": "value = 1000 * calls in the month / distinct M49 customers at that month-end (E30: at the previous month-end; Nov 2023 has none)",
}


# ------------------------------------------------------------------ changes

ALL = sorted(METRICS)
SAMPLE = None  # filled below if needed


def plan(cid):
    c = CHANGES[cid]
    if c["kind"] == "metric_edit":
        return [c["metric"]] + c.get("also_affects", [])
    return list(c["touches_metrics"])


def v2_cfg(cid):
    # change ids whose effect is purely in reporting (no SQL difference)
    if cid in ("C3", "C4", "C10"):
        return frozenset()
    return frozenset([cid])


def transform_for(cid):
    if cid == "C3":
        def tr(rows, k):
            # v2 R15 hides rows with 1-19 customers; compare.py hides 1-9. Mark 10-19 as hidden (cb -> 9)
            # so match() leaves them out and counts them, exactly as it does for 1-9 rows.
            if len(rows) <= 1:  # compare.py never suppresses a single-row result; keep that convention
                return rows
            out = []
            for r in rows:
                r = list(r)
                if 10 <= r[-1] <= 19:
                    r[-1] = 9
                out.append(r)
            return out
        return tr
    return None


def refused_for(cid):
    if cid == "C4":
        return lambda k: k[2] == "age_band"  # v2 R17: M15/M16 by age band are refused
    return None


from notes import NOTES, SQL_V2_COMMENT, c3_hidden


def run_change(cid):
    mets = plan(cid)
    cfg2 = v2_cfg(cid)
    total, ndiff, largest, ex_all, per_metric = 0, 0, None, [], {}
    for mid in mets:
        p1 = run_metric(mid, frozenset())
        p2 = run_metric(mid, cfg2) if cfg2 else p1
        n, d, lg, ex = compare_probes(p1, p2, transform_for(cid), refused_for(cid))
        per_metric[mid] = {"probes": n, "differ": d, "largest_difference": lg}
        total += n; ndiff += d
        if lg:
            lg = dict(lg, metric=mid)
            per_metric[mid]["largest_difference"] = lg
        ex_all += [dict(e, metric=mid) for e in ex[:2]]
    # overall largest difference: units differ across metrics, so for a metric edit take the edited metric's
    # largest absolute difference (falling back to the others); for a rule change take the largest relative one.
    # overall largest difference: units differ across metrics, so take the largest absolute difference within the
    # first affected metric (in the order listed) that differs; every metric's own largest is in per_metric.
    for mid in mets:
        if per_metric[mid].get("largest_difference"):
            largest = per_metric[mid]["largest_difference"]
            break
    ex_metric = mets[0]
    rec = {
        "id": cid,
        "material": ndiff > 0,
        "probes_run": total,
        "probes_differ": ndiff,
        "largest_difference": largest,
        "affected_metrics": mets,
        "per_metric": per_metric,
        "v1_sql_example": example_sql(ex_metric, frozenset()),
        "v2_sql_example": example_sql(ex_metric, cfg2),
        "differing_probe_examples": ex_all[:6],
        "note": "",
    }
    return rec


if __name__ == "__main__":
    ids = sys.argv[1:] or list(CHANGES)
    outp = os.path.join(OUT, "materiality.json")
    prev = {r["id"]: r for r in json.load(open(outp))} if os.path.exists(outp) else {}
    for cid in ids:
        t = time.time()
        print(f"== {cid}", flush=True)
        rec = run_change(cid)
        old = prev.get(cid, {})
        rec["note"] = NOTES.get(cid, "")
        if cid in SQL_V2_COMMENT:
            rec["v2_sql_example"] = SQL_V2_COMMENT[cid] + "\n" + rec["v2_sql_example"]
        if cid == "C3":
            rec["rows_newly_hidden"] = c3_hidden()
        prev[cid] = rec
        print(f"== {cid}: material={rec['material']} probes={rec['probes_run']} differ={rec['probes_differ']} "
              f"largest={rec['largest_difference']} ({time.time()-t:.0f}s)", flush=True)
        order = [c for c in CHANGES if c in prev]
        json.dump([prev[c] for c in order], open(outp, "w"), indent=1, default=str)
