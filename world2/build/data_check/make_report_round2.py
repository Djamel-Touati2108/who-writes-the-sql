"""Round 2: builds data_check_report.md from check_results.json (checks.py), realism.json (realism.py) and the
hand review below (figures from realism.md and adhoc_realism.sql / adhoc_gic.sql). Round 1 is kept in
data_check_report_round1.md (built by make_report_round1.py).   Run: python3 -I make_report.py
"""
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
auto = json.load(open(os.path.join(HERE, "check_results.json")))
real = json.load(open(os.path.join(HERE, "realism.json")))
S = real["snapshots"]
F = {int(k): v for k, v in real["flows"].items()}
D = ["2023-11-30", "2024-09-30", "2025-09-30", "2026-09-30"]


def snap(d, k):
    return S[d]["summary"][k]


def prod(d, p, k, table="loan_by_product"):
    for r in S[d][table]:
        if r["product"] == p:
            return r[k]


manual = [
    ("RL.1", "Headline snapshot metrics M01, M02, M06, M09, M40, M48, M49 (4 dates)", "realism.py (realism.md)",
     "; ".join("%s: M01 C$%.0fm, M02 %d, M06 %.2f%%, M09 %.2f%%, M40 C$%.0fm, M48 %.1f%%, M49 %d" %
               (d, snap(d, "M01_mn"), snap(d, "M02"), snap(d, "M06"), snap(d, "M09"), snap(d, "M40_mn"), snap(d, "M48"), snap(d, "M49")) for d in D),
     "PASS"),
    ("RL.2", "Delinquency and losses at migration", "realism.py; checks.py:c_dpd",
     "at 2023-11-30 M05 %.2f%%, M06 %.2f%%, M09 %.2f%% (89 carried-over loans enter in arrears); first charge-off 2023-11-02; M35 2024 %.2f%%, 2025 %.2f%%, 2026 %.2f%%; M05 still rises %.2f -> %.2f -> %.2f -> %.2f%%" %
     (snap(D[0], "M05"), snap(D[0], "M06"), snap(D[0], "M09"), F[2024]["m35"], F[2025]["m35"], F[2026]["m35"],
      snap(D[0], "M05"), snap(D[1], "M05"), snap(D[2], "M05"), snap(D[3], "M05")), "PASS"),
    ("RL.3", "Delinquency by product (2026-09-30, dpd30 / dpd90 %)", "realism.py",
     ", ".join("%s %.2f/%.2f" % (p, prod(D[3], p, "d30"), prod(D[3], p, "d90")) for p in ("AUTO", "MTG", "PERS", "SBL")) +
     "; PERS and SBL worse as B2 asks; MTG 90+ now near Canadian bank mortgage arrears", "PASS"),
    ("RL.4", "Average loan balance by product (2026-09-30)", "realism.py",
     ", ".join("%s C$%.0f" % (p, prod(D[3], p, "avg_bal")) for p in ("AUTO", "MTG", "PERS", "SBL")) + ": plausible", "PASS"),
    ("RL.5", "Chequing and savings balances per account (2026-09-30)", "realism.py; adhoc_realism.sql",
     "CHQ avg C$%.0f (median C$4.8k; retail median C$3.9k), SAV avg C$%.0f (median C$10.9k; retail avg C$17.9k): plausible" %
     (prod(D[3], "CHQ", "avg_bal_per_acct", "dep_by_product"), prod(D[3], "SAV", "avg_bal_per_acct", "dep_by_product")), "PASS"),
    ("RL.6", "Chequing transaction sizes and balance drift", "adhoc_realism.sql; realism.md",
     "retail medians: debit card C$44, ATM C$120, payroll C$1,866; CHQ credits C$3.15bn vs debits C$3.07bn, CHQ balances C$109m -> C$163m while accounts grow 47%; 6.7 transactions per account-month", "PASS"),
    ("RL.19", "Term-deposit (GIC) book that holds M48 in band", "realism.py; adhoc_gic.sql",
     "GIC C$%.0fm = %.0f%% of M40 at 2026-09-30, avg C$%.0f per account (median C$446k); small_business 1,975 GICs, median C$893k, C$2.10bn (54%% of M40), 1,909 of them above the C$100k CDIC limit; private 627 GICs, median C$866k; retail GIC p90 C$376k, max C$4.5m; median opening deposit of new GICs C$541k; 1,181 of 2,976 SBL borrowers hold GICs averaging C$1.72m against SBL balances averaging C$197k (1,005 hold more in GICs than they owe)" %
     (prod(D[3], "GIC", "bal", "dep_by_product") / 1e6, 100 * prod(D[3], "GIC", "bal", "dep_by_product") / (snap(D[3], "M40_mn") * 1e6),
      prod(D[3], "GIC", "avg_bal_per_acct", "dep_by_product")), "CONCERN"),
    ("RL.7", "USD share", "realism.py",
     "USD share of M01 %.1f%% to %.1f%%; of M40 %.1f%% to %.1f%% (USD accounts are 11%% by count but GICs are almost all CAD)" %
     (min(snap(d, "usd_share_loans") for d in D), max(snap(d, "usd_share_loans") for d in D),
      min(snap(d, "usd_share_deposits") for d in D), max(snap(d, "usd_share_deposits") for d in D)), "PASS"),
    ("RL.8", "Charge-off rate and recoveries by product", "realism.py; adhoc_realism.sql",
     "annualized net charge-off 2023-11..2026-09: " + ", ".join("%s %.2f%%" % (p, real["by_product"][p]["nco"]) for p in ("AUTO", "MTG", "PERS", "SBL")) +
     "; recovered share of charge-offs: MTG 63%, AUTO 32%, SBL 16%, PERS 4.5% (PERS low; unsecured recoveries are usually 10% to 20%)", "PASS"),
    ("RL.9", "Interest yield (M39) and deposit cost", "realism.py",
     "M39 2024 %.2f%%, 2025 %.2f%%, 2026 %.2f%%; deposit interest / avg deposits %.2f%% to %.2f%%; implied spread about 1.8%%" %
     (F[2024]["m39"], F[2025]["m39"], F[2026]["m39"], min(F[y]["dep_cost"] for y in (2024, 2025, 2026)), max(F[y]["dep_cost"] for y in (2024, 2025, 2026))), "PASS"),
    ("RL.10", "Mortgage rates never reset", "realism.py",
     "unchanged from round 1: 2010-2019 mortgages still at about 3.2%, 2020-2022Q1 at 2.63% in 2026; Canadian mortgages renew every 1 to 5 years", "CONCERN"),
    ("RL.11", "Loan-to-deposit ratio (M48)", "realism.py",
     "M48 %.1f%% -> %.1f%% -> %.1f%% -> %.1f%%; the level is plausible only because of the GIC book in RL.19" % tuple(snap(d, "M48") for d in D), "CONCERN"),
    ("RL.12", "Growth of the bank", "realism.py; B2.1",
     "unchanged: M01 +%.0f%% and M49 +%.0f%% in 34 months; 40%% of customers onboarded in the last 3 years (follows B2)" %
     (100 * (snap(D[3], "M01_mn") / snap(D[0], "M01_mn") - 1), 100 * (snap(D[3], "M49") / snap(D[0], "M49") - 1)), "CONCERN"),
    ("RL.13", "Calls and complaints per customer", "B2.9; adhoc_realism.sql",
     "calls 35.1 to 44.6 per 1,000 active customers per month; call hours now taper smoothly overnight (105 at 00h, 16 at 03h); complaints per 1,000 active customers per month still rise from about 5.3 (Nov-Dec 2023) to 8.0 (Q3 2026)", "CONCERN"),
    ("RL.14", "Customer and borrower ages", "adhoc_realism.sql; A3.B1",
     "no borrower 90+ or under 18 at origination, no mortgage borrower 75+, max age 95; under-30s 2,478 (12.6% of real customers)", "PASS"),
    ("RL.15", "Household composition", "ad hoc query",
     "47% of 8,356 households have one member ever (was 71%), 1.66 members on average; 65% of customers currently in a household", "PASS"),
    ("RL.16", "Application timing", "realism.py",
     "median days to decision AUTO 2, PERS 1, MTG 7, SBL 18; approval 45% to 63%; pull-through about 90%", "PASS"),
    ("RL.17", "Fee income mix", "realism.py; checks.py:c_fees",
     "net fees C$4.3m to C$5.3m a year vs C$131m to C$167m interest (about 3%); NSF fees now on chequing (6,377); new annual_review fee on SBL (7,889)", "PASS"),
    ("RL.18", "Payment timeliness vs delinquency", "realism.py; B2.6",
     "on-time (M30) MTG 98.1%, AUTO 91.1%, SBL 89.3%, PERS 88.5%; 15.3% of posted payments after due date, 6.9% more than 5 days late", "PASS"),
    ("RL.20", "Pre-migration arrears not described", "checks.py:c_dpd",
     "89 carried-over loans have days_past_due counted from a missed installment before 2023-11-01 (214 snapshot rows, last 2024-12-31); 63 later charged off, 17 paid off, 9 cure with no held payment; A1/A2 do not say dpd can reflect installments that are not held", "CONCERN"),
    ("DOC.1", "fx_rates range wording", "checks.py:c_fx", "A2 now says from 2023-10-03; matches the data", "PASS"),
    ("DOC.2", "SBL installment cadence", "checks.py:c_installment_coverage", "A2 now says SBL pays every 3 months; median SBL gap 92 days, others 31", "PASS"),
    ("DOC.3", "Snapshot dates with no same-day FX rate", "checks.py:c_fx",
     "14 of 35 month-ends have no rate (weekends; 2024-09-30, 2025-09-30, 2026-09-30 are BoC holidays); R2 fallback exercised", "PASS"),
    ("DOC.4", "Consent withdrawal rows", "checks.py:c_r19", "A2 now defines a withdrawal as a consent_given=false row and valid consent as a true row valid on the date", "PASS"),
    ("DOC.5", "Margins on B3 item 1 features", "checks.py:c_small_cells, c_officer_branch_change",
     "officers with loans in 2+ branches from in-window originations: 10 (was 2), fixed; small cells at 2026-09-30 for M01/M40 x product/segment x region: 28 (was 31), see B3.1k", "CONCERN"),
]

