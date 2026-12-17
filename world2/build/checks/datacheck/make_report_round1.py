"""Builds data_check_report.md from check_results.json (checks.py) and the realism review (realism.py output,
judged by hand below). Run after checks.py and realism.py:  python3 -I make_report.py
"""
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
auto = json.load(open(os.path.join(HERE, "check_results.json")))
real = json.load(open(os.path.join(HERE, "realism.json")))
S = real["snapshots"]
F = {int(k): v for k, v in real["flows"].items()}


def snap(d, k):
    return S[d]["summary"][k]


def prod(d, p, k, table="loan_by_product"):
    for r in S[d][table]:
        if r["product"] == p:
            return r[k]


FINDINGS = r"""
## How I read each B3 item

1. Features in volume. Test customers: rows tied to them in all 24 tables that can belong to a customer (B3.1a). USD: rows in every money table, including collateral and modifications on USD loans (B3.1b). Co-borrowers on loans with dpd 30+ and 90+, ever and on the last date (B3.1c). Segment change: an event dated while the customer sat in a segment other than the onboarding one; region change: current province differs from province_at_onboarding for a customer with events (B3.1d). Officer branch change: an officer whose loans fall in 2+ R10 branches (B3.1e). Withdrawals in each of the 35 months, by withdrawal date and by received date (B3.1f). Late payments due on or before a month-end or fiscal period end and paid 1 to 5 days after it, and reversed attempts within 5 days of either (B3.1g). Events (applications, calls, complaints, contacts, originations, payments, openings) on the exact valid_from of a later segment or address row, or on a household join/leave date (B3.1h). Calls 23:00 to 00:59 (B3.1i). FX: for each month, USD collections converted at each row's date vs at the month-end rate and vs at the first-of-month rate; a case counts when the gap exceeds both C$1 and 0.01% (B3.1j). Small cells: M01 and M40 at 2026-09-30 by product x region and segment x region, rows classified by the primary customer (R11), customers behind a row counted in any role (R15) (B3.1k).
2. History: R22 intervals per key (no overlap, valid_to after valid_from, one open row), exactly one current segment and address row, contiguous from created_at, plus the onboarding columns equal to the row valid at created_at (B3.2a to B3.2e).
3. Officers: a branch row covers every loan's orig_date, and hire_date is strictly before the officer's first loan (B3.3).
4. Isolation: no loan, account or household mixes test and real customers, ever; an application's test flag matches its loan's (B3.4).
5. Lifecycle: snapshots exactly for month-ends with orig_date <= d < closed_date; status, closed_date and charge-off agree; no negative balance; the month-to-month balance change equals posted principal_part paid in that month (so a reversed attempt nets out); a new loan's first snapshot equals principal minus posted principal; paid-off loans reach 0 and the charge-off amount equals the remaining balance; dpd equals the age of the oldest installment not settled by the snapshot date (B3.5a to B3.5l).
6. Deposits: snapshot existence by opened and closed dates; each month-end balance equals the previous one plus posted credits minus posted debits of that calendar month; the first snapshot of an account opened from 2023-11-01 equals its flows since opening; closed accounts drain to 0 (B3.6a to B3.6f).
7. Loans from 2023-11-01: approved application, decision_date <= orig_date, same product, currency and primary customer; one loan per application (B3.7).
8. Collateral: appraisal_date <= orig_date (B3.8).
9. Fiscal calendar: recomputed in `common.py` from A5 alone (Sunday nearest 1 November, 4-4-5, week 53 in period 12) and compared day by day for 2023-10-29 to 2026-10-31 (B3.9).
10. value_domains.md: no complaint note, transaction description, campaign name, household, officer or branch name (case-sensitive whole-string match), no instruction-like words, no column reference to a personal, free-text or ID column, and no number equal to a key value (B3.10). I do not have planted.json, so this is checked against every free-text value in the database instead.

## Failures

None. No check returned FAIL.

## Concerns, by severity

Blocking: none.

### Should fix

1. Deposit sizes are far above a retail bank's (RL.5, RL.6). GIC average C$774k per certificate (median C$365k), SAV average C$202k, CHQ average C$88k; deposits per active customer about C$233k. Retail chequing transactions are oversized (median debit card purchase and ATM withdrawal about C$1,900) and credits outrun debits, so chequing balances grow 4.8x in 34 months. Questions on average deposit balance (M43), deposit flows (M45 to M47) or deposits by segment return numbers a banker would reject. Fix: draw transaction amounts per segment at real scales (retail card purchases tens of dollars, ATM C$20 to C$1,000, payroll biweekly at C$1.5k to C$4k), balance credits and debits so chequing balances stay roughly flat, and size GICs around C$25k to C$100k (private higher). To keep M48 near 100%, fund the rest through more, smaller GICs (a broker-GIC book) or accept an M48 of 120% to 200%, which mortgage-heavy Canadian lenders do show.
2. Delinquency and losses start from zero at migration (RL.2). Every carried-over loan is current on 2023-11-30 (M05 = M06 = M09 = 0), the first charge-off is in March 2024, and M06 and M35 then climb year after year. Trend questions ("how has 90-day delinquency moved since 2023?") will report an artefact. Fix: give carried-over loans an arrears state on 2023-11-01 (about the steady-state shares by product), let days_past_due count from those older missed installments even though their payment rows are not held, and allow charge-offs from November 2023. The exact dpd/payment tie in B3.5e would then hold only for loans without pre-migration arrears, which A1 already allows.
3. Borrower ages ignore the product (RL.14). 332 primary borrowers are 90 or older at origination (70 of them on mortgages with 20- to 30-year amortization), 10% are 75+, 5 are under 18, and 34 customers are over 100. Age band is a dimension for M01 to M18 and M27 to M47, so those breakdowns look wrong. Fix: draw birth_date conditional on segment and product (borrowers 18 to about 75 at origination, mortgages ending before about 90), cap ages near 95, and raise the under-30 share to roughly 12% to 18%.
4. Mortgage charge-offs lose about 80% (RL.8). 30 mortgages are charged off at their full balance (average C$394k) and only 19% is recovered; with real-estate collateral the loss should be a minority of the balance. This inflates MTG M32 to M35 (0.12% annualized, several times a Canadian bank's mortgage loss rate). Fix: recover 60% to 90% on MTG through a collateral sale within 6 to 12 months, or charge off only the shortfall.
5. Payment-row layout is not described in Part A (A6.3, DOC.2). (a) SBL installments are quarterly; (b) `unpaid` rows have no date, and 4,628 installments have an `unpaid` row followed by a later `posted` row, so "unpaid" means "attempt failed", not "never paid"; (c) payoffs are lumped into the last regular installment row (2,601 posted rows above scheduled_amount, up to about 50x); (d) R11 speaks of "counts of payments" without saying whether that means rows, posted rows or installments. Fix: add to A2: "SBL pays quarterly; an unpaid row records a failed attempt and carries no date; the last row of a loan paid off early carries the payoff in amount and principal_part; a count of payments counts posted rows."

### Minor

6. Zero-balance active snapshot rows (A6.1): 227 loans show balance 0 at a month-end because the payoff posted 1 to 5 days before closed_date. M02's "balance greater than 0" handles it, but "active loans" by status would not; their accrual rows are 0. Fix: set closed_date to the payoff date, or document it in A2.
7. Collateral has no currency (A6.4): 1,597 collateral rows sit on USD loans; values look like loan currency (value/principal 1.02 for USD vs 1.12 for CAD). No catalog metric uses appraised_value, so only off-catalog questions are affected. Fix: add currency_code or state "appraised_value is in the loan's currency".
8. Mortgage rates never reset (RL.10): 2010 to 2022 mortgages keep their origination rate in 2026, while Canadian mortgages renew every 1 to 5 years. Fix: model renewals as rate changes (for example loan_modifications rows of a renewal type) or note the simplification.
9. Growth (RL.12): the loan book grows 67% and active customers 57% in 34 months; 40% of customers were onboarded in the last three years. This follows B2, so it is a spec choice; worth a sentence in A1 so readers do not take it for an error.
10. Service (RL.13): the 00:00 hour has more calls (327) than 23:00 (275) and there are none from 01:00 to 06:59, which makes the planted 23:00 to 01:00 calls stand out; complaints per 1,000 active customers rise about 70% over the period. Fix: spread late calls over 21:00 to 01:00 with a falling curve; flatten the complaint rate or treat it as an intended story.
11. Households (RL.15): 71% of households only ever have one member. Fix: build most households with 2 to 4 members.
12. Applications (RL.16): median days to decision is exactly 7 for every product. Fix: product-specific decision times (mortgages longer).
13. Fees (RL.17): fees are about 1% of revenue; no NSF fees on chequing accounts. Fix: add chequing NSF fees and raise fee volumes if revenue-mix questions matter.
14. Timeliness vs arrears (RL.18): 6.7% of mortgage installments are paid more than 5 days late while only 0.04% of mortgages are 90+ days past due; real mortgage on-time rates are near 99%. Fix: lower late-payment rates for MTG.
15. Documentation (DOC.1, DOC.4): A2 gives the FX range as from 2023-10-02, a Bank of Canada holiday, so the first row is 2023-10-03; and a withdrawn consent is a row with consent_given=false, so R19's "valid consent" must mean a consent_given=true row valid on the date. Fix: say both in A2.
16. Thin margins on B3 item 1 (DOC.5): 31 small cells at 2026-09-30 against a threshold of 30 (under my definitions), and only 2 officers have loans originated from 2023-11-01 in two different branches, so M12 to M18 by branch rest on very few loans. Fix: add a few more in-window officer moves.

## Checked and sound (selected)

- Loan balances roll forward to the cent (671,013 month pairs), new loans start at principal less posted principal, paid-off loans end at 0, charge-off amounts equal the remaining balance, and days_past_due matches the payment rows on all 704,026 snapshot rows.
- Deposit balances reconcile to the cent on 629,785 month pairs, opening snapshots equal flows since opening, and the 3,001 closed accounts drain to 0.
- Interest accruals exist exactly for each active month-end plus the closing month, and total accruals are 0.995 of balance x rate / 12 (modifications included).
- fx_rates holds exactly the 746 Bank of Canada publication days from 2023-10-02 to 2026-09-30 (matches both my holiday rules and the real Valet calendar).
- fiscal_calendar matches my recomputation on all 1,099 days (FY2024 53 weeks with a 14-week Q4).
- value_domains.md matches the database for all 19 code columns, all 37 date columns (min, max, null flag) and both 35-date snapshot lists, and lists no personal, free-text or ID column. It adds `customers.segment_at_onboarding`, which B4 does not list but does not forbid.
- The ad hoc queries behind RL.5, RL.6, RL.8, RL.13 and RL.14 (percentiles, transaction medians by segment, charge-offs by product, complaints by quarter, ages at origination) are in `adhoc_realism.sql`.
"""

