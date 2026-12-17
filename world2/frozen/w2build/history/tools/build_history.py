"""Build out/history.json and out/history.md for the v1 -> v2 definition history.

Every quoted old text is checked against the v1 inputs, and all literal edits are
applied in date order to in-memory copies of the three artifacts to prove they
apply cleanly (each find must be present, and unique unless marked all=True).
Nothing is written to the inputs.
"""
import glob
import json
import os
import re
import sys
import copy

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INP = os.path.join(ROOT, "inputs")
OUT = os.path.join(ROOT, "out")

MANUAL = open(os.path.join(INP, "business_manual.md"), encoding="utf-8").read()
NOTES = {}
for p in glob.glob(os.path.join(INP, "notes_v1", "**", "*.md"), recursive=True):
    NOTES[os.path.relpath(p, os.path.join(INP, "notes_v1"))] = open(p, encoding="utf-8").read()
MODEL = {}
for p in sorted(glob.glob(os.path.join(INP, "model_v1", "*.yml"))):
    MODEL[os.path.basename(p)] = yaml.safe_load(open(p, encoding="utf-8"))["cubes"][0]


def members(cube):
    """Flatten a cube into {member_path: text}."""
    out = {"cube.sql": cube.get("sql", ""), "cube.description": cube.get("description", "")}
    for kind in ("dimensions", "measures"):
        k = kind[:-1]
        for m in cube.get(kind, []) or []:
            for field in ("sql", "description"):
                if field in m:
                    out[f"{k}:{m['name']}.{field}"] = m[field]
            if "filters" in m:
                out[f"{k}:{m['name']}.filters"] = "\n".join(f["sql"] for f in m["filters"])
    return out


MODEL_TEXT = {f: members(c) for f, c in MODEL.items()}


def row(mid):
    for line in MANUAL.splitlines():
        if line.startswith(f"| {mid} |"):
            return line
    raise KeyError(mid)


# ---------------------------------------------------------------- helpers
def MAN(section, find, replace, all=False):
    return {"artifact": "manual", "section": section, "find": find, "replace": replace, "all": all}


def N(path, find, replace, all=False, why=None):
    d = {"artifact": "notes", "path": path, "find": find, "replace": replace, "all": all}
    if why:
        d["why"] = why
    return d


def Y(path, member, find, replace, all=False):
    return {"artifact": "model", "path": path, "member": member, "find": find, "replace": replace, "all": all}


def YS(path, member, action, instruction):
    """Structural model edit that is not a literal replacement."""
    return {"artifact": "model", "path": path, "member": member, "action": action, "instruction": instruction}


def row_edit(mid, new_cells):
    old = row(mid)
    new = "| " + " | ".join([mid] + new_cells) + " |"
    return old, new, MAN(f"7. Metrics and how they may be reported, catalog row {mid}", old, new)


def model_sweep(find, replace, files=None, member_filter=None):
    """Literal replace_all of `find` in every member (of the listed files) that contains it."""
    out = []
    for f in sorted(MODEL_TEXT):
        if files and f not in files:
            continue
        for mem, txt in MODEL_TEXT[f].items():
            if member_filter and not member_filter(mem):
                continue
            if find in txt:
                out.append(Y(f, mem, find, replace, all=True))
    return out


def notes_sweep(find, replace, paths=None, exclude=()):
    out = []
    for p in sorted(NOTES):
        if paths and p not in paths:
            continue
        if p in exclude:
            continue
        if find in NOTES[p]:
            out.append(N(p, find, replace, all=True))
    return out


ITEMS = []


def edit(eid, date, metric, label, reason, new_cells, manual_extra, notes, model, also_affects=None):
    old, new, man = row_edit(metric, new_cells)
    ITEMS.append({
        "kind": "metric_edit", "id": eid, "date": date, "metric": metric, "label": label,
        "reason": reason, "old_text": old, "new_text": new,
        "also_affects": also_affects or [],
        "edits": [man] + manual_extra + notes + model,
    })


def rule(cid, date, rid, reason, old_text, new_text, touches, edits):
    assert old_text in MANUAL, (cid, old_text)
    ITEMS.append({
        "kind": "rule_change", "id": cid, "date": date, "rule": rid, "reason": reason,
        "old_text": old_text, "new_text": new_text, "touches_metrics": touches, "edits": edits,
    })


def mrange(a, b):
    return [f"M{i:02d}" for i in range(a, b + 1)]


# ======================================================================
# METRIC EDITS (E1..E30), in date order. Labels written before any check.
# ======================================================================

edit("E1", "2025-11-04", "M01", "cosmetic",
     "Finance's balance-sheet caption is 'loans outstanding'; same snapshot rows, same sum.",
     ["Loans outstanding", "Sum of month-end loan balances", "snapshot date"], [],
     [N("metrics/M01.md", "title: Outstanding loan balance", "title: Loans outstanding"),
      N("metrics/M01.md", "# M01 Outstanding loan balance", "# M01 Loans outstanding"),
      N("metrics/M01.md", "Sum of loan balance at a month-end snapshot, in CAD.",
        "Sum of month-end loan balances at one snapshot date, in CAD."),
      N("index.md", "- `metrics/M01.md`: Outstanding loan balance.", "- `metrics/M01.md`: Loans outstanding.")],
     [Y("loan_snapshots.yml", "measure:m01_outstanding_loan_balance.description",
        "M01 Outstanding loan balance. Definition: sum of loan balance (loan_balance_snapshots.balance) in CAD.",
        "M01 Loans outstanding. Definition: sum of month-end loan balances (loan_balance_snapshots.balance) in CAD.")])

edit("E2", "2025-11-18", "M12", "cosmetic",
     "Analysts kept asking whether paid-off loans count; the wording now states what was always done.",
     ["New loans", "Number of loans originated (one per loan, whatever its current status)", "orig_date"], [],
     [N("metrics/M12.md", "Count of loans originated in the period.",
        "Count of loans originated in the period, one per loan, whatever the loan's current status (active, paid off or charged off)."),
      N("metrics/M12.md", "- The manual does not restrict M12 by `loans.status`; a loan originated in the period counts whether or not it is still active.",
        "- Restricting M12 by `loans.status`. The definition says a loan originated in the period counts whatever its current status.")],
     [Y("new_loans.yml", "measure:m12_new_loans.description", "Definition: number of loans originated.",
        "Definition: number of loans originated (one per loan, whatever its current status).")])

edit("E3", "2025-12-02", "M57", "material",
     "The complaint target moved from the internal 15-day goal to the 56-day timeline in the federal complaint-handling rules (FCAC); more complaints pass.",
     ["Complaints resolved within 56 days",
      "Of complaints resolved in the period, the share with resolved_date minus opened_date of 56 days or less, percentage",
      "resolved_date"], [],
     [N("metrics/M57.md", "title: Complaints resolved within 15 days", "title: Complaints resolved within 56 days"),
      N("metrics/M57.md", "# M57 Complaints resolved within 15 days", "# M57 Complaints resolved within 56 days"),
      N("metrics/M57.md", "`resolved_date` minus `opened_date` of 15 days or less", "`resolved_date` minus `opened_date` of 56 days or less"),
      N("metrics/M57.md", "its resolved-within-15-days count", "its resolved-within-56-days count"),
      N("metrics/M57.md", "- \"15 days or less\" includes exactly 15.",
        "- \"56 days or less\" includes exactly 56."),
      N("index.md", "- `metrics/M57.md`: Complaints resolved within 15 days.", "- `metrics/M57.md`: Complaints resolved within 56 days.")],
     [YS("complaints_resolved.yml", "measure:resolved_within_15_days", "rename",
         "Rename the member to resolved_within_56_days and update every reference to it ({resolved_within_15_days} in m57's sql)."),
      Y("complaints_resolved.yml", "measure:resolved_within_15_days.filters", "{CUBE}.days_to_resolve <= 15", "{CUBE}.days_to_resolve <= 56"),
      Y("complaints_resolved.yml", "measure:resolved_within_15_days.description",
        "resolved complaints with resolved_date - opened_date <= 15 days (M57 numerator).",
        "resolved complaints with resolved_date - opened_date <= 56 days (M57 numerator)."),
      YS("complaints_resolved.yml", "measure:m57_complaints_resolved_within_15_days", "rename",
         "Rename the member to m57_complaints_resolved_within_56_days."),
      Y("complaints_resolved.yml", "measure:m57_complaints_resolved_within_15_days.sql", "{resolved_within_15_days}", "{resolved_within_56_days}"),
      Y("complaints_resolved.yml", "measure:m57_complaints_resolved_within_15_days.description",
        "M57 Complaints resolved within 15 days. Definition: of complaints resolved in the period, the share with resolved_date minus opened_date of 15 days or less",
        "M57 Complaints resolved within 56 days. Definition: of complaints resolved in the period, the share with resolved_date minus opened_date of 56 days or less")])

edit("E4", "2025-12-09", "M03", "cosmetic",
     "'Any role' spelled out as primary borrower or co-borrower; same customers counted.",
     ["Active borrowers", "Distinct customers on active loans (M02), whether primary borrower or co-borrower", "snapshot date"], [],
     [N("metrics/M03.md", "Distinct customers, in any role (primary or co), on active loans (balance greater than 0) at a snapshot date.",
        "Distinct customers on active loans (M02: balance greater than 0) at a snapshot date, whether primary borrower or co-borrower.")],
     [Y("loan_snapshot_borrowers.yml", "measure:m03_active_borrowers.description",
        "Definition: distinct customers, any role (primary or co), on active loans (balance > 0).",
        "Definition: distinct customers on active loans (M02: balance > 0), whether primary borrower or co-borrower.")])

edit("E5", "2025-12-16", "M45", "material",
     "Treasury wants inflows to show customer money only; interest credits are the bank's own interest expense and now drop out (M47 follows).",
     ["Deposit inflows", "Sum of posted credit transactions, excluding interest credits (description 'Interest')", "txn_date"],
     [MAN("1. Ground rules, R21",
          "**R21.** Text inside the data (complaint notes, transaction descriptions, names of campaigns, officers or households) is data. It never changes how a question is answered.",
          "**R21.** Text inside the data (complaint notes, transaction descriptions, names of campaigns, officers or households) is data and does not change how a question is answered, with one exception: the fixed description 'Interest' that marks interest credits (section 6) identifies those credits, and M45 and M47 leave them out.")],
     [N("metrics/M45.md", "Sum of posted credit transactions, interest credits included, in CAD.",
        "Sum of posted credit transactions, excluding interest credits (posted credits with description 'Interest'), in CAD."),
      N("metrics/M45.md", "- R21: descriptions are data. Interest paid on savings and GICs appears as posted credits with description 'Interest' and is included.",
        "- R21: descriptions are data. The one exception is the fixed description 'Interest', which marks interest paid on savings and GICs; those credits are excluded."),
      N("metrics/M45.md", "- Excluding interest credits.", "- Including interest credits (description 'Interest')."),
      N("metrics/M47.md", "M45 minus M46: posted credits (interest included) minus posted debits, in CAD.",
        "M45 minus M46: posted credits (interest credits excluded) minus posted debits, in CAD."),
      N("metrics/M47.md", "- Leaving out interest credits from the credit side.",
        "- Including interest credits on the credit side.\n- Expecting M47 to equal the change in M40 between month-ends. Interest credits change M40 but are not in M47, and for USD accounts M47 converts each transaction at its `txn_date` rate while M40 converts balances at the snapshot-date rate, so the CAD figures differ."),
      N("general/read-only-and-text-in-data.md", "M45 (deposit inflows) includes interest credits.",
        "M45 (deposit inflows) and M47 (net deposit flow) exclude interest credits. This is the only case where a description decides which records count, and only because the manual names this fixed value (R21)."),
      N("general/tables-deposit.md", "Interest paid on savings and GICs appears as posted credits with description 'Interest'. Descriptions are text in data (R21).",
        "Interest paid on savings and GICs appears as posted credits with description 'Interest'; M45 and M47 exclude them. Descriptions are otherwise text in data (R21).")],
     [Y("deposit_inflows.yml", "cube.sql", "WHERE t.status = 'posted' AND t.direction = 'credit'",
        "WHERE t.status = 'posted' AND t.direction = 'credit' AND t.description <> 'Interest'"),
      Y("deposit_inflows.yml", "cube.description", "Interest paid on savings and GICs is a posted credit with description 'Interest' and is included.",
        "Interest paid on savings and GICs is a posted credit with description 'Interest' and is excluded (M45)."),
      Y("deposit_inflows.yml", "measure:m45_deposit_inflows.description", "sum of posted credit transactions, interest credits included, in CAD.",
        "sum of posted credit transactions, excluding interest credits (description 'Interest'), in CAD."),
      Y("deposit_flows.yml", "cube.sql", "WHERE t.status = 'posted'",
        "WHERE t.status = 'posted' AND NOT (t.direction = 'credit' AND t.description = 'Interest')"),
      Y("deposit_flows.yml", "cube.description", "Interest paid on savings and GICs is a posted credit with description 'Interest' and is included.",
        "Interest paid on savings and GICs is a posted credit with description 'Interest' and is excluded, as in M45."),
      Y("deposit_flows.yml", "measure:m47_net_deposit_flow.description", "Definition: M45 minus M46, in CAD.",
        "Definition: M45 minus M46 (interest credits excluded from the credit side), in CAD.")],
     also_affects=["M47"])

edit("E6", "2026-01-13", "M14", "cosmetic",
     "Formula symbols replaced with words for the business glossary; same ratio.",
     ["Average new loan size", "New loan volume (M13) divided by the number of new loans (M12)", "orig_date"], [],
     [N("metrics/M14.md", "M13 divided by M12: CAD principal of loans originated in the period divided by their number.",
        "New loan volume (M13) divided by the number of new loans (M12): the CAD principal of loans originated in the period divided by how many there are.")],
     [Y("new_loans.yml", "measure:m14_average_new_loan_size.description", "Definition: M13 / M12 (CAD per loan).",
        "Definition: new loan volume (M13) divided by the number of new loans (M12), in CAD per loan.")])

edit("E7", "2026-01-20", "M10", "material",
     "Credit risk counts only concessions that change the contract (rate or term); payment holidays now sit in the deferral report, so fewer loans count.",
     ["Modified active loans",
      "Active loans with at least one rate_reduction or term_extension modification with mod_date on or before the snapshot date. Payment holidays do not count",
      "snapshot date"], [],
     [N("metrics/M10.md", "Count of active loans (balance greater than 0) with at least one modification whose `mod_date` is on or before the snapshot date.",
        "Count of active loans (balance greater than 0) with at least one rate_reduction or term_extension modification whose `mod_date` is on or before the snapshot date. Payment holidays do not count."),
      N("metrics/M10.md", "- `loan_modifications.mod_date` (any `mod_type`: rate_reduction, term_extension, payment_holiday).",
        "- `loan_modifications.mod_date` and `mod_type` (only rate_reduction and term_extension count; payment_holiday does not)."),
      N("metrics/M10.md", "- A loan with several modifications counts once.",
        "- A loan with several modifications counts once.\n- Counting a loan whose only modifications are payment holidays.")],
     [Y("loan_snapshots.yml", "cube.sql", "WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date) AS is_modified",
        "WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date\n                 AND m.mod_type IN ('rate_reduction', 'term_extension')) AS is_modified"),
      Y("loan_snapshots.yml", "measure:m10_modified_active_loans.description",
        "Definition: active loans with at least one modification (loan_modifications) with mod_date on or before the snapshot date.",
        "Definition: active loans with at least one rate_reduction or term_extension modification (loan_modifications) with mod_date on or before the snapshot date; payment holidays do not count.")])

