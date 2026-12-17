import json,sys,os
s=json.load(open('sessions.json'));sid,tu=sys.argv[1],int(sys.argv[2])
p=s[sid]['parts'];n=sum(1 for _ in open(f'logs/{sid}.jsonl')) if os.path.exists(f'logs/{sid}.jsonl') else 0
pre=sum(1 for _ in open(f'logs/{sid}.pre.jsonl')) if os.path.exists(f'logs/{sid}.pre.jsonl') else 0
ok=os.path.exists(f'answers/{sid}.json') and tu==p+n+pre+1
na=len(json.load(open(f'answers/{sid}.json'))) if os.path.exists(f'answers/{sid}.json') else 0
open('compliance.tsv','a').write(f"{sid}\t{p}\t{n}\t{tu}\t{'yes' if ok else 'no'}\n")
print(sid,p,n,'pre',pre,tu,'answers',na,'OK' if ok else 'NONCOMPLIANT')
