import json, time
from db import run, cmp
d = json.load(open('../inputs/covered_with_tags.json'))
g = json.load(open('../inputs/gold_results.json'))
out = {}
for q in d:
    t = time.time()
    rows = run(q['gold_sql'])
    ok, why = cmp(g[q['id']], rows)
    out[q['id']] = rows
    print(q['id'], ok, why, round(time.time()-t, 1), flush=True)
json.dump(out, open('gold_rerun.json', 'w'))
