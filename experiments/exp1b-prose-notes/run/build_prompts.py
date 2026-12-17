"""Experiment 1b: build the 20 session prompts (rungs 2 and 3 x 2 halves x 5 runs) from the frozen exam.

Usage: python3 build_prompts.py   -> writes run/prompts/<rung>_<half>_<run>.txt and run/prompts/index.json
"""
import json, random, pathlib, hashlib

X = pathlib.Path("/home/claude/exp1")   # world and frozen exam (question text only is used)
E = pathlib.Path("/home/claude/exp1b")
OUT = E / "run" / "prompts"
OUT.mkdir(parents=True, exist_ok=True)
exam = json.loads((X / "exam/frozen/exam_frozen.json").read_text())["items"]
schema = (X / "world/schema.sql").read_text()
notes_dir = E / "notes"
notes = "\n\n".join(f"----- {p.relative_to(E)} -----\n{p.read_text()}"
                    for p in sorted(notes_dir.glob("*.md")))
catalog = (E / "run/cube_catalog.md").read_text()

COMMON_TOP = ("You have read this text with one tool call. Work only from this text. Use exactly one more "
              "tool call: the Write call described at the end. No other reads, searches or commands. "
              "(This is checked: a session with any other tool use is discarded.)\n\n"
              "You answer business questions about the Postgres database of Northbank Lending, a lender. "
              "Today is 2026-12-13; the data runs to 2026-09-30.\n")

RULES = {
    "r1": ("Answer each question with one Postgres SELECT statement, or refuse if the database cannot "
           "answer it.\n"),
    "r2": ("Answer each question with one Postgres SELECT statement, or refuse if the database cannot "
           "answer it. Read the notes first: they hold the business rules.\n"),
    "r3": ("You cannot write SQL. Answer each question with one query to the Cube semantic layer, using "
           "only the members in the catalog, or refuse if no member can answer it. Read the notes first: "
           "they hold the business rules.\n\n"
           "A Cube query is a JSON object with any of these keys: \"measures\" (list of member names), "
           "\"dimensions\" (list), \"timeDimensions\" (list of {\"dimension\": name, \"dateRange\": "
           "[\"YYYY-MM-DD\", \"YYYY-MM-DD\"], \"granularity\": \"day\"|\"month\"|\"quarter\"|\"year\"} "
           "with granularity optional), \"filters\" (list of {\"member\": name, \"operator\": \"equals\"|"
           "\"notEquals\"|\"gt\"|\"gte\"|\"lt\"|\"lte\"|\"inDateRange\"|\"set\"|\"notSet\", \"values\": "
           "[strings]}), \"order\" (object), \"limit\" (number). A dateRange includes both end dates.\n"),
}
FORMAT = {
    "sql": ("Reply with one JSON array and nothing else. One object per question, in this form:\n"
            "{\"id\": \"<question id>\", \"answer_type\": \"sql\", \"sql\": \"<one SELECT statement>\"}\n"
            "or {\"id\": \"<question id>\", \"answer_type\": \"refuse\", \"reason\": \"<one sentence>\"}\n"
            "For a question asked \"by\" something, return one row per group. Money in the answer must be "
            "in the unit the question asks for.\n"),
    "cube": ("Reply with one JSON array and nothing else. One object per question, in this form:\n"
             "{\"id\": \"<question id>\", \"answer_type\": \"metric_query\", \"query\": <Cube query>}\n"
             "or {\"id\": \"<question id>\", \"answer_type\": \"refuse\", \"reason\": \"<one sentence>\"}\n"
             "For a question asked \"by\" something, include that dimension so there is one row per group.\n"),
}


def context(rung):
    if rung == "r1":
        return f"## Database schema\n\n{schema}"
    if rung == "r2":
        return f"## Database schema\n\n{schema}\n## Notes\n\n{notes}"
    return f"## Notes\n\n{notes}\n## Cube catalog\n\n{catalog}"


ids = [it["id"] for it in exam]
half = {"A": ids[0::2], "B": ids[1::2]}       # alternate, so each half mixes categories
byid = {it["id"]: it for it in exam}
index = []
for rung in ("r2", "r3"):
    for h in ("A", "B"):
        for run in range(1, 6):
            rng = random.Random(f"{rung}-{h}-{run}")
            qs = half[h][:]
            rng.shuffle(qs)
            qtext = "\n".join(f"{q}: {byid[q]['question']}" for q in qs)
            fmt = FORMAT["cube" if rung == "r3" else "sql"]
            name = f"{rung}_{h}_{run}"
            outpath = E / "run" / "answers" / f"{name}.json"
            prompt = (f"{COMMON_TOP}\n{RULES[rung]}\n{context(rung)}\n## Questions\n\n{qtext}\n\n"
                      f"## Answer format\n\n{fmt}\nWrite the JSON array, and nothing else, to the file "
                      f"{outpath} with the Write tool. Then reply with the single word: done\n")
            (OUT / f"{name}.txt").write_text(prompt)
            index.append({"session": name, "rung": rung, "half": h, "run": run, "order": qs,
                          "context_chars": len(context(rung)),
                          "sha256": hashlib.sha256(prompt.encode()).hexdigest()[:16]})
(OUT / "index.json").write_text(json.dumps(index, indent=1))
print(len(index), "prompts;", {r: next(i["context_chars"] for i in index if i["rung"] == r)
                               for r in ("r2", "r3")})

# question list without gold, for analysis after sealing
(E / "run" / "questions.json").write_text(json.dumps(
    [{k: it[k] for k in ("id", "question", "category", "held_back")} for it in exam], indent=1))
