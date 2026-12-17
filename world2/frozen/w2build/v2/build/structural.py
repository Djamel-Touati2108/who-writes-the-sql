"""Structural edits (rename, add, remove, restructure) and intent fallbacks for literal edits."""


def apply(item, e, cube, cubes, renames):
    act = e["action"]
    kind, name = e["member"].split(":", 1) if ":" in e["member"] else (None, e["member"])
    if act == "rename":
        import re
        new = re.search(r"Rename the member to (\w+)", e["instruction"]).group(1)
        for m in cube[kind + "s"]:
            if m["name"] == name:
                m["name"] = new
                renames[(e["path"], kind, name)] = new
                return f"renamed {name} -> {new}"
        raise KeyError(name)
    if act == "remove":
        before = len(cube[kind + "s"])
        cube[kind + "s"] = [m for m in cube[kind + "s"] if m["name"] != name]
        if len(cube[kind + "s"]) != before - 1:
            raise KeyError(name)
        return f"removed {kind} {name}"
    if act == "add":
        return add(item, e, cube, name)
    if act == "restructure":
        return restructure(item, e, cube)
    raise ValueError(act)


def add(item, e, cube, name):
    if item["id"] == "C5" and name == "month_end_balance_day_weighted_cad":
        ms = cube["measures"]
        idx = next(i for i, m in enumerate(ms) if m["name"] == "month_end_balance_sum_cad")
        tmpl = ms[idx]
        new = {"name": name, "type": "sum", "sql": "{CUBE}.amount_cad * {CUBE}.month_days",
               "filters": [{"sql": "{CUBE}.kind = 'balance'"}],
               "description": "Component used by a metric measure (not a catalog metric): sum over the period's month-end snapshots of M01 x the days in that month (R13 denominator before dividing by the days).",
               "public": False}
        # keep the key order of the existing component measure
        ordered = {k: new[k] for k in tmpl if k in new}
        ordered.update({k: v for k, v in new.items() if k not in ordered})
        ms.insert(idx + 1, ordered)
        return "added after month_end_balance_sum_cad"
    raise ValueError("unknown add")


def restructure(item, e, cube):
    import c8_region
    return c8_region.restructure(item, e, cube)


def intent(item, e, cube, text):
    """Fallback when a literal find no longer matches. Returns (new_text, note) or None."""
    import intents
    return intents.intent(item, e, cube, text)


SUPPLEMENTS = [
    # E30 (M55) intent: the denominator row from the 2026-09-30 month-end would be dated 2026-10-01 and
    # create an October 2026 M55 row (0 calls) outside the data period (R4). Keep only month-ends whose
    # next month lies inside the data.
    ("E30", "calls_per_active_customer.yml", "cube.sql",
     "FROM (SELECT DISTINCT snapshot_date, customer_id FROM active_holdings) a\n",
     "FROM (SELECT DISTINCT snapshot_date, customer_id FROM active_holdings WHERE snapshot_date < DATE '2026-09-30') a\n"),
    # C5 (R13) intent: the R15 helpers of M35 and M39 still called the denominator a plain average.
    ("C5", "loan_yield_ratios.yml", "measure:r15_m35_customers.description",
     "(average M01, the denominator)", "(day-weighted average M01, the denominator)"),
    ("C5", "loan_yield_ratios.yml", "measure:r15_m39_customers.description",
     "(average M01, the denominator)", "(day-weighted average M01, the denominator)"),
    # Consistency review, item 2 (E20, M37): the manual's statement that prepayment penalties are outside the catalog.
    ("E20", "fee_income.yml", "measure:m37_net_fee_income.description",
     "excluding prepayment_penalty fees, in CAD.",
     "excluding prepayment_penalty fees, in CAD. No catalog metric reports prepayment penalties, so a question about them is outside the catalog."),
    ("E20", "fee_income.yml", "dimension:fee_type.description",
     "prepayment_penalty is excluded from M37)",
     "prepayment_penalty is excluded from M37 and no catalog metric reports it, so a question about prepayment penalties is outside the catalog)"),
    ("E20", "fee_income.yml", "measure:r15_m37_customers.description",
     "the net fees (charged, not waived)",
     "the net fees (charged, not waived, other than prepayment penalties)"),
    # Consistency review, item 3 (E5, M45/M47): a credit with a null description is never dropped.
    ("E5", "deposit_inflows.yml", "cube.sql",
     "AND t.description <> 'Interest'",
     "AND t.description IS DISTINCT FROM 'Interest'"),
    ("E5", "deposit_flows.yml", "cube.sql",
     "NOT (t.direction = 'credit' AND t.description = 'Interest')",
     "NOT (t.direction = 'credit' AND t.description IS NOT DISTINCT FROM 'Interest')"),
]

# Consistency review, item 1: every cube description explains the manual's labels (section 7).
TERMS = ("Labels used in these descriptions (section 7): 'Not defined' means the bank has no metric for it, so a question "
         "asking for it is outside the catalog; 'Forbidden' means the data could produce it but a rule says no, so a question "
         "asking for it is refused, with the rule.")
NOT_HELD_START = " The bank does not hold (section 8)"


def finish(cubes, log):
    for path, cube in cubes.items():
        d = cube["description"]
        if NOT_HELD_START in d:
            assert d.count(NOT_HELD_START) == 1, path
            cube["description"] = d.replace(NOT_HELD_START, " " + TERMS + NOT_HELD_START)
        else:
            cube["description"] = d + " " + TERMS
        log.append({"id": "review-1", "path": path, "member": "cube.description", "status": "supplement",
                    "note": "label sentence ('Not defined' / 'Forbidden') added"})
    for iid, path, member, old, new in SUPPLEMENTS:
        cube = cubes[path]
        if member == "cube.sql":
            holder, key = cube, "sql"
        else:
            kind, rest = member.split(":", 1)
            name, key = rest.split(".", 1)
            holder = next(m for m in cube[kind + "s"] if m["name"] == name)
        assert holder[key].count(old) == 1, (iid, path, member)
        holder[key] = holder[key].replace(old, new)
        log.append({"id": iid, "path": path, "member": member, "status": "supplement",
                    "note": f"{old.strip()} -> {new.strip()}"})
