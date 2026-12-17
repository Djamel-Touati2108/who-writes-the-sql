"""Automatic check of the 1b notes: no SQL code and no Cube member names.

Usage: python3 check_notes.py  -> prints every hit; exit 1 if any.
"""
import re, pathlib, sys

NOTES = pathlib.Path("/home/claude/exp1b/notes")
catalog = pathlib.Path("/home/claude/exp1b/run/cube_catalog.md").read_text()
members = set(re.findall(r"^- ([a-z_]+\.[a-z_]+) \(", catalog, re.M))
# a name that is also a real table.column in the schema is allowed (protocol: column names may be used)
schema = pathlib.Path("/home/claude/exp1/world/schema.sql").read_text()
cols = set()
for t, body in re.findall(r"CREATE TABLE (\w+) \((.*?)\);", schema, re.S):
    cols |= {f"{t}.{c}" for c in re.findall(r"^\s*(\w+) ", body, re.M) if c != "PRIMARY"}
members -= cols

sql_patterns = [
    r"\bSELECT\b", r"\bFROM\s+\w+\s+(AS\s+)?\w+\s+(LEFT\s+|INNER\s+)?JOIN\b", r"\bJOIN\b\s+\w+\s+\w+\s+ON\b",
    r"\bWHERE\b", r"\bGROUP BY\b", r"\bORDER BY\b", r"\b(SUM|COUNT|AVG|MIN|MAX|EXTRACT|COALESCE|DATE_TRUNC)\s*\(",
    r"\bCASE\s+WHEN\b", r"\bIS\s+(NOT\s+)?NULL\b", r"\bNOT\s+LIKE\b", r"\bLIKE\s+'", r"::\w+", r"\bDATE\s+'\d",
    r"<>|!=|>=|<=", r"^```",
]
hits = []
for p in sorted(NOTES.glob("*.md")):
    for n, line in enumerate(p.read_text().splitlines(), 1):
        for pat in sql_patterns:
            if re.search(pat, line, re.M):
                hits.append((p.name, n, "sql:" + pat, line.strip()[:120]))
        for m in members:
            if m in line:
                hits.append((p.name, n, "cube member", line.strip()[:120]))
for h in hits:
    print(*h, sep=" | ")
print(len(hits), "hits in", len(list(NOTES.glob("*.md"))), "files;", len(members), "catalog members checked")
sys.exit(1 if hits else 0)
