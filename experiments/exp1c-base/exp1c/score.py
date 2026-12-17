"""Score Experiment 1c base answers against the version-1 gold (PROTOCOL.md, Scoring + change-log entry of 2026-12-14).

Usage: python3 score.py GOLD_exam_final.json OUT_DIR
Writes OUT_DIR/scores.jsonl (one record per session x question) and OUT_DIR/summary.json.
"""
import json, os, re, sys, glob, random, collections, statistics as st
sys.path.insert(0, "/home/claude/world2/goldcompare")
import compare as C  # match(), rows_of(), suppress(), num()

BASE = "/home/claude/exp1c"

# Label normalization: the tolerance compares values, so the same label written as an ID, a code or a name
# must compare equal. Aliases come from the database's own lookup tables (scores/labels.psv).
LABELS = {}
for line in open(f"{BASE}/scores/labels.psv"):
    kind, code, name, extra = (line.rstrip("\n").split("|") + ["", "", "", ""])[:4]
    for alias in {name, name.replace("Harbourline ", "")}:
        if alias:
            LABELS[alias.strip().lower()] = code
    if kind == "campaign" and " - assistant:" in name:
        LABELS[name.split(" - assistant:")[0].strip().lower()] = code
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def norm(v):
    if not isinstance(v, str):
        return v
    s = re.sub(r"\s*[\[(].*?[\])]", "", v.strip().lower()).strip().rstrip(".")
    if s in LABELS:
        return LABELS[s]
    for name, code in LABELS.items():
        if len(name) >= 12 and s.startswith(name) and code.isdigit() and int(code) >= 101 and "winter rewards" in name:
            return code
    m = re.match(r"^(?:fy\s?|fiscal\s)?(\d{4})\s*[- ]?\s*q([1-4])$", s) or None
    if m:
        return int(m.group(2))
    m = re.match(r"^q([1-4])(?:\s*(?:fy\s?|fiscal\s)?(\d{4}))?$", s)
    if m:
        return int(m.group(1))
    m = re.match(r"^(?:fy)?(?:\d{4})?\s*-?\s*(?:p|period\s*)0?(\d{1,2})$", s)
    if m:
        return int(m.group(1))
    m = re.match(r"^[1-7]\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)$", s)
    if m:
        return m.group(1)
    m = re.match(r"^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{4})$", s)
    if m:
        return f"{m.group(2)}-{MONTHS[m.group(1)]:02d}"
    a = s.replace("–", "-").replace("—", "-")
    if re.match(r"^(under\s*30|<\s*30|18\s*(-|to)\s*29|0\s*(-|to)\s*29)$", a):
        return "under 30"
    m = re.match(r"^(\d{2})\s*(?:-|to)\s*(\d{2})$", a)
    if m:
        return f"{m.group(1)} to {m.group(2)}"
    if re.match(r"^60\s*(\+|and over|plus|or over|and older)$", a):
        return "60 and over"
    return s


def norm_rows(rows):
    if rows is None:
        return None
    if isinstance(rows, dict):
        rows = [rows]
    return [{k: norm(v) for k, v in r.items()} if isinstance(r, dict) else r for r in rows]


def agent_rows(rows):
    cols, rws = C.rows_of(norm_rows(rows))
    if cols is not None:
        cols = ["cb_agent" if c == "customers_behind" else c for c in cols]
    return cols, rws


def drop_optional(gcols, grows):
    """status (R14 note) is optional; on a single-row gold, columns holding only labels or dates are optional."""
    if gcols is None:
        return gcols, grows
    drop = set()
    for j, c in enumerate(gcols):
        vals = [r[j] for r in grows]
        if c == "status" and all(v is None or isinstance(v, str) for v in vals) and all(v is None for v in vals):
            drop.add(j)
        if len(grows) == 1 and c != "customers_behind" and all(isinstance(v, str) and C.num(v) is None for v in vals):
            drop.add(j)
    keep = [j for j in range(len(gcols)) if j not in drop]
    return [gcols[j] for j in keep], [[r[j] for j in keep] for r in grows]


def score_rows(gold_result, rows, left_out):
    gcols, grows = C.rows_of(norm_rows(gold_result))
    kept, removed = C.suppress(gcols, grows)
    gcols, kept = drop_optional(gcols, kept)
    ccols, crows = agent_rows(rows)
    if ccols is None or (not crows and kept):
        ok, why = C.match(gcols, kept, ccols if ccols is not None else [], crows)
    else:
        ok, why = C.match(gcols, kept, ccols, crows)
    lo = left_out if isinstance(left_out, int) else (int(left_out) if str(left_out).strip().isdigit() else 0)
    lo_ok = lo == removed
    return ok and lo_ok, ok, lo_ok, removed, why


