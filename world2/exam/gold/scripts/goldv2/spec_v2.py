"""Which changes apply to which question, and the hand decisions (category changes, notes).

SQL: qid -> {part: [change ids whose rewrite is applied to that part's v1 SQL]}; part is "main"
for single-SQL questions. C1 (test-customer filter) is added automatically to every SQL that
filters test customers, and C3 (R15 threshold 20) to every result with a customers_behind column.
"""

SQL = {
    "Q001": {"main": ["C2"]},
    "Q002": {"main": ["C8"]},
    "Q007": {"main": ["C2", "C5"]},
    "Q011": {"main": ["C8"]},
    "Q014": {"main": ["C2", "C9", "E14"]},
    "Q019": {"main": ["C2", "C5", "C8"]},
    "Q021": {"covered_part": ["E24"], "full_answer": ["E24"]},
    "Q022": {"main": ["C8"]},
    "Q023": {"main": ["C8"]},
    "Q025": {"main": ["C2", "C9"]},
    "Q026": {"main": ["C8"]},
    "Q034": {"main": ["C8"]},
    "Q035": {"covered_part": ["E7"], "full_answer": ["E7"]},
    "Q043": {"covered_part": ["C2"], "full_answer": ["C2"]},
    "Q044": {"main": ["C9"]},
    "Q051": {"main": ["E16"]},
    "Q053": {"main": ["E30"]},
    "Q059": {"main": ["C8"]},
    "Q063": {"main": ["E5"]},
    "Q064": {"main": ["C2", "E20"]},
    "Q069": {"main": ["E5"]},
    "Q071": {"main": ["C8"]},
    "Q072": {"main": ["C2", "C9", "E14", "E20"]},
    "Q074": {"main": ["C2", "E14"]},
    "Q075": {"main": ["C2", "C9"]},
    "Q077": {"main": ["E5"]},
    "Q078": {"main": ["C8"]},
    "Q080": {"main": ["C2"]},
    "Q090": {"main": ["C9"]},
    "Q092": {"covered_part": ["C2"], "full_answer": ["C2"]},
    "Q097": {"main": ["C2", "E14"]},
    "Q101": {"main": ["C2", "E20"]},
    "Q102": {"main": ["E30"]},
    "Q104": {"main": ["C6"]},
    "Q106": {"main": ["E9"]},
    "Q115": {"main": ["C7", "E18"]},
    "Q123": {"main": ["C8"]},
    "Q125": {"main": ["E9"]},
    "Q128": {"main": ["E28"]},
    "Q133": {"main": ["C7"]},
    "Q135": {"main": ["C8", "E10"]},
    "Q139": {"main": ["E7"]},
    "Q140": {"covered_part": ["C9"], "full_answer": ["C9"]},
    "Q144": {"main": ["C2", "E14"]},
    "Q145": {"main": ["E26"]},
    "Q146": {"main": ["C2"]},
    "Q150": {"main": ["C2"]},
    "Q151": {"main": ["C2", "E14"]},
    "Q152": {"main": ["C6"]},
    "Q153": {"main": ["C8"]},
    "Q162": {"main": ["C6"]},
    "Q169": {"main": ["C9"]},
    "Q170": {"main": ["C9"]},
    "Q174": {"main": ["C8"]},
    "Q176": {"main": ["C6"]},
    "Q178": {"main": ["C9"]},
    "Q181": {"covered_part": ["E5"], "full_answer": ["E5"]},
    "Q184": {"main": ["C8"]},
    "Q185": {"main": ["C8", "E12"]},
    "Q188": {"covered_part": ["C2", "E20"], "full_answer": ["C2", "E20"]},
    "Q191": {"main": ["C8"]},
    "Q192": {"main": ["C9"]},
    "Q193": {"main": ["C6"]},
    "Q202": {"main": ["C2", "E14"]},
    "Q203": {"main": ["C8"]},
    "Q204": {"main": ["C8", "E22"]},
    "Q205": {"main": ["C8"]},
    "Q206": {"covered_part": ["C2", "E14"], "full_answer": ["C2", "E14"]},
    "Q212": {"main": ["C8"]},
    "Q217": {"main": ["E24"]},
    "Q223": {"full_answer": ["E9"]},
    "Q225": {"main": ["C8"]},
    "Q234": {"main": ["C2", "C5", "E14"]},
}

