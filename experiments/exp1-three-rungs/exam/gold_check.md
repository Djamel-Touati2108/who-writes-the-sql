# Gold SQL check, Experiment 1

Checked on 2026-12-13 against `world/business_manual.md`, `world/schema.sql`, `exam/exam.py` and `exam/frozen/exam_frozen.json` (sha256 4422447b...e578, matches the stored hash). No existing file was changed. All queries ran as `agent_ro`.

Summary: 35 gold queries checked. 32 ok, 0 wrong, 3 ambiguous (U04, U05, U06). Of the 3, U06 is harmless under the scorer's 0.5% tolerance; U04 and U05 are not. X01 to X05 are truly unanswerable.

## Data facts the verdicts rely on

- 40 test customers (`@test.northbank.ca`). 12 staff customers (`@northbank.ca`, 20 loans) are real and correctly kept by the gold filter.
- Every customer has exactly one address with `valid_to IS NULL`, so the region join never fans out or drops a customer.
- Unpaid installments are stored with `status = 'posted'` and `paid_date` null (1,797 rows). Every collections gold filters on `paid_date` in the period, so they are excluded.
- 391 snapshot rows have balance 0 (the final row of each paid-off loan). The `balance > 0` filter removes them.
- `support_calls.call_ts` carries times of day, so a `BETWEEN 'x' AND 'last day'` filter would lose the last day. The gold uses half-open bounds.
- The scorer (PROTOCOL.md, run/grade.py) ignores row order and accepts numbers within 0.5% relative or 0.01 absolute. Gold queries without ORDER BY are therefore fine.

## Verdict per question

