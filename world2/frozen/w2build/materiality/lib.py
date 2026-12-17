"""Shared helpers: database access, common SQL pieces, probe grid, aggregation, comparison.

cfg is a frozenset of change ids that are applied (empty = version 1 of the manual).
"""
import os, sys, pickle, time, datetime as dt
import numpy as np, pandas as pd, psycopg2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "inputs"))
from compare import match  # official comparison

DSN = "host=127.0.0.1 port=5433 dbname=world2 user=w2_reader"
_conn = None


def conn():
    global _conn
    if _conn is None:
        _conn = psycopg2.connect(DSN)
        _conn.set_session(readonly=True, autocommit=True)
    return _conn


def fetch(sql):
    cur = conn().cursor()
    cur.execute(sql)
    cols = [c.name for c in cur.description]
    df = pd.DataFrame(cur.fetchall(), columns=cols)
    cur.close()
    return df


# ---------------------------------------------------------------- SQL pieces

def test_pred(cfg):
    if "C1" in cfg:  # v2 R3: two domains, case-insensitive
        return "(lower(email) LIKE '%@test.harbourline.ca' OR lower(email) LIKE '%@qa.harbourline.ca')"
    return "email LIKE '%@test.harbourline.ca'"


def header(cfg):
    """Common CTEs. Unreferenced CTEs are not executed by Postgres."""
    branch = "l.booking_branch_id" if "C9" in cfg else "h.branch_id"  # R10
    return f"""WITH test AS (SELECT customer_id FROM customers WHERE {test_pred(cfg)}),
fxd AS (  -- R2: USD rate on each day, latest earlier publication day if none that day
  SELECT g::date AS d, r.cad_per_unit AS usd
  FROM generate_series(date '2023-10-03', date '2026-10-31', interval '1 day') g
  CROSS JOIN LATERAL (SELECT cad_per_unit FROM fx_rates
                      WHERE currency_code = 'USD' AND rate_date <= g::date
                      ORDER BY rate_date DESC LIMIT 1) r),
fxm AS (  -- monthly mean USD rate (used only by change C2)
  SELECT date_trunc('month', rate_date)::date AS m, avg(cad_per_unit) AS usd
  FROM fx_rates WHERE currency_code = 'USD' GROUP BY 1),
la AS (  -- non-test loans with their attributes; branch per R10
  SELECT l.loan_id, l.application_id, l.officer_id, l.product_code AS product, p.product_family AS family,
         l.currency_code AS currency, l.principal, l.annual_rate_bps, l.term_months, l.orig_date,
         l.status, l.closed_date, pb.customer_id AS pc, {branch} AS branch, ap.channel
  FROM loans l
  JOIN loan_borrowers pb ON pb.loan_id = l.loan_id AND pb.role = 'primary'
  JOIN products p ON p.product_code = l.product_code
  LEFT JOIN officer_branch_history h ON h.officer_id = l.officer_id AND h.valid_from <= l.orig_date
       AND (h.valid_to IS NULL OR l.orig_date < h.valid_to)
  LEFT JOIN loan_applications ap ON ap.application_id = l.application_id
  WHERE pb.customer_id NOT IN (SELECT customer_id FROM test)),
aa AS (  -- non-test deposit accounts with their attributes
  SELECT d.account_id, d.product_code AS product, p.product_family AS family, d.currency_code AS currency,
         d.opened_date, d.closed_date, d.branch_id AS branch, ph.customer_id AS pc
  FROM deposit_accounts d
  JOIN account_holders ph ON ph.account_id = d.account_id AND ph.role = 'primary'
  JOIN products p ON p.product_code = d.product_code
  WHERE ph.customer_id NOT IN (SELECT customer_id FROM test))
"""


def cls(a, cust, date, cfg):
    """Classify customer `cust` on `date`: region (R8), segment and age band (R9).
    Returns (select_list, join_clauses) using alias prefix a."""
    if "C8" in cfg:  # v2 R8: address valid on the metric's date
        rj = f"LEFT JOIN addresses {a}r ON {a}r.customer_id = {cust} AND {a}r.valid_from <= {date} AND ({a}r.valid_to IS NULL OR {date} < {a}r.valid_to)"
    else:  # v1 R8: current address
        rj = f"LEFT JOIN addresses {a}r ON {a}r.customer_id = {cust} AND {a}r.valid_to IS NULL"
    age = (f"(extract(year from {date}) - extract(year from {a}c.birth_date) - CASE WHEN "
           f"(extract(month from {date}), extract(day from {date})) < (extract(month from {a}c.birth_date), extract(day from {a}c.birth_date)) "
           f"THEN 1 ELSE 0 END)")
    sel = (f"{a}r.province_code AS region, {a}s.segment AS segment, "
           f"CASE WHEN {age} < 30 THEN 'under 30' WHEN {age} < 45 THEN '30 to 44' WHEN {age} < 60 THEN '45 to 59' ELSE '60 and over' END AS age_band")
    joins = (f"JOIN customers {a}c ON {a}c.customer_id = {cust}\n"
             f"LEFT JOIN customer_segment_history {a}s ON {a}s.customer_id = {cust} AND {a}s.valid_from <= {date} AND ({a}s.valid_to IS NULL OR {date} < {a}s.valid_to)\n"
             f"{rj}")
    return sel, joins


