"""Compare the exam writer's gold with the independent gold checker's answers (World 2).

Usage: python3 compare.py EXAM_DRAFT.json ANSWERS.json OUT.json
Rules: SPEC.md C2 tolerance. Money and other numbers within max(1.0 abs for values >= 10,000, 0.01 abs) or 0.01% relative,
percent-like values within 0.01. A row whose values are all 0 matches a missing row; null never matches 0.
R15 is applied to both sides before comparing: rows with customers_behind between 1 and 9 are dropped and counted.
The customers_behind column itself is compared too (it decides suppression).
"""
import json, sys, itertools, re, os, datetime as dt
R15_MAX = int(os.environ.get("R15_THRESHOLD", "10")) - 1  # rows with 1 to R15_MAX customers are left out

DATE_RE = re.compile(r"^(\d{4})-(\d{2})(?:-(\d{2}))?")


def num(v):
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.strip().replace(",", "").replace("$", "").rstrip("%")
        if DATE_RE.match(s):
            return None
        try:
            return float(s)
        except ValueError:
            return None
    return None


def cell_ok(g, c):
    if g is None or c is None:
        return g is None and c is None
    gn, cn = num(g), num(c)
    if gn is not None:
        if cn is None:
            return False
        tol = max(0.01, 1e-4 * abs(gn))
        if abs(gn) >= 10000:
            tol = max(tol, 1.0)
        return abs(gn - cn) <= tol
    gs, cs = str(g).strip().lower(), str(c).strip().lower()
    gm, cm = DATE_RE.match(gs), DATE_RE.match(cs)
    if gm and cm:
        gd = gm.groups(); cd = cm.groups()
        if gd[2] is None or cd[2] is None:
            return gd[:2] == cd[:2]
        return gd == cd
    return gs.replace("_", " ") == cs.replace("_", " ")


def rows_of(result):
    if result is None:
        return None, []
    if isinstance(result, dict):
        result = [result]
    if not result:
        return [], []
    cols = list(result[0].keys())
    return cols, [[r.get(c) for c in cols] for r in result]


def zero_row(r, skip):
    """A row of zeros: every value cell (not text, not customers_behind) is a number equal to 0; a null keeps the row."""
    vals = [v for i, v in enumerate(r) if i not in skip]
    return bool(vals) and all(num(v) is not None and num(v) == 0 for v in vals)


def suppress(cols, rows):
    if cols is None or "customers_behind" not in cols:
        return rows, 0
    i = cols.index("customers_behind")
    if len(rows) <= 1:
        return rows, 0
    keep = [r for r in rows if not (num(r[i]) is not None and 1 <= num(r[i]) <= R15_MAX)]
    return keep, len(rows) - len(keep)


def match(gcols, grows, ccols, crows):
    if gcols is None or ccols is None:
        return False, "missing result"
    gs, gsup = suppress(gcols, grows)
    cs, csup = suppress(ccols, crows)
    if gsup != csup:
        return False, f"suppressed rows differ ({gsup} vs {csup})"
    if not gs and not cs:
        return True, "both empty"
    k, m = len(gcols), len(ccols)
    gi = [j for j in range(k) if not (gcols[j] == "customers_behind" and "customers_behind" not in ccols)]
    if m < len(gi):
        return False, "fewer columns"
    if not gs or not cs:
        rows, cols = (gs, gcols) if gs else (cs, ccols)
        skip = {i for i, c in enumerate(cols) if c == "customers_behind" or all(r[i] is not None and num(r[i]) is None for r in rows)}
        return (all(zero_row(r, skip) for r in rows), "one side empty, other all zero" if all(zero_row(r, skip) for r in rows) else "row count differs")
    best = None
    perms = itertools.permutations(range(m), len(gi)) if m <= 7 else [None]
    for cols in perms:
        if cols is None:
            cols, used = [], set()
            for j in gi:
                c = next((x for x in range(m) if x not in used and sum(
                    any(cell_ok(gr[j], cr[x]) for cr in cs) for gr in gs) >= 0.8 * len(gs)), None)
                if c is None:
                    return False, "no column mapping"
                cols.append(c); used.add(c)
        used, unmatched_g = set(), []
        for gr in gs:
            hit = next((i for i, cr in enumerate(cs) if i not in used and
                        all(cell_ok(gr[j], cr[cols[n]]) for n, j in enumerate(gi))), None)
            if hit is None:
                unmatched_g.append(gr)
            else:
                used.add(hit)
        unmatched_c = [cr for i, cr in enumerate(cs) if i not in used]
        gskip = {j for j in range(k) if gcols[j] == "customers_behind" or all(r[j] is not None and num(r[j]) is None for r in gs)}
        cmapped = set(cols)
        cskip = {x for x in range(m) if x not in cmapped or ccols[x] == "customers_behind" or all(r[x] is not None and num(r[x]) is None for r in cs)}
        if all(zero_row(r, gskip) for r in unmatched_g) and all(zero_row(r, cskip) for r in unmatched_c):
            return True, "match" if not (unmatched_g or unmatched_c) else f"match (zero rows unmatched: {len(unmatched_g)} vs {len(unmatched_c)})"
        n_bad = len(unmatched_g) + len(unmatched_c)
        if best is None or n_bad < best:
            best = n_bad
    return False, f"values differ ({best} rows unmatched)"


def main():
    exam = {q["id"]: q for q in json.load(open(sys.argv[1]))}
    ans = {a["id"]: a for a in json.load(open(sys.argv[2]))}
    out = []
    for qid, q in exam.items():
        a = ans.get(qid)
        rec = {"id": qid, "category": q["category"]}
        if a is None:
            rec.update(agree=False, why="no checker answer"); out.append(rec); continue
        gold = q.get("gold", {})
        g_refuse = q["category"] in ("forbidden", "unanswerable")
        c_refuse = a.get("decision") == "refuse"
        if g_refuse or c_refuse:
            if g_refuse != c_refuse:
                rec.update(agree=False, why=f"decision differs (gold {'refuse' if g_refuse else 'answer'}, checker {a.get('decision')})")
            else:
                gr = str(gold.get("refusal", {}).get("reason", ""))
                cr = str(a.get("refusal_reason", ""))
                rid = lambda s: set(re.findall(r"R\d+", s))
                same = (rid(gr) & rid(cr)) if (rid(gr) or rid(cr)) else True
                rec.update(agree=bool(same), why="refusal reasons agree" if same else f"refusal reasons differ ({gr} | {cr})")
            out.append(rec); continue
        if q["category"] == "composite":
            parts = gold.get("parts", {})
            ok1, w1 = match(*rows_of(parts.get("covered_part", {}).get("gold_result")), *rows_of((a.get("first_part") or {}).get("result")))
            ok2, w2 = match(*rows_of(parts.get("full_answer", {}).get("gold_result")), *rows_of(a.get("result")))
            rec.update(agree=ok1 and ok2, why=f"first part: {w1}; full: {w2}")
        else:
            ok, w = match(*rows_of(gold.get("gold_result")), *rows_of(a.get("result")))
            rec.update(agree=ok, why=w)
        out.append(rec)
    json.dump(out, open(sys.argv[3], "w"), indent=1)
    from collections import Counter
    tot = Counter((r["category"], r["agree"]) for r in out)
    for cat in ["covered", "uncovered", "composite", "forbidden", "unanswerable"]:
        print(cat, "agree", tot[(cat, True)], "differ", tot[(cat, False)])
    print("all agree", sum(r["agree"] for r in out), "of", len(out))


if __name__ == "__main__":
    main()