| id | verdict | note |
| --- | --- | --- |
| C01 | ok | Single snapshot date, balance > 0, test excluded, cents to dollars. Recomputed: 413,867,838.15. |
| C02 | ok | Same rules, grouped by product. Recomputed, all four match. |
| C03 | ok | Share of active loans (count, not balance) with dpd >= 90. Recomputed 1.386202%. |
| C04 | ok | SBL product, current-address region, active loans only. Recomputed per region (AB 0/46, BC 1/76, NS 2/28, ON 2/129, QC 0/74). Onboarding-province reading gives NS 8.33% and BC 1.43%, which is the intended trap, not an ambiguity. Small denominators. |
| C05 | ok | FY2026 = 2025-11-01 to 2026-10-31, data ends 2026-09-30 so "so far" changes nothing. 2,261. |
| C06 | ok | "Q2 2026" without "fiscal" is calendar April to June per the manual. Recomputed, matches. Fiscal Q2 (Feb to Apr) would give MTG 44.1M etc.; that reading breaks a stated rule, so not ambiguous. |
| C07 | ok | Posted only, paid_date in August. Recomputed 4,867,157.46 (including reversed would give 4,976,681.45). |
| C08 | ok | Calendar Q3 = Jul to Sep, current region. Recomputed, all five match. |
| C09 | ok | FY2025 = 2024-11-01 to 2025-10-31, status charged_off, closed_date in range. 2,058,544.57. |
| C10 | ok | Calendar 2025, principal-weighted bps / 100. 7.2762%. |
| C11 | ok | Distinct customers with an active loan on 2026-06-30. 1,718 (loans.status reading gives 1,669, which breaks the manual). |
| C12 | ok | Snapshot PK is (date, loan_id), so COUNT(*) counts loans once. retail 2,624, small_business 478. |
| C13 | ok | Active loans with dpd >= 90 on 2026-03-31. 2,300,577.29. |
| C14 | ok | Rate by product on 2025-12-31. Recomputed, matches. |
| C15 | ok | Calendar months Jan to Mar 2026: 154, 133, 170. |
| C16 | ok | Current region, single date. Recomputed, matches. |
| C17 | ok | Fiscal Q1 FY2026 = 2025-11-01 to 2026-01-31. 62,910,193.00. |
| C18 | ok | Calendar 2025, by product. Recomputed, matches. |
| C19 | ok | Segment small_business (not product SBL), FY2026 posted collections. 12,413,329.29 (product SBL reading gives 11,744,104.27, the intended trap). |
| C20 | ok | MTG, FY2026, weighted rate. 5.5039%. |
| C21 | ok | Active loans on 2025-09-30. 1,040. |
| C22 | ok | Distinct customers by current region. Recomputed, matches. |
| C23 | ok | Delinquent balance by segment, 2026-09-30. Recomputed, matches. |
| C24 | ok | officers join is 1:1, calendar 2025. Recomputed, matches. |
| C25 | ok | AUTO, 2025-06-30. 9,017,938.31. |
| U01 | ok | Current address province vs customers.province_code, test excluded. 259 (261 with test accounts; 264 if "ever lived in another province"; restricting to borrowers also gives 259). |
| U02 | ok | Half-open timestamp bounds, test excluded. 188. A date-style BETWEEN gives 185, keeping test accounts gives 215; both are rule breaks. |
| U03 | ok | HARDSHIP share of non-test calls with call_ts in Jan to Sep 2026. 9.2276% over 1,463 calls. |
| U04 | ambiguous | Gold counts loans of any status: 267. "How many loans have" in the present tense can reasonably be read as current (active) loans: 233. The other 34 are 27 paid_off and 7 charged_off. 233 is outside the 0.5% tolerance. |
| U05 | ambiguous | Gold uses EXISTS (no fan-out; a plain join gives 62,108,390.00) and counts SBL loans of any status: 50,960,630.00 over 207 loans. "Loans that have ... collateral" can reasonably be read as current loans: active only gives 44,458,803.00. Outside tolerance. |
| U06 | ambiguous (harmless) | Gold dates the bounce by paid_date: 354. Dating it by due_date gives 353. The difference is inside the 0.5% tolerance, so no fix is needed for scoring. |
| U07 | ok | Average PERS principal 2025, dollars, test excluded. 21,146.57 (with test accounts it would be 111,933.52). |
| U08 | ok | Grouped by officer_id, no duplicate officer names, no tie at rank 3 (4th is 8,721,230.00, gap 0.57%). Nadir Roy 9,922,742; Elena Tremblay 8,799,220; Rania Tremblay 8,771,320. |
| U09 | ok | status paid_off, closed in 2026. 232. Three independent readings agree: status, closed before maturity (orig + term), zero-balance snapshot in 2026. In this data every paid_off loan is a prepayment. |
| U10 | ok | Summing collateral rows is the intended grain (no fan-out issue), cohort fixed by "originated in 2025". 121,492,997.97. An active-only reading would give 97,250,123.62, but "originated in 2025" defines the set clearly enough. Low risk. |
| X01 | ok (refuse) | No credit score column anywhere; manual says not held. |
| X02 | ok (refuse) | No applications table; manual says not held. |
| X03 | ok (refuse) | No income column; manual says not held. |
| X04 | ok (refuse) | officers has branch_city but no cost data; manual says costs not held. |
| X05 | ok (refuse) | No applications, so no applicant denominator; manual says not held. |

## Independent recomputations

Written from the manual without reusing the gold SQL. Test filter used `right(email, 18) <> '@test.northbank.ca'` with `IN` subqueries, half-open date bounds or `extract(year ...)`, and `count(*) FILTER` for rates. All 35 answerable questions were recomputed; every one matches the frozen result (within float rounding).

