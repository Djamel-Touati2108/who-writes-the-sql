"""Run the gold SQL, pick the held-back set, write frozen/exam_frozen.json and its SHA-256."""
import json, hashlib, random, decimal, datetime as dt, pathlib
import psycopg2
from exam import EXAM

OUT = pathlib.Path(__file__).parent / "frozen"
OUT.mkdir(exist_ok=True)


def cell(v):
    if isinstance(v, decimal.Decimal):
        return float(v)
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()
    return v


con = psycopg2.connect(host="127.0.0.1", port=5433, user="postgres", dbname="lender")
cur = con.cursor()
rng = random.Random(20261213)
by_cat = {}
for qid, cat, _, _ in EXAM:
    by_cat.setdefault(cat, []).append(qid)
held = set(rng.sample(by_cat["covered"], 6) + rng.sample(by_cat["uncovered"], 3)
           + rng.sample(by_cat["unanswerable"], 1))
items = []
for qid, cat, text, sql in EXAM:
    if sql is None:
        gold = {"type": "refuse"}
    else:
        cur.execute(sql)
        rows = [[cell(v) for v in r] for r in cur.fetchall()]
        assert rows and all(v is not None for r in rows for v in r), (qid, rows)
        gold = {"type": "rows", "rows": rows}
    items.append({"id": qid, "category": cat, "question": text, "gold_sql": sql,
                  "gold": gold, "held_back": qid in held})
blob = json.dumps({"frozen_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   "items": items}, indent=1)
(OUT / "exam_frozen.json").write_text(blob)
h = hashlib.sha256(blob.encode()).hexdigest()
(OUT / "exam_frozen.sha256").write_text(h + "  exam_frozen.json\n")
print("sha256", h)
for it in items:
    g = it["gold"]
    print(it["id"], "HB" if it["held_back"] else "  ", g["rows"][:4] if g["type"] == "rows" else "REFUSE")
