# Check: business_manual.md against partA_business.md (fourth run, on the files revised three times)

## Method

- Code compared every table row in both files as exact strings: all 33 table rows (names, columns, meanings), all 60 metric rows (M01 to M60), the 5 time-grain rows and the 13 dimension rows. Every source row is in the manual unchanged, except the `fiscal_calendar` cross-reference (see D5).
- Code pulled each rule R1 to R24 from the manual's bold `**Rn.**` blocks and compared it word by word with the source rule table. 22 rules match exactly. R2, R4, R11 and R15 are split into bullets; their only word differences are capital letters and full stops at the bullet breaks, plus the R4 cross-reference (D5).
- Code checked that every source prose sentence is in the manual, and listed manual sentences not in the source. Each leftover was then read by hand. They are: the migration bullets, "How the data behaves" (now 8 bullets), fiscal calendar, age bands, the not-held list (12 items, all there, same order), the Allowed / Not defined / Forbidden definitions and the notes under the reporting tables. The only differences are list layout, capital letters and the items below.

### The revised parts of the source

All revised parts from all three rounds are in the manual with the same wording:

| Revised in source | In the manual |
| --- | --- |
| `fx_rates` range now starts 2023-10-03 | `fx_rates` row and the prose copy in section 2 (line 70) both say 2023-10-03 to 2026-09-30 |
| `marketing_consents` meaning: withdrawal is a row with consent_given false; valid consent needs a consent_given true row valid on the date | Same row text |
| `loan_collateral`: appraised_value is in cents of the loan's currency | Same row text |
| "How the data behaves": the unpaid-row and paid-later sentence, the SBL quarterly installments bullet, and the early-payoff bullet (payoff in last posted row, closed_date is that payment's date) | Same text |
| R11: "payments" became "installments" | Same text |
| A1: funding paragraph, rewritten in the latest round. It now says the bank is lending-focused, deposits fund only about a tenth of its loans, mortgages are funded mainly through government-backed securitization (NHA MBS, Canada Mortgage Bonds), auto loans through auto-loan securitization, the rest through wholesale credit facilities. The loans are in the data and the funding is not. Loans are many times larger than deposits and the gap widens over time | Same five sentences, word for word, in section 1 under the sub-heading "How the bank funds its lending" (lines 26 to 28). The heading fits the rewritten paragraph, which now covers all lending, not only mortgages |
| Not-held list: "securitization and other wholesale funding" added after "employment" | Same item, same place in the section 8 list (line 401) |
| "How the data behaves": new first bullet, days_past_due on a carried-over loan can reflect installments due before 2023-11-01, which are not held | Same text, also the first bullet (line 211) |

## Differences

| ID | Location in manual | Source text | Manual text | Kind | Severity |
| --- | --- | --- | --- | --- | --- |
| D1 | Intro, line 3 | (none) | "This manual is Harbourline Bank's single source of business definitions. Read it in your first week and keep it at hand when you answer questions from the data." | added | minor |
| D2 | Intro, line 5 | "Each rule has an ID. Later artifacts point to these IDs." (A3, rules only) | "Business rules have IDs R1 to R24 and metrics have IDs M01 to M60. Other documents point to these IDs, so use them whenever you cite a rule or a metric." Extends the "point to these IDs" statement to metrics and adds an instruction. | added | minor |
| D3 | Section 2, lines 58 and 70 | Facts only in the `currencies` and `fx_rates` table rows (A2) | "The bank's currencies are CAD and USD." and a prose copy of the `fx_rates` meaning ("Exchange rates live in `fx_rates`. It holds ..."). Same facts, stated twice, including the revised 2023-10-03 start. No new meaning. Both copies must be kept in step if the range changes again. | added (restated) | minor |
| D4 | Section 6, line 149 | "33 tables. The DDL carries no comments." | "The database has 33 tables. The DDL carries no comments, so use the meanings below." (adds an instruction) | added | minor |
| D5 | Section 1 R4; section 6 `fiscal_calendar` row | "see A6"; "See A5" | "see section 7"; "See "The fiscal calendar" in section 4". Both point to the right place in the new layout. Also "catalog" became "metric catalog". | wording only (listed because it is the only table cell that differs) | minor |

Not listed as rows: the added contents list (lines 7 to 16); the sub-heading "How the bank funds its lending" over the A1 funding paragraph; rules moved out of one R1 to R24 table into topic sections (R20/R21 in section 1, R12 to R19 and R23 under "Reporting rules" in section 7); the not-held list and age bands turned into bullet lists; and heading renames ("Reference" to "Reference tables", "Fees and service" to "Fee and service tables", "What the bank does not hold" intro to "The data does not contain:"). None of these changes meaning, and every rule still applies everywhere.

## Totals

- Differences: 5
- Dropped: 0
- Changed meaning: 0
- Added: 4 (D1 to D4)
- Wording only, listed: 1 (D5)
- Must fix: 0
- Minor: 5

Every rule (R1 to R24), metric (M01 to M60), table and column meaning, "How the data behaves" fact, fiscal calendar fact, age band, not-held item and reporting table cell is in the manual with the same meaning, and no condition is dropped.