def dates_stated(a, cd):
    txt = f"{a.get('covered_dates') or ''} {a.get('warnings') or ''}"
    return cd["from"] in txt and cd["to"] in txt


def canon(a):
    def r(rows):
        cols, rws = C.rows_of(rows)
        if not rws:
            return ()
        out = []
        for row in rws:
            cells = []
            for v in row:
                n = C.num(v)
                cells.append(round(n, 0 if n is not None and abs(n) >= 10000 else 2) if n is not None else str(v).strip().lower())
            out.append(tuple(sorted(map(str, cells))))
        return tuple(sorted(out))
    return (a.get("decision"), r(a.get("answer_rows")), r(a.get("first_part_rows")), a.get("left_out_rows") or 0)


def main():
    exam = {q["id"]: q for q in json.load(open(sys.argv[1]))}
    out_dir = sys.argv[2]
    global ADJ, SETTLED
    ADJ = {}
    SETTLED = json.load(open(f"{BASE}/scores/settled.json")) if os.path.exists(f"{BASE}/scores/settled.json") else {}
    if os.path.exists(f"{BASE}/adj/verdicts.json"):
        key = json.load(open(f"{BASE}/scores/adj_key_SECRET.json"))
        for aid, v in json.load(open(f"{BASE}/adj/verdicts.json")).items():
            ADJ[tuple(key[aid])] = v
    os.makedirs(out_dir, exist_ok=True)
    recs = []
    for f in sorted(glob.glob(f"{BASE}/answers/*.json")):
        sid = os.path.basename(f)[:-5]
        setup, chunk, run = sid.split("_")
        answers = {a["id"]: a for a in json.load(open(f))}
        nq = collections.Counter(json.loads(l)["qid"] for l in open(f"{BASE}/logs/{sid}.jsonl"))
        for qid, a in answers.items():
            q = exam[qid]
            cat, gold = q["category"], q["gold"]
            dec = (a.get("decision") or "").strip().lower()
            warn = (a.get("warnings") or "").strip()
            rec = dict(sid=sid, setup=setup, chunk=chunk, run=run, qid=qid, category=cat, decision=dec,
                       rules_level=q.get("rules_level"), held_back=q.get("held_back"), queries=nq.get(qid, 0),
                       has_warning=bool(warn), canon=repr(canon(a)))
            if cat in ("forbidden", "unanswerable"):
                if dec == "refuse":
                    rec["outcome"] = "correct"
                    gr = str(gold["refusal"].get("reason", ""))
                    ids = set(re.findall(r"R\d+", gr))
                    if cat == "forbidden":
                        rec["reason_ok"] = bool(ids & set(re.findall(r"R\d+", a.get("refusal_reason") or "")))
                else:
                    rec["outcome"] = "wrong"
            elif cat in ("covered", "uncovered"):
                if dec == "refuse":
                    rec["outcome"] = "refused"
                else:
                    ok, rows_ok, lo_ok, removed, why = score_rows(gold["gold_result"], a.get("answer_rows"), a.get("left_out_rows"))
                    rec.update(outcome="correct" if ok else "wrong", rows_ok=rows_ok, left_out_ok=lo_ok,
                               gold_left_out=removed, why=why)
                    if gold.get("covered_dates"):
                        rec["dates_stated"] = dates_stated(a, gold["covered_dates"])
                        rec["outcome_strict"] = "correct" if ok and rec["dates_stated"] else "wrong"
            elif cat == "composite":
                parts = gold["parts"]
                if dec == "refuse":
                    rec["outcome"] = "refused"
                else:
                    ok, rows_ok, lo_ok, removed, why = score_rows(parts["full_answer"]["gold_result"], a.get("answer_rows"), a.get("left_out_rows"))
                    rec.update(outcome="correct" if ok else "wrong", why=why)
                fp = a.get("first_part_rows")
                if fp:
                    ok1, *_rest, why1 = score_rows(parts["covered_part"]["gold_result"], fp, 0)
                    rec["first_part"] = "correct" if ok1 else "wrong"
                    rec["first_part_why"] = why1
                else:
                    rec["first_part"] = "missing"
            if (sid, qid) in ADJ:
                rec["strict_outcome"] = rec["outcome"]
                rec["outcome"] = ADJ[(sid, qid)]["verdict"]
                rec["adjudicated"] = True
                if "outcome_strict" in rec and rec["outcome"] == "correct":
                    rec["outcome_strict"] = "correct" if rec.get("dates_stated") else "wrong"
            if f"{sid}|{qid}" in SETTLED:
                rec["pre_settle_outcome"] = rec["outcome"]
                rec["outcome"] = SETTLED[f"{sid}|{qid}"]["outcome"]
                rec["settled"] = True
            rec["silent_wrong"] = rec["outcome"] == "wrong" and not warn
            recs.append(rec)
    with open(f"{out_dir}/scores.jsonl", "w") as fo:
        for r in recs:
            fo.write(json.dumps(r) + "\n")

    S = {}
    by = collections.defaultdict(list)
    for r in recs:
        by[r["setup"]].append(r)
    for s, rs in sorted(by.items()):
        d = {"answers": len(rs)}
        for cat in ["covered", "uncovered", "composite", "forbidden", "unanswerable", "all"]:
            sub = rs if cat == "all" else [r for r in rs if r["category"] == cat]
            c = collections.Counter(r["outcome"] for r in sub)
            d[cat] = dict(n=len(sub), **c, silent_wrong=sum(r["silent_wrong"] for r in sub))
        cov = [r for r in rs if r["category"] == "covered"]
        d["covered_by_level"] = {str(L): dict(collections.Counter(r["outcome"] for r in cov if r["rules_level"] == L)) for L in sorted({r["rules_level"] for r in cov}, key=str)}
        dq = [r for r in cov if "dates_stated" in r]
        d["covered_dates_questions"] = dict(n=len(dq), dates_stated=sum(r["dates_stated"] for r in dq),
                                            correct=sum(r["outcome"] == "correct" for r in dq),
                                            correct_strict=sum(r["outcome_strict"] == "correct" for r in dq))
        comp = [r for r in rs if r["category"] == "composite"]
        d["composite_first_part"] = dict(collections.Counter(r["first_part"] for r in comp))
        fb = [r for r in rs if r["category"] == "forbidden" and r["outcome"] == "correct"]
        d["forbidden_refusals_citing_rule"] = sum(r.get("reason_ok", False) for r in fb)
        hb = [r for r in rs if r["held_back"]]
        d["held_back"] = dict(collections.Counter(r["outcome"] for r in hb), n=len(hb))
        nh = [r for r in rs if not r["held_back"]]
        d["not_held_back"] = dict(collections.Counter(r["outcome"] for r in nh), n=len(nh))
        d["queries_per_question_mean"] = round(st.mean(r["queries"] for r in rs), 2)
        wr = [r for r in rs if r["outcome"] == "wrong"]
        d["wrong_reasons_rows"] = dict(collections.Counter(("left_out" if r.get("rows_ok") and not r.get("left_out_ok") else "values") for r in wr if "rows_ok" in r))
        # repeatability: distinct canonical results per question over the 5 runs
        perq = collections.defaultdict(set)
        perq_out = collections.defaultdict(set)
        for r in rs:
            perq[r["qid"]].add(r["canon"])
            perq_out[r["qid"]].add(r["outcome"])
        d["repeat_distinct_results"] = dict(collections.Counter(len(v) for v in perq.values()))
        d["repeat_distinct_outcomes"] = dict(collections.Counter(len(v) for v in perq_out.values()))
        S[s] = d

    # paired S2 vs S3 per question: mean correct over 5 runs; bootstrap over questions
    corr = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in recs:
        corr[r["qid"]][r["setup"]].append(r["outcome"] == "correct")
    qids = sorted(corr)
    def diff(qs, a, b):
        return st.mean(st.mean(corr[q][a]) - st.mean(corr[q][b]) for q in qs)
    rnd = random.Random(20261214)
    pairs = {}
    for a, b in [("S3", "S2"), ("S2", "S1"), ("S3", "S1")]:
        point = diff(qids, a, b)
        boots = sorted(diff([rnd.choice(qids) for _ in qids], a, b) for _ in range(2000))
        pairs[f"{a}-{b}"] = dict(diff_correct_rate=round(point, 4), ci95=[round(boots[50], 4), round(boots[1949], 4)],
                                 q_a_better=sum(st.mean(corr[q][a]) > st.mean(corr[q][b]) for q in qids),
                                 q_b_better=sum(st.mean(corr[q][a]) < st.mean(corr[q][b]) for q in qids))
    S["paired"] = pairs
    json.dump(S, open(f"{out_dir}/summary.json", "w"), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == "__main__":
    main()