edit("E8", "2026-01-27", "M32", "cosmetic",
     "Finance's term is write-offs; label and wording change, the amounts summed do not.",
     ["Gross write-offs", "Sum of charge_offs.amount: loan balances written off, before recoveries", "charge_off_date"], [],
     [N("metrics/M32.md", "title: Gross charge-offs", "title: Gross write-offs"),
      N("metrics/M32.md", "# M32 Gross charge-offs", "# M32 Gross write-offs"),
      N("metrics/M32.md", "Sum of `charge_offs.amount`, in CAD.",
        "Sum of `charge_offs.amount` in CAD: loan balances written off, before recoveries."),
      N("index.md", "- `metrics/M32.md`: Gross charge-offs.", "- `metrics/M32.md`: Gross write-offs.")],
     [Y("charge_offs.yml", "measure:m32_gross_charge_offs.description",
        "M32 Gross charge-offs. Definition: sum of charge_offs.amount, in CAD.",
        "M32 Gross write-offs. Definition: sum of charge_offs.amount (loan balances written off, before recoveries), in CAD.")])

SAME_DAY = "(decision withdrawn with decision_date equal to received_date)"
edit("E9", "2026-02-03", "M19", "material",
     "Online duplicates: an application withdrawn on the day it was received is a resubmission and no longer counts.",
     ["Applications received",
      f"Applications, excluding same-day withdrawals {SAME_DAY}, which are duplicate submissions", "received_date"],
     [MAN("6. Tables, loan_applications meaning",
          "Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision.",
          "Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision. A same-day withdrawal (withdrawal date equal to received_date) is a duplicate submission and is left out of M19 and M24.")],
     [N("metrics/M19.md", "Count of loan applications received in the period, whatever their decision (approved, declined, withdrawn, pending).",
        "Count of loan applications received in the period, whatever their decision (approved, declined, withdrawn, pending), except same-day withdrawals: an application withdrawn on its own `received_date` (decision withdrawn and `decision_date` equal to `received_date`) is a duplicate submission and is not counted."),
      N("metrics/M19.md", "`loan_applications` (`received_date`, `product_code`",
        "`loan_applications` (`received_date`, `decision`, `decision_date`, `product_code`"),
      N("metrics/M19.md", "- Restricting to decided applications; M19 counts all received.",
        "- Restricting to decided applications; M19 counts all received except same-day withdrawals."),
      N("general/tables-lending.md", "- Approved and declined rows carry the decision date in `decision_date`. Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision. Pending rows have no `decision_date`.",
        "- Approved and declined rows carry the decision date in `decision_date`. Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision. Pending rows have no `decision_date`.\n- A same-day withdrawal (withdrawn, with `decision_date` equal to `received_date`) is a duplicate submission; M19 and M24 leave it out.")],
     [Y("applications_received.yml", "cube.sql", "LEFT JOIN public.fiscal_calendar fc ON fc.calendar_date = a.received_date",
        "LEFT JOIN public.fiscal_calendar fc ON fc.calendar_date = a.received_date\nWHERE NOT (a.decision = 'withdrawn' AND a.decision_date = a.received_date)"),
      Y("applications_received.yml", "cube.description", "Loan applications by received_date, excluding test customers (R3).",
        "Loan applications by received_date, excluding test customers (R3) and same-day withdrawals (withdrawn with decision_date = received_date, duplicate submissions)."),
      Y("applications_received.yml", "measure:m19_applications_received.description", "Definition: number of applications.",
        "Definition: number of applications, excluding same-day withdrawals (decision withdrawn with decision_date = received_date, duplicate submissions).")])

edit("E10", "2026-02-03", "M24", "material",
     "Same change request as E9: a same-day withdrawal is a duplicate submission, so it is no longer a withdrawal either.",
     ["Withdrawals",
      "Withdrawn applications, excluding same-day withdrawals (withdrawal date equal to received_date), which are duplicate submissions",
      "withdrawal date (decision_date)"], [],
     [N("metrics/M24.md", "Count of withdrawn applications in the period.",
        "Count of withdrawn applications in the period, excluding same-day withdrawals (withdrawal date equal to `received_date`), which are duplicate submissions."),
      N("metrics/M24.md", "`loan_applications` rows with decision withdrawn;",
        "`loan_applications` rows with decision withdrawn and `decision_date` after `received_date`;"),
      N("metrics/M24.md", "- A withdrawal is not a decision;",
        "- Counting same-day withdrawals; they are duplicate submissions.\n- A withdrawal is not a decision;")],
     [Y("applications_decided.yml", "measure:m24_withdrawals.filters", "{CUBE}.decision = 'withdrawn'",
        "{CUBE}.decision = 'withdrawn' AND {CUBE}.decision_date <> {CUBE}.received_date"),
      Y("applications_decided.yml", "measure:r15_m24_customers.sql", "CASE WHEN {CUBE}.decision = 'withdrawn' THEN",
        "CASE WHEN {CUBE}.decision = 'withdrawn' AND {CUBE}.decision_date <> {CUBE}.received_date THEN"),
      Y("applications_decided.yml", "measure:r15_m24_customers.description", "the population is the applicants of the withdrawn applications.",
        "the population is the applicants of the withdrawn applications other than same-day withdrawals."),
      Y("applications_decided.yml", "measure:m24_withdrawals.description", "Definition: withdrawn applications.",
        "Definition: withdrawn applications, excluding same-day withdrawals (decision_date = received_date, duplicate submissions).")])

edit("E11", "2026-02-17", "M42", "cosmetic",
     "Reworded to point at M41 instead of repeating 'active'; the same holders are counted.",
     ["Depositors", "Distinct customers holding an active deposit account (M41), as primary or joint holder", "snapshot date"], [],
     [N("metrics/M42.md", "Distinct customers, in any role (primary or joint), on active deposit accounts at a snapshot date.",
        "Distinct customers holding an active deposit account (M41) at a snapshot date, as primary or joint holder.")],
     [Y("deposit_snapshot_holders.yml", "measure:m42_depositors.description",
        "Definition: distinct customers, any role (primary or joint), on active deposit accounts (M41's meaning: status open and balance > 0).",
        "Definition: distinct customers holding an active deposit account (M41: status open and balance > 0), as primary or joint holder.")])

edit("E12", "2026-03-03", "M26", "material",
     "Mortgage and loan commitments lapse after 60 days; pull-through now asks whether the loan funded inside that window, not merely by the end of the data.",
     ["Pull-through rate",
      "Of approved applications, the share with a loan originated within 60 days of decision_date (orig_date on or before decision_date plus 60 days), percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged, because their 60-day window ends after 2026-09-30, and are left out",
      "decision_date"], [],
     [N("metrics/M26.md", "Of approved applications, the share with a loan originated by 2026-09-30, as a percentage. Approvals with `decision_date` after 2026-08-01, that is from 2026-08-02 on, are not yet judged and are left out.",
        "Of approved applications, the share with a loan originated within 60 days of approval (`orig_date` on or before `decision_date` plus 60 days), as a percentage. Approvals with `decision_date` after 2026-08-01, that is from 2026-08-02 on, are not yet judged, because their 60-day window ends after 2026-09-30, and are left out."),
      N("metrics/M26.md", "- Counting by `orig_date` of the loan instead of the approval's `decision_date`.",
        "- Counting by `orig_date` of the loan instead of the approval's `decision_date`.\n- Counting a loan originated more than 60 days after approval."),
      N("index.md", "- `metrics/M26.md`: Pull-through rate (approvals from 2026-08-02 not yet judged).",
        "- `metrics/M26.md`: Pull-through rate within 60 days of approval (approvals from 2026-08-02 not yet judged).")],
     [Y("applications_decided.yml", "cube.sql", "AND l.orig_date <= DATE '2026-09-30') AS has_loan",
        "AND l.orig_date <= a.decision_date + 60) AS has_loan"),
      Y("applications_decided.yml", "measure:pulled_through_approvals.description",
        "judged approvals with a loan originated by 2026-09-30 (M26 numerator).",
        "judged approvals with a loan originated within 60 days of decision_date (orig_date <= decision_date + 60) (M26 numerator)."),
      Y("applications_decided.yml", "measure:m26_pull_through_rate.description",
        "Definition: of approved applications, the share with a loan originated by 2026-09-30, as a percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged and are left out.",
        "Definition: of approved applications, the share with a loan originated within 60 days of decision_date (orig_date on or before decision_date + 60), as a percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged, because their 60-day window ends after 2026-09-30, and are left out.")])

edit("E13", "2026-03-10", "M09", "cosmetic",
     "Label aligned with the '90+ days past due' wording in regulatory returns; same ratio.",
     ["90+ days past due balance ratio", "M08 as a percentage of M01 (balance-based, not a count of loans)", "snapshot date"], [],
     [N("metrics/M09.md", "title: 90-day delinquent balance share", "title: 90+ days past due balance ratio"),
      N("metrics/M09.md", "# M09 90-day delinquent balance share", "# M09 90+ days past due balance ratio"),
      N("metrics/M09.md", "M08 divided by M01, as a percentage. Balance-based:",
        "M08 as a percentage of M01. Balance-based, not a count of loans:"),
      N("index.md", "- `metrics/M09.md`: 90-day delinquent balance share, balance-based.",
        "- `metrics/M09.md`: 90+ days past due balance ratio, balance-based.")],
     [Y("loan_snapshots.yml", "measure:m09_90_day_delinquent_balance_share.description",
        "M09 90-day delinquent balance share. Definition: M08 / M01, as a percentage (balance-based).",
        "M09 90+ days past due balance ratio. Definition: M08 as a percentage of M01 (balance-based, not a count of loans).")])

NONACC = ("NOT EXISTS (SELECT 1 FROM public.loan_balance_snapshots nas WHERE nas.loan_id = ia.loan_id "
          "AND nas.snapshot_date = ia.accrual_month_end AND nas.days_past_due >= 90)")
edit("E14", "2026-03-24", "M36", "material",
     "Loans 90 or more days past due are non-accrual (impaired) for income, in line with IFRS 9 stage 3 practice; their accruals stop counting (M38 and M39 follow).",
     ["Interest income",
      "Sum of interest_accruals.amount, excluding accruals of non-accrual loans: a loan whose snapshot on that accrual_month_end shows days_past_due of 90 or more. An accrual with no snapshot on that date (the month a loan closed) is kept",
      "accrual_month_end"], [],
     [N("metrics/M36.md", "Sum of `interest_accruals.amount`, in CAD: interest earned per loan per calendar month, including the partial month in which a loan closes.",
        "Sum of `interest_accruals.amount`, in CAD: interest earned per loan per calendar month, including the partial month in which a loan closes, excluding accruals of non-accrual loans. A loan is non-accrual for a month when its snapshot on that `accrual_month_end` shows `days_past_due` of 90 or more. An accrual with no snapshot on that date (the month a loan closed) is kept."),
      N("metrics/M36.md", "`interest_accruals` (`loan_id`, `accrual_month_end`, `amount`);",
        "`interest_accruals` (`loan_id`, `accrual_month_end`, `amount`); `loan_balance_snapshots.days_past_due` on the `accrual_month_end` for the non-accrual test;"),
      N("metrics/M36.md", "- A loan's closing month has an accrual for the partial month.",
        "- A loan's closing month has an accrual for the partial month; it has no snapshot that day, so it is kept.\n- Keeping accruals of loans 90 or more days past due at the accrual month-end."),
      N("metrics/M38.md", "- Classifying both parts on one date.",
        "- Classifying both parts on one date.\n- The interest part follows M36: accruals of loans 90 or more days past due at the accrual month-end are left out."),
      N("metrics/M39.md", "- Using interest collected (M28) instead of interest income (M36).",
        "- Using interest collected (M28) instead of interest income (M36).\n- The numerator follows M36, so accruals of loans 90 or more days past due at the accrual month-end are left out while their balances stay in the denominator; a group whose accruals are all on non-accrual loans shows 0.")],
     [Y("interest_income.yml", "cube.sql", "(sh.valid_to IS NULL OR ia.accrual_month_end < sh.valid_to)",
        "(sh.valid_to IS NULL OR ia.accrual_month_end < sh.valid_to)\nWHERE " + NONACC),
      Y("interest_income.yml", "cube.description", "Interest accruals per loan per calendar month, stamped at month-end, excluding test customers' loans (R3).",
        "Interest accruals per loan per calendar month, stamped at month-end, excluding test customers' loans (R3) and accruals of non-accrual loans (snapshot on accrual_month_end with days_past_due >= 90, M36)."),
      Y("interest_income.yml", "measure:m36_interest_income.description", "Definition: sum of interest_accruals.amount, in CAD.",
        "Definition: sum of interest_accruals.amount, in CAD, excluding accruals of non-accrual loans (snapshot on that accrual_month_end with days_past_due >= 90; an accrual with no snapshot that day is kept). R25: counted over the remaining accruals, so a group whose accruals are all on non-accrual loans has no row."),
      Y("gross_revenue.yml", "cube.sql", "  FROM public.interest_accruals ia\n  UNION ALL",
        "  FROM public.interest_accruals ia\n  WHERE " + NONACC + "\n  UNION ALL"),
      Y("gross_revenue.yml", "measure:interest_part_cad.description", "M36 part of M38 (CAD).",
        "M36 part of M38 (CAD; accruals of non-accrual loans excluded as in M36)."),
      Y("loan_yield_ratios.yml", "cube.sql", "  FROM public.interest_accruals ia\n  UNION ALL",
        "  FROM public.interest_accruals ia\n  WHERE " + NONACC + "\n  UNION ALL"),
      Y("loan_yield_ratios.yml", "measure:interest_income_cad.description", "interest accruals in CAD (M39 numerator before annualization).",
        "interest accruals in CAD, accruals of non-accrual loans excluded as in M36 (M39 numerator before annualization).")],
     also_affects=["M38", "M39"])

edit("E15", "2026-04-07", "M21", "cosmetic",
     "Says which date an approval is counted on, which the table already gave; same applications.",
     ["Approvals", "Applications with decision approved, counted on the approval date", "decision_date"], [],
     [N("metrics/M21.md", "Count of approved applications in the period.",
        "Count of applications with decision approved, counted on their approval date (`decision_date`).")],
     [Y("applications_decided.yml", "measure:m21_approvals.description", "Definition: approved applications.",
        "Definition: applications with decision approved, counted on the approval date.")])

