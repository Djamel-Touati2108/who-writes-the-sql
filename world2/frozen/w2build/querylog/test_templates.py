#!/usr/bin/env python3
"""Smoke test: render every template correctly and with each error it supports, run each on the database."""
import datetime as dt
import random
import sys
import time

import psycopg2

import gen_querylog as G
import periods
from templates_metrics import TEMPLATES

conn = psycopg2.connect(G.DSN)
conn.autocommit = True
cur = conn.cursor()
cur.execute("SELECT calendar_date, fiscal_year, fiscal_quarter, fiscal_period FROM fiscal_calendar ORDER BY 1")
periods.load_fiscal(cur.fetchall())
cur.execute("SET statement_timeout = 30000")
only = sys.argv[1:] or None
rng = random.Random(1)
users = {u[1]: u for u in G.USERS}
allerr = set()
fails = 0
for tid, t in TEMPLATES.items():
    if only and not any(tid.startswith(o) for o in only):
        continue
    allerr |= t["errors"]
    team = max(t["teams"], key=t["teams"].get)
    cases = [[]] + [[e] for e in sorted(t["errors"])]
    for errs in cases:
        ts = dt.datetime(2026, 9, 20, 10) if any(e in G.ERR_MIN_TS for e in errs) else dt.datetime(2025, rng.randint(2, 12), 10, 10)
        if errs and not G.feasible(t, errs, ts.date()):
            print("INFEASIBLE", tid, errs)
            continue
        for team2 in ([team] if errs else list(t["teams"])):
            g = G.Generator(seed=rng.randrange(10**6))
            r = g.new_recipe(users[team2], ts, tid, errs)
            try:
                sql = g.render(r, ts)
            except Exception as exc:
                print("RENDER", tid, errs, repr(exc)); fails += 1; continue
            s = time.time()
            try:
                cur.execute(sql); cur.fetchall()
                el = time.time() - s
                if el > 8:
                    print(f"SLOW {el:.1f}s", tid, errs)
            except Exception as exc:
                fails += 1
                print("FAIL", tid, errs, str(exc).splitlines()[0])
                print(sql)
                print("-" * 60)
print("errors covered by templates:", len(allerr), sorted(set(f"E-{i:02d}" for i in range(1, 65)) - allerr))
print("fails", fails)