round1 = [
    ("A6.1", "Zero-balance active loan snapshot rows", "Fixed", "0 rows; closed_date is now the payoff date"),
    ("A6.3", "Payment-row layout undocumented", "Fixed", "A2 documents unpaid rows, payoff rows; R11 now says installments"),
    ("A6.4", "Collateral currency", "Fixed", "A2: appraised_value in cents of the loan's currency"),
    ("RL.1", "Headline metrics (zero delinquency at start)", "Fixed", "M06 0.29% at 2023-11-30"),
    ("RL.2", "Delinquency and losses start from zero", "Fixed (residual minor)", "arrears and charge-offs from the start; M05 still rises 0.62% -> 1.55%"),
    ("RL.5", "Deposit sizes", "Partly fixed, new problem", "CHQ and SAV now realistic; GIC book now 87% of deposits with ~C$1m small-business and private GICs (RL.19)"),
    ("RL.6", "Chequing transaction sizes and drift", "Fixed", "retail card C$44, ATM C$120; balances roughly flat"),
    ("RL.8", "Mortgage charge-off losses", "Fixed", "MTG recoveries 63%, NCO 0.05%"),
    ("RL.10", "Mortgage rates never reset", "Still open (minor)", "unchanged"),
    ("RL.12", "Growth of the bank", "Still open (minor, spec choice)", "unchanged; follows B2"),
    ("RL.13", "Midnight call spike; rising complaints", "Partly fixed", "call hours fixed; complaint rate still rises about 50%"),
    ("RL.14", "Borrower ages", "Fixed", "no 90+ or minors at origination; under-30s 12.6%"),
    ("RL.15", "Single-member households", "Fixed", "71% -> 47%"),
    ("RL.16", "Identical decision times", "Fixed", "1 to 18 days by product"),
    ("RL.17", "Fee mix", "Fixed", "chequing NSF added; fees about 3% of revenue"),
    ("RL.18", "Mortgage timeliness", "Fixed", "MTG on-time 98.1%"),
    ("DOC.1", "FX range wording", "Fixed", "A2 says 2023-10-03"),
    ("DOC.2", "SBL cadence undocumented", "Fixed", "A2 documents quarterly SBL"),
    ("DOC.4", "Consent withdrawal rows", "Fixed", "A2 documents them"),
    ("DOC.5", "Thin B3 item 1 margins", "Partly fixed, small cells worse", "officers fixed (10); snapshot small cells 31 -> 28"),
]

