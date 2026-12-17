import json
import os
import sys
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from catalog_data import ENTRIES  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "out")
FAMILIES = OrderedDict([
    ("join", "Join errors"),
    ("filter", "Filter errors"),
    ("period", "Period errors"),
    ("currency", "Currency errors"),
    ("attribution", "Attribution errors"),
])

CONVENTIONS = OrderedDict([
    ("source", "inputs/business_manual.md (Harbourline Bank analyst manual, rules R1 to R25, metrics M01 to M60) and inputs/schema.sql"),
    ("rules_broken", "Numbered rules of the manual. Where the broken requirement is written inside a metric definition or a table description rather than a numbered rule, rules_broken cites R25 (each metric has a population) and definition_refs names the metric or table."),
    ("plant", "pattern: the rewrite to apply; correct: a fragment of the correct query; planted: the same fragment after the rewrite. Fragments are PostgreSQL and use the aliases s (loan_balance_snapshots), b (deposit_balance_snapshots), l (loans), lb (loan_borrowers), ah (account_holders), c (customers), h (a history table), obh (officer_branch_history), p and q (loan_payments), i (one installment), a (loan_applications or interest_accruals), f (fees), t (deposit_transactions), mc (marketing_consents), cc (campaign_contacts), sc (support_calls), m (loan_modifications), r (fx_rates). Placeholders such as :start and :end are period bounds."),
    ("answer.direction", "How the reported value moves compared with the correct value."),
    ("detect.rollup", "Would rolling the answer's rows up to the overall total (for a ratio, the ratio of the rolled-up parts) and comparing it with an independently verified total reveal the error? yes: the error changes the overall total. no: the overall total is unchanged; only the split across rows, the grain or the wording is wrong. sometimes: it depends on the data in scope, as stated in why."),
])


def build():
    entries = []
    for n, e in enumerate(ENTRIES, start=1):
        assert e["family"] in FAMILIES, e["family"]
        entries.append(OrderedDict([
            ("id", "E-%02d" % n),
            ("family", e["family"]),
            ("name", e["name"]),
            ("rules_broken", e["rules_broken"]),
            ("definition_refs", e["definition_refs"]),
            ("description", e["description"]),
            ("plant", e["plant"]),
            ("answer", OrderedDict([
                ("metrics", e["answer"]["metrics"]),
                ("direction", e["answer"]["direction"]),
                ("text", e["answer"]["text"]),
            ])),
            ("detect", OrderedDict([
                ("rollup", e["detect"]["rollup"]),
                ("why", e["detect"]["why"]),
            ])),
        ]))
    counts = Counter(e["family"] for e in entries)
    rollups = Counter(e["detect"]["rollup"] for e in entries)
    doc = OrderedDict([
        ("title", "Harbourline Bank: catalog of planted analyst errors"),
        ("conventions", CONVENTIONS),
        ("counts_by_family", OrderedDict((f, counts[f]) for f in FAMILIES)),
        ("counts_by_rollup", OrderedDict((k, rollups[k]) for k in ("yes", "sometimes", "no"))),
        ("total", len(entries)),
        ("errors", entries),
    ])
    return doc


def md(doc):
    L = []
    L.append("# " + doc["title"])
    L.append("")
    L.append("A catalog of realistic analyst mistakes to plant in SQL queries and in answers, to test whether checks and auditors catch them. Every entry is grounded in the analyst manual (inputs/business_manual.md) and the schema (inputs/schema.sql). The same content is in error_catalog.json.")
    L.append("")
    L.append("## Conventions")
    L.append("")
    for k, v in doc["conventions"].items():
        L.append("- **%s**: %s" % (k, v))
    L.append("")
    L.append("## Counts")
    L.append("")
    L.append("| Family | Errors | Ids |")
    L.append("| --- | --- | --- |")
    for f, title in FAMILIES.items():
        ids = [e["id"] for e in doc["errors"] if e["family"] == f]
        L.append("| %s | %d | %s to %s |" % (title, len(ids), ids[0], ids[-1]))
    L.append("| Total | %d | |" % doc["total"])
    L.append("")
    L.append("Roll-up detectability: %s." % ", ".join("%s %d" % (k, v) for k, v in doc["counts_by_rollup"].items()))
    L.append("")
    L.append("## Index")
    L.append("")
    L.append("| Id | Family | Error | Rules | Direction | Roll-up reveals |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for e in doc["errors"]:
        L.append("| %s | %s | %s | %s | %s | %s |" % (
            e["id"], e["family"], e["name"], ", ".join(e["rules_broken"]),
            e["answer"]["direction"], e["detect"]["rollup"]))
    L.append("")
    for f, title in FAMILIES.items():
        L.append("## " + title)
        L.append("")
        for e in [x for x in doc["errors"] if x["family"] == f]:
            L.append("### %s %s" % (e["id"], e["name"]))
            L.append("")
            refs = ", ".join(e["rules_broken"])
            if e["definition_refs"]:
                refs += " (see also: %s)" % "; ".join(e["definition_refs"])
            L.append("- **Rule broken:** " + refs)
            L.append("- **Description:** " + e["description"])
            L.append("- **How to plant it:** " + e["plant"]["pattern"])
            L.append("")
            L.append("  Correct:")
            L.append("")
            L.append("  ```sql")
            L.append("  " + e["plant"]["correct"])
            L.append("  ```")
            L.append("")
            L.append("  Planted:")
            L.append("")
            L.append("  ```sql")
            L.append("  " + e["plant"]["planted"])
            L.append("  ```")
            L.append("")
            L.append("- **How it shows in an answer:** metrics %s; direction: %s. %s" % (
                ", ".join(e["answer"]["metrics"]), e["answer"]["direction"], e["answer"]["text"]))
            L.append("- **Detectability (roll-up to a verified total):** %s. %s" % (
                e["detect"]["rollup"], e["detect"]["why"]))
            L.append("")
    return "\n".join(L)


def main():
    doc = build()
    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(doc, indent=2, ensure_ascii=False)
    mdt = md(doc)
    for text in (js, mdt):
        for bad in ("—", "–"):
            assert bad not in text, "dash found"
    with open(os.path.join(OUT, "error_catalog.json"), "w") as fh:
        fh.write(js + "\n")
    with open(os.path.join(OUT, "error_catalog.md"), "w") as fh:
        fh.write(mdt + "\n")
    print(json.dumps(doc["counts_by_family"]), doc["total"], json.dumps(doc["counts_by_rollup"]))


if __name__ == "__main__":
    main()
