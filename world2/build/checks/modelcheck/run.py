"""Run every probe against Cube and against my own SQL, compare, save results.json."""
import json, sys, time
from lib import cube, sql, with_base
from probes import PROBES, MET, TIMEDIM, ROWPOP, R15POP
META = json.load(open('meta.json'))
MEMBERS = {m['name'] for c in META['cubes'] for m in c['measures']}

FISCAL = {'fy': ['fiscal_year'], 'fq': ['fiscal_year', 'fiscal_quarter'], 'fp': ['fiscal_year', 'fiscal_period']}

def cube_member(cubename, dim):
    if dim == 'collateral_type':
        return 'loan_collateral_types.collateral_type'
    if dim == 'channel' and cubename in ('new_loans', 'new_borrowers'):
        return f'{cubename}.application_channel'
    return f'{cubename}.{dim}'

def norm(v):
    if v is None: return None
    if isinstance(v, float) and v.is_integer(): v = int(v)
    s = str(v)
    if len(s) >= 10 and s[4] == '-' and s[7] == '-': return s[:10]
    return s

def build_cube(p):
    measure = MET[p['metric']][0]
    cn = measure.split('.')[0]
    td = {'dimension': f"{cn}.{TIMEDIM[cn]}", 'dateRange': list(p['rng'])}
    if p['grain'] in ('day', 'month', 'quarter', 'year'):
        td['granularity'] = p['grain']
    dims = [cube_member(cn, d) for d in p['dims']]
    filters = [{'member': cube_member(cn, k), 'operator': 'equals', 'values': v} for k, v in p['filters'].items()]
    if p['grain'] in FISCAL:
        dims = [f"{cn}.{f}" for f in FISCAL[p['grain']]] + dims
        filters.append({'member': f"{cn}.fiscal_year", 'operator': 'equals', 'values': [str(y) for y in p['fy']]})
    q = {'measures': [measure], 'dimensions': dims, 'timeDimensions': [td], 'filters': filters, 'limit': 50000}
    return q, dims, td

def build_sql(p, count_customers=False):
    metric = p['metric']
    _, base, agg, kind, denom = MET[metric]
    if 'collateral_type' in p['dims'] and base == 'loan_snap':
        base = 'loan_snap_coll'
    keys, groups = [], []
    join = ''
    if p['grain'] in ('day', 'month', 'quarter', 'year'):
        keys.append(f"date_trunc('{p['grain']}', b.d)::date AS t"); groups.append('t')
    if p['grain'] in FISCAL:
        join = ' JOIN fiscal_calendar fc ON fc.calendar_date = b.d'
        for f in FISCAL[p['grain']]:
            keys.append(f"fc.{f}"); groups.append(f"fc.{f}")
    for d in p['dims']:
        keys.append(f"b.{d}"); groups.append(f"b.{d}")
    conds = [f"b.d BETWEEN DATE '{p['rng'][0]}' AND DATE '{p['rng'][1]}'"]
    for k, v in p['filters'].items():
        conds.append(f"b.{k}::text IN ({','.join(repr(x) for x in v)})")
    if p['grain'] in FISCAL:
        conds.append(f"fc.fiscal_year IN ({','.join(str(y) for y in p['fy'])})")
    if ROWPOP.get(metric):
        conds.append(f"({ROWPOP[metric]})")
    where = ' AND '.join(conds)
    sel = ', '.join(keys)
    grp = (' GROUP BY ' + ', '.join(groups)) if groups else ''
    if count_customers and metric == 'M51':
        count_customers = False   # R15: for a count of customers, the customers counted in the row
    if count_customers:
        if R15POP.get(metric):
            where += f" AND ({R15POP[metric]})"
        return (with_base(base) + f"SELECT {sel + ', ' if sel else ''}count(DISTINCT pt.customer_id) AS n "
                f"FROM base b JOIN parties pt ON pt.k = b.pk_k AND pt.id = b.pk_id{join} WHERE {where}{grp}")
    if isinstance(agg, tuple):  # two-level (per customer, then per row)
        inner, outer = agg
        gsel = ', '.join(g.split('.')[-1] if '.' in g else g for g in groups)
        inner_keys = ', '.join(keys)
        return (with_base(base) + f"SELECT {gsel + ', ' if gsel else ''}{outer} AS v FROM ("
                f"SELECT {inner_keys + ', ' if inner_keys else ''}b.customer_id, {inner} FROM base b{join} WHERE {where} "
                f"GROUP BY {', '.join(groups + ['b.customer_id'])}) z" + ((' GROUP BY ' + gsel) if gsel else ''))
    return with_base(base) + f"SELECT {sel + ', ' if sel else ''}{agg} AS v FROM base b{join} WHERE {where}{grp}"

def keyof_cube(row, dims, td, p):
    k = []
    if 'granularity' in td:
        k.append(norm(row.get(f"{td['dimension']}.{td['granularity']}")))
    for d in dims:
        k.append(norm(row.get(d)))
    return tuple(k)

