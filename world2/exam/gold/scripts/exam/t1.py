import time
from lib import *
from families import build
b=B()
tests=[
 (['M01','M02','M04'], ['2025-06-30'], [], {}),
 (['M03'], ['2025-06-30'], ['region'], {}),
 (['M13','M12','M15'], P('2025-01-01','2025-03-31'), ['product'], {}),
 (['M22'], P(fy=2025,fq=2), ['channel'], {}),
 (['M30'], P('2026-07-01','2026-09-30',grain='month'), [], {}),
 (['M35'], P('2025-01-01','2025-12-31',grain='quarter'), ['product'], {}),
 (['M38'], P('2025-01-01','2025-03-31'), ['branch_id'], {}),
 (['M49'], ['2025-12-31'], ['segment'], {}),
 (['M55'], ['2025-03-31','2025-04-30'], ['region'], {}),
 (['M53'], ['2025-12-31'], [], {}),
 (['M48'], ['2025-12-31'], ['currency'], {}),
 (['M59'], P('2025-01-01','2025-12-31'), ['campaign_channel'], {}),
 (['M17'], P('2025-01-01','2025-12-31'), ['product'], {}),
]
for ms,w,d,f in tests:
    t=time.time()
    sql,keys=build(b,ms,w,d,f)
    try:
        r=run(sql)
        print(ms, round(time.time()-t,1),'s', len(r), r[:3])
    except Exception as e:
        print(ms,'ERR',e); print(sql); break
