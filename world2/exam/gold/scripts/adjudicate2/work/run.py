import json, sys, psycopg2, decimal, datetime
d = json.load(open('/home/claude/w2build/adjudicate2/inputs/differences.json'))
conn = psycopg2.connect(host='127.0.0.1', port=5433, user='w2_reader', dbname='world2')
conn.set_session(readonly=True, autocommit=True)
def run(sql):
    cur = conn.cursor()
    cur.execute(sql)
    cols = [c[0] for c in cur.description]
    rows = cur.fetchall()
    def conv(v):
        if isinstance(v, decimal.Decimal): return float(v)
        if isinstance(v, (datetime.date, datetime.datetime)): return str(v)
        return v
    return cols, [[conv(v) for v in r] for r in rows]
out = {}
for q in d:
    if sys.argv[1:] and q['id'] not in sys.argv[1:]: continue
    out[q['id']] = {}
    for s in 'AB':
        for key in ('sql', 'first_part_sql'):
            sql = q[s].get(key)
            if not sql: continue
            try:
                out[q['id']][s + ':' + key] = run(sql)
            except Exception as e:
                out[q['id']][s + ':' + key] = str(e)
json.dump(out, open('/home/claude/w2build/adjudicate2/work/results.json', 'w'), indent=0)
for k, v in out.items():
    for kk, vv in v.items():
        print(k, kk, len(vv[1]) if isinstance(vv, tuple) else vv)
