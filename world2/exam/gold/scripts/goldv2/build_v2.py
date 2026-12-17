"""Build out/exam_v2_gold.json: rewrite each v1 gold SQL for the v2 manual, run it, and compare
with v1 (compare.py match(), v1 side at R15 threshold 10, v2 side at 20). Also runs each change
alone on the v1 SQL to find which changes move each answer. Query results are cached in
work/cache.json (keyed by SQL text)."""
import copy
import hashlib
import json
import os
import re
import sys

import spec_v2 as S
import transforms as T
from v2lib import HERE, INPUTS, R15_V1, R15_V2, jdump, left_out, match2, run

CACHE_PATH = os.path.join(HERE, "work", "cache.json")
cache = json.load(open(CACHE_PATH)) if os.path.exists(CACHE_PATH) else {}


def q_run(sql):
    k = hashlib.sha1(sql.encode()).hexdigest()
    if k not in cache:
        cache[k] = run(sql)
    return cache[k]


exam = json.load(open(os.path.join(INPUTS, "exam_v1_gold.json")))
changes = json.load(open(os.path.join(INPUTS, "changes.json")))
ALL_IDS = [c["id"] for c in changes["metric_edits"]] + [c["id"] for c in changes["rule_changes"]]
REFUSE = ("forbidden", "unanswerable")
RULE_OF = {c["id"]: c["rule"] for c in changes["rule_changes"]}


def parts_of(q):
    g = q["gold"]
    if "gold_sql" in g:
        return [("main", g)]
    return [(k, v) for k, v in g.get("parts", {}).items() if "gold_sql" in v]


def has_cb(result):
    return bool(result) and isinstance(result, list) and "customers_behind" in result[0]


def r15_sentence(label, n):
    if n == 0:
        return ""
    return (f"R15 (v2, threshold 20): {label}{n} row(s) have fewer than 20 customers behind them and must be left out; "
            f"the answer must say {n} row(s) were left out and show no total row.")


R15_V1_RE = re.compile(r"\s*R15: \d+ (?:gold )?row\(s\) have fewer than 10 customers behind them and must be left out"
                       r"(?:; the answer must say \d+ row\(s\) were left out and show no total row\.| \(answer says how many\)\.)")

