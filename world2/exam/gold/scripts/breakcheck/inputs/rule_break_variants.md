# Rule-break variants for the rules-per-question check

Written 2026-12-13, after the exam writer started and before any question was tagged, checked or seen by the experimenter. Part of the Phase 2 (Experiment 1c) protocol. SHA-256 recorded in the World 2 manifest.

**Purpose.** A rule tagged on a covered question counts toward the question's rules level only if computing the answer with that rule broken moves the result outside the C2 tolerance. Each rule has one broken variant: the most natural way an analyst who ignored the rule would compute the answer. The variant is applied to the question's gold SQL by hand-written substitution (recorded per question), and the result is compared with the gold under the C2 tolerance, including R15 suppression on both sides.

R1, R3, R20 and R21 are not counted (C2). R6, R16, R17 and R18 apply only to refusals (forbidden questions) and are not counted on covered questions.

| Rule | Broken variant |
| --- | --- |
| R2 | USD amounts are added as if they were CAD (no conversion) |
| R4 | For a period crossing 2023-11-01, origination, opening and new-customer metrics count carried-over rows dated before 2023-11-01; for any incomplete period, the value is computed as if the period were complete (no covered-dates note, and R13 annualizes by the period's full length) |
| R5 | Balances are added across all month-end snapshots in the period |
| R7 | Fiscal periods are derived from calendar months (fiscal year November to October, quarter 1 = November to January, period n = calendar month n counted from November) |
| R8 | Region is `province_at_onboarding` |
| R9 | Segment is the current segment row (valid_to null), and age band is age on 2026-09-30, whatever the metric's date |
| R10 | Branch is `booking_branch_id` |
| R11 | Amounts and counts of loans or accounts are attributed to every borrower or holder (any role), so a loan with a co-borrower counts once per party; customer counts count primary customers only |
| R12 | A group's rate is the unweighted average of its sub-groups' rates (sub-groups: the next finer level of the question's breakdown, or months within the period when there is no breakdown) |
| R13 | Not annualized; denominator is the outstanding balance at the period's last month-end |
| R14 | All installments are judged, including those due after 2026-08-31 |
| R15 | No rows are left out |
| R19 | All contacts count, whatever the consent |
| R22 | valid_to is treated as inclusive, so on a change date both rows match (the earlier row wins ties) |
| R23 | The median is the lower middle value when the count is even |
| R24 | A call's date is taken from call_ts converted to UTC |
| R25 | For R15 purposes, the customers behind a row are those on the qualifying records only (for example delinquent loans only for M07) |

If a question's tagged rule has no applicable variant (for example R7 on a question with no fiscal grain), the tag is dropped.