def fxj(alias, date, cfg, monthly_avg=False):
    """Join giving the USD rate for `date` (R2). monthly_avg=True for C2's amounts."""
    if monthly_avg and "C2" in cfg:
        return f"LEFT JOIN fxm {alias} ON {alias}.m = date_trunc('month', {date})::date"
    return f"LEFT JOIN fxd {alias} ON {alias}.d = {date}"


def cad(amount, cur, alias):
    return f"({amount}) * (CASE WHEN {cur} = 'USD' THEN {alias}.usd ELSE 1 END) / 100.0"


# ---------------------------------------------------------------- reference data

_ref = {}


def entmap():
    """ent -> customer (any role). loans: loan_id; accounts: account_id+1e7; customers: id+2e7."""
    if "ent" not in _ref:
        lb = fetch("SELECT loan_id AS ent, customer_id AS cust FROM loan_borrowers")
        ah = fetch("SELECT account_id + 10000000 AS ent, customer_id AS cust FROM account_holders")
        cu = fetch("SELECT customer_id + 20000000 AS ent, customer_id AS cust FROM customers")
        _ref["ent"] = pd.concat([lb, ah, cu], ignore_index=True)
    return _ref["ent"]


def collmap():
    if "coll" not in _ref:
        _ref["coll"] = fetch("""SELECT l.loan_id AS ent, coalesce(c.collateral_type, 'none') AS collateral
            FROM loans l LEFT JOIN (SELECT DISTINCT loan_id, collateral_type FROM loan_collateral) c ON c.loan_id = l.loan_id""")
    return _ref["coll"]


def fiscal():
    if "fis" not in _ref:
        f = fetch("SELECT calendar_date, fiscal_year, fiscal_quarter, fiscal_period FROM fiscal_calendar")
        _ref["fis"] = {r.calendar_date: (r.fiscal_year, r.fiscal_quarter, r.fiscal_period) for r in f.itertuples()}
    return _ref["fis"]


GRAINS = {
    "snapshot": ["snapshot_date"],
    "calendar": ["month", "quarter", "year"],
    "month": ["month"],
    "flow": ["month", "quarter", "year", "fiscal_period", "fiscal_quarter", "fiscal_year"],
}


def add_grains(df, kind):
    fis = fiscal()
    ud = pd.Series(df["d"].unique())
    lab = {}
    for d in ud:
        if isinstance(d, pd.Timestamp):
            d = d.date()
        L = {"snapshot_date": d.isoformat(), "month": f"{d.year}-{d.month:02d}",
             "quarter": f"{d.year}-Q{(d.month - 1) // 3 + 1}", "year": str(d.year)}
        if d in fis:
            fy, fq, fp = fis[d]
            L.update(fiscal_period=f"FY{fy}-P{fp:02d}", fiscal_quarter=f"FY{fy}-Q{fq}", fiscal_year=f"FY{fy}")
        lab[d] = L
    for g in GRAINS[kind]:
        mp = {d: L[g] for d, L in lab.items() if g in L}
        df[g] = pd.Categorical(df["d"].map(mp))
    return df


# ---------------------------------------------------------------- aggregation

def aggregate(df, G, spec):
    """Return DataFrame indexed by G with columns value, cb."""
    gb = df.groupby(G, observed=True, sort=False)
    parts = []
    if spec.get("sum"):
        parts.append(gb[spec["sum"]].sum())
    for name, col in spec.get("nuniq", {}).items():
        sub = df if not spec.get("nuniq_where", {}).get(name) else df[df[spec["nuniq_where"][name]]]
        parts.append(sub.groupby(G, observed=True, sort=False)[col].nunique().rename(name))
    if spec.get("median"):
        parts.append(gb[spec["median"]].median().rename("median"))
    parts.append(gb.size().rename("_n"))  # defines which groups exist (population records present)
    s = pd.concat(parts, axis=1)
    for c in s.columns:
        s[c] = s[c].fillna(0) if c != "median" else s[c]
    with np.errstate(divide="ignore", invalid="ignore"):
        val = spec["f"](s)
    val = pd.Series(val, index=s.index).astype(float).replace([np.inf, -np.inf], np.nan)
    pop = df[df[spec["pop"]]] if spec.get("pop") else df
    em = entmap()
    u = pop[G + ["ent"]].drop_duplicates().merge(em, on="ent")
    cb = u.drop_duplicates(G + ["cust"]).groupby(G, observed=True, sort=False).size()
    out = pd.DataFrame({"value": val})
    out["cb"] = cb.reindex(out.index).fillna(0).astype(int)
    return out