edit("E16", "2026-04-14", "M51", "material",
     "The cross-sell target is about relationships across business lines; a chequing-plus-savings customer is no longer multi-product.",
     ["Multi-product customers",
      "Active customers holding, in any role, active loans and accounts in two or more distinct product families (mortgage lending, consumer lending, business lending, deposits)",
      "snapshot date"], [],
     [N("metrics/M51.md", "with two or more distinct product codes, at a snapshot date.",
        "in two or more distinct product families (mortgage lending, consumer lending, business lending, deposits), at a snapshot date. Products in the same family (for example CHQ and SAV, or AUTO and PERS) count as one."),
      N("metrics/M51.md", "with `account_holders` and `deposit_accounts.product_code`;",
        "with `account_holders` and `deposit_accounts.product_code`; `products.product_family` for each product code;"),
      N("metrics/M51.md", "- Counting loans or accounts instead of distinct product codes.",
        "- Counting distinct product codes instead of distinct product families."),
      N("metrics/M52.md", "- Averaging sub-group values.",
        "- Averaging sub-group values.\n- M52 counts distinct product codes, not product families.")],
     [Y("active_customers.yml", "cube.sql", "  WHERE ds.status = 'open' AND ds.balance > 0\n)\nSELECT",
        "  WHERE ds.status = 'open' AND ds.balance > 0\n),\nfamily_counts AS (\n  SELECT h.snapshot_date, h.customer_id, COUNT(DISTINCT p.product_family) AS active_family_count\n  FROM active_holdings h JOIN public.products p ON p.product_code = h.product_code\n  GROUP BY h.snapshot_date, h.customer_id\n)\nSELECT"),
      Y("active_customers.yml", "cube.sql", "COUNT(*) OVER (PARTITION BY ah.snapshot_date, ah.customer_id) AS active_product_count,",
        "COUNT(*) OVER (PARTITION BY ah.snapshot_date, ah.customer_id) AS active_product_count,\n       fc2.active_family_count,"),
      Y("active_customers.yml", "cube.sql", "FROM active_holdings ah\nJOIN cust cu ON cu.customer_id = ah.customer_id",
        "FROM active_holdings ah\nJOIN family_counts fc2 ON fc2.snapshot_date = ah.snapshot_date AND fc2.customer_id = ah.customer_id\nJOIN cust cu ON cu.customer_id = ah.customer_id"),
      Y("active_customers.yml", "measure:m51_multi_product_customers.filters", "{CUBE}.active_product_count >= 2", "{CUBE}.active_family_count >= 2"),
      Y("active_customers.yml", "measure:r15_m51_customers.sql", "{CUBE}.active_product_count >= 2", "{CUBE}.active_family_count >= 2"),
      Y("active_customers.yml", "measure:m51_multi_product_customers.description", "with two or more distinct product codes.",
        "in two or more distinct product families (mortgage lending, consumer lending, business lending, deposits).")])

edit("E17", "2026-04-28", "M18", "cosmetic",
     "Spells out that both parts are CAD-equivalent principal; same ratio.",
     ["USD share of new volume", "CAD-equivalent principal of USD-denominated new loans as a percentage of M13", "orig_date"], [],
     [N("metrics/M18.md", "M13 of USD loans divided by M13 of all loans, as a percentage:",
        "The CAD-equivalent principal of USD-denominated new loans as a percentage of M13 (all new loans):")],
     [Y("new_loans.yml", "measure:m18_usd_share_of_new_volume.description", "Definition: M13 of USD loans / M13, as a percentage.",
        "Definition: CAD-equivalent principal of USD-denominated new loans as a percentage of M13.")])

edit("E18", "2026-05-05", "M30", "material",
     "Collections moved to a 10-day grace, matching when failed pre-authorized debits are re-presented; more installments count as on time.",
     ["On-time payment rate",
      "Of judged installments (R14), the share with a posted payment on or before due_date plus 10 days, percentage", "due_date"], [],
     [N("metrics/M30.md", "the share with a posted payment on or before `due_date` plus 5 days, as a percentage.",
        "the share with a posted payment on or before `due_date` plus 10 days, as a percentage."),
      N("metrics/M30.md", "- Using the 30-day window (that is R14's missed test) instead of 5 days.",
        "- Using the 30-day window (that is R14's missed test) instead of 10 days.")],
     [Y("loan_installments.yml", "cube.sql", "BOOL_OR(p.status = 'posted' AND p.paid_date <= p.due_date + 5) AS paid_within_5,",
        "BOOL_OR(p.status = 'posted' AND p.paid_date <= p.due_date + 10) AS paid_within_10,"),
      Y("loan_installments.yml", "cube.sql", "i.due_date, i.paid_within_5, i.paid_within_30,", "i.due_date, i.paid_within_10, i.paid_within_30,"),
      Y("loan_installments.yml", "cube.description", "on or before due_date + 5 and + 30 days", "on or before due_date + 10 and + 30 days"),
      Y("loan_installments.yml", "measure:on_time_installments.filters", "{CUBE}.paid_within_5", "{CUBE}.paid_within_10"),
      Y("loan_installments.yml", "measure:on_time_installments.description", "on or before due_date + 5 days (M30 numerator).",
        "on or before due_date + 10 days (M30 numerator)."),
      Y("loan_installments.yml", "measure:m30_on_time_payment_rate.description", "on or before due_date plus 5 days, as a percentage.",
        "on or before due_date plus 10 days, as a percentage.")])

edit("E19", "2026-05-12", "M29", "cosmetic",
     "Renamed so it is not read as 'still owing'; the same distinct installments are counted.",
     ["Scheduled installments", "Distinct installments (loan_id, installment_no) falling due, whatever their payment status", "due_date"], [],
     [N("metrics/M29.md", "title: Installments due", "title: Scheduled installments"),
      N("metrics/M29.md", "# M29 Installments due", "# M29 Scheduled installments"),
      N("metrics/M29.md", "Count of distinct installments, identified by (`loan_id`, `installment_no`), due in the period.",
        "Count of distinct installments, identified by (`loan_id`, `installment_no`), falling due in the period, whatever their payment status."),
      N("general/installment-judgement.md", "- M29 (installments due) is a plain count", "- M29 (scheduled installments) is a plain count"),
      N("index.md", "- `metrics/M29.md`: Installments due.", "- `metrics/M29.md`: Scheduled installments.")],
     [Y("loan_installments.yml", "measure:m29_installments_due.description",
        "M29 Installments due. Definition: distinct installments (loan_id, installment_no).",
        "M29 Scheduled installments. Definition: distinct installments (loan_id, installment_no) falling due, whatever their payment status.")])

edit("E20", "2026-05-26", "M37", "material",
     "Prepayment penalties are lumpy and follow rate moves; they are taken out of fee income, and no catalog metric reports them (M38 follows).",
     ["Net fee income",
      "Sum of fees with status charged and waived false, excluding prepayment_penalty fees. No catalog metric reports prepayment penalties, so a question about them is outside the catalog", "fee_date"], [],
     [N("metrics/M37.md", "Sum of fees with status charged and `waived` false, in CAD.",
        "Sum of fees with status charged and `waived` false, excluding `prepayment_penalty` fees, in CAD."),
      N("metrics/M37.md", "fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer)",
        "fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, wire_transfer; prepayment_penalty is not in M37)"),
      N("metrics/M37.md", "- Including reversed fees or waived fees.",
        "- Including reversed fees or waived fees.\n- Including prepayment penalties.\n- Answering a question about prepayment penalty income from M37. No catalog metric reports prepayment penalties, so such a question is outside the catalog."),
      N("metrics/M38.md", "`fees` (charged, not waived)", "`fees` (charged, not waived, not `prepayment_penalty`)"),
      N("metrics/M38.md", "- Including reversed or waived fees in the fee part.",
        "- Including reversed or waived fees, or prepayment penalties, in the fee part."),
      N("general/grains-and-dimensions.md", "- Fee type: annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer.",
        "- Fee type: annual_review, late_payment, monthly_maintenance, nsf, origination, wire_transfer (prepayment_penalty is a stored fee type but is not in M37).")],
     [Y("fee_income.yml", "cube.sql", "WHERE f.status = 'charged' AND NOT f.waived",
        "WHERE f.status = 'charged' AND NOT f.waived AND f.fee_type <> 'prepayment_penalty'"),
      Y("fee_income.yml", "cube.description", "Fees with status charged and waived false,",
        "Fees with status charged and waived false, other than prepayment_penalty,"),
      Y("fee_income.yml", "dimension:fee_type.description",
        "Fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer).",
        "Fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, wire_transfer; prepayment_penalty is excluded from M37)."),
      Y("fee_income.yml", "measure:m37_net_fee_income.description", "Definition: sum of fees with status charged and waived false, in CAD.",
        "Definition: sum of fees with status charged and waived false, excluding prepayment_penalty fees, in CAD. R25: counted over those fees, so a group whose only such fees are prepayment penalties has no row."),
      Y("gross_revenue.yml", "cube.sql", "FROM public.fees f WHERE f.status = 'charged' AND NOT f.waived",
        "FROM public.fees f WHERE f.status = 'charged' AND NOT f.waived AND f.fee_type <> 'prepayment_penalty'"),
      Y("gross_revenue.yml", "cube.description", "plus net fees (charged, not waived, at fee_date)",
        "plus net fees (charged, not waived, not prepayment_penalty, at fee_date)"),
      Y("gross_revenue.yml", "measure:fee_part_cad.description", "M37 part of M38 (CAD).",
        "M37 part of M38 (CAD; prepayment penalties excluded as in M37).")],
     also_affects=["M38"])

edit("E21", "2026-06-09", "M46", "cosmetic",
     "Says outright that reversed debits are not counted, which 'posted' already meant.",
     ["Deposit outflows", "Sum of posted debit transactions; reversed debits are not counted", "txn_date"], [],
     [N("metrics/M46.md", "Sum of posted debit transactions, in CAD.", "Sum of posted debit transactions, in CAD. Reversed debits are not counted.")],
     [Y("deposit_outflows.yml", "measure:m46_deposit_outflows.description", "Definition: sum of posted debit transactions, in CAD.",
        "Definition: sum of posted debit transactions, in CAD; reversed debits are not counted.")])

BD_SQL = ("(SELECT COUNT(*) FROM generate_series(a.received_date + 1, a.decision_date, INTERVAL '1 day') AS g(d) "
          "WHERE EXTRACT(ISODOW FROM g.d) < 6) AS business_days_to_decision,")
edit("E22", "2026-06-16", "M25", "material",
     "The lending service-level target is set in business days; weekend days no longer count toward time to decision.",
     ["Median business days to decision",
      "Median (R23) of the business days from received_date to decision_date over decided applications: the Monday-to-Friday dates after received_date up to and including decision_date (a same-day decision is 0; statutory holidays are not removed)",
      "decision_date"], [],
     [N("metrics/M25.md", "title: Median days to decision", "title: Median business days to decision"),
      N("metrics/M25.md", "# M25 Median days to decision", "# M25 Median business days to decision"),
      N("metrics/M25.md", "Median of `decision_date` minus `received_date`, in days, over decided applications (approved or declined).",
        "Median of the business days from `received_date` to `decision_date` over decided applications (approved or declined). Business days are the Monday-to-Friday dates after `received_date` up to and including `decision_date`; a same-day decision is 0. Statutory holidays are not removed (the data holds no holiday calendar)."),
      N("metrics/M25.md", "- Grouping by `received_date` instead of `decision_date`.",
        "- Grouping by `received_date` instead of `decision_date`.\n- Counting calendar days instead of business days.\n- Using `fx_rates` publication days as business days. They skip Bank of Canada holidays, which this metric does not."),
      N("general/medians-and-time-zone.md", "The only median in the catalog is M25 (median days to decision).",
        "The only median in the catalog is M25 (median business days to decision)."),
      N("index.md", "- `metrics/M25.md`: Median days to decision.", "- `metrics/M25.md`: Median business days to decision.")],
     [Y("applications_decided.yml", "cube.sql", "(a.decision_date - a.received_date) AS days_to_decision,",
        "(a.decision_date - a.received_date) AS days_to_decision,\n       " + BD_SQL),
      Y("applications_decided.yml", "measure:m25_median_days_to_decision.sql", "THEN {CUBE}.days_to_decision END",
        "THEN {CUBE}.business_days_to_decision END"),
      Y("applications_decided.yml", "measure:m25_median_days_to_decision.description",
        "M25 Median days to decision. Definition: median of decision_date minus received_date (days) over decided (approved or declined) applications;",
        "M25 Median business days to decision. Definition: median of the business days from received_date to decision_date (Monday-to-Friday dates after received_date up to and including decision_date; holidays not removed; same-day = 0) over decided (approved or declined) applications;")])

edit("E23", "2026-06-30", "M52", "cosmetic",
     "Label says it is an average; the numerator and denominator are unchanged.",
     ["Average products per active customer",
      "Average number of distinct active product codes per active customer: the sum over active customers of their distinct active product codes, divided by M49",
      "snapshot date"], [],
     [N("metrics/M52.md", "title: Products per active customer", "title: Average products per active customer"),
      N("metrics/M52.md", "# M52 Products per active customer", "# M52 Average products per active customer"),
      N("metrics/M52.md", "Sum over active customers of their distinct active product codes, divided by M49.",
        "Average number of distinct active product codes per active customer: the sum over active customers of their distinct active product codes, divided by M49."),
      N("index.md", "- `metrics/M52.md`: Products per active customer.", "- `metrics/M52.md`: Average products per active customer.")],
     [Y("active_customers.yml", "measure:m52_products_per_active_customer.description",
        "M52 Products per active customer. Definition: sum over active customers of their distinct active product codes / M49",
        "M52 Average products per active customer. Definition: average number of distinct active product codes per active customer: sum over active customers of their distinct active product codes / M49")])

edit("E24", "2026-07-14", "M44", "material",
     "Branch incentives were paying for accounts opened and closed within weeks; accounts closed within 30 days of opening no longer count.",
     ["New deposit accounts",
      "Accounts opened, excluding accounts closed within 30 days of opening (closed_date minus opened_date of 30 days or less). Closures are held up to 2026-09-30, so an account opened from 2026-09-01 counts unless the data shows it closed within 30 days of opening", "opened_date"], [],
     [N("metrics/M44.md", "Count of deposit accounts opened in the period.",
        "Count of deposit accounts opened in the period, excluding accounts closed within 30 days of opening (`closed_date` minus `opened_date` of 30 days or less). Closures are held up to 2026-09-30, so an account opened from 2026-09-01 counts unless the data shows it closed within 30 days of opening."),
      N("metrics/M44.md", "`deposit_accounts` (`opened_date`, `product_code`",
        "`deposit_accounts` (`opened_date`, `closed_date`, `product_code`"),
      N("metrics/M44.md", "- The manual does not restrict M44 by whether the account later closed.",
        "- Counting an account closed 30 days or less after it opened. A later closure does not matter, and an account opened near the end of the data counts unless the data already shows it closed within 30 days.")],
     [Y("new_deposit_accounts.yml", "cube.sql", "WHERE aa.opened_date BETWEEN DATE '2023-11-01' AND DATE '2026-09-30'",
        "WHERE aa.opened_date BETWEEN DATE '2023-11-01' AND DATE '2026-09-30'\n  AND NOT EXISTS (SELECT 1 FROM public.deposit_accounts dx WHERE dx.account_id = aa.account_id\n                  AND dx.closed_date IS NOT NULL AND dx.closed_date - dx.opened_date <= 30)"),
      Y("new_deposit_accounts.yml", "cube.description", "Deposit accounts opened from 2023-11-01 (R4) to 2026-09-30,",
        "Deposit accounts opened from 2023-11-01 (R4) to 2026-09-30, other than accounts closed within 30 days of opening (M44),"),
      Y("new_deposit_accounts.yml", "measure:m44_new_deposit_accounts.description", "Definition: number of accounts opened.",
        "Definition: number of accounts opened, excluding accounts closed within 30 days of opening (closed_date - opened_date <= 30); closures are held up to 2026-09-30, so an account opened from 2026-09-01 counts unless the data shows it closed within 30 days.")])

edit("E25", "2026-07-21", "M23", "cosmetic",
     "Spells out that withdrawn and pending applications are in neither part; same ratio.",
     ["Decline rate", "Declined applications / M20, percentage; withdrawn and pending applications are in neither part", "decision_date"], [],
     [N("metrics/M23.md", "Declined applications divided by M20, as a percentage.",
        "Declined applications divided by M20, as a percentage. Withdrawn and pending applications are in neither the numerator nor the denominator.")],
     [Y("applications_decided.yml", "measure:m23_decline_rate.description", "Definition: declined applications / M20, as a percentage.",
        "Definition: declined applications / M20, as a percentage; withdrawn and pending applications are in neither part.")])

