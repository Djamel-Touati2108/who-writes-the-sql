"""Per-change notes written after looking at the computed results (out/materiality.json)."""
import pickle, os, glob

SAME = "Text-only edit: the new text reads to the same SQL as version 1, so version 2 is the same query and every probe matches."

NOTES = {
    "E1": SAME + " A month-end balance is what loan_balance_snapshots holds.",
    "E2": SAME + " v1 already counts every originated loan whatever its status.",
    "E3": "Threshold moves from 15 to 56 days (resolved_date - opened_date). 735 resolved complaints of real (non-test) customers take 16 to 56 days, so the share rises almost everywhere.",
    "E4": SAME + " 'Any role' already means primary or co-borrower.",
    "E5": "Interest credits (description 'Interest', 206,417 posted rows on non-test accounts) leave M45 and therefore M47; every probe of both differs.",
    "E6": SAME,
    "E7": "Payment holidays (453 modifications on non-test loans) no longer make a loan 'modified'. Loans whose only modification is a payment holiday drop out of M10 on every snapshot date.",
    "E8": SAME + " Only the metric name and wording change.",
    "E9": "Immaterial on this data: no application is withdrawn on its received_date (0 rows), so nothing is excluded. The definition would differ if such rows appeared.",
    "E10": "Immaterial on this data: no same-day withdrawals exist (0 rows). The definition would differ if such rows appeared.",
    "E11": SAME,
    "E12": "5 judged approvals (decision_date up to 2026-08-01) have a loan originated more than 60 days after the decision; they stop counting as pulled through, so the periods and groups holding them change.",
    "E13": SAME,
    "E14": "Accruals of loans with days_past_due >= 90 on the accrual_month_end snapshot (1,523 rows on non-test loans) leave M36, and through it M38 and M39 (also_affects). Small in relative terms (about 0.3% of a year's interest income) but present in nearly every probe.",
    "E15": SAME + " The approval date is decision_date in v1 too.",
    "E16": "Counting distinct product families instead of product codes: a customer with e.g. CHQ and SAV (both deposits) is no longer multi-product. About 10% fewer multi-product customers on every snapshot date.",
    "E17": SAME + " v1 M13 of USD loans is already their CAD-equivalent principal.",
    "E18": "On-time window widens from due_date + 5 to due_date + 10 days; every probe differs.",
    "E19": SAME + " M29 already counts every installment falling due whatever its status.",
    "E20": "Prepayment penalties (213 charged, not waived, on non-test loans) leave M37 and M38. Probes that differ are those holding a prepayment penalty (most loan-side probes; deposit-only rows are unchanged).",
    "E21": SAME + " v1 counts posted debits only, so reversed debits are already out.",
    "E22": "Calendar days replaced by Monday-to-Friday days after received_date up to decision_date; medians change in 684 of 714 probes.",
    "E23": SAME,
    "E24": "6 accounts opened from 2023-11-01 were closed within 30 days; removing them changes the periods and groups that hold them (184 probes).",
    "E25": SAME + " v1 M20 is approved plus declined, so withdrawn and pending are already in neither part.",
    "E26": "Customers on active loans who are in no household now count as one-person households; M53 more than doubles (e.g. 4,074 to 9,548 on 2025-03-31).",
    "E27": SAME,
    "E28": "Primary role only, both for counting and for finding the first loan: customers whose earlier loans were held only as co-borrower can now be 'new' later, and co-borrower-only customers drop out. 1,005 of 1,020 probes differ.",
    "E29": SAME + " M01 over active loans is the total balance of active loans.",
    "E30": "Denominator moves to the previous month-end; every month changes and November 2023 has no value in v2.",
    "C1": "Immaterial on this data: all 60 metrics were run (not a sample). No customer email ends in '@qa.harbourline.ca' in any case, and the case-insensitive '@test.harbourline.ca' match finds the same 400 customers as v1. The test-customer CTE changes, every fact query re-ran, all 35,086 probes match.",
    "C2": "Accruals, fees, charge-offs and recoveries convert USD at the monthly mean rate instead of the daily rate (latest earlier). Only USD rows move, so CAD-only groups match; balances (M35/M39 denominators) are unchanged. 2,928 of 5,235 probes differ beyond compare.py tolerance.",
    "C3": "All 60 metrics were run (not a sample). v2 hides rows with 10 to 19 customers behind them as well as 1 to 9. Applied to v2 rows before match() (customers_behind 10-19 marked as hidden), keeping compare.py's convention that a single-row result is never suppressed. Numbers do not change, but visible rows and the count of left-out rows do: rows_newly_hidden counts those rows over the v1 probe grid. M53 (time only, single row) is the only metric with no differing probe.",
    "C4": "No number changes, but M15 and M16 by age band become forbidden (refused under R17). The 204 age-band probes (102 per metric) give a refusal in v2 instead of rows; match() treats a missing result as different. All other probes of M15/M16 match. Material only in the sense that reported numbers disappear.",
    "C5": "Annualization moves from x12 / month count to actual/365 with a day-weighted average balance. Ratios shift by the ratio of month lengths, so monthly values change by up to about 9% (February) and multi-month periods change slightly; 590 of 714 probes differ.",
    "C6": "Mail and in_branch contacts no longer need consent: 772 contacts of non-test customers in those channels without valid consent move from M60 into M58 (and M59's denominator). Email/phone campaign rows are unchanged.",
    "C7": "Installments due 2026-08-01 to 2026-08-31 become unjudged and leave M30 and M31; only probes for periods containing August 2026 differ (162 of 1,800). In those periods, rows with only August 2026 installments disappear.",
    "C8": "All 59 touched metrics were run (not a sample). Region is taken from the address valid on the metric's date instead of the current address; 2,461 customers have an address history. Only region probes differ (4,070 differing probes, all on the region dimension); other dimensions and totals match.",
    "C9": "All 31 touched metrics were run. Loan branch becomes loans.booking_branch_id; 2,526 non-test loans have a booking branch different from the officer's branch on orig_date. Only branch probes differ (2,093 differing probes, all on the branch dimension); M37/M38 deposit-side rows are unchanged.",
    "C10": "No number changes: the officer dimension is already keyed by officer_id in the probes (v1 and v2 identical), and the change only removes officers.full_name from what may be shown. All 29 touched metrics compared with officer_id as the key: every probe matches. If a v1 answer showed the officer name as an extra column, only that label column would differ.",
}

SQL_V2_COMMENT = {
    "C3": "-- v2 differs only in reporting: rows with customers_behind 1 to 19 are left out (v1: 1 to 9). Same SQL.",
    "C4": "-- v2 differs only in reporting: M15/M16 broken down or filtered by age band are refused (R17). Same SQL for allowed probes.",
    "C10": "-- v2 differs only in what may be shown: the officer column is officer_id only (no officers.full_name). Same SQL.",
}


def c3_hidden():
    here = os.path.dirname(os.path.abspath(__file__))
    n = res = 0
    for p in glob.glob(os.path.join(here, "work", "probes_M??_v1.pkl")):
        for k, rows in pickle.load(open(p, "rb")).items():
            if len(rows) > 1:
                c = sum(1 for r in rows if 10 <= r[-1] <= 19)
                n += c
                res += c > 0
    return {"rows_with_10_to_19_customers": n, "results_affected": res}
