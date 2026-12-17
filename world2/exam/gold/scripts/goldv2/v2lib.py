"""Shared helpers for building the version-2 gold: DB access, result normalisation, and
compare.py's match() run with a separate R15 threshold for each side."""
import datetime as dt
import decimal
import importlib.util
import json
import os
import re

import psycopg2

HERE = os.path.dirname(os.path.abspath(__file__))
INPUTS = os.path.join(HERE, "inputs")

_spec = importlib.util.spec_from_file_location("compare_official", os.path.join(INPUTS, "compare.py"))
compare = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(compare)

R15_V1 = 10
R15_V2 = 20

_conn = None


def conn():
    global _conn
    if _conn is None or _conn.closed:
        _conn = psycopg2.connect(host="127.0.0.1", port=5433, dbname="world2", user="w2_reader")
        _conn.set_session(readonly=True, autocommit=True)
    return _conn


def _norm(v):
    if isinstance(v, decimal.Decimal):
        return int(v) if v.as_tuple().exponent >= 0 else float(v)
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()
    return v


def run(sql):
    with conn().cursor() as cur:
        cur.execute("SET statement_timeout = '600s'")
        cur.execute(sql)
        cols = [c.name for c in cur.description]
        return [{c: _norm(v) for c, v in zip(cols, row)} for row in cur.fetchall()]


def suppress_with(cols, rows, thr):
    """compare.suppress with a given threshold (rows with 1..thr-1 customers are dropped when >1 row)."""
    if cols is None or "customers_behind" not in cols:
        return rows, 0
    i = cols.index("customers_behind")
    if len(rows) <= 1:
        return rows, 0
    keep = [r for r in rows if not (compare.num(r[i]) is not None and 1 <= compare.num(r[i]) <= thr - 1)]
    return keep, len(rows) - len(keep)


def match2(g_result, g_thr, c_result, c_thr):
    """compare.match(), unchanged, except that the gold side is suppressed at g_thr and the
    candidate side at c_thr (match() calls suppress() once for each side, gold first)."""
    order = [g_thr, c_thr]
    calls = {"n": 0}
    orig = compare.suppress

    def patched(cols, rows):
        thr = order[min(calls["n"], 1)]
        calls["n"] += 1
        return suppress_with(cols, rows, thr)

    compare.suppress = patched
    try:
        return compare.match(*compare.rows_of(g_result), *compare.rows_of(c_result))
    finally:
        compare.suppress = orig


def left_out(result, thr):
    cols, rows = compare.rows_of(result)
    return suppress_with(cols, rows, thr)[1]


def jdump(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
