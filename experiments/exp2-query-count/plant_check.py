"""Comparator sensitivity check (run during Experiment 2): plant a 1% error in the first non-zero Cube value of
each rule-valid match, rerun the reference SQL as agent_ro, and count how often compare() flags it."""
import json, psycopg2
ns = {}; exec(open("/home/claude/exp2/compare.py").read().split("conn = psycopg2")[0], ns)
c = json.load(open("/home/claude/exp2/compare.json")); cube = {x["sid"]: x for x in json.load(open("/home/claude/exp2/cube_results.json"))}
conn = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender"); conn.autocommit = True
caught = tried = 0
for o in c:
    if o["outcome"] != "match" or not o["rule_valid"]:
        continue
    rows = [list(r) for r in cube[o["sid"]]["rows"]]
    i = next((k for k, r in enumerate(rows) if r[-1] is not None and float(r[-1]) != 0), None)
    if i is None:
        continue
    rows[i][-1] = float(rows[i][-1]) * 1.01
    with conn.cursor() as cur:
        cur.execute(o["ref_answer"]["sql"]); rr = [list(r) for r in cur.fetchall()]
    tried += 1; caught += bool(ns["compare"](rows, rr)[0])
print("planted 1% error caught in", caught, "of", tried)
