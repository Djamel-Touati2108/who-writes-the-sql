"""Shared helpers for the independent world2 data check. Read-only access only."""
import datetime as dt
import json
import os

import psycopg2

HERE = os.path.dirname(os.path.abspath(__file__))
DSN = dict(host="127.0.0.1", port=5433, user="postgres", dbname="world2")
DATA_START = dt.date(2023, 11, 1)
DATA_END = dt.date(2026, 9, 30)
TEST_DOMAIN = "@test.harbourline.ca"


def connect():
    c = psycopg2.connect(**DSN)
    c.set_session(readonly=True, autocommit=True)
    cur = c.cursor()
    cur.execute("SET default_transaction_read_only = on")
    cur.execute("SET statement_timeout = '900s'")
    cur.execute("SET work_mem = '256MB'")
    return c


class DB:
    def __init__(self):
        self.c = connect()
        self.log = []  # (check_id, sql)
        self.current = None

    def q(self, sql, args=None):
        self.log.append((self.current, sql.strip()))
        cur = self.c.cursor()
        cur.execute(sql, args)
        if cur.description is None:
            return []
        return cur.fetchall()

    def q1(self, sql, args=None):
        r = self.q(sql, args)
        return r[0] if r else None

    def v(self, sql, args=None):
        r = self.q1(sql, args)
        return r[0] if r else None


def month_ends(start=dt.date(2023, 11, 30), end=DATA_END):
    out = []
    y, m = start.year, start.month
    while True:
        nm = dt.date(y + (m == 12), m % 12 + 1, 1)
        d = nm - dt.timedelta(days=1)
        if d > end:
            break
        out.append(d)
        y, m = nm.year, nm.month
    return out


# ---------- independent Bank of Canada publication calendar ----------

def nth_weekday(y, m, wd, n):
    d = dt.date(y, m, 1)
    d += dt.timedelta(days=(wd - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def easter(y):
    a = y % 19; b = y // 100; c = y % 100; d = b // 4; e = b % 4
    f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30
    i = c // 4; k = c % 4; l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31; day = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(y, month, day)


def boc_holidays(y):
    """Bank of Canada closures (Ottawa): fixed-date holidays move to the next weekday."""
    hs = set()

    def fixed(d):
        while d.weekday() >= 5 or d in hs:
            d += dt.timedelta(days=1)
        hs.add(d)

    fixed(dt.date(y, 1, 1))
    hs.add(nth_weekday(y, 2, 0, 3))                         # Family Day
    hs.add(easter(y) - dt.timedelta(days=2))                # Good Friday
    may25 = dt.date(y, 5, 25)
    hs.add(may25 - dt.timedelta(days=(may25.weekday() - 0) % 7 or 7))  # Victoria Day
    fixed(dt.date(y, 7, 1))
    hs.add(nth_weekday(y, 8, 0, 1))                         # Civic Holiday
    hs.add(nth_weekday(y, 9, 0, 1))                         # Labour Day
    if y >= 2021:
        fixed(dt.date(y, 9, 30))                            # Truth and Reconciliation
    hs.add(nth_weekday(y, 10, 0, 2))                        # Thanksgiving
    fixed(dt.date(y, 11, 11))                               # Remembrance Day
    # Christmas and Boxing Day
    c = dt.date(y, 12, 25)
    b = dt.date(y, 12, 26)
    if c.weekday() == 5:      # Sat -> Mon, Boxing Sun -> Tue
        hs.update({c + dt.timedelta(2), c + dt.timedelta(3)})
    elif c.weekday() == 6:    # Sun -> Mon/Tue
        hs.update({c + dt.timedelta(1), c + dt.timedelta(2)})
    elif c.weekday() == 4:    # Fri, Boxing Sat -> Mon
        hs.update({c, c + dt.timedelta(3)})
    else:
        hs.update({c, b})
    return hs


def boc_publication_days(start, end):
    hol = set()
    for y in range(start.year, end.year + 1):
        hol |= boc_holidays(y)
    out = []
    d = start
    while d <= end:
        if d.weekday() < 5 and d not in hol:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def real_boc_days(start, end):
    """Cached Bank of Canada Valet FXUSDCAD observations (ref/boc_fxusdcad.json), if present."""
    p = os.path.join(HERE, "ref", "boc_fxusdcad.json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p))
    return sorted(dt.date.fromisoformat(o["d"]) for o in d["observations"]
                  if "FXUSDCAD" in o and start.isoformat() <= o["d"] <= end.isoformat())


# ---------- independent fiscal calendar (A5 / R7) ----------

def fy_start(fy):
    nov1 = dt.date(fy - 1, 11, 1)
    back = (nov1.weekday() + 1) % 7          # days since previous Sunday
    return nov1 - dt.timedelta(days=back) if back <= 3 else nov1 + dt.timedelta(days=7 - back)


def fiscal_rows(first=dt.date(2023, 10, 29), last=dt.date(2026, 10, 31)):
    rows = {}
    for fy in range(first.year, last.year + 2):
        s, e = fy_start(fy), fy_start(fy + 1)
        weeks = (e - s).days // 7
        plen = [4, 4, 5] * 4
        if weeks == 53:
            plen[11] += 1
        assert sum(plen) == weeks, (fy, weeks)
        d = s
        wk = 0
        for p, n in enumerate(plen, start=1):
            for _ in range(n):
                wk += 1
                for _ in range(7):
                    if first <= d <= last:
                        rows[d] = (fy, (p - 1) // 3 + 1, p, wk)
                    d += dt.timedelta(days=1)
    return rows
