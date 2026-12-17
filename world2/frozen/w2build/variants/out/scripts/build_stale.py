"""Build the stale-duplicate level with equal density in both setups.

out/stale_v2        notes_v2 plus stale passages
out/stale_v2_model  model_v2 plus the same stale passages in descriptions (SQL and everything else unchanged)

For each rule change C1..C10 one old passage (the version-1 wording of the rule) is placed:
  - once in each affected metric note and once in that metric's measure description,
  - once in the general rule note and once in one cube-level description (the cube of the first affected metric).
The passage text is identical in both setups; only markdown wrapping differs (bullet or bold rule id in the notes).
It sits next to the version-2 passage on the same rule; before it for C1, C3, C5, C7, C9 and after it for the others.
"""
import json
import os
import re
import shutil

import yaml

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INP = os.path.join(OUT, "..", "inputs")

ALL = [f"M{i:02d}" for i in range(1, 61)]
LOAN_BRANCH = [f"M{i:02d}" for i in list(range(1, 19)) + list(range(27, 40))]
OFFICER = [f"M{i:02d}" for i in list(range(1, 19)) + list(range(27, 37)) + [39]]

# change -> (rule, old passage, affected metrics, general note file, anchor regex in that note)
CHANGES = {
    "C1": ("R3", "R3. Test customers are those whose email ends in @test.harbourline.ca.",
           ALL, "test-customers.md", r"^\*\*R3\.\*\*"),
    "C2": ("R2", "R2. Interest accruals, fees, charge-offs and recoveries use the rate on the date they are counted by; "
                 "if there is no rate on that date, use the latest earlier rate.",
           ["M32", "M33", "M34", "M35", "M36", "M37", "M38", "M39"], "money-and-fx.md",
           r"^- Interest accruals, fees, charge-offs and recoveries use the average"),
    "C3": ("R15", "R15. No result may show a row with fewer than 10 distinct customers behind it. "
                  "Rows with 1 to 9 customers are left out, and the answer says how many rows were left out.",
           ALL, "small-groups.md", r"^\*\*R15\.\*\*"),
    "C4": ("R17", "R17. Application metrics (M19 to M26) are never broken down or filtered by age band.",
           ["M15", "M16"], "personal-columns-and-forbidden-breakdowns.md", r"^Application metrics \(M19 to M26\)"),
    "C5": ("R13", "R13. Net charge-off rate and portfolio yield are reported only by calendar month, quarter or year, "
                  "and are not broken down by segment or age band. They are annualized: multiply by 12 and divide by the "
                  "number of month-end snapshots in the period that fall within the data. Their denominator is the "
                  "average outstanding loan balance over those month-end snapshots, counting every one of them, "
                  "including those on which the group has no balance.",
           ["M35", "M39"], "ratios-and-annualization.md", r"^- Annualized on an actual/365"),
    "C6": ("R19", "R19. Campaign metrics count only contacts made while the customer had valid consent on the contact "
                  "date. Contacts without valid consent are consent breaches and count only in M60.",
           ["M58", "M59", "M60"], "consent.md", r"^\*\*R19\.\*\*"),
    "C7": ("R14", "R14. An installment is missed if no posted payment for it is made on or before due_date plus 30 days. "
                  "Installments due after 2026-08-31 are not yet judged and are left out of on-time and "
                  "missed-installment metrics.",
           ["M30", "M31"], "installment-judgement.md", r"^\*\*R14\.\*\*"),
    "C8": ("R8", "R8. A customer's region is the province of their current address (the row whose valid_to is null). "
                 "province_at_onboarding is history.",
           [m for m in ALL if m != "M53"], "region.md", r"^\*\*R8\.\*\*"),
    "C9": ("R10", "R10. A loan's branch is the branch its officer belonged to on the loan's orig_date. "
                  "booking_branch_id is a regulatory field and is not \"branch\".",
           LOAN_BRANCH, "attribution-and-counting.md", r"^- A loan's branch is its booking branch"),
    "C10": ("R16", "R16. Officer names come from the staff directory and are not personal columns under R16.",
            OFFICER, "personal-columns-and-forbidden-breakdowns.md", r"^`officers\.full_name` comes from"),
}
OLD_FIRST = {"C1", "C3", "C5", "C7", "C9"}


