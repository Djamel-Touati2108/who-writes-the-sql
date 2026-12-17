"""Apply the v1 -> v2 change list (inputs/history.json) to the Cube model files.

Reads build/v1_cubes/*.yml, applies every model edit in date order, writes cube/model/cubes/*.yml.
Literal edits are find/replace inside one member. Structural edits (rename, add, restructure, remove)
are handled by functions in structural.py. Every edit is logged to build/apply_log.json.
"""
import json, os, sys, copy
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.dirname(HERE)
SRC = os.path.join(HERE, "v1_cubes")
OUT = os.path.join(V2, "cube", "model", "cubes")
sys.path.insert(0, HERE)
import structural  # noqa: E402


class LitDumper(yaml.SafeDumper):
    pass


def _str(dumper, data):
    if "\n" in data:
        return dumper.represent_scalar("tag:yaml.org,2002:str", data, style="|")
    return dumper.represent_scalar("tag:yaml.org,2002:str", data)


LitDumper.add_representer(str, _str)

RENAMES = {}  # (path, kind, old) -> new


def load():
    cubes = {}
    for f in sorted(os.listdir(SRC)):
        if f.endswith(".yml"):
            with open(os.path.join(SRC, f)) as fh:
                cubes[f] = yaml.safe_load(fh)["cubes"][0]
    return cubes


def find_member(cube, path, kind, name):
    name = RENAMES.get((path, kind, name), name)
    lst = cube.get(kind + "s") or []
    for m in lst:
        if m["name"] == name:
            return m
    raise KeyError(f"{path}: {kind} {name} not found")


def get_set(cube, path, member):
    """Return (getter, setter) for the string addressed by member."""
    if member in ("cube.sql", "cube.description"):
        key = member.split(".")[1]
        return (lambda: cube[key]), (lambda v: cube.__setitem__(key, v))
    kind, rest = member.split(":", 1)
    name, field = rest.split(".", 1)
    m = find_member(cube, path, kind, name)
    if field == "filters":
        def g():
            return "\n".join(f["sql"] for f in m.get("filters", []))

        def s(v):
            m["filters"] = [{"sql": line} for line in v.split("\n") if line.strip()]
        return g, s
    return (lambda: m[field]), (lambda v: m.__setitem__(field, v))


def main():
    h = json.load(open(os.path.join(V2, "inputs", "history.json")))
    items = sorted(h["metric_edits"] + h["rule_changes"], key=lambda i: i["date"])  # stable: E9 before E10
    cubes = load()
    log = []
    for it in items:
        for e in it["edits"]:
            if e["artifact"] != "model":
                continue
            cube = cubes[e["path"]]
            rec = {"id": it["id"], "path": e["path"], "member": e["member"]}
            if "action" in e:
                rec["action"] = e["action"]
                try:
                    note = structural.apply(it, e, cube, cubes, RENAMES)
                    rec["status"] = "applied"
                    rec["note"] = note
                except Exception as ex:  # noqa: BLE001
                    rec["status"] = "FAILED"
                    rec["note"] = repr(ex)
                log.append(rec)
                continue
            try:
                g, s = get_set(cube, e["path"], e["member"])
                text = g()
            except KeyError as ex:
                rec.update(status="MEMBER_MISSING", note=str(ex))
                log.append(rec)
                continue
            n = text.count(e["find"])
            if n == 0:
                fb = structural.intent(it, e, cube, text)
                if fb is not None:
                    s(fb[0])
                    rec.update(status="intent", note=fb[1])
                else:
                    rec.update(status="NOT_FOUND")
                log.append(rec)
                continue
            if not e.get("all") and n != 1:
                rec.update(status="AMBIGUOUS", note=f"{n} occurrences")
                log.append(rec)
                continue
            s(text.replace(e["find"], e["replace"]) if e.get("all") else text.replace(e["find"], e["replace"], 1))
            rec.update(status="literal", count=n)
            log.append(rec)
    structural.finish(cubes, log)
    os.makedirs(OUT, exist_ok=True)
    for f, c in cubes.items():
        with open(os.path.join(OUT, f), "w") as fh:
            yaml.dump({"cubes": [c]}, fh, Dumper=LitDumper, sort_keys=False, width=10000, allow_unicode=True)
    json.dump(log, open(os.path.join(HERE, "apply_log.json"), "w"), indent=1)
    from collections import Counter
    print(Counter(r["status"] for r in log))
    for r in log:
        if r["status"] not in ("literal", "applied"):
            print(r)


if __name__ == "__main__":
    main()
