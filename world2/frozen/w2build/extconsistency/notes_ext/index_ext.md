---
id: index_ext
title: Harbourline Bank extended metrics index
type: concept
related: [index, grains-and-dimensions, metric-populations, counting-date, data-period]
---

# Harbourline Bank extended metrics

One note per extended metric, E001 to E140, as defined in the addendum to section 7 of the analyst manual. Each is a variant of a base metric (M01 to M60): one attribute fixed, a different days-past-due threshold, a trailing window, a year-over-year change, a primary-only count, or a ratio or median built from base metrics. Every rule of the manual applies unchanged; each note says how its variant applies them. A version cannot be broken down or filtered by the attribute it fixes (for a product version this covers product family too); use the base metric for that.

## Loan product versions

- `metrics/E001.md`: Outstanding loan balance, MTG (M01).
- `metrics/E002.md`: Outstanding loan balance, AUTO (M01).
- `metrics/E003.md`: Outstanding loan balance, PERS (M01).
- `metrics/E004.md`: Outstanding loan balance, SBL (M01).
- `metrics/E005.md`: Active loans, MTG (M02).
- `metrics/E006.md`: Active loans, AUTO (M02).
- `metrics/E007.md`: Active loans, PERS (M02).
- `metrics/E008.md`: Active loans, SBL (M02).
- `metrics/E009.md`: 90-day delinquency rate, MTG (M06), count-based.
- `metrics/E010.md`: 90-day delinquency rate, AUTO (M06), count-based.
- `metrics/E011.md`: 90-day delinquency rate, PERS (M06), count-based.
- `metrics/E012.md`: 90-day delinquency rate, SBL (M06), count-based.
- `metrics/E013.md`: 90-day delinquent balance, MTG (M08); 0 when none qualifies.
- `metrics/E014.md`: 90-day delinquent balance, AUTO (M08); 0 when none qualifies.
- `metrics/E015.md`: 90-day delinquent balance, PERS (M08); 0 when none qualifies.
- `metrics/E016.md`: 90-day delinquent balance, SBL (M08); 0 when none qualifies.
- `metrics/E017.md`: New loans, MTG (M12), `orig_date` from 2023-11-01.
- `metrics/E018.md`: New loans, AUTO (M12), `orig_date` from 2023-11-01.
- `metrics/E019.md`: New loans, PERS (M12), `orig_date` from 2023-11-01.
- `metrics/E020.md`: New loans, SBL (M12), `orig_date` from 2023-11-01.
- `metrics/E021.md`: New loan volume, MTG (M13).
- `metrics/E022.md`: New loan volume, AUTO (M13).
- `metrics/E023.md`: New loan volume, PERS (M13).
- `metrics/E024.md`: New loan volume, SBL (M13).
- `metrics/E025.md`: Collections, MTG (M27).
- `metrics/E026.md`: Collections, AUTO (M27).
- `metrics/E027.md`: Collections, PERS (M27).
- `metrics/E028.md`: Collections, SBL (M27).
- `metrics/E029.md`: Gross charge-offs, MTG (M32); no row without charge-offs.
- `metrics/E030.md`: Gross charge-offs, AUTO (M32); no row without charge-offs.
- `metrics/E031.md`: Gross charge-offs, PERS (M32); no row without charge-offs.
- `metrics/E032.md`: Gross charge-offs, SBL (M32); no row without charge-offs.
- `metrics/E033.md`: Interest income, MTG (M36); no day, no fiscal grain.
- `metrics/E034.md`: Interest income, AUTO (M36); no day, no fiscal grain.
- `metrics/E035.md`: Interest income, PERS (M36); no day, no fiscal grain.
- `metrics/E036.md`: Interest income, SBL (M36); no day, no fiscal grain.

## Currency versions (reported in CAD)

- `metrics/E037.md`: Outstanding loan balance, CAD loans (M01).
- `metrics/E038.md`: Outstanding loan balance, USD loans (M01), snapshot-date rate.
- `metrics/E039.md`: New loan volume, CAD loans (M13).
- `metrics/E040.md`: New loan volume, USD loans (M13), `orig_date` rate.
- `metrics/E041.md`: Collections, CAD loans (M27).
- `metrics/E042.md`: Collections, USD loans (M27), `paid_date` rate.
- `metrics/E043.md`: Deposit balance, CAD accounts (M40), open and dormant.
- `metrics/E044.md`: Deposit balance, USD accounts (M40), snapshot-date rate.
- `metrics/E045.md`: Deposit inflows, CAD accounts (M45).
- `metrics/E046.md`: Deposit inflows, USD accounts (M45), `txn_date` rate.
- `metrics/E047.md`: Deposit outflows, CAD accounts (M46).
- `metrics/E048.md`: Deposit outflows, USD accounts (M46), `txn_date` rate.