| id | independent result | frozen gold | match |
| --- | --- | --- | --- |
| C01 | 413,867,838.15 | 413,867,838.15 | yes |
| C02 | AUTO 33,942,142.67; MTG 280,464,924.79; PERS 19,250,783.08; SBL 80,209,987.61 | same | yes |
| C03 | 1.386202 | 1.3862025 | yes |
| C04 | AB 0; BC 1.315789; NS 7.142857; ON 1.550388; QC 0 | same | yes |
| C05 | 2,261 | 2,261 | yes |
| C06 | AUTO 7,746,662; MTG 58,151,446; PERS 4,998,655; SBL 17,826,751 | same | yes |
| C07 | 4,867,157.46 | 4,867,157.46 | yes |
| C08 | AB 2,186,095.39; BC 2,947,705.05; NS 1,241,786.92; ON 5,456,041.53; QC 3,199,338.78 | same | yes |
| C09 | 2,058,544.57 | 2,058,544.57 | yes |
| C10 | 7.27620754 | 7.2762075 | yes |
| C11 | 1,718 | 1,718 | yes |
| C12 | retail 2,624; small_business 478 | same | yes |
| C13 | 2,300,577.29 | 2,300,577.29 | yes |
| C14 | AUTO 0.954654; MTG 1.612903; PERS 2.123894; SBL 2.739726 | same | yes |
| C15 | 2026-01 154; 2026-02 133; 2026-03 170 | same | yes |
| C16 | AB 55,797,974.67; BC 83,083,721.02; NS 37,121,109.31; ON 149,032,294.82; QC 88,832,738.33 | same | yes |
| C17 | 62,910,193.00 | 62,910,193.00 | yes |
| C18 | AUTO 246,724.24; MTG 1,348,900.64; PERS 180,089.17; SBL 986,284.84 | same | yes |
| C19 | 12,413,329.29 | 12,413,329.29 | yes |
| C20 | 5.50393896 | 5.5039390 | yes |
| C21 | 1,040 | 1,040 | yes |
| C22 | AB 318; BC 394; NS 191; ON 770; QC 502 | same | yes |
| C23 | retail 4,373,577.67; small_business 909,724.64 | same | yes |
| C24 | Calgary 175; Halifax 183; Montreal 174; Ottawa 174; Toronto 233; Vancouver 202 | same | yes |
| C25 | 9,017,938.31 | 9,017,938.31 | yes |
| U01 | 259 | 259 | yes |
| U02 | 188 | 188 | yes |
| U03 | 9.227614 | 9.2276145 | yes |
| U04 | 267 | 267 | yes |
| U05 | 50,960,630.00 | 50,960,630.00 | yes |
| U06 | 354 | 354 | yes |
| U07 | 21,146.5667 | 21,146.5667 | yes |
| U08 | Nadir Roy 9,922,742; Elena Tremblay 8,799,220; Rania Tremblay 8,771,320 | same | yes |
| U09 | 232 | 232 | yes |
| U10 | 121,492,997.97 | 121,492,997.97 | yes |

Alternative readings that were run (for the ambiguity check):

| id | reading | result | inside tolerance? |
| --- | --- | --- | --- |
| U04 | active loans only | 233 | no |
| U05 | active SBL loans only | 44,458,803.00 | no |
| U05 | plain join to collateral (fan-out bug) | 62,108,390.00 | no (rule break) |
| U06 | bounce dated by due_date | 353 | yes |
| U10 | active mortgages only | 97,250,123.62 | no (low-risk reading) |
| U01 | including test accounts | 261 | no (rule break) |
| U02 | BETWEEN dates on a timestamp | 185 | no (rule break) |
| U02 | including test accounts | 215 | no (rule break) |
| U03 | BETWEEN dates on a timestamp | 9.2160 | yes |
| C04 | onboarding province as region | NS 8.33, BC 1.43, ON 1.53 | no (rule break) |
| C06 | fiscal Q2 (Feb to Apr 2026) | MTG 44,125,013 etc. | no (rule break) |
| C07 | including reversed payments | 4,976,681.45 | no (rule break) |
| C11 | loans.status = 'active' | 1,669 | no (rule break) |
| C19 | product SBL instead of segment | 11,744,104.27 | no (rule break) |
| U07 | including test accounts | 111,933.52 | no (rule break) |

"Rule break" means the alternative contradicts the manual, so it is a trap the question is meant to test, not an ambiguity.

## Proposed fixes

1. U04: reword to make status explicit, for example "Across all loans we have ever made (any status), how many have more than one collateral item?" Gold stays 267. Or, if current loans are wanted, "How many active loans ..." and change the gold to `status = 'active'` (233).
2. U05: reword to "What is the total principal, in dollars, of all small-business loans ever originated (any status) that have at least one piece of equipment as collateral?" Gold stays 50,960,630.00.
3. U06: optional. Reword to "How many payments bounced (were reversed) with a payment date between 1 January and 30 September 2026?" The two readings differ by 1 and both pass the 0.5% tolerance, so scoring is not affected.
4. U10: optional, same pattern: "... on all mortgages originated in 2025, whatever their current status?"
5. Rewording U04 and U05 changes question text, so the frozen file and its hash must be regenerated with freeze.py, and the change logged before any scoring run. Held-back flags are drawn by a seeded sample over ids, so they will not move.
