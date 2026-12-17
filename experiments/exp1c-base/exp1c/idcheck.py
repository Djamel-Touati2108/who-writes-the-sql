import json,glob,os
c=json.load(open('chunks.json'))['chunks']
for f in sorted(glob.glob('answers/*.json')):
    sid=os.path.basename(f)[:-5];k=int(sid.split('_')[1][1:])-1
    ch=c[k] if isinstance(c,list) else c[sorted(c)[k]]
    ids=[x['id'] for x in json.load(open(f))]
    bad=sorted(set(ch)^set(ids));dup=len(ids)-len(set(ids))
    if bad or dup: print(sid,'MISMATCH',bad,'dups',dup)
print('checked',len(glob.glob('answers/*.json')))
