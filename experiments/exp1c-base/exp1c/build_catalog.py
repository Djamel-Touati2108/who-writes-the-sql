"""Render the semantic layer's catalog for the 60 base metrics (Experiment 1c, setup S3).

Input: meta_full.json (Cube /meta of the version-1 model). Output: catalog_60.md.
Only the 31 base cubes (no ext_*), public members only. Sentences that appear in three or more descriptions are
printed once under "Common text" with an ID [Tn] and replaced by that ID where they occur. No sentence is dropped
or reworded; expanding every [Tn] gives back each description exactly, which the script asserts.
"""
import json, re, collections

meta = json.load(open("meta_full.json"))
cubes = [c for c in meta["cubes"] if not c["name"].startswith("ext_")]
SPLIT = re.compile(r"(?<=[.;])\s+")


def public(x):
    return x.get("public", x.get("isVisible", True))


def descs():
    for c in cubes:
        yield c.get("description") or ""
        for kind in ("measures", "dimensions"):
            for x in c.get(kind, []):
                if public(x):
                    yield x.get("description") or ""


count = collections.Counter()
for d in descs():
    for s in set(p for p in SPLIT.split(d) if p.strip()):
        count[s] += 1
common = [s for s, n in count.items() if n >= 3 and len(s) > 40]
common.sort(key=lambda s: (-count[s], s))
ids = {s: f"[T{i+1}]" for i, s in enumerate(common)}


def compress(d):
    parts = SPLIT.split(d)
    out = [ids.get(p, p) for p in parts]
    text = " ".join(out)
    # check: expanding gives back the original sentences
    back = " ".join(common[int(t[2:-1]) - 1] if re.fullmatch(r"\[T\d+\]", t) else t for t in out)
    assert back == " ".join(parts)
    return text


lines = ["# Semantic layer catalog: Harbourline Bank, 60 base metrics", "",
         "Query this catalog with the semantic layer query tool. Members are named `cube.member`.",
         "Descriptions refer to the shared sentences below by ID, for example [T1].", "", "## Common text", ""]
for s in common:
    lines.append(f"{ids[s]} {s}")
lines.append("")
for c in cubes:
    lines.append(f"## Cube `{c['name']}`")
    lines.append("")
    if c.get("description"):
        lines.append(compress(c["description"]))
        lines.append("")
    for kind in ("measures", "dimensions"):
        mem = [x for x in c.get(kind, []) if public(x)]
        if not mem:
            continue
        lines.append(f"### {kind.title()}")
        lines.append("")
        for x in mem:
            d = x.get("description") or ""
            lines.append(f"- `{x['name']}` ({x.get('type', '')})" + (f": {compress(d)}" if d else ""))
        lines.append("")
open("catalog_60.md", "w").write("\n".join(lines) + "\n")
print(len(common), "common sentences;", sum(len(l) + 1 for l in lines), "characters")
