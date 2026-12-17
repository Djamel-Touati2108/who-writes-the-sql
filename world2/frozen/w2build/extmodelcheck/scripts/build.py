"""Probe builders: one spec -> (Cube query, independent SQL)."""
from facts import with_fact

DIMCOL = {'product_code':'product_code','product_family':'product_family','currency_code':'currency_code',
          'region_code':'region','segment':'segment','age_band':'age_band','branch_id':'branch',
          'officer_id':'officer','application_channel':'channel','channel':'channel','fee_type':'fee_type',
          'reason_code':'reason_code','category':'category'}
OPS = {'equals':'IN','notEquals':'NOT IN'}

def lit(v):
    return "'" + str(v).replace("'", "''") + "'"

def _filters(cube, filters):
    cq, sw = [], []
    for (dim, op, vals) in filters:
        cq.append({'member': f'{cube}.{dim}', 'operator': op, 'values': [str(v) for v in vals]})
        col = DIMCOL[dim]
        if dim in ('branch_id','officer_id'):
            sw.append(f"{col} {OPS[op]} ({','.join(str(v) for v in vals)})")
        else:
            sw.append(f"{col} {OPS[op]} ({','.join(lit(v) for v in vals)})")
    return cq, sw

FYF = []
def time_parts(cube, tdim, time, dtcol='dt'):
    """returns cube timeDimensions/dims, sql group exprs, sql where, keys"""
    FYF.clear()
    tds, cdims, groups, where, keys, join = [], [], [], [], [], ''
    if time is None:
        return tds, cdims, groups, where, keys, join
    if 'gran' in time:
        a, b = time['range']
        tds.append({'dimension': f'{cube}.{tdim}', 'granularity': time['gran'], 'dateRange': [a, b]})
        g = dtcol if time['gran'] == 'day' else f"date_trunc('{time['gran']}',{dtcol})::date"
        groups.append((g, 't')); where.append(f"{dtcol} BETWEEN DATE '{a}' AND DATE '{b}'")
        keys.append((f"{cube}.{tdim}.{time['gran']}", 't', 'date'))
    elif 'range' in time:
        a, b = time['range']
        tds.append({'dimension': f'{cube}.{tdim}', 'dateRange': [a, b]})
        where.append(f"{dtcol} BETWEEN DATE '{a}' AND DATE '{b}'")
    elif 'fiscal' in time:
        join = f" JOIN fiscal_calendar fc ON fc.calendar_date={dtcol}"
        for fd in time['fiscal']:
            cdims.append(f'{cube}.{fd}'); groups.append((f'fc.{fd}', fd)); keys.append((f'{cube}.{fd}', fd, 'str'))
        if 'fy' in time:
            where.append(f"fc.fiscal_year IN ({','.join(str(x) for x in time['fy'])})")
            FYF.append({'member': f'{cube}.fiscal_year', 'operator': 'equals', 'values': [str(x) for x in time['fy']]})
    return tds, cdims, groups, where, keys, join

def mk(pid, eids, desc, cq, sql, keys, vals, note=''):
    return dict(id=pid, eids=eids, desc=desc, cube=cq, sql=sql, keys=keys, vals=vals, note=note)

def simple(pid, eids, desc, cube, measures, tdim, time, fact, fact_where, aggs, dims=(), filters=(), note=''):
    """measures: list of (measure_short, vtype); aggs: list of SQL agg expressions aligned with measures"""
    tds, cdims, groups, where, keys, join = time_parts(cube, tdim, time)
    for d in dims:
        cdims.append(f'{cube}.{d}'); groups.append((DIMCOL[d], d)); keys.append((f'{cube}.{d}', d, 'str'))
    fq, fw = _filters(cube, filters)
    fq = fq + list(FYF)
    where = list(where) + list(fw) + ([fact_where] if fact_where else [])
    cq = {'measures': [f'{cube}.{m}' for m, _ in measures], 'dimensions': cdims, 'timeDimensions': tds,
          'filters': fq, 'limit': 50000}
    sel = [f"{g} AS {a}" for g, a in groups] + [f"{agg} AS v{i}" for i, agg in enumerate(aggs)]
    sql = with_fact(fact) + f"SELECT {', '.join(sel)} FROM {fact}{join}" + \
          (f" WHERE {' AND '.join(where)}" if where else '') + \
          (f" GROUP BY {', '.join(a for _, a in groups)}" if groups else '')
    vals = [(f'{cube}.{m}', f'v{i}', vt) for i, (m, vt) in enumerate(measures)]
    return mk(pid, eids, desc, cq, sql, keys, vals, note)

# ---------- trailing windows ----------
def trailing(pid, eids, desc, cube, measure, vtype, months, asof, facts_sql, agg, dims=(), filters=(), note='', facts=()):
    """asof: ('eq', D) or ('month', a, b). facts_sql: SQL producing rows (dt, value columns, dims) named u."""
    if asof[0] == 'eq':
        tds = [{'dimension': f'{cube}.as_of_date', 'dateRange': [asof[1], asof[1]]}]
        ds = f"SELECT DATE '{asof[1]}' AS d"
        keys = []
        tgroup = []
    else:
        tds = [{'dimension': f'{cube}.as_of_date', 'granularity': 'month', 'dateRange': [asof[1], asof[2]]}]
        ds = (f"SELECT (g + INTERVAL '1 month' - INTERVAL '1 day')::date AS d FROM generate_series("
              f"date_trunc('month', DATE '{asof[1]}'), date_trunc('month', DATE '{asof[2]}'), INTERVAL '1 month') g")
        keys = [(f'{cube}.as_of_date.month', 'mstart', 'date')]
        tgroup = ["date_trunc('month', ds.d)::date AS mstart"]
    cdims, groups = [], []
    for d in dims:
        cdims.append(f'{cube}.{d}'); groups.append(DIMCOL[d]); keys.append((f'{cube}.{d}', d, 'str'))
    fq, fw = _filters(cube, filters)
    cq = {'measures': [f'{cube}.{measure}'], 'dimensions': cdims, 'timeDimensions': tds, 'filters': fq, 'limit': 50000}
    win = f"(date_trunc('month', ds.d) - INTERVAL '{months-1} months')::date"
    where = [f"u.dt BETWEEN {win} AND ds.d"] + [w.replace(DIMCOL[f[0]], 'u.'+DIMCOL[f[0]], 1) for f, w in zip(filters, fw)]
    sel = tgroup + [f"u.{g} AS {d}" for g, d in zip(groups, dims)] + [f"{agg} AS v0"]
    gb = (['mstart'] if tgroup else []) + list(dims)
    sql = with_fact(*facts) + f", ds AS ({ds}), u AS ({facts_sql})\nSELECT {', '.join(sel)} FROM ds JOIN u ON {' AND '.join(where)}" + \
          (f" GROUP BY {', '.join(gb)}" if gb else '')
    return mk(pid, eids, desc, cq, sql, keys, [(f'{cube}.{measure}', 'v0', vtype)], note)
