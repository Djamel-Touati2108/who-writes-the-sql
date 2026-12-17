import json, sys, time, traceback
from db import run, cmp
from compare import suppress, rows_of, match
from variants import FUNCS

d = json.load(open('../inputs/covered_with_tags.json'))
g = json.load(open('../inputs/gold_results.json'))
only = set(sys.argv[1:])

def values_only(rows):
    cols, rr = rows_of(rows)
    if cols is None:
        return []
    keep, _ = suppress(cols, rr)
    if 'customers_behind' in cols:
        i = cols.index('customers_behind')
        return [{c: r[j] for j, c in enumerate(cols) if j != i} for r in keep]
    return [dict(zip(cols, r)) for r in keep]

out = []
for q in d:
    for rule in sorted(q['rules_to_check'], key=lambda r: int(r[1:])):
        if only and q['id'] not in only and rule not in only:
            continue
        rec = dict(id=q['id'], rule=rule)
        try:
            v = FUNCS[rule](q)
        except Exception as e:
            v = dict(applicable=None, sql=None, substitution='', note='ERROR in transform: ' + repr(e))
        rec.update(applicable=v['applicable'], substitution=v['substitution'], note=v['note'], broken_sql=v['sql'])
        if v['applicable']:
            if v['sql'] == q['gold_sql']:
                rec.update(moved=False, why='SQL unchanged', values_moved=False)
            else:
                t = time.time()
                try:
                    rows = run(v['sql'])
                    ok, why = cmp(g[q['id']], rows)
                    vok, vwhy = match(*rows_of(values_only(g[q['id']])), *rows_of(values_only(rows)))
                    rec.update(moved=not ok, why=why, values_moved=not vok, values_why=vwhy, n_rows=len(rows), secs=round(time.time()-t, 1))
                    rec['_rows'] = rows
                except Exception as e:
                    rec.update(moved=None, why='SQL ERROR: ' + str(e).split('\n')[0])
        else:
            rec.update(moved=False if v['applicable'] is False else None)
        print(rec['id'], rule, rec['applicable'], rec.get('moved'), rec.get('values_moved'), '|', rec.get('why', ''), '|', rec['substitution'][:90], '|', rec['note'][:80], flush=True)
        out.append(rec)
json.dump(out, open('raw_results' + ('_partial' if only else '') + '.json', 'w'), indent=1, default=str)