def probes_for(metric, df, spec, grains, dims, collateral=False):
    """Run the probe grid. Returns {(grain, period, dim): rows}."""
    res = {}
    for g in grains:
        for dim in ["total"] + dims:
            if dim == "collateral":
                d2 = df.merge(collmap(), on="ent")
                agg = aggregate(d2, [g, "collateral"], spec)
            elif dim == "total":
                agg = aggregate(df, [g], spec)
            else:
                agg = aggregate(df, [g, dim], spec)
            agg = agg.reset_index()
            for period, sub in agg.groupby(g, observed=True, sort=False):
                rows = []
                for r in sub.itertuples(index=False):
                    r = r._asdict()
                    v = r["value"]
                    v = None if v is None or (isinstance(v, float) and np.isnan(v)) else round(float(v), 6)
                    if dim == "total":
                        rows.append([v, int(r["cb"])])
                    else:
                        k = r[dim]
                        k = None if k is None or (isinstance(k, float) and np.isnan(k)) else str(k)
                        rows.append([k, v, int(r["cb"])])
                rows.sort(key=lambda x: str(x[0]))
                res[(g, str(period), dim)] = rows
    return res


def cols_for(dim):
    return ["value", "customers_behind"] if dim == "total" else [dim, "value", "customers_behind"]


def compare_probes(p1, p2, transform_v2=None, refused_v2=None):
    """Compare two probe dicts with compare.match. Missing key = empty result.
    refused_v2(key) -> True if version 2 refuses that probe (no result)."""
    keys = sorted(set(p1) | set(p2))
    n_diff, largest, examples = 0, None, []
    for k in keys:
        r1, r2 = p1.get(k, []), p2.get(k, [])
        cols = cols_for(k[2])
        if refused_v2 and refused_v2(k):
            ok, why = match(cols, r1, None, None)
            if not ok:
                n_diff += 1
                if len(examples) < 5:
                    examples.append({"probe": list(k), "why": "v2 refuses (" + why + ")"})
            continue
        if transform_v2:
            r2 = transform_v2(r2, k)
        if r1 == r2:
            ok, why = True, "identical"
        else:
            ok, why = match(cols, [list(x) for x in r1], cols, [list(x) for x in r2])
        if not ok:
            n_diff += 1
            d = diff_detail(k, r1, r2)
            if d and (largest is None or d["abs"] > largest["abs"]):
                largest = d
            if len(examples) < 5:
                examples.append({"probe": list(k), "why": why})
    return len(keys), n_diff, largest, examples


def visible(rows):
    """Rows left after compare.py's R15 suppression (customers_behind 1-9 hidden when more than one row)."""
    if len(rows) <= 1:
        return rows
    return [r for r in rows if not (1 <= r[-1] <= 9)]


def diff_detail(k, r1, r2):
    """Largest value difference between v1 and v2 among rows a reader would see (after R15)."""
    r1, r2 = visible(r1), visible(r2)
    dim = k[2]
    if dim == "total":
        m1 = {"total": (r1[0][0], r1[0][1])} if r1 else {}
        m2 = {"total": (r2[0][0], r2[0][1])} if r2 else {}
    else:
        m1 = {r[0]: (r[1], r[2]) for r in r1}
        m2 = {r[0]: (r[1], r[2]) for r in r2}
    best = None
    for key in set(m1) | set(m2):
        a = m1.get(key, (None, None))[0]
        b = m2.get(key, (None, None))[0]
        if a == b:
            continue
        if a is not None and b is not None:
            ab = abs(a - b)
            rel = ab / abs(a) if a else None
        else:
            ab = abs(a if a is not None else b)
            rel = None
        if best is None or ab > best["abs"]:
            best = {"abs": round(ab, 6), "rel": None if rel is None else round(rel, 6), "grain": k[0], "period": k[1],
                    "dim": k[2], "row": key, "v1": a, "v2": b}
    if best is None:  # only customers_behind / suppression differs
        best = {"abs": 0.0, "rel": None, "grain": k[0], "period": k[1], "dim": k[2], "row": None,
                "v1": None, "v2": None, "note": "values equal; customers_behind or suppression differs"}
    return best
