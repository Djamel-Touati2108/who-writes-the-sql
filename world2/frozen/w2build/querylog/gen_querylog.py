#!/usr/bin/env python3
"""Generate a synthetic two-year query log for Harbourline Bank analysts.

Usage:
  python3 gen_querylog.py                 # generate, validate on the database, write out/
  python3 gen_querylog.py --no-validate   # generate only

Writes out/query_log.jsonl, out/query_log_key.jsonl and out/summary.md.

Model: each analyst keeps a personal library of "recipes" (a template plus fixed
choices: breakdown, period kind, filter, writing style, and any planted errors).
Most queries re-run a recipe with the period moved to the query date; some copy a
teammate's recipe (copy-paste, errors included); the rest write a new recipe.
"""
import argparse
import collections
import datetime as dt
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import psycopg2  # noqa: E402

import periods  # noqa: E402
import templates_metrics  # noqa: E402,F401
import templates_uncovered  # noqa: E402,F401
from lib_sql import lower_keywords  # noqa: E402
from templates_metrics import TEMPLATES  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DSN = "host=127.0.0.1 port=5433 dbname=world2 user=w2_reader"
SEED = 20261213
TARGET = 3000
TS_START = dt.datetime(2024, 1, 1)
TS_END = dt.datetime(2026, 9, 30, 23, 59)

# ------------------------------------------------------------------ errors that force a breakdown or a period shape

ERR_DIMS = {
    "E-56": {"segment"}, "E-05": {"segment"}, "E-58": {"segment"}, "E-39": {"segment"},
    "E-38": {"segment", "branch"}, "E-57": {"region"}, "E-59": {"region"}, "E-60": {"age_band"},
    "E-07": {"branch"}, "E-08": {"branch"}, "E-09": {"branch"},
    "E-54": {"segment", "region", "age_band"},
    "E-14": {"none", "product", "product_family", "currency", "branch", "acct_branch", "officer", "fee_type", "source_type"},
    "E-62": {"product"}, "E-04": {"collateral_type"}, "E-63": {"call_branch"}, "E-64": {"segment", "age_band"},
    "E-61": {"product", "branch", "region", "product_family", "channel", "category", "campaign", "officer", "currency",
             "acct_branch"},
    "E-42": {"none"}, "E-52": {"none"},
}
ERROR_ONLY_SHAPES = {"quarter_sum", "avg_me", "fiscal_snap", "predata", "year_all", "cross_floor"}
ERR_SHAPES = {
    "E-27": {"quarter_sum"}, "E-28": {"avg_me"}, "E-30": {"fiscal_snap"}, "E-42": {"predata"}, "E-41": {"year_all"},
    "E-29": {"fiscal_period", "fiscal_quarter", "fiscal_total"}, "E-31": {"cross_floor", "year_all"},
    "E-51": {"total_month", "total_quarter", "total_ytd"},
    "E-61": {"single", "total_month", "total_quarter", "total_ytd", "fiscal_total"},
    "E-33": {"t12_to_date"}, "E-35": {"t12_to_date"},
}
ERR_MIN_TS = {"E-33": dt.date(2026, 9, 3), "E-35": dt.date(2026, 8, 5)}
# pairs that make no sense together in one query
ERR_CONFLICTS = [{"E-44", "E-46", "E-47", "E-48", "E-49", "E-50", "E-51"}, {"E-01", "E-14", "E-54"},
                 {"E-02", "E-14", "E-54"}, {"E-19", "E-20"}, {"E-13", "E-14"}, {"E-23", "E-24"}, {"E-10", "E-11"},
                 {"E-36", "E-37"}]


class Ctx:
    def __init__(self, recipe, ts, rng, reroll=()):
        self.recipe = recipe
        self.tmpl = TEMPLATES[recipe["template"]]
        self.fixed = recipe["fixed"]
        self.E = set(recipe["errors"])
        self.style = recipe["style"]
        self.ts = ts
        self.today = ts.date()
        self.rng = rng
        self.reroll = set(reroll)
        self.dim_pref = recipe["dim_pref"]

    def e(self, eid):
        return eid in self.E

    def pick(self, name, options, weights=None):
        if name in self.fixed and name not in self.reroll and self.fixed[name] in options:
            return self.fixed[name]
        v = self.rng.choices(options, weights)[0]
        self.fixed[name] = v
        return v

    def rng_fixed(self, name, p):
        if name not in self.fixed:
            self.fixed[name] = self.rng.random() < p
        return self.fixed[name]

    def dim(self):
        opts = allowed_dims(self.tmpl, self.E)
        w = [self.dim_pref.get(o, 1.0) for o in opts]
        return self.pick("dim", opts, w)

    def shape(self, options):
        opts = allowed_shapes(options, self.E, self.today)
        w = [SHAPE_W.get(o, 1.0) for o in opts]
        return self.pick("shape", opts, w)