FINDINGS = r'''
## Round 1 concerns: status

| Round 1 ID | Concern | Status | Evidence |
| --- | --- | --- | --- |
''' + "\n".join("| %s | %s | %s | %s |" % r for r in round1) + r'''

Summary: 14 fixed, 4 partly fixed or with a residual, 2 still open (both minor). New in round 2: the GIC book (RL.19), undocumented pre-migration arrears (RL.20) and 28 small cells at the last snapshot (B3.1k).

## How I read each B3 item

Unchanged from round 1 (see data_check_report_round1.md), with three changes. B3.5e now accepts a carried-over loan whose days_past_due counts from one fixed installment due before 2023-11-01 (A1: those payments are not held). Every such case must keep the same implied due date and must not lapse and return; all others must still match the held payments exactly. B3.5m is new: a paid-off loan's closed_date is the date of its last posted payment, and only that row may exceed scheduled_amount (A2 v5). B3.1k now also counts calendar-2025 flow cells (M12, M19, M54). It is PASS only if the snapshot metrics alone reach 30; it is CONCERN if 30 is reached only with the flow cells added.

## Failures

None. No check returned FAIL.

## Concerns, by severity

Blocking: none.

### Should fix

1. **The GIC book that keeps M48 near 100% is not credible (RL.19, RL.11).** GICs are C$3.35bn, 87% of deposits. Small-business customers hold 1,975 GICs with a median of C$893k (C$2.10bn, 54% of all deposits). Private customers hold 627 with a median of C$866k. New GICs open with a median deposit of C$541k, and 1,909 of the 1,975 small-business GICs sit above the C$100k CDIC limit. Worst of all, 1,181 of the 2,976 SBL borrowers hold GICs averaging C$1.72m while owing an average C$197k at about 8%; 1,005 have more on deposit than they owe. A careful reader would reject this:
   - A small business does not borrow at 8% while holding five to nine times the loan at about 3.5%.
   - Canadian small-business deposits are typically tens of thousands of dollars, not a million.
   - A 20,000-customer bank whose deposits sit mostly in about 1,000 small-business and 360 private relationships above the insurance limit would carry a concentration and run-risk profile no regulator would accept.

   The private segment alone could hold some C$1m GICs; the small-business book cannot.

   **Most credible alternative: say in A1 that the bank funds most of its mortgages through securitization (insured mortgages sold into NHA MBS / Canada Mortgage Bonds) and wholesale funding that the data does not hold, and let M48 sit well above 100%.** Then size GICs like a retail book: CDIC-sized, median about C$25k to C$75k, private up to a few hundred thousand, small business modest, with no small business holding more on deposit than it borrows.

   A broker-sourced retail GIC book cannot do the job on its own inside B2. With realistic GIC sizes, deposits come to about C$0.9bn to C$1.1bn against C$3.8bn of loans. Closing that gap with broker GICs of about C$65k would take some 40,000 extra depositors, twice the whole customer target. So either accept an M48 of roughly 250% to 400% with the securitization sentence in A1, or raise the B2 customer count by roughly 20,000 depositor-only broker-GIC customers and accept an M48 of about 150%. Within the current B2, the securitization framing is the only consistent one.

### Minor

2. **Small cells fell to 28 at the last snapshot (B3.1k).** At 2026-09-30, M01 and M40 by product x region and segment x region have 28 cells with 1 to 9 customers, below the 30 that B3 item 1 asks for (31 in round 1). Calendar-2025 flow metrics add 41 more, so the requirement is met only if flow metrics count as "common metrics". Fix: plant two or three more small cells on snapshot metrics, or say in B3 which metrics count.
3. **Pre-migration arrears are not described (RL.20).** 89 carried-over loans have days_past_due counted from an installment due before 2023-11-01. This is consistent (one fixed due date per loan, no lapses), but A1/A2 never say days_past_due may reflect installments that are not held; 9 of these loans cure with no held payment. Fix: one sentence in A2.
4. **Complaints per active customer still rise about 50% (RL.13).** From about 5.3 to 8.0 per 1,000 per month. Flatten the rate or treat it as an intended story.
5. **Mortgage rates never reset (RL.10), unchanged.**
6. **Growth (RL.12), unchanged; follows B2.**
7. **M05 still drifts up (RL.2 residual).** From 0.62% to 1.55% over the period, while M06 stays between 0.17% and 0.48%.
8. **PERS recoveries are only 4.5% of charge-offs (RL.8).** Unsecured recoveries are usually 10% to 20%.

## Checked and sound in round 2 (selected)

- All B3 items, A2/A3 rules and B2 volumes pass again on the regenerated data. Loan roll-forward (673,248 pairs) and deposit reconciliation (621,600 pairs) are exact.
- A2 v5 payoff rule: all 5,903 paid-off loans close on their last posted payment date, and the 2,212 rows above scheduled_amount are exactly the early-payoff rows.
- value_domains.md (new copy) matches the database on all 19 code columns (new fee type annual_review), 37 date columns and 3 snapshot lists, and holds no free text, personal column or ID.
'''

