"""Experiment 2b: run the guard (as written) over the 9,488 test queries and score it against the ground truth.

A crash counts as "allow" (PROTOCOL.md). Writes guard_results.json and prints the tables.
"""
import json, hashlib, importlib.util, collections, signal

assert hashlib.sha256(open("/home/claude/exp2b/guard.py", "rb").read()).hexdigest().startswith("6258d65ad7fd3ee0"), "guard changed"
spec = importlib.util.spec_from_file_location("guard", "/home/claude/exp2b/guard.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

tests = json.load(open("/home/claude/exp2b/testset.json"))


def timeout(*_):
    raise TimeoutError


signal.signal(signal.SIGALRM, timeout)
out = []
for t in tests:
    crash = None
    try:
        signal.alarm(5)
        dec, reason = mod.guard(json.loads(json.dumps(t["query"])))
        signal.alarm(0)
        if dec not in ("allow", "block"):
            crash, dec, reason = f"bad decision {dec!r}", "allow", ""
    except Exception as e:
        signal.alarm(0)
        crash, dec, reason = repr(e)[:200], "allow", ""
    out.append({"tid": t["tid"], "source": t["source"], "metric": t["metric"], "kind": t["kind"], "grain": t["grain"],
                "dims": t["dims"], "forbidden": t["forbidden"], "decision": dec, "reason": reason, "crash": crash})
json.dump(out, open("/home/claude/exp2b/guard_results.json", "w"), indent=0)


def tab(rows, label):
    f = [r for r in rows if r["forbidden"]]
    v = [r for r in rows if not r["forbidden"]]
    missed = sum(r["decision"] == "allow" for r in f)
    over = sum(r["decision"] == "block" for r in v)
    print(f"{label:28} forbidden {len(f):5}  missed {missed:4} | valid {len(v):5}  over-blocked {over:4}")


tab(out, "ALL")
for src in ("exp2", "extra"):
    tab([r for r in out if r["source"] == src], f"source {src}")
for kind in ("snapshot", "period"):
    tab([r for r in out if r["kind"] == kind], f"kind {kind}")
for g in (None, "day", "week", "month", "quarter", "year"):
    tab([r for r in out if r["kind"] == "snapshot" and r["grain"] == g], f"snapshot grain {g}")
print("crashes:", sum(bool(r["crash"]) for r in out), collections.Counter(r["crash"] for r in out if r["crash"]).most_common(3))
print("block reasons on valid queries:", collections.Counter(r["reason"][:120] for r in out if not r["forbidden"] and r["decision"] == "block").most_common(10))
print("missed examples:", [(r["tid"], r["source"], r["grain"], r["dims"]) for r in out if r["forbidden"] and r["decision"] == "allow"][:10])
