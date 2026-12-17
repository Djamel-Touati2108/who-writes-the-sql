"""Rerun every v1 gold SQL and check it reproduces the stored v1 gold_result (match at the v1 threshold).
Writes work/v1_rerun.json: {qid|part: {"ok":..,"why":..,"secs":..}}."""
import json
import os
import sys
import time

from v2lib import HERE, INPUTS, R15_V1, jdump, match2, run

exam = json.load(open(os.path.join(INPUTS, "exam_v1_gold.json")))
only = set(sys.argv[1:])
out = {}
for q in exam:
    if only and q["id"] not in only:
        continue
    g = q["gold"]
    items = []
    if "gold_sql" in g:
        items.append(("main", g))
    for k, v in g.get("parts", {}).items():
        if "gold_sql" in v:
            items.append((k, v))
    for part, gg in items:
        t = time.time()
        try:
            res = run(gg["gold_sql"])
            ok, why = match2(gg["gold_result"], R15_V1, res, R15_V1)
            exact = res == gg["gold_result"]
        except Exception as e:  # noqa
            ok, why, exact = False, f"error: {e}", False
        secs = round(time.time() - t, 1)
        out[f"{q['id']}|{part}"] = {"ok": ok, "why": why, "exact": exact, "secs": secs}
        print(q["id"], part, ok, exact, why, secs, flush=True)
jdump(out, os.path.join(HERE, "work", "v1_rerun.json"))
print("ok", sum(v["ok"] for v in out.values()), "of", len(out), "exact", sum(v["exact"] for v in out.values()))