## Trailing 3-month and 12-month versions (as of a month-end D)

- `metrics/E049.md`: Trailing 3-month new loans (M12).
- `metrics/E050.md`: Trailing 12-month new loans (M12).
- `metrics/E051.md`: Trailing 3-month new loan volume (M13).
- `metrics/E052.md`: Trailing 12-month new loan volume (M13).
- `metrics/E053.md`: Trailing 3-month collections (M27).
- `metrics/E054.md`: Trailing 12-month collections (M27).
- `metrics/E055.md`: Trailing 3-month gross charge-offs (M32).
- `metrics/E056.md`: Trailing 12-month gross charge-offs (M32).
- `metrics/E057.md`: Trailing 3-month net charge-offs (M34), each part on its own date.
- `metrics/E058.md`: Trailing 12-month net charge-offs (M34), each part on its own date.
- `metrics/E059.md`: Trailing 3-month interest income (M36); fiscal grain forbidden.
- `metrics/E060.md`: Trailing 12-month interest income (M36); fiscal grain forbidden.
- `metrics/E061.md`: Trailing 3-month net fee income (M37).
- `metrics/E062.md`: Trailing 12-month net fee income (M37).
- `metrics/E063.md`: Trailing 3-month gross revenue (M38); fiscal grain forbidden.
- `metrics/E064.md`: Trailing 12-month gross revenue (M38); fiscal grain forbidden.
- `metrics/E065.md`: Trailing 3-month support calls (M54).
- `metrics/E066.md`: Trailing 12-month support calls (M54).
- `metrics/E067.md`: Trailing 3-month complaints opened (M56); no officer (R18).
- `metrics/E068.md`: Trailing 12-month complaints opened (M56); no officer (R18).

## Deposit product versions

- `metrics/E069.md`: Deposit balance, CHQ (M40), open and dormant.
- `metrics/E070.md`: Deposit balance, SAV (M40), open and dormant.
- `metrics/E071.md`: Deposit balance, GIC (M40), open and dormant.
- `metrics/E072.md`: Active deposit accounts, CHQ (M41).
- `metrics/E073.md`: Active deposit accounts, SAV (M41).
- `metrics/E074.md`: Active deposit accounts, GIC (M41).
- `metrics/E075.md`: New deposit accounts, CHQ (M44), `opened_date` from 2023-11-01.
- `metrics/E076.md`: New deposit accounts, SAV (M44), `opened_date` from 2023-11-01.
- `metrics/E077.md`: New deposit accounts, GIC (M44), `opened_date` from 2023-11-01.
- `metrics/E078.md`: Deposit inflows, CHQ (M45).
- `metrics/E079.md`: Deposit inflows, SAV (M45), interest credits included.
- `metrics/E080.md`: Deposit inflows, GIC (M45), interest credits included.
- `metrics/E081.md`: Deposit outflows, CHQ (M46).
- `metrics/E082.md`: Deposit outflows, SAV (M46).
- `metrics/E083.md`: Deposit outflows, GIC (M46).

## Segment versions (segment on the counted date)