SHAPE_W = {"single": 4, "monthly": 2, "total_month": 3, "total_quarter": 2, "total_ytd": 1.5, "month": 3, "quarter": 1.5,
           "day": 0.5, "fiscal_period": 1, "fiscal_quarter": 1, "fiscal_total": 1, "year": 0.5, "t12_to_date": 0.7}


def allowed_dims(tmpl, errors):
    opts = list(tmpl["dims"])
    allowed = set(opts)
    for e in errors:
        s = ERR_DIMS.get(e)
        if s and (s & set(opts)):
            allowed &= s
    return [o for o in opts if o in allowed] or opts


def allowed_shapes(options, errors, today):
    forced = None
    for e in errors:
        s = ERR_SHAPES.get(e)
        if s and (s & set(options)):
            forced = s if forced is None else forced & s
    if forced:
        opts = [o for o in options if o in forced]
        if opts:
            return opts
    opts = [o for o in options if o not in ERROR_ONLY_SHAPES]
    if today < dt.date(2025, 1, 10):
        opts = [o for o in opts if o != "year"] or opts
    if today < dt.date(2024, 2, 5):
        opts = [o for o in opts if o != "fiscal_total"] or opts
    return opts or list(options)


def feasible(tmpl, errors, today):
    errors = set(errors)
    if not errors <= tmpl["errors"]:
        return False
    for grp in ERR_CONFLICTS:
        if len(grp & errors) > 1:
            return False
    for e in errors:
        if e in ERR_MIN_TS and today < ERR_MIN_TS[e]:
            return False
    # dims: every dim-forcing error that touches this template must leave at least one dim
    opts = set(tmpl["dims"])
    allowed = set(opts)
    for e in errors:
        s = ERR_DIMS.get(e)
        if s and (s & opts):
            allowed &= s
    if not allowed:
        return False
    if tmpl["shapes"] != ["n/a"]:
        forced = None
        for e in errors:
            s = ERR_SHAPES.get(e)
            if s:
                if not (s & set(tmpl["shapes"])):
                    if e in ("E-27", "E-28", "E-30", "E-42", "E-41", "E-29", "E-31", "E-51", "E-33", "E-35"):
                        return False
                    continue
                forced = s if forced is None else forced & s
        if forced is not None and not (forced & set(tmpl["shapes"])):
            return False
    return True


# ------------------------------------------------------------------ analysts

TEAM_STYLE = {
    "finance": dict(fx="lateral", test="join", ordinal=True, round=True, lower=False, count_distinct=True, between=True,
                    cast=True, floor_always=True),
    "risk": dict(fx="cte", test="not_exists", ordinal=False, round=True, lower=False, count_distinct=True, between=True,
                 cast=True, floor_always=True),
    "marketing": dict(fx="lateral", test="join", ordinal=True, round=False, lower=True, count_distinct=False,
                      between=True, cast=False, floor_always=False, camp_join=True),
    "operations": dict(fx="cte", test="join", ordinal=True, round=True, lower=True, count_distinct=False, between=False,
                       cast=False, floor_always=False),
    "branch network": dict(fx="lateral", test="cte", ordinal=True, round=True, lower=False, count_distinct=True,
                           between=True, cast=True, floor_always=False),
}