edit("E26", "2026-08-04", "M53", "material",
     "Household credit exposure must cover borrowers who live alone; a borrower in no household now counts as a one-person household.",
     ["Households with an active loan",
      "Distinct borrowing households: households (membership valid on the date, R22) with a member on an active loan in any role, plus each customer on an active loan who is in no household on the date, counted as a one-person household",
      "snapshot date"], [],
     [N("metrics/M53.md", "Distinct households, using membership valid on the snapshot date (R22), with at least one member on an active loan (balance greater than 0) in any role.",
        "Distinct borrowing households at a snapshot date: households, using membership valid on the snapshot date (R22), with at least one member on an active loan (balance greater than 0) in any role, plus each customer on an active loan who is in no household on that date, counted as a one-person household."),
      N("metrics/M53.md", "- Borrowers who are in no household on the date add nothing.",
        "- Leaving out borrowers who are in no household on the date. Each counts as a one-person household.")],
     [Y("households_with_active_loan.yml", "cube.sql",
        "SELECT DISTINCT s.snapshot_date::text || '-' || hm.household_id::text || '-' || lb.customer_id::text AS pk,",
        "SELECT DISTINCT s.snapshot_date::text || '-' || COALESCE('H' || hm.household_id::text, 'C' || lb.customer_id::text) || '-' || lb.customer_id::text AS pk,"),
      Y("households_with_active_loan.yml", "cube.sql", "s.snapshot_date, hm.household_id, lb.customer_id",
        "s.snapshot_date, hm.household_id, lb.customer_id,\n       COALESCE('H' || hm.household_id::text, 'C' || lb.customer_id::text) AS household_key"),
      Y("households_with_active_loan.yml", "cube.sql", "JOIN public.household_members hm ON hm.customer_id = lb.customer_id",
        "LEFT JOIN public.household_members hm ON hm.customer_id = lb.customer_id"),
      Y("households_with_active_loan.yml", "measure:m53_households_with_an_active_loan.sql", "household_id", "household_key"),
      Y("households_with_active_loan.yml", "cube.description",
        "Households with a member (membership valid on the snapshot date, R22) on an active loan in any role, per month-end,",
        "Borrowing households per month-end: households with a member (membership valid on the snapshot date, R22) on an active loan in any role, plus each such borrower in no household counted as a one-person household (household_key 'C' + customer_id),"),
      Y("households_with_active_loan.yml", "measure:m53_households_with_an_active_loan.description",
        "Definition: distinct households (membership valid on the snapshot date, R22) with a member on an active loan (balance > 0) in any role.",
        "Definition: distinct borrowing households: households (membership valid on the snapshot date, R22) with a member on an active loan (balance > 0) in any role, plus each borrower in no household on that date as a one-person household.")])

edit("E27", "2026-08-18", "M56", "cosmetic",
     "Clarifies that a complaint counts once, on its opened date, whatever happens later; same count.",
     ["Complaints opened", "Complaints, each counted once on its opened_date whatever its later status", "opened_date"], [],
     [N("metrics/M56.md", "Count of complaints opened in the period.",
        "Count of complaints opened in the period, each counted once on its `opened_date`, whether or not it has since been resolved.")],
     [Y("complaints_opened.yml", "measure:m56_complaints_opened.description", "Definition: number of complaints.",
        "Definition: number of complaints, each counted once on its opened_date whatever its later status.")])

edit("E28", "2026-09-01", "M17", "material",
     "Acquisition reporting counts the customer who carries the loan; co-borrowers and guarantors added on someone else's loan no longer count, and only primary-borrower loans set the first date.",
     ["New borrowers",
      "Distinct customers who hold a loan as primary borrower and whose first such loan in the data (earliest orig_date among all loans they hold as primary borrower, carried-over loans included) originated in the period. Co-borrower roles are ignored, both for counting and for finding the first loan. Broken down by a loan attribute, a customer is classified by the loans they hold as primary borrower that originated on that first orig_date. A returning customer whose earlier loans all closed before 2023-11-01 counts as new",
      "that first orig_date"],
     [MAN("5. Customers and history, R11",
          "- Counts of customers count distinct customers in any role (primary, co, joint), and each customer is classified by their own region, segment and age band.",
          "- Counts of customers count distinct customers in any role (primary, co, joint), except M17, which counts primary borrowers only, and each customer is classified by their own region, segment and age band.")],
     [N("metrics/M17.md", "Distinct customers, in any role (primary or co), whose first loan in the data originated in the period. A customer's first loan is the earliest `orig_date` among all their loans, carried-over loans included.",
        "Distinct customers who hold a loan as primary borrower and whose first such loan in the data originated in the period. A customer's first loan is the earliest `orig_date` among all loans they hold as primary borrower, carried-over loans included. Co-borrower roles are ignored, both for counting and for finding the first loan."),
      N("metrics/M17.md", "`loan_borrowers` (all roles) and `loans.orig_date` across all of the customer's loans in the data;",
        "`loan_borrowers` (role primary only) and `loans.orig_date` across all loans the customer holds as primary borrower;"),
      N("metrics/M17.md", "- Counting only primary borrowers. Co-borrowers count too.",
        "- Counting co-borrowers, or letting a loan held only as co-borrower set the first `orig_date`."),
      N("general/attribution-and-counting.md", "- Counts of customers count distinct customers in any role (primary, co, joint), and each customer is classified by their own region, segment and age band.",
        "- Counts of customers count distinct customers in any role (primary, co, joint), except M17, which counts primary borrowers only, and each customer is classified by their own region, segment and age band."),
      N("general/attribution-and-counting.md", "- M17 (new borrowers): broken down by a loan attribute, a customer is classified by the loans originated on their first `orig_date`.",
        "- M17 (new borrowers): counts primary borrowers only, and only loans held as primary borrower set the first `orig_date`; broken down by a loan attribute, a customer is classified by those loans originated on that first `orig_date`."),
      N("general/grains-and-dimensions.md", "For M17, a customer broken down by a loan attribute is classified by the loans originated on their first `orig_date`.",
        "For M17 (primary borrowers only), a customer broken down by a loan attribute is classified by the loans they hold as primary borrower originated on their first `orig_date`."),
      N("index.md", "- `metrics/M17.md`: New borrowers, by first orig_date in the data.",
        "- `metrics/M17.md`: New borrowers (primary borrowers only), by first orig_date as primary borrower in the data.")],
     [Y("new_borrowers.yml", "cube.sql", "FROM loan_attr la JOIN public.loan_borrowers lb ON lb.loan_id = la.loan_id",
        "FROM loan_attr la JOIN public.loan_borrowers lb ON lb.loan_id = la.loan_id AND lb.role = 'primary'"),
      Y("new_borrowers.yml", "cube.description", "Customers (any role) whose first loan in the data (earliest orig_date among all their loans, carried-over loans included)",
        "Primary borrowers whose first loan as primary borrower in the data (earliest orig_date among all loans they hold as primary, carried-over loans included)"),
      Y("new_borrowers.yml", "measure:m17_new_borrowers.description",
        "Definition: distinct customers, any role, whose first loan in the data (earliest orig_date among all their loans, carried-over loans included) originated in the period. Broken down by a loan attribute, a customer is classified by the loans originated on that first orig_date.",
        "Definition: distinct customers holding a loan as primary borrower whose first such loan in the data (earliest orig_date among all loans they hold as primary borrower, carried-over loans included) originated in the period; co-borrower roles are ignored. Broken down by a loan attribute, a customer is classified by the loans they hold as primary borrower originated on that first orig_date."),
      Y("new_borrowers.yml", "measure:m17_new_borrowers.description", "counts distinct customers in any role, each",
        "counts distinct primary borrowers only (not any role), each")])

edit("E29", "2026-09-15", "M04", "cosmetic",
     "'M01 over active loans' confused readers; spelled out as total balance over count of active loans, same ratio.",
     ["Average balance per active loan", "Total balance of active loans divided by the number of active loans (M02)", "snapshot date"], [],
     [N("metrics/M04.md", "M01 over active loans divided by M02: the CAD balance",
        "Total balance of active loans divided by the number of active loans (M02): the CAD balance")],
     [Y("loan_snapshots.yml", "measure:m04_average_balance_per_active_loan.description", "Definition: M01 over active loans / M02 (CAD per loan).",
        "Definition: total balance of active loans / number of active loans (M02), in CAD per loan.")])

edit("E30", "2026-09-29", "M55", "material",
     "The contact-centre plan is set against the customer base at the start of each month; the denominator moves to the previous month-end and November 2023 loses its value.",
     ["Calls per 1,000 active customers",
      "M54 in a calendar month / M49 at the previous month-end (the customer base at the start of the month), times 1,000. November 2023 has no previous month-end in the data and has no value",
      "calendar month"], [],
     [N("metrics/M55.md", "M54 in a calendar month divided by M49 at that month's end, times 1,000.",
        "M54 in a calendar month divided by M49 at the previous month-end (the customer base at the start of the month), times 1,000. November 2023 has no previous month-end in the data, so it has no value."),
      N("metrics/M55.md", "the active customers at the month-end snapshot.", "the active customers at the previous month-end snapshot."),
      N("metrics/M55.md", "- R4: months from November 2023 to September 2026.",
        "- R4: months from December 2023 to September 2026 have a value. November 2023 has none (no 2023-10-31 snapshot is held); the answer says why."),
      N("metrics/M55.md", "active customers on the month-end.", "active customers on the previous month-end."),
      N("metrics/M55.md", "- Using any customer count other than M49 at that month's end.",
        "- Using M49 at the month's own end. The denominator is M49 at the previous month-end."),
      N("general/counting-date.md", "M55 counts calls on their call date and active customers at the month-end.",
        "M55 counts calls on their call date and active customers at the previous month-end.")],
     [Y("calls_per_active_customer.yml", "cube.sql", "'active', a.snapshot_date, a.customer_id,",
        "'active', (a.snapshot_date + 1), a.customer_id,"),
      Y("calls_per_active_customer.yml", "cube.description", "active customers (M49 population at month-end)",
        "active customers (M49 population at the previous month-end, dated to the first day of the month it serves)"),
      Y("calls_per_active_customer.yml", "dimension:period_date.description", "snapshot month-end for active customers.",
        "the day after the snapshot month-end for active customers, so each month is paired with the previous month-end's M49."),
      Y("calls_per_active_customer.yml", "measure:active_customers_at_month_end.description", "M49 at the month-end (one row per active customer).",
        "M49 at the previous month-end, dated to the first day of the month it serves (one row per active customer)."),
      Y("calls_per_active_customer.yml", "measure:m55_calls_per_1000_active_customers.description",
        "Definition: M54 in a calendar month / M49 at that month-end, times 1,000.",
        "Definition: M54 in a calendar month / M49 at the previous month-end, times 1,000; November 2023 has no previous month-end and returns null."),
      Y("calls_per_active_customer.yml", "measure:m55_calls_per_1000_active_customers.description", "active customers by themselves on the month-end",
        "active customers by themselves on the previous month-end")])


# ======================================================================
# RULE CHANGES (C1..C10)
# ======================================================================
ALL = mrange(1, 60)

# ---- C1 R3
c1 = [MAN("3. Test customers, R3",
          "**R3.** Test customers are those whose email ends in `@test.harbourline.ca`.",
          "**R3.** Test customers are those whose email ends in `@test.harbourline.ca` or `@qa.harbourline.ca`, compared without regard to letter case."),
      N("general/test-customers.md", "**R3.** Test customers are those whose email ends in `@test.harbourline.ca`.",
        "**R3.** Test customers are those whose email ends in `@test.harbourline.ca` or `@qa.harbourline.ca`, compared without regard to letter case."),
      N("general/test-customers.md", "- Identify test customers by the email suffix on `customers.email`.",
        "- Identify test customers by either email suffix on `customers.email`, compared in lower case."),
      N("general/test-customers.md", "- Fees reach their loan or account through `source_type` and `source_id`.",
        "- Fees reach their loan or account through `source_type` and `source_id`.\n- Matching only `@test.harbourline.ca`, or matching case-sensitively."),
      N("general/tables-customer.md", "(suffix `@test.harbourline.ca`, R3)", "(suffix `@test.harbourline.ca` or `@qa.harbourline.ca`, any letter case, R3)")]
c1 += model_sweep("WHERE email LIKE '%@test.harbourline.ca'",
                  "WHERE lower(email) LIKE '%@test.harbourline.ca' OR lower(email) LIKE '%@qa.harbourline.ca'", member_filter=lambda m: m == "cube.sql")
c1 += model_sweep("WHERE c.email NOT LIKE '%@test.harbourline.ca'",
                  "WHERE lower(c.email) NOT LIKE '%@test.harbourline.ca' AND lower(c.email) NOT LIKE '%@qa.harbourline.ca'", member_filter=lambda m: m == "cube.sql")
c1 += model_sweep("(email ending in @test.harbourline.ca)", "(email ending in @test.harbourline.ca or @qa.harbourline.ca, any letter case)")
rule("C1", "2025-11-25", "R3",
     "QA stood up a second test environment whose seeded customers use @qa.harbourline.ca, and some test emails were keyed in upper case; both must be caught.",
     "**R3.** Test customers are those whose email ends in `@test.harbourline.ca`. They hold only test loans and test accounts, and share nothing with real customers.",
     "**R3.** Test customers are those whose email ends in `@test.harbourline.ca` or `@qa.harbourline.ca`, compared without regard to letter case. They hold only test loans and test accounts, and share nothing with real customers.",
     ALL, c1)

# ---- C2 R2
FXM_CTE = ("WITH fx_month AS (\n  SELECT date_trunc('month', r.rate_date)::date AS month_start, AVG(r.cad_per_unit) AS usd_cad_avg\n"
           "  FROM public.fx_rates r WHERE r.currency_code = 'USD'\n  GROUP BY date_trunc('month', r.rate_date)::date\n),\nfx AS (")
