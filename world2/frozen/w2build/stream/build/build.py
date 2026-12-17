import json, random, re, sys, os
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data_groups import ROLES, GROUPS
from data_singles import COVERED, OTHER, UNCOVERED

random.seed(20261001)
DAYS = ['2026-10-01', '2026-10-02', '2026-10-05', '2026-10-06', '2026-10-07', '2026-10-08', '2026-10-09',
        '2026-10-12', '2026-10-13', '2026-10-14', '2026-10-15', '2026-10-16', '2026-10-19', '2026-10-20',
        '2026-10-21', '2026-10-22', '2026-10-23', '2026-10-26', '2026-10-27', '2026-10-28', '2026-10-29',
        '2026-10-30']
ND = len(DAYS)
# weekday weights: Mon..Fri
WD_W = {0: 1.2, 1: 1.15, 2: 1.05, 3: 1.0, 4: 0.7}
import datetime as dt
day_w = [WD_W[dt.date.fromisoformat(d).weekday()] for d in DAYS]

items = []  # dicts with stream + key fields
for g in GROUPS:
    qs = list(g["qs"])
    n = len(qs)
    random.shuffle(qs)
    s = random.randint(0, max(0, ND - n - 2)) if n < ND - 2 else 0
    pool = list(range(s, ND))
    chosen = sorted(random.sample(pool, n))
    for (role, text), di in zip(qs, chosen):
        items.append(dict(day=DAYS[di], user_role=ROLES[role], question=text,
                          group_id=g["gid"], category="uncovered", subtype=g["kind"],
                          topic=g["topic"], planted_mistake=g["planted"] is not None))

def pick_day():
    return random.choices(range(ND), weights=day_w)[0]

for role, text, metric in COVERED:
    items.append(dict(day=DAYS[pick_day()], user_role=ROLES[role], question=text, group_id=None,
                      category="covered", subtype="catalog_metric", topic=metric, planted_mistake=False))
for role, text, sub, reason in OTHER:
    items.append(dict(day=DAYS[pick_day()], user_role=ROLES[role], question=text, group_id=None,
                      category="other", subtype=sub, topic=reason, planted_mistake=False))
for role, text, sub in UNCOVERED:
    items.append(dict(day=DAYS[pick_day()], user_role=ROLES[role], question=text, group_id=None,
                      category="uncovered", subtype=sub, topic=None, planted_mistake=False))

# order: by day, shuffled within day
random.shuffle(items)
items.sort(key=lambda x: x["day"])
for i, it in enumerate(items, 1):
    it["id"] = f"Q{i:04d}"

# checks
texts = [it["question"] for it in items]
assert len(set(texts)) == len(texts), [t for t, c in Counter(texts).items() if c > 1]
bad = [t for t in texts if re.search(r"—|–", t) or re.search(r"\b[RM]\d{1,2}\b", t)]
assert not bad, bad
for g in GROUPS:
    roles = [r for r, _ in g["qs"]]
    assert len(set(roles)) == len(roles), (g["gid"], [r for r, c in Counter(roles).items() if c > 1])
    assert 3 <= len(roles) <= 15, g["gid"]
    gdays = [it["day"] for it in items if it["group_id"] == g["gid"]]
    assert len(set(gdays)) == len(gdays), g["gid"]

os.makedirs("out", exist_ok=True)
stream = [dict(id=it["id"], day=it["day"], user_role=it["user_role"], question=it["question"]) for it in items]
with open("out/stream.json", "w") as f:
    json.dump(stream, f, indent=1, ensure_ascii=False)

cat = Counter(it["category"] for it in items)
sub = Counter((it["category"], it["subtype"]) for it in items)
groups_key = []
for g in GROUPS:
    ids = [it["id"] for it in items if it["group_id"] == g["gid"]]
    gk = dict(group_id=g["gid"], topic=g["topic"], kind=g["kind"], size=len(ids),
              first_day=min(it["day"] for it in items if it["group_id"] == g["gid"]),
              last_day=max(it["day"] for it in items if it["group_id"] == g["gid"]),
              question_ids=ids, planted=g["planted"] is not None)
    if g["planted"]:
        gk.update(mistake=g["planted"]["mistake"], conflicting_rule=g["planted"]["rule"],
                  rule_text=g["planted"]["rule_text"])
    groups_key.append(gk)

key = dict(
    description="Answer key for out/stream.json. Categories: covered = answerable by a catalog metric with an allowed grain and dimension; "
                "uncovered = the data answers it but the catalog does not (subtypes: uncovered_topic from the uncovered topics list, "
                "not_defined = a grain or dimension the catalog marks not defined, ad_hoc = other analyses with no catalog metric); "
                "other = refused or out of scope (subtypes: forbidden by a rule, not_held per section 8 or external, out_of_period per R4, "
                "write_request per R20, non_data). group_id is set only for the planted repeated groups; singletons have null. "
                "In planted groups every member carries the shared mistake.",
    counts=dict(questions=len(items), groups=len(GROUPS),
                planted_groups=sum(1 for g in GROUPS if g["planted"]),
                grouped_questions=sum(1 for it in items if it["group_id"]),
                planted_group_questions=sum(1 for it in items if it["planted_mistake"]),
                by_category=dict(cat),
                covered_share=round(cat["covered"] / len(items), 3),
                by_subtype={f"{a}/{b}": c for (a, b), c in sorted(sub.items())},
                per_day={d: sum(1 for it in items if it["day"] == d) for d in DAYS}),
    groups=groups_key,
    questions=[dict(id=it["id"], group_id=it["group_id"], category=it["category"], subtype=it["subtype"],
                    note=it["topic"], planted_mistake=it["planted_mistake"]) for it in items],
)
with open("out/stream_key.json", "w") as f:
    json.dump(key, f, indent=1, ensure_ascii=False)
print(json.dumps(key["counts"], indent=1))
print("sizes", sorted(g["size"] for g in groups_key))
