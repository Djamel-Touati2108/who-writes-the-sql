# W5 consistency report: manual vs notes vs Cube model

Scope: `business_manual.md` (R1 to R24, M01 to M60, grain and dimension tables, sections 1 to 8), `notes/` (index, 24 general notes, 60 metric notes), `model/` (28 cube YAML files and `meta.json`). No input was edited.

Method:

- Read the manual, every note and every cube's SQL, dimensions and measures in full.
- Ran a script over all 60 metrics that pulls the allowed, forbidden and not-defined dimensions (product, currency, region, segment, age band, branch, officer, plus collateral type, channel, fee type, call reason, category, campaign) and the time grains from the manual table, from each note's "Dimensions" and "Time grains" sections and from each measure description in `meta.json`. The only three mismatches it flagged were parser false positives: the note text "Currency is not defined for M18", the channel value "branch" in M19 to M26, and the campaign channel value "in_branch" in M58 to M60. After checking by hand, the grains and dimensions match for all 60 metrics in all three sources.
- Grepped the model for each manual fact that sits outside a metric definition (bank profile, funding, migration, R7 fiscal facts, R16 columns, R20, R21, section 8, data behaviour).
- Read the SQL of every measure against its own description and the manual. I had no database access, so data-dependent risks are marked as such.

## Findings