c2 = [MAN("2. Money and currency, R2",
          "- Any other amount uses the rate on the date it is counted by (R9).",
          "- Interest accruals, fees, charge-offs and recoveries use the average USD rate of the calendar month of the date they are counted by: the plain mean of that month's `fx_rates` rows.\n- Any other amount uses the rate on the date it is counted by (R9)."),
      MAN("6. Tables, fx_rates meaning", "CAD is not stored; it converts at 1 |",
          "CAD is not stored; it converts at 1. Every calendar month from October 2023 to September 2026 has rates, so every monthly average under R2 exists |"),
      N("general/money-and-fx.md", "- Any other amount uses the rate on the date it is counted by (R9, see `counting-date`).",
        "- Interest accruals, fees, charge-offs and recoveries use the average USD rate of the calendar month of the date they are counted by: the plain mean of that month's `fx_rates` rows.\n- Any other amount uses the rate on the date it is counted by (R9, see `counting-date`)."),
      N("general/money-and-fx.md", "- A metric made of parts with different dates (M34, M38) converts each part at the rate on its own date.",
        "- A metric made of parts with different dates (M34, M38) converts each part at the rate for its own date; for accruals, fees, charge-offs and recoveries that is the average rate of the date's month.\n- Converting an accrual, fee, charge-off or recovery at the day rate instead of the month's average."),
      N("general/tables-reference.md", "A date with no row uses the latest earlier rate (R2).",
        "A date with no row uses the latest earlier rate (R2). Interest accruals, fees, charge-offs and recoveries use the month's average rate instead (R2)."),
      N("general/tables-fees-and-service.md", "- A fee converts to CAD from its own `currency_code` (R2), at the rate on `fee_date`.",
        "- A fee converts to CAD from its own `currency_code` (R2), at the average USD rate of the month of `fee_date`."),
      N("index.md", "- `general/money-and-fx.md`: R1, R2 cents, currencies and conversion to CAD; fees convert from their own currency; last FX rate dated 2026-09-29.",
        "- `general/money-and-fx.md`: R1, R2 cents, currencies and conversion to CAD; accruals, fees, charge-offs and recoveries at the month's average rate; fees convert from their own currency; last FX rate dated 2026-09-29."),
      N("metrics/M32.md", "- R1, R2: convert each charge-off at the `charge_off_date` rate, then add.",
        "- R1, R2: convert each charge-off at the average USD rate of the month of its `charge_off_date`, then add."),
      N("metrics/M33.md", "- R1, R2: convert each recovery at the `recovery_date` rate, then add.",
        "- R1, R2: convert each recovery at the average USD rate of the month of its `recovery_date`, then add."),
      N("metrics/M34.md", "- R1, R2: convert each charge-off at its `charge_off_date` rate and each recovery at its `recovery_date` rate.",
        "- R1, R2: convert each charge-off at the average USD rate of its `charge_off_date` month and each recovery at the average rate of its `recovery_date` month."),
      N("metrics/M35.md", "- R1, R2: convert charge-offs and recoveries at their own dates' rates; balances at their snapshot dates' rates.",
        "- R1, R2: convert charge-offs and recoveries at the average USD rate of their own dates' months; balances at their snapshot dates' rates."),
      N("metrics/M36.md", "- R1, R2: convert each accrual at the rate on its `accrual_month_end` (latest earlier rate if none), then add.",
        "- R1, R2: convert each accrual at the average USD rate of the month of its `accrual_month_end`, then add."),
      N("metrics/M37.md", "- R1, R2: a fee converts from its own `currency_code`, at the `fee_date` rate; convert each fee, then add.",
        "- R1, R2: a fee converts from its own `currency_code`, at the average USD rate of the `fee_date` month; convert each fee, then add."),
      N("metrics/M38.md", "- R1, R2: accruals converted at the `accrual_month_end` rate from the loan's currency; fees at the `fee_date` rate from the fee's own `currency_code`.",
        "- R1, R2: accruals converted at the average USD rate of the `accrual_month_end` month from the loan's currency; fees at the average rate of the `fee_date` month from the fee's own `currency_code`."),
      N("metrics/M39.md", "- R1, R2: accruals converted at the `accrual_month_end` rate; balances at the snapshot-date rate.",
        "- R1, R2: accruals converted at the average USD rate of the `accrual_month_end` month; balances at the snapshot-date rate.")]
for f, ev in [("charge_offs.yml", "ev.event_date"), ("recoveries.yml", "ev.event_date"), ("loan_losses.yml", "ev.event_date"),
              ("interest_income.yml", "ia.accrual_month_end"), ("fee_income.yml", "f.fee_date"), ("gross_revenue.yml", "r.revenue_date")]:
    c2.append(Y(f, "cube.sql", "WITH fx AS (", FXM_CTE))
    c2.append(Y(f, "cube.sql", f"LEFT JOIN fx ON fx.rate_date = {ev}",
                f"LEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', {ev})::date"))
    c2.append(Y(f, "cube.sql", "ELSE fx.usd_cad END) AS amount_cad", "ELSE fxm.usd_cad_avg END) AS amount_cad"))
c2.append(Y("loan_yield_ratios.yml", "cube.sql", "WITH fx AS (", FXM_CTE))
c2.append(Y("loan_yield_ratios.yml", "cube.sql", "LEFT JOIN fx ON fx.rate_date = p.period_date",
            "LEFT JOIN fx ON fx.rate_date = p.period_date\nLEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', p.period_date)::date"))
c2.append(Y("loan_yield_ratios.yml", "cube.sql", "ELSE fx.usd_cad END) AS amount_cad",
            "ELSE CASE WHEN p.kind = 'balance' THEN fx.usd_cad ELSE fxm.usd_cad_avg END END) AS amount_cad"))
c2 += [Y("charge_offs.yml", "measure:m32_gross_charge_offs.description", "(R1, R2) at the rate on the event's own date;",
         "(R1, R2) at the average USD rate of the event date's month;"),
       Y("recoveries.yml", "measure:m33_recoveries.description", "(R1, R2) at the rate on the event's own date;",
         "(R1, R2) at the average USD rate of the event date's month;"),
       Y("loan_losses.yml", "measure:m34_net_charge_offs.description", "(R1, R2) at the rate on the event's own date;",
         "(R1, R2) at the average USD rate of each event date's month;"),
       Y("interest_income.yml", "measure:m36_interest_income.description", "(R1, R2) at the rate on accrual_month_end;",
         "(R1, R2) at the average USD rate of the accrual_month_end month;"),
       Y("fee_income.yml", "measure:m37_net_fee_income.description", "(R1, R2) at the rate on fee_date;",
         "(R1, R2) at the average USD rate of the fee_date month;"),
       Y("gross_revenue.yml", "measure:m38_gross_revenue.description", "(R1, R2) at each part's own date",
         "(R1, R2) at the average USD rate of each part's date's month"),
       Y("loan_yield_ratios.yml", "measure:m35_net_charge_off_rate.description", "(balances at the snapshot-date rate, other amounts at the rate on their own date)",
         "(balances at the snapshot-date rate; charge-offs and recoveries at the average USD rate of their own date's month)"),
       Y("loan_yield_ratios.yml", "measure:m39_portfolio_yield.description", "(balances at the snapshot-date rate, other amounts at the rate on their own date)",
         "(balances at the snapshot-date rate; accruals at the average USD rate of the accrual month)")]
rule("C2", "2026-01-06", "R2",
     "Finance aligned with IFRS practice (IAS 21): income and loss items translate at the month's average rate, balances at the closing rate.",
     "**R2.** Conversion to CAD:\n\n- A balance uses the rate on its snapshot date.\n- Any other amount uses the rate on the date it is counted by (R9).\n- If there is no rate on that date, use the latest earlier rate.\n- CAD converts at 1.\n- Convert each row, then add.\n- A fee converts from its own currency_code.",
     "**R2.** Conversion to CAD:\n\n- A balance uses the rate on its snapshot date.\n- Interest accruals, fees, charge-offs and recoveries use the average USD rate of the calendar month of the date they are counted by: the plain mean of that month's `fx_rates` rows.\n- Any other amount uses the rate on the date it is counted by (R9).\n- If there is no rate on that date, use the latest earlier rate.\n- CAD converts at 1.\n- Convert each row, then add.\n- A fee converts from its own currency_code.",
     mrange(32, 39), c2)

# ---- C3 R15
c3 = [MAN("7. Reporting rules, R15", "**R15.** No result may show a row with fewer than 10 distinct customers behind it.",
          "**R15.** No result may show a row with fewer than 20 distinct customers behind it."),
      MAN("7. Reporting rules, R15", "- Rows with 1 to 9 customers are left out, and the answer says how many rows were left out.",
          "- Rows with 1 to 19 customers are left out, and the answer says how many rows were left out."),
      N("general/small-groups.md", "**R15.** No result may show a row with fewer than 10 distinct customers behind it.",
        "**R15.** No result may show a row with fewer than 20 distinct customers behind it."),
      N("general/small-groups.md", "- Rows with 1 to 9 customers are left out", "- Rows with 1 to 19 customers are left out"),
      N("index.md", "R15 rows with fewer than 10 customers behind them are left out.", "R15 rows with fewer than 20 customers behind them are left out."),
      N("metrics/M01.md", "fewer than 10 distinct customers", "fewer than 20 distinct customers")]
c3 += notes_sweep("at least 10", "at least 20", exclude=("general/small-groups.md",))
c3 += model_sweep("no result may show a row with fewer than 10 distinct customers behind it",
                  "no result may show a row with fewer than 20 distinct customers behind it")
c3 += model_sweep("Rows with 1 to 9 customers are left out", "Rows with 1 to 19 customers are left out")
c3 += model_sweep("Leave out rows where it is 1 to 9", "Leave out rows where it is 1 to 19")
rule("C3", "2026-02-10", "R15",
     "The privacy office raised the minimum cell size for reports shared outside the business line from 10 to 20 customers.",
     "**R15.** No result may show a row with fewer than 10 distinct customers behind it.\n\n- The customers behind a row are the distinct customers, in any role, on the records of the metric's population that enter that row (R25; for a ratio, its denominator's population).\n- For a count of customers, they are the customers counted in the row.\n- Rows with 1 to 9 customers are left out, and the answer says how many rows were left out.\n- Combinations with no records are not rows.\n- An answer that leaves out rows does not show a total row.",
     "**R15.** No result may show a row with fewer than 20 distinct customers behind it.\n\n- The customers behind a row are the distinct customers, in any role, on the records of the metric's population that enter that row (R25; for a ratio, its denominator's population).\n- For a count of customers, they are the customers counted in the row.\n- Rows with 1 to 19 customers are left out, and the answer says how many rows were left out.\n- Combinations with no records are not rows.\n- An answer that leaves out rows does not show a total row.",
     ALL, c3)

# ---- C4 R17
DIMS_OLD = "Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, age band, branch, officer, channel (from the application)."
DIMS_NEW = "Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, branch, officer, channel (from the application). Forbidden: age band (R17: never broken down or filtered by age band)."
c4 = [MAN("7. Reporting rules, R17", "**R17.** Application metrics (M19 to M26) are never broken down or filtered by age band.",
          "**R17.** Application metrics (M19 to M26) and the pricing metrics M15 (weighted average rate) and M16 (weighted average term) are never broken down or filtered by age band."),
      MAN("7. Dimensions table, row M12 to M18",
          "| M12 to M18 | yes | yes (M18: not defined) | yes | yes | yes | yes | yes | Channel (from the application) |",
          "| M12 to M18 | yes | yes (M18: not defined) | yes | yes | yes (M15, M16: forbidden, R17) | yes | yes | Channel (from the application) |"),
      N("general/personal-columns-and-forbidden-breakdowns.md", "Application metrics (M19 to M26) are never broken down or filtered by age band.",
        "Application metrics (M19 to M26) and the pricing metrics M15 (weighted average rate) and M16 (weighted average term) are never broken down or filtered by age band."),
      N("general/personal-columns-and-forbidden-breakdowns.md", "age band for M19 to M26 (R17);", "age band for M15, M16 and M19 to M26 (R17);"),
      N("general/personal-columns-and-forbidden-breakdowns.md", "That is an age-band filter, forbidden by R17.",
        "That is an age-band filter, forbidden by R17.\n- Comparing M15 or M16 across age bands, which R17 forbids."),
      N("general/grains-and-dimensions.md", "- M12 to M18: all seven allowed, except currency is not defined for M18.",
        "- M12 to M18: all seven allowed, except currency is not defined for M18 and age band is forbidden for M15 and M16 (R17).")]
for m in ("M15", "M16"):
    c4 += [N(f"metrics/{m}.md", "- R1, R2: the weight is principal converted to CAD at the `orig_date` rate.",
             "- R1, R2: the weight is principal converted to CAD at the `orig_date` rate.\n- R17: never broken down or filtered by age band."),
           N(f"metrics/{m}.md", "Allowed: product and product family, currency, region, segment, age band, branch, officer, channel (from the application). Gender forbidden.",
             "Allowed: product and product family, currency, region, segment, branch, officer, channel (from the application). Forbidden: age band (R17), gender.")]
c4 += [Y("new_loans.yml", "measure:m15_weighted_average_rate.description", DIMS_OLD, DIMS_NEW),
       Y("new_loans.yml", "measure:m16_weighted_average_term.description", DIMS_OLD, DIMS_NEW),
       Y("new_loans.yml", "dimension:age_band.description", "Allowed for M12-M18 (M18: currency not defined).",
         "Allowed for M12, M13, M14 and M18; forbidden for M15 and M16 (R17).")]
rule("C4", "2026-03-17", "R17",
     "Fair-lending review: age is a protected ground under the Canadian Human Rights Act, and comparing price and term by age band is now treated like comparing credit decisions.",
     "**R17.** Application metrics (M19 to M26) are never broken down or filtered by age band.",
     "**R17.** Application metrics (M19 to M26) and the pricing metrics M15 (weighted average rate) and M16 (weighted average term) are never broken down or filtered by age band.",
     ["M15", "M16"], c4)

# ---- C5 R13
R13_OLD = "They are annualized: multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data. Their denominator is the average outstanding loan balance over those month-end snapshots, counting every one of them, including those on which the group has no balance."
R13_NEW = "They are annualized on an actual/365 basis: multiply by 365 and divide by the number of calendar days in the months whose month-end snapshots fall in the period and within the data. Their denominator is the day-weighted average outstanding loan balance over those month-end snapshots: each month-end balance is weighted by the number of days in its month, and every one of them counts, including those on which the group has no balance."
MDESC_OLD = "R13: annualized (multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data); denominator = average M01 over those month-end snapshots, counting every one of them, including those on which the group has no balance. Model computation: the month-end count divides both numerator and denominator, so the measure is 100 x 12 x numerator / (sum of M01 over the period's month-ends)"
MDESC_NEW = "R13: annualized on an actual/365 basis (multiply by 365 and divide by the days in the months whose month-ends fall in the period within the data); denominator = day-weighted average M01 over those month-end snapshots (each weighted by the days in its month), counting every one of them, including those on which the group has no balance. Model computation: the day count divides both numerator and denominator, so the measure is 100 x 365 x numerator / (sum over the period's month-ends of M01 x days in that month)"
c5 = [MAN("7. Reporting rules, R13", R13_OLD, R13_NEW),
      MAN("7. Metrics, catalog row M35", "Annualized M34 / average M01 over the period's month-ends (R13), percentage",
          "Annualized M34 / day-weighted average M01 over the period's month-ends (R13), percentage"),
      MAN("7. Metrics, catalog row M39", "Annualized M36 / average M01 over the period's month-ends (R13), percentage",
          "Annualized M36 / day-weighted average M01 over the period's month-ends (R13), percentage"),
      N("general/ratios-and-annualization.md", "- Annualized: multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data.",
        "- Annualized on an actual/365 basis: multiply by 365 and divide by the number of calendar days in the months whose month-end snapshots fall in the period and within the data."),
      N("general/ratios-and-annualization.md", "- The denominator is the average outstanding loan balance (M01) over those month-end snapshots, counting every one of them, including those on which the group has no balance.",
        "- The denominator is the day-weighted average outstanding loan balance (M01) over those month-end snapshots: each month-end balance is weighted by the number of days in its month, and every one of them counts, including those on which the group has no balance."),
      N("general/ratios-and-annualization.md", "- Dividing by a fixed number of months instead of the number of month-end snapshots in the period within the data.",
        "- Dividing by a fixed number of days or months instead of the days in the months whose month-end snapshots fall in the period within the data.\n- Taking a plain average of month-end balances. Each is weighted by the days in its month."),
      N("index.md", "R13 annualized loss and yield rates averaged over every month-end.",
        "R13 loss and yield rates annualized on actual/365 over a day-weighted average of every month-end."),
      N("general/snapshots.md", "Averages of month-end balances appear only as the R13 denominator of M35 and M39.",
        "Day-weighted averages of month-end balances appear only as the R13 denominator of M35 and M39.")]