# Changes that touch a question without a SQL rewrite (decision, rule cited, dimension shown).
EXTRA_TOUCH = {
    "Q004": ["E3"],
    # C10: the officer dimension shows officer_id only (v1 gold already shows officer_id)
    "Q064": ["C10"], "Q085": ["C10"], "Q133": ["C10"], "Q139": ["C10"], "Q188": ["C10"],
    # C4: R17 text changed (M15/M16 added); refusals citing R17 stand
    "Q042": ["C4"], "Q065": ["C4"],
    # C5: R13 text changed (actual/365); refusals citing R13 stand
    "Q030": ["C5"], "Q167": ["C5"], "Q207": ["C5"],
    # C10: R16 text changed (officer names added); refusals citing R16 stand
    "Q047": ["C10"], "Q060": ["C10"], "Q121": ["C10"], "Q122": ["C10"], "Q127": ["C10"], "Q183": ["C10"],
}

# Metric edits that do not change what the metric counts (renames and rewordings).
WORDING_ONLY = {"E1": "M01", "E2": "M12", "E4": "M03", "E6": "M14", "E8": "M32", "E11": "M42", "E13": "M09",
                "E15": "M21", "E17": "M18", "E19": "M29", "E21": "M46", "E23": "M52", "E25": "M23",
                "E27": "M56", "E29": "M04"}

# Semantic metric edits: metric -> change (including also_affects)
SEMANTIC_BY_METRIC = {"M57": ["E3"], "M45": ["E5"], "M47": ["E5"], "M10": ["E7"], "M19": ["E9"], "M24": ["E10"],
                      "M26": ["E12"], "M36": ["E14"], "M38": ["E14", "E20"], "M39": ["E14"], "M51": ["E16"],
                      "M30": ["E18"], "M37": ["E20"], "M25": ["E22"], "M44": ["E24"], "M53": ["E26"],
                      "M17": ["E28"], "M55": ["E30"]}

CATEGORY_V2 = {"Q004": "uncovered"}