def rule_ids(prefix):
    """Rule ids named before the colon of a notes bullet such as '- R8 to R11:' or '- R15, R16:'."""
    ids = set()
    for a, b in re.findall(r"R(\d+)(?: to R(\d+))?", prefix):
        ids.update(range(int(a), int(b) + 1) if b else [int(a)])
    return ids


def notes_metric(lines, rule, passage, old_first):
    """Insert the passage as a bullet next to the 'Rules that apply' bullet on the rule."""
    n = int(rule[1:])
    start = next(i for i, l in enumerate(lines) if l.startswith("## Rules that apply"))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    bullets = [i for i in range(start, end) if lines[i].startswith("- ")]
    hit = next((i for i in bullets if ":" in lines[i] and n in rule_ids(lines[i].split(":", 1)[0])), None)
    text = "- " + passage
    if hit is None:  # no bullet on the rule: add after the last bullet of the section
        lines.insert(bullets[-1] + 1, text)
        return "end of 'Rules that apply' (no bullet on the rule)"
    lines.insert(hit if old_first else hit + 1, text)
    return "before" if old_first else "after"


def notes_general(lines, anchor, passage, old_first):
    hit = next(i for i, l in enumerate(lines) if re.search(anchor, l))
    rid, rest = passage.split(". ", 1)
    if lines[hit].startswith("**R"):
        text = f"**{rid}.** {rest}"
    elif lines[hit].startswith("- "):
        text = "- " + passage
    else:
        text = passage
    if lines[hit].startswith("- "):
        lines.insert(hit if old_first else hit + 1, text)
    else:  # a paragraph: keep the blank-line spacing
        if old_first:
            lines[hit:hit] = [text, ""]
        else:
            lines[hit + 1:hit + 1] = ["", text]
    return "before" if old_first else "after"


def clauses(text):
    out, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif ch in ".;" and depth == 0 and i + 1 < len(text) and text[i + 1] == " ":
            out.append(text[start:i + 1])
            start = i + 2
    out.append(text[start:])
    return out


FALLBACK = {"R10": r"branch", "R8": r"region|classified", "R2": r"CAD|rate", "R15": r"customers",
            "R17": r"age band|[Dd]imensions", "R3": r"test"}


def model_desc(desc, rule, passage, old_first):
    parts = clauses(desc)
    hit = next((i for i, c in enumerate(parts) if re.search(rf"\b{rule}\b", c)), None)
    if hit is None and rule in FALLBACK:  # no clause names the rule: use the clause on its subject
        hit = next((i for i, c in enumerate(parts) if re.search(FALLBACK[rule], c)), None)
    if hit is None:
        parts.append(passage)
        return " ".join(parts), "end of description (no clause on the rule)"
    parts.insert(hit if old_first else hit + 1, passage)
    return " ".join(parts), "before" if old_first else "after"


def quote(s):
    return "'" + s.replace("'", "''") + "'"


def strip_desc(obj):
    if isinstance(obj, dict):
        return {k: strip_desc(v) for k, v in obj.items() if k != "description"}
    if isinstance(obj, list):
        return [strip_desc(x) for x in obj]
    return obj