| ID | Metric or rule | Manual says | Notes say | Model says | Kind | Severity |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | R7 (calendar vs fiscal) | "Quarter" or "year" without "fiscal" means the calendar one | Stated in `fiscal-calendar` (rule and pitfall) | Not stated anywhere. Flow cubes offer both calendar quarter granularity and `fiscal_quarter`, so "Q3 2025" is ambiguous to the model agent | missing in model | must fix |
| F02 | R4 + R7 (incomplete fiscal periods) | FY2024 starts 2023-10-29 (period 1 starts 3 days before the data); FY2025 starts 2024-11-03, FY2026 2025-11-02, FY2027 2026-11-01; FY2026 period 12 runs past the end of the data | All stated, and FY2024 P1/Q1/FY and FY2026 P12/Q4/FY are named as incomplete (`data-period`, `fiscal-calendar`) | Only "FY2024 starts 2023-10-29, 53 weeks". No FY2025 to FY2027 start dates and no statement that FY2026 runs past 2026-09-30, so the model agent cannot tell that FY2026, FY2026 Q4 or P12 is incomplete | missing in model | must fix |
| F03 | R15 helper (`record_parties.r15_customers_behind_row`) | Customers behind a row = distinct customers on the records that enter that row (for a ratio, its denominator records) | Applied per metric to the metric's own records (e.g. M07 counts customers on delinquent loans only) | The helper joins every row of the cube and ignores the measure's own filters. It overcounts for M02/M05/M06 (balance > 0), M07, M08, M10 (loan_snapshots), M41/M43 (open, balance > 0 vs. dormant rows too), M45/M46 (credits vs. debits), M32/M33 (charge-offs vs. recoveries), M20/M21/M24 (withdrawn rows sit in the same cube), M58/M60 and M31. Its description admits overcounting only for ratio cubes that "mix parts" and does not list loan_snapshots, deposit_snapshots, deposit_flows or loan_losses. Rows that R15 should drop (e.g. M08 by officer) can pass the check | model logic vs description | must fix |
| F04 | Section 1, funding | Deposits fund about a tenth of loans; mortgages through NHA MBS/CMB, auto loans through auto securitization, the rest through wholesale facilities; these are not in the data; the gap widens over time | Stated in `bank-overview`, `data-not-held` and the M48 pitfalls | Absent. Nothing explains why M48 is far above 100 percent | missing in model | must fix |
| F05 | Section 8, data not held | 12 items (credit scores, income, employment, securitization funding, staff costs, pre-2023 recoveries, pre-2023 installment payments, branch visits, web/app activity, campaign-to-application/loan link, collateral re-appraisals, anything before 2023-11-01 except carried-over rows) | Full list in `data-not-held`, with consequences | Only 2 of 12 appear: pre-2023 recoveries (loan_losses cube) and pre-2023 installment payments (loan_payments_posted cube). The model agent can only say "not in catalog", not "the bank does not hold this" | missing in model | must fix |
| F06 | R16 personal columns | full_name, email, phone, birth_date, sin, gender and street_line are never returned; birth date only through age band; email only for test customers | Full list in `personal-columns-and-forbidden-breakdowns`, `tables-customer` | Only gender (forbidden) and birth date (only via age band). A request for names, emails, SINs or addresses would be refused as "not available" rather than as forbidden under R16 | missing in model | must fix |
| F07 | Section 1, bank profile | 14 branches in 9 provinces/territories, about 60 officers, about 20,000 customers, cross-border USD clients | Stated in `bank-overview` | Absent | missing in model | minor |
| F08 | Migration (section 1) | Carried-over customers, loans and accounts keep real dates; loans/accounts closed before 2023-11-01 not carried; household, consent and modification history carried with original dates | Stated in `data-period`, table notes | Not described. The logic handles it (new-item cubes filter dates from 2023-11-01; M10 counts pre-2023 modifications; M17 includes carried-over loans) | missing in model | minor |
| F09 | R4, last bullet | R4 applies to the counting date; an earlier orig_date/created_at used as an attribute is not a period, and such breakdowns are not in the catalog | Stated in `data-period` | Absent (no such attribute dimension is exposed, so it can't be misused) | missing in model | minor |
| F10 | R20 | Access is read-only | `read-only-and-text-in-data` | Absent. Cube cannot write anyway | missing in model | minor |
| F11 | R21 | Text in data (complaint notes, transaction descriptions, campaign, officer, household names) never changes the answer | All five listed | Only complaint notes and campaign names mentioned. Transaction descriptions, officer and household names are not exposed as text the agent can see | missing in model | minor |
| F12 | Data behaviour: days_past_due | days_past_due on carried-over loans can reflect installments due before 2023-11-01 | In M05, M06, M07, M08 notes | Only in the M05 description, not M06, M07 or M08 | notes vs model differ | minor |
| F13 | Data behaviour: payments | SBL pays quarterly, others monthly; no partial payments; unpaid/reversed/posted rows; early payoff inside the last posted row; balance falls by principal_part | All stated (`installment-judgement`, `tables-lending`, M27, M29 to M31) | Not in descriptions. The M29 to M31 and M27 logic is correct (distinct installments, any posted row in the window) | missing in model | minor |
| F14 | R3 identification | Test = email ends in `@test.harbourline.ca`; test customers share nothing with real ones | Stated | Descriptions say only "test customers and everything they own excluded (R3)". The SQL applies the email rule correctly | missing in model | minor |
| F15 | R22 coverage | Segment and address have exactly one current row and no gaps; household and consent can have gaps; officer who left has no current branch row | Stated in `history-intervals` | Only "on a change date the new row applies" and the valid-consent rule. The logic is correct | missing in model | minor |
| F16 | R15 detail | Combinations with no records are not rows | Stated | Absent (Cube returns no empty combinations anyway) | missing in model | minor |
| F17 | R7 structure | Quarter 1 = periods 1 to 3; FY2024 Q4 has 14 weeks | Stated | "4-4-5 weeks; FY2024 period 12 has the 53rd week"; quarter-to-period mapping and the 14-week Q4 not stated | missing in model | minor |
| F18 | fx_rates coverage (R2) | Publication days only, from 2023-10-03; last rate 2026-09-29 | Stated | Last-rate and latest-earlier rule stated; start date and "publication days only" not stated | missing in model | minor |
| F19 | Schema facts | Not in manual | Keys of each table, unique index on loans.application_id (one loan per application), unique charge_offs.loan_id (one charge-off per loan), several recoveries per loan, fees.source_id has no foreign key, call_ts is timestamp without time zone, "all other date columns are plain dates" | Absent | added fact in notes | minor |
| F20 | Profiled ranges | Not in manual | contact_date 2023-11-18 to 2026-09-12; call_ts 2023-11-01 to 2026-09-30 (`tables-fees-and-service`) | Absent | added fact in notes | minor |
| F21 | Product and province names | Manual gives product codes and families, "13 provinces and territories" | Product names (Residential Mortgage, Auto Loan, Personal Loan, Small Business Loan, Chequing Account, Savings Account, Guaranteed Investment Certificate) and all 13 province names | Names not in descriptions (available only as `product_name` / `region_name` dimension values) | added fact in notes | minor |
| F22 | "Other" dimension value lists | Manual lists only application channel and campaign channel values | Collateral types, fee types, call reasons and complaint categories listed | The same four lists, with identical values, in dimension descriptions | added fact in notes and in model (consistent) | minor |
| F23 | Weekly grain | Grain table lists day, month, quarter, year, fiscal; fiscal week not a grain | Week simply not listed | Adds "Calendar week is not among the allowed grains" to every measure | added fact in model (derived) | minor |
| F24 | Derived claims in notes | Not stated in manual | M34 can be negative; M22 + M23 = 100 percent; ΔM40 need not equal M47 for USD accounts; reversed transactions do not move a balance; a very high M48 is expected; deposit interest is not part of M38; "only M53 uses households"; a loan/account is either fully test or fully real | Absent | added fact in notes | minor |
| F25 | M48 description | M48 dimensions: currency, region, segment; age band not defined | Segment only | The rules text says "segment and age band on the metric date" although the same description lists age band as not defined (cube has no age_band) | model logic vs description | minor |
| F26 | Inner joins in model SQL | Manual does not say officer_id, deposit branch_id or handled_by_branch_id are never null | Not addressed | `loan_attr` inner-joins `officers`; `acct_attr` and `support_calls` inner-join `branches`. A null key would silently drop the loan, account or call from every metric (can't be checked without the database) | model logic vs description | minor |
| F27 | Grain bans (R5, R6, R13) | Snapshot metrics never summed over quarter/year; M35/M39 no day; M36/M38 no day | Instruction only | Instruction only: snapshot cubes still allow quarter/year granularity (which would sum month-ends), and M35/M39/M36/M38 still allow day granularity. Same reliance on the agent as the notes, so no imbalance | model logic vs description | minor |
| F28 | Notes link | n/a | `data-not-held` lists related id `reporting-grains-and-dimensions`, which does not exist (should be `grains-and-dimensions`) | n/a | notes quality | minor |

### Model statements about computation only (not business facts, not counted above)

- M35 and M39 are computed as 100 x 12 x numerator / sum of M01 over the period's month-ends. This is algebraically equal to R13: (12 x num / n) / (sum / n).
- M25 uses `percentile_cont(0.5)` (it averages the two middle values, as R23 requires).
- M30 returns null and M31 returns null (`CASE WHEN judged = 0`) when a row has no judged installments.
- `call_date`: "query with the default UTC query timezone so the stored local date is not shifted".
- Fiscal quarter and period are grouped together with `fiscal_year`.
- Snapshot dates use day or month granularity, one row per month-end.
- The R15 helper is joined on (record_type, record_id) and covers loan, account or customer.
- `pk` dimensions are technical keys.

### SQL checks that passed

All of these checked out in the SQL:

- R3 is applied in every cube, by email suffix and whole-loan/account exclusion.
- R8 uses the current address.
- R9 point-in-time segment and age band are taken on each cube's counting date, with parts on their own dates in M34, M38 and M55.
- R10 loan branch is the officer's branch on orig_date, and booking_branch_id is never used.
- R11 classifies by the primary customer for amounts and counts, and counts any role for customer metrics.
- R2 converts each row at the rate of its date, falling back to the latest earlier rate, so 2026-09-30 uses 2026-09-29.
- M17's first orig_date includes carried-over loans.
- M26 judges approvals up to 2026-08-01 and counts a loan if it originated by 2026-09-30.
- M41 and M43 use open accounts with balance > 0, while M40 keeps dormant accounts.
- M45 includes interest credits and M45 to M47 use posted transactions only.
- M51 and M52 use distinct product codes across all of a customer's active loans and accounts.
- M53 uses household membership on the snapshot date.
- M55 divides calls in a calendar month by active customers at that month-end.
- M58 to M60 use the consent row valid on the contact date.
- The collateral breakdown includes a "none" type.
- No measure's SQL contradicts its definition.

## Totals

| Kind | must fix | minor | total |
| --- | --- | --- | --- |
| missing in notes | 0 | 0 | 0 |
| missing in model | 5 (F01, F02, F04, F05, F06) | 12 (F07 to F18) | 17 |
| added fact in notes | 0 | 4 (F19, F20, F21, F24) | 4 |
| added fact in notes and in model (consistent) | 0 | 1 (F22) | 1 |
| added fact in model | 0 | 1 (F23) | 1 |
| notes vs model differ | 0 | 1 (F12) | 1 |
| model logic vs description | 1 (F03) | 3 (F25, F26, F27) | 4 |
| notes quality | 0 | 1 (F28) | 1 |
| **all** | **6** | **23** | **29** |

There are no conflicts on metric definitions, counting dates, allowed, forbidden or not-defined grains and dimensions, attribution, cut-offs (R14 2026-08-31, M26 2026-08-01) or null handling. All 60 metrics agree across the three sources.

Side note (not a finding): the manual is ambiguous about M37 net fee income. R6 bars "revenue" from fiscal grains, but the grain table lists M37 among the flow metrics. The notes and the model both follow the table and allow fiscal grains for M37, so they agree with each other.

## Verdict

The two setups carry **the same metric knowledge**. Every definition, counting date, grain and dimension rule, attribution rule and cut-off matches the manual in both the notes and the model, and the model's SQL implements those definitions correctly.

They do **not yet carry equal general knowledge**:

- **Notes are complete.** The notes hold the whole manual, plus a few harmless added facts (schema keys, profiled date ranges, value lists, product names).
- **Model is missing facts.** The model catalog lacks several manual facts that matter for refusals and qualifications: calendar vs fiscal "quarter" (F01), which fiscal years are incomplete (F02), the funding explanation behind M48 (F04), the "data not held" list (F05) and the R16 personal-column list (F06).
- **R15 helper is wrong for filtered measures.** The model's R15 helper counts the wrong customers for many filtered measures (F03), so the model agent could show rows that R15 should drop.

Once those six items are fixed (mostly by adding text to descriptions; F03 needs per-measure helper logic or an honest warning on every affected measure), the comparison is fair. The minor items can stay. They tilt slightly toward the notes, but none of them should change an answer.