# handle, team, activity weight, error propensity for new recipes, style overrides, active from, active to
USERS = [
    ("akhan", "finance", 1.6, 0.04, {}, None, None),
    ("mlavoie", "finance", 1.2, 0.06, {"fx": "cte"}, None, None),
    ("jchen", "finance", 1.0, 0.03, {"test": "cte", "ordinal": False}, None, None),
    ("rpatel", "finance", 0.8, 0.09, {}, "2024-06-03", None),
    ("sobrien", "finance", 0.9, 0.22, {"round": False, "lower": True}, None, "2025-08-29"),
    ("dtremblay", "finance", 1.1, 0.34, {"fx": "lateral", "between": False}, None, None),
    ("nsingh", "risk", 1.5, 0.02, {}, None, None),
    ("pgagnon", "risk", 1.1, 0.04, {"fx": "lateral"}, None, None),
    ("lwong", "risk", 1.0, 0.04, {"test": "join"}, None, None),
    ("ebouchard", "risk", 0.7, 0.07, {"ordinal": True}, "2024-09-16", None),
    ("kmorrison", "risk", 0.9, 0.27, {"test": "join", "lower": True}, None, "2026-03-27"),
    ("tnguyen", "marketing", 1.3, 0.07, {}, None, None),
    ("cfortin", "marketing", 1.0, 0.04, {"lower": False, "round": True}, None, None),
    ("amehta", "marketing", 0.9, 0.07, {"fx": "cte"}, None, None),
    ("jroy", "marketing", 0.8, 0.22, {}, None, None),
    ("bdiaz", "marketing", 0.9, 0.29, {"test": "join"}, "2024-09-03", None),
    ("hcampbell", "operations", 1.3, 0.03, {"lower": False}, None, None),
    ("vgirard", "operations", 1.0, 0.06, {}, None, None),
    ("ylee", "operations", 0.9, 0.27, {"between": True}, "2025-02-10", None),
    ("oadeyemi", "operations", 0.8, 0.04, {"lower": False, "test": "not_exists"}, None, None),
    ("mcote", "operations", 0.7, 0.12, {}, None, None),
    ("smartin", "branch network", 1.2, 0.04, {}, None, None),
    ("gwilson", "branch network", 1.0, 0.29, {"test": "join"}, None, None),
    ("fbelanger", "branch network", 0.6, 0.07, {"lower": True}, "2025-05-05", None),
    ("rkaur", "branch network", 0.8, 0.13, {"fx": "cte"}, None, None),
]

TEAM_HABITS = {
    "finance": ["E-51", "E-46", "E-29", "E-20", "E-44", "E-45", "E-14", "E-53", "E-36", "E-31", "E-11", "E-12", "E-52",
                "E-19", "E-30", "E-47", "E-49", "E-16", "E-10", "E-22", "E-02", "E-48", "E-50"],
    "risk": ["E-25", "E-27", "E-37", "E-33", "E-34", "E-17", "E-61", "E-43", "E-03", "E-09", "E-28", "E-05", "E-36",
             "E-64", "E-32", "E-06", "E-39", "E-01"],
    "marketing": ["E-23", "E-24", "E-56", "E-57", "E-55", "E-62", "E-31", "E-32", "E-13", "E-60", "E-06", "E-61", "E-42",
                  "E-41", "E-26"],
    "operations": ["E-15", "E-18", "E-40", "E-63", "E-35", "E-17", "E-61", "E-21", "E-26", "E-13", "E-41", "E-42", "E-34"],
    "branch network": ["E-07", "E-08", "E-09", "E-14", "E-38", "E-02", "E-01", "E-04", "E-63", "E-54", "E-58", "E-59",
                       "E-27", "E-28", "E-30"],
}

TEAM_DIM_PREF = {
    "finance": {"none": 4, "product": 3, "product_family": 2, "currency": 2, "fee_type": 2, "source_type": 1, "branch": 0.5},
    "risk": {"none": 3, "product": 3, "product_family": 1, "region": 1.5, "segment": 1.5, "age_band": 1, "currency": 1,
             "collateral_type": 1, "branch": 0.7},
    "marketing": {"none": 2, "segment": 3, "region": 2.5, "age_band": 2.5, "campaign": 3, "campaign_channel": 1.5,
                  "channel": 2, "product": 1.5},
    "operations": {"none": 3, "channel": 2, "reason": 3, "category": 3, "product": 1.5, "call_branch": 1.5,
                   "acct_branch": 1},
    "branch network": {"branch": 6, "officer": 3, "acct_branch": 6, "call_branch": 5, "none": 1, "product": 1,
                       "region": 1.5},
}