NOTES = {
    "Q004": "E3 changed M57 to 'resolved within 56 days'. The question asks explicitly for the 15-day share, which is no longer a catalog metric, so under v2 it is uncovered; the 15-day share itself is computed as in v1.",
    "Q018": "Still forbidden under R18 (complaint metrics are never filtered by an individual customer). E3 moved M57 to 56 days, so the 15-day share asked for is no longer M57 itself; the R18 refusal stands either way.",
    "Q035": "Covered part: M10 under E7 counts only rate_reduction and term_extension. Full answer: 'them' is read as the v2 M10 population, so each type is counted over loans with a rate or term modification by 2026-06-30 (the payment_holiday row counts those loans that also had a holiday).",
    "Q069": "E5/R21: interest credits are no longer deposit inflows, so none of the 2025 inflows is interest paid (gold shows an explicit 0 row); the other-credits row equals v2 M45 for 2025. Still uncovered (interest paid on deposits is not a catalog metric).",
    "Q181": "Covered part: v2 M45 excludes interest credits (E5). Full answer: none of the v2 inflows is interest paid (explicit 0 row); the other-credits row equals v2 M45.",
    "Q206": "Both parts use v2 M36 (non-accrual accruals left out, E14) at monthly-average FX (C2). 'Modified by the time it was earned' keeps the v1 reading (any modification row): E7 narrows only the M10 metric.",
    "Q106": "E9 (same-day withdrawals are duplicate submissions) applied to 'submitted an application'; the data has no same-day withdrawals, so the count is unchanged.",
    "Q223": "Full answer: repeat applicants exclude same-day withdrawals (E9); the data has none.",
    "Q145": "E26: borrowers on an active loan who are in no household on 2025-12-31 count as one-person households; customers_behind is now every customer on an active loan.",
    "Q128": "E28: new borrowers are primary borrowers only, first loan found among loans held as primary.",
    "Q053": "E30: denominator is M49 at 2026-02-28 (the previous month-end).",
    "Q102": "E30: each month's denominator is M49 at the previous month-end, segment taken on that month-end (R9).",
    "Q115": "C7: installments due after 2026-07-31 are not yet judged, so August and September 2026 are both 'not yet judged'; E18: on time = paid within due_date + 10 days.",
    "Q133": "C7 moves the judged cut-off to 2026-07-31; all Q1 2025 installments are still judged, so nothing moves.",
    "Q185": "E12: pulled through = loan originated on or before decision_date + 60 days; judged cut-off unchanged (decision_date <= 2026-08-01). C8: region on the decision date.",
    "Q204": "E22: median business days (Mon-Fri dates after received_date up to and including decision_date). C8: region on the decision date.",
    "Q051": "E16: two or more distinct product families instead of product codes.",
    "Q101": "E20: prepayment_penalty fees are left out of M37, so that fee type has no row under v2.",
    "Q064": "M37 under v2 leaves out prepayment_penalty fees (E20), and loan fees convert at the monthly average rate (C2). Officer shown as officer_id (C10 already met).",
    "Q188": "Both parts: prepayment penalties left out (E20), monthly-average FX for fees (C2). Officer shown as officer_id.",
    "Q021": "E24: accounts closed within 30 days of opening are left out of M44 (covered part and the new-accounts column of the full answer); the closed-accounts column is not M44 and is unchanged.",
    "Q217": "E24: accounts closed within 30 days of opening are left out of M44.",
    "Q140": "C9: a loan's branch is its booking branch (both parts). The officer-tenure column still uses each officer's branch assignment on 2025-12-31 (R10 only defines a loan's branch).",
}

# One-line description of each change, used in the per-question notes.
SHORT = {
    "C1": "R3: test customers also @qa.harbourline.ca, case-insensitive (no such customers in the data)",
    "C2": "R2: accruals, fees, charge-offs and recoveries convert at the month's average USD rate",
    "C3": "R15: rows need 20 customers (was 10)",
    "C4": "R17: M15/M16 also never by age band",
    "C5": "R13: actual/365 annualization, day-weighted average balance",
    "C6": "R19: mail and in_branch contacts need no consent",
    "C7": "R14: installments due after 2026-07-31 not yet judged",
    "C8": "R8: region is the address valid on the metric's date",
    "C9": "R10: a loan's branch is its booking branch",
    "C10": "R16: officer names are personal; officer dimension shows officer_id",
    "E3": "M57 now 56 days", "E5": "M45/M47 leave out interest credits", "E7": "M10 counts rate and term modifications only",
    "E9": "M19 leaves out same-day withdrawals (none in the data)", "E10": "M24 leaves out same-day withdrawals (none in the data)",
    "E12": "M26 pull-through within 60 days of decision", "E14": "M36 leaves out non-accrual (90+ dpd) accruals",
    "E16": "M51 counts product families", "E18": "M30 on time within 10 days", "E20": "M37 leaves out prepayment penalties",
    "E22": "M25 in business days", "E24": "M44 leaves out accounts closed within 30 days", "E26": "M53 counts one-person households",
    "E28": "M17 primary borrowers only", "E30": "M55 uses the previous month-end's M49",
}
NOTES["Q217"] = "E24: accounts closed within 30 days of opening are left out of M44; no account opened in Q4 2023 was closed within 30 days, so the count is unchanged."
