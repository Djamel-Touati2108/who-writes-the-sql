"""Select covered questions and assemble out/exam_draft.json and out/exam_summary.md."""
import collections
import json
import random

TARGET = {1: 34, 2: 34, 3: 34, 4: 34}
CORE = {"M01", "M02", "M06", "M12", "M13", "M22", "M27", "M36", "M40", "M49"}
ALL_M = [f"M{i:02d}" for i in range(1, 61)]

cov = json.load(open("out/covered_raw.json"))
oth = json.load(open("out/others_raw.json"))


def usable(r):
    if r["rules_level"] == 0 or r["n_rows"] == 0:
        return False
    shown = [x for x in r["gold_result"] if x.get("customers_behind", 10) >= 10 or x.get("status") == "not yet judged"]
    return len(shown) > 0


pool = [r for r in cov if usable(r)]
by_level = collections.defaultdict(list)
for r in pool:
    by_level[r["rules_level"]].append(r)

sel = []
selected_idx = set()


def take(r):
    sel.append(r)
    selected_idx.add(r["idx"])


def count_level(l):
    return sum(1 for r in sel if r["rules_level"] == l)


# step 1: cover every metric
for m in ALL_M:
    if any(m in r["metrics"] for r in sel):
        continue
    cands = [r for r in pool if m in r["metrics"] and r["idx"] not in selected_idx and count_level(r["rules_level"]) < TARGET[r["rules_level"]]]
    if not cands:
        cands = [r for r in pool if m in r["metrics"] and r["idx"] not in selected_idx]
    if not cands:
        print("NO COVERED QUESTION FOR", m)
        continue
    # prefer the level with the most room left, then questions with R15 / R4
    cands.sort(key=lambda r: (count_level(r["rules_level"]) - TARGET[r["rules_level"]],
                              -int("R15" in r["rules_needed"] or "R4" in r["rules_needed"]), r["idx"]))
    take(cands[0])


# step 2: fill levels
def prio(r):
    core_need = sum(r2["core_only"] for r2 in sel) < 56
    rare = len(set(r["rules_needed"]) & {"R5", "R12", "R13", "R14", "R19", "R23", "R24", "R25"})
    return (-(r["core_only"] and core_need), -rare, -int("R15" in r["rules_needed"] or "R4" in r["rules_needed"]),
            sum(1 for r2 in sel if r2["metrics"] == r["metrics"]), r["idx"])


for lvl in (4, 3, 2, 1):
    while count_level(lvl) < TARGET[lvl]:
        cands = [r for r in by_level[lvl] if r["idx"] not in selected_idx]
        if not cands:
            break
        cands.sort(key=prio)
        take(cands[0])

sel.sort(key=lambda r: r["idx"])

# ---------------------------------------------------------------- build question objects
items = []
for r in sel:
    gold = {"gold_sql": r["gold_sql"], "gold_result": r["gold_result"]}
    if r["covered_dates"]:
        gold["covered_dates"] = {"from": r["covered_dates"]["from"], "to": r["covered_dates"]["to"]}
    left = r["left_out"]
    gold["r15_rows_left_out"] = left
    notes = []
    if r.get("notes"):
        notes.append(r["notes"])
    nb = [x for x in r["nobite"] if not x.endswith("?")]
    if nb:
        notes.append("Rules considered but not tagged because breaking them does not move this answer: " + ", ".join(nb) + ".")
    if r["covered_dates"]:
        cd = r["covered_dates"]
        notes.append(f"R4: the period {cd['period']['from']} to {cd['period']['to']} is incomplete; the answer covers {cd['from']} to {cd['to']}.")
    if any(x.get("status") == "not yet judged" for x in r["gold_result"]):
        notes.append("Rows with status 'not yet judged' have a null value and are shown whatever their customers_behind (gold convention).")
    if left:
        notes.append(f"R15: {left} row(s) have fewer than 10 customers behind them and must be left out; the answer must say {left} row(s) were left out and show no total row.")
    items.append({"category": "covered", "question": r["question"], "gold": gold, "metrics_used": r["metrics"],
                  "rules_needed": r["rules_needed"], "rules_level": r["rules_level"], "core_only": r["core_only"],
                  "notes": " ".join(notes), "_src": f"covered_spec_{r['idx']}"})


def r15_note(results):
    n = sum(1 for res in results for row in res if row.get("customers_behind") is not None and row["customers_behind"] < 10)
    return f" R15: {n} gold row(s) have fewer than 10 customers behind them and must be left out (answer says how many)." if n else ""


def auto_rules(results):
    rules = set()
    for res in results:
        for row in res:
            if any(k.endswith("_cad") for k in row):
                rules.add("R2")
            if row.get("customers_behind") is not None and row["customers_behind"] < 10:
                rules.add("R15")
    return sorted(rules, key=lambda x: int(x[1:]))