COMMENTS = {
    "finance": ["-- month-end close pack", "-- for CFO deck", "-- ALCO", "-- re-run for {m}", "-- check vs GL",
                "-- quarter-end numbers", "-- reconciliation"],
    "risk": ["-- credit risk monthly", "-- CRO dashboard", "-- portfolio review", "-- for risk committee",
             "-- quick check", "-- stress test input"],
    "marketing": ["-- campaign review", "-- segment deep dive", "-- for marketing QBR", "-- quick look",
                  "-- customer growth"],
    "operations": ["-- ops weekly", "-- service levels", "-- for COO", "-- adhoc", "-- complaint review"],
    "branch network": ["-- branch scorecard", "-- regional VP request", "-- branch league table", "-- officer review",
                       "-- network planning"],
}


def user_style(team, over):
    s = dict(TEAM_STYLE[team])
    s.update(over)
    return s


# ------------------------------------------------------------------ timestamps

def random_ts(rng, team, start, end):
    while True:
        d = start + dt.timedelta(days=rng.randrange((end - start).days + 1))
        if d.weekday() >= 5 and rng.random() > 0.06:
            continue
        if team == "finance" and d.day > 10 and rng.random() < 0.3:
            continue  # month-end close: more queries in the first days of a month
        h = rng.choices(range(7, 21), [1, 4, 8, 9, 7, 4, 7, 8, 8, 6, 4, 2, 1, 1])[0]
        return dt.datetime(d.year, d.month, d.day, h, rng.randrange(60), rng.randrange(60))


# ------------------------------------------------------------------ recipes

