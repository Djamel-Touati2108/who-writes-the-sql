"""Every public measure compiles and returns a value (whole data period, no dimensions)."""
import json, yaml, os
from cq import cube, meta
m = meta()
res = {}
hidden = []
for c in m['cubes']:
    for ms in c['measures']:
        n = ms['name']
        try:
            d = cube({"measures": [n]})
            v = d[0][n] if d else None
            res[n] = v
        except Exception as e:
            res[n] = "ERROR " + str(e)[:300]
# non-public members: count them from YAML
for f in sorted(os.listdir('../cube/model/cubes')):
    cb = yaml.safe_load(open('../cube/model/cubes/' + f))['cubes'][0]
    for ms in cb.get('measures') or []:
        if ms.get('public') is False:
            hidden.append(cb['name'] + '.' + ms['name'])
json.dump({"public": res, "non_public": hidden}, open('t_all_measures.json', 'w'), indent=1)
bad = {k: v for k, v in res.items() if v is None or str(v).startswith('ERROR')}
print(len(res), 'public measures;', len(bad), 'null/error;', len(hidden), 'non-public components')
for k, v in bad.items(): print(k, v)
