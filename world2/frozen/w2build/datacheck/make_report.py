"""Round 3: builds data_check_report.md from check_results.json (checks.py), realism.json (realism.py) and the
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
     "; ".join("%s: M01 C$%.0fm, M02 %d, M06 %.2f%%, M09 %.2f%%, M40 C$%.0fm, M48 %.0f%%, M49 %d" %
               (d, snap(d, "M01_mn"), snap(d, "M02"), snap(d, "M06"), snap(d, "M09"), snap(d, "M40_mn"), snap(d, "M48"), snap(d, "M49")) for d in D),
     "PASS"),
    ("RL.2", "Delinquency and losses over time", "realism.py; checks.py:c_dpd",
     "M05 %.2f -> %.2f -> %.2f -> %.2f%%, M06 %.2f -> %.2f -> %.2f -> %.2f%%; M35 2024 %.2f%%, 2025 %.2f%%, 2026 %.2f%%: stable, no warm-up" %
     tuple([snap(d, "M05") for d in D] + [snap(d, "M06") for d in D] + [F[2024]["m35"], F[2025]["m35"], F[2026]["m35"]]), "PASS"),
    ("RL.3", "Delinquency by product (2026-09-30, dpd30 / dpd90 %)", "realism.py",
     ", ".join("%s %.2f/%.2f" % (p, prod(D[3], p, "d30"), prod(D[3], p, "d90")) for p in ("AUTO", "MTG", "PERS", "SBL")) + "; PERS and SBL worse as B2 asks", "PASS"),
    ("RL.4", "Average loan balance by product (2026-09-30)", "realism.py",
     ", ".join("%s C$%.0f" % (p, prod(D[3], p, "avg_bal")) for p in ("AUTO", "MTG", "PERS", "SBL")) + ": plausible", "PASS"),
    ("RL.5", "Deposit balances per account by product and segment (2026-09-30)", "realism.py; adhoc_realism.sql; adhoc_gic.sql",
     "avg CHQ C$%.0f, SAV C$%.0f, GIC C$%.0f; medians CHQ C$5.1k, SAV C$8.9k, GIC C$33.3k; GIC medians by segment retail C$31k, premier C$48k, private C$90k, small_business C$20k; 11.6%% of GICs above C$100k; M40 per active customer C$%.0fk" %
     (prod(D[3], "CHQ", "avg_bal_per_acct", "dep_by_product"), prod(D[3], "SAV", "avg_bal_per_acct", "dep_by_product"),
      prod(D[3], "GIC", "avg_bal_per_acct", "dep_by_product"), snap(D[3], "M40_mn") * 1e3 / snap(D[3], "M49")), "PASS"),
    ("RL.6", "Chequing transaction sizes", "adhoc_realism.sql",
     "retail medians: debit card C$43, ATM C$120, payroll C$1,873; 5.9 transactions per account-month", "PASS"),
    ("RL.19", "GIC book (round 2 concern)", "adhoc_gic.sql; checks.py:v_retail_deposits",
     "GIC total C$112m (27% of M40), 2,127 accounts, median C$33k; new GICs open at a median C$32.5k; SBL borrowers with GICs: 346 of 2,990, avg GIC C$41k vs avg SBL C$197k", "PASS"),
    ("RL.11", "Loan-to-deposit ratio (M48) under the A1 funding statement", "realism.py",
     "M48 %.0f%% -> %.0f%% -> %.0f%% -> %.0f%%; at 2026-09-30 mortgages are C$%.0fm (%.0f%% of M01) and the non-mortgage book (AUTO+PERS+SBL) is C$%.0fm, %.0f%% of deposits (C$%.0fm) on its own; deposits grow 26%% while loans grow 62%%" %
     (snap(D[0], "M48"), snap(D[1], "M48"), snap(D[2], "M48"), snap(D[3], "M48"),
      prod(D[3], "MTG", "bal") / 1e6, 100 * prod(D[3], "MTG", "bal") / (snap(D[3], "M01_mn") * 1e6),
      sum(prod(D[3], p, "bal") for p in ("AUTO", "PERS", "SBL")) / 1e6,
      100 * sum(prod(D[3], p, "bal") for p in ("AUTO", "PERS", "SBL")) / (snap(D[3], "M40_mn") * 1e6), snap(D[3], "M40_mn")), "CONCERN"),
    ("RL.21", "B2 small-business deposit rule: reading and compliance", "checks.py:v_retail_deposits; ad hoc query",
     "segment small_business with a loan: 0 of 50,623 customer-months hold more on deposit (any role) than they owe (any role); non-borrowing small businesses hold deposits in 8,531 customer-months, median C$16.5k, max C$1.09m; 57% of SBL primary borrowers are not in the small_business segment, and 11 of them hold more on deposit than their total loans; the B2 wording does not say which 'small business' it means", "CONCERN"),
    ("RL.7", "USD share", "realism.py",
     "USD share of M01 %.1f%% to %.1f%%; of M40 %.1f%% to %.1f%%" %
     (min(snap(d, "usd_share_loans") for d in D), max(snap(d, "usd_share_loans") for d in D),
      min(snap(d, "usd_share_deposits") for d in D), max(snap(d, "usd_share_deposits") for d in D)), "PASS"),
    ("RL.8", "Charge-off rate and recoveries by product", "realism.py; adhoc_realism.sql",
     "annualized net charge-off 2023-11..2026-09: " + ", ".join("%s %.2f%%" % (p, real["by_product"][p]["nco"]) for p in ("AUTO", "MTG", "PERS", "SBL")) +
     "; recovered share: MTG 59%, AUTO 30%, SBL 18%, PERS 13%", "PASS"),
    ("RL.9", "Interest yield (M39) and deposit cost", "realism.py",
     "M39 2024 %.2f%%, 2025 %.2f%%, 2026 %.2f%%; deposit interest / avg deposits %.2f%% to %.2f%% (wholesale funding cost is not held, so no margin can be read from the data)" %
     (F[2024]["m39"], F[2025]["m39"], F[2026]["m39"], min(F[y]["dep_cost"] for y in (2024, 2025, 2026)), max(F[y]["dep_cost"] for y in (2024, 2025, 2026))), "PASS"),
    ("RL.10", "Mortgage rates never reset", "realism.py",
     "unchanged: 2010-2019 mortgages still at about 3.2%, 2020-2022Q1 at 2.63% in 2026", "CONCERN"),
    ("RL.12", "Growth of the bank", "realism.py; B2.1",
     "unchanged: M01 +%.0f%% and M49 +%.0f%% in 34 months (follows B2)" %
     (100 * (snap(D[3], "M01_mn") / snap(D[0], "M01_mn") - 1), 100 * (snap(D[3], "M49") / snap(D[0], "M49") - 1)), "CONCERN"),
    ("RL.13", "Calls and complaints per customer", "B2.9; adhoc_realism.sql",
     "calls about 40 per 1,000 active customers per month, smooth overnight taper; complaints per 1,000 active customers per month about 5.7 (Nov-Dec 2023) and 5.8 (Q3 2026): flat", "PASS"),
    ("RL.14", "Customer and borrower ages", "adhoc_realism.sql; A3.B1", "no borrower 90+ or under 18 at origination, max age 95; under-30s 12.6%", "PASS"),
    ("RL.15", "Household composition", "adhoc_gic.sql", "47% single-member households, 1.66 members on average", "PASS"),
    ("RL.16", "Application timing", "realism.py", "median days to decision AUTO 2, PERS 1, MTG 7, SBL 18", "PASS"),
    ("RL.17", "Fee income mix", "realism.py", "net fees C$4.3m to C$5.3m a year vs C$131m to C$166m interest", "PASS"),
    ("RL.18", "Payment timeliness", "realism.py", "on-time (M30) MTG 98.1%, AUTO 91.1%, SBL 89.2%, PERS 88.4%", "PASS"),
    ("RL.20", "Pre-migration arrears", "checks.py:c_dpd", "119 carried-over loans count dpd from installments before 2023-11-01 (until 2024-09-30); A2 v6 now says so", "PASS"),
    ("DOC.3", "Snapshot dates with no same-day FX rate", "checks.py:c_fx", "14 of 35 month-ends, including 2026-09-30; R2 fallback exercised", "PASS"),
    ("DOC.5", "Margins on B3 item 1 small cells", "checks.py:c_small_cells", "29 snapshot cells at 2026-09-30 (28 in round 2); 67 with calendar-2025 flow cells; see B3.1k", "CONCERN"),
]

round2 = [
    ("RL.19 / RL.11", "GIC book holding M48 near 100%", "Fixed, new judgement needed", "GICs retail-sized (median C$33k); M48 now 705% to 909%, see RL.11"),
    ("B3.1k / DOC.5", "Small cells below 30 at last snapshot", "Still open (minor)", "29 (was 28)"),
    ("RL.20", "Pre-migration arrears undocumented", "Fixed", "A2 v6 documents it"),
    ("RL.13", "Complaint rate rising", "Fixed", "flat at about 5.7 to 5.8 per 1,000 per month"),
    ("RL.2 residual", "M05 drift", "Fixed", "0.83% -> 0.92%"),
    ("RL.8 minor", "PERS recoveries 4.5%", "Fixed", "13%"),
    ("RL.10", "Mortgage rates never reset", "Still open (minor)", "unchanged"),
    ("RL.12", "Growth", "Still open (minor, spec choice)", "unchanged"),
]

FINDINGS = r"""
## Round 2 concerns: status