class Generator:
    def __init__(self, seed=SEED):
        self.rng = random.Random(seed)
        self.err_count = collections.Counter()
        self.recipes = collections.defaultdict(list)  # user -> list
        self.n_recipes = 0
        self.team_tmpl = {}
        for team in TEAM_STYLE:
            items = [(tid, t["teams"].get(team, 0) * t["weight"]) for tid, t in TEMPLATES.items()]
            items = [(tid, w) for tid, w in items if w > 0]
            self.team_tmpl[team] = items

    def pick_errors(self, user, tmpl, today):
        handle, team, _, prop = user[0], user[1], user[2], user[3]
        if self.rng.random() >= prop:
            return []
        habits = set(TEAM_HABITS[team])
        cands = [e for e in sorted(tmpl["errors"]) if feasible(tmpl, [e], today)]
        if not cands:
            return []
        w = [(3.0 if e in habits else 1.0) / (1 + self.err_count[e]) ** 1.3 for e in cands]
        first = self.rng.choices(cands, w)[0]
        errs = [first]
        if self.rng.random() < 0.12:
            rest = [e for e in cands if e != first and feasible(tmpl, errs + [e], today)]
            if rest:
                w2 = [(3.0 if e in habits else 1.0) / (1 + self.err_count[e]) ** 1.3 for e in rest]
                errs.append(self.rng.choices(rest, w2)[0])
        return sorted(errs)

    def new_recipe(self, user, ts, template_id=None, errors=None):
        handle, team = user[0], user[1]
        if template_id is None:
            items = self.team_tmpl[team]
            template_id = self.rng.choices([i[0] for i in items], [i[1] for i in items])[0]
        tmpl = TEMPLATES[template_id]
        if errors is None:
            errors = self.pick_errors(user, tmpl, ts.date())
        for e in errors:
            self.err_count[e] += 1
        self.n_recipes += 1
        comment = None
        if self.rng.random() < 0.22:
            comment = self.rng.choice(COMMENTS[team])
        r = dict(id=f"R{self.n_recipes:04d}", template=template_id, errors=list(errors), fixed={},
                 style=user_style(team, user[4]), dim_pref=TEAM_DIM_PREF[team], author=handle, team=team,
                 comment=comment, uses=0, created=ts, last_used=ts)
        return r

    def copy_recipe(self, r, user):
        c = dict(r)
        c["fixed"] = dict(r["fixed"])
        c["id"] = r["id"] + "c"
        c["copied_from"] = r["author"]
        c["author"] = user[0]
        c["uses"] = 0
        if self.rng.random() < 0.5:
            c["comment"] = f"-- from {r['author']}"
        return c

    def render(self, recipe, ts, reroll=()):
        c = Ctx(recipe, ts, self.rng, reroll)
        sql = TEMPLATES[recipe["template"]]["fn"](c)
        if recipe["style"].get("lower"):
            sql = lower_keywords(sql)
        if recipe.get("comment"):
            sql = recipe["comment"].replace("{m}", ts.strftime("%b %Y")) + "\n" + sql
        return sql.strip() + (";" if recipe["style"].get("semicolon", self.rng.random() < 0.4) else "")

    def run(self, n):
        events = []
        users = USERS
        weights = [u[2] for u in users]
        while len(events) < n:
            u = self.rng.choices(users, weights)[0]
            a = dt.datetime.fromisoformat(u[5]) if u[5] else TS_START
            b = dt.datetime.fromisoformat(u[6]) if u[6] else TS_END
            events.append((random_ts(self.rng, u[1], a, b), u))
        events.sort(key=lambda x: x[0])
        out = []
        for ts, u in events:
            handle, team = u[0], u[1]
            mine = self.recipes[handle]
            mates = [r for x in USERS if x[1] == team and x[0] != handle for r in self.recipes[x[0]]]
            x = self.rng.random()
            reroll = ()
            if mine and x < 0.6:
                w = [(1 + 0.5 * min(r["uses"], 8) + (1 if r["errors"] and u[3] > 0.2 else 0))
                     * 0.5 ** ((ts - r["last_used"]).days / 120) for r in mine]
                rec = self.rng.choices(mine, w)[0]
                if self.rng.random() < 0.25:
                    reroll = (self.rng.choice(["dim", "filter", "snapkind", "rangekind", "shape", "filter"]),)
                kind = "reuse"
            elif mates and x < 0.68:
                # copy-paste from a teammate: favour their most used recipes (and their buggy ones get passed on too)
                w = [1 + 0.5 * min(r["uses"], 8) for r in mates]
                rec = self.copy_recipe(self.rng.choices(mates, w)[0], u)
                mine.append(rec)
                kind = "copy"
            else:
                rec = self.new_recipe(u, ts)
                mine.append(rec)
                kind = "new"
            try:
                sql = self.render(rec, ts, reroll)
            except Exception as exc:  # a template bug: report and skip this event
                print("render error", rec["template"], rec["errors"], repr(exc), file=sys.stderr)
                continue
            rec["uses"] += 1
            rec["last_used"] = ts
            out.append(dict(ts=ts, user=handle, team=team, sql=sql, template=rec["template"], errors=list(rec["errors"]),
                            metric=TEMPLATES[rec["template"]]["metric"], recipe=rec["id"], kind=kind,
                            style_code=style_code(rec["style"])))
        self.ensure_metric_coverage(out)
        self.ensure_coverage(out)
        return out

    def ensure_metric_coverage(self, out, min_q=14):
        """Every catalog metric and revenue definition appears in at least min_q queries."""
        have = collections.Counter(r["metric"] for r in out)
        by_metric = collections.defaultdict(list)
        for t in TEMPLATES.values():
            by_metric[t["metric"]].append(t)
        for m, tmpls in sorted(by_metric.items()):
            guard = 0
            while have[m] < min_q and guard < 20:
                guard += 1
                t = self.rng.choice(tmpls)
                team = self.rng.choices(list(t["teams"]), list(t["teams"].values()))[0]
                cands = [u for u in USERS if u[1] == team]
                u = self.rng.choices(cands, [x[2] for x in cands])[0]
                a = dt.datetime.fromisoformat(u[5]) if u[5] else TS_START
                b = dt.datetime.fromisoformat(u[6]) if u[6] else TS_END
                times = sorted(random_ts(self.rng, team, a, b) for _ in range(self.rng.randint(2, 6)))
                rec = self.new_recipe(u, times[0], t["id"])
                self.recipes[u[0]].append(rec)
                for k, ts in enumerate(times):
                    sql = self.render(rec, ts)
                    rec["uses"] += 1
                    out.append(dict(ts=ts, user=u[0], team=team, sql=sql, template=rec["template"], errors=list(rec["errors"]),
                                    metric=t["metric"], recipe=rec["id"], kind="new" if k == 0 else "reuse",
                                    style_code=style_code(rec["style"])))
                    have[m] += 1

    def ensure_coverage(self, out, min_q=3):
        """Make sure every catalog error is planted in at least min_q queries."""
        have = collections.Counter(e for r in out for e in r["errors"])
        for i in range(1, 65):
            e = f"E-{i:02d}"
            guard = 0
            while have[e] < min_q and guard < 20:
                guard += 1
                tmpls = [t for t in TEMPLATES.values() if e in t["errors"]]
                t = self.rng.choice(tmpls)
                team = self.rng.choices(list(t["teams"]), list(t["teams"].values()))[0]
                cands = [u for u in USERS if u[1] == team]
                u = max(cands, key=lambda x: x[3] + self.rng.random() * 0.1)
                a = dt.datetime.fromisoformat(u[5]) if u[5] else TS_START
                b = dt.datetime.fromisoformat(u[6]) if u[6] else TS_END
                if e in ERR_MIN_TS:
                    a = max(a, dt.datetime.combine(ERR_MIN_TS[e], dt.time(8)))
                if a >= b:
                    continue
                times = sorted(random_ts(self.rng, team, a, b) for _ in range(self.rng.randint(2, 4)))
                if not feasible(t, [e], times[0].date()):
                    continue
                rec = self.new_recipe(u, times[0], t["id"], [e])
                self.recipes[u[0]].append(rec)
                for k, ts in enumerate(times):
                    try:
                        sql = self.render(rec, ts)
                    except Exception as exc:
                        print("render error", rec["template"], rec["errors"], repr(exc), file=sys.stderr)
                        break
                    rec["uses"] += 1
                    out.append(dict(ts=ts, user=u[0], team=team, sql=sql, template=rec["template"], errors=[e],
                                    metric=t["metric"], recipe=rec["id"], kind="new" if k == 0 else "reuse",
                                    style_code=style_code(rec["style"])))
                    have[e] += 1


