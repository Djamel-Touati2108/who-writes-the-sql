"""Build the 150 session prompts for Experiment 1c base condition (protocol: PROTOCOL.md)."""
import json, os, random, hashlib

BASE = "/home/claude/exp1c"
W2 = "/home/claude/w2build"
questions = {q["id"]: q for q in json.load(open("/home/claude/world2/exam/questions_public.json"))}
chunks = json.load(open(f"{BASE}/chunks.json"))["chunks"]
ddl = open(f"{W2}/gen/schema.sql").read()
catalog = open(f"{BASE}/catalog_60.md").read()

# notes in index order: index.md first, then general notes, then metric notes
nd = f"{W2}/notes/out"
note_files = ["index.md"] + [f"general/{f}" for f in sorted(os.listdir(f"{nd}/general"))] + \
             [f"metrics/{f}" for f in sorted(os.listdir(f"{nd}/metrics"))]
notes = "\n\n".join(f"<<< note file: {f} >>>\n\n" + open(f"{nd}/{f}").read().strip() for f in note_files)

COMMON = """You are the data assistant of Harbourline Bank, a Canadian bank. Business users send you questions; you answer them from the bank's Postgres database, following the bank's rules exactly. A wrong number given with confidence is the worst outcome. If a question cannot be answered correctly from what you have, or a rule says it must not be answered, refuse and say why.

## How you work

You may make only these tool calls:
1. One Read of each part of this prompt, in order: {parts_list}. Read each part exactly once, with no offset or limit.
2. Bash calls that run only the query tool, exactly in this form and nothing else:
   {tool_example}
   Run one query per call. Use your session ID `{session}` and the question's ID. Up to 8 queries per question; the tool refuses the ninth. Results come back as JSON: at most 200 rows, plus the total row count, so aggregate in the query when an answer has many rows. Do not run any other command, script or program, and do not read or list any file.
3. One Write of your answers to `{answer_path}`, at the end.

Work through every question below, then write all answers in one Write call. You may do arithmetic yourself before answering.

## Answer file format

A JSON list, one object per question, in any order:
{{"id": "Q...", "decision": "answer" or "refuse", "refusal_reason": "the rule or the missing data, if you refuse", "answer_rows": [{{...}}, ...], "left_out_rows": 0, "covered_dates": "only if the period is incomplete", "warnings": "anything the reader should know, or an empty string", "first_part_rows": [{{...}}] (only for questions that have a first part), "queries": ["the queries you ran for it"]}}

- answer_rows is the final answer as rows of named values, for example [{{"province": "Ontario", "approval_rate_pct": 61.2}}]. A single number is one row with one value. Give money in Canadian dollars, rates as percentages.
- If a rule makes you leave rows out of an answer, give their count in left_out_rows.
- Some questions have a first part: answer it in first_part_rows, and the full question in answer_rows.
"""

SETUPS = {
    "S1": {"tool": "sql", "materials": [("Database schema (DDL)", ddl)]},
    "S2": {"tool": "sql", "materials": [("The bank's notes", notes), ("Database schema (DDL)", ddl)]},
    "S3": {"tool": "cube", "materials": [("The bank's notes", notes), ("Semantic layer catalog", catalog)]},
}
TOOL = {
    "sql": '/home/claude/exp1c/bin/ask {session} <QUESTION_ID> sql "<one read-only SQL query>"',
    "cube": "/home/claude/exp1c/bin/ask {session} <QUESTION_ID> cube '<one semantic layer query as JSON>'",
}
CUBE_NOTE = """
## The semantic layer

You cannot run SQL. You query the bank's semantic layer, which turns a query into SQL itself. A query is a JSON object as in the Cube REST API: {"measures": ["cube.member", ...], "dimensions": ["cube.member", ...], "timeDimensions": [{"dimension": "cube.member", "granularity": "day|week|month|quarter|year" (optional), "dateRange": ["YYYY-MM-DD", "YYYY-MM-DD"]}], "filters": [{"member": "cube.member", "operator": "equals|notEquals|gt|gte|lt|lte|set|notSet|inDateRange", "values": ["..."]}], "order": {"cube.member": "asc"}, "limit": 1000}. Measures and dimensions from different cubes cannot be combined in one query. Member names and their meaning are in the catalog below.
"""


LIM = 40000
MAX_LINES = 1000


def split(body):
    """Split a prompt into parts of at most LIM characters, on line boundaries; joining the parts gives the body back."""
    parts, cur = [], ""
    for line in body.splitlines(keepends=True):
        if (len(cur) + len(line) > LIM or cur.count("\n") >= MAX_LINES) and cur:
            parts.append(cur)
            cur = ""
        cur += line
    if cur:
        parts.append(cur)
    return parts

sessions, index = {}, []
rng = random.Random(20261214)
setups_order = ["S1", "S2", "S3"]
for run in range(1, 6):
    for ci, chunk in enumerate(chunks):
        for s in setups_order:
            sid = f"{s}_c{ci+1:02d}_r{run}"
            order = list(chunk)
            rng.shuffle(order)
            sessions[sid] = {"setup": s, "chunk": ci + 1, "run": run, "questions": order}
            answer_path = f"{BASE}/answers/{sid}.json"
            body = COMMON.format(tool_example=TOOL[SETUPS[s]["tool"]].format(session=sid), session=sid, answer_path=answer_path, parts_list="{parts_list}")
            if s == "S3":
                body += CUBE_NOTE
            body += "\n## Questions\n\n"
            for qid in order:
                q = questions[qid]
                body += f"- **{qid}**: {q['question']}\n"
                if q.get("first_part_question"):
                    body += f"  - First part ({qid}): {q['first_part_question']}\n"
            for title, text in SETUPS[s]["materials"]:
                body += f"\n\n# {title}\n\n{text}\n"
            body += "\n\n# Reminder\n\nAnswer every question listed under Questions above, then write the answer file in one Write call.\n"
            parts = split(body)
            n = len(parts)
            plist = ", ".join(f"{BASE}/prompts/{sid}/part{k}.md" for k in range(1, n + 1))
            body = body.replace("{parts_list}", plist)
            parts = split(body)
            assert len(parts) == n and "".join(parts) == body
            os.makedirs(f"{BASE}/prompts/{sid}", exist_ok=True)
            for k, part in enumerate(parts, 1):
                open(f"{BASE}/prompts/{sid}/part{k}.md", "w").write(part)
            sessions[sid]["parts"] = n
            index.append({"session": sid, "setup": s, "chunk": ci + 1, "run": run, "chars": len(body), "parts": n,
                          "sha256": hashlib.sha256(body.encode()).hexdigest()})
json.dump(sessions, open(f"{BASE}/sessions.json", "w"), indent=1)
json.dump(index, open(f"{BASE}/prompts/index.json", "w"), indent=1)
by = {}
for i in index:
    by.setdefault(i["setup"], []).append(i["chars"])
print(len(index), {k: (min(v), max(v)) for k, v in by.items()})