def main():
    nd, md = os.path.join(OUT, "stale_v2"), os.path.join(OUT, "stale_v2_model")
    for d in (nd, md):
        if os.path.exists(d):
            shutil.rmtree(d)
    shutil.copytree(os.path.join(INP, "notes_v2"), nd)
    os.makedirs(md)
    manifest = []

    # notes
    for c, (rule, passage, metrics, gfile, anchor) in CHANGES.items():
        of = c in OLD_FIRST
        for m in metrics:
            p = os.path.join(nd, "metrics", f"{m}.md")
            lines = open(p).read().split("\n")
            pos = notes_metric(lines, rule, passage, of)
            open(p, "w").write("\n".join(lines))
            manifest.append({"setup": "notes", "change": c, "rule": rule, "place": f"metric {m}",
                             "file": f"metrics/{m}.md", "position": pos})
        p = os.path.join(nd, "general", gfile)
        lines = open(p).read().split("\n")
        pos = notes_general(lines, anchor, passage, of)
        open(p, "w").write("\n".join(lines))
        manifest.append({"setup": "notes", "change": c, "rule": rule, "place": "general rule note",
                         "file": f"general/{gfile}", "position": pos})

    # model: locate each metric's measure and cube
    files = sorted(f for f in os.listdir(os.path.join(INP, "model_v2")) if f.endswith(".yml"))
    docs = {f: yaml.safe_load(open(os.path.join(INP, "model_v2", f))) for f in files}
    where = {}
    for f, doc in docs.items():
        for cube in doc["cubes"]:
            for ms in cube.get("measures") or []:
                mm = re.match(r"(M\d\d) ", ms.get("description", ""))
                if mm:
                    where[mm.group(1)] = (f, cube["name"], ms["name"])
    new = {}  # (file, cube, kind, name) -> description
    for f, doc in docs.items():
        for cube in doc["cubes"]:
            new[(f, cube["name"], "cube", "")] = cube["description"]
            for ms in cube.get("measures") or []:
                new[(f, cube["name"], "measure", ms["name"])] = ms.get("description")
    for c, (rule, passage, metrics, _, _) in CHANGES.items():
        of = c in OLD_FIRST
        for m in metrics:
            f, cube, ms = where[m]
            k = (f, cube, "measure", ms)
            new[k], pos = model_desc(new[k], rule, passage, of)
            manifest.append({"setup": "model", "change": c, "rule": rule, "place": f"metric {m}",
                             "file": f, "item": f"{cube}.{ms}", "position": pos})
        f, cube, _ = where[metrics[0]]
        k = (f, cube, "cube", "")
        new[k], pos = model_desc(new[k], rule, passage, of)
        manifest.append({"setup": "model", "change": c, "rule": rule, "place": "cube description",
                         "file": f, "item": cube, "position": pos})
    for f in files:
        src = open(os.path.join(INP, "model_v2", f)).read()
        out, cube, section, item = [], None, None, None
        for line in src.splitlines(keepends=True):
            mc = re.match(r"^- name: (\S+)", line)
            if mc:
                cube, section = mc.group(1), "cube"
            ms = re.match(r"^  (measures|dimensions|joins|segments):", line)
            if ms:
                section = ms.group(1)
            mi = re.match(r"^  - name: (\S+)", line)
            if mi:
                item = mi.group(1)
            md_ = re.match(r"^(\s*)description: (.*)$", line.rstrip("\n"))
            if md_:
                indent = md_.group(1)
                key = (f, cube, "cube", "") if indent == "  " else (
                    (f, cube, "measure", item) if section == "measures" else None)
                if key and key in new:
                    old = yaml.safe_load("x: " + md_.group(2))["x"]
                    if new[key] != old:
                        line = f"{indent}description: {quote(new[key])}\n"
            out.append(line)
        text = "".join(out)
        assert strip_desc(yaml.safe_load(text)) == strip_desc(docs[f]), f
        open(os.path.join(md, f), "w").write(text)

    # consistency: same count per change and per place in both setups
    json.dump({"passages": {c: {"rule": v[0], "text": v[1], "affected_metrics": v[2], "general_note": v[3]}
                            for c, v in CHANGES.items()},
               "placements": manifest}, open(os.path.join(OUT, "stale_manifest.json"), "w"), indent=1)
    for c in CHANGES:
        n = sum(x["change"] == c and x["setup"] == "notes" for x in manifest)
        k = sum(x["change"] == c and x["setup"] == "model" for x in manifest)
        assert n == k
        print(c, CHANGES[c][0], n, k)
    print("total", sum(x["setup"] == "notes" for x in manifest), sum(x["setup"] == "model" for x in manifest))


if __name__ == "__main__":
    main()