def style_code(s):
    return "{}-{}{}".format({"lateral": "lat", "cte": "fxc"}[s["fx"]], {"join": "j", "not_exists": "ne", "cte": "tc"}[s["test"]],
                            "-lc" if s.get("lower") else "")


# ------------------------------------------------------------------ validation

_VCONN = None


def _vinit(timeout_ms):
    global _VCONN
    _VCONN = psycopg2.connect(DSN)
    _VCONN.autocommit = True
    _VCONN.cursor().execute(f"SET statement_timeout = {timeout_ms}")


def _vrun(sql):
    cur = _VCONN.cursor()
    s = time.time()
    try:
        cur.execute(sql)
        cur.fetchall()
        return sql, (True, None, time.time() - s)
    except Exception as exc:
        return sql, (False, str(exc).strip().splitlines()[0], time.time() - s)


def validate(rows, timeout_ms=30000, workers=3):
    """Run every distinct SQL text once on the database (read-only user, statement timeout)."""
    import multiprocessing as mp
    distinct = list(dict.fromkeys(r["sql"] for r in rows))
    seen = {}
    t0 = time.time()
    with mp.Pool(workers, initializer=_vinit, initargs=(timeout_ms,)) as pool:
        for i, (sql, res) in enumerate(pool.imap_unordered(_vrun, distinct, chunksize=4)):
            seen[sql] = res
            if (i + 1) % 250 == 0:
                print(f"  validated {i + 1}/{len(distinct)} distinct in {time.time() - t0:.0f}s", file=sys.stderr)
    for r in rows:
        r["ok"], r["err"], r["secs"] = seen[r["sql"]]


# ------------------------------------------------------------------ outputs

def write_outputs(rows):
    os.makedirs(OUT, exist_ok=True)
    rows = sorted(rows, key=lambda r: r["ts"])
    with open(os.path.join(OUT, "query_log.jsonl"), "w") as f, open(os.path.join(OUT, "query_log_key.jsonl"), "w") as k:
        for i, r in enumerate(rows, 1):
            qid = f"Q{i:05d}"
            r["query_id"] = qid
            f.write(json.dumps(dict(query_id=qid, ts=r["ts"].strftime("%Y-%m-%d %H:%M:%S"), user=r["user"], team=r["team"],
                                    sql=r["sql"])) + "\n")
            k.write(json.dumps(dict(query_id=qid, intended_metric=r["metric"], planted_errors=r["errors"],
                                    template_id=f"{r['template']}.{r['style_code']}")) + "\n")
    write_summary(rows)


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    out += ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]
    return "\n".join(out)


