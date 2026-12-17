import json, sys, time, traceback
from decimal import Decimal
from common import cube_load, sql_rows

def num(x):
    if x is None: return None
    return Decimal(str(x))

def keynorm(v, kind):
    if v is None: return None
    if kind == 'date': return str(v)[:10]
    if isinstance(v, (int,)) or (isinstance(v, Decimal) and v == v.to_integral_value()):
        return str(int(v))
    s = str(v)
    try:
        f = Decimal(s)
        if f == f.to_integral_value(): return str(int(f))
    except Exception: pass
    return s

def close(a, b, vt):
    """a = Cube, b = SQL"""
    if a is None or b is None:
        return a is None and b is None
    if vt == 'count':
        return a == b
    if vt == 'money':
        return abs(a - b) <= max(Decimal(1), abs(b) * Decimal('0.0001'))
    if vt == 'pct':
        return abs(a - b) <= Decimal('0.01')
    if vt == 'ratio':
        return abs(a - b) <= max(Decimal('0.000001'), abs(b) * Decimal('0.0001'))
    raise ValueError(vt)

def run_probe(p):
    res = dict(id=p['id'], eids=p['eids'], desc=p['desc'], note=p.get('note', ''))
    t0 = time.time()
    try:
        crow = cube_load(p['cube'])
    except Exception as e:
        res.update(status='CUBE_ERROR', error=str(e)[:500]); return res
    t1 = time.time()
    try:
        srow = sql_rows(p['sql'])
    except Exception as e:
        res.update(status='SQL_ERROR', error=str(e)[:800]); return res
    t2 = time.time()
    res['t_cube'], res['t_sql'] = round(t1-t0, 1), round(t2-t1, 1)
    keys, vals = p['keys'], p['vals']
    C = {}
    for r in crow:
        k = tuple(keynorm(r.get(ck), kind) for ck, _, kind in keys)
        C[k] = [num(r.get(cm)) for cm, _, _ in vals]
    S = {}
    for r in srow:
        k = tuple(keynorm(r.get(sk), kind) for _, sk, kind in keys)
        S[k] = [num(r.get(sc)) for _, sc, _ in vals]
    diffs, nullmiss = [], 0
    for k in sorted(set(C) | set(S), key=lambda t: tuple('' if x is None else x for x in t)):
        c, s = C.get(k), S.get(k)
        if c is None or s is None:
            row = c if c is not None else s
            prim = p.get('primary', list(range(len(vals))))
            if all(row[i] is None for i in prim):
                nullmiss += 1; continue           # null-valued row vs no row: both "no value"
            if (not p.get('strict')) and all(v is None or v == 0 for v in row) and any(v == 0 for v in row) and all(v is not None for v in row):
                continue                          # row of zeros == missing row
            diffs.append(dict(key=k, cube=None if c is None else [str(x) for x in c],
                              sql=None if s is None else [str(x) for x in s])); continue
        bad = [i for i, (cv, sv, (_, _, vt)) in enumerate(zip(c, s, vals)) if not close(cv, sv, vt)]
        if bad:
            diffs.append(dict(key=k, cube=[str(x) for x in c], sql=[str(x) for x in s]))
    res.update(status='MATCH' if not diffs else 'MISMATCH', n_cube=len(C), n_sql=len(S),
               n_diff=len(diffs), diffs=diffs[:15], nullmiss=nullmiss,
               sample=[(list(k), [str(x) for x in S[k]]) for k in list(S)[:3]])
    return res

if __name__ == '__main__':
    import importlib
    mod = importlib.import_module(sys.argv[1])
    only = set(sys.argv[3:]) if len(sys.argv) > 3 else None
    out = []
    for p in mod.PROBES:
        if only and p['id'] not in only: continue
        r = run_probe(p); out.append(r)
        print(r['id'], r['status'], r.get('n_cube'), r.get('n_sql'), r.get('n_diff'), r.get('t_cube'), r.get('t_sql'), r.get('error', '')[:300], flush=True)
        for d in r.get('diffs', [])[:3]: print('    ', d, flush=True)
    json.dump(out, open(sys.argv[2], 'w'), indent=1, default=str)
