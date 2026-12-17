import json, collections
G = {'a': 'A. Loan product and currency versions (E001-E048)', 'b': 'B. Trailing 3- and 12-month windows (E049-E068)',
     'c': 'C. Deposit product, segment, 60/120-day and channel versions (E069-E122)', 'd': 'D. Year-over-year (E123-E128)',
     'e': 'E. Primary-only, medians and ratios (E129-E140)', 'f': 'F. Strict R25 (0 versus no row) and 29 February birthdays',
     'g': 'G. R15 helper spot checks'}
allr, cnt, st = [], collections.Counter(), collections.Counter()
for g in G:
    rs = json.load(open(f'../results_{g}.json'))
    for r in rs:
        r['grp'] = g; allr.append(r); st[r['status']] += 1
        for e in r['eids']: cnt[e] += 1
missing = [f'E{i:03d}' for i in range(1, 141) if not cnt[f'E{i:03d}']]
nm = sum(r.get('nullmiss', 0) for r in allr)
rows_c = sum(r.get('n_cube', 0) for r in allr); rows_s = sum(r.get('n_sql', 0) for r in allr)
L = []
L.append(open('report_head.md').read().format(
    n=len(allr), match=st['MATCH'], mism=st['MISMATCH'], err=st['CUBE_ERROR'] + st['SQL_ERROR'],
    covered=140 - len(missing), rows_c=rows_c, rows_s=rows_s, nm=nm,
    strict=sum(1 for r in allr if r['grp'] in 'fg')))
L.append('\n## Every probe\n')
L.append('Columns: probe, metrics, what it asks, rows returned by Cube / by my SQL, rows that differ, result. ')
L.append('"null=no row" counts rows where one side returns the metric as null and the other returns no row (both mean no value).\n')
for g, title in G.items():
    L.append(f'\n### {title}\n')
    L.append('| Probe | Metrics | What it asks | Cube rows | SQL rows | Differing | null=no row | Result |')
    L.append('| --- | --- | --- | --- | --- | --- | --- | --- |')
    for r in allr:
        if r['grp'] != g: continue
        L.append(f"| {r['id']} | {', '.join(r['eids'])} | {r['desc'].replace('|','/')} | {r.get('n_cube','')} | {r.get('n_sql','')} | "
                 f"{r.get('n_diff','')} | {r.get('nullmiss','')} | {r['status']} |")
L.append('\n## Coverage per metric (number of probes)\n')
L.append(', '.join(f'{k} {v}' for k, v in sorted(cnt.items())))
L.append('\n' + open('report_tail.md').read())
open('../extmodelcheck_report.md', 'w').write('\n'.join(L))
print(len(allr), st, missing)