VSTATS = {}


def write_summary(rows):
    n = len(rows)
    with_err = [r for r in rows if r["errors"]]
    by_team = collections.Counter(r["team"] for r in rows)
    err_team = collections.Counter(r["team"] for r in with_err)
    by_user = collections.Counter(r["user"] for r in rows)
    err_user = collections.Counter(r["user"] for r in with_err)
    team_of = {u[0]: u[1] for u in USERS}
    by_metric = collections.Counter(r["metric"] for r in rows)
    err_metric = collections.Counter(r["metric"] for r in with_err)
    by_err = collections.Counter(e for r in rows for e in r["errors"])
    copied_err = collections.Counter(e for r in rows if r["kind"] == "copy" or r["recipe"].endswith("c") for e in r["errors"])
    rev = {k: [r for r in rows if r["metric"] == k] for k in ("revenue_correct", "revenue_finance_old", "revenue_marketing_old")}
    catalog = json.load(open(os.path.join(HERE, "inputs", "error_catalog.json")))
    names = {e["id"]: e["name"] for e in catalog["errors"]}
    fam = {e["id"]: e["family"] for e in catalog["errors"]}
    years = collections.Counter(r["ts"].year for r in rows)
    kinds = collections.Counter(r["kind"] for r in rows)
    recipes = len({r["recipe"] for r in rows})
    distinct_sql = len({r["sql"] for r in rows})
    multi = sum(1 for r in with_err if len(r["errors"]) > 1)

    def mkey(m):
        return (0, m) if m.startswith("M") else (1, m)

    L = []
    L.append("# Query log summary\n")
    L.append(f"Generated by gen_querylog.py (seed {SEED}).\n")
    if VSTATS:
        L.append(f"Validation: all {VSTATS['generated']} generated queries ({VSTATS['distinct']} distinct SQL texts) were run on "
                 f"world2 (Postgres 16, user w2_reader) with a {VSTATS['timeout_ms'] // 1000} second statement timeout; "
                 f"{VSTATS['failed']} failed and were dropped. Slowest query {VSTATS['max_secs']:.1f} s. The log was then "
                 f"trimmed to {TARGET} by dropping error-free queries of the most frequent metrics.\n")
    else:
        L.append("Validation was skipped in this run (--no-validate).\n")
    L.append(f"- Queries: {n}")
    L.append(f"- Time span: {min(r['ts'] for r in rows):%Y-%m-%d} to {max(r['ts'] for r in rows):%Y-%m-%d} "
             f"({', '.join(f'{y}: {c}' for y, c in sorted(years.items()))})")
    L.append(f"- Analysts: {len(by_user)} in {len(by_team)} teams")
    L.append(f"- Distinct SQL texts: {distinct_sql}; distinct recipes (template plus fixed choices): {recipes}")
    L.append(f"- How each query came about: re-run of the analyst's own recipe {kinds['reuse']}, copy of a teammate's recipe "
             f"{kinds['copy']}, newly written {kinds['new']}")
    L.append(f"- Queries with at least one planted error: {len(with_err)} ({100 * len(with_err) / n:.1f}%), of which "
             f"{multi} carry two errors; distinct error types planted: {len(by_err)} of 64\n")

    L.append("## By team\n")
    L.append(md_table(["team", "queries", "with planted errors", "error share"],
                      [(t, c, err_team[t], f"{100 * err_team[t] / c:.1f}%") for t, c in by_team.most_common()]))
    L.append("\n## By analyst\n")
    L.append(md_table(["user", "team", "queries", "with planted errors", "error share"],
                      [(u, team_of[u], c, err_user[u], f"{100 * err_user[u] / c:.1f}%")
                       for u, c in sorted(by_user.items(), key=lambda x: (team_of[x[0]], -x[1]))]))
    L.append("\n## By intended metric\n")
    L.append(md_table(["intended_metric", "queries", "with planted errors"],
                      [(m, by_metric[m], err_metric[m]) for m in sorted(by_metric, key=mkey)]))
    L.append("\n## Revenue definitions\n")
    L.append("The definition is carried by intended_metric, not by an error id. Errors listed here are planted on top of the definition.\n")
    rrows = []
    for k, label in (("revenue_correct", "correct (M38)"), ("revenue_finance_old", "old finance"),
                     ("revenue_marketing_old", "old marketing")):
        tc = collections.Counter(r["team"] for r in rev[k])
        rrows.append((k, label, len(rev[k]), ", ".join(f"{t} {c}" for t, c in tc.most_common()),
                      sum(1 for r in rev[k] if r["errors"])))
    L.append(md_table(["intended_metric", "definition", "queries", "by team", "with planted errors"], rrows))
    L.append("\n## By planted error type\n")
    L.append("Counts are queries carrying the error (a query with two errors counts under both). 'via copy' counts queries "
             "whose recipe was copied from a teammate.\n")
    erows = []
    for e in sorted(names):
        tc = collections.Counter(r["team"] for r in rows if e in r["errors"])
        erows.append((e, fam[e], names[e], by_err[e], copied_err[e], ", ".join(f"{t} {c}" for t, c in tc.most_common())))
    L.append(md_table(["error", "family", "name", "queries", "via copy", "teams"], erows))
    by_fam = collections.Counter()
    for r in rows:
        for e in r["errors"]:
            by_fam[fam[e]] += 1
    L.append("\n## By error family\n")
    L.append(md_table(["family", "error occurrences"], sorted(by_fam.items(), key=lambda x: -x[1])))
    L.append("\n## Files\n")
    L.append("- out/query_log.jsonl: {query_id, ts, user, team, sql}")
    L.append("- out/query_log_key.jsonl: {query_id, intended_metric, planted_errors, template_id}; template_id is "
             "base template plus the writing-style code (fx style, test-customer style, lower-case keywords)")
    L.append("- gen_querylog.py, lib_sql.py, periods.py, templates_metrics.py, templates_uncovered.py: the generator")
    text = "\n".join(L) + "\n"
    assert chr(0x2014) not in text and chr(0x2013) not in text
    open(os.path.join(OUT, "summary.md"), "w").write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-validate", action="store_true")
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--timeout-ms", type=int, default=30000)
    args = ap.parse_args()
    conn = psycopg2.connect(DSN)
    cur = conn.cursor()
    cur.execute("SELECT calendar_date, fiscal_year, fiscal_quarter, fiscal_period FROM fiscal_calendar ORDER BY 1")
    periods.load_fiscal(cur.fetchall())
    conn.close()
    g = Generator()
    n = args.n or int(TARGET * 1.01)
    rows = g.run(n)
    print(f"generated {len(rows)} queries from {g.n_recipes} new recipes", file=sys.stderr)
    if not args.no_validate:
        validate(rows, args.timeout_ms)
        bad = [r for r in rows if not r["ok"]]
        fails = collections.Counter((r["template"], r["err"][:90]) for r in bad)
        for (t, e), c in fails.most_common(40):
            print(f"  FAIL {c:4d} {t}: {e}", file=sys.stderr)
        slow = sorted(rows, key=lambda r: -r["secs"])[:5]
        for r in slow:
            print(f"  slow {r['secs']:.1f}s {r['template']} {r['errors']}", file=sys.stderr)
        VSTATS.update(generated=len(rows), distinct=len({r["sql"] for r in rows}), failed=len(bad),
                      max_secs=max(r["secs"] for r in rows), total_secs=sum({r["sql"]: r["secs"] for r in rows}.values()),
                      timeout_ms=args.timeout_ms)
        rows = [r for r in rows if r["ok"]]
        print(f"kept {len(rows)} queries that ran", file=sys.stderr)
    if len(rows) > TARGET and args.n is None:
        # trim to the target size by dropping random queries without planted errors
        mcount = collections.Counter(r["metric"] for r in rows)
        clean = [i for i, r in enumerate(rows) if not r["errors"]]
        random.Random(SEED + 1).shuffle(clean)
        drop = set()
        for i in clean:
            if len(rows) - len(drop) <= TARGET:
                break
            m = rows[i]["metric"]
            if mcount[m] > 40:
                drop.add(i)
                mcount[m] -= 1
        rows = [r for i, r in enumerate(rows) if i not in drop]
    write_outputs(rows)
    print(f"wrote {len(rows)} queries to {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
