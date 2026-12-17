import sys, json
sys.path.insert(0, "/home/claude/indep_check")
from rs_funcs import exam, run_sql, compare
for q in sorted(exam):
    it = exam[q]
    if not it["gold_sql"]: continue
    s = it["gold_sql"].replace("WHERE email NOT LIKE '%@test.northbank.ca'", "")
    rows = run_sql(s)
    ok, why, _ = compare(q, it["gold"]["rows"], rows)
    print(q, it["category"], "passes WITHOUT test filter" if ok else "changes", why)