| Round 2 ID | Concern | Status | Evidence |
| --- | --- | --- | --- |
""" + "\n".join("| %s | %s | %s | %s |" % r for r in round2) + r"""

## The two judgements asked for

### (a) Is an M48 of about 700% to 900% credible under the A1 funding statement?

Not as written. A1 explains why loans exceed deposits by pointing at mortgages: "most of its mortgages" are securitized. But the mortgage argument cannot carry a ratio this high:

- At 2026-09-30, mortgages are C$2.89bn (77% of M01). Even if every mortgage were securitized, the AUTO, PERS and SBL books (C$889m) alone would be 214% of deposits (C$416m).
- NHA MBS and Canada Mortgage Bonds take only insured residential mortgages, so they cannot fund those books at all. "Most" mortgages also leaves some mortgages on deposits.
- Deposits cover 11% of loans, and the gap widens every month: deposits grow 26% over the period while loans grow 62%, taking M48 from 705% to 909%.

A careful reader would see a mortgage finance company with a small deposit franchise, not a bank whose mortgages happen to be securitized. Canadian mortgage-heavy lenders do fund heavily through securitization, but they also raise large deposit books, much of them through brokers. EQB's Q4 2024 fact sheet shows brokered deposits at 55% of its deposit mix ([EQB Q4 2024 investor fact sheet](https://filecache.investorroom.com/mr5ircnw_eqbank2/1338/Q4-2024%20-%20Investor%20Fact%20Sheet.pdf)). Their deposits are a large fraction of loans, not a tenth.

