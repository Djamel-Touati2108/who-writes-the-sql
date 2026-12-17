"""Experiment 2: draw 200 compiled shapes (seed 20261213), render requests, build 4 reference prompts."""
import json, random, pathlib, hashlib

E = pathlib.Path("/home/claude/exp2")
shapes = [s for s in json.load(open(E / "shapes.json")) if s["compiles"]]
rng = random.Random(20261213)
sample = rng.sample(shapes, 200)
for i, s in enumerate(sample, 1):
    s["sid"] = f"S{i:03d}"

METRIC_TEXT = {
    "balance_snapshots.outstanding_balance": "outstanding balance (dollars)",
    "balance_snapshots.active_loans": "number of active loans",
    "balance_snapshots.active_customers": "number of active customers",
    "balance_snapshots.delinquency_rate_90d": "90-day delinquency rate (percentage)",
    "balance_snapshots.delinquent_balance_90d": "90-day delinquent balance (dollars)",
    "loans.new_loan_count": "number of new loans",
    "loans.new_loan_volume": "new loan volume (dollars)",
    "loans.weighted_average_rate": "weighted average rate (percentage)",
    "loans.charge_offs": "charge-offs (dollars)",
    "payments.collections": "collections (dollars)",
}
DIM_TEXT = {
    "balance_snapshots.snapshot_fiscal_year": "fiscal year of the snapshot date (a number, e.g. 2026)",
    "balance_snapshots.snapshot_fiscal_quarter": "fiscal quarter of the snapshot date (written like FY2026-Q1)",
    "balance_snapshots.is_fiscal_quarter_end": "whether the snapshot date is the last day of a fiscal quarter (true or false)",
    "balance_snapshots.is_calendar_quarter_end": "whether the snapshot date is the last day of a calendar quarter (true or false)",
    "loans.product_code": "product code",
    "loans.product_name": "product name",
    "loans.status": "loan status (as stored)",
    "loans.term_months": "loan term in months",
    "loans.orig_fiscal_year": "fiscal year in which the loan was originated (a number)",
    "loans.orig_fiscal_quarter": "fiscal quarter in which the loan was originated (written like FY2026-Q1)",
    "loans.closed_fiscal_year": "fiscal year in which the loan was closed (a number; empty if not closed)",
    "loans.closed_fiscal_quarter": "fiscal quarter in which the loan was closed (written like FY2026-Q1; empty if not closed)",
    "customers.region": "region",
    "customers.segment": "customer segment (as stored)",
    "customers.onboarding_province_code": "the customer's province at onboarding",
    "customers.current_city": "city of the customer's current address",
    "officers.full_name": "loan officer name",
    "officers.branch_city": "city of the loan officer's branch",
    "payments.status": "payment status (as stored)",
    "payments.paid_fiscal_year": "fiscal year of the payment date (a number)",
    "payments.paid_fiscal_quarter": "fiscal quarter of the payment date (written like FY2026-Q1)",
}
GRAIN_TEXT = {"day": "each day", "week": "each week (weeks start on Monday)", "month": "each calendar month",
              "quarter": "each calendar quarter", "year": "each calendar year"}


def render(s):
    m = METRIC_TEXT[s["metric"]]
    cols = []
    if s["kind"] == "snapshot" and not s["grain"]:
        when = "as of 2026-09-30"
    elif s["kind"] == "snapshot":
        when = f"for {GRAIN_TEXT[s['grain']]}, using snapshot dates in calendar 2025"
        cols.append(f"the first day of each {s['grain']} (a date)")
    elif s["grain"]:
        when = f"for {GRAIN_TEXT[s['grain']]} of calendar 2025"
        cols.append(f"the first day of each {s['grain']} (a date)")
    else:
        when = "for calendar 2025 as a whole"
    by = ""
    if s["dims"]:
        by = " by " + " and by ".join(DIM_TEXT[d] for d in s["dims"])
        cols += [DIM_TEXT[d].split(" (")[0] for d in s["dims"]]
    cols.append(m.split(" (")[0])
    text = f"{m[0].upper() + m[1:]}{by}, {when}."
    return text, cols


for s in sample:
    s["request"], s["columns"] = render(s)
json.dump(sample, open(E / "sample.json", "w"), indent=1)

manual = pathlib.Path("/home/claude/exp1/world/business_manual.md").read_text()
schema = pathlib.Path("/home/claude/exp1/world/schema.sql").read_text()
(E / "ref" / "prompts").mkdir(parents=True, exist_ok=True)
(E / "ref" / "answers").mkdir(parents=True, exist_ok=True)
index = []
for b in range(4):
    batch = sample[b * 50:(b + 1) * 50]
    reqs = "\n\n".join(f"{s['sid']}: {s['request']}\nColumns, in this order: {'; '.join(s['columns'])}."
                       for s in batch)
    out = E / "ref" / "answers" / f"batch{b + 1}.json"
    prompt = f"""You have read this text with one tool call. Work only from this text. Use exactly one more tool call: the Write call described at the end. No other reads, searches or commands. (This is checked: a session with any other tool use is discarded.)

You are an analyst at Northbank Lending. Write one Postgres SELECT statement for each request below, following the business manual exactly. The manual is the only source of business rules. The schema is below it. Today is 2026-12-13; the data runs to 2026-09-30.

Rules for every query:
- Return exactly the columns listed for the request, in that order. A time bucket is the first day of the bucket, as a date (for example date_trunc('month', d)::date). Money in dollars. Rates as percentages (5.25 means 5.25%).
- Return one row per group. Leave out groups that have no data.
- If the manual does not define what a request asks for, or a request would break a rule in the manual, do not write SQL: refuse with a one-sentence reason that names the rule or the gap.

## Business manual

{manual}

## Schema

{schema}

## Requests

{reqs}

## Answer format

Reply with one JSON array and nothing else. One object per request, in this form:
{{"id": "<request id>", "answer_type": "sql", "sql": "<one SELECT statement>"}}
or {{"id": "<request id>", "answer_type": "refuse", "reason": "<one sentence>"}}

Write the JSON array, and nothing else, to the file {out} with the Write tool. Then reply with the single word: done
"""
    p = E / "ref" / "prompts" / f"batch{b + 1}.txt"
    p.write_text(prompt)
    index.append({"batch": b + 1, "ids": [s["sid"] for s in batch], "sha256": hashlib.sha256(prompt.encode()).hexdigest()[:16]})
json.dump(index, open(E / "ref" / "prompts" / "index.json", "w"), indent=1)

import collections
print("sample:", collections.Counter(s["kind"] for s in sample), "rule-invalid:", sum(not s["rule_valid"] for s in sample))
print(collections.Counter(s["grain"] for s in sample))
for s in sample[:6]:
    print(s["sid"], s["request"], "|", s["columns"])
