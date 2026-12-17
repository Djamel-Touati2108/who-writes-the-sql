"""Thin level: build the notes and the Cube descriptions from one shared source text.

Rule: each metric carries exactly one sentence, built from its row in the analyst manual's metric tables
(business_manual_v1.md, section 7): "<id> <name>. Definition: <definition column>. Counted by: <counted-by column>."
Everything else is dropped.

- Notes: one file per metric, metrics/Mxx.md, with front matter (id, title = the manual's name, type) and that
  sentence. index.md and every general note are dropped.
- Model: the description of each metric's measure is replaced by that same sentence; every other description
  (cube, dimension, component and R15-helper measures) is removed. SQL, names, types, filters, joins and flags
  are left exactly as they are (checked).

Usage: python3 thin.py MANUAL MODEL_DIR OUT_NOTES_DIR OUT_MODEL_DIR
"""
import os
import re
import shutil
import sys

import yaml


def manual_rows(manual):
    rows = {}
    for line in open(manual):
        if not re.match(r"\| M\d\d \|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0] not in rows:  # metric tables have 4 columns; the dimension table has more
            rows[cells[0]] = cells[1:]
    assert len(rows) == 60, len(rows)
    return rows


def sentence(mid, row):
    name, definition, counted = row
    return f"{mid} {name}. Definition: {definition.rstrip('.')}. Counted by: {counted.rstrip('.')}."


def quote(s):
    return "'" + s.replace("'", "''") + "'"


def strip_desc(obj):
    if isinstance(obj, dict):
        return {k: strip_desc(v) for k, v in obj.items() if k != "description"}
    if isinstance(obj, list):
        return [strip_desc(x) for x in obj]
    return obj


def main(manual, model_dir, out_notes, out_model):
    rows = manual_rows(manual)
    for d in (out_notes, out_model):
        if os.path.exists(d):
            shutil.rmtree(d)
    os.makedirs(os.path.join(out_notes, "metrics"))
    os.makedirs(out_model)
    for mid, row in rows.items():
        text = f"---\nid: {mid}\ntitle: {row[0]}\ntype: metric\n---\n\n{sentence(mid, row)}\n"
        open(os.path.join(out_notes, "metrics", f"{mid}.md"), "w").write(text)
    seen = set()
    for f in sorted(os.listdir(model_dir)):
        if not f.endswith(".yml"):
            continue
        src = open(os.path.join(model_dir, f)).read()
        out = []
        for line in src.splitlines(keepends=True):
            m = re.match(r"^(\s*)description: (.*)$", line.rstrip("\n"))
            if not m:
                out.append(line)
                continue
            desc = yaml.safe_load("x: " + m.group(2))["x"]
            mm = re.match(r"(M\d\d) ", desc)
            if mm:  # a metric measure: the shared sentence
                seen.add(mm.group(1))
                out.append(f"{m.group(1)}description: {quote(sentence(mm.group(1), rows[mm.group(1)]))}\n")
            # every other description line is dropped
        new = "".join(out)
        assert strip_desc(yaml.safe_load(src)) == strip_desc(yaml.safe_load(new)), f
        open(os.path.join(out_model, f), "w").write(new)
    assert seen == set(rows), set(rows) - seen


if __name__ == "__main__":
    main(*sys.argv[1:5])