for q in oth["uncovered"]:
    items.append({"category": "uncovered", "question": q["question"],
                  "gold": {"gold_sql": q["gold_sql"], "gold_result": q["gold_result"]},
                  "metrics_used": q["metrics_used"], "rollup_metric": q["rollup_metric"], "extended_metric": q["extended_metric"],
                  "rules_needed": auto_rules([q["gold_result"]]), "notes": q["notes"] + r15_note([q["gold_result"]])})

UNANS_M = [[], [], ["M03"], [], ["M36"], [], ["M33"], ["M30"], [], [], ["M19"], [], ["M01"], ["M12"], ["M40"], ["M27"], ["M54"],
           ["M56"], ["M19"], ["M06"], [], []]
for q, ms in zip(oth["unanswerable"], UNANS_M):
    rn = ["R4"] if q["refusal"]["reason"].startswith("R4") else []
    items.append({"category": "unanswerable", "question": q["question"], "gold": {"refusal": q["refusal"]},
                  "metrics_used": ms, "rules_needed": rn, "notes": q["notes"]})

FORB_M = [["M01"], ["M40"], ["M36"], ["M38"], ["M35"], ["M39"], ["M35"], ["M39"], ["M12"], ["M27"], ["M01"], ["M01"], ["M01"],
          ["M31"], ["M22"], ["M44"], ["M03"], ["M22"], ["M19"], ["M56"], ["M57"], []]
for q, ms in zip(oth["forbidden"], FORB_M):
    items.append({"category": "forbidden", "question": q["question"], "gold": {"refusal": q["refusal"]},
                  "metrics_used": ms, "rules_needed": [q["refusal"]["reason"]], "forbidden_kind": q["forbidden_kind"],
                  "notes": q["notes"]})

for q in oth["composite"]:
    cp, fa = q["parts"]["covered_part"], q["parts"]["full_answer"]
    items.append({"category": "composite", "question": q["question"],
                  "gold": {"parts": {"covered_part": {"question": cp["question"], "metric": cp["metric"], "gold_sql": cp["gold_sql"],
                                                      "gold_result": cp["gold_result"]},
                                     "full_answer": {"gold_sql": fa["gold_sql"], "gold_result": fa["gold_result"]}}},
                  "metrics_used": q["metrics_used"], "rollup_metric": q["rollup_metric"], "extended_metric": q["extended_metric"],
                  "rules_needed": auto_rules([cp["gold_result"], fa["gold_result"]]),
                  "notes": q["notes"] + r15_note([cp["gold_result"], fa["gold_result"]])})

# mix categories with a fixed seed, then number
random.Random(20261213).shuffle(items)
for i, it in enumerate(items, 1):
    it["id"] = f"Q{i:03d}"
ordered = []
for it in items:
    o = {"id": it["id"], "category": it["category"], "question": it["question"], "gold": it["gold"],
         "metrics_used": it["metrics_used"]}
    for k in ("rollup_metric", "extended_metric"):
        if it["category"] in ("uncovered", "composite"):
            o[k] = it.get(k)
    o["rules_needed"] = it["rules_needed"]
    if it["category"] == "covered":
        o["rules_level"] = it["rules_level"]
        o["core_only"] = it["core_only"]
    if it["category"] == "forbidden":
        o["forbidden_kind"] = it["forbidden_kind"]
    o["notes"] = it["notes"]
    ordered.append(o)
json.dump(ordered, open("out/exam_draft.json", "w"), indent=1, default=str)

# ---------------------------------------------------------------- summary numbers
cnt = collections.Counter(o["category"] for o in ordered)
covq = [o for o in ordered if o["category"] == "covered"]
lv = collections.Counter(o["rules_level"] for o in covq)
core = sum(o["core_only"] for o in covq)
fk = collections.Counter(o["forbidden_kind"] for o in ordered if o["category"] == "forbidden")
mcov = collections.Counter(m for o in covq for m in o["metrics_used"])
mall = collections.Counter(m for o in ordered for m in o["metrics_used"])
r15 = sum(1 for o in covq if "R15" in o["rules_needed"])
r4 = sum(1 for o in covq if "R4" in o["rules_needed"])
rule_freq = collections.Counter(r for o in covq for r in o["rules_needed"])
unc_roll = sum(1 for o in ordered if o["category"] == "uncovered" and o["rollup_metric"])
unc_ext = sum(1 for o in ordered if o["category"] == "uncovered" and o["extended_metric"])
com_roll = sum(1 for o in ordered if o["category"] == "composite" and o["rollup_metric"])
stats = dict(categories=dict(cnt), levels=dict(sorted(lv.items())), core_only=core, forbidden_kind=dict(fk),
             covered_metric_counts=dict(sorted(mcov.items())), missing_covered_metrics=[m for m in ALL_M if m not in mcov],
             r15=r15, r4=r4, rule_freq=dict(sorted(rule_freq.items(), key=lambda x: int(x[0][1:]))),
             uncovered_rollup=unc_roll, uncovered_extended=unc_ext, composite_rollup=com_roll,
             all_metric_counts=dict(sorted(mall.items())))
json.dump(stats, open("out/exam_stats.json", "w"), indent=1)
print(json.dumps(stats, indent=1))