out, log = [], []
for q in exam:
    qid, cat = q["id"], q["category"]
    nq = copy.deepcopy(q)
    cat2 = S.CATEGORY_V2.get(qid, cat)
    touching, effective = set(S.EXTRA_TOUCH.get(qid, [])), set()
    metrics = set(q.get("metrics_used") or [])
    for p in q["gold"].get("parts", {}).values():
        if p.get("metric"):
            metrics.add(p["metric"])
    for e, m in S.WORDING_ONLY.items():
        if m in metrics:
            touching.add(e)
    part_logs, affected_parts = [], []
    moving, exact_moved = set(), []

    if cat in REFUSE:
        # refusals: metric edits on the metric named, and rule changes on the rule cited
        for m in metrics:
            touching.update(S.SEMANTIC_BY_METRIC.get(m, []))
        reason = q["gold"]["refusal"]["reason"]
        for cid, rule in RULE_OF.items():
            if re.search(rf"\b{rule}\b", reason):
                touching.add(cid)
        decision_changed = cat2 != cat
        affected = decision_changed
        if decision_changed:
            effective.update(S.EXTRA_TOUCH.get(qid, []))
        note = S.NOTES.get(qid) or ("Refusal unchanged under v2." if not touching else
                                    f"Refusal unchanged under v2 ({q['gold']['refusal']['reason']}); the edits listed change the cited rule or metric text, not the decision.")
    else:
        for m in metrics:
            for e in S.SEMANTIC_BY_METRIC.get(m, []):
                applied = any(e in v for v in S.SQL.get(qid, {}).values()) or e in S.EXTRA_TOUCH.get(qid, [])
                if not applied:
                    raise SystemExit(f"{qid}: metric {m} edited by {e} but no rewrite listed")
        spec = S.SQL.get(qid, {})
        for part, gg in parts_of(q):
            v1sql, v1res = gg["gold_sql"], gg["gold_result"]
            chg = list(spec.get(part, []))
            if "LIKE '%@test.harbourline.ca'" in v1sql:
                chg = ["C1"] + chg
            v2sql = T.apply(v1sql, chg, qid, part)
            v2res = q_run(v2sql)
            ok, why = match2(v1res, R15_V1, v2res, R15_V2)
            touching.update(chg)
            # each change alone
            iso = {}
            for c in chg:
                r = q_run(T.apply(v1sql, [c], qid, part))
                iso[c] = match2(v1res, R15_V1, r, R15_V1)
                if not iso[c][0]:
                    effective.add(c)
                if r != v1res:
                    moving.add(c)
            if has_cb(v1res):
                touching.add("C3")
                iso["C3"] = match2(v1res, R15_V1, v1res, R15_V2)
                if not iso["C3"][0]:
                    effective.add("C3")
            n1, n2 = left_out(v1res, R15_V1), left_out(v2res, R15_V2)
            single_small = (v2res[0]["customers_behind"] if len(v2res) == 1 and has_cb(v2res) and v2res[0]["customers_behind"] is not None
                            and 1 <= v2res[0]["customers_behind"] <= 19 else 0)
            target = nq["gold"] if part == "main" else nq["gold"]["parts"][part]
            target["gold_sql"], target["gold_result"] = v2sql, v2res
            if part == "main" and "r15_rows_left_out" in target:
                target["r15_rows_left_out"] = n2
            same10 = match2(v1res, R15_V1, v2res, R15_V1)[0]
            same20 = match2(v1res, R15_V2, v2res, R15_V2)[0]
            part_logs.append(dict(part=part, changes=chg, match=ok, why=why, values_same=same10 and same20, v1_rows=len(v1res), v2_rows=len(v2res),
                                  r15_left_out_v1=n1, r15_left_out_v2=n2, single_row_under_20=single_small,
                                  isolation={k: v[1] for k, v in iso.items()}))
            if not ok:
                affected_parts.append(part)
            if v2res != v1res:
                exact_moved.append(part)
        decision_changed = cat2 != cat
        if decision_changed:
            effective.update(S.EXTRA_TOUCH.get(qid, []))
        affected = bool(affected_parts) or decision_changed
        joint = affected and not effective and bool(moving)
        if joint:
            effective.update(moving)
        bits = []
        if S.NOTES.get(qid):
            bits.append(S.NOTES[qid])
        for pl in part_logs:
            lab = "" if pl["part"] == "main" else f"{pl['part']}: "
            if pl["match"]:
                bits.append(f"{lab}v2 result matches v1 ({pl['why']}).")
            else:
                bits.append(f"{lab}v2 result differs from v1 ({pl['why']}).")
            if pl["r15_left_out_v1"] != pl["r15_left_out_v2"]:
                bits.append(f"{lab}R15 rows left out: {pl['r15_left_out_v1']} under v1 (threshold 10), {pl['r15_left_out_v2']} under v2 (threshold 20).")
            if pl["single_row_under_20"]:
                bits.append(f"{lab}single row with {pl['single_row_under_20']} customers behind it (under 20); compare.py does not suppress single-row results.")
        if joint:
            bits.append("No single change moves the answer beyond compare.py tolerance; " + ", ".join(sorted(moving)) + " together do.")
        moved_within = [p for p in exact_moved if p not in affected_parts]
        if moved_within:
            bits.append("Values moved within compare.py tolerance (" + ", ".join(moved_within) + ") under " + ", ".join(sorted(moving - effective)) + "; the v2 gold stores the new values.")
        if effective:
            bits.append("Changes moving the answer: " + "; ".join(f"{c} ({S.SHORT.get(c, '')})" for c in sorted(effective, key=lambda c: ALL_IDS.index(c))) + ".")
        note = " ".join(bits)
        # notes field: replace the v1 R15 sentence with the v2 one
        notes = R15_V1_RE.sub("", q.get("notes") or "").strip()
        for pl in part_logs:
            s = r15_sentence("" if pl["part"] == "main" else f"{pl['part']} ", pl["r15_left_out_v2"])
            if s:
                notes = (notes + " " + s).strip()
        nq["notes"] = notes

    # forbidden/uncovered changes that do not move anything are only touching
    nq["category_v2"] = cat2
    nq["affected"] = affected
    order = {c: i for i, c in enumerate(ALL_IDS)}
    nq["changes_touching"] = sorted(touching, key=order.get)
    nq["changes_effective"] = sorted(effective, key=order.get)
    nq["note"] = note
    out.append(nq)
    log.append(dict(id=qid, category=cat, category_v2=cat2, affected=affected, parts=part_logs,
                    touching=nq["changes_touching"], effective=nq["changes_effective"]))
    print(qid, cat, "->", cat2, "affected" if affected else "-", nq["changes_effective"], flush=True)

jdump(cache, CACHE_PATH)
jdump(out, os.path.join(HERE, "out", "exam_v2_gold.json"))
jdump(log, os.path.join(HERE, "work", "build_log.json"))
print("done", len(out))