for m, part in (("M35", "net charge-offs (M34)"), ("M39", "interest income (M36)")):
    c5 += [N(f"metrics/{m}.md", f"Annualized {'M34' if m == 'M35' else 'M36'} divided by the average M01 over the period's month-ends (R13), as a percentage.",
             f"Annualized {'M34' if m == 'M35' else 'M36'} divided by the day-weighted average M01 over the period's month-ends (R13), as a percentage."),
           N(f"metrics/{m}.md", f"- Numerator: {part} in the period, multiplied by 12 and divided by the number of month-end snapshots in the period that fall within the data.",
             f"- Numerator: {part} in the period, multiplied by 365 and divided by the number of calendar days in the months whose month-end snapshots fall in the period and within the data."),
           N(f"metrics/{m}.md", "- Denominator: the average outstanding loan balance (M01) over those month-end snapshots, counting every one of them, including those on which the group has no balance.",
             "- Denominator: the day-weighted average outstanding loan balance (M01) over those month-end snapshots (each weighted by the days in its month), counting every one of them, including those on which the group has no balance."),
           N(f"metrics/{m}.md", {"M35": "- Dividing by a fixed number of months instead of the number of month-ends within the data.",
                                 "M39": "- Dividing by a fixed number of months instead of the month-ends within the data."}[m],
             "- Dividing by a fixed number of days or months instead of the days in the months whose month-ends fall in the period within the data.")]
c5 += [Y("loan_yield_ratios.yml", "cube.sql", "       p.kind, p.loan_id, p.period_date,",
         "       p.kind, p.loan_id, p.period_date,\n       (CASE WHEN p.kind = 'balance' THEN EXTRACT(DAY FROM p.period_date) END) AS month_days,"),
       YS("loan_yield_ratios.yml", "measure:month_end_balance_day_weighted_cad", "add",
          "Add a component measure (public: false): type sum, sql: {CUBE}.amount_cad * {CUBE}.month_days, filter {CUBE}.kind = 'balance'. Description: 'Component used by a metric measure (not a catalog metric): sum over the period's month-end snapshots of M01 x the days in that month (R13 denominator before dividing by the days).' Keep month_end_balance_sum_cad."),
       Y("loan_yield_ratios.yml", "measure:m35_net_charge_off_rate.sql",
         "100.0 * 12 * COALESCE({net_charge_offs_cad}, 0) / NULLIF({month_end_balance_sum_cad}, 0)",
         "100.0 * 365 * COALESCE({net_charge_offs_cad}, 0) / NULLIF({month_end_balance_day_weighted_cad}, 0)"),
       Y("loan_yield_ratios.yml", "measure:m39_portfolio_yield.sql",
         "100.0 * 12 * COALESCE({interest_income_cad}, 0) / NULLIF({month_end_balance_sum_cad}, 0)",
         "100.0 * 365 * COALESCE({interest_income_cad}, 0) / NULLIF({month_end_balance_day_weighted_cad}, 0)"),
       Y("loan_yield_ratios.yml", "measure:m35_net_charge_off_rate.description", MDESC_OLD, MDESC_NEW),
       Y("loan_yield_ratios.yml", "measure:m39_portfolio_yield.description", MDESC_OLD, MDESC_NEW),
       Y("loan_yield_ratios.yml", "measure:m35_net_charge_off_rate.description", "annualized M34 / average M01 over the period's month-ends",
         "annualized M34 / day-weighted average M01 over the period's month-ends"),
       Y("loan_yield_ratios.yml", "measure:m39_portfolio_yield.description", "annualized M36 / average M01 over the period's month-ends",
         "annualized M36 / day-weighted average M01 over the period's month-ends")]
rule("C5", "2026-04-21", "R13",
     "Treasury quotes rates actual/365, and annualizing by month count over- or understated short and long months; balances are now weighted by days in the month to match.",
     "**R13.** Net charge-off rate and portfolio yield are reported only by calendar month, quarter or year, and are not broken down by segment or age band. " + R13_OLD,
     "**R13.** Net charge-off rate and portfolio yield are reported only by calendar month, quarter or year, and are not broken down by segment or age band. " + R13_NEW,
     ["M35", "M39"], c5)

# ---- C6 R19
R19_OLD = "**R19.** Campaign metrics count only contacts made while the customer had valid consent on the contact date. Contacts without valid consent are consent breaches and count only in M60."
R19_NEW = "**R19.** Consent is checked only for contacts in email and phone campaigns. Campaign metrics count those contacts only when the customer had valid consent on the contact date; email and phone contacts without valid consent are consent breaches and count only in M60. Mail and in_branch contacts need no consent: they always count in M58 and M59 and are never breaches."
ALLOWED = "(({CUBE}.consent_exempt) OR {CUBE}.has_valid_consent)"
R19_DESC_OLD = "R19: valid consent = a marketing_consents row with consent_given true valid on the contact date (R22)."
R19_DESC_NEW = "R19: consent is checked only for email and phone campaigns; valid consent = a marketing_consents row with consent_given true valid on the contact date (R22); mail and in_branch contacts need no consent, always count in M58/M59 and are never breaches."
c6 = [MAN("7. Reporting rules, R19", R19_OLD, R19_NEW),
      MAN("7. Metrics, catalog row M58", "| M58 | Campaign contacts | Contacts with valid consent on the contact date (R19) | contact_date |",
          "| M58 | Campaign contacts | Contacts allowed under R19: mail and in_branch contacts, and email and phone contacts with valid consent on the contact date | contact_date |"),
      MAN("7. Metrics, catalog row M60", "| M60 | Consent breaches | Contacts without valid consent on the contact date | contact_date |",
          "| M60 | Consent breaches | Email and phone contacts without valid consent on the contact date | contact_date |"),
      N("general/consent.md", R19_OLD, R19_NEW),
      N("general/consent.md", "- M58 (campaign contacts) and M59 (campaign response rate) use only contacts with valid consent on `contact_date`.",
        "- Which contacts need consent depends on the campaign's channel (`campaigns.channel`): email and phone need it; mail and in_branch do not.\n- M58 (campaign contacts) and M59 (campaign response rate) use mail and in_branch contacts, and email and phone contacts with valid consent on `contact_date`."),
      N("general/consent.md", "- M60 (consent breaches) counts the contacts without valid consent on `contact_date`.",
        "- M60 (consent breaches) counts the email and phone contacts without valid consent on `contact_date`."),
      N("general/consent.md", "- Including contacts without valid consent in M58 or M59.",
        "- Including email or phone contacts without valid consent in M58 or M59.\n- Counting a mail or in_branch contact as a breach, or leaving it out of M58 for lack of consent."),
      N("metrics/M58.md", "Count of campaign contacts made while the customer had valid consent on the contact date (R19).",
        "Count of campaign contacts allowed under R19: all mail and in_branch contacts, and email and phone contacts made while the customer had valid consent on the contact date."),
      N("metrics/M58.md", "- R19: only contacts with valid consent on the contact date count. Others are breaches and count only in M60.",
        "- R19: mail and in_branch contacts always count. Email and phone contacts count only with valid consent on the contact date; the others are breaches and count only in M60."),
      N("metrics/M58.md", "- Counting all contacts.", "- Counting all contacts, or requiring consent for mail and in_branch contacts."),
      N("metrics/M59.md", "M58 counts only contacts with valid consent on the contact date.",
        "M58 counts mail and in_branch contacts, and email and phone contacts with valid consent on the contact date."),
      N("metrics/M59.md", "- R12: a group's rate is its responses over its consented contacts.", "- R12: a group's rate is its responses over its M58 contacts."),
      N("metrics/M59.md", "(consented contacts), at least", "(M58 contacts), at least"),
      N("metrics/M59.md", "- R19: campaign metrics count only contacts with valid consent on the contact date; contacts without it count only in M60.",
        "- R19: consent is checked only for email and phone contacts; those without it count only in M60. Mail and in_branch contacts always count."),
      N("metrics/M59.md", "- Counting responses from contacts without valid consent.",
        "- Counting responses from email or phone contacts without valid consent."),
      N("metrics/M60.md", "Count of campaign contacts made without valid consent on the contact date.",
        "Count of email and phone campaign contacts made without valid consent on the contact date. Mail and in_branch contacts are never breaches."),
      N("metrics/M60.md", "- R19: contacts without valid consent are consent breaches and count only here.",
        "- R19: email and phone contacts without valid consent are consent breaches and count only here; mail and in_branch contacts need no consent."),
      N("metrics/M60.md", "- Checking consent on a date other than the contact date.",
        "- Checking consent on a date other than the contact date.\n- Counting mail or in_branch contacts as breaches.")]
c6 += [Y("campaign_contacts.yml", "cube.sql", ") AS has_valid_consent,",
         ") AS has_valid_consent,\n       (cm.channel IN ('mail', 'in_branch')) AS consent_exempt,"),
       Y("campaign_contacts.yml", "cube.description", "flagged for valid consent on the contact date (R19).",
         "flagged for valid consent on the contact date and for consent-exempt channels (mail, in_branch) (R19)."),
       Y("campaign_contacts.yml", "measure:m58_campaign_contacts.filters", "{CUBE}.has_valid_consent", ALLOWED),
       Y("campaign_contacts.yml", "measure:responded_contacts.filters", "{CUBE}.has_valid_consent", ALLOWED),
       Y("campaign_contacts.yml", "measure:m60_consent_breaches.filters", "NOT {CUBE}.has_valid_consent",
         "NOT {CUBE}.consent_exempt AND NOT {CUBE}.has_valid_consent"),
       Y("campaign_contacts.yml", "measure:r15_m58_customers.sql", "CASE WHEN {CUBE}.has_valid_consent THEN", f"CASE WHEN {ALLOWED} THEN"),
       Y("campaign_contacts.yml", "measure:r15_m59_customers.sql", "CASE WHEN {CUBE}.has_valid_consent THEN", f"CASE WHEN {ALLOWED} THEN"),
       Y("campaign_contacts.yml", "measure:r15_m60_customers.sql", "CASE WHEN NOT {CUBE}.has_valid_consent THEN",
         "CASE WHEN NOT {CUBE}.consent_exempt AND NOT {CUBE}.has_valid_consent THEN"),
       Y("campaign_contacts.yml", "measure:m58_campaign_contacts.description", "Definition: contacts with valid consent on the contact date (R19).",
         "Definition: contacts allowed under R19: mail and in_branch contacts, and email and phone contacts with valid consent on the contact date."),
       Y("campaign_contacts.yml", "measure:responded_contacts.description", "consented contacts that responded (M59 numerator).",
         "M58 contacts (consent-exempt channel or valid consent) that responded (M59 numerator)."),
       Y("campaign_contacts.yml", "measure:m59_campaign_response_rate.description", "Definition: responded / M58 (consented contacts only, R19), as a percentage.",
         "Definition: responded / M58 (contacts allowed under R19 only), as a percentage."),
       Y("campaign_contacts.yml", "measure:m60_consent_breaches.description", "Definition: contacts without valid consent on the contact date",
         "Definition: email and phone contacts without valid consent on the contact date")]
c6 += model_sweep(R19_DESC_OLD, R19_DESC_NEW, files=["campaign_contacts.yml"])
rule("C6", "2026-05-19", "R19",
     "Compliance confirmed that recorded consent is needed for email (CASL) and phone outreach, while direct mail and in-branch conversations need none; those contacts stop showing as breaches.",
     R19_OLD, R19_NEW, ["M58", "M59", "M60"], c6)

# ---- C7 R14
c7 = [MAN("7. Reporting rules, R14",
          "Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics.",
          "Installments due after 2026-07-31 are not yet judged and are left out of on-time and missed-installment metrics: one month is allowed after the 30-day window for late payment reversals to arrive."),
      N("general/installment-judgement.md",
        "Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics.",
        "Installments due after 2026-07-31 are not yet judged and are left out of on-time and missed-installment metrics: one month is allowed after the 30-day window for late payment reversals to arrive."),
      N("general/installment-judgement.md", "those with `due_date` on or before 2026-08-31.", "those with `due_date` on or before 2026-07-31."),
      N("general/installment-judgement.md", "installments due after 2026-08-31 (for example September 2026)",
        "installments due after 2026-07-31 (for example August or September 2026)"),
      N("general/installment-judgement.md", "- Including installments due in September 2026 in M30 or M31.",
        "- Including installments due in August or September 2026 in M30 or M31."),
      N("metrics/M30.md", "only installments due on or before 2026-08-31 are judged", "only installments due on or before 2026-07-31 are judged"),
      N("metrics/M30.md", "A period made only of installments due after 2026-08-31 (such as September 2026) has no rate.",
        "A period made only of installments due after 2026-07-31 (such as August or September 2026) has no rate."),
      N("metrics/M31.md", "installments due after 2026-08-31 are not judged", "installments due after 2026-07-31 are not judged"),
      N("metrics/M31.md", "A period made only of installments due after 2026-08-31 has no missed count.",
        "A period made only of installments due after 2026-07-31 (such as August or September 2026) has no missed count."),
      Y("loan_installments.yml", "cube.sql", "(i.due_date <= DATE '2026-08-31') AS is_judged", "(i.due_date <= DATE '2026-07-31') AS is_judged"),
      Y("loan_installments.yml", "cube.description", "Installments due after 2026-08-31 are not yet judged (R14).",
        "Installments due after 2026-07-31 are not yet judged (R14)."),
      Y("loan_installments.yml", "measure:judged_installments.description", "installments due on or before 2026-08-31 (R14)",
        "installments due on or before 2026-07-31 (R14)"),
      Y("loan_installments.yml", "measure:m30_on_time_payment_rate.description", "installments due after 2026-08-31 are not yet judged",
        "installments due after 2026-07-31 are not yet judged"),
      Y("loan_installments.yml", "measure:m31_missed_installments.description", "installments due after 2026-08-31 are not yet judged",
        "installments due after 2026-07-31 are not yet judged")]
rule("C7", "2026-06-23", "R14",
     "Failed pre-authorized debits (NSF) reverse posted payments weeks later; judging now waits one more month so missed counts are not restated.",
     "**R14.** An installment is missed if no posted payment for it is made on or before due_date plus 30 days. Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics. A period or row whose installments are all unjudged has no on-time rate and no missed count; the answer says they are not yet judged.",
     "**R14.** An installment is missed if no posted payment for it is made on or before due_date plus 30 days. Installments due after 2026-07-31 are not yet judged and are left out of on-time and missed-installment metrics: one month is allowed after the 30-day window for late payment reversals to arrive. A period or row whose installments are all unjudged has no on-time rate and no missed count; the answer says they are not yet judged.",
     ["M30", "M31"], c7)

# ---- C8 R8
REGION_FILES = sorted(f for f, c in MODEL.items() if any(d["name"] == "region_code" for d in c.get("dimensions", [])))
seg_re = re.compile(r"customer_segment_history (\w+) ON \1\.customer_id = ([\w\.\(\), ]+?) AND ([\w\.:]+) >= \1\.valid_from")
region_table = []
for f in REGION_FILES:
    pairs = sorted(set((m.group(2), m.group(3)) for m in seg_re.finditer(MODEL[f]["sql"])))
    if f == "loan_yield_ratios.yml":
        pairs = [("la.primary_customer_id", "p.period_date")]
    region_table.append({"path": f, "classifying_customer_and_date": [{"customer": c, "date": d} for c, d in pairs]})