rows = [(r["id"], r["what"], r["how"], r["result"], r["status"]) for r in auto] + list(manual)
cnt = Counter(r[4] for r in rows)


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


out = ["# world2 independent data check, round 2\n",
       "Checker: independent agent, no access to the generator's code or validate.py. Database `world2` on 127.0.0.1:5433, read-only sessions; nothing was written. Inputs: `partAB_data.md` (version 5) and `value_domains.md` (fresh copy from the generator folder; round 1 copy kept as `value_domains_round1.md`). Round 1 report: `data_check_report_round1.md`.\n",
       "Rerun (from this folder): `python3 -I checks.py`, `python3 -I realism.py`, `psql ... -f adhoc_realism.sql`, `psql ... -f adhoc_gic.sql`, then `python3 -I make_report.py`.\n",
       "## Totals\n",
       "%d checks: %d PASS, %d FAIL, %d CONCERN (automated: %d, realism and documentation review: %d). No failure, no blocking concern, one should-fix concern (the GIC book behind M48).\n" %
       (len(rows), cnt.get("PASS", 0), cnt.get("FAIL", 0), cnt.get("CONCERN", 0), len(auto), len(manual)),
       "## Checks\n", "| ID | What | Query or script | Result | Status |", "| --- | --- | --- | --- | --- |"]
out += ["| %s |" % " | ".join(esc(x) for x in r) for r in rows]
out += ["", FINDINGS]
open(os.path.join(HERE, "data_check_report.md"), "w").write("\n".join(out))
print("written", len(rows), dict(cnt))