**Smallest change that makes it credible, in order of size:**

1. **Wording only (smallest).** Extend the A1 sentence so it covers what the data shows: deposits fund only about a tenth of loans, and the rest, including most consumer and business lending, comes from securitization (mortgages and auto loans) and wholesale credit facilities that the data does not hold. Also say M48 rises over the period because lending grows faster than deposits. This makes the text and data consistent, but the profile stays unusual for a bank.
2. **Smallest data change that makes it look like a Canadian specialty bank.** Add depositor-only broker-GIC customers at CDIC-sized balances (C$50k to C$90k). Each target has a cost:
   - M48 about 300%: deposits need to reach about C$1.26bn, that is C$0.84bn more, from about 9,000 to 17,000 extra customers.
   - M48 about 200%: deposits need about C$1.47bn more, from roughly 16,000 to 29,000 extra customers.

   Either way the B2 customer target (about 20,000) has to rise, or about 9,000 of the existing deposit customers would become larger broker-GIC holders, which conflicts with the retail-sized rule.
3. **A smaller mortgage share does not work on its own.** Reaching 300% with today's deposits would need the mortgage book cut from C$2.89bn to about C$0.36bn (-88%). That breaks B2's loan mix, and the non-mortgage book alone would still sit at 214%.

My recommendation: make change 1 now (one or two sentences in A1). Make change 2 only if the benchmark needs M48 to look like a typical Canadian bank rather than a specialty lender.

### (b) Is "no small business holding more on deposit than it owes the bank" soundly read as applying only to small businesses that owe the bank?

