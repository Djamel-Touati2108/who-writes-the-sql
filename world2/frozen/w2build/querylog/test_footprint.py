#!/usr/bin/env python3
"""Check that every planted error changes the SQL text: render each template with an error, then with the
same fixed choices and no error, and flag identical pairs."""
import datetime as dt
import random
import copy

import psycopg2

import gen_querylog as G
import periods
from templates_metrics import TEMPLATES

conn = psycopg2.connect(G.DSN)
cur = conn.cursor()
cur.execute("SELECT calendar_date, fiscal_year, fiscal_quarter, fiscal_period FROM fiscal_calendar ORDER BY 1")
periods.load_fiscal(cur.fetchall())
rng = random.Random(3)
noop = 0
for tid, t in TEMPLATES.items():
    for e in sorted(t["errors"]):
        for trial in range(6):
            ts = dt.datetime(2026, 9, 20, 10) if e in G.ERR_MIN_TS else dt.datetime(rng.choice([2024, 2025, 2026]), rng.randint(2, 8), 10, 10)
            if not G.feasible(t, [e], ts.date()):
                continue
            team = rng.choice(list(t["teams"]))
            u = rng.choice([x for x in G.USERS if x[1] == team])
            g = G.Generator(seed=rng.randrange(10**6))
            r = g.new_recipe(u, ts, tid, [e])
            r["comment"] = None
            r["style"]["semicolon"] = False
            s1 = g.render(r, ts)
            r2 = copy.deepcopy(r)
            r2["errors"] = []
            s2 = g.render(r2, ts)
            if s1 == s2:
                noop += 1
                print("NOOP", tid, e, r["fixed"], r["style"]["test"], r["style"]["fx"])
print("noop cases", noop)
