# v2 check: manual and notes against changes.json

Method: every old_text/new_text in changes.json was checked by script against manual_v1/manual_v2 (all 40 old texts gone from v2, all 40 new texts present exactly once). All 40 changes were applied to manual_v1 by script and the result diffed with manual_v2; every extra hunk (R21, R9, R11, fx_rates row, officers row, loan_applications row, loans row, M35/M39 rows, M58/M60 rows, dimension row M12 to M18) is a legitimate consequence of a listed change. notes_v1 vs notes_v2 diffed in full; every hunk traces to a listed change, so nothing unrelated changed. Stale-term greps (old names, 10-customer threshold, 2026-08-31, current region, officer's branch, x12 annualization, consent wording, interest credits, prepayment_penalty, product codes) run over manual_v2 and notes_v2.

Totals: 23 findings, 14 must fix, 9 minor. Manual_v2 carries all 40 changes; its problems are ambiguity, not missing text.

| ID | Change | File:line | Problem | Severity |
| --- | --- | --- | --- | --- |
| F01 | E28 | notes_v2/general/attribution-and-counting.md:31 | Pitfall "Counting only primary customers in a customer count. Customer counts include all roles." contradicts line 19 and R11, where M17 now counts primary borrowers only. | must fix |
| F02 | C6 | notes_v2/index.md:126 | M58 entry still reads "Campaign contacts with valid consent"; since C6, M58 also counts all mail and in_branch contacts with or without consent. | must fix |
| F03 | C6 | notes_v2/general/tables-fees-and-service.md:32 | "Consent on the contact date decides whether a contact counts in M58 and M59 or is a breach in M60" is now wrong for mail and in_branch contacts. | must fix |
| F04 | E30 | notes_v2/metrics/M55.md:20 | Data used still takes active customers "at the month-end". The definition (line 12) and R9 line (27) say previous month-end. | must fix |
| F05 | C2 | notes_v2/general/money-and-fx.md:34, :39 | "an amount ... dated 2026-09-30 ... uses the 2026-09-29 rate" and "use 2026-09-29" are now wrong for accruals, fees, charge-offs and recoveries. Every September 2026 accrual is stamped 2026-09-30 and uses the September average. Line 34 needs to limit this to balances and other day-rate amounts. | must fix |
| F06 | C5 | notes_v2/metrics/M35.md:49; notes_v2/metrics/M39.md:51 | The second half of the pitfall, "dividing by a fixed number of months instead of the number of month-ends within the data", still gives the month-end count as the correct divisor. Under v2 R13 the divisor is the calendar days in those months. | must fix |
| F07 | C8 | notes_v2/metrics/M35.md:32; notes_v2/metrics/M39.md:32 | "region on the metric's date" for a metric counted by period. C8 says M35 and M39 classify region on each part's own date (event dates for the numerator, each month-end for the denominator). The note does not say so. | must fix |
| F08 | E5 | manual_v2.md:236 (R25); notes_v2/general/metric-populations.md:23; notes_v2/metrics/M45.md:30, :47 | M45's population is still "posted credits". The rules do not say whether interest credits belong to that population. A group whose only credits are interest credits (for example GIC by month) could show 0 or have no row, and the R15 customer count changes with the reading. | must fix |
| F09 | E1, E19, E8 | notes_v2/metrics/M01.md:12; M29.md:12; M32.md:12 | Leak: "the figure is unchanged" / "the count is unchanged" states the impact of the change. | must fix |
| F10 | E5 | notes_v2/metrics/M47.md:43 | Leak: "M47 no longer equals the change in M40" states the impact of the change. It is also inaccurate: M47 converts at txn-date rates and M40 at snapshot rates, so in CAD the two were never equal. | must fix |
| F11 | E23 | notes_v2/metrics/M52.md:43 | Leak: "M52 still counts distinct product codes" says M52's rule did not change. | must fix |
| F12 | E3 | notes_v2/metrics/M57.md:47 | Leak: "It was replaced in v2 and is no longer a catalog metric" marks M57 as a substantive replacement. | must fix |
| F13 | all material E, all C | 31 lines (listed below) | Leak by pattern: a "before v2" / "since v2" / "were counted before v2" sentence appears for each of the 15 material metric edits (E3, E5, E7, E9, E10, E12, E14, E16, E18, E20, E22, E24, E26, E28, E30) and for all 10 rule changes. No cosmetic edit has one (E2, E4, E6, E11, E15, E17, E21, E25, E27, E29 have none). A reader can sort all 30 edits by grepping "v2". | must fix |
| F14 | E1, E8, E13, E19, E23 vs E3, E22 | notes_v2/index.md:48, :56, :85, :91; M09.md:12; M52.md:12 | Leak by pattern: "(formerly X)" in the index and "Called X before v2" in the notes appear only on rename-only metrics. The renamed metrics whose definition changed (M25, M57) get neither. The index is also inconsistent: M52 is renamed but has no "formerly". | must fix |
| F15 | C8 | manual_v2.md:119 (R8) vs :86 (R9) | R8 says M35 and M39 classify region by "each part's own date", but R9's list of multi-date metrics names only M34, M38 and M55. The rules disagree on which metrics have dated parts. | minor |
| F16 | E20 | manual_v2.md:320 | "prepayment_penalty fees, which are reported outside fee income": no catalog metric reports them, so "reported" where is unclear. | minor |
| F17 | E24 | manual_v2.md:332 | M44 does not say how to treat accounts opened in the last 30 days of data, whose 30-day window is not yet over (contrast M26's "not yet judged"). The M44 note (line 42) adds a reading the manual does not state. | minor |
| F18 | E5 | manual_v2.md:52; notes_v2/general/read-only-and-text-in-data.md:24, :32 | R21 says text "never changes how a question is answered" and then gives an exception. In the note, line 24 ("does not change ... how the answer is computed") and pitfall line 32 conflict with the 'Interest' exception unless they are qualified. | minor |
| F19 | E14, E20 | manual_v2.md:231-236 (R25) | No population is stated for groups whose records are all excluded by the new rules: M36 when every accrual is non-accrual, M37 when every fee is a prepayment_penalty. It is unclear whether such a group shows 0 or has no row. | minor |
| F20 | E8 | notes_v2/metrics/M34.md:12 | Still says "gross charge-offs", but M32 is now named Gross write-offs. | minor |
| F21 | E16 | notes_v2/metrics/M51.md:42; M52.md:20 | M51 pitfall still says "toward the product codes" (it should be product families). M52 data used says "Same as M51", but M51 now also needs products.product_family and M52 does not. | minor |
| F22 | C9 | notes_v2/metrics/M32.md:20, M33.md:20, M35.md:23, M36.md:20, M39.md:23 | Data used still lists loans.orig_date, which was needed only for the old officer-branch lookup, and omits loans.booking_branch_id. The R10 lines in these notes are correct. | minor |
| F23 | C8 | notes_v2/metrics/M17.md:27; M51.md:26 | "classified by their own region, and segment and age band on [date]" keeps the old structure, where region had no date. Under v2 region is on the same date, and the wording leaves that unclear. | minor |

## Leaking sentences (v2)

Explicit judgements about the change (F09 to F12):

- notes_v2/metrics/M01.md:12: "Called "Outstanding loan balance" before v2; the figure is unchanged."
- notes_v2/metrics/M29.md:12: "Called "Installments due" before v2; the count is unchanged."
- notes_v2/metrics/M32.md:12: "Called "Gross charge-offs" before v2; the figure is unchanged."
- notes_v2/metrics/M47.md:43: "Because they are excluded, M47 no longer equals the change in M40 between month-ends."
- notes_v2/metrics/M52.md:43: "M52 still counts distinct product codes; only M51 counts product families."
- notes_v2/metrics/M57.md:47: "It was replaced in v2 and is no longer a catalog metric."

Rename markers, present only on cosmetic renames (F14):

- notes_v2/index.md:48, :56, :85, :91 ("formerly ...")
- notes_v2/metrics/M09.md:12, M52.md:12 ("called ... before v2")

Old-rule history sentences, present only on material changes (F13):

- metrics: M10.md:47, M17.md:46, M19.md:43, M24.md:42, M25.md:46, M26.md:46, M30.md:48, M35.md:49, M36.md:45, M37.md:44, M39.md:51, M44.md:42, M45.md:46, M51.md:40, M53.md:42, M55.md:45, M60.md:44
- general: attribution-and-counting.md:33, consent.md:31, counting-date.md:18, installment-judgement.md:33, money-and-fx.md:44, personal-columns-and-forbidden-breakdowns.md:24, :45, :47, ratios-and-annualization.md:28, region.md:18, :24, small-groups.md:31, tables-reference.md:38, test-customers.md:24

manual_v2.md contains no leaking text: it has no "v2", "formerly", "unchanged" or old-rule wording.

---

# Recheck (regenerated v2)

Method: I reran every check on the new changes.json, manual_v2.md and notes_v2/.
- **Changes in changes.json:** only E20 and E24 have new new_text. The other 38 entries are as before.
- **Change text in the manual:** a script checked all 40 old and new texts against the manuals. Every old text is gone from v2 and every new text appears exactly once.
- **Extra manual edits:** I applied all 40 changes to manual_v1 and diffed the result with manual_v2. Besides the consequence edits accepted earlier, the extras are a reworded R21, M35 and M39 added to R9's list, and new R25 lines for M45, M36 and M37. All of them follow from listed changes.
- **Notes:** I diffed v1 against the new v2 in full and compared that diff with the first round's diff. Every changed passage still traces to a listed change.
- **Searches rerun:** the stale-term searches, the per-metric R15/R10/R8 coverage checks, and the leak searches. For leaks I searched for v1/v2, formerly, unchanged, no longer, still, now, old, replaced, "were counted/included", renamed and similar words, then compared which edits carry which kind of text.

## Status of the 23 findings

| ID | Status | Note |
| --- | --- | --- |
| F01 | fixed | attribution-and-counting.md:31 now makes the M17 exception. |
| F02 | fixed | index.md:126 now reads "Campaign contacts allowed under R19 (mail and in_branch, or email and phone with valid consent)". |
| F03 | fixed | tables-fees-and-service.md:32 now separates email/phone from mail/in_branch. |
| F04 | fixed | M55.md:20 now says previous month-end. |
| F05 | fixed | money-and-fx.md:34, :38, :39 now limit the 2026-09-29 rule to balances and day-rate amounts, and send September 2026 accruals, fees, charge-offs and recoveries to the September average. |
| F06 | fixed | The M35.md:49 and M39.md:51 pitfalls now give the days in the months as the divisor. |
| F07 | fixed | M35.md:32 and M39.md:32 (and M34) now take region on each part's own date. counting-date.md:33 agrees. |
| F08 | fixed | R25 (manual_v2.md:236), metric-populations.md:23 and M45.md:30 now say interest-only groups have no M45 row. |
| F09 | fixed | "unchanged" removed from M01, M29 and M32. |
| F10 | fixed | M47's "no longer equals" is gone. The pitfall that replaced it is inexact (N01). |
| F11 | **open** | metrics/M52.md:43 still says "M52 still counts distinct product codes; only M51 counts product families." "Still" says M52's rule did not change, and E23 is the cosmetic edit. |
| F12 | fixed | The M57 "replaced in v2" line is gone. |
| F13 | fixed | No "before v2 / since v2" text remains anywhere in notes_v2 or manual_v2. |
| F14 | fixed | The index "(formerly ...)" tags and the "Called X before v2" sentences are gone. All renamed metrics (M01, M09, M25, M29, M32, M52, M57) are now treated the same way. |
| F15 | fixed | R9's list is now M34, M35, M38, M39, M55, matching R8. |
| F16 | fixed | The M37 row now says no catalog metric reports prepayment penalties, so a question about them is outside the catalog. M37.md:46 matches. |
| F17 | fixed | The M44 row states the end-of-data rule (accounts opened from 2026-09-01 count unless the data shows an early closure). M44.md:12 and :42 match. |
| F18 | fixed | R21 now builds the exception into one sentence. read-only-and-text-in-data.md:16 and :32 now name the exception. |
| F19 | fixed | R25 now gives the populations for M36 and M37, and the effect on M38. metric-populations.md, M36.md:28 and M37.md:27 match. |
| F20 | fixed | M34.md:12 says "gross write-offs". |
| F21 | fixed | M51.md:42 says product families. M52.md:20 is spelled out instead of "Same as M51". |
| F22 | fixed | Data used in M32, M33, M35, M36 and M39 now lists booking_branch_id. M27 dropped its unneeded orig_date. |
| F23 | fixed | M17.md:20, :27 and M51.md:20, :26 now put region on the same date as segment and age band. |

## New findings

| ID | Change | File:line | Problem | Severity |
| --- | --- | --- | --- | --- |
| N01 | E5 | notes_v2/metrics/M47.md:44 | "Interest credits change M40 but are not in M47" presents interest as the only reason M47 differs from the change in M40. For USD accounts the CAD figures also differ: M47 converts at txn_date rates and M40 at snapshot rates. | minor |
| N02 | E14 | manual_v2.md:237 (R25); notes_v2/general/metric-populations.md:24 | R25 says a group whose accruals are all on non-accrual loans has no M36 row and no interest part in M38. It does not say what M39 shows for that group (0 over its denominator, or no row), although M39 is built on M36. | minor |
| N03 | E5 | notes_v2/metrics/M45.md:31 | The R15 line still says "the posted credits in the row" without "other than interest credits". Line 30 settles the population, but the R15 line should match it. | minor |

## Leak search (explicit and by pattern)

- **Explicit:** the only remaining sentence is notes_v2/metrics/M52.md:43 ("M52 still counts distinct product codes; only M51 counts product families"). manual_v2.md has none.
- **By pattern:** none found.
  - No version words or rename markers remain.
  - Renames get the same treatment whether or not the definition changed.
  - Index entries were updated for some material edits (M17, M26, M58) and left as they were for others (M10, M19, M24, M30, M36, M37, M44, M45, M51, M53, M55), so the index does not sort cosmetic from material edits.
  - New pitfall lines and the new R25 lines only restate the v2 rules. The cosmetic edit E2 also got a reworded pitfall (M12.md:47), so pitfall edits do not sort the edits either.
  - Fixing M52.md:43 (delete it, or reword it as a plain rule, for example "M52 counts distinct product codes, not product families") removes the last leak.

## Recheck totals

- First-round findings: 22 fixed, 1 open (F11, must fix).
- New findings: 3, all minor (N01 to N03).
- Open must fix: 1 (F11). Open minor: 3.
