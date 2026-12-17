"""Run gold SQL for uncovered and composite questions; write out/others_raw.json."""
import json
from lib import run
from others import U, C, N, F

out = {"uncovered": [], "composite": [], "unanswerable": N, "forbidden": F}
for q in U:
    q = dict(q)
    try:
        q["gold_result"] = run(q["gold_sql"])
    except Exception as e:
        print("FAIL U", q["question"], e); continue
    print("U", len(q["gold_result"]), q["gold_result"][:4], "|", q["question"][:60])
    out["uncovered"].append(q)
for q in C:
    q = json.loads(json.dumps(q))
    ok = True
    for k in ("covered_part", "full_answer"):
        try:
            q["parts"][k]["gold_result"] = run(q["parts"][k]["gold_sql"])
        except Exception as e:
            print("FAIL C", k, q["question"], e); ok = False
    if ok:
        print("C", q["parts"]["covered_part"]["gold_result"][:2], "||", q["parts"]["full_answer"]["gold_result"][:4], "|", q["question"][:50])
        out["composite"].append(q)
json.dump(out, open("out/others_raw.json", "w"), indent=1, default=str)
print({k: len(v) for k, v in out.items()})