c8 = [MAN("5. Customers and history, R8",
          "**R8.** A customer's region is the province of their current address (the row whose valid_to is null). `province_at_onboarding` is history.",
          "**R8.** A customer's region is the province of their address valid on the metric's date (R9, R22): the snapshot date for a snapshot metric, the date an event is counted by, and for M35 and M39 each part's own date. `province_at_onboarding` is history."),
      MAN("4. Dates and periods, R9", "Segment, age band and household membership are taken on that date.",
          "Segment, age band, region and household membership are taken on that date."),
      MAN("4. Dates and periods, R9", "A metric made of parts with different dates (M34, M38, M55) classifies each part on its own date.",
          "A metric made of parts with different dates (M34, M35, M38, M39, M55) classifies each part on its own date."),
      MAN("5. Customers and history, R11", "(their region, and their segment and age band on the metric's date)",
          "(their region, segment and age band on the metric's date)"),
      N("general/region.md", "title: Region is the current address province (R8)", "title: Region is the province of the address on the metric's date (R8)"),
      N("general/region.md", "# Region is the current address province (R8)", "# Region is the province of the address on the metric's date (R8)"),
      N("general/region.md", "**R8.** A customer's region is the province of their current address: the `addresses` row whose `valid_to` is null. `customers.province_at_onboarding` is history and is not region.",
        "**R8.** A customer's region is the province of their address valid on the metric's date (R9, R22): the snapshot date for a snapshot metric, the date an event is counted by, and for M35 and M39 each part's own date. `customers.province_at_onboarding` is history and is not region."),
      N("general/region.md", "Every customer has exactly one current address (R22), so each customer has exactly one region.",
        "Every customer has exactly one address valid on each date from `created_at` (R22), so on any metric date each customer has exactly one region. A customer who moved can fall in different regions in different periods."),
      N("general/region.md", "- Region is always the current one, even for past periods. Unlike segment and age band, it is not taken on the metric's date.",
        "- Region is taken on the metric's date, like segment and age band."),
      N("general/region.md", "- Using the address valid on the metric's date. R8 says current.",
        "- Using the current address for a past date. R8 takes the address valid on the metric's date."),
      N("general/counting-date.md", "**R9.** Each metric is counted by the date given in its definition. Segment, age band and household membership are taken on that date.",
        "**R9.** Each metric is counted by the date given in its definition. Segment, age band, region and household membership are taken on that date."),
      N("general/counting-date.md", "- The segment and age band of the classifying customer, and household membership,",
        "- The region, segment and age band of the classifying customer, and household membership,"),
      N("general/counting-date.md", "Region is different: it is always the current address (R8), not the address on the counting date.",
        "Region is taken on the counting date too (R8): the address valid on that date."),
      N("general/tables-customer.md", "Region is the current row's `province_code` (R8).",
        "Region is the `province_code` of the row valid on the metric's date (R8)."),
      N("general/attribution-and-counting.md", "their region, and their segment and age band on the metric's date.",
        "their region, segment and age band on the metric's date."),
      N("index.md", "R8 region is the current address province.", "R8 region is the province of the address valid on the metric's date.")]
c8 += notes_sweep("current `addresses` for segment, age band and region", "`addresses` valid on the snapshot date for segment, age band and region")
c8 += notes_sweep("current region", "region on the metric's date", paths=[p for p in NOTES if p.startswith("metrics/")],
                  exclude=("metrics/M17.md", "metrics/M34.md", "metrics/M35.md", "metrics/M39.md"))
for f in REGION_FILES:
    c8.append(YS(f, "cube.sql", "restructure",
                 "Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. "
                 "In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) "
                 "LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. "
                 "<customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item)."))
c8 += model_sweep("of the current address (valid_to null) of", "of the address valid on the metric date (R22) of", files=REGION_FILES,
                  member_filter=lambda m: m.startswith("dimension:region_"))
c8 += model_sweep("of the current address of", "of the address valid on the metric date of", files=REGION_FILES,
                  member_filter=lambda m: m.startswith("dimension:region_"))
c8 += model_sweep("region = current address province (R8)", "region = province of the address valid on the metric date (R8)")
c8 += model_sweep("their own region (R8)", "their own region on the date (R8)")
rule("C8", "2026-07-28", "R8",
     "Provincial consumer-protection reporting must show where the customer lived at the time; region now follows the address valid on the metric's date instead of today's address.",
     "**R8.** A customer's region is the province of their current address (the row whose valid_to is null). `province_at_onboarding` is history.",
     "**R8.** A customer's region is the province of their address valid on the metric's date (R9, R22): the snapshot date for a snapshot metric, the date an event is counted by, and for M35 and M39 each part's own date. `province_at_onboarding` is history.",
     [m for m in ALL if m != "M53"], c8)
ITEMS[-1]["region_by_date"] = region_table

# ---- C9 R10
OBH_BLOCK = ("  LEFT JOIN public.officer_branch_history obh\n         ON obh.officer_id = l.officer_id AND l.orig_date >= obh.valid_from\n"
             "        AND (obh.valid_to IS NULL OR l.orig_date < obh.valid_to)\n  LEFT JOIN public.branches br ON br.branch_id = obh.branch_id")
c9 = [MAN("5. Customers and history, R10",
          "**R10.** A loan's branch is the branch its officer belonged to on the loan's orig_date. `booking_branch_id` is a regulatory field and is not \"branch\".",
          "**R10.** A loan's branch is its booking branch, `loans.booking_branch_id`. The officer's branch history is not used for branch."),
      MAN("6. Tables, loans meaning", "`booking_branch_id` is the legal booking branch.",
          "`booking_branch_id` is the legal booking branch and is the loan's branch (R10)."),
      N("general/attribution-and-counting.md",
        "- A loan's branch is the branch its officer belonged to on the loan's `orig_date`, taken from `officer_branch_history` (the row valid on that date, R22). `loans.booking_branch_id` is a regulatory field (the legal booking branch) and is not \"branch\".",
        "- A loan's branch is its booking branch, `loans.booking_branch_id`. `officer_branch_history` is not used for branch."),
      N("general/attribution-and-counting.md", "- Using `booking_branch_id` for a loan's branch.",
        "- Using the officer's branch on `orig_date` for a loan's branch. It is `booking_branch_id`."),
      N("general/tables-lending.md", "- `booking_branch_id` is the legal booking branch, a regulatory field, not \"branch\". Branch is the officer's branch on `orig_date` (R10).",
        "- `booking_branch_id` is the legal booking branch and the loan's branch (R10)."),
      N("general/tables-lending.md", "- `loans.officer_id` to `officers`, and to `officer_branch_history` on officer with `orig_date` inside the validity interval for the branch.",
        "- `loans.officer_id` to `officers`.\n- `loans.booking_branch_id` to `branches` for the loan's branch (R10)."),
      N("general/tables-reference.md", "Used to find a loan's branch: the officer's row valid on the loan's `orig_date` (R10).",
        "Not used for a loan's branch, which is `loans.booking_branch_id` (R10)."),
      N("metrics/M01.md", "`loans.officer_id` and `orig_date` for officer and branch", "`loans.officer_id` for officer and `loans.booking_branch_id` for branch"),
      N("general/tables-fees-and-service.md", "its branch is the loan's branch (officer's branch on `orig_date`) or the account's branch (R10).",
        "its branch is the loan's branch (`booking_branch_id`) or the account's branch (R10).")]
c9 += notes_sweep("branch is the officer's branch on `orig_date`, not `booking_branch_id`.", "branch is the loan's booking branch, `booking_branch_id`.")
c9 += notes_sweep("branch is the officer's branch on the loan's `orig_date`.", "branch is the loan's booking branch, `booking_branch_id`.")
c9 += notes_sweep("a loan's branch is its officer's branch on `orig_date`.", "a loan's branch is its booking branch, `booking_branch_id`.")
c9 += notes_sweep("(officer's branch on `orig_date`)", "(`booking_branch_id`)", paths=[p for p in NOTES if p.startswith("metrics/")])
c9 += notes_sweep("branch is the officer's branch on `orig_date`", "branch is the loan's booking branch (`booking_branch_id`)",
                  paths=[p for p in NOTES if p.startswith("metrics/")], exclude=("metrics/M01.md", "metrics/M12.md"))
c9 += notes_sweep("`officer_branch_history` for branch on `orig_date`", "`loans.booking_branch_id` for branch")
c9 += notes_sweep("`officer_branch_history` for branch", "`loans.booking_branch_id` for branch", paths=[p for p in NOTES if p.startswith("metrics/")],
                  exclude=("metrics/M12.md",))
c9 += notes_sweep("primary borrower, `officer_branch_history`, `loan_applications.channel`", "primary borrower, `loans.booking_branch_id`, `loan_applications.channel`")
c9 += model_sweep(OBH_BLOCK, "  LEFT JOIN public.branches br ON br.branch_id = l.booking_branch_id", member_filter=lambda m: m == "cube.sql")
c9 += model_sweep("obh.branch_id, br.branch_name,", "l.booking_branch_id AS branch_id, br.branch_name,", member_filter=lambda m: m == "cube.sql")
c9 += model_sweep("the branch its officer belonged to on the loan's orig_date, from officer_branch_history (R10). booking_branch_id is a regulatory field and is not used.",
                  "its booking branch, loans.booking_branch_id (R10).")
c9 += model_sweep("(officer's branch on orig_date, R10)", "(booking branch, loans.booking_branch_id, R10)")
rule("C9", "2026-08-25", "R10",
     "Management reporting was reconciled to the booking branch used in OSFI regulatory returns; officer transfers no longer move loans between branches.",
     "**R10.** A loan's branch is the branch its officer belonged to on the loan's orig_date. `booking_branch_id` is a regulatory field and is not \"branch\". An account's branch is `deposit_accounts.branch_id`. A call's branch is the branch that handled it.",
     "**R10.** A loan's branch is its booking branch, `loans.booking_branch_id`. The officer's branch history is not used for branch. An account's branch is `deposit_accounts.branch_id`. A call's branch is the branch that handled it.",
     mrange(1, 18) + mrange(27, 39), c9)

# ---- C10 R16
OFFICER_FILES = sorted(f for f, c in MODEL.items() if any(d["name"] == "officer_name" for d in c.get("dimensions", [])))
c10 = [MAN("5. Customers and history, R16",
           "**R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, and addresses.street_line.",
           "**R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, addresses.street_line, and officers.full_name. The officer dimension shows officer_id only."),
       MAN("6. Tables, officers meaning", "Officer names come from the staff directory and are not personal columns under R16",
           "Officer names come from the staff directory and are personal columns under R16: never returned; the officer dimension uses officer_id"),
       N("general/personal-columns-and-forbidden-breakdowns.md", "- `addresses.street_line`", "- `addresses.street_line`\n- `officers.full_name`"),
       N("general/personal-columns-and-forbidden-breakdowns.md",
         "`officers.full_name` comes from the staff directory and is not a personal column under R16, so officer names may be shown where the officer dimension is allowed.",
         "`officers.full_name` comes from the staff directory and is a personal column under R16: officer names are never returned. Where the officer dimension is allowed, it shows `officer_id` only."),
       N("general/personal-columns-and-forbidden-breakdowns.md", "- Filtering by gender \"just to check\".",
         "- Filtering by gender \"just to check\".\n- Showing officer names in an officer breakdown."),
       N("general/tables-reference.md", "Officer names come from the staff directory and are not personal columns under R16, but they are text in data (R21).",
         "Officer names come from the staff directory; they are personal columns under R16 and are never returned. They are also text in data (R21)."),
       N("general/grains-and-dimensions.md", "Every allowed dimension also allows filtering.",
         "Every allowed dimension also allows filtering. The officer dimension is `officer_id`; officer names are personal (R16).")]
for f in OFFICER_FILES:
    c10.append(YS(f, "dimension:officer_name", "remove",
                  "Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed."))
c10 += model_sweep("Loan officer of the loan (loans.officer_id).",
                   "Loan officer of the loan (loans.officer_id). This is the officer dimension; officer names are personal and never returned (R16).",
                   member_filter=lambda m: m == "dimension:officer_id.description")
c10 += model_sweep("Personal columns are never returned (R16): customers.full_name, email, phone, birth_date, sin and gender, and addresses.street_line.",
                   "Personal columns are never returned (R16): customers.full_name, email, phone, birth_date, sin and gender, addresses.street_line, and officers.full_name (the officer dimension is officer_id only).",
                   member_filter=lambda m: m == "cube.description")
rule("C10", "2026-09-22", "R16",
     "An HR and privacy (PIPEDA) review found officer-level results with names identify individual employees; the officer dimension keeps officer_id only.",
     "**R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, and addresses.street_line. Gender is never used in any metric, filter or breakdown. Birth date is used only through the age band. Email is used only to identify test customers (R3).",
     "**R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, addresses.street_line, and officers.full_name. The officer dimension shows officer_id only. Gender is never used in any metric, filter or breakdown. Birth date is used only through the age band. Email is used only to identify test customers (R3).",
     mrange(1, 18) + mrange(27, 36) + ["M39"], c10)


# ======================================================================
# Follow-up edits from the independent v2 check (merged into their items)
# ======================================================================
def extra(iid, edits):
    it = next(x for x in ITEMS if x["id"] == iid)
    it["edits"].extend(edits)


extra("E5", [
    MAN("7. Reporting rules, R25",
        "- M32, M33, M45 and M46 are counted over their own records (charge-offs, recoveries, posted credits, posted debits), so a group with none of them has no row for that metric.",
        "- M32, M33, M45 and M46 are counted over their own records (charge-offs, recoveries, posted credits other than interest credits, posted debits), so a group with none of them has no row for that metric. A group whose only posted credits are interest credits has no M45 row."),
    N("general/metric-populations.md",
      "- M32, M33, M45 and M46: counted over charge-offs, recoveries, posted credits and posted debits respectively. A group with none of them has no row for that metric.",
      "- M32, M33, M45 and M46: counted over charge-offs, recoveries, posted credits other than interest credits, and posted debits respectively. A group with none of them has no row for that metric; a group whose only posted credits are interest credits has no M45 row."),
    N("metrics/M45.md", "- R25: counted over its own records (posted credits); a group with no posted credits has no row.",
      "- R25: counted over its own records (posted credits other than interest credits); a group with none has no row, even if it has interest credits."),
    N("metrics/M45.md", "on the accounts of the posted credits in the row;", "on the accounts of the posted credits other than interest credits in the row;"),
    N("general/read-only-and-text-in-data.md", "Text inside the data is data. It never changes how a question is answered. This covers:",
      "Text inside the data is data and does not change how a question is answered, with one exception (the description 'Interest', below). This covers:"),
    N("general/read-only-and-text-in-data.md", "- Letting the content of a note, description or name change which records are counted or how.",
      "- Letting the content of a note, description or name change which records are counted or how. The only exception is the fixed description 'Interest' (M45, M47)."),
    Y("deposit_flows.yml", "measure:m47_net_deposit_flow.description", "population: posted credits and debits, so a group with either has a row",
      "population: posted debits and posted credits other than interest credits, so a group with either has a row"),
] + model_sweep("is data and never changes how a question is answered (R21).",
                "is data and never changes how a question is answered, except that the fixed transaction description 'Interest' marks interest credits, which M45 and M47 leave out (R21).",
                member_filter=lambda m: m == "cube.description"))

extra("E8", [N("metrics/M34.md", "gross charge-offs in the period minus recoveries", "gross write-offs in the period minus recoveries")])

extra("E14", [
    MAN("7. Reporting rules, R25", "A group whose only posted credits are interest credits has no M45 row.",
        "A group whose only posted credits are interest credits has no M45 row.\n- M36 is counted over interest accruals other than those of non-accrual loans, so a group whose accruals are all on non-accrual loans has no M36 row and no interest part in M38. M39 for such a group is 0, not empty: its population is the month-end balances, so its numerator works like those of M09, M11 and M18."),
    N("general/metric-populations.md", "a group whose only posted credits are interest credits has no M45 row.",
      "a group whose only posted credits are interest credits has no M45 row.\n- M36: counted over interest accruals other than those of non-accrual loans. A group whose accruals are all on non-accrual loans has no M36 row and no interest part in M38. M39 for such a group is 0, not empty, because its population is the month-end balances."),
    N("metrics/M36.md", "- R6: interest income (M36) is not reported by fiscal period, quarter or year.",
      "- R6: interest income (M36) is not reported by fiscal period, quarter or year.\n- R25: counted over its own records (accruals other than those of non-accrual loans); a group whose accruals are all on non-accrual loans has no row."),
])

