"""Compute gold for covered specs and prune candidate rule tags by bite checks.

Writes out/covered_raw.json. Uses cache.json keyed by SQL hash.
"""
import hashlib
import json
import os
import sys
import traceback

from lib import B, P, run, same_answer, displayed, DATA_START
from families import build
from covered_specs import S

CACHE_F = "cache.json"
cache = json.load(open(CACHE_F)) if os.path.exists(CACHE_F) else {}

MONEY = {"M01", "M04", "M07", "M08", "M09", "M11", "M13", "M14", "M15", "M16", "M18", "M27", "M28", "M32", "M33", "M34",
         "M35", "M36", "M37", "M38", "M39", "M40", "M43", "M45", "M46", "M47", "M48"}
LOAN = {f"M{i:02d}" for i in list(range(1, 19)) + list(range(27, 40))}
CUSTCOUNT = {"M03", "M17", "M42", "M49", "M51", "M52", "M53", "M55"}
ORIG = {"M12", "M13", "M14", "M15", "M16", "M17", "M18", "M44", "M50"}
OWN_CUSTOMER = {f"M{i}" for i in range(19, 27)} | {"M50", "M54", "M56", "M57", "M58", "M59", "M60"}
CORE = {"M01", "M02", "M06", "M12", "M13", "M22", "M27", "M36", "M40", "M49"}


def cached_run(sql):
    h = hashlib.sha1(sql.encode()).hexdigest()
    if h not in cache:
        cache[h] = run(sql)
    return cache[h]


def candidates(sp):
    ms, dims, f = set(sp["metrics"]), set(sp["dims"]), set(sp["filters"])
    dd = dims | f
    c = set(sp["extra_cands"])
    if ms & MONEY:
        c.add("R2")
    w = sp["when"]
    if isinstance(w, P) and (w.fiscal or w.grain in ("fy", "fq", "fp")):
        c.add("R7")
    if "region" in dd:
        c.add("R8")
    if dd & {"segment", "age_band"} or "M57" in ms:
        c.add("R9")
    if "segment" in dd or ms & {"M53", "M58", "M59", "M60"}:
        c.add("R22")
    if "branch_id" in dd and ms & (LOAN | {"M37", "M38"}):
        c.add("R10")
        c.add("R22")
    if ms & CUSTCOUNT or (dd & {"region", "segment", "age_band"} and not ms <= OWN_CUSTOMER):
        c.add("R11")
    if ms & {"M30", "M31"}:
        c.add("R14")
    if ms & {"M35", "M39"}:
        c.add("R13")
    if ms & {"M58", "M59", "M60"}:
        c.add("R19")
    if "M25" in ms:
        c.add("R23")
    if ms & {"M54", "M55"}:
        c.add("R24")
    if ms & {"M05", "M06", "M07", "M08", "M09", "M10", "M11", "M18", "M31"} and dims:
        c.add("R25")
    if sp["r5"]:
        c.add("R5")
    if sp.get("r12"):
        c.add("R12")
    return sorted(c, key=lambda r: int(r[1:]))


def make(sp, b):
    if sp.get("r12") and b.has("R12"):
        sub, col = sp["r12"]
        inner, keys = build(b, sp["metrics"], sp["when"], sp["dims"] + [sub], sp["filters"])
        from families import outname
        sc = outname(sub)
        k = [x for x in keys if x != sc]
        sel = ", ".join(k + [f"ROUND(AVG({col}), 4) AS {col}", "MAX(customers_behind) AS customers_behind"])
        return (f"SELECT {sel} FROM ({inner}) t" + (f" GROUP BY {', '.join(k)}" if k else "")), k
    if sp["r5"] and b.has("R5"):
        return build(b, sp["metrics"], sp["r5"], sp["dims"], sp["filters"], nogroup=True)
    return build(b, sp["metrics"], sp["when"], sp["dims"], sp["filters"])


def main():
    out = []
    only = set(sys.argv[1:])
    for i, sp in enumerate(S):
        if only and str(i) not in only:
            continue
        rec = {"idx": i, "question": sp["question"], "metrics": sp["metrics"], "notes": sp["notes"]}
        try:
            sql, keys = make(sp, B())
            gold = cached_run(sql)
        except Exception as e:
            print("GOLD FAIL", i, sp["question"], e)
            traceback.print_exc()
            continue
        rec["gold_sql"], rec["keys"], rec["gold_result"] = sql, keys, gold
        w = sp["when"]
        forced, cov = [], None
        if isinstance(w, P):
            if w.incomplete():
                cov = {"from": str(w.covered()[0]), "to": str(w.covered()[1]),
                       "period": {"from": str(w.start), "to": str(w.end)}}
                forced.append("R4")
            elif set(sp["metrics"]) & ORIG and w.start < DATA_START:
                forced.append("R4")
        forced += sp.get("force", [])
        bites, nobite = list(forced), []
        for r in candidates(sp):
            try:
                vsql, vkeys = make(sp, B({r}))
                if vsql == sql:
                    nobite.append(r)
                    continue
                var = cached_run(vsql)
                if same_answer(gold, var, keys):
                    nobite.append(r)
                else:
                    bites.append(r)
            except Exception as e:
                print("VAR FAIL", i, r, str(e)[:200])
                nobite.append(r + "?")
        shown, left = displayed(gold, keys)
        if left > 0:
            bites.append("R15")
        if set(sp["metrics"]) & ORIG and isinstance(w, P) and w.start < DATA_START and "R4" not in bites:
            bites.append("R4")
        bites = sorted(set(bites), key=lambda r: int(r[1:]))
        rec.update(rules_needed=bites, nobite=nobite, left_out=left, covered_dates=cov,
                   rules_level=min(4, len(bites)), core_only=set(sp["metrics"]) <= CORE, n_rows=len(gold))
        print(i, rec["rules_level"], bites, "nobite", nobite, "rows", len(gold), "left", left, "|", sp["question"][:70], flush=True)
        out.append(rec)
        json.dump(cache, open(CACHE_F, "w"))
    fn = "out/covered_raw.json" if not only else "out/covered_partial.json"
    json.dump(out, open(fn, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
