"""Write out/summary.md from out/exam_v2_gold.json and inputs/changes.json."""
import json
import os
from collections import Counter

import spec_v2 as S
from v2lib import HERE, INPUTS

v2 = json.load(open(os.path.join(HERE, "out", "exam_v2_gold.json")))
ch = json.load(open(os.path.join(INPUTS, "changes.json")))
log = {r["id"]: r for r in json.load(open(os.path.join(HERE, "work", "build_log.json")))}
changes = ch["metric_edits"] + ch["rule_changes"]
CATS = ["covered", "uncovered", "composite", "forbidden", "unanswerable"]

L = []
w = L.append
n_aff = sum(q["affected"] for q in v2)
w("# Exam v2 gold: summary\n")
w(f"{len(v2)} questions. {n_aff} are affected: their v2 gold answer differs from the v1 gold "
  "(compare.py match() fails with the v1 side suppressed at R15 threshold 10 and the v2 side at 20), "
  "or their category or refusal changes.\n")
w("Terms used below:\n")
w("- **touches**: the change's new text applies to the question (its metric, a rule it uses, the dimension it shows, or the rule its refusal cites). "
  "C1 and C3 apply to every answered question with test-customer filtering or a customers_behind column.")
w("- **moves**: applied alone to the v1 gold SQL (C3: applied alone to the v1 result), the change makes match() fail, "
  "or it changes the category. For Q234 no single change does, but C2, C5 and E14 together do; all three are counted for it.\n")

w("## Questions affected, by category\n")
w("| v1 category | questions | affected | not affected |")
w("| --- | ---: | ---: | ---: |")
for c in CATS:
    qs = [q for q in v2 if q["category"] == c]
    a = sum(q["affected"] for q in qs)
    w(f"| {c} | {len(qs)} | {a} | {len(qs) - a} |")
w(f"| all | {len(v2)} | {n_aff} | {len(v2) - n_aff} |\n")

# why affected
why = Counter()
for q in v2:
    if not q["affected"]:
        continue
    parts = log[q["id"]]["parts"]
    vals = any(not p["values_same"] for p in parts)
    sup = any(not p["match"] for p in parts)
    if q["category_v2"] != q["category"]:
        why["category change"] += 1
    if vals:
        why["values or rows differ"] += 1
    elif sup:
        why["only the number of R15-suppressed rows differs"] += 1
w("How the affected questions differ (a question can be counted twice when its category also changes): "
  + "; ".join(f"{k}: {v}" for k, v in why.items()) + ".\n")

w("## Questions per change\n")
w("| change | kind | what | touches | moves | questions it moves |")
w("| --- | --- | --- | ---: | ---: | --- |")
for c in changes:
    cid = c["id"]
    what = (f"{c['metric']} renamed or reworded, same definition" if cid in S.WORDING_ONLY else S.SHORT.get(cid, ""))
    t = [q["id"] for q in v2 if cid in q["changes_touching"]]
    e = [q["id"] for q in v2 if cid in q["changes_effective"]]
    kind = "rule" if c["kind"] == "rule_change" else ("metric (wording only)" if cid in S.WORDING_ONLY else "metric")
    w(f"| {cid} | {kind} | {what} | {len(t)} | {len(e)} | {', '.join(e) if e else '-'} |")
w("")
never = [c["id"] for c in changes if not any(c["id"] in q["changes_effective"] for q in v2)]
w(f"Changes that move no question: {', '.join(never)}.\n")
w("Why some changes move nothing:\n")
w("- E1, E2, E4, E6, E8, E11, E13, E15, E17, E19, E21, E23, E25, E27, E29 rename or reword a metric without changing what it counts.")
w("- C1: the data has no `@qa.harbourline.ca` customers and no test email in other letter case (400 test customers either way).")
w("- E9, E10: the data has no same-day withdrawals (withdrawn with decision_date = received_date).")
w("- C4: no exam question asks for M15 or M16 by age band; the R17 refusals (Q042, Q065) stand.")
w("- C10: no exam question returns officer names; officer breakdowns already show officer_id, and the R16 refusals stand.")
w("- E3: its only answered question (Q004) asks for the 15-day share explicitly, so the change moves its category, not its numbers; Q018 stays an R18 refusal.\n")

w("## Category changes\n")
cc = [q for q in v2 if q["category_v2"] != q["category"]]
if cc:
    w("| question | v1 | v2 | why |")
    w("| --- | --- | --- | --- |")
    for q in cc:
        w(f"| {q['id']} | {q['category']} | {q['category_v2']} | {S.NOTES.get(q['id'], q['note'])} |")
else:
    w("None.")
w("")
w("No covered question becomes forbidden and no refusal becomes answerable: no question asks for M15/M16 by age band (C4) or "
  "for officer names (C10), none asks about prepayment penalties as such (E20 makes those outside the catalog), and every "
  "refusal's rule or missing data is unchanged.\n")

w("## R15 threshold (C3)\n")
sup_q = [q["id"] for q in v2 if "C3" in q["changes_effective"]]
only_sup = [qid for qid in sup_q if all(p["values_same"] for p in log[qid]["parts"])]
w(f"C3 changes the number of suppressed rows in {len(sup_q)} questions; in {len(only_sup)} of them it is the only change that moves the answer "
  f"({', '.join(only_sup)}). `r15_rows_left_out` and the R15 sentence in `notes` now give the v2 count (threshold 20). "
  "compare.py does not suppress single-row results; no single-row v2 result has 1 to 19 customers behind it.\n")

w("## Decisions worth checking\n")
for qid in ["Q004", "Q035", "Q069", "Q181", "Q206", "Q140", "Q106", "Q223"]:
    w(f"- {qid}: {S.NOTES[qid]}")
w("- C8 (region on the metric's date) only moves results for dates before a customer's last move; Q191 (end of September 2026) is unchanged because the current address is the one valid on 2026-09-30.")
w("- Results that moved but stay within compare.py tolerance (for example Q007, Q043, Q146) are not counted as affected; their v2 gold stores the new values.\n")

w("## Files\n")
w("- `out/exam_v2_gold.json`: v1 structure with v2 `gold_sql` / `gold_result` (and `r15_rows_left_out`, `notes`), plus `category_v2`, `affected`, `changes_touching`, `changes_effective`, `note`.")
w("- Scripts: `v2lib.py` (DB, match with per-side R15 threshold), `transforms.py` (one SQL rewrite per change), `spec_v2.py` (which change applies where, decisions), `build_v2.py` (build and compare), `rerun_v1.py` (v1 SQL reproduces all 175 v1 results exactly), `summarize.py` (this file).")
w("- `work/build_log.json`: per question and part, the match result, R15 counts and each change's isolated effect.")

open(os.path.join(HERE, "out", "summary.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