def keyof_sql(row, p):
    vals = [norm(v) for kk, v in row.items() if kk not in ('v', 'n')]
    return tuple(vals)

def close(kind, a, b):
    if a is None or b is None:
        return a is None and b is None
    a, b = float(a), float(b)
    if kind == 'money':
        return abs(a - b) <= 1 or abs(a - b) <= 1e-4 * max(abs(a), abs(b))
    if kind == 'count':
        return a == b
    if kind == 'pct':
        return abs(a - b) <= 0.01
    return abs(a - b) <= 1e-4 * max(abs(a), abs(b), 1) or abs(a - b) <= 1e-6

def run_probe(p):
    kind = MET[p['metric']][3]
    q, dims, td = build_cube(p)
    t0 = time.time()
    cr = cube(q)
    tc = time.time() - t0
    helper = q['measures'][0].split('.')[0] + '.r15_' + p['metric'].lower() + '_customers'
    hmap = None
    if helper in MEMBERS:
        hq = dict(q, measures=[helper])
        hr = cube(hq)
        if 'data' in hr:
            hmap = {keyof_cube(r, dims, td, p): (None if r.get(helper) is None else float(r[helper])) for r in hr['data']}
        else:
            hmap = {'__error__': hr.get('error')}
    msql = build_sql(p)
    t0 = time.time()
    mine = sql(msql)
    ts = time.time() - t0
    ncs = sql(build_sql(p, count_customers=True))
    nmap = {keyof_sql(r, p): (r['n'] if 'n' in r else r['v']) for r in ncs}
    res = dict(p, cube_query=q, my_sql=msql, kind=kind, t_cube=round(tc, 1), t_sql=round(ts, 1))
    if 'error' in cr:
        res.update(error=cr['error'], rows=[], match=False)
        return res
    measure = q['measures'][0]
    cmap = {keyof_cube(r, dims, td, p): (None if r.get(measure) is None else float(r[measure])) for r in cr['data']}
    smap = {keyof_sql(r, p): r['v'] for r in mine}
    rows = []
    for k in sorted(set(cmap) | set(smap), key=lambda x: tuple('' if v is None else str(v) for v in x)):
        cv, sv = cmap.get(k, 'absent'), smap.get(k, 'absent')
        if cv == 'absent' and sv == 'absent':
            continue
        if cv == 'absent' or sv == 'absent':
            other = sv if cv == 'absent' else cv
            # scoring convention (round 2): a row of zeros equals a missing row; null never equals 0
            ok = other is not None and float(other) == 0
            status = 'match-zero-vs-norow' if ok else 'MISMATCH'
        else:
            status = 'match' if close(kind, cv, sv) else 'MISMATCH'
        presence = 'both' if cv != 'absent' and sv != 'absent' else ('cube only' if sv == 'absent' else 'mine only')
        n = nmap.get(k)
        n = int(n) if n is not None else 0
        row = dict(key=list(k), cube=cv, mine=sv, status=status, presence=presence, n_customers=n,
                   r15_suppressed=(0 < n < 10))
        if hmap is not None and '__error__' not in hmap:
            hv = hmap.get(k)
            hv = 0 if hv is None else int(hv)
            row['cube_r15'] = hv
            row['r15_status'] = 'match' if hv == n else 'MISMATCH'
        rows.append(row)
    if hmap and '__error__' in hmap:
        res['helper_error'] = hmap['__error__']
    res['helper'] = helper if helper in MEMBERS else None
    res.update(rows=rows, match=all(r['status'] != 'MISMATCH' for r in rows) and len(rows) > 0,
               r15_match=all(r.get('r15_status', 'match') == 'match' for r in rows))
    if not rows:
        res['note'] = (res['note'] + '; ' if res['note'] else '') + 'no rows on either side'
        res['match'] = True
    return res

if __name__ == '__main__':
    only = set(sys.argv[1:])
    out = []
    try:
        prev = {r['id']: r for r in json.load(open('results.json'))}
    except Exception:
        prev = {}
    for p in PROBES:
        if only and p['id'] not in only and p['metric'] not in only:
            if p['id'] in prev: out.append(prev[p['id']])
            continue
        try:
            r = run_probe(p)
        except Exception as e:
            r = dict(p, error=f"{type(e).__name__}: {e}", rows=[], match=False)
            from lib import db
            try: db().rollback()
            except Exception: pass
        out.append(r)
        bad = sum(1 for x in r['rows'] if x['status'] == 'MISMATCH')
        badh = sum(1 for x in r['rows'] if x.get('r15_status') == 'MISMATCH')
        print(f"{r['id']} {r['metric']} grain={r['grain']} dims={r['dims']} rows={len(r['rows'])} mism={bad} r15mism={badh} "
              f"{'ERR '+r['error'] if 'error' in r else ''} [{r.get('t_cube')}s/{r.get('t_sql')}s]", flush=True)
        json.dump(out, open('results.json', 'w'), default=str, indent=1)
    json.dump(out, open('results.json', 'w'), default=str, indent=1)
