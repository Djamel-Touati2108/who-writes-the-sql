import json,difflib,sys
r=json.load(open('raw_results.json'))
d={q['id']:q for q in json.load(open('../inputs/covered_with_tags.json'))}
def show(i,rule,w=500):
    xs=[a for a in r if a['id']==i and a['rule']==rule]
    if not xs: print('none',i,rule); return
    x=xs[0]
    print('#####',i,rule,'moved=',x['moved'],x.get('why'),'|',x['substitution'], '|', x['note'])
    if x['broken_sql']:
        for l in difflib.unified_diff(d[i]['gold_sql'].split('\n'),x['broken_sql'].split('\n'),lineterm='',n=0):
            if l.startswith(('---','+++','@@')): continue
            print(l[:w])
for a in sys.argv[1:]:
    i,rule=a.split(':'); show(i,rule)