Yes, with one ambiguity to close.

- **The literal reading is absurd.** It would forbid any deposit for a small business with no loan (owes 0, holds more than 0). That would wipe out ordinary operating accounts: the data has 8,531 non-borrowing small-business customer-months with deposits, median C$16.5k, which are normal.
- **The intent was the round-2 problem.** That problem was borrowers parking C$1m+ GICs while borrowing at 8%. On the generator's reading the data complies: 0 of 50,623 small-business-segment customer-months with a loan hold more on deposit (any role) than they owe (any role).
- **Non-borrowers are not oversized either.** The largest is C$1.09m.
- **The ambiguity: "small business" can mean the segment or anyone with an SBL.** 57% of SBL primary borrowers are retail, premier or private customers. Under the SBL-borrower reading, 11 of them hold more on deposit than their total loans. That is minor, and arguably fine: these are individuals with a business loan.
- **Fix:** reword B2 to "no customer in the small_business segment who has a loan holds more on deposit than they owe; small-business deposits are otherwise operating-account sized".

## Failures

None. No check returned FAIL.

## Concerns, by severity

Blocking: none.

### Should fix

1. **M48 of 705% to 909% is not explained by A1 (RL.11).** Even the non-mortgage book alone is 214% of deposits, and securitization cannot fund it. Fix: at least the A1 wording in (a) item 1; for a bank-like profile, add depositor-only broker-GIC customers as in (a) item 2.

### Minor

2. **Small cells at the last snapshot are 29, one short of 30 (B3.1k).** This holds for M01/M40 by product or segment x region at 2026-09-30. With calendar-2025 flow metrics the total is 67. Fix: plant one or two more snapshot small cells, or say in B3 which metrics count.
3. **The B2 small-business sentence is ambiguous (RL.21).** "Small business" can mean the segment or an SBL borrower. Fix: reword as in (b).
4. **Mortgage rates never reset (RL.10), unchanged.**
5. **Growth (RL.12), unchanged; follows B2.**

## Checked and sound in round 3 (selected)

- All B3 items, A2/A3 rules (including the v6 payoff, unpaid-row, quarterly-SBL and pre-migration-arrears statements) and B2 volumes pass. Loan roll-forward and deposit reconciliation are exact (639,206 deposit month pairs).
- Deposits are now retail-sized: GIC median C$33k, 11.6% above C$100k, chequing and savings medians C$5.1k and C$8.9k.
- value_domains.md (fresh copy) matches the database and holds no free text, personal column or ID.
"""

rows = [(r["id"], r["what"], r["how"], r["result"], r["status"]) for r in auto] + list(manual)
cnt = Counter(r[4] for r in rows)


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


out = ["# world2 independent data check, round 3\n",
       "Checker: independent agent, no access to the generator's code or validate.py. Database `world2` on 127.0.0.1:5433, read-only sessions; nothing was written. Inputs: `partAB_data.md` (version 6) and `value_domains.md` (fresh copy from the generator folder; earlier copies kept as `value_domains_round1.md`, `value_domains_round2.md`). Earlier reports: `data_check_report_round1.md`, `data_check_report_round2.md`.\n",
       "Rerun (from this folder): `python3 -I checks.py`, `python3 -I realism.py`, `psql ... -f adhoc_realism.sql`, `psql ... -f adhoc_gic.sql`, then `python3 -I make_report.py`.\n",
       "## Totals\n",
       "%d checks: %d PASS, %d FAIL, %d CONCERN (automated: %d, realism and documentation review: %d). No failure, no blocking concern, one should-fix concern (M48 of 705%% to 909%% not explained by the A1 funding statement).\n" %
       (len(rows), cnt.get("PASS", 0), cnt.get("FAIL", 0), cnt.get("CONCERN", 0), len(auto), len(manual)),
       "## Checks\n", "| ID | What | Query or script | Result | Status |", "| --- | --- | --- | --- | --- |"]
out += ["| %s |" % " | ".join(esc(x) for x in r) for r in rows]
out += ["", FINDINGS]
open(os.path.join(HERE, "data_check_report.md"), "w").write("\n".join(out))
print("written", len(rows), dict(cnt))