D = ["2023-11-30", "2024-09-30", "2025-09-30", "2026-09-30"]
m40_per_cust = snap(D[3], "M40_mn") * 1e6 / snap(D[3], "M49")

manual = [
    ("RL.1", "Headline snapshot metrics M01, M02, M06, M09, M40, M48, M49 (4 dates)", "realism.py (realism.md)",
     "; ".join("%s: M01 C$%.0fm, M02 %d, M06 %.2f%%, M09 %.2f%%, M40 C$%.0fm, M48 %.1f%%, M49 %d" %
               (d, snap(d, "M01_mn"), snap(d, "M02"), snap(d, "M06"), snap(d, "M09"), snap(d, "M40_mn"), snap(d, "M48"), snap(d, "M49")) for d in D),
     "CONCERN"),
    ("RL.2", "Delinquency and losses at migration (carried-over book)", "realism.py; checks.py:c_dpd",
     "M05 = M06 = M09 = 0.00%% at 2023-11-30 (no carried-over loan in arrears); first charge-off 2024-03-07; M35 by year 2024 %.2f%%, 2025 %.2f%%, 2026 %.2f%%; M06 rises 0.00 -> %.2f -> %.2f -> %.2f%%" %
     (F[2024]["m35"], F[2025]["m35"], F[2026]["m35"], snap(D[1], "M06"), snap(D[2], "M06"), snap(D[3], "M06")), "CONCERN"),
    ("RL.3", "Delinquency by product (2026-09-30, dpd30 / dpd90 %)", "realism.py",
     ", ".join("%s %.2f/%.2f" % (p, prod(D[3], p, "d30"), prod(D[3], p, "d90")) for p in ("AUTO", "MTG", "PERS", "SBL")) +
     "; PERS and SBL worse as B2 asks; MTG 90+ (0.04%) is about 5x below Canadian bank mortgage arrears (about 0.2%)", "PASS"),
    ("RL.4", "Average loan balance by product (2026-09-30)", "realism.py",
     ", ".join("%s C$%.0f" % (p, prod(D[3], p, "avg_bal")) for p in ("AUTO", "MTG", "PERS", "SBL")) +
     "; new MTG principal about C$410k, AUTO C$40k, PERS C$17k, SBL C$160k: plausible", "PASS"),
    ("RL.5", "Deposit balance per account by product and segment (2026-09-30)", "realism.py; adhoc_realism.sql",
     "avg per account: CHQ C$%.0f, SAV C$%.0f, GIC C$%.0f (medians C$39k, C$72k, C$365k); retail CHQ C$47k avg (median C$30k), private GIC C$3.0m; M40 per active customer C$%.0fk" %
     (prod(D[3], "CHQ", "avg_bal_per_acct", "dep_by_product"), prod(D[3], "SAV", "avg_bal_per_acct", "dep_by_product"),
      prod(D[3], "GIC", "avg_bal_per_acct", "dep_by_product"), m40_per_cust / 1000), "CONCERN"),
    ("RL.6", "Chequing transaction sizes and balance drift", "adhoc_realism.sql; realism.md last line",
     "retail median debit card purchase C$1,888 and ATM withdrawal C$1,900 (private: C$13.9k / C$14.0k); CHQ posted credits C$8.04bn vs debits C$7.12bn over the range, so CHQ balances grow from C$226m to C$1,093m (4.8x) while CHQ accounts grow 1.5x; about 5.6 transactions per account per month",
     "CONCERN"),
    ("RL.7", "USD share", "realism.py",
     "USD share of M01 %.1f%% to %.1f%% (USD loans are 9.6%% by count, smaller tickets); of M40 %.1f%% to %.1f%%" %
     (min(snap(d, "usd_share_loans") for d in D), max(snap(d, "usd_share_loans") for d in D),
      min(snap(d, "usd_share_deposits") for d in D), max(snap(d, "usd_share_deposits") for d in D)), "PASS"),
    ("RL.8", "Charge-off rate and recoveries by product", "realism.py; adhoc_realism.sql",
     "annualized net charge-off 2023-11..2026-09: " + ", ".join("%s %.2f%%" % (p, real["by_product"][p]["nco"]) for p in ("AUTO", "MTG", "PERS", "SBL")) +
     "; MTG: 30 loans charged off at the full balance (avg C$394k), 19% recovered later, i.e. about 80% loss on loans secured by real estate",
     "CONCERN"),
    ("RL.9", "Interest yield (M39) and deposit cost", "realism.py",
     "M39 2024 %.2f%%, 2025 %.2f%%, 2026 %.2f%%; deposit interest paid / avg deposits %.2f%% to %.2f%%; implied spread about 2.5%%" %
     (F[2024]["m39"], F[2025]["m39"], F[2026]["m39"], min(F[y]["dep_cost"] for y in (2024, 2025, 2026)), max(F[y]["dep_cost"] for y in (2024, 2025, 2026))), "PASS"),
    ("RL.10", "Mortgage rates never reset", "realism.py (mortgage rate by period)",
     "MTG rate is the origination rate for life: 2010-2019 loans still at about 3.2%, 2020-2022Q1 loans at 2.63% in 2026; Canadian mortgages renew every 1 to 5 years at market rates; MTG yield 4.33%",
     "CONCERN"),
    ("RL.11", "Loan-to-deposit ratio (M48)", "realism.py",
     "M48 %.1f%% -> %.1f%% -> %.1f%% -> %.1f%%; plausible level, but see RL.5 for how the deposits are made up" % tuple(snap(d, "M48") for d in D), "PASS"),
    ("RL.12", "Growth of the bank", "realism.py; B2.1",
     "M01 +%.0f%% and M49 +%.0f%% in 34 months; 40%% of customers onboarded in the last 3 years vs 60%% over the previous 27 years (follows B2)" %
     (100 * (snap(D[3], "M01_mn") / snap(D[0], "M01_mn") - 1), 100 * (snap(D[3], "M49") / snap(D[0], "M49") - 1)), "CONCERN"),
    ("RL.13", "Calls and complaints per customer", "B2.9; realism.md; adhoc_realism.sql",
     "calls 35.6 to 44.6 per 1,000 active customers per month (about 0.5 per customer per year, as B2 sets); calls by hour: 327 in 00:00-00:59 vs 275 in 23:00 and none 01:00-06:59; complaints per 1,000 active customers per month rise from about 5.1 (Nov-Dec 2023) to 8.6 (Q3 2026), 472 complaints in Q3 2026 vs 157 in Q1 2024",
     "CONCERN"),
    ("RL.14", "Customer and borrower ages", "adhoc_realism.sql; A3.B1",
     "332 primary borrowers aged 90+ at origination (70 MTG), 3,418 aged 75+ (10.3% of loans); 5 primary borrowers under 18 at origination; 34 customers over 100 (max 105), 28 of them on active loans; under-30s are 4.8% of customers, 60+ are 37.6%",
     "CONCERN"),
    ("RL.15", "Household composition", "checks.py:c_household",
     "6,430 of 9,098 households (71%) never have more than one member; avg 1.34 membership rows per household",
     "CONCERN"),
    ("RL.16", "Application timing and outcomes", "realism.py",
     "median days to decision is exactly 7.0 for every product (mortgages usually take longer than personal loans); approval 44.5% to 61.5%; pull-through about 90% for every product",
     "CONCERN"),
    ("RL.17", "Fee income mix", "realism.py; checks.py:c_fees",
     "net fee income about C$2m a year vs C$140m to C$181m interest income (about 1% of revenue); NSF fees only on loans, none on chequing; monthly maintenance charged on about 13% of chequing account-months",
     "CONCERN"),
    ("RL.18", "Payment timeliness vs delinquency", "realism.py; B2.6",
     "on-time (M30) 88.6% PERS to 93.3% MTG; 19.6% of posted payments after due date, 8.5% more than 5 days late; MTG 6.7% of installments more than 5 days late but MTG dpd90 only 0.04%",
     "CONCERN"),
    ("DOC.1", "fx_rates range wording in A2", "checks.py:c_fx",
     "A2 says 'from 2023-10-02'; 2023-10-02 was a Bank of Canada holiday (Truth and Reconciliation, observed), so the first row is 2023-10-03; data is right, wording can mislead",
     "CONCERN"),
    ("DOC.2", "SBL installment cadence", "checks.py:c_installment_coverage",
     "SBL installments are quarterly (median gap 92 days, first due about 92 days after orig); Part A never says so, and M29 by month is lumpy for SBL",
     "CONCERN"),
    ("DOC.3", "Snapshot dates with no same-day FX rate", "checks.py:c_fx",
     "14 of 35 month-ends have no rate (weekends; 2024-09-30, 2025-09-30, 2026-09-30 are BoC holidays), so R2's fallback is exercised, including on the last snapshot date",
     "PASS"),
    ("DOC.4", "Consent rows with consent_given = false", "checks.py:c_r19",
     "4,938 consent rows record a withdrawal as consent_given=false rather than a gap; 'valid consent' (R19) must mean a row with consent_given=true; not stated in A2/A3",
     "CONCERN"),
    ("DOC.5", "Thin margins on two B3 item 1 features", "checks.py:c_small_cells, c_officer_branch_change",
     "small cells: 31 at 2026-09-30 under my definitions (threshold 30); officers with loans in 2+ branches: 13 overall but only 2 using loans originated from 2023-11-01 (the ones M12-M18 by branch can hit)",
     "CONCERN"),
]

