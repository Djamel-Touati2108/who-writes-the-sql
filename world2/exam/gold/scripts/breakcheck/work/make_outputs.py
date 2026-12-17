import json
from collections import Counter, defaultdict
r = json.load(open('raw_results.json'))
d = json.load(open('../inputs/covered_with_tags.json'))
order = {q['id']: i for i, q in enumerate(d)}
out = []
for x in r:
    notes = []
    if x['note']:
        notes.append(x['note'])
    if x['applicable']:
        if x.get('why') == 'SQL unchanged':
            notes.append('broken SQL identical to gold; result unchanged')
        else:
            notes.append('match(): ' + x['why'])
            if x['moved'] and not x['values_moved']:
                notes.append('moved only through customers_behind: the visible rows and values match; only the customers_behind column or the number of suppressed rows differs')
    out.append(dict(id=x['id'], rule=x['rule'], applicable=bool(x['applicable']),
                    moved=(x['moved'] if x['applicable'] else None),
                    broken_sql=x['broken_sql'] if x['applicable'] else None,
                    substitution=x['substitution'] if x['applicable'] else 'not applicable',
                    note='; '.join(notes)))
assert all(o['moved'] in (True, False) for o in out if o['applicable'])
json.dump(out, open('../out/break_results.json', 'w'), indent=1)

lv = []
by = defaultdict(list)
for o in out:
    by[o['id']].append(o)
for q in d:
    rs = sorted(by[q['id']], key=lambda o: int(o['rule'][1:]))
    kept = [o['rule'] for o in rs if o['moved']]
    lv.append(dict(id=q['id'], tagged_rules=[o['rule'] for o in rs], kept_rules=kept,
                   dropped_not_applicable=[o['rule'] for o in rs if not o['applicable']],
                   dropped_not_moved=[o['rule'] for o in rs if o['applicable'] and not o['moved']],
                   level=min(len(kept), 4)))
json.dump(lv, open('../out/levels.json', 'w'), indent=1)

# stats for summary
tag = Counter(o['rule'] for o in out)
na = Counter(o['rule'] for o in out if not o['applicable'])
nm = Counter(o['rule'] for o in out if o['applicable'] and not o['moved'])
kept = Counter(o['rule'] for o in out if o['moved'])
cbonly = Counter(x['rule'] for x in r if x['applicable'] and x['moved'] and not x.get('values_moved'))
dist = Counter(l['level'] for l in lv)
print('rule tagged NA notmoved kept cb_only')
for k in sorted(tag, key=lambda s: int(s[1:])):
    print(k, tag[k], na[k], nm[k], kept[k], cbonly[k])
print('total', sum(tag.values()), sum(na.values()), sum(nm.values()), sum(kept.values()), sum(cbonly.values()))
print('levels', sorted(dist.items()))
# levels ignoring cb-only moves
alt = Counter()
cbset = {(x['id'], x['rule']) for x in r if x['applicable'] and x['moved'] and not x.get('values_moved')}
for l in lv:
    alt[min(len([k for k in l['kept_rules'] if (l['id'], k) not in cbset]), 4)] += 1
print('levels if customers_behind-only moves were not counted', sorted(alt.items()))
print('level-0 questions', [l['id'] for l in lv if l['level'] == 0])
print([ (l['id'], l['tagged_rules'], l['kept_rules']) for l in lv if l['level']==0])