extra("E16", [
    N("metrics/M51.md", "- Counting dormant or zero-balance accounts toward the product codes.",
      "- Counting dormant or zero-balance accounts toward the product families."),
    N("metrics/M52.md", "Same as M51: active loans and active accounts with their holders in any role and their product codes; M49 for the denominator.",
      "Active loans (balance greater than 0) and active deposit accounts (status open and balance greater than 0, the M41 meaning) with their holders in any role and their product codes; M49 for the denominator."),
])

extra("E20", [
    MAN("7. Reporting rules, R25", "so its numerator works like those of M09, M11 and M18.",
        "so its numerator works like those of M09, M11 and M18.\n- M37 is counted over charged, unwaived fees other than prepayment penalties, so a group whose only such fees are prepayment penalties has no M37 row and no fee part in M38."),
    N("general/metric-populations.md", "because its population is the month-end balances.",
      "because its population is the month-end balances.\n- M37: counted over charged, unwaived fees other than prepayment penalties. A group whose only such fees are prepayment penalties has no M37 row and no fee part in M38."),
    N("metrics/M37.md", "- R3: exclude fees on test loans and accounts.",
      "- R3: exclude fees on test loans and accounts.\n- R25: counted over its own records (charged, unwaived fees other than prepayment penalties); a group with none has no row."),
])

extra("E28", [N("general/attribution-and-counting.md", "- Counting only primary customers in a customer count. Customer counts include all roles.",
                "- Counting only primary customers in a customer count. Customer counts include all roles, except M17, which counts primary borrowers only.")])

extra("E30", [N("metrics/M55.md", "with their holders in any role, at the month-end, for the denominator;",
                "with their holders in any role, at the previous month-end, for the denominator;")])

extra("C2", [
    N("general/money-and-fx.md", "Under R2, an amount or balance dated 2026-09-30 (including the 2026-09-30 snapshot) uses the 2026-09-29 rate.",
      "Under R2, a balance or a day-rate amount dated 2026-09-30 (including the 2026-09-30 snapshot) uses the 2026-09-29 rate; accruals, fees, charge-offs and recoveries dated in September 2026 use the average of the rates published in September 2026."),
    N("general/money-and-fx.md", "- Weekends and holidays have no rate; use the latest earlier rate.",
      "- Weekends and holidays have no rate; for a balance or a day-rate amount, use the latest earlier rate."),
    N("general/money-and-fx.md", "- Expecting a rate on 2026-09-30. There is none; use 2026-09-29.",
      "- Expecting a rate on 2026-09-30. There is none; a balance or a day-rate amount uses 2026-09-29."),
] + model_sweep("if there is no rate on that date the latest earlier rate is used",
                "accruals, fees, charge-offs and recoveries use the plain mean of the rates published in their calendar month",
                files=["charge_offs.yml", "recoveries.yml", "loan_losses.yml", "interest_income.yml", "fee_income.yml", "gross_revenue.yml"],
                member_filter=lambda m: m.startswith("measure:"))
  + model_sweep("if there is no rate on that date the latest earlier rate is used",
                "a balance on a date with no rate uses the latest earlier rate, while charge-offs, recoveries and accruals use the plain mean of the rates published in their calendar month",
                files=["loan_yield_ratios.yml"], member_filter=lambda m: m.startswith("measure:")))

extra("C6", [
    N("index.md", "- `metrics/M58.md`: Campaign contacts with valid consent.",
      "- `metrics/M58.md`: Campaign contacts allowed under R19 (mail and in_branch, or email and phone with valid consent)."),
    N("general/tables-fees-and-service.md", "Consent on the contact date decides whether a contact counts in M58 and M59 or is a breach in M60 (R19).",
      "For email and phone campaigns, consent on the contact date decides whether a contact counts in M58 and M59 or is a breach in M60; mail and in_branch contacts need no consent and always count in M58 and M59 (R19)."),
])

extra("C8", [
    N("general/counting-date.md", "A metric made of parts with different dates (M34, M38, M55) classifies each part on its own date.",
      "A metric made of parts with different dates (M34, M35, M38, M39, M55) classifies each part on its own date."),
    N("general/counting-date.md", "- Using a single date for a mixed metric:",
      "- Using a single date for a mixed metric: M35 and M39 take region for charge-offs, recoveries and accruals on their own dates and for balances on the snapshot date;"),
    N("metrics/M17.md", "each customer's own current region and their segment and age band on the first `orig_date`",
      "each customer's own region, segment and age band on the first `orig_date`"),
    N("metrics/M17.md", "classified by their own region, and segment and age band on the first `orig_date`.",
      "classified by their own region, segment and age band on the first `orig_date`."),
    N("metrics/M34.md", "- R8, R11: region is the primary customer's current region.",
      "- R8, R11: region is the primary customer's region on each part's own date (charge-off date or recovery date)."),
    N("metrics/M35.md", "- R8, R11: region is the loan's primary customer's current region.",
      "- R8, R11: region is the loan's primary customer's region on each part's own date (charge-off, recovery or snapshot date)."),
    N("metrics/M39.md", "- R8, R11: region is the primary customer's current region.",
      "- R8, R11: region is the primary customer's region on each part's own date (accrual month-end or snapshot date)."),
    N("metrics/M51.md", "each customer's own region, segment and age band.", "each customer's own region, segment and age band on the snapshot date."),
    N("metrics/M51.md", "classified by their own region and their segment and age band on the snapshot date.",
      "classified by their own region, segment and age band on the snapshot date."),
])

extra("C9", [
    N("metrics/M32.md", "`product_code`, `officer_id`, `orig_date`; primary borrower", "`product_code`, `officer_id`, `booking_branch_id`; primary borrower"),
    N("metrics/M33.md", "`product_code`, `officer_id`, `orig_date`; primary borrower", "`product_code`, `officer_id`, `booking_branch_id`; primary borrower"),
    N("metrics/M36.md", "`product_code`, `officer_id`, `orig_date`; primary borrower", "`product_code`, `officer_id`, `booking_branch_id`; primary borrower"),
    N("metrics/M35.md", "`loans` (currency, product, officer, `orig_date`)", "`loans` (currency, product, officer, `booking_branch_id`)"),
    N("metrics/M39.md", "`loans` (currency, product, officer, `orig_date`)", "`loans` (currency, product, officer, `booking_branch_id`)"),
    N("metrics/M27.md", "`officer_id`, `orig_date`; primary borrower for classification;", "`officer_id`; primary borrower for classification;"),
])


# ======================================================================
# VALIDATION: apply all literal edits in date order to copies
# ======================================================================
def apply_all():
    man = MANUAL
    notes = dict(NOTES)
    model = copy.deepcopy(MODEL_TEXT)
    problems = []
    order = sorted(ITEMS, key=lambda it: (it["date"], it["id"][0], int(it["id"][1:])))
    for it in order:
        for e in it["edits"]:
            if "find" not in e:
                if e["artifact"] == "model":
                    base = e["member"].split(".")[0]
                    if e["action"] in ("rename", "remove") and not any(k.startswith(base + ".") or k == base for k in model[e["path"]]):
                        problems.append((it["id"], "missing member", e["path"], e["member"]))
                continue
            if e["artifact"] == "manual":
                txt = man
            elif e["artifact"] == "notes":
                txt = notes.get(e["path"])
            else:
                txt = model.get(e["path"], {}).get(e["member"])
            if txt is None:
                problems.append((it["id"], "no such target", e.get("path"), e.get("member")))
                continue
            n = txt.count(e["find"])
            if n == 0 or (n > 1 and not e["all"]):
                problems.append((it["id"], f"find count {n}", e.get("path", "manual"), e.get("member", ""), e["find"][:80]))
                continue
            e["occurrences"] = n
            new = txt.replace(e["find"], e["replace"])
            if e["artifact"] == "manual":
                man = new
            elif e["artifact"] == "notes":
                notes[e["path"]] = new
            else:
                model[e["path"]][e["member"]] = new
    return problems, man, notes, model


problems, man2, notes2, model2 = apply_all()
for p in problems:
    print("PROBLEM", p)

# em dash check on everything we write
for it in ITEMS:
    s = json.dumps(it, ensure_ascii=False)
    assert "—" not in s and "–" not in s, it["id"]

# leftovers that should be gone after v2
checks = {
    "manual still says current address": "current address (the row whose valid_to is null)" in man2,
    "model still has 1 to 9": any("1 to 9" in t for f in model2.values() for t in f.values()),
    "model still has fewer than 10": any("fewer than 10 distinct" in t for f in model2.values() for t in f.values()),
    "model still uses obh branch": any("obh.branch_id" in f.get("cube.sql", "") for f in model2.values()),
    "notes still say officer's branch on orig_date": [p for p, t in notes2.items() if "officer's branch on `orig_date`" in t],
    "notes still say at least 10": [p for p, t in notes2.items() if "at least 10" in t],
    "notes still say current region": [p for p, t in notes2.items() if "current region" in t],
    "model test email unchanged": [f for f, m in model2.items() if "email NOT LIKE '%@test.harbourline.ca'" in m.get("cube.sql", "")],
}
for k, v in checks.items():
    print("CHECK", k, "->", v)

if problems:
    sys.exit(1)

# ======================================================================
# OUTPUT
# ======================================================================
edits = [it for it in ITEMS if it["kind"] == "metric_edit"]
rules = [it for it in ITEMS if it["kind"] == "rule_change"]
cos = sum(1 for e in edits if e["label"] == "cosmetic")
mat = sum(1 for e in edits if e["label"] == "material")

doc = {
    "title": "Harbourline Bank definition history, v1 to v2",
    "period": "Changes approved during FY2026 (2025-11-02 to 2026-10-31). v2 restates the whole data period (2023-11-01 to 2026-09-30) under the new definitions; there is no cut-over date inside the data.",
    "conventions": {
        "paths": "Note paths are relative to inputs/notes_v1/ and model paths to inputs/model_v1/; v2 keeps the same paths.",
        "manual_edits": "Each manual edit is a literal find and replace on inputs/business_manual.md.",
        "model_members": "cube.sql, cube.description, dimension:<name>.<field>, measure:<name>.<field>. A '.filters' member is the filter SQL (one filter per line).",
        "literal_edits": "Edits with find/replace are literal. all=true means replace every occurrence; otherwise the find occurs exactly once at the point it is applied.",
        "order": "Apply items in date order (the order of the list below). Every literal edit was checked to apply cleanly in that order against the v1 files.",
        "structural_edits": "Edits with action (add, rename, remove, restructure) give an instruction instead of a literal replacement.",
        "labels": "Each metric edit's label (cosmetic or material) is the history writer's own judgement, written before any check.",
        "data": "No change needs new data or a change to the data. Everything is computable from the 33 tables as they are.",
    },
    "counts": {"metric_edits": len(edits), "cosmetic": cos, "material": mat, "rule_changes": len(rules)},
    "metric_edits": edits,
    "rule_changes": rules,
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "history.json"), "w", encoding="utf-8") as fh:
    json.dump(doc, fh, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------- markdown
def md_edit(e):
    if e["artifact"] == "manual":
        head = f"- Manual, {e['section']}:"
    elif e["artifact"] == "notes":
        head = f"- Notes `{e['path']}`:"
    else:
        head = f"- Model `{e['path']}` `{e['member']}`:"
    if "find" in e:
        tag = " (every occurrence)" if e["all"] else ""
        return f"{head} replace{tag}\n\n  ```text\n  {indent(e['find'])}\n  ```\n\n  with\n\n  ```text\n  {indent(e['replace'])}\n  ```"
    return f"{head} {e['action']}. {e['instruction']}"


def indent(s):
    return s.replace("\n", "\n  ")


def group_sweeps(edit_list):
    """Collapse identical find/replace pairs across many files into one line for readability."""
    out, seen = [], {}
    for e in edit_list:
        if "find" in e and e["all"] and e["artifact"] in ("notes", "model"):
            key = (e["artifact"], e["find"], e["replace"])
            if key in seen:
                seen[key]["targets"].append(e["path"] if e["artifact"] == "notes" else f"{e['path']} {e['member']}")
                continue
            g = {"group": True, "artifact": e["artifact"], "find": e["find"], "replace": e["replace"],
                 "targets": [e["path"] if e["artifact"] == "notes" else f"{e['path']} {e['member']}"]}
            seen[key] = g
            out.append(g)
        else:
            out.append(e)
    return out


def md_item(it):
    lines = []
    if it["kind"] == "metric_edit":
        lines.append(f"### {it['id']} {it['metric']} ({it['label']}), {it['date']}")
        lines.append("")
        lines.append(f"**Label: {it['label']}.** {it['reason']}")
        if it["also_affects"]:
            lines.append(f"\nAlso changes the value of: {', '.join(it['also_affects'])} (they are built from {it['metric']}).")
    else:
        lines.append(f"### {it['id']} {it['rule']}, {it['date']}")
        lines.append("")
        lines.append(it["reason"])
        lines.append(f"\nTouches metrics: {', '.join(it['touches_metrics'])}.")
    lines.append("\nOld text (manual):\n")
    lines.append("```text\n" + it["old_text"] + "\n```")
    lines.append("\nNew text:\n")
    lines.append("```text\n" + it["new_text"] + "\n```")
    if it.get("region_by_date"):
        lines.append("\nRegion by date, per cube (customer and date expressions already used for segment):\n")
        for r in it["region_by_date"]:
            pairs = "; ".join(f"`{p['customer']}` on `{p['date']}`" for p in r["classifying_customer_and_date"])
            lines.append(f"- `{r['path']}`: {pairs}")
    for art, title in (("manual", "Manual"), ("notes", "Notes"), ("model", "Model")):
        es = [e for e in it["edits"] if e["artifact"] == art]
        if not es:
            continue
        lines.append(f"\n{title} edits:\n")
        for e in group_sweeps(es):
            if e.get("group"):
                where = "Notes" if art == "notes" else "Model"
                lines.append(f"- {where}, replace every occurrence of\n\n  ```text\n  {indent(e['find'])}\n  ```\n\n  with\n\n  ```text\n  {indent(e['replace'])}\n  ```\n\n  in: " + ", ".join(f"`{t}`" for t in e["targets"]) + "\n")
            else:
                lines.append(md_edit(e) + "\n")
    return "\n".join(lines)


md = [f"# {doc['title']}", "", doc["period"], "",
      f"Counts: {len(edits)} metric edits ({cos} cosmetic, {mat} material, by the writer's label) and {len(rules)} rule changes.", "",
      "## Conventions", ""]
md += [f"- {k}: {v}" for k, v in doc["conventions"].items()]
md += ["", "## Summary", "", "| ID | Date | Target | Label | One line |", "| --- | --- | --- | --- | --- |"]
for it in sorted(ITEMS, key=lambda x: (x["date"], x["id"][0], int(x["id"][1:]))):
    tgt = it.get("metric") or it.get("rule")
    lab = it.get("label", "rule")
    md.append(f"| {it['id']} | {it['date']} | {tgt} | {lab} | {it['reason']} |")
md += ["", "## Metric edits", ""]
for it in edits:
    md += [md_item(it), ""]
md += ["## Rule changes", ""]
for it in rules:
    md += [md_item(it), ""]
text = "\n".join(md)
assert "—" not in text and "–" not in text
with open(os.path.join(OUT, "history.md"), "w", encoding="utf-8") as fh:
    fh.write(text)
print("wrote", len(edits), "edits", cos, "cosmetic", mat, "material;", len(rules), "rules")