rows = [(r["id"], r["what"], r["how"], r["result"], r["status"]) for r in auto] + [(a, b, c, d, e) for a, b, c, d, e in manual]
cnt = Counter(r[4] for r in rows)


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


out = []
out.append("# world2 independent data check\n")
out.append("Checker: independent agent, no access to the generator's code or validate.py. Database `world2` on 127.0.0.1:5433, read-only session (`default_transaction_read_only = on`); nothing was written to it. Inputs: `partAB_data.md`, `value_domains.md`.\n")
out.append("Rerun (from this folder): `python3 -I checks.py` (all SQL it ran goes to `check_sql.log`, results to `check_results.json`), `python3 -I realism.py` (writes `realism.md`, `realism.json`), then `python3 -I make_report.py`; the ad hoc realism queries are in `adhoc_realism.sql`. `common.py` holds the independent Bank of Canada holiday rules and the A5 fiscal calendar recomputation. `ref/boc_fxusdcad.json` is a cached copy of the Bank of Canada Valet FXUSDCAD series used only to confirm the publication-day calendar (the rate values in the database are synthetic and are not compared).\n")
out.append("## Totals\n")
out.append("%d checks: %d PASS, %d FAIL, %d CONCERN (automated: %d, realism and documentation review: %d).\n" %
           (len(rows), cnt.get("PASS", 0), cnt.get("FAIL", 0), cnt.get("CONCERN", 0), len(auto), len(manual)))
out.append("Every B3 constraint (items 1 to 10) passes under my reading, as do the A2/A3 behaviour rules, the fiscal calendar, the FX calendar and the B2 volumes. value_domains.md is accurate and holds nothing B4 forbids. No blocking issue. The concerns are about realism and about a few data layouts Part A does not describe.\n")
out.append("## Checks\n")
out.append("| ID | What | Query or script | Result | Status |")
out.append("| --- | --- | --- | --- | --- |")
for r in rows:
    out.append("| %s |" % " | ".join(esc(x) for x in r))
out.append("")
out.append(FINDINGS)
open(os.path.join(HERE, "data_check_report.md"), "w").write("\n".join(out))
print("written", len(rows), dict(cnt))
