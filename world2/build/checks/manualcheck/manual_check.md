# Check: business_manual.md against partA_business.md (seventh run, on the files revised six times)

## Method

- Code compared every table row in both files as exact strings: all 33 table rows (names, columns, meanings), all 60 metric rows (M01 to M60), the 5 time-grain rows and the 13 dimension rows. Every source row is in the manual unchanged, except the `fiscal_calendar` cross-reference (see D5).
- Code pulled each rule R1 to R25 from the manual's bold `**Rn.**` blocks and compared it word by word with the source rule table. 22 rules match exactly. R2, R4, R11, R15 and R25 are split into bullets; their only word differences are capital letters and full stops at the bullet breaks, plus the R4 cross-reference (D5).
- Code checked that every source prose sentence is in the manual, and listed manual sentences not in the source. Each leftover was then read by hand. They are: the bank and funding paragraphs, the migration bullets, "How the data behaves" (9 bullets, same order), fiscal calendar, age bands (the 29 February sentence is split off with a full stop instead of a semicolon), the not-held list (12 items, same order), the Allowed / Not defined / Forbidden definitions and the notes under the reporting tables. The only differences are list layout, capital letters and the items below.

### The revised parts of the source

All revised parts from all six rounds are in the manual with the same wording.

| Revised in source | In the manual |
| --- | --- |
| Round 6: R25 adds "The same holds for M10 (population: active loans) and M31 (population: judged installments)." after the M09, M11, M18 sentence | Same sentence, as its own R25 bullet in the same position, right after the M09, M11, M18 bullet (line 234) |
| Round 5: new R25 (each metric has a population; a row exists only when the population has records; M07/M08 over active loans show 0; numerators of M09, M11, M18 work the same way; M32, M33, M45, M46 over their own records, no row when none) | Same text, split into an opening and three bullets, under "Reporting rules" in section 7 (lines 230 to 235) |
| Round 5: R15 population wording ("on the records of the metric's population that enter that row (R25; for a ratio, its denominator's population)") and the new sentence on counts of customers | Same text (lines 245 to 246) |
| Round 5: R13 denominator counts every month-end snapshot, including those on which the group has no balance | Same text (line 239) |
| Round 5: R2 "A fee converts from its own currency_code." | Same, as the last R2 bullet (line 69) |
| Round 5: R6 now names interest income (M36) and gross revenue (M38) | Same text (line 99) |
| Round 5: age bands: someone born on 29 February has their birthday on 1 March in other years | Same text, as its own sentence (line 122) |
| Round 5: M41: "Active deposit account" means this wherever it is used (M42, M43, M49, M51, M52) | Same row text (line 328) |
| Round 5: M17: a returning customer whose earlier loans all closed before 2023-11-01 counts as new | Same row text (line 284) |
| Round 5: rules now R1 to R25 | Manual intro says "R1 to R25" (line 5) |
| Round 4: `fx_rates` 2026-09-29 last-rate note; no partial payments; R14 unjudged sentence; M17 loan-attribute classification; M26 cut-off wording; collateral "none"; M48 attribution note; M50 product not defined | All the same text (lines 71, 158, 217, 241, 284, 298, 385, 392, 393) |
| Round 3: A1 funding paragraph | Same five sentences in section 1 under "How the bank funds its lending" |
| Round 2: not-held item "securitization and other wholesale funding"; days_past_due on carried-over loans | Same text (lines 411 and 212) |
| Round 1: `fx_rates` range from 2023-10-03; `marketing_consents` consent_given meaning; `loan_collateral` appraised_value currency; unpaid-row, SBL quarterly and early-payoff facts; R11 "installments" | All the same text |

## Differences

| ID | Location in manual | Source text | Manual text | Kind | Severity |
| --- | --- | --- | --- | --- | --- |
| D1 | Intro, line 3 | (none) | "This manual is Harbourline Bank's single source of business definitions. Read it in your first week and keep it at hand when you answer questions from the data." | added | minor |
| D2 | Intro, line 5 | "Each rule has an ID. Later artifacts point to these IDs." (A3, rules only) | "Business rules have IDs R1 to R25 and metrics have IDs M01 to M60. Other documents point to these IDs, so use them whenever you cite a rule or a metric." Extends the "point to these IDs" statement to metrics and adds an instruction. The R1 to R25 range is correct. | added | minor |
| D3 | Section 2, lines 58 and 71 | Facts only in the `currencies` and `fx_rates` table rows (A2) | "The bank's currencies are CAD and USD." and a prose copy of the `fx_rates` meaning, including the 2026-09-29 last-rate note. Same facts, stated twice. No new meaning. Both copies must be kept in step if the source changes again. | added (restated) | minor |
| D4 | Section 6, line 150 | "33 tables. The DDL carries no comments." | "The database has 33 tables. The DDL carries no comments, so use the meanings below." (adds an instruction) | added | minor |
| D5 | Section 1 R4 (line 46); section 6 `fiscal_calendar` row (line 156) | "see A6"; "See A5" | "see section 7"; "See "The fiscal calendar" in section 4". Both point to the right place in the new layout. Also "catalog" became "metric catalog". | wording only (listed because it is the only table cell that differs) | minor |

Not listed as rows: the added contents list (lines 7 to 16); the sub-heading "How the bank funds its lending" over the A1 funding paragraph; rules moved out of one rule table into topic sections (R20/R21 in section 1, R12 to R19, R23 and R25 under "Reporting rules" in section 7, with R25 placed first); the not-held list and age bands turned into bullet lists; and heading renames ("Reference" to "Reference tables", "Fees and service" to "Fee and service tables", "What the bank does not hold" intro to "The data does not contain:"). None of these changes meaning, and every rule still applies everywhere.

## Totals

- Differences: 5
- Dropped: 0
- Changed meaning: 0
- Added: 4 (D1 to D4)
- Wording only, listed: 1 (D5)
- Must fix: 0
- Minor: 5

Every rule (R1 to R25), metric (M01 to M60), table and column meaning, "How the data behaves" fact, fiscal calendar fact, age band (with the 29 February note), not-held item and reporting table cell is in the manual with the same meaning, and no condition is dropped.
