import json
r = json.load(open('results.json'))
# Q072: key (branch, quarter)
def qkey(v):
    s=str(v); return s[-1]
for qid, kA, kB, vA, vB in [
  ('Q072', ('quarter','branch_id'), ('quarter','branch_id'), ['gross_revenue_cad','customers_behind'], ['gross_revenue_cad','customers_behind']),
  ('Q133', ('officer_id',), ('officer_id',), ['missed_installments','customers_behind'], ['missed_installments','customers_behind']),
  ('Q148', ('fiscal_quarter','age_band'), ('fiscal_quarter','age_band'), ['complaints_opened','customers_behind'], ['complaints_opened','customers_behind']),
  ('Q185', ('region',), ('province',), ['pull_through_rate_pct','customers_behind'], ['pull_through_rate_pct','customers_behind']),
]:
    ca, ra = r[qid]['A:sql']; cb, rb = r[qid]['B:sql']
    print(qid, ca, cb)
    def idx(cols, rows, keys, vals):
        m={}
        for row in rows:
            dct=dict(zip(cols,row))
            k=tuple(qkey(dct[x]) if x in('quarter','fiscal_quarter') else dct[x] for x in keys)
            m[k]=[dct[x] for x in vals]
        return m
    A=idx(ca,ra,kA,vA); B=idx(cb,rb,kB,vB)
    print(' keys only A', set(A)-set(B), 'only B', set(B)-set(A))
    nd=0
    for k in A:
        if k in B:
            a,b=A[k],B[k]
            bad = (a[0] is None) != (b[0] is None) or (a[0] is not None and abs(a[0]-b[0])> max(0.01 if qid=='Q185' else 1, 1e-4*abs(a[0]))) or a[1]!=b[1]
            if bad: nd+=1; print('  diff',k,a,b)
    print(' ndiff',nd, 'min customers A', min(v[1] for v in A.values()))