- `metrics/E084.md`: Outstanding loan balance, retail (M01), primary customer's segment.
- `metrics/E085.md`: Outstanding loan balance, premier (M01), primary customer's segment.
- `metrics/E086.md`: Outstanding loan balance, private (M01), primary customer's segment.
- `metrics/E087.md`: Outstanding loan balance, small_business (M01), primary customer's segment.
- `metrics/E088.md`: New loans, retail (M12), segment on `orig_date`.
- `metrics/E089.md`: New loans, premier (M12), segment on `orig_date`.
- `metrics/E090.md`: New loans, private (M12), segment on `orig_date`.
- `metrics/E091.md`: New loans, small_business (M12), segment on `orig_date`.
- `metrics/E092.md`: New loan volume, retail (M13), segment on `orig_date`.
- `metrics/E093.md`: New loan volume, premier (M13), segment on `orig_date`.
- `metrics/E094.md`: New loan volume, private (M13), segment on `orig_date`.
- `metrics/E095.md`: New loan volume, small_business (M13), segment on `orig_date`.
- `metrics/E096.md`: Approval rate, retail (M22), applicant's segment on `decision_date`; no age band.
- `metrics/E097.md`: Approval rate, premier (M22), applicant's segment on `decision_date`; no age band.
- `metrics/E098.md`: Approval rate, private (M22), applicant's segment on `decision_date`; no age band.
- `metrics/E099.md`: Approval rate, small_business (M22), applicant's segment on `decision_date`; no age band.
- `metrics/E100.md`: Active customers, retail (M49), each customer's own segment.
- `metrics/E101.md`: Active customers, premier (M49), each customer's own segment.
- `metrics/E102.md`: Active customers, private (M49), each customer's own segment.
- `metrics/E103.md`: Active customers, small_business (M49), each customer's own segment.
- `metrics/E104.md`: Multi-product customers, retail (M51).
- `metrics/E105.md`: Multi-product customers, premier (M51).
- `metrics/E106.md`: Multi-product customers, private (M51).
- `metrics/E107.md`: Multi-product customers, small_business (M51).

## 60-day and 120-day versions

- `metrics/E108.md`: 60-day delinquency rate (M05 threshold version), count-based.
- `metrics/E109.md`: 120-day delinquency rate (M05 threshold version), count-based.
- `metrics/E110.md`: 60-day delinquent balance (M07 threshold version); 0 when none qualifies.
- `metrics/E111.md`: 120-day delinquent balance (M07 threshold version); 0 when none qualifies.
- `metrics/E112.md`: 60-day delinquent balance share (M09 threshold version), E110 / M01.
- `metrics/E113.md`: 120-day delinquent balance share (M09 threshold version), E111 / M01.

## Channel versions (application channel)

- `metrics/E114.md`: Applications received, branch channel (M19).
- `metrics/E115.md`: Applications received, online channel (M19).
- `metrics/E116.md`: Applications received, broker channel (M19).
- `metrics/E117.md`: Approvals, branch channel (M21).
- `metrics/E118.md`: Approvals, online channel (M21).
- `metrics/E119.md`: Approvals, broker channel (M21).
- `metrics/E120.md`: Approval rate, branch channel (M22).
- `metrics/E121.md`: Approval rate, online channel (M22).
- `metrics/E122.md`: Approval rate, broker channel (M22).

## Year-over-year change

- `metrics/E123.md`: Outstanding loan balance, year-over-year change (M01); first comparable date 2024-11-30.
- `metrics/E124.md`: New loan volume, year-over-year change (M13); calendar and fiscal grains.
- `metrics/E125.md`: Collections, year-over-year change (M27); calendar and fiscal grains.
- `metrics/E126.md`: Interest income, year-over-year change (M36); calendar grains only.
- `metrics/E127.md`: Deposit balance, year-over-year change (M40); first comparable date 2024-11-30.
- `metrics/E128.md`: Active customers, year-over-year change (M49); first comparable date 2024-11-30.

## Primary-only versions

- `metrics/E129.md`: Active primary borrowers (M03, primary role only).
- `metrics/E130.md`: Primary depositors (M42, primary role only).
- `metrics/E131.md`: Active primary customers (M49, primary role only).

## Medians and ratios built from base metrics

- `metrics/E132.md`: Median new loan size, over the loans of M12 (R23).
- `metrics/E133.md`: Median deposit balance, over the accounts of M41 (R23).
- `metrics/E134.md`: Applications per 1,000 active customers (M19 / M49), calendar month only; no age band.
- `metrics/E135.md`: Collections as a share of scheduled amount due (M27 / installments of M29); can exceed 100.
- `metrics/E136.md`: Net fee income per active customer (M37 / M49), calendar month only.
- `metrics/E137.md`: Interest income per active loan (M36 / M02), calendar month only.
- `metrics/E138.md`: Deposit balance per depositor (M40 / M42), same snapshot date.
- `metrics/E139.md`: Active loans per active borrower (M02 / M03), same snapshot date.
- `metrics/E140.md`: Complaints per 1,000 active customers (M56 / M49), calendar month only; no officer.
