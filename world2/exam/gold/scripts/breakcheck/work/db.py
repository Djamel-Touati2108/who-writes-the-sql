import json, sys, decimal, datetime
import psycopg2
sys.path.insert(0, '/home/claude/w2build/breakcheck/inputs')
from compare import match, rows_of

_conn = None
def conn():
    global _conn
    if _conn is None:
        _conn = psycopg2.connect(host='127.0.0.1', port=5433, dbname='world2', user='w2_reader')
        _conn.autocommit = True
    return _conn

def conv(v):
    if isinstance(v, decimal.Decimal):
        return float(v)
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.isoformat()
    return v

def run(sql, timeout_ms=600000):
    c = conn().cursor()
    c.execute(f"SET statement_timeout = {timeout_ms}")
    c.execute(sql)
    cols = [d[0] for d in c.description]
    return [dict(zip(cols, [conv(v) for v in r])) for r in c.fetchall()]

def cmp(gold_rows, rows):
    return match(*rows_of(gold_rows), *rows_of(rows))
