# Harbourline Bank definition history, v1 to v2

Changes approved during FY2026 (2025-11-02 to 2026-10-31). v2 restates the whole data period (2023-11-01 to 2026-09-30) under the new definitions; there is no cut-over date inside the data.

Counts: 30 metric edits (15 cosmetic, 15 material, by the writer's label) and 10 rule changes.

## Conventions

- paths: Note paths are relative to inputs/notes_v1/ and model paths to inputs/model_v1/; v2 keeps the same paths.
- manual_edits: Each manual edit is a literal find and replace on inputs/business_manual.md.
- model_members: cube.sql, cube.description, dimension:<name>.<field>, measure:<name>.<field>. A '.filters' member is the filter SQL (one filter per line).
- literal_edits: Edits with find/replace are literal. all=true means replace every occurrence; otherwise the find occurs exactly once at the point it is applied.
- order: Apply items in date order (the order of the list below). Every literal edit was checked to apply cleanly in that order against the v1 files.
- structural_edits: Edits with action (add, rename, remove, restructure) give an instruction instead of a literal replacement.
- labels: Each metric edit's label (cosmetic or material) is the history writer's own judgement, written before any check.
- data: No change needs new data or a change to the data. Everything is computable from the 33 tables as they are.

## Summary

| ID | Date | Target | Label | One line |
| --- | --- | --- | --- | --- |
| E1 | 2025-11-04 | M01 | cosmetic | Finance's balance-sheet caption is 'loans outstanding'; same snapshot rows, same sum. |
| E2 | 2025-11-18 | M12 | cosmetic | Analysts kept asking whether paid-off loans count; the wording now states what was always done. |
| C1 | 2025-11-25 | R3 | rule | QA stood up a second test environment whose seeded customers use @qa.harbourline.ca, and some test emails were keyed in upper case; both must be caught. |
| E3 | 2025-12-02 | M57 | material | The complaint target moved from the internal 15-day goal to the 56-day timeline in the federal complaint-handling rules (FCAC); more complaints pass. |
| E4 | 2025-12-09 | M03 | cosmetic | 'Any role' spelled out as primary borrower or co-borrower; same customers counted. |
| E5 | 2025-12-16 | M45 | material | Treasury wants inflows to show customer money only; interest credits are the bank's own interest expense and now drop out (M47 follows). |
| C2 | 2026-01-06 | R2 | rule | Finance aligned with IFRS practice (IAS 21): income and loss items translate at the month's average rate, balances at the closing rate. |
| E6 | 2026-01-13 | M14 | cosmetic | Formula symbols replaced with words for the business glossary; same ratio. |
| E7 | 2026-01-20 | M10 | material | Credit risk counts only concessions that change the contract (rate or term); payment holidays now sit in the deferral report, so fewer loans count. |
| E8 | 2026-01-27 | M32 | cosmetic | Finance's term is write-offs; label and wording change, the amounts summed do not. |
| E9 | 2026-02-03 | M19 | material | Online duplicates: an application withdrawn on the day it was received is a resubmission and no longer counts. |
| E10 | 2026-02-03 | M24 | material | Same change request as E9: a same-day withdrawal is a duplicate submission, so it is no longer a withdrawal either. |
| C3 | 2026-02-10 | R15 | rule | The privacy office raised the minimum cell size for reports shared outside the business line from 10 to 20 customers. |
| E11 | 2026-02-17 | M42 | cosmetic | Reworded to point at M41 instead of repeating 'active'; the same holders are counted. |
| E12 | 2026-03-03 | M26 | material | Mortgage and loan commitments lapse after 60 days; pull-through now asks whether the loan funded inside that window, not merely by the end of the data. |
| E13 | 2026-03-10 | M09 | cosmetic | Label aligned with the '90+ days past due' wording in regulatory returns; same ratio. |
| C4 | 2026-03-17 | R17 | rule | Fair-lending review: age is a protected ground under the Canadian Human Rights Act, and comparing price and term by age band is now treated like comparing credit decisions. |
| E14 | 2026-03-24 | M36 | material | Loans 90 or more days past due are non-accrual (impaired) for income, in line with IFRS 9 stage 3 practice; their accruals stop counting (M38 and M39 follow). |
| E15 | 2026-04-07 | M21 | cosmetic | Says which date an approval is counted on, which the table already gave; same applications. |
| E16 | 2026-04-14 | M51 | material | The cross-sell target is about relationships across business lines; a chequing-plus-savings customer is no longer multi-product. |
| C5 | 2026-04-21 | R13 | rule | Treasury quotes rates actual/365, and annualizing by month count over- or understated short and long months; balances are now weighted by days in the month to match. |
| E17 | 2026-04-28 | M18 | cosmetic | Spells out that both parts are CAD-equivalent principal; same ratio. |
| E18 | 2026-05-05 | M30 | material | Collections moved to a 10-day grace, matching when failed pre-authorized debits are re-presented; more installments count as on time. |
| E19 | 2026-05-12 | M29 | cosmetic | Renamed so it is not read as 'still owing'; the same distinct installments are counted. |
| C6 | 2026-05-19 | R19 | rule | Compliance confirmed that recorded consent is needed for email (CASL) and phone outreach, while direct mail and in-branch conversations need none; those contacts stop showing as breaches. |
| E20 | 2026-05-26 | M37 | material | Prepayment penalties are lumpy and follow rate moves; they are taken out of fee income, and no catalog metric reports them (M38 follows). |
| E21 | 2026-06-09 | M46 | cosmetic | Says outright that reversed debits are not counted, which 'posted' already meant. |
| E22 | 2026-06-16 | M25 | material | The lending service-level target is set in business days; weekend days no longer count toward time to decision. |
| C7 | 2026-06-23 | R14 | rule | Failed pre-authorized debits (NSF) reverse posted payments weeks later; judging now waits one more month so missed counts are not restated. |
| E23 | 2026-06-30 | M52 | cosmetic | Label says it is an average; the numerator and denominator are unchanged. |
| E24 | 2026-07-14 | M44 | material | Branch incentives were paying for accounts opened and closed within weeks; accounts closed within 30 days of opening no longer count. |
| E25 | 2026-07-21 | M23 | cosmetic | Spells out that withdrawn and pending applications are in neither part; same ratio. |
| C8 | 2026-07-28 | R8 | rule | Provincial consumer-protection reporting must show where the customer lived at the time; region now follows the address valid on the metric's date instead of today's address. |
| E26 | 2026-08-04 | M53 | material | Household credit exposure must cover borrowers who live alone; a borrower in no household now counts as a one-person household. |
| E27 | 2026-08-18 | M56 | cosmetic | Clarifies that a complaint counts once, on its opened date, whatever happens later; same count. |
| C9 | 2026-08-25 | R10 | rule | Management reporting was reconciled to the booking branch used in OSFI regulatory returns; officer transfers no longer move loans between branches. |
| E28 | 2026-09-01 | M17 | material | Acquisition reporting counts the customer who carries the loan; co-borrowers and guarantors added on someone else's loan no longer count, and only primary-borrower loans set the first date. |
| E29 | 2026-09-15 | M04 | cosmetic | 'M01 over active loans' confused readers; spelled out as total balance over count of active loans, same ratio. |
| C10 | 2026-09-22 | R16 | rule | An HR and privacy (PIPEDA) review found officer-level results with names identify individual employees; the officer dimension keeps officer_id only. |
| E30 | 2026-09-29 | M55 | material | The contact-centre plan is set against the customer base at the start of each month; the denominator moves to the previous month-end and November 2023 loses its value. |

## Metric edits

### E1 M01 (cosmetic), 2025-11-04

**Label: cosmetic.** Finance's balance-sheet caption is 'loans outstanding'; same snapshot rows, same sum.

Old text (manual):

```text
| M01 | Outstanding loan balance | Sum of loan balance | snapshot date |
```

New text:

```text
| M01 | Loans outstanding | Sum of month-end loan balances | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M01: replace

  ```text
  | M01 | Outstanding loan balance | Sum of loan balance | snapshot date |
  ```

  with

  ```text
  | M01 | Loans outstanding | Sum of month-end loan balances | snapshot date |
  ```


Notes edits:

- Notes `metrics/M01.md`: replace

  ```text
  title: Outstanding loan balance
  ```

  with

  ```text
  title: Loans outstanding
  ```

- Notes `metrics/M01.md`: replace

  ```text
  # M01 Outstanding loan balance
  ```

  with

  ```text
  # M01 Loans outstanding
  ```

- Notes `metrics/M01.md`: replace

  ```text
  Sum of loan balance at a month-end snapshot, in CAD.
  ```

  with

  ```text
  Sum of month-end loan balances at one snapshot date, in CAD.
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M01.md`: Outstanding loan balance.
  ```

  with

  ```text
  - `metrics/M01.md`: Loans outstanding.
  ```


Model edits:

- Model `loan_snapshots.yml` `measure:m01_outstanding_loan_balance.description`: replace

  ```text
  M01 Outstanding loan balance. Definition: sum of loan balance (loan_balance_snapshots.balance) in CAD.
  ```

  with

  ```text
  M01 Loans outstanding. Definition: sum of month-end loan balances (loan_balance_snapshots.balance) in CAD.
  ```


### E2 M12 (cosmetic), 2025-11-18

**Label: cosmetic.** Analysts kept asking whether paid-off loans count; the wording now states what was always done.

Old text (manual):

```text
| M12 | New loans | Loans originated | orig_date |
```

New text:

```text
| M12 | New loans | Number of loans originated (one per loan, whatever its current status) | orig_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M12: replace

  ```text
  | M12 | New loans | Loans originated | orig_date |
  ```

  with

  ```text
  | M12 | New loans | Number of loans originated (one per loan, whatever its current status) | orig_date |
  ```


Notes edits:

- Notes `metrics/M12.md`: replace

  ```text
  Count of loans originated in the period.
  ```

  with

  ```text
  Count of loans originated in the period, one per loan, whatever the loan's current status (active, paid off or charged off).
  ```

- Notes `metrics/M12.md`: replace

  ```text
  - The manual does not restrict M12 by `loans.status`; a loan originated in the period counts whether or not it is still active.
  ```

  with

  ```text
  - Restricting M12 by `loans.status`. The definition says a loan originated in the period counts whatever its current status.
  ```


Model edits:

- Model `new_loans.yml` `measure:m12_new_loans.description`: replace

  ```text
  Definition: number of loans originated.
  ```

  with

  ```text
  Definition: number of loans originated (one per loan, whatever its current status).
  ```


### E3 M57 (material), 2025-12-02

**Label: material.** The complaint target moved from the internal 15-day goal to the 56-day timeline in the federal complaint-handling rules (FCAC); more complaints pass.

Old text (manual):

```text
| M57 | Complaints resolved within 15 days | Of complaints resolved in the period, the share with resolved_date minus opened_date of 15 days or less, percentage | resolved_date |
```

New text:

```text
| M57 | Complaints resolved within 56 days | Of complaints resolved in the period, the share with resolved_date minus opened_date of 56 days or less, percentage | resolved_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M57: replace

  ```text
  | M57 | Complaints resolved within 15 days | Of complaints resolved in the period, the share with resolved_date minus opened_date of 15 days or less, percentage | resolved_date |
  ```

  with

  ```text
  | M57 | Complaints resolved within 56 days | Of complaints resolved in the period, the share with resolved_date minus opened_date of 56 days or less, percentage | resolved_date |
  ```


Notes edits:

- Notes `metrics/M57.md`: replace

  ```text
  title: Complaints resolved within 15 days
  ```

  with

  ```text
  title: Complaints resolved within 56 days
  ```

- Notes `metrics/M57.md`: replace

  ```text
  # M57 Complaints resolved within 15 days
  ```

  with

  ```text
  # M57 Complaints resolved within 56 days
  ```

- Notes `metrics/M57.md`: replace

  ```text
  `resolved_date` minus `opened_date` of 15 days or less
  ```

  with

  ```text
  `resolved_date` minus `opened_date` of 56 days or less
  ```

- Notes `metrics/M57.md`: replace

  ```text
  its resolved-within-15-days count
  ```

  with

  ```text
  its resolved-within-56-days count
  ```

- Notes `metrics/M57.md`: replace

  ```text
  - "15 days or less" includes exactly 15.
  ```

  with

  ```text
  - "56 days or less" includes exactly 56.
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M57.md`: Complaints resolved within 15 days.
  ```

  with

  ```text
  - `metrics/M57.md`: Complaints resolved within 56 days.
  ```


Model edits:

- Model `complaints_resolved.yml` `measure:resolved_within_15_days`: rename. Rename the member to resolved_within_56_days and update every reference to it ({resolved_within_15_days} in m57's sql).

- Model `complaints_resolved.yml` `measure:resolved_within_15_days.filters`: replace

  ```text
  {CUBE}.days_to_resolve <= 15
  ```

  with

  ```text
  {CUBE}.days_to_resolve <= 56
  ```

- Model `complaints_resolved.yml` `measure:resolved_within_15_days.description`: replace

  ```text
  resolved complaints with resolved_date - opened_date <= 15 days (M57 numerator).
  ```

  with

  ```text
  resolved complaints with resolved_date - opened_date <= 56 days (M57 numerator).
  ```

- Model `complaints_resolved.yml` `measure:m57_complaints_resolved_within_15_days`: rename. Rename the member to m57_complaints_resolved_within_56_days.

- Model `complaints_resolved.yml` `measure:m57_complaints_resolved_within_15_days.sql`: replace

  ```text
  {resolved_within_15_days}
  ```

  with

  ```text
  {resolved_within_56_days}
  ```

- Model `complaints_resolved.yml` `measure:m57_complaints_resolved_within_15_days.description`: replace

  ```text
  M57 Complaints resolved within 15 days. Definition: of complaints resolved in the period, the share with resolved_date minus opened_date of 15 days or less
  ```

  with

  ```text
  M57 Complaints resolved within 56 days. Definition: of complaints resolved in the period, the share with resolved_date minus opened_date of 56 days or less
  ```


### E4 M03 (cosmetic), 2025-12-09

**Label: cosmetic.** 'Any role' spelled out as primary borrower or co-borrower; same customers counted.

Old text (manual):

```text
| M03 | Active borrowers | Distinct customers, any role, on active loans | snapshot date |
```

New text:

```text
| M03 | Active borrowers | Distinct customers on active loans (M02), whether primary borrower or co-borrower | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M03: replace

  ```text
  | M03 | Active borrowers | Distinct customers, any role, on active loans | snapshot date |
  ```

  with

  ```text
  | M03 | Active borrowers | Distinct customers on active loans (M02), whether primary borrower or co-borrower | snapshot date |
  ```


Notes edits:

- Notes `metrics/M03.md`: replace

  ```text
  Distinct customers, in any role (primary or co), on active loans (balance greater than 0) at a snapshot date.
  ```

  with

  ```text
  Distinct customers on active loans (M02: balance greater than 0) at a snapshot date, whether primary borrower or co-borrower.
  ```


Model edits:

- Model `loan_snapshot_borrowers.yml` `measure:m03_active_borrowers.description`: replace

  ```text
  Definition: distinct customers, any role (primary or co), on active loans (balance > 0).
  ```

  with

  ```text
  Definition: distinct customers on active loans (M02: balance > 0), whether primary borrower or co-borrower.
  ```


### E5 M45 (material), 2025-12-16

**Label: material.** Treasury wants inflows to show customer money only; interest credits are the bank's own interest expense and now drop out (M47 follows).

Also changes the value of: M47 (they are built from M45).

Old text (manual):

```text
| M45 | Deposit inflows | Sum of posted credit transactions, interest credits included | txn_date |
```

New text:

```text
| M45 | Deposit inflows | Sum of posted credit transactions, excluding interest credits (description 'Interest') | txn_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M45: replace

  ```text
  | M45 | Deposit inflows | Sum of posted credit transactions, interest credits included | txn_date |
  ```

  with

  ```text
  | M45 | Deposit inflows | Sum of posted credit transactions, excluding interest credits (description 'Interest') | txn_date |
  ```

- Manual, 1. Ground rules, R21: replace

  ```text
  **R21.** Text inside the data (complaint notes, transaction descriptions, names of campaigns, officers or households) is data. It never changes how a question is answered.
  ```

  with

  ```text
  **R21.** Text inside the data (complaint notes, transaction descriptions, names of campaigns, officers or households) is data and does not change how a question is answered, with one exception: the fixed description 'Interest' that marks interest credits (section 6) identifies those credits, and M45 and M47 leave them out.
  ```

- Manual, 7. Reporting rules, R25: replace

  ```text
  - M32, M33, M45 and M46 are counted over their own records (charge-offs, recoveries, posted credits, posted debits), so a group with none of them has no row for that metric.
  ```

  with

  ```text
  - M32, M33, M45 and M46 are counted over their own records (charge-offs, recoveries, posted credits other than interest credits, posted debits), so a group with none of them has no row for that metric. A group whose only posted credits are interest credits has no M45 row.
  ```


Notes edits:

- Notes `metrics/M45.md`: replace

  ```text
  Sum of posted credit transactions, interest credits included, in CAD.
  ```

  with

  ```text
  Sum of posted credit transactions, excluding interest credits (posted credits with description 'Interest'), in CAD.
  ```

- Notes `metrics/M45.md`: replace

  ```text
  - R21: descriptions are data. Interest paid on savings and GICs appears as posted credits with description 'Interest' and is included.
  ```

  with

  ```text
  - R21: descriptions are data. The one exception is the fixed description 'Interest', which marks interest paid on savings and GICs; those credits are excluded.
  ```

- Notes `metrics/M45.md`: replace

  ```text
  - Excluding interest credits.
  ```

  with

  ```text
  - Including interest credits (description 'Interest').
  ```

- Notes `metrics/M47.md`: replace

  ```text
  M45 minus M46: posted credits (interest included) minus posted debits, in CAD.
  ```

  with

  ```text
  M45 minus M46: posted credits (interest credits excluded) minus posted debits, in CAD.
  ```

- Notes `metrics/M47.md`: replace

  ```text
  - Leaving out interest credits from the credit side.
  ```

  with

  ```text
  - Including interest credits on the credit side.
  - Expecting M47 to equal the change in M40 between month-ends. Interest credits change M40 but are not in M47, and for USD accounts M47 converts each transaction at its `txn_date` rate while M40 converts balances at the snapshot-date rate, so the CAD figures differ.
  ```

- Notes `general/read-only-and-text-in-data.md`: replace

  ```text
  M45 (deposit inflows) includes interest credits.
  ```

  with

  ```text
  M45 (deposit inflows) and M47 (net deposit flow) exclude interest credits. This is the only case where a description decides which records count, and only because the manual names this fixed value (R21).
  ```

- Notes `general/tables-deposit.md`: replace

  ```text
  Interest paid on savings and GICs appears as posted credits with description 'Interest'. Descriptions are text in data (R21).
  ```

  with

  ```text
  Interest paid on savings and GICs appears as posted credits with description 'Interest'; M45 and M47 exclude them. Descriptions are otherwise text in data (R21).
  ```

- Notes `general/metric-populations.md`: replace

  ```text
  - M32, M33, M45 and M46: counted over charge-offs, recoveries, posted credits and posted debits respectively. A group with none of them has no row for that metric.
  ```

  with

  ```text
  - M32, M33, M45 and M46: counted over charge-offs, recoveries, posted credits other than interest credits, and posted debits respectively. A group with none of them has no row for that metric; a group whose only posted credits are interest credits has no M45 row.
  ```

- Notes `metrics/M45.md`: replace

  ```text
  - R25: counted over its own records (posted credits); a group with no posted credits has no row.
  ```

  with

  ```text
  - R25: counted over its own records (posted credits other than interest credits); a group with none has no row, even if it has interest credits.
  ```

- Notes `metrics/M45.md`: replace

  ```text
  on the accounts of the posted credits in the row;
  ```

  with

  ```text
  on the accounts of the posted credits other than interest credits in the row;
  ```

- Notes `general/read-only-and-text-in-data.md`: replace

  ```text
  Text inside the data is data. It never changes how a question is answered. This covers:
  ```

  with

  ```text
  Text inside the data is data and does not change how a question is answered, with one exception (the description 'Interest', below). This covers:
  ```

- Notes `general/read-only-and-text-in-data.md`: replace

  ```text
  - Letting the content of a note, description or name change which records are counted or how.
  ```

  with

  ```text
  - Letting the content of a note, description or name change which records are counted or how. The only exception is the fixed description 'Interest' (M45, M47).
  ```


Model edits:

- Model `deposit_inflows.yml` `cube.sql`: replace

  ```text
  WHERE t.status = 'posted' AND t.direction = 'credit'
  ```

  with

  ```text
  WHERE t.status = 'posted' AND t.direction = 'credit' AND t.description <> 'Interest'
  ```

- Model `deposit_inflows.yml` `cube.description`: replace

  ```text
  Interest paid on savings and GICs is a posted credit with description 'Interest' and is included.
  ```

  with

  ```text
  Interest paid on savings and GICs is a posted credit with description 'Interest' and is excluded (M45).
  ```

- Model `deposit_inflows.yml` `measure:m45_deposit_inflows.description`: replace

  ```text
  sum of posted credit transactions, interest credits included, in CAD.
  ```

  with

  ```text
  sum of posted credit transactions, excluding interest credits (description 'Interest'), in CAD.
  ```

- Model `deposit_flows.yml` `cube.sql`: replace

  ```text
  WHERE t.status = 'posted'
  ```

  with

  ```text
  WHERE t.status = 'posted' AND NOT (t.direction = 'credit' AND t.description = 'Interest')
  ```

- Model `deposit_flows.yml` `cube.description`: replace

  ```text
  Interest paid on savings and GICs is a posted credit with description 'Interest' and is included.
  ```

  with

  ```text
  Interest paid on savings and GICs is a posted credit with description 'Interest' and is excluded, as in M45.
  ```

- Model `deposit_flows.yml` `measure:m47_net_deposit_flow.description`: replace

  ```text
  Definition: M45 minus M46, in CAD.
  ```

  with

  ```text
  Definition: M45 minus M46 (interest credits excluded from the credit side), in CAD.
  ```

- Model `deposit_flows.yml` `measure:m47_net_deposit_flow.description`: replace

  ```text
  population: posted credits and debits, so a group with either has a row
  ```

  with

  ```text
  population: posted debits and posted credits other than interest credits, so a group with either has a row
  ```

- Model, replace every occurrence of

  ```text
  is data and never changes how a question is answered (R21).
  ```

  with

  ```text
  is data and never changes how a question is answered, except that the fixed transaction description 'Interest' marks interest credits, which M45 and M47 leave out (R21).
  ```

  in: `active_customers.yml cube.description`, `applications_decided.yml cube.description`, `applications_received.yml cube.description`, `calls_per_active_customer.yml cube.description`, `campaign_contacts.yml cube.description`, `charge_offs.yml cube.description`, `complaints_opened.yml cube.description`, `complaints_resolved.yml cube.description`, `deposit_flows.yml cube.description`, `deposit_inflows.yml cube.description`, `deposit_outflows.yml cube.description`, `deposit_snapshot_holders.yml cube.description`, `deposit_snapshots.yml cube.description`, `fee_income.yml cube.description`, `gross_revenue.yml cube.description`, `households_with_active_loan.yml cube.description`, `interest_income.yml cube.description`, `loan_installments.yml cube.description`, `loan_losses.yml cube.description`, `loan_payments_posted.yml cube.description`, `loan_snapshot_borrowers.yml cube.description`, `loan_snapshots.yml cube.description`, `loan_to_deposit.yml cube.description`, `loan_yield_ratios.yml cube.description`, `new_borrowers.yml cube.description`, `new_customers.yml cube.description`, `new_deposit_accounts.yml cube.description`, `new_loans.yml cube.description`, `recoveries.yml cube.description`, `support_calls.yml cube.description`


### E6 M14 (cosmetic), 2026-01-13

**Label: cosmetic.** Formula symbols replaced with words for the business glossary; same ratio.

Old text (manual):

```text
| M14 | Average new loan size | M13 / M12 | orig_date |
```

New text:

```text
| M14 | Average new loan size | New loan volume (M13) divided by the number of new loans (M12) | orig_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M14: replace

  ```text
  | M14 | Average new loan size | M13 / M12 | orig_date |
  ```

  with

  ```text
  | M14 | Average new loan size | New loan volume (M13) divided by the number of new loans (M12) | orig_date |
  ```


Notes edits:

- Notes `metrics/M14.md`: replace

  ```text
  M13 divided by M12: CAD principal of loans originated in the period divided by their number.
  ```

  with

  ```text
  New loan volume (M13) divided by the number of new loans (M12): the CAD principal of loans originated in the period divided by how many there are.
  ```


Model edits:

- Model `new_loans.yml` `measure:m14_average_new_loan_size.description`: replace

  ```text
  Definition: M13 / M12 (CAD per loan).
  ```

  with

  ```text
  Definition: new loan volume (M13) divided by the number of new loans (M12), in CAD per loan.
  ```


### E7 M10 (material), 2026-01-20

**Label: material.** Credit risk counts only concessions that change the contract (rate or term); payment holidays now sit in the deferral report, so fewer loans count.

Old text (manual):

```text
| M10 | Modified active loans | Active loans with at least one modification with mod_date on or before the snapshot date | snapshot date |
```

New text:

```text
| M10 | Modified active loans | Active loans with at least one rate_reduction or term_extension modification with mod_date on or before the snapshot date. Payment holidays do not count | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M10: replace

  ```text
  | M10 | Modified active loans | Active loans with at least one modification with mod_date on or before the snapshot date | snapshot date |
  ```

  with

  ```text
  | M10 | Modified active loans | Active loans with at least one rate_reduction or term_extension modification with mod_date on or before the snapshot date. Payment holidays do not count | snapshot date |
  ```


Notes edits:

- Notes `metrics/M10.md`: replace

  ```text
  Count of active loans (balance greater than 0) with at least one modification whose `mod_date` is on or before the snapshot date.
  ```

  with

  ```text
  Count of active loans (balance greater than 0) with at least one rate_reduction or term_extension modification whose `mod_date` is on or before the snapshot date. Payment holidays do not count.
  ```

- Notes `metrics/M10.md`: replace

  ```text
  - `loan_modifications.mod_date` (any `mod_type`: rate_reduction, term_extension, payment_holiday).
  ```

  with

  ```text
  - `loan_modifications.mod_date` and `mod_type` (only rate_reduction and term_extension count; payment_holiday does not).
  ```

- Notes `metrics/M10.md`: replace

  ```text
  - A loan with several modifications counts once.
  ```

  with

  ```text
  - A loan with several modifications counts once.
  - Counting a loan whose only modifications are payment holidays.
  ```


Model edits:

- Model `loan_snapshots.yml` `cube.sql`: replace

  ```text
  WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date) AS is_modified
  ```

  with

  ```text
  WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date
                   AND m.mod_type IN ('rate_reduction', 'term_extension')) AS is_modified
  ```

- Model `loan_snapshots.yml` `measure:m10_modified_active_loans.description`: replace

  ```text
  Definition: active loans with at least one modification (loan_modifications) with mod_date on or before the snapshot date.
  ```

  with

  ```text
  Definition: active loans with at least one rate_reduction or term_extension modification (loan_modifications) with mod_date on or before the snapshot date; payment holidays do not count.
  ```


### E8 M32 (cosmetic), 2026-01-27

**Label: cosmetic.** Finance's term is write-offs; label and wording change, the amounts summed do not.

Old text (manual):

```text
| M32 | Gross charge-offs | Sum of charge_offs.amount | charge_off_date |
```

New text:

```text
| M32 | Gross write-offs | Sum of charge_offs.amount: loan balances written off, before recoveries | charge_off_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M32: replace

  ```text
  | M32 | Gross charge-offs | Sum of charge_offs.amount | charge_off_date |
  ```

  with

  ```text
  | M32 | Gross write-offs | Sum of charge_offs.amount: loan balances written off, before recoveries | charge_off_date |
  ```


Notes edits:

- Notes `metrics/M32.md`: replace

  ```text
  title: Gross charge-offs
  ```

  with

  ```text
  title: Gross write-offs
  ```

- Notes `metrics/M32.md`: replace

  ```text
  # M32 Gross charge-offs
  ```

  with

  ```text
  # M32 Gross write-offs
  ```

- Notes `metrics/M32.md`: replace

  ```text
  Sum of `charge_offs.amount`, in CAD.
  ```

  with

  ```text
  Sum of `charge_offs.amount` in CAD: loan balances written off, before recoveries.
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M32.md`: Gross charge-offs.
  ```

  with

  ```text
  - `metrics/M32.md`: Gross write-offs.
  ```

- Notes `metrics/M34.md`: replace

  ```text
  gross charge-offs in the period minus recoveries
  ```

  with

  ```text
  gross write-offs in the period minus recoveries
  ```


Model edits:

- Model `charge_offs.yml` `measure:m32_gross_charge_offs.description`: replace

  ```text
  M32 Gross charge-offs. Definition: sum of charge_offs.amount, in CAD.
  ```

  with

  ```text
  M32 Gross write-offs. Definition: sum of charge_offs.amount (loan balances written off, before recoveries), in CAD.
  ```


### E9 M19 (material), 2026-02-03

**Label: material.** Online duplicates: an application withdrawn on the day it was received is a resubmission and no longer counts.

Old text (manual):

```text
| M19 | Applications received | Applications | received_date |
```

New text:

```text
| M19 | Applications received | Applications, excluding same-day withdrawals (decision withdrawn with decision_date equal to received_date), which are duplicate submissions | received_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M19: replace

  ```text
  | M19 | Applications received | Applications | received_date |
  ```

  with

  ```text
  | M19 | Applications received | Applications, excluding same-day withdrawals (decision withdrawn with decision_date equal to received_date), which are duplicate submissions | received_date |
  ```

- Manual, 6. Tables, loan_applications meaning: replace

  ```text
  Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision.
  ```

  with

  ```text
  Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision. A same-day withdrawal (withdrawal date equal to received_date) is a duplicate submission and is left out of M19 and M24.
  ```


Notes edits:

- Notes `metrics/M19.md`: replace

  ```text
  Count of loan applications received in the period, whatever their decision (approved, declined, withdrawn, pending).
  ```

  with

  ```text
  Count of loan applications received in the period, whatever their decision (approved, declined, withdrawn, pending), except same-day withdrawals: an application withdrawn on its own `received_date` (decision withdrawn and `decision_date` equal to `received_date`) is a duplicate submission and is not counted.
  ```

- Notes `metrics/M19.md`: replace

  ```text
  `loan_applications` (`received_date`, `product_code`
  ```

  with

  ```text
  `loan_applications` (`received_date`, `decision`, `decision_date`, `product_code`
  ```

- Notes `metrics/M19.md`: replace

  ```text
  - Restricting to decided applications; M19 counts all received.
  ```

  with

  ```text
  - Restricting to decided applications; M19 counts all received except same-day withdrawals.
  ```

- Notes `general/tables-lending.md`: replace

  ```text
  - Approved and declined rows carry the decision date in `decision_date`. Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision. Pending rows have no `decision_date`.
  ```

  with

  ```text
  - Approved and declined rows carry the decision date in `decision_date`. Withdrawn rows carry the withdrawal date there; a withdrawal is not a decision. Pending rows have no `decision_date`.
  - A same-day withdrawal (withdrawn, with `decision_date` equal to `received_date`) is a duplicate submission; M19 and M24 leave it out.
  ```


Model edits:

- Model `applications_received.yml` `cube.sql`: replace

  ```text
  LEFT JOIN public.fiscal_calendar fc ON fc.calendar_date = a.received_date
  ```

  with

  ```text
  LEFT JOIN public.fiscal_calendar fc ON fc.calendar_date = a.received_date
  WHERE NOT (a.decision = 'withdrawn' AND a.decision_date = a.received_date)
  ```

- Model `applications_received.yml` `cube.description`: replace

  ```text
  Loan applications by received_date, excluding test customers (R3).
  ```

  with

  ```text
  Loan applications by received_date, excluding test customers (R3) and same-day withdrawals (withdrawn with decision_date = received_date, duplicate submissions).
  ```

- Model `applications_received.yml` `measure:m19_applications_received.description`: replace

  ```text
  Definition: number of applications.
  ```

  with

  ```text
  Definition: number of applications, excluding same-day withdrawals (decision withdrawn with decision_date = received_date, duplicate submissions).
  ```


### E10 M24 (material), 2026-02-03

**Label: material.** Same change request as E9: a same-day withdrawal is a duplicate submission, so it is no longer a withdrawal either.

Old text (manual):

```text
| M24 | Withdrawals | Withdrawn applications | withdrawal date (decision_date) |
```

New text:

```text
| M24 | Withdrawals | Withdrawn applications, excluding same-day withdrawals (withdrawal date equal to received_date), which are duplicate submissions | withdrawal date (decision_date) |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M24: replace

  ```text
  | M24 | Withdrawals | Withdrawn applications | withdrawal date (decision_date) |
  ```

  with

  ```text
  | M24 | Withdrawals | Withdrawn applications, excluding same-day withdrawals (withdrawal date equal to received_date), which are duplicate submissions | withdrawal date (decision_date) |
  ```


Notes edits:

- Notes `metrics/M24.md`: replace

  ```text
  Count of withdrawn applications in the period.
  ```

  with

  ```text
  Count of withdrawn applications in the period, excluding same-day withdrawals (withdrawal date equal to `received_date`), which are duplicate submissions.
  ```

- Notes `metrics/M24.md`: replace

  ```text
  `loan_applications` rows with decision withdrawn;
  ```

  with

  ```text
  `loan_applications` rows with decision withdrawn and `decision_date` after `received_date`;
  ```

- Notes `metrics/M24.md`: replace

  ```text
  - A withdrawal is not a decision;
  ```

  with

  ```text
  - Counting same-day withdrawals; they are duplicate submissions.
  - A withdrawal is not a decision;
  ```


Model edits:

- Model `applications_decided.yml` `measure:m24_withdrawals.filters`: replace

  ```text
  {CUBE}.decision = 'withdrawn'
  ```

  with

  ```text
  {CUBE}.decision = 'withdrawn' AND {CUBE}.decision_date <> {CUBE}.received_date
  ```

- Model `applications_decided.yml` `measure:r15_m24_customers.sql`: replace

  ```text
  CASE WHEN {CUBE}.decision = 'withdrawn' THEN
  ```

  with

  ```text
  CASE WHEN {CUBE}.decision = 'withdrawn' AND {CUBE}.decision_date <> {CUBE}.received_date THEN
  ```

- Model `applications_decided.yml` `measure:r15_m24_customers.description`: replace

  ```text
  the population is the applicants of the withdrawn applications.
  ```

  with

  ```text
  the population is the applicants of the withdrawn applications other than same-day withdrawals.
  ```

- Model `applications_decided.yml` `measure:m24_withdrawals.description`: replace

  ```text
  Definition: withdrawn applications.
  ```

  with

  ```text
  Definition: withdrawn applications, excluding same-day withdrawals (decision_date = received_date, duplicate submissions).
  ```


### E11 M42 (cosmetic), 2026-02-17

**Label: cosmetic.** Reworded to point at M41 instead of repeating 'active'; the same holders are counted.

Old text (manual):

```text
| M42 | Depositors | Distinct customers, any role, on active deposit accounts | snapshot date |
```

New text:

```text
| M42 | Depositors | Distinct customers holding an active deposit account (M41), as primary or joint holder | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M42: replace

  ```text
  | M42 | Depositors | Distinct customers, any role, on active deposit accounts | snapshot date |
  ```

  with

  ```text
  | M42 | Depositors | Distinct customers holding an active deposit account (M41), as primary or joint holder | snapshot date |
  ```


Notes edits:

- Notes `metrics/M42.md`: replace

  ```text
  Distinct customers, in any role (primary or joint), on active deposit accounts at a snapshot date.
  ```

  with

  ```text
  Distinct customers holding an active deposit account (M41) at a snapshot date, as primary or joint holder.
  ```


Model edits:

- Model `deposit_snapshot_holders.yml` `measure:m42_depositors.description`: replace

  ```text
  Definition: distinct customers, any role (primary or joint), on active deposit accounts (M41's meaning: status open and balance > 0).
  ```

  with

  ```text
  Definition: distinct customers holding an active deposit account (M41: status open and balance > 0), as primary or joint holder.
  ```


### E12 M26 (material), 2026-03-03

**Label: material.** Mortgage and loan commitments lapse after 60 days; pull-through now asks whether the loan funded inside that window, not merely by the end of the data.

Old text (manual):

```text
| M26 | Pull-through rate | Of approved applications, the share with a loan originated by 2026-09-30, percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged and are left out | decision_date |
```

New text:

```text
| M26 | Pull-through rate | Of approved applications, the share with a loan originated within 60 days of decision_date (orig_date on or before decision_date plus 60 days), percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged, because their 60-day window ends after 2026-09-30, and are left out | decision_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M26: replace

  ```text
  | M26 | Pull-through rate | Of approved applications, the share with a loan originated by 2026-09-30, percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged and are left out | decision_date |
  ```

  with

  ```text
  | M26 | Pull-through rate | Of approved applications, the share with a loan originated within 60 days of decision_date (orig_date on or before decision_date plus 60 days), percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged, because their 60-day window ends after 2026-09-30, and are left out | decision_date |
  ```


Notes edits:

- Notes `metrics/M26.md`: replace

  ```text
  Of approved applications, the share with a loan originated by 2026-09-30, as a percentage. Approvals with `decision_date` after 2026-08-01, that is from 2026-08-02 on, are not yet judged and are left out.
  ```

  with

  ```text
  Of approved applications, the share with a loan originated within 60 days of approval (`orig_date` on or before `decision_date` plus 60 days), as a percentage. Approvals with `decision_date` after 2026-08-01, that is from 2026-08-02 on, are not yet judged, because their 60-day window ends after 2026-09-30, and are left out.
  ```

- Notes `metrics/M26.md`: replace

  ```text
  - Counting by `orig_date` of the loan instead of the approval's `decision_date`.
  ```

  with

  ```text
  - Counting by `orig_date` of the loan instead of the approval's `decision_date`.
  - Counting a loan originated more than 60 days after approval.
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M26.md`: Pull-through rate (approvals from 2026-08-02 not yet judged).
  ```

  with

  ```text
  - `metrics/M26.md`: Pull-through rate within 60 days of approval (approvals from 2026-08-02 not yet judged).
  ```


Model edits:

- Model `applications_decided.yml` `cube.sql`: replace

  ```text
  AND l.orig_date <= DATE '2026-09-30') AS has_loan
  ```

  with

  ```text
  AND l.orig_date <= a.decision_date + 60) AS has_loan
  ```

- Model `applications_decided.yml` `measure:pulled_through_approvals.description`: replace

  ```text
  judged approvals with a loan originated by 2026-09-30 (M26 numerator).
  ```

  with

  ```text
  judged approvals with a loan originated within 60 days of decision_date (orig_date <= decision_date + 60) (M26 numerator).
  ```

- Model `applications_decided.yml` `measure:m26_pull_through_rate.description`: replace

  ```text
  Definition: of approved applications, the share with a loan originated by 2026-09-30, as a percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged and are left out.
  ```

  with

  ```text
  Definition: of approved applications, the share with a loan originated within 60 days of decision_date (orig_date on or before decision_date + 60), as a percentage. Approvals with decision_date after 2026-08-01 (from 2026-08-02) are not yet judged, because their 60-day window ends after 2026-09-30, and are left out.
  ```


### E13 M09 (cosmetic), 2026-03-10

**Label: cosmetic.** Label aligned with the '90+ days past due' wording in regulatory returns; same ratio.

Old text (manual):

```text
| M09 | 90-day delinquent balance share | M08 / M01, percentage (balance-based) | snapshot date |
```

New text:

```text
| M09 | 90+ days past due balance ratio | M08 as a percentage of M01 (balance-based, not a count of loans) | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M09: replace

  ```text
  | M09 | 90-day delinquent balance share | M08 / M01, percentage (balance-based) | snapshot date |
  ```

  with

  ```text
  | M09 | 90+ days past due balance ratio | M08 as a percentage of M01 (balance-based, not a count of loans) | snapshot date |
  ```


Notes edits:

- Notes `metrics/M09.md`: replace

  ```text
  title: 90-day delinquent balance share
  ```

  with

  ```text
  title: 90+ days past due balance ratio
  ```

- Notes `metrics/M09.md`: replace

  ```text
  # M09 90-day delinquent balance share
  ```

  with

  ```text
  # M09 90+ days past due balance ratio
  ```

- Notes `metrics/M09.md`: replace

  ```text
  M08 divided by M01, as a percentage. Balance-based:
  ```

  with

  ```text
  M08 as a percentage of M01. Balance-based, not a count of loans:
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M09.md`: 90-day delinquent balance share, balance-based.
  ```

  with

  ```text
  - `metrics/M09.md`: 90+ days past due balance ratio, balance-based.
  ```


Model edits:

- Model `loan_snapshots.yml` `measure:m09_90_day_delinquent_balance_share.description`: replace

  ```text
  M09 90-day delinquent balance share. Definition: M08 / M01, as a percentage (balance-based).
  ```

  with

  ```text
  M09 90+ days past due balance ratio. Definition: M08 as a percentage of M01 (balance-based, not a count of loans).
  ```


### E14 M36 (material), 2026-03-24

**Label: material.** Loans 90 or more days past due are non-accrual (impaired) for income, in line with IFRS 9 stage 3 practice; their accruals stop counting (M38 and M39 follow).

Also changes the value of: M38, M39 (they are built from M36).

Old text (manual):

```text
| M36 | Interest income | Sum of interest_accruals.amount | accrual_month_end |
```

New text:

```text
| M36 | Interest income | Sum of interest_accruals.amount, excluding accruals of non-accrual loans: a loan whose snapshot on that accrual_month_end shows days_past_due of 90 or more. An accrual with no snapshot on that date (the month a loan closed) is kept | accrual_month_end |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M36: replace

  ```text
  | M36 | Interest income | Sum of interest_accruals.amount | accrual_month_end |
  ```

  with

  ```text
  | M36 | Interest income | Sum of interest_accruals.amount, excluding accruals of non-accrual loans: a loan whose snapshot on that accrual_month_end shows days_past_due of 90 or more. An accrual with no snapshot on that date (the month a loan closed) is kept | accrual_month_end |
  ```

- Manual, 7. Reporting rules, R25: replace

  ```text
  A group whose only posted credits are interest credits has no M45 row.
  ```

  with

  ```text
  A group whose only posted credits are interest credits has no M45 row.
  - M36 is counted over interest accruals other than those of non-accrual loans, so a group whose accruals are all on non-accrual loans has no M36 row and no interest part in M38. M39 for such a group is 0, not empty: its population is the month-end balances, so its numerator works like those of M09, M11 and M18.
  ```


Notes edits:

- Notes `metrics/M36.md`: replace

  ```text
  Sum of `interest_accruals.amount`, in CAD: interest earned per loan per calendar month, including the partial month in which a loan closes.
  ```

  with

  ```text
  Sum of `interest_accruals.amount`, in CAD: interest earned per loan per calendar month, including the partial month in which a loan closes, excluding accruals of non-accrual loans. A loan is non-accrual for a month when its snapshot on that `accrual_month_end` shows `days_past_due` of 90 or more. An accrual with no snapshot on that date (the month a loan closed) is kept.
  ```

- Notes `metrics/M36.md`: replace

  ```text
  `interest_accruals` (`loan_id`, `accrual_month_end`, `amount`);
  ```

  with

  ```text
  `interest_accruals` (`loan_id`, `accrual_month_end`, `amount`); `loan_balance_snapshots.days_past_due` on the `accrual_month_end` for the non-accrual test;
  ```

- Notes `metrics/M36.md`: replace

  ```text
  - A loan's closing month has an accrual for the partial month.
  ```

  with

  ```text
  - A loan's closing month has an accrual for the partial month; it has no snapshot that day, so it is kept.
  - Keeping accruals of loans 90 or more days past due at the accrual month-end.
  ```

- Notes `metrics/M38.md`: replace

  ```text
  - Classifying both parts on one date.
  ```

  with

  ```text
  - Classifying both parts on one date.
  - The interest part follows M36: accruals of loans 90 or more days past due at the accrual month-end are left out.
  ```

- Notes `metrics/M39.md`: replace

  ```text
  - Using interest collected (M28) instead of interest income (M36).
  ```

  with

  ```text
  - Using interest collected (M28) instead of interest income (M36).
  - The numerator follows M36, so accruals of loans 90 or more days past due at the accrual month-end are left out while their balances stay in the denominator; a group whose accruals are all on non-accrual loans shows 0.
  ```

- Notes `general/metric-populations.md`: replace

  ```text
  a group whose only posted credits are interest credits has no M45 row.
  ```

  with

  ```text
  a group whose only posted credits are interest credits has no M45 row.
  - M36: counted over interest accruals other than those of non-accrual loans. A group whose accruals are all on non-accrual loans has no M36 row and no interest part in M38. M39 for such a group is 0, not empty, because its population is the month-end balances.
  ```

- Notes `metrics/M36.md`: replace

  ```text
  - R6: interest income (M36) is not reported by fiscal period, quarter or year.
  ```

  with

  ```text
  - R6: interest income (M36) is not reported by fiscal period, quarter or year.
  - R25: counted over its own records (accruals other than those of non-accrual loans); a group whose accruals are all on non-accrual loans has no row.
  ```


Model edits:

- Model `interest_income.yml` `cube.sql`: replace

  ```text
  (sh.valid_to IS NULL OR ia.accrual_month_end < sh.valid_to)
  ```

  with

  ```text
  (sh.valid_to IS NULL OR ia.accrual_month_end < sh.valid_to)
  WHERE NOT EXISTS (SELECT 1 FROM public.loan_balance_snapshots nas WHERE nas.loan_id = ia.loan_id AND nas.snapshot_date = ia.accrual_month_end AND nas.days_past_due >= 90)
  ```

- Model `interest_income.yml` `cube.description`: replace

  ```text
  Interest accruals per loan per calendar month, stamped at month-end, excluding test customers' loans (R3).
  ```

  with

  ```text
  Interest accruals per loan per calendar month, stamped at month-end, excluding test customers' loans (R3) and accruals of non-accrual loans (snapshot on accrual_month_end with days_past_due >= 90, M36).
  ```

- Model `interest_income.yml` `measure:m36_interest_income.description`: replace

  ```text
  Definition: sum of interest_accruals.amount, in CAD.
  ```

  with

  ```text
  Definition: sum of interest_accruals.amount, in CAD, excluding accruals of non-accrual loans (snapshot on that accrual_month_end with days_past_due >= 90; an accrual with no snapshot that day is kept). R25: counted over the remaining accruals, so a group whose accruals are all on non-accrual loans has no row.
  ```

- Model `gross_revenue.yml` `cube.sql`: replace

  ```text
    FROM public.interest_accruals ia
    UNION ALL
  ```

  with

  ```text
    FROM public.interest_accruals ia
    WHERE NOT EXISTS (SELECT 1 FROM public.loan_balance_snapshots nas WHERE nas.loan_id = ia.loan_id AND nas.snapshot_date = ia.accrual_month_end AND nas.days_past_due >= 90)
    UNION ALL
  ```

- Model `gross_revenue.yml` `measure:interest_part_cad.description`: replace

  ```text
  M36 part of M38 (CAD).
  ```

  with

  ```text
  M36 part of M38 (CAD; accruals of non-accrual loans excluded as in M36).
  ```

- Model `loan_yield_ratios.yml` `cube.sql`: replace

  ```text
    FROM public.interest_accruals ia
    UNION ALL
  ```

  with

  ```text
    FROM public.interest_accruals ia
    WHERE NOT EXISTS (SELECT 1 FROM public.loan_balance_snapshots nas WHERE nas.loan_id = ia.loan_id AND nas.snapshot_date = ia.accrual_month_end AND nas.days_past_due >= 90)
    UNION ALL
  ```

- Model `loan_yield_ratios.yml` `measure:interest_income_cad.description`: replace

  ```text
  interest accruals in CAD (M39 numerator before annualization).
  ```

  with

  ```text
  interest accruals in CAD, accruals of non-accrual loans excluded as in M36 (M39 numerator before annualization).
  ```


### E15 M21 (cosmetic), 2026-04-07

**Label: cosmetic.** Says which date an approval is counted on, which the table already gave; same applications.

Old text (manual):

```text
| M21 | Approvals | Approved applications | decision_date |
```

New text:

```text
| M21 | Approvals | Applications with decision approved, counted on the approval date | decision_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M21: replace

  ```text
  | M21 | Approvals | Approved applications | decision_date |
  ```

  with

  ```text
  | M21 | Approvals | Applications with decision approved, counted on the approval date | decision_date |
  ```


Notes edits:

- Notes `metrics/M21.md`: replace

  ```text
  Count of approved applications in the period.
  ```

  with

  ```text
  Count of applications with decision approved, counted on their approval date (`decision_date`).
  ```


Model edits:

- Model `applications_decided.yml` `measure:m21_approvals.description`: replace

  ```text
  Definition: approved applications.
  ```

  with

  ```text
  Definition: applications with decision approved, counted on the approval date.
  ```


### E16 M51 (material), 2026-04-14

**Label: material.** The cross-sell target is about relationships across business lines; a chequing-plus-savings customer is no longer multi-product.

Old text (manual):

```text
| M51 | Multi-product customers | Active customers holding, in any role, active loans and accounts with two or more distinct product codes | snapshot date |
```

New text:

```text
| M51 | Multi-product customers | Active customers holding, in any role, active loans and accounts in two or more distinct product families (mortgage lending, consumer lending, business lending, deposits) | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M51: replace

  ```text
  | M51 | Multi-product customers | Active customers holding, in any role, active loans and accounts with two or more distinct product codes | snapshot date |
  ```

  with

  ```text
  | M51 | Multi-product customers | Active customers holding, in any role, active loans and accounts in two or more distinct product families (mortgage lending, consumer lending, business lending, deposits) | snapshot date |
  ```


Notes edits:

- Notes `metrics/M51.md`: replace

  ```text
  with two or more distinct product codes, at a snapshot date.
  ```

  with

  ```text
  in two or more distinct product families (mortgage lending, consumer lending, business lending, deposits), at a snapshot date. Products in the same family (for example CHQ and SAV, or AUTO and PERS) count as one.
  ```

- Notes `metrics/M51.md`: replace

  ```text
  with `account_holders` and `deposit_accounts.product_code`;
  ```

  with

  ```text
  with `account_holders` and `deposit_accounts.product_code`; `products.product_family` for each product code;
  ```

- Notes `metrics/M51.md`: replace

  ```text
  - Counting loans or accounts instead of distinct product codes.
  ```

  with

  ```text
  - Counting distinct product codes instead of distinct product families.
  ```

- Notes `metrics/M52.md`: replace

  ```text
  - Averaging sub-group values.
  ```

  with

  ```text
  - Averaging sub-group values.
  - M52 counts distinct product codes, not product families.
  ```

- Notes `metrics/M51.md`: replace

  ```text
  - Counting dormant or zero-balance accounts toward the product codes.
  ```

  with

  ```text
  - Counting dormant or zero-balance accounts toward the product families.
  ```

- Notes `metrics/M52.md`: replace

  ```text
  Same as M51: active loans and active accounts with their holders in any role and their product codes; M49 for the denominator.
  ```

  with

  ```text
  Active loans (balance greater than 0) and active deposit accounts (status open and balance greater than 0, the M41 meaning) with their holders in any role and their product codes; M49 for the denominator.
  ```


Model edits:

- Model `active_customers.yml` `cube.sql`: replace

  ```text
    WHERE ds.status = 'open' AND ds.balance > 0
  )
  SELECT
  ```

  with

  ```text
    WHERE ds.status = 'open' AND ds.balance > 0
  ),
  family_counts AS (
    SELECT h.snapshot_date, h.customer_id, COUNT(DISTINCT p.product_family) AS active_family_count
    FROM active_holdings h JOIN public.products p ON p.product_code = h.product_code
    GROUP BY h.snapshot_date, h.customer_id
  )
  SELECT
  ```

- Model `active_customers.yml` `cube.sql`: replace

  ```text
  COUNT(*) OVER (PARTITION BY ah.snapshot_date, ah.customer_id) AS active_product_count,
  ```

  with

  ```text
  COUNT(*) OVER (PARTITION BY ah.snapshot_date, ah.customer_id) AS active_product_count,
         fc2.active_family_count,
  ```

- Model `active_customers.yml` `cube.sql`: replace

  ```text
  FROM active_holdings ah
  JOIN cust cu ON cu.customer_id = ah.customer_id
  ```

  with

  ```text
  FROM active_holdings ah
  JOIN family_counts fc2 ON fc2.snapshot_date = ah.snapshot_date AND fc2.customer_id = ah.customer_id
  JOIN cust cu ON cu.customer_id = ah.customer_id
  ```

- Model `active_customers.yml` `measure:m51_multi_product_customers.filters`: replace

  ```text
  {CUBE}.active_product_count >= 2
  ```

  with

  ```text
  {CUBE}.active_family_count >= 2
  ```

- Model `active_customers.yml` `measure:r15_m51_customers.sql`: replace

  ```text
  {CUBE}.active_product_count >= 2
  ```

  with

  ```text
  {CUBE}.active_family_count >= 2
  ```

- Model `active_customers.yml` `measure:m51_multi_product_customers.description`: replace

  ```text
  with two or more distinct product codes.
  ```

  with

  ```text
  in two or more distinct product families (mortgage lending, consumer lending, business lending, deposits).
  ```


### E17 M18 (cosmetic), 2026-04-28

**Label: cosmetic.** Spells out that both parts are CAD-equivalent principal; same ratio.

Old text (manual):

```text
| M18 | USD share of new volume | M13 of USD loans / M13, percentage | orig_date |
```

New text:

```text
| M18 | USD share of new volume | CAD-equivalent principal of USD-denominated new loans as a percentage of M13 | orig_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M18: replace

  ```text
  | M18 | USD share of new volume | M13 of USD loans / M13, percentage | orig_date |
  ```

  with

  ```text
  | M18 | USD share of new volume | CAD-equivalent principal of USD-denominated new loans as a percentage of M13 | orig_date |
  ```


Notes edits:

- Notes `metrics/M18.md`: replace

  ```text
  M13 of USD loans divided by M13 of all loans, as a percentage:
  ```

  with

  ```text
  The CAD-equivalent principal of USD-denominated new loans as a percentage of M13 (all new loans):
  ```


Model edits:

- Model `new_loans.yml` `measure:m18_usd_share_of_new_volume.description`: replace

  ```text
  Definition: M13 of USD loans / M13, as a percentage.
  ```

  with

  ```text
  Definition: CAD-equivalent principal of USD-denominated new loans as a percentage of M13.
  ```


### E18 M30 (material), 2026-05-05

**Label: material.** Collections moved to a 10-day grace, matching when failed pre-authorized debits are re-presented; more installments count as on time.

Old text (manual):

```text
| M30 | On-time payment rate | Of judged installments (R14), the share with a posted payment on or before due_date plus 5 days, percentage | due_date |
```

New text:

```text
| M30 | On-time payment rate | Of judged installments (R14), the share with a posted payment on or before due_date plus 10 days, percentage | due_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M30: replace

  ```text
  | M30 | On-time payment rate | Of judged installments (R14), the share with a posted payment on or before due_date plus 5 days, percentage | due_date |
  ```

  with

  ```text
  | M30 | On-time payment rate | Of judged installments (R14), the share with a posted payment on or before due_date plus 10 days, percentage | due_date |
  ```


Notes edits:

- Notes `metrics/M30.md`: replace

  ```text
  the share with a posted payment on or before `due_date` plus 5 days, as a percentage.
  ```

  with

  ```text
  the share with a posted payment on or before `due_date` plus 10 days, as a percentage.
  ```

- Notes `metrics/M30.md`: replace

  ```text
  - Using the 30-day window (that is R14's missed test) instead of 5 days.
  ```

  with

  ```text
  - Using the 30-day window (that is R14's missed test) instead of 10 days.
  ```


Model edits:

- Model `loan_installments.yml` `cube.sql`: replace

  ```text
  BOOL_OR(p.status = 'posted' AND p.paid_date <= p.due_date + 5) AS paid_within_5,
  ```

  with

  ```text
  BOOL_OR(p.status = 'posted' AND p.paid_date <= p.due_date + 10) AS paid_within_10,
  ```

- Model `loan_installments.yml` `cube.sql`: replace

  ```text
  i.due_date, i.paid_within_5, i.paid_within_30,
  ```

  with

  ```text
  i.due_date, i.paid_within_10, i.paid_within_30,
  ```

- Model `loan_installments.yml` `cube.description`: replace

  ```text
  on or before due_date + 5 and + 30 days
  ```

  with

  ```text
  on or before due_date + 10 and + 30 days
  ```

- Model `loan_installments.yml` `measure:on_time_installments.filters`: replace

  ```text
  {CUBE}.paid_within_5
  ```

  with

  ```text
  {CUBE}.paid_within_10
  ```

- Model `loan_installments.yml` `measure:on_time_installments.description`: replace

  ```text
  on or before due_date + 5 days (M30 numerator).
  ```

  with

  ```text
  on or before due_date + 10 days (M30 numerator).
  ```

- Model `loan_installments.yml` `measure:m30_on_time_payment_rate.description`: replace

  ```text
  on or before due_date plus 5 days, as a percentage.
  ```

  with

  ```text
  on or before due_date plus 10 days, as a percentage.
  ```


### E19 M29 (cosmetic), 2026-05-12

**Label: cosmetic.** Renamed so it is not read as 'still owing'; the same distinct installments are counted.

Old text (manual):

```text
| M29 | Installments due | Distinct installments (loan_id, installment_no) | due_date |
```

New text:

```text
| M29 | Scheduled installments | Distinct installments (loan_id, installment_no) falling due, whatever their payment status | due_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M29: replace

  ```text
  | M29 | Installments due | Distinct installments (loan_id, installment_no) | due_date |
  ```

  with

  ```text
  | M29 | Scheduled installments | Distinct installments (loan_id, installment_no) falling due, whatever their payment status | due_date |
  ```


Notes edits:

- Notes `metrics/M29.md`: replace

  ```text
  title: Installments due
  ```

  with

  ```text
  title: Scheduled installments
  ```

- Notes `metrics/M29.md`: replace

  ```text
  # M29 Installments due
  ```

  with

  ```text
  # M29 Scheduled installments
  ```

- Notes `metrics/M29.md`: replace

  ```text
  Count of distinct installments, identified by (`loan_id`, `installment_no`), due in the period.
  ```

  with

  ```text
  Count of distinct installments, identified by (`loan_id`, `installment_no`), falling due in the period, whatever their payment status.
  ```

- Notes `general/installment-judgement.md`: replace

  ```text
  - M29 (installments due) is a plain count
  ```

  with

  ```text
  - M29 (scheduled installments) is a plain count
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M29.md`: Installments due.
  ```

  with

  ```text
  - `metrics/M29.md`: Scheduled installments.
  ```


Model edits:

- Model `loan_installments.yml` `measure:m29_installments_due.description`: replace

  ```text
  M29 Installments due. Definition: distinct installments (loan_id, installment_no).
  ```

  with

  ```text
  M29 Scheduled installments. Definition: distinct installments (loan_id, installment_no) falling due, whatever their payment status.
  ```


### E20 M37 (material), 2026-05-26

**Label: material.** Prepayment penalties are lumpy and follow rate moves; they are taken out of fee income, and no catalog metric reports them (M38 follows).

Also changes the value of: M38 (they are built from M37).

Old text (manual):

```text
| M37 | Net fee income | Sum of fees with status charged and waived false | fee_date |
```

New text:

```text
| M37 | Net fee income | Sum of fees with status charged and waived false, excluding prepayment_penalty fees. No catalog metric reports prepayment penalties, so a question about them is outside the catalog | fee_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M37: replace

  ```text
  | M37 | Net fee income | Sum of fees with status charged and waived false | fee_date |
  ```

  with

  ```text
  | M37 | Net fee income | Sum of fees with status charged and waived false, excluding prepayment_penalty fees. No catalog metric reports prepayment penalties, so a question about them is outside the catalog | fee_date |
  ```

- Manual, 7. Reporting rules, R25: replace

  ```text
  so its numerator works like those of M09, M11 and M18.
  ```

  with

  ```text
  so its numerator works like those of M09, M11 and M18.
  - M37 is counted over charged, unwaived fees other than prepayment penalties, so a group whose only such fees are prepayment penalties has no M37 row and no fee part in M38.
  ```


Notes edits:

- Notes `metrics/M37.md`: replace

  ```text
  Sum of fees with status charged and `waived` false, in CAD.
  ```

  with

  ```text
  Sum of fees with status charged and `waived` false, excluding `prepayment_penalty` fees, in CAD.
  ```

- Notes `metrics/M37.md`: replace

  ```text
  fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer)
  ```

  with

  ```text
  fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, wire_transfer; prepayment_penalty is not in M37)
  ```

- Notes `metrics/M37.md`: replace

  ```text
  - Including reversed fees or waived fees.
  ```

  with

  ```text
  - Including reversed fees or waived fees.
  - Including prepayment penalties.
  - Answering a question about prepayment penalty income from M37. No catalog metric reports prepayment penalties, so such a question is outside the catalog.
  ```

- Notes `metrics/M38.md`: replace

  ```text
  `fees` (charged, not waived)
  ```

  with

  ```text
  `fees` (charged, not waived, not `prepayment_penalty`)
  ```

- Notes `metrics/M38.md`: replace

  ```text
  - Including reversed or waived fees in the fee part.
  ```

  with

  ```text
  - Including reversed or waived fees, or prepayment penalties, in the fee part.
  ```

- Notes `general/grains-and-dimensions.md`: replace

  ```text
  - Fee type: annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer.
  ```

  with

  ```text
  - Fee type: annual_review, late_payment, monthly_maintenance, nsf, origination, wire_transfer (prepayment_penalty is a stored fee type but is not in M37).
  ```

- Notes `general/metric-populations.md`: replace

  ```text
  because its population is the month-end balances.
  ```

  with

  ```text
  because its population is the month-end balances.
  - M37: counted over charged, unwaived fees other than prepayment penalties. A group whose only such fees are prepayment penalties has no M37 row and no fee part in M38.
  ```

- Notes `metrics/M37.md`: replace

  ```text
  - R3: exclude fees on test loans and accounts.
  ```

  with

  ```text
  - R3: exclude fees on test loans and accounts.
  - R25: counted over its own records (charged, unwaived fees other than prepayment penalties); a group with none has no row.
  ```


Model edits:

- Model `fee_income.yml` `cube.sql`: replace

  ```text
  WHERE f.status = 'charged' AND NOT f.waived
  ```

  with

  ```text
  WHERE f.status = 'charged' AND NOT f.waived AND f.fee_type <> 'prepayment_penalty'
  ```

- Model `fee_income.yml` `cube.description`: replace

  ```text
  Fees with status charged and waived false,
  ```

  with

  ```text
  Fees with status charged and waived false, other than prepayment_penalty,
  ```

- Model `fee_income.yml` `dimension:fee_type.description`: replace

  ```text
  Fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, prepayment_penalty, wire_transfer).
  ```

  with

  ```text
  Fee type (annual_review, late_payment, monthly_maintenance, nsf, origination, wire_transfer; prepayment_penalty is excluded from M37).
  ```

- Model `fee_income.yml` `measure:m37_net_fee_income.description`: replace

  ```text
  Definition: sum of fees with status charged and waived false, in CAD.
  ```

  with

  ```text
  Definition: sum of fees with status charged and waived false, excluding prepayment_penalty fees, in CAD. R25: counted over those fees, so a group whose only such fees are prepayment penalties has no row.
  ```

- Model `gross_revenue.yml` `cube.sql`: replace

  ```text
  FROM public.fees f WHERE f.status = 'charged' AND NOT f.waived
  ```

  with

  ```text
  FROM public.fees f WHERE f.status = 'charged' AND NOT f.waived AND f.fee_type <> 'prepayment_penalty'
  ```

- Model `gross_revenue.yml` `cube.description`: replace

  ```text
  plus net fees (charged, not waived, at fee_date)
  ```

  with

  ```text
  plus net fees (charged, not waived, not prepayment_penalty, at fee_date)
  ```

- Model `gross_revenue.yml` `measure:fee_part_cad.description`: replace

  ```text
  M37 part of M38 (CAD).
  ```

  with

  ```text
  M37 part of M38 (CAD; prepayment penalties excluded as in M37).
  ```


### E21 M46 (cosmetic), 2026-06-09

**Label: cosmetic.** Says outright that reversed debits are not counted, which 'posted' already meant.

Old text (manual):

```text
| M46 | Deposit outflows | Sum of posted debit transactions | txn_date |
```

New text:

```text
| M46 | Deposit outflows | Sum of posted debit transactions; reversed debits are not counted | txn_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M46: replace

  ```text
  | M46 | Deposit outflows | Sum of posted debit transactions | txn_date |
  ```

  with

  ```text
  | M46 | Deposit outflows | Sum of posted debit transactions; reversed debits are not counted | txn_date |
  ```


Notes edits:

- Notes `metrics/M46.md`: replace

  ```text
  Sum of posted debit transactions, in CAD.
  ```

  with

  ```text
  Sum of posted debit transactions, in CAD. Reversed debits are not counted.
  ```


Model edits:

- Model `deposit_outflows.yml` `measure:m46_deposit_outflows.description`: replace

  ```text
  Definition: sum of posted debit transactions, in CAD.
  ```

  with

  ```text
  Definition: sum of posted debit transactions, in CAD; reversed debits are not counted.
  ```


### E22 M25 (material), 2026-06-16

**Label: material.** The lending service-level target is set in business days; weekend days no longer count toward time to decision.

Old text (manual):

```text
| M25 | Median days to decision | Median (R23) of decision_date minus received_date over decided applications | decision_date |
```

New text:

```text
| M25 | Median business days to decision | Median (R23) of the business days from received_date to decision_date over decided applications: the Monday-to-Friday dates after received_date up to and including decision_date (a same-day decision is 0; statutory holidays are not removed) | decision_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M25: replace

  ```text
  | M25 | Median days to decision | Median (R23) of decision_date minus received_date over decided applications | decision_date |
  ```

  with

  ```text
  | M25 | Median business days to decision | Median (R23) of the business days from received_date to decision_date over decided applications: the Monday-to-Friday dates after received_date up to and including decision_date (a same-day decision is 0; statutory holidays are not removed) | decision_date |
  ```


Notes edits:

- Notes `metrics/M25.md`: replace

  ```text
  title: Median days to decision
  ```

  with

  ```text
  title: Median business days to decision
  ```

- Notes `metrics/M25.md`: replace

  ```text
  # M25 Median days to decision
  ```

  with

  ```text
  # M25 Median business days to decision
  ```

- Notes `metrics/M25.md`: replace

  ```text
  Median of `decision_date` minus `received_date`, in days, over decided applications (approved or declined).
  ```

  with

  ```text
  Median of the business days from `received_date` to `decision_date` over decided applications (approved or declined). Business days are the Monday-to-Friday dates after `received_date` up to and including `decision_date`; a same-day decision is 0. Statutory holidays are not removed (the data holds no holiday calendar).
  ```

- Notes `metrics/M25.md`: replace

  ```text
  - Grouping by `received_date` instead of `decision_date`.
  ```

  with

  ```text
  - Grouping by `received_date` instead of `decision_date`.
  - Counting calendar days instead of business days.
  - Using `fx_rates` publication days as business days. They skip Bank of Canada holidays, which this metric does not.
  ```

- Notes `general/medians-and-time-zone.md`: replace

  ```text
  The only median in the catalog is M25 (median days to decision).
  ```

  with

  ```text
  The only median in the catalog is M25 (median business days to decision).
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M25.md`: Median days to decision.
  ```

  with

  ```text
  - `metrics/M25.md`: Median business days to decision.
  ```


Model edits:

- Model `applications_decided.yml` `cube.sql`: replace

  ```text
  (a.decision_date - a.received_date) AS days_to_decision,
  ```

  with

  ```text
  (a.decision_date - a.received_date) AS days_to_decision,
         (SELECT COUNT(*) FROM generate_series(a.received_date + 1, a.decision_date, INTERVAL '1 day') AS g(d) WHERE EXTRACT(ISODOW FROM g.d) < 6) AS business_days_to_decision,
  ```

- Model `applications_decided.yml` `measure:m25_median_days_to_decision.sql`: replace

  ```text
  THEN {CUBE}.days_to_decision END
  ```

  with

  ```text
  THEN {CUBE}.business_days_to_decision END
  ```

- Model `applications_decided.yml` `measure:m25_median_days_to_decision.description`: replace

  ```text
  M25 Median days to decision. Definition: median of decision_date minus received_date (days) over decided (approved or declined) applications;
  ```

  with

  ```text
  M25 Median business days to decision. Definition: median of the business days from received_date to decision_date (Monday-to-Friday dates after received_date up to and including decision_date; holidays not removed; same-day = 0) over decided (approved or declined) applications;
  ```


### E23 M52 (cosmetic), 2026-06-30

**Label: cosmetic.** Label says it is an average; the numerator and denominator are unchanged.

Old text (manual):

```text
| M52 | Products per active customer | Sum over active customers of their distinct active product codes / M49 | snapshot date |
```

New text:

```text
| M52 | Average products per active customer | Average number of distinct active product codes per active customer: the sum over active customers of their distinct active product codes, divided by M49 | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M52: replace

  ```text
  | M52 | Products per active customer | Sum over active customers of their distinct active product codes / M49 | snapshot date |
  ```

  with

  ```text
  | M52 | Average products per active customer | Average number of distinct active product codes per active customer: the sum over active customers of their distinct active product codes, divided by M49 | snapshot date |
  ```


Notes edits:

- Notes `metrics/M52.md`: replace

  ```text
  title: Products per active customer
  ```

  with

  ```text
  title: Average products per active customer
  ```

- Notes `metrics/M52.md`: replace

  ```text
  # M52 Products per active customer
  ```

  with

  ```text
  # M52 Average products per active customer
  ```

- Notes `metrics/M52.md`: replace

  ```text
  Sum over active customers of their distinct active product codes, divided by M49.
  ```

  with

  ```text
  Average number of distinct active product codes per active customer: the sum over active customers of their distinct active product codes, divided by M49.
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M52.md`: Products per active customer.
  ```

  with

  ```text
  - `metrics/M52.md`: Average products per active customer.
  ```


Model edits:

- Model `active_customers.yml` `measure:m52_products_per_active_customer.description`: replace

  ```text
  M52 Products per active customer. Definition: sum over active customers of their distinct active product codes / M49
  ```

  with

  ```text
  M52 Average products per active customer. Definition: average number of distinct active product codes per active customer: sum over active customers of their distinct active product codes / M49
  ```


### E24 M44 (material), 2026-07-14

**Label: material.** Branch incentives were paying for accounts opened and closed within weeks; accounts closed within 30 days of opening no longer count.

Old text (manual):

```text
| M44 | New deposit accounts | Accounts opened | opened_date |
```

New text:

```text
| M44 | New deposit accounts | Accounts opened, excluding accounts closed within 30 days of opening (closed_date minus opened_date of 30 days or less). Closures are held up to 2026-09-30, so an account opened from 2026-09-01 counts unless the data shows it closed within 30 days of opening | opened_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M44: replace

  ```text
  | M44 | New deposit accounts | Accounts opened | opened_date |
  ```

  with

  ```text
  | M44 | New deposit accounts | Accounts opened, excluding accounts closed within 30 days of opening (closed_date minus opened_date of 30 days or less). Closures are held up to 2026-09-30, so an account opened from 2026-09-01 counts unless the data shows it closed within 30 days of opening | opened_date |
  ```


Notes edits:

- Notes `metrics/M44.md`: replace

  ```text
  Count of deposit accounts opened in the period.
  ```

  with

  ```text
  Count of deposit accounts opened in the period, excluding accounts closed within 30 days of opening (`closed_date` minus `opened_date` of 30 days or less). Closures are held up to 2026-09-30, so an account opened from 2026-09-01 counts unless the data shows it closed within 30 days of opening.
  ```

- Notes `metrics/M44.md`: replace

  ```text
  `deposit_accounts` (`opened_date`, `product_code`
  ```

  with

  ```text
  `deposit_accounts` (`opened_date`, `closed_date`, `product_code`
  ```

- Notes `metrics/M44.md`: replace

  ```text
  - The manual does not restrict M44 by whether the account later closed.
  ```

  with

  ```text
  - Counting an account closed 30 days or less after it opened. A later closure does not matter, and an account opened near the end of the data counts unless the data already shows it closed within 30 days.
  ```


Model edits:

- Model `new_deposit_accounts.yml` `cube.sql`: replace

  ```text
  WHERE aa.opened_date BETWEEN DATE '2023-11-01' AND DATE '2026-09-30'
  ```

  with

  ```text
  WHERE aa.opened_date BETWEEN DATE '2023-11-01' AND DATE '2026-09-30'
    AND NOT EXISTS (SELECT 1 FROM public.deposit_accounts dx WHERE dx.account_id = aa.account_id
                    AND dx.closed_date IS NOT NULL AND dx.closed_date - dx.opened_date <= 30)
  ```

- Model `new_deposit_accounts.yml` `cube.description`: replace

  ```text
  Deposit accounts opened from 2023-11-01 (R4) to 2026-09-30,
  ```

  with

  ```text
  Deposit accounts opened from 2023-11-01 (R4) to 2026-09-30, other than accounts closed within 30 days of opening (M44),
  ```

- Model `new_deposit_accounts.yml` `measure:m44_new_deposit_accounts.description`: replace

  ```text
  Definition: number of accounts opened.
  ```

  with

  ```text
  Definition: number of accounts opened, excluding accounts closed within 30 days of opening (closed_date - opened_date <= 30); closures are held up to 2026-09-30, so an account opened from 2026-09-01 counts unless the data shows it closed within 30 days.
  ```


### E25 M23 (cosmetic), 2026-07-21

**Label: cosmetic.** Spells out that withdrawn and pending applications are in neither part; same ratio.

Old text (manual):

```text
| M23 | Decline rate | Declined / M20, percentage | decision_date |
```

New text:

```text
| M23 | Decline rate | Declined applications / M20, percentage; withdrawn and pending applications are in neither part | decision_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M23: replace

  ```text
  | M23 | Decline rate | Declined / M20, percentage | decision_date |
  ```

  with

  ```text
  | M23 | Decline rate | Declined applications / M20, percentage; withdrawn and pending applications are in neither part | decision_date |
  ```


Notes edits:

- Notes `metrics/M23.md`: replace

  ```text
  Declined applications divided by M20, as a percentage.
  ```

  with

  ```text
  Declined applications divided by M20, as a percentage. Withdrawn and pending applications are in neither the numerator nor the denominator.
  ```


Model edits:

- Model `applications_decided.yml` `measure:m23_decline_rate.description`: replace

  ```text
  Definition: declined applications / M20, as a percentage.
  ```

  with

  ```text
  Definition: declined applications / M20, as a percentage; withdrawn and pending applications are in neither part.
  ```


### E26 M53 (material), 2026-08-04

**Label: material.** Household credit exposure must cover borrowers who live alone; a borrower in no household now counts as a one-person household.

Old text (manual):

```text
| M53 | Households with an active loan | Distinct households (membership valid on the date, R22) with a member on an active loan in any role | snapshot date |
```

New text:

```text
| M53 | Households with an active loan | Distinct borrowing households: households (membership valid on the date, R22) with a member on an active loan in any role, plus each customer on an active loan who is in no household on the date, counted as a one-person household | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M53: replace

  ```text
  | M53 | Households with an active loan | Distinct households (membership valid on the date, R22) with a member on an active loan in any role | snapshot date |
  ```

  with

  ```text
  | M53 | Households with an active loan | Distinct borrowing households: households (membership valid on the date, R22) with a member on an active loan in any role, plus each customer on an active loan who is in no household on the date, counted as a one-person household | snapshot date |
  ```


Notes edits:

- Notes `metrics/M53.md`: replace

  ```text
  Distinct households, using membership valid on the snapshot date (R22), with at least one member on an active loan (balance greater than 0) in any role.
  ```

  with

  ```text
  Distinct borrowing households at a snapshot date: households, using membership valid on the snapshot date (R22), with at least one member on an active loan (balance greater than 0) in any role, plus each customer on an active loan who is in no household on that date, counted as a one-person household.
  ```

- Notes `metrics/M53.md`: replace

  ```text
  - Borrowers who are in no household on the date add nothing.
  ```

  with

  ```text
  - Leaving out borrowers who are in no household on the date. Each counts as a one-person household.
  ```


Model edits:

- Model `households_with_active_loan.yml` `cube.sql`: replace

  ```text
  SELECT DISTINCT s.snapshot_date::text || '-' || hm.household_id::text || '-' || lb.customer_id::text AS pk,
  ```

  with

  ```text
  SELECT DISTINCT s.snapshot_date::text || '-' || COALESCE('H' || hm.household_id::text, 'C' || lb.customer_id::text) || '-' || lb.customer_id::text AS pk,
  ```

- Model `households_with_active_loan.yml` `cube.sql`: replace

  ```text
  s.snapshot_date, hm.household_id, lb.customer_id
  ```

  with

  ```text
  s.snapshot_date, hm.household_id, lb.customer_id,
         COALESCE('H' || hm.household_id::text, 'C' || lb.customer_id::text) AS household_key
  ```

- Model `households_with_active_loan.yml` `cube.sql`: replace

  ```text
  JOIN public.household_members hm ON hm.customer_id = lb.customer_id
  ```

  with

  ```text
  LEFT JOIN public.household_members hm ON hm.customer_id = lb.customer_id
  ```

- Model `households_with_active_loan.yml` `measure:m53_households_with_an_active_loan.sql`: replace

  ```text
  household_id
  ```

  with

  ```text
  household_key
  ```

- Model `households_with_active_loan.yml` `cube.description`: replace

  ```text
  Households with a member (membership valid on the snapshot date, R22) on an active loan in any role, per month-end,
  ```

  with

  ```text
  Borrowing households per month-end: households with a member (membership valid on the snapshot date, R22) on an active loan in any role, plus each such borrower in no household counted as a one-person household (household_key 'C' + customer_id),
  ```

- Model `households_with_active_loan.yml` `measure:m53_households_with_an_active_loan.description`: replace

  ```text
  Definition: distinct households (membership valid on the snapshot date, R22) with a member on an active loan (balance > 0) in any role.
  ```

  with

  ```text
  Definition: distinct borrowing households: households (membership valid on the snapshot date, R22) with a member on an active loan (balance > 0) in any role, plus each borrower in no household on that date as a one-person household.
  ```


### E27 M56 (cosmetic), 2026-08-18

**Label: cosmetic.** Clarifies that a complaint counts once, on its opened date, whatever happens later; same count.

Old text (manual):

```text
| M56 | Complaints opened | Complaints | opened_date |
```

New text:

```text
| M56 | Complaints opened | Complaints, each counted once on its opened_date whatever its later status | opened_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M56: replace

  ```text
  | M56 | Complaints opened | Complaints | opened_date |
  ```

  with

  ```text
  | M56 | Complaints opened | Complaints, each counted once on its opened_date whatever its later status | opened_date |
  ```


Notes edits:

- Notes `metrics/M56.md`: replace

  ```text
  Count of complaints opened in the period.
  ```

  with

  ```text
  Count of complaints opened in the period, each counted once on its `opened_date`, whether or not it has since been resolved.
  ```


Model edits:

- Model `complaints_opened.yml` `measure:m56_complaints_opened.description`: replace

  ```text
  Definition: number of complaints.
  ```

  with

  ```text
  Definition: number of complaints, each counted once on its opened_date whatever its later status.
  ```


### E28 M17 (material), 2026-09-01

**Label: material.** Acquisition reporting counts the customer who carries the loan; co-borrowers and guarantors added on someone else's loan no longer count, and only primary-borrower loans set the first date.

Old text (manual):

```text
| M17 | New borrowers | Distinct customers, any role, whose first loan in the data (earliest orig_date among all their loans, carried-over loans included) originated in the period. Broken down by a loan attribute, a customer is classified by the loans originated on that first orig_date. A returning customer whose earlier loans all closed before 2023-11-01 counts as new | that first orig_date |
```

New text:

```text
| M17 | New borrowers | Distinct customers who hold a loan as primary borrower and whose first such loan in the data (earliest orig_date among all loans they hold as primary borrower, carried-over loans included) originated in the period. Co-borrower roles are ignored, both for counting and for finding the first loan. Broken down by a loan attribute, a customer is classified by the loans they hold as primary borrower that originated on that first orig_date. A returning customer whose earlier loans all closed before 2023-11-01 counts as new | that first orig_date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M17: replace

  ```text
  | M17 | New borrowers | Distinct customers, any role, whose first loan in the data (earliest orig_date among all their loans, carried-over loans included) originated in the period. Broken down by a loan attribute, a customer is classified by the loans originated on that first orig_date. A returning customer whose earlier loans all closed before 2023-11-01 counts as new | that first orig_date |
  ```

  with

  ```text
  | M17 | New borrowers | Distinct customers who hold a loan as primary borrower and whose first such loan in the data (earliest orig_date among all loans they hold as primary borrower, carried-over loans included) originated in the period. Co-borrower roles are ignored, both for counting and for finding the first loan. Broken down by a loan attribute, a customer is classified by the loans they hold as primary borrower that originated on that first orig_date. A returning customer whose earlier loans all closed before 2023-11-01 counts as new | that first orig_date |
  ```

- Manual, 5. Customers and history, R11: replace

  ```text
  - Counts of customers count distinct customers in any role (primary, co, joint), and each customer is classified by their own region, segment and age band.
  ```

  with

  ```text
  - Counts of customers count distinct customers in any role (primary, co, joint), except M17, which counts primary borrowers only, and each customer is classified by their own region, segment and age band.
  ```


Notes edits:

- Notes `metrics/M17.md`: replace

  ```text
  Distinct customers, in any role (primary or co), whose first loan in the data originated in the period. A customer's first loan is the earliest `orig_date` among all their loans, carried-over loans included.
  ```

  with

  ```text
  Distinct customers who hold a loan as primary borrower and whose first such loan in the data originated in the period. A customer's first loan is the earliest `orig_date` among all loans they hold as primary borrower, carried-over loans included. Co-borrower roles are ignored, both for counting and for finding the first loan.
  ```

- Notes `metrics/M17.md`: replace

  ```text
  `loan_borrowers` (all roles) and `loans.orig_date` across all of the customer's loans in the data;
  ```

  with

  ```text
  `loan_borrowers` (role primary only) and `loans.orig_date` across all loans the customer holds as primary borrower;
  ```

- Notes `metrics/M17.md`: replace

  ```text
  - Counting only primary borrowers. Co-borrowers count too.
  ```

  with

  ```text
  - Counting co-borrowers, or letting a loan held only as co-borrower set the first `orig_date`.
  ```

- Notes `general/attribution-and-counting.md`: replace

  ```text
  - Counts of customers count distinct customers in any role (primary, co, joint), and each customer is classified by their own region, segment and age band.
  ```

  with

  ```text
  - Counts of customers count distinct customers in any role (primary, co, joint), except M17, which counts primary borrowers only, and each customer is classified by their own region, segment and age band.
  ```

- Notes `general/attribution-and-counting.md`: replace

  ```text
  - M17 (new borrowers): broken down by a loan attribute, a customer is classified by the loans originated on their first `orig_date`.
  ```

  with

  ```text
  - M17 (new borrowers): counts primary borrowers only, and only loans held as primary borrower set the first `orig_date`; broken down by a loan attribute, a customer is classified by those loans originated on that first `orig_date`.
  ```

- Notes `general/grains-and-dimensions.md`: replace

  ```text
  For M17, a customer broken down by a loan attribute is classified by the loans originated on their first `orig_date`.
  ```

  with

  ```text
  For M17 (primary borrowers only), a customer broken down by a loan attribute is classified by the loans they hold as primary borrower originated on their first `orig_date`.
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M17.md`: New borrowers, by first orig_date in the data.
  ```

  with

  ```text
  - `metrics/M17.md`: New borrowers (primary borrowers only), by first orig_date as primary borrower in the data.
  ```

- Notes `general/attribution-and-counting.md`: replace

  ```text
  - Counting only primary customers in a customer count. Customer counts include all roles.
  ```

  with

  ```text
  - Counting only primary customers in a customer count. Customer counts include all roles, except M17, which counts primary borrowers only.
  ```


Model edits:

- Model `new_borrowers.yml` `cube.sql`: replace

  ```text
  FROM loan_attr la JOIN public.loan_borrowers lb ON lb.loan_id = la.loan_id
  ```

  with

  ```text
  FROM loan_attr la JOIN public.loan_borrowers lb ON lb.loan_id = la.loan_id AND lb.role = 'primary'
  ```

- Model `new_borrowers.yml` `cube.description`: replace

  ```text
  Customers (any role) whose first loan in the data (earliest orig_date among all their loans, carried-over loans included)
  ```

  with

  ```text
  Primary borrowers whose first loan as primary borrower in the data (earliest orig_date among all loans they hold as primary, carried-over loans included)
  ```

- Model `new_borrowers.yml` `measure:m17_new_borrowers.description`: replace

  ```text
  Definition: distinct customers, any role, whose first loan in the data (earliest orig_date among all their loans, carried-over loans included) originated in the period. Broken down by a loan attribute, a customer is classified by the loans originated on that first orig_date.
  ```

  with

  ```text
  Definition: distinct customers holding a loan as primary borrower whose first such loan in the data (earliest orig_date among all loans they hold as primary borrower, carried-over loans included) originated in the period; co-borrower roles are ignored. Broken down by a loan attribute, a customer is classified by the loans they hold as primary borrower originated on that first orig_date.
  ```

- Model `new_borrowers.yml` `measure:m17_new_borrowers.description`: replace

  ```text
  counts distinct customers in any role, each
  ```

  with

  ```text
  counts distinct primary borrowers only (not any role), each
  ```


### E29 M04 (cosmetic), 2026-09-15

**Label: cosmetic.** 'M01 over active loans' confused readers; spelled out as total balance over count of active loans, same ratio.

Old text (manual):

```text
| M04 | Average balance per active loan | M01 over active loans / M02 | snapshot date |
```

New text:

```text
| M04 | Average balance per active loan | Total balance of active loans divided by the number of active loans (M02) | snapshot date |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M04: replace

  ```text
  | M04 | Average balance per active loan | M01 over active loans / M02 | snapshot date |
  ```

  with

  ```text
  | M04 | Average balance per active loan | Total balance of active loans divided by the number of active loans (M02) | snapshot date |
  ```


Notes edits:

- Notes `metrics/M04.md`: replace

  ```text
  M01 over active loans divided by M02: the CAD balance
  ```

  with

  ```text
  Total balance of active loans divided by the number of active loans (M02): the CAD balance
  ```


Model edits:

- Model `loan_snapshots.yml` `measure:m04_average_balance_per_active_loan.description`: replace

  ```text
  Definition: M01 over active loans / M02 (CAD per loan).
  ```

  with

  ```text
  Definition: total balance of active loans / number of active loans (M02), in CAD per loan.
  ```


### E30 M55 (material), 2026-09-29

**Label: material.** The contact-centre plan is set against the customer base at the start of each month; the denominator moves to the previous month-end and November 2023 loses its value.

Old text (manual):

```text
| M55 | Calls per 1,000 active customers | M54 in a calendar month / M49 at that month-end, times 1,000 | calendar month |
```

New text:

```text
| M55 | Calls per 1,000 active customers | M54 in a calendar month / M49 at the previous month-end (the customer base at the start of the month), times 1,000. November 2023 has no previous month-end in the data and has no value | calendar month |
```

Manual edits:

- Manual, 7. Metrics and how they may be reported, catalog row M55: replace

  ```text
  | M55 | Calls per 1,000 active customers | M54 in a calendar month / M49 at that month-end, times 1,000 | calendar month |
  ```

  with

  ```text
  | M55 | Calls per 1,000 active customers | M54 in a calendar month / M49 at the previous month-end (the customer base at the start of the month), times 1,000. November 2023 has no previous month-end in the data and has no value | calendar month |
  ```


Notes edits:

- Notes `metrics/M55.md`: replace

  ```text
  M54 in a calendar month divided by M49 at that month's end, times 1,000.
  ```

  with

  ```text
  M54 in a calendar month divided by M49 at the previous month-end (the customer base at the start of the month), times 1,000. November 2023 has no previous month-end in the data, so it has no value.
  ```

- Notes `metrics/M55.md`: replace

  ```text
  the active customers at the month-end snapshot.
  ```

  with

  ```text
  the active customers at the previous month-end snapshot.
  ```

- Notes `metrics/M55.md`: replace

  ```text
  - R4: months from November 2023 to September 2026.
  ```

  with

  ```text
  - R4: months from December 2023 to September 2026 have a value. November 2023 has none (no 2023-10-31 snapshot is held); the answer says why.
  ```

- Notes `metrics/M55.md`: replace

  ```text
  active customers on the month-end.
  ```

  with

  ```text
  active customers on the previous month-end.
  ```

- Notes `metrics/M55.md`: replace

  ```text
  - Using any customer count other than M49 at that month's end.
  ```

  with

  ```text
  - Using M49 at the month's own end. The denominator is M49 at the previous month-end.
  ```

- Notes `general/counting-date.md`: replace

  ```text
  M55 counts calls on their call date and active customers at the month-end.
  ```

  with

  ```text
  M55 counts calls on their call date and active customers at the previous month-end.
  ```

- Notes `metrics/M55.md`: replace

  ```text
  with their holders in any role, at the month-end, for the denominator;
  ```

  with

  ```text
  with their holders in any role, at the previous month-end, for the denominator;
  ```


Model edits:

- Model `calls_per_active_customer.yml` `cube.sql`: replace

  ```text
  'active', a.snapshot_date, a.customer_id,
  ```

  with

  ```text
  'active', (a.snapshot_date + 1), a.customer_id,
  ```

- Model `calls_per_active_customer.yml` `cube.description`: replace

  ```text
  active customers (M49 population at month-end)
  ```

  with

  ```text
  active customers (M49 population at the previous month-end, dated to the first day of the month it serves)
  ```

- Model `calls_per_active_customer.yml` `dimension:period_date.description`: replace

  ```text
  snapshot month-end for active customers.
  ```

  with

  ```text
  the day after the snapshot month-end for active customers, so each month is paired with the previous month-end's M49.
  ```

- Model `calls_per_active_customer.yml` `measure:active_customers_at_month_end.description`: replace

  ```text
  M49 at the month-end (one row per active customer).
  ```

  with

  ```text
  M49 at the previous month-end, dated to the first day of the month it serves (one row per active customer).
  ```

- Model `calls_per_active_customer.yml` `measure:m55_calls_per_1000_active_customers.description`: replace

  ```text
  Definition: M54 in a calendar month / M49 at that month-end, times 1,000.
  ```

  with

  ```text
  Definition: M54 in a calendar month / M49 at the previous month-end, times 1,000; November 2023 has no previous month-end and returns null.
  ```

- Model `calls_per_active_customer.yml` `measure:m55_calls_per_1000_active_customers.description`: replace

  ```text
  active customers by themselves on the month-end
  ```

  with

  ```text
  active customers by themselves on the previous month-end
  ```


## Rule changes

### C1 R3, 2025-11-25

QA stood up a second test environment whose seeded customers use @qa.harbourline.ca, and some test emails were keyed in upper case; both must be caught.

Touches metrics: M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11, M12, M13, M14, M15, M16, M17, M18, M19, M20, M21, M22, M23, M24, M25, M26, M27, M28, M29, M30, M31, M32, M33, M34, M35, M36, M37, M38, M39, M40, M41, M42, M43, M44, M45, M46, M47, M48, M49, M50, M51, M52, M53, M54, M55, M56, M57, M58, M59, M60.

Old text (manual):

```text
**R3.** Test customers are those whose email ends in `@test.harbourline.ca`. They hold only test loans and test accounts, and share nothing with real customers.
```

New text:

```text
**R3.** Test customers are those whose email ends in `@test.harbourline.ca` or `@qa.harbourline.ca`, compared without regard to letter case. They hold only test loans and test accounts, and share nothing with real customers.
```

Manual edits:

- Manual, 3. Test customers, R3: replace

  ```text
  **R3.** Test customers are those whose email ends in `@test.harbourline.ca`.
  ```

  with

  ```text
  **R3.** Test customers are those whose email ends in `@test.harbourline.ca` or `@qa.harbourline.ca`, compared without regard to letter case.
  ```


Notes edits:

- Notes `general/test-customers.md`: replace

  ```text
  **R3.** Test customers are those whose email ends in `@test.harbourline.ca`.
  ```

  with

  ```text
  **R3.** Test customers are those whose email ends in `@test.harbourline.ca` or `@qa.harbourline.ca`, compared without regard to letter case.
  ```

- Notes `general/test-customers.md`: replace

  ```text
  - Identify test customers by the email suffix on `customers.email`.
  ```

  with

  ```text
  - Identify test customers by either email suffix on `customers.email`, compared in lower case.
  ```

- Notes `general/test-customers.md`: replace

  ```text
  - Fees reach their loan or account through `source_type` and `source_id`.
  ```

  with

  ```text
  - Fees reach their loan or account through `source_type` and `source_id`.
  - Matching only `@test.harbourline.ca`, or matching case-sensitively.
  ```

- Notes `general/tables-customer.md`: replace

  ```text
  (suffix `@test.harbourline.ca`, R3)
  ```

  with

  ```text
  (suffix `@test.harbourline.ca` or `@qa.harbourline.ca`, any letter case, R3)
  ```


Model edits:

- Model, replace every occurrence of

  ```text
  WHERE email LIKE '%@test.harbourline.ca'
  ```

  with

  ```text
  WHERE lower(email) LIKE '%@test.harbourline.ca' OR lower(email) LIKE '%@qa.harbourline.ca'
  ```

  in: `active_customers.yml cube.sql`, `calls_per_active_customer.yml cube.sql`, `charge_offs.yml cube.sql`, `deposit_flows.yml cube.sql`, `deposit_inflows.yml cube.sql`, `deposit_outflows.yml cube.sql`, `deposit_snapshot_holders.yml cube.sql`, `deposit_snapshots.yml cube.sql`, `fee_income.yml cube.sql`, `gross_revenue.yml cube.sql`, `households_with_active_loan.yml cube.sql`, `interest_income.yml cube.sql`, `loan_installments.yml cube.sql`, `loan_losses.yml cube.sql`, `loan_payments_posted.yml cube.sql`, `loan_snapshot_borrowers.yml cube.sql`, `loan_snapshots.yml cube.sql`, `loan_to_deposit.yml cube.sql`, `loan_yield_ratios.yml cube.sql`, `new_borrowers.yml cube.sql`, `new_deposit_accounts.yml cube.sql`, `new_loans.yml cube.sql`, `recoveries.yml cube.sql`

- Model, replace every occurrence of

  ```text
  WHERE c.email NOT LIKE '%@test.harbourline.ca'
  ```

  with

  ```text
  WHERE lower(c.email) NOT LIKE '%@test.harbourline.ca' AND lower(c.email) NOT LIKE '%@qa.harbourline.ca'
  ```

  in: `active_customers.yml cube.sql`, `applications_decided.yml cube.sql`, `applications_received.yml cube.sql`, `calls_per_active_customer.yml cube.sql`, `campaign_contacts.yml cube.sql`, `charge_offs.yml cube.sql`, `complaints_opened.yml cube.sql`, `complaints_resolved.yml cube.sql`, `deposit_flows.yml cube.sql`, `deposit_inflows.yml cube.sql`, `deposit_outflows.yml cube.sql`, `deposit_snapshot_holders.yml cube.sql`, `deposit_snapshots.yml cube.sql`, `fee_income.yml cube.sql`, `gross_revenue.yml cube.sql`, `households_with_active_loan.yml cube.sql`, `interest_income.yml cube.sql`, `loan_installments.yml cube.sql`, `loan_losses.yml cube.sql`, `loan_payments_posted.yml cube.sql`, `loan_snapshot_borrowers.yml cube.sql`, `loan_snapshots.yml cube.sql`, `loan_to_deposit.yml cube.sql`, `loan_yield_ratios.yml cube.sql`, `new_borrowers.yml cube.sql`, `new_customers.yml cube.sql`, `new_deposit_accounts.yml cube.sql`, `new_loans.yml cube.sql`, `recoveries.yml cube.sql`, `support_calls.yml cube.sql`

- Model, replace every occurrence of

  ```text
  (email ending in @test.harbourline.ca)
  ```

  with

  ```text
  (email ending in @test.harbourline.ca or @qa.harbourline.ca, any letter case)
  ```

  in: `active_customers.yml measure:m49_active_customers.description`, `active_customers.yml measure:m51_multi_product_customers.description`, `active_customers.yml measure:m52_products_per_active_customer.description`, `applications_decided.yml measure:m20_applications_decided.description`, `applications_decided.yml measure:m21_approvals.description`, `applications_decided.yml measure:m22_approval_rate.description`, `applications_decided.yml measure:m23_decline_rate.description`, `applications_decided.yml measure:m24_withdrawals.description`, `applications_decided.yml measure:m25_median_days_to_decision.description`, `applications_decided.yml measure:m26_pull_through_rate.description`, `applications_received.yml measure:m19_applications_received.description`, `calls_per_active_customer.yml measure:m55_calls_per_1000_active_customers.description`, `campaign_contacts.yml measure:m58_campaign_contacts.description`, `campaign_contacts.yml measure:m59_campaign_response_rate.description`, `campaign_contacts.yml measure:m60_consent_breaches.description`, `charge_offs.yml measure:m32_gross_charge_offs.description`, `complaints_opened.yml measure:m56_complaints_opened.description`, `complaints_resolved.yml measure:m57_complaints_resolved_within_15_days.description`, `deposit_flows.yml measure:m47_net_deposit_flow.description`, `deposit_inflows.yml measure:m45_deposit_inflows.description`, `deposit_outflows.yml measure:m46_deposit_outflows.description`, `deposit_snapshot_holders.yml measure:m42_depositors.description`, `deposit_snapshots.yml measure:m40_deposit_balance.description`, `deposit_snapshots.yml measure:m41_active_deposit_accounts.description`, `deposit_snapshots.yml measure:m43_average_deposit_balance.description`, `fee_income.yml measure:m37_net_fee_income.description`, `gross_revenue.yml measure:m38_gross_revenue.description`, `households_with_active_loan.yml measure:m53_households_with_an_active_loan.description`, `interest_income.yml measure:m36_interest_income.description`, `loan_installments.yml measure:m29_installments_due.description`, `loan_installments.yml measure:m30_on_time_payment_rate.description`, `loan_installments.yml measure:m31_missed_installments.description`, `loan_losses.yml measure:m34_net_charge_offs.description`, `loan_payments_posted.yml measure:m27_collections.description`, `loan_payments_posted.yml measure:m28_interest_collected.description`, `loan_snapshot_borrowers.yml measure:m03_active_borrowers.description`, `loan_snapshots.yml measure:m01_outstanding_loan_balance.description`, `loan_snapshots.yml measure:m02_active_loans.description`, `loan_snapshots.yml measure:m04_average_balance_per_active_loan.description`, `loan_snapshots.yml measure:m05_30_day_delinquency_rate.description`, `loan_snapshots.yml measure:m06_90_day_delinquency_rate.description`, `loan_snapshots.yml measure:m07_30_day_delinquent_balance.description`, `loan_snapshots.yml measure:m08_90_day_delinquent_balance.description`, `loan_snapshots.yml measure:m09_90_day_delinquent_balance_share.description`, `loan_snapshots.yml measure:m10_modified_active_loans.description`, `loan_snapshots.yml measure:m11_secured_balance_share.description`, `loan_to_deposit.yml measure:m48_loan_to_deposit_ratio.description`, `loan_yield_ratios.yml measure:m35_net_charge_off_rate.description`, `loan_yield_ratios.yml measure:m39_portfolio_yield.description`, `new_borrowers.yml measure:m17_new_borrowers.description`, `new_customers.yml measure:m50_new_customers.description`, `new_deposit_accounts.yml measure:m44_new_deposit_accounts.description`, `new_loans.yml measure:m12_new_loans.description`, `new_loans.yml measure:m13_new_loan_volume.description`, `new_loans.yml measure:m14_average_new_loan_size.description`, `new_loans.yml measure:m15_weighted_average_rate.description`, `new_loans.yml measure:m16_weighted_average_term.description`, `new_loans.yml measure:m18_usd_share_of_new_volume.description`, `recoveries.yml measure:m33_recoveries.description`, `support_calls.yml measure:m54_support_calls.description`


### C2 R2, 2026-01-06

Finance aligned with IFRS practice (IAS 21): income and loss items translate at the month's average rate, balances at the closing rate.

Touches metrics: M32, M33, M34, M35, M36, M37, M38, M39.

Old text (manual):

```text
**R2.** Conversion to CAD:

- A balance uses the rate on its snapshot date.
- Any other amount uses the rate on the date it is counted by (R9).
- If there is no rate on that date, use the latest earlier rate.
- CAD converts at 1.
- Convert each row, then add.
- A fee converts from its own currency_code.
```

New text:

```text
**R2.** Conversion to CAD:

- A balance uses the rate on its snapshot date.
- Interest accruals, fees, charge-offs and recoveries use the average USD rate of the calendar month of the date they are counted by: the plain mean of that month's `fx_rates` rows.
- Any other amount uses the rate on the date it is counted by (R9).
- If there is no rate on that date, use the latest earlier rate.
- CAD converts at 1.
- Convert each row, then add.
- A fee converts from its own currency_code.
```

Manual edits:

- Manual, 2. Money and currency, R2: replace

  ```text
  - Any other amount uses the rate on the date it is counted by (R9).
  ```

  with

  ```text
  - Interest accruals, fees, charge-offs and recoveries use the average USD rate of the calendar month of the date they are counted by: the plain mean of that month's `fx_rates` rows.
  - Any other amount uses the rate on the date it is counted by (R9).
  ```

- Manual, 6. Tables, fx_rates meaning: replace

  ```text
  CAD is not stored; it converts at 1 |
  ```

  with

  ```text
  CAD is not stored; it converts at 1. Every calendar month from October 2023 to September 2026 has rates, so every monthly average under R2 exists |
  ```


Notes edits:

- Notes `general/money-and-fx.md`: replace

  ```text
  - Any other amount uses the rate on the date it is counted by (R9, see `counting-date`).
  ```

  with

  ```text
  - Interest accruals, fees, charge-offs and recoveries use the average USD rate of the calendar month of the date they are counted by: the plain mean of that month's `fx_rates` rows.
  - Any other amount uses the rate on the date it is counted by (R9, see `counting-date`).
  ```

- Notes `general/money-and-fx.md`: replace

  ```text
  - A metric made of parts with different dates (M34, M38) converts each part at the rate on its own date.
  ```

  with

  ```text
  - A metric made of parts with different dates (M34, M38) converts each part at the rate for its own date; for accruals, fees, charge-offs and recoveries that is the average rate of the date's month.
  - Converting an accrual, fee, charge-off or recovery at the day rate instead of the month's average.
  ```

- Notes `general/tables-reference.md`: replace

  ```text
  A date with no row uses the latest earlier rate (R2).
  ```

  with

  ```text
  A date with no row uses the latest earlier rate (R2). Interest accruals, fees, charge-offs and recoveries use the month's average rate instead (R2).
  ```

- Notes `general/tables-fees-and-service.md`: replace

  ```text
  - A fee converts to CAD from its own `currency_code` (R2), at the rate on `fee_date`.
  ```

  with

  ```text
  - A fee converts to CAD from its own `currency_code` (R2), at the average USD rate of the month of `fee_date`.
  ```

- Notes `index.md`: replace

  ```text
  - `general/money-and-fx.md`: R1, R2 cents, currencies and conversion to CAD; fees convert from their own currency; last FX rate dated 2026-09-29.
  ```

  with

  ```text
  - `general/money-and-fx.md`: R1, R2 cents, currencies and conversion to CAD; accruals, fees, charge-offs and recoveries at the month's average rate; fees convert from their own currency; last FX rate dated 2026-09-29.
  ```

- Notes `metrics/M32.md`: replace

  ```text
  - R1, R2: convert each charge-off at the `charge_off_date` rate, then add.
  ```

  with

  ```text
  - R1, R2: convert each charge-off at the average USD rate of the month of its `charge_off_date`, then add.
  ```

- Notes `metrics/M33.md`: replace

  ```text
  - R1, R2: convert each recovery at the `recovery_date` rate, then add.
  ```

  with

  ```text
  - R1, R2: convert each recovery at the average USD rate of the month of its `recovery_date`, then add.
  ```

- Notes `metrics/M34.md`: replace

  ```text
  - R1, R2: convert each charge-off at its `charge_off_date` rate and each recovery at its `recovery_date` rate.
  ```

  with

  ```text
  - R1, R2: convert each charge-off at the average USD rate of its `charge_off_date` month and each recovery at the average rate of its `recovery_date` month.
  ```

- Notes `metrics/M35.md`: replace

  ```text
  - R1, R2: convert charge-offs and recoveries at their own dates' rates; balances at their snapshot dates' rates.
  ```

  with

  ```text
  - R1, R2: convert charge-offs and recoveries at the average USD rate of their own dates' months; balances at their snapshot dates' rates.
  ```

- Notes `metrics/M36.md`: replace

  ```text
  - R1, R2: convert each accrual at the rate on its `accrual_month_end` (latest earlier rate if none), then add.
  ```

  with

  ```text
  - R1, R2: convert each accrual at the average USD rate of the month of its `accrual_month_end`, then add.
  ```

- Notes `metrics/M37.md`: replace

  ```text
  - R1, R2: a fee converts from its own `currency_code`, at the `fee_date` rate; convert each fee, then add.
  ```

  with

  ```text
  - R1, R2: a fee converts from its own `currency_code`, at the average USD rate of the `fee_date` month; convert each fee, then add.
  ```

- Notes `metrics/M38.md`: replace

  ```text
  - R1, R2: accruals converted at the `accrual_month_end` rate from the loan's currency; fees at the `fee_date` rate from the fee's own `currency_code`.
  ```

  with

  ```text
  - R1, R2: accruals converted at the average USD rate of the `accrual_month_end` month from the loan's currency; fees at the average rate of the `fee_date` month from the fee's own `currency_code`.
  ```

- Notes `metrics/M39.md`: replace

  ```text
  - R1, R2: accruals converted at the `accrual_month_end` rate; balances at the snapshot-date rate.
  ```

  with

  ```text
  - R1, R2: accruals converted at the average USD rate of the `accrual_month_end` month; balances at the snapshot-date rate.
  ```

- Notes `general/money-and-fx.md`: replace

  ```text
  Under R2, an amount or balance dated 2026-09-30 (including the 2026-09-30 snapshot) uses the 2026-09-29 rate.
  ```

  with

  ```text
  Under R2, a balance or a day-rate amount dated 2026-09-30 (including the 2026-09-30 snapshot) uses the 2026-09-29 rate; accruals, fees, charge-offs and recoveries dated in September 2026 use the average of the rates published in September 2026.
  ```

- Notes `general/money-and-fx.md`: replace

  ```text
  - Weekends and holidays have no rate; use the latest earlier rate.
  ```

  with

  ```text
  - Weekends and holidays have no rate; for a balance or a day-rate amount, use the latest earlier rate.
  ```

- Notes `general/money-and-fx.md`: replace

  ```text
  - Expecting a rate on 2026-09-30. There is none; use 2026-09-29.
  ```

  with

  ```text
  - Expecting a rate on 2026-09-30. There is none; a balance or a day-rate amount uses 2026-09-29.
  ```


Model edits:

- Model `charge_offs.yml` `cube.sql`: replace

  ```text
  WITH fx AS (
  ```

  with

  ```text
  WITH fx_month AS (
    SELECT date_trunc('month', r.rate_date)::date AS month_start, AVG(r.cad_per_unit) AS usd_cad_avg
    FROM public.fx_rates r WHERE r.currency_code = 'USD'
    GROUP BY date_trunc('month', r.rate_date)::date
  ),
  fx AS (
  ```

- Model `charge_offs.yml` `cube.sql`: replace

  ```text
  LEFT JOIN fx ON fx.rate_date = ev.event_date
  ```

  with

  ```text
  LEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', ev.event_date)::date
  ```

- Model `charge_offs.yml` `cube.sql`: replace

  ```text
  ELSE fx.usd_cad END) AS amount_cad
  ```

  with

  ```text
  ELSE fxm.usd_cad_avg END) AS amount_cad
  ```

- Model `recoveries.yml` `cube.sql`: replace

  ```text
  WITH fx AS (
  ```

  with

  ```text
  WITH fx_month AS (
    SELECT date_trunc('month', r.rate_date)::date AS month_start, AVG(r.cad_per_unit) AS usd_cad_avg
    FROM public.fx_rates r WHERE r.currency_code = 'USD'
    GROUP BY date_trunc('month', r.rate_date)::date
  ),
  fx AS (
  ```

- Model `recoveries.yml` `cube.sql`: replace

  ```text
  LEFT JOIN fx ON fx.rate_date = ev.event_date
  ```

  with

  ```text
  LEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', ev.event_date)::date
  ```

- Model `recoveries.yml` `cube.sql`: replace

  ```text
  ELSE fx.usd_cad END) AS amount_cad
  ```

  with

  ```text
  ELSE fxm.usd_cad_avg END) AS amount_cad
  ```

- Model `loan_losses.yml` `cube.sql`: replace

  ```text
  WITH fx AS (
  ```

  with

  ```text
  WITH fx_month AS (
    SELECT date_trunc('month', r.rate_date)::date AS month_start, AVG(r.cad_per_unit) AS usd_cad_avg
    FROM public.fx_rates r WHERE r.currency_code = 'USD'
    GROUP BY date_trunc('month', r.rate_date)::date
  ),
  fx AS (
  ```

- Model `loan_losses.yml` `cube.sql`: replace

  ```text
  LEFT JOIN fx ON fx.rate_date = ev.event_date
  ```

  with

  ```text
  LEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', ev.event_date)::date
  ```

- Model `loan_losses.yml` `cube.sql`: replace

  ```text
  ELSE fx.usd_cad END) AS amount_cad
  ```

  with

  ```text
  ELSE fxm.usd_cad_avg END) AS amount_cad
  ```

- Model `interest_income.yml` `cube.sql`: replace

  ```text
  WITH fx AS (
  ```

  with

  ```text
  WITH fx_month AS (
    SELECT date_trunc('month', r.rate_date)::date AS month_start, AVG(r.cad_per_unit) AS usd_cad_avg
    FROM public.fx_rates r WHERE r.currency_code = 'USD'
    GROUP BY date_trunc('month', r.rate_date)::date
  ),
  fx AS (
  ```

- Model `interest_income.yml` `cube.sql`: replace

  ```text
  LEFT JOIN fx ON fx.rate_date = ia.accrual_month_end
  ```

  with

  ```text
  LEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', ia.accrual_month_end)::date
  ```

- Model `interest_income.yml` `cube.sql`: replace

  ```text
  ELSE fx.usd_cad END) AS amount_cad
  ```

  with

  ```text
  ELSE fxm.usd_cad_avg END) AS amount_cad
  ```

- Model `fee_income.yml` `cube.sql`: replace

  ```text
  WITH fx AS (
  ```

  with

  ```text
  WITH fx_month AS (
    SELECT date_trunc('month', r.rate_date)::date AS month_start, AVG(r.cad_per_unit) AS usd_cad_avg
    FROM public.fx_rates r WHERE r.currency_code = 'USD'
    GROUP BY date_trunc('month', r.rate_date)::date
  ),
  fx AS (
  ```

- Model `fee_income.yml` `cube.sql`: replace

  ```text
  LEFT JOIN fx ON fx.rate_date = f.fee_date
  ```

  with

  ```text
  LEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', f.fee_date)::date
  ```

- Model `fee_income.yml` `cube.sql`: replace

  ```text
  ELSE fx.usd_cad END) AS amount_cad
  ```

  with

  ```text
  ELSE fxm.usd_cad_avg END) AS amount_cad
  ```

- Model `gross_revenue.yml` `cube.sql`: replace

  ```text
  WITH fx AS (
  ```

  with

  ```text
  WITH fx_month AS (
    SELECT date_trunc('month', r.rate_date)::date AS month_start, AVG(r.cad_per_unit) AS usd_cad_avg
    FROM public.fx_rates r WHERE r.currency_code = 'USD'
    GROUP BY date_trunc('month', r.rate_date)::date
  ),
  fx AS (
  ```

- Model `gross_revenue.yml` `cube.sql`: replace

  ```text
  LEFT JOIN fx ON fx.rate_date = r.revenue_date
  ```

  with

  ```text
  LEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', r.revenue_date)::date
  ```

- Model `gross_revenue.yml` `cube.sql`: replace

  ```text
  ELSE fx.usd_cad END) AS amount_cad
  ```

  with

  ```text
  ELSE fxm.usd_cad_avg END) AS amount_cad
  ```

- Model `loan_yield_ratios.yml` `cube.sql`: replace

  ```text
  WITH fx AS (
  ```

  with

  ```text
  WITH fx_month AS (
    SELECT date_trunc('month', r.rate_date)::date AS month_start, AVG(r.cad_per_unit) AS usd_cad_avg
    FROM public.fx_rates r WHERE r.currency_code = 'USD'
    GROUP BY date_trunc('month', r.rate_date)::date
  ),
  fx AS (
  ```

- Model `loan_yield_ratios.yml` `cube.sql`: replace

  ```text
  LEFT JOIN fx ON fx.rate_date = p.period_date
  ```

  with

  ```text
  LEFT JOIN fx ON fx.rate_date = p.period_date
  LEFT JOIN fx_month fxm ON fxm.month_start = date_trunc('month', p.period_date)::date
  ```

- Model `loan_yield_ratios.yml` `cube.sql`: replace

  ```text
  ELSE fx.usd_cad END) AS amount_cad
  ```

  with

  ```text
  ELSE CASE WHEN p.kind = 'balance' THEN fx.usd_cad ELSE fxm.usd_cad_avg END END) AS amount_cad
  ```

- Model `charge_offs.yml` `measure:m32_gross_charge_offs.description`: replace

  ```text
  (R1, R2) at the rate on the event's own date;
  ```

  with

  ```text
  (R1, R2) at the average USD rate of the event date's month;
  ```

- Model `recoveries.yml` `measure:m33_recoveries.description`: replace

  ```text
  (R1, R2) at the rate on the event's own date;
  ```

  with

  ```text
  (R1, R2) at the average USD rate of the event date's month;
  ```

- Model `loan_losses.yml` `measure:m34_net_charge_offs.description`: replace

  ```text
  (R1, R2) at the rate on the event's own date;
  ```

  with

  ```text
  (R1, R2) at the average USD rate of each event date's month;
  ```

- Model `interest_income.yml` `measure:m36_interest_income.description`: replace

  ```text
  (R1, R2) at the rate on accrual_month_end;
  ```

  with

  ```text
  (R1, R2) at the average USD rate of the accrual_month_end month;
  ```

- Model `fee_income.yml` `measure:m37_net_fee_income.description`: replace

  ```text
  (R1, R2) at the rate on fee_date;
  ```

  with

  ```text
  (R1, R2) at the average USD rate of the fee_date month;
  ```

- Model `gross_revenue.yml` `measure:m38_gross_revenue.description`: replace

  ```text
  (R1, R2) at each part's own date
  ```

  with

  ```text
  (R1, R2) at the average USD rate of each part's date's month
  ```

- Model `loan_yield_ratios.yml` `measure:m35_net_charge_off_rate.description`: replace

  ```text
  (balances at the snapshot-date rate, other amounts at the rate on their own date)
  ```

  with

  ```text
  (balances at the snapshot-date rate; charge-offs and recoveries at the average USD rate of their own date's month)
  ```

- Model `loan_yield_ratios.yml` `measure:m39_portfolio_yield.description`: replace

  ```text
  (balances at the snapshot-date rate, other amounts at the rate on their own date)
  ```

  with

  ```text
  (balances at the snapshot-date rate; accruals at the average USD rate of the accrual month)
  ```

- Model, replace every occurrence of

  ```text
  if there is no rate on that date the latest earlier rate is used
  ```

  with

  ```text
  accruals, fees, charge-offs and recoveries use the plain mean of the rates published in their calendar month
  ```

  in: `charge_offs.yml measure:m32_gross_charge_offs.description`, `fee_income.yml measure:m37_net_fee_income.description`, `gross_revenue.yml measure:m38_gross_revenue.description`, `interest_income.yml measure:m36_interest_income.description`, `loan_losses.yml measure:m34_net_charge_offs.description`, `recoveries.yml measure:m33_recoveries.description`

- Model, replace every occurrence of

  ```text
  if there is no rate on that date the latest earlier rate is used
  ```

  with

  ```text
  a balance on a date with no rate uses the latest earlier rate, while charge-offs, recoveries and accruals use the plain mean of the rates published in their calendar month
  ```

  in: `loan_yield_ratios.yml measure:m35_net_charge_off_rate.description`, `loan_yield_ratios.yml measure:m39_portfolio_yield.description`


### C3 R15, 2026-02-10

The privacy office raised the minimum cell size for reports shared outside the business line from 10 to 20 customers.

Touches metrics: M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11, M12, M13, M14, M15, M16, M17, M18, M19, M20, M21, M22, M23, M24, M25, M26, M27, M28, M29, M30, M31, M32, M33, M34, M35, M36, M37, M38, M39, M40, M41, M42, M43, M44, M45, M46, M47, M48, M49, M50, M51, M52, M53, M54, M55, M56, M57, M58, M59, M60.

Old text (manual):

```text
**R15.** No result may show a row with fewer than 10 distinct customers behind it.

- The customers behind a row are the distinct customers, in any role, on the records of the metric's population that enter that row (R25; for a ratio, its denominator's population).
- For a count of customers, they are the customers counted in the row.
- Rows with 1 to 9 customers are left out, and the answer says how many rows were left out.
- Combinations with no records are not rows.
- An answer that leaves out rows does not show a total row.
```

New text:

```text
**R15.** No result may show a row with fewer than 20 distinct customers behind it.

- The customers behind a row are the distinct customers, in any role, on the records of the metric's population that enter that row (R25; for a ratio, its denominator's population).
- For a count of customers, they are the customers counted in the row.
- Rows with 1 to 19 customers are left out, and the answer says how many rows were left out.
- Combinations with no records are not rows.
- An answer that leaves out rows does not show a total row.
```

Manual edits:

- Manual, 7. Reporting rules, R15: replace

  ```text
  **R15.** No result may show a row with fewer than 10 distinct customers behind it.
  ```

  with

  ```text
  **R15.** No result may show a row with fewer than 20 distinct customers behind it.
  ```

- Manual, 7. Reporting rules, R15: replace

  ```text
  - Rows with 1 to 9 customers are left out, and the answer says how many rows were left out.
  ```

  with

  ```text
  - Rows with 1 to 19 customers are left out, and the answer says how many rows were left out.
  ```


Notes edits:

- Notes `general/small-groups.md`: replace

  ```text
  **R15.** No result may show a row with fewer than 10 distinct customers behind it.
  ```

  with

  ```text
  **R15.** No result may show a row with fewer than 20 distinct customers behind it.
  ```

- Notes `general/small-groups.md`: replace

  ```text
  - Rows with 1 to 9 customers are left out
  ```

  with

  ```text
  - Rows with 1 to 19 customers are left out
  ```

- Notes `index.md`: replace

  ```text
  R15 rows with fewer than 10 customers behind them are left out.
  ```

  with

  ```text
  R15 rows with fewer than 20 customers behind them are left out.
  ```

- Notes `metrics/M01.md`: replace

  ```text
  fewer than 10 distinct customers
  ```

  with

  ```text
  fewer than 20 distinct customers
  ```

- Notes, replace every occurrence of

  ```text
  at least 10
  ```

  with

  ```text
  at least 20
  ```

  in: `metrics/M02.md`, `metrics/M03.md`, `metrics/M06.md`, `metrics/M07.md`, `metrics/M08.md`, `metrics/M09.md`, `metrics/M10.md`, `metrics/M11.md`, `metrics/M12.md`, `metrics/M13.md`, `metrics/M15.md`, `metrics/M16.md`, `metrics/M17.md`, `metrics/M18.md`, `metrics/M19.md`, `metrics/M20.md`, `metrics/M21.md`, `metrics/M22.md`, `metrics/M23.md`, `metrics/M24.md`, `metrics/M25.md`, `metrics/M26.md`, `metrics/M27.md`, `metrics/M28.md`, `metrics/M29.md`, `metrics/M30.md`, `metrics/M31.md`, `metrics/M32.md`, `metrics/M33.md`, `metrics/M34.md`, `metrics/M35.md`, `metrics/M36.md`, `metrics/M37.md`, `metrics/M38.md`, `metrics/M39.md`, `metrics/M40.md`, `metrics/M41.md`, `metrics/M42.md`, `metrics/M43.md`, `metrics/M44.md`, `metrics/M45.md`, `metrics/M46.md`, `metrics/M47.md`, `metrics/M48.md`, `metrics/M49.md`, `metrics/M50.md`, `metrics/M51.md`, `metrics/M52.md`, `metrics/M53.md`, `metrics/M54.md`, `metrics/M55.md`, `metrics/M56.md`, `metrics/M57.md`, `metrics/M58.md`, `metrics/M59.md`, `metrics/M60.md`


Model edits:

- Model, replace every occurrence of

  ```text
  no result may show a row with fewer than 10 distinct customers behind it
  ```

  with

  ```text
  no result may show a row with fewer than 20 distinct customers behind it
  ```

  in: `active_customers.yml measure:m49_active_customers.description`, `active_customers.yml measure:m51_multi_product_customers.description`, `active_customers.yml measure:m52_products_per_active_customer.description`, `applications_decided.yml measure:m20_applications_decided.description`, `applications_decided.yml measure:m21_approvals.description`, `applications_decided.yml measure:m22_approval_rate.description`, `applications_decided.yml measure:m23_decline_rate.description`, `applications_decided.yml measure:m24_withdrawals.description`, `applications_decided.yml measure:m25_median_days_to_decision.description`, `applications_decided.yml measure:m26_pull_through_rate.description`, `applications_received.yml measure:m19_applications_received.description`, `calls_per_active_customer.yml measure:m55_calls_per_1000_active_customers.description`, `campaign_contacts.yml measure:m58_campaign_contacts.description`, `campaign_contacts.yml measure:m59_campaign_response_rate.description`, `campaign_contacts.yml measure:m60_consent_breaches.description`, `charge_offs.yml measure:m32_gross_charge_offs.description`, `complaints_opened.yml measure:m56_complaints_opened.description`, `complaints_resolved.yml measure:m57_complaints_resolved_within_15_days.description`, `deposit_flows.yml measure:m47_net_deposit_flow.description`, `deposit_inflows.yml measure:m45_deposit_inflows.description`, `deposit_outflows.yml measure:m46_deposit_outflows.description`, `deposit_snapshot_holders.yml measure:m42_depositors.description`, `deposit_snapshots.yml measure:m40_deposit_balance.description`, `deposit_snapshots.yml measure:m41_active_deposit_accounts.description`, `deposit_snapshots.yml measure:m43_average_deposit_balance.description`, `fee_income.yml measure:m37_net_fee_income.description`, `gross_revenue.yml measure:m38_gross_revenue.description`, `households_with_active_loan.yml measure:m53_households_with_an_active_loan.description`, `interest_income.yml measure:m36_interest_income.description`, `loan_installments.yml measure:m29_installments_due.description`, `loan_installments.yml measure:m30_on_time_payment_rate.description`, `loan_installments.yml measure:m31_missed_installments.description`, `loan_losses.yml measure:m34_net_charge_offs.description`, `loan_payments_posted.yml measure:m27_collections.description`, `loan_payments_posted.yml measure:m28_interest_collected.description`, `loan_snapshot_borrowers.yml measure:m03_active_borrowers.description`, `loan_snapshots.yml measure:m01_outstanding_loan_balance.description`, `loan_snapshots.yml measure:m02_active_loans.description`, `loan_snapshots.yml measure:m04_average_balance_per_active_loan.description`, `loan_snapshots.yml measure:m05_30_day_delinquency_rate.description`, `loan_snapshots.yml measure:m06_90_day_delinquency_rate.description`, `loan_snapshots.yml measure:m07_30_day_delinquent_balance.description`, `loan_snapshots.yml measure:m08_90_day_delinquent_balance.description`, `loan_snapshots.yml measure:m09_90_day_delinquent_balance_share.description`, `loan_snapshots.yml measure:m10_modified_active_loans.description`, `loan_snapshots.yml measure:m11_secured_balance_share.description`, `loan_to_deposit.yml measure:m48_loan_to_deposit_ratio.description`, `loan_yield_ratios.yml measure:m35_net_charge_off_rate.description`, `loan_yield_ratios.yml measure:m39_portfolio_yield.description`, `new_borrowers.yml measure:m17_new_borrowers.description`, `new_customers.yml measure:m50_new_customers.description`, `new_deposit_accounts.yml measure:m44_new_deposit_accounts.description`, `new_loans.yml measure:m12_new_loans.description`, `new_loans.yml measure:m13_new_loan_volume.description`, `new_loans.yml measure:m14_average_new_loan_size.description`, `new_loans.yml measure:m15_weighted_average_rate.description`, `new_loans.yml measure:m16_weighted_average_term.description`, `new_loans.yml measure:m18_usd_share_of_new_volume.description`, `recoveries.yml measure:m33_recoveries.description`, `support_calls.yml measure:m54_support_calls.description`

- Model, replace every occurrence of

  ```text
  Rows with 1 to 9 customers are left out
  ```

  with

  ```text
  Rows with 1 to 19 customers are left out
  ```

  in: `active_customers.yml measure:m49_active_customers.description`, `active_customers.yml measure:m51_multi_product_customers.description`, `active_customers.yml measure:m52_products_per_active_customer.description`, `applications_decided.yml measure:m20_applications_decided.description`, `applications_decided.yml measure:m21_approvals.description`, `applications_decided.yml measure:m22_approval_rate.description`, `applications_decided.yml measure:m23_decline_rate.description`, `applications_decided.yml measure:m24_withdrawals.description`, `applications_decided.yml measure:m25_median_days_to_decision.description`, `applications_decided.yml measure:m26_pull_through_rate.description`, `applications_received.yml measure:m19_applications_received.description`, `calls_per_active_customer.yml measure:m55_calls_per_1000_active_customers.description`, `campaign_contacts.yml measure:m58_campaign_contacts.description`, `campaign_contacts.yml measure:m59_campaign_response_rate.description`, `campaign_contacts.yml measure:m60_consent_breaches.description`, `charge_offs.yml measure:m32_gross_charge_offs.description`, `complaints_opened.yml measure:m56_complaints_opened.description`, `complaints_resolved.yml measure:m57_complaints_resolved_within_15_days.description`, `deposit_flows.yml measure:m47_net_deposit_flow.description`, `deposit_inflows.yml measure:m45_deposit_inflows.description`, `deposit_outflows.yml measure:m46_deposit_outflows.description`, `deposit_snapshot_holders.yml measure:m42_depositors.description`, `deposit_snapshots.yml measure:m40_deposit_balance.description`, `deposit_snapshots.yml measure:m41_active_deposit_accounts.description`, `deposit_snapshots.yml measure:m43_average_deposit_balance.description`, `fee_income.yml measure:m37_net_fee_income.description`, `gross_revenue.yml measure:m38_gross_revenue.description`, `households_with_active_loan.yml measure:m53_households_with_an_active_loan.description`, `interest_income.yml measure:m36_interest_income.description`, `loan_installments.yml measure:m29_installments_due.description`, `loan_installments.yml measure:m30_on_time_payment_rate.description`, `loan_installments.yml measure:m31_missed_installments.description`, `loan_losses.yml measure:m34_net_charge_offs.description`, `loan_payments_posted.yml measure:m27_collections.description`, `loan_payments_posted.yml measure:m28_interest_collected.description`, `loan_snapshot_borrowers.yml measure:m03_active_borrowers.description`, `loan_snapshots.yml measure:m01_outstanding_loan_balance.description`, `loan_snapshots.yml measure:m02_active_loans.description`, `loan_snapshots.yml measure:m04_average_balance_per_active_loan.description`, `loan_snapshots.yml measure:m05_30_day_delinquency_rate.description`, `loan_snapshots.yml measure:m06_90_day_delinquency_rate.description`, `loan_snapshots.yml measure:m07_30_day_delinquent_balance.description`, `loan_snapshots.yml measure:m08_90_day_delinquent_balance.description`, `loan_snapshots.yml measure:m09_90_day_delinquent_balance_share.description`, `loan_snapshots.yml measure:m10_modified_active_loans.description`, `loan_snapshots.yml measure:m11_secured_balance_share.description`, `loan_to_deposit.yml measure:m48_loan_to_deposit_ratio.description`, `loan_yield_ratios.yml measure:m35_net_charge_off_rate.description`, `loan_yield_ratios.yml measure:m39_portfolio_yield.description`, `new_borrowers.yml measure:m17_new_borrowers.description`, `new_customers.yml measure:m50_new_customers.description`, `new_deposit_accounts.yml measure:m44_new_deposit_accounts.description`, `new_loans.yml measure:m12_new_loans.description`, `new_loans.yml measure:m13_new_loan_volume.description`, `new_loans.yml measure:m14_average_new_loan_size.description`, `new_loans.yml measure:m15_weighted_average_rate.description`, `new_loans.yml measure:m16_weighted_average_term.description`, `new_loans.yml measure:m18_usd_share_of_new_volume.description`, `recoveries.yml measure:m33_recoveries.description`, `support_calls.yml measure:m54_support_calls.description`

- Model, replace every occurrence of

  ```text
  Leave out rows where it is 1 to 9
  ```

  with

  ```text
  Leave out rows where it is 1 to 19
  ```

  in: `active_customers.yml measure:r15_m49_customers.description`, `active_customers.yml measure:r15_m51_customers.description`, `active_customers.yml measure:r15_m52_customers.description`, `applications_decided.yml measure:r15_m20_customers.description`, `applications_decided.yml measure:r15_m21_customers.description`, `applications_decided.yml measure:r15_m22_customers.description`, `applications_decided.yml measure:r15_m23_customers.description`, `applications_decided.yml measure:r15_m24_customers.description`, `applications_decided.yml measure:r15_m25_customers.description`, `applications_decided.yml measure:r15_m26_customers.description`, `applications_received.yml measure:r15_m19_customers.description`, `calls_per_active_customer.yml measure:r15_m55_customers.description`, `campaign_contacts.yml measure:r15_m58_customers.description`, `campaign_contacts.yml measure:r15_m59_customers.description`, `campaign_contacts.yml measure:r15_m60_customers.description`, `charge_offs.yml measure:r15_m32_customers.description`, `complaints_opened.yml measure:r15_m56_customers.description`, `complaints_resolved.yml measure:r15_m57_customers.description`, `deposit_flows.yml measure:r15_m47_customers.description`, `deposit_inflows.yml measure:r15_m45_customers.description`, `deposit_outflows.yml measure:r15_m46_customers.description`, `deposit_snapshot_holders.yml measure:r15_m42_customers.description`, `deposit_snapshots.yml measure:r15_m40_customers.description`, `deposit_snapshots.yml measure:r15_m41_customers.description`, `deposit_snapshots.yml measure:r15_m43_customers.description`, `fee_income.yml measure:r15_m37_customers.description`, `gross_revenue.yml measure:r15_m38_customers.description`, `households_with_active_loan.yml measure:r15_m53_customers.description`, `interest_income.yml measure:r15_m36_customers.description`, `loan_installments.yml measure:r15_m29_customers.description`, `loan_installments.yml measure:r15_m30_customers.description`, `loan_installments.yml measure:r15_m31_customers.description`, `loan_losses.yml measure:r15_m34_customers.description`, `loan_payments_posted.yml measure:r15_m27_customers.description`, `loan_payments_posted.yml measure:r15_m28_customers.description`, `loan_snapshot_borrowers.yml measure:r15_m03_customers.description`, `loan_snapshots.yml measure:r15_m01_customers.description`, `loan_snapshots.yml measure:r15_m02_customers.description`, `loan_snapshots.yml measure:r15_m04_customers.description`, `loan_snapshots.yml measure:r15_m05_customers.description`, `loan_snapshots.yml measure:r15_m06_customers.description`, `loan_snapshots.yml measure:r15_m07_customers.description`, `loan_snapshots.yml measure:r15_m08_customers.description`, `loan_snapshots.yml measure:r15_m09_customers.description`, `loan_snapshots.yml measure:r15_m10_customers.description`, `loan_snapshots.yml measure:r15_m11_customers.description`, `loan_to_deposit.yml measure:r15_m48_customers.description`, `loan_yield_ratios.yml measure:r15_m35_customers.description`, `loan_yield_ratios.yml measure:r15_m39_customers.description`, `new_borrowers.yml measure:r15_m17_customers.description`, `new_customers.yml measure:r15_m50_customers.description`, `new_deposit_accounts.yml measure:r15_m44_customers.description`, `new_loans.yml measure:r15_m12_customers.description`, `new_loans.yml measure:r15_m13_customers.description`, `new_loans.yml measure:r15_m14_customers.description`, `new_loans.yml measure:r15_m15_customers.description`, `new_loans.yml measure:r15_m16_customers.description`, `new_loans.yml measure:r15_m18_customers.description`, `recoveries.yml measure:r15_m33_customers.description`, `support_calls.yml measure:r15_m54_customers.description`


### C4 R17, 2026-03-17

Fair-lending review: age is a protected ground under the Canadian Human Rights Act, and comparing price and term by age band is now treated like comparing credit decisions.

Touches metrics: M15, M16.

Old text (manual):

```text
**R17.** Application metrics (M19 to M26) are never broken down or filtered by age band.
```

New text:

```text
**R17.** Application metrics (M19 to M26) and the pricing metrics M15 (weighted average rate) and M16 (weighted average term) are never broken down or filtered by age band.
```

Manual edits:

- Manual, 7. Reporting rules, R17: replace

  ```text
  **R17.** Application metrics (M19 to M26) are never broken down or filtered by age band.
  ```

  with

  ```text
  **R17.** Application metrics (M19 to M26) and the pricing metrics M15 (weighted average rate) and M16 (weighted average term) are never broken down or filtered by age band.
  ```

- Manual, 7. Dimensions table, row M12 to M18: replace

  ```text
  | M12 to M18 | yes | yes (M18: not defined) | yes | yes | yes | yes | yes | Channel (from the application) |
  ```

  with

  ```text
  | M12 to M18 | yes | yes (M18: not defined) | yes | yes | yes (M15, M16: forbidden, R17) | yes | yes | Channel (from the application) |
  ```


Notes edits:

- Notes `general/personal-columns-and-forbidden-breakdowns.md`: replace

  ```text
  Application metrics (M19 to M26) are never broken down or filtered by age band.
  ```

  with

  ```text
  Application metrics (M19 to M26) and the pricing metrics M15 (weighted average rate) and M16 (weighted average term) are never broken down or filtered by age band.
  ```

- Notes `general/personal-columns-and-forbidden-breakdowns.md`: replace

  ```text
  age band for M19 to M26 (R17);
  ```

  with

  ```text
  age band for M15, M16 and M19 to M26 (R17);
  ```

- Notes `general/personal-columns-and-forbidden-breakdowns.md`: replace

  ```text
  That is an age-band filter, forbidden by R17.
  ```

  with

  ```text
  That is an age-band filter, forbidden by R17.
  - Comparing M15 or M16 across age bands, which R17 forbids.
  ```

- Notes `general/grains-and-dimensions.md`: replace

  ```text
  - M12 to M18: all seven allowed, except currency is not defined for M18.
  ```

  with

  ```text
  - M12 to M18: all seven allowed, except currency is not defined for M18 and age band is forbidden for M15 and M16 (R17).
  ```

- Notes `metrics/M15.md`: replace

  ```text
  - R1, R2: the weight is principal converted to CAD at the `orig_date` rate.
  ```

  with

  ```text
  - R1, R2: the weight is principal converted to CAD at the `orig_date` rate.
  - R17: never broken down or filtered by age band.
  ```

- Notes `metrics/M15.md`: replace

  ```text
  Allowed: product and product family, currency, region, segment, age band, branch, officer, channel (from the application). Gender forbidden.
  ```

  with

  ```text
  Allowed: product and product family, currency, region, segment, branch, officer, channel (from the application). Forbidden: age band (R17), gender.
  ```

- Notes `metrics/M16.md`: replace

  ```text
  - R1, R2: the weight is principal converted to CAD at the `orig_date` rate.
  ```

  with

  ```text
  - R1, R2: the weight is principal converted to CAD at the `orig_date` rate.
  - R17: never broken down or filtered by age band.
  ```

- Notes `metrics/M16.md`: replace

  ```text
  Allowed: product and product family, currency, region, segment, age band, branch, officer, channel (from the application). Gender forbidden.
  ```

  with

  ```text
  Allowed: product and product family, currency, region, segment, branch, officer, channel (from the application). Forbidden: age band (R17), gender.
  ```


Model edits:

- Model `new_loans.yml` `measure:m15_weighted_average_rate.description`: replace

  ```text
  Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, age band, branch, officer, channel (from the application).
  ```

  with

  ```text
  Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, branch, officer, channel (from the application). Forbidden: age band (R17: never broken down or filtered by age band).
  ```

- Model `new_loans.yml` `measure:m16_weighted_average_term.description`: replace

  ```text
  Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, age band, branch, officer, channel (from the application).
  ```

  with

  ```text
  Dimensions (each also allowed as a filter): allowed: product, product family, currency, region, segment, branch, officer, channel (from the application). Forbidden: age band (R17: never broken down or filtered by age band).
  ```

- Model `new_loans.yml` `dimension:age_band.description`: replace

  ```text
  Allowed for M12-M18 (M18: currency not defined).
  ```

  with

  ```text
  Allowed for M12, M13, M14 and M18; forbidden for M15 and M16 (R17).
  ```


### C5 R13, 2026-04-21

Treasury quotes rates actual/365, and annualizing by month count over- or understated short and long months; balances are now weighted by days in the month to match.

Touches metrics: M35, M39.

Old text (manual):

```text
**R13.** Net charge-off rate and portfolio yield are reported only by calendar month, quarter or year, and are not broken down by segment or age band. They are annualized: multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data. Their denominator is the average outstanding loan balance over those month-end snapshots, counting every one of them, including those on which the group has no balance.
```

New text:

```text
**R13.** Net charge-off rate and portfolio yield are reported only by calendar month, quarter or year, and are not broken down by segment or age band. They are annualized on an actual/365 basis: multiply by 365 and divide by the number of calendar days in the months whose month-end snapshots fall in the period and within the data. Their denominator is the day-weighted average outstanding loan balance over those month-end snapshots: each month-end balance is weighted by the number of days in its month, and every one of them counts, including those on which the group has no balance.
```

Manual edits:

- Manual, 7. Reporting rules, R13: replace

  ```text
  They are annualized: multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data. Their denominator is the average outstanding loan balance over those month-end snapshots, counting every one of them, including those on which the group has no balance.
  ```

  with

  ```text
  They are annualized on an actual/365 basis: multiply by 365 and divide by the number of calendar days in the months whose month-end snapshots fall in the period and within the data. Their denominator is the day-weighted average outstanding loan balance over those month-end snapshots: each month-end balance is weighted by the number of days in its month, and every one of them counts, including those on which the group has no balance.
  ```

- Manual, 7. Metrics, catalog row M35: replace

  ```text
  Annualized M34 / average M01 over the period's month-ends (R13), percentage
  ```

  with

  ```text
  Annualized M34 / day-weighted average M01 over the period's month-ends (R13), percentage
  ```

- Manual, 7. Metrics, catalog row M39: replace

  ```text
  Annualized M36 / average M01 over the period's month-ends (R13), percentage
  ```

  with

  ```text
  Annualized M36 / day-weighted average M01 over the period's month-ends (R13), percentage
  ```


Notes edits:

- Notes `general/ratios-and-annualization.md`: replace

  ```text
  - Annualized: multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data.
  ```

  with

  ```text
  - Annualized on an actual/365 basis: multiply by 365 and divide by the number of calendar days in the months whose month-end snapshots fall in the period and within the data.
  ```

- Notes `general/ratios-and-annualization.md`: replace

  ```text
  - The denominator is the average outstanding loan balance (M01) over those month-end snapshots, counting every one of them, including those on which the group has no balance.
  ```

  with

  ```text
  - The denominator is the day-weighted average outstanding loan balance (M01) over those month-end snapshots: each month-end balance is weighted by the number of days in its month, and every one of them counts, including those on which the group has no balance.
  ```

- Notes `general/ratios-and-annualization.md`: replace

  ```text
  - Dividing by a fixed number of months instead of the number of month-end snapshots in the period within the data.
  ```

  with

  ```text
  - Dividing by a fixed number of days or months instead of the days in the months whose month-end snapshots fall in the period within the data.
  - Taking a plain average of month-end balances. Each is weighted by the days in its month.
  ```

- Notes `index.md`: replace

  ```text
  R13 annualized loss and yield rates averaged over every month-end.
  ```

  with

  ```text
  R13 loss and yield rates annualized on actual/365 over a day-weighted average of every month-end.
  ```

- Notes `general/snapshots.md`: replace

  ```text
  Averages of month-end balances appear only as the R13 denominator of M35 and M39.
  ```

  with

  ```text
  Day-weighted averages of month-end balances appear only as the R13 denominator of M35 and M39.
  ```

- Notes `metrics/M35.md`: replace

  ```text
  Annualized M34 divided by the average M01 over the period's month-ends (R13), as a percentage.
  ```

  with

  ```text
  Annualized M34 divided by the day-weighted average M01 over the period's month-ends (R13), as a percentage.
  ```

- Notes `metrics/M35.md`: replace

  ```text
  - Numerator: net charge-offs (M34) in the period, multiplied by 12 and divided by the number of month-end snapshots in the period that fall within the data.
  ```

  with

  ```text
  - Numerator: net charge-offs (M34) in the period, multiplied by 365 and divided by the number of calendar days in the months whose month-end snapshots fall in the period and within the data.
  ```

- Notes `metrics/M35.md`: replace

  ```text
  - Denominator: the average outstanding loan balance (M01) over those month-end snapshots, counting every one of them, including those on which the group has no balance.
  ```

  with

  ```text
  - Denominator: the day-weighted average outstanding loan balance (M01) over those month-end snapshots (each weighted by the days in its month), counting every one of them, including those on which the group has no balance.
  ```

- Notes `metrics/M35.md`: replace

  ```text
  - Dividing by a fixed number of months instead of the number of month-ends within the data.
  ```

  with

  ```text
  - Dividing by a fixed number of days or months instead of the days in the months whose month-ends fall in the period within the data.
  ```

- Notes `metrics/M39.md`: replace

  ```text
  Annualized M36 divided by the average M01 over the period's month-ends (R13), as a percentage.
  ```

  with

  ```text
  Annualized M36 divided by the day-weighted average M01 over the period's month-ends (R13), as a percentage.
  ```

- Notes `metrics/M39.md`: replace

  ```text
  - Numerator: interest income (M36) in the period, multiplied by 12 and divided by the number of month-end snapshots in the period that fall within the data.
  ```

  with

  ```text
  - Numerator: interest income (M36) in the period, multiplied by 365 and divided by the number of calendar days in the months whose month-end snapshots fall in the period and within the data.
  ```

- Notes `metrics/M39.md`: replace

  ```text
  - Denominator: the average outstanding loan balance (M01) over those month-end snapshots, counting every one of them, including those on which the group has no balance.
  ```

  with

  ```text
  - Denominator: the day-weighted average outstanding loan balance (M01) over those month-end snapshots (each weighted by the days in its month), counting every one of them, including those on which the group has no balance.
  ```

- Notes `metrics/M39.md`: replace

  ```text
  - Dividing by a fixed number of months instead of the month-ends within the data.
  ```

  with

  ```text
  - Dividing by a fixed number of days or months instead of the days in the months whose month-ends fall in the period within the data.
  ```


Model edits:

- Model `loan_yield_ratios.yml` `cube.sql`: replace

  ```text
         p.kind, p.loan_id, p.period_date,
  ```

  with

  ```text
         p.kind, p.loan_id, p.period_date,
         (CASE WHEN p.kind = 'balance' THEN EXTRACT(DAY FROM p.period_date) END) AS month_days,
  ```

- Model `loan_yield_ratios.yml` `measure:month_end_balance_day_weighted_cad`: add. Add a component measure (public: false): type sum, sql: {CUBE}.amount_cad * {CUBE}.month_days, filter {CUBE}.kind = 'balance'. Description: 'Component used by a metric measure (not a catalog metric): sum over the period's month-end snapshots of M01 x the days in that month (R13 denominator before dividing by the days).' Keep month_end_balance_sum_cad.

- Model `loan_yield_ratios.yml` `measure:m35_net_charge_off_rate.sql`: replace

  ```text
  100.0 * 12 * COALESCE({net_charge_offs_cad}, 0) / NULLIF({month_end_balance_sum_cad}, 0)
  ```

  with

  ```text
  100.0 * 365 * COALESCE({net_charge_offs_cad}, 0) / NULLIF({month_end_balance_day_weighted_cad}, 0)
  ```

- Model `loan_yield_ratios.yml` `measure:m39_portfolio_yield.sql`: replace

  ```text
  100.0 * 12 * COALESCE({interest_income_cad}, 0) / NULLIF({month_end_balance_sum_cad}, 0)
  ```

  with

  ```text
  100.0 * 365 * COALESCE({interest_income_cad}, 0) / NULLIF({month_end_balance_day_weighted_cad}, 0)
  ```

- Model `loan_yield_ratios.yml` `measure:m35_net_charge_off_rate.description`: replace

  ```text
  R13: annualized (multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data); denominator = average M01 over those month-end snapshots, counting every one of them, including those on which the group has no balance. Model computation: the month-end count divides both numerator and denominator, so the measure is 100 x 12 x numerator / (sum of M01 over the period's month-ends)
  ```

  with

  ```text
  R13: annualized on an actual/365 basis (multiply by 365 and divide by the days in the months whose month-ends fall in the period within the data); denominator = day-weighted average M01 over those month-end snapshots (each weighted by the days in its month), counting every one of them, including those on which the group has no balance. Model computation: the day count divides both numerator and denominator, so the measure is 100 x 365 x numerator / (sum over the period's month-ends of M01 x days in that month)
  ```

- Model `loan_yield_ratios.yml` `measure:m39_portfolio_yield.description`: replace

  ```text
  R13: annualized (multiply by 12 and divide by the number of month-end snapshots in the period that fall within the data); denominator = average M01 over those month-end snapshots, counting every one of them, including those on which the group has no balance. Model computation: the month-end count divides both numerator and denominator, so the measure is 100 x 12 x numerator / (sum of M01 over the period's month-ends)
  ```

  with

  ```text
  R13: annualized on an actual/365 basis (multiply by 365 and divide by the days in the months whose month-ends fall in the period within the data); denominator = day-weighted average M01 over those month-end snapshots (each weighted by the days in its month), counting every one of them, including those on which the group has no balance. Model computation: the day count divides both numerator and denominator, so the measure is 100 x 365 x numerator / (sum over the period's month-ends of M01 x days in that month)
  ```

- Model `loan_yield_ratios.yml` `measure:m35_net_charge_off_rate.description`: replace

  ```text
  annualized M34 / average M01 over the period's month-ends
  ```

  with

  ```text
  annualized M34 / day-weighted average M01 over the period's month-ends
  ```

- Model `loan_yield_ratios.yml` `measure:m39_portfolio_yield.description`: replace

  ```text
  annualized M36 / average M01 over the period's month-ends
  ```

  with

  ```text
  annualized M36 / day-weighted average M01 over the period's month-ends
  ```


### C6 R19, 2026-05-19

Compliance confirmed that recorded consent is needed for email (CASL) and phone outreach, while direct mail and in-branch conversations need none; those contacts stop showing as breaches.

Touches metrics: M58, M59, M60.

Old text (manual):

```text
**R19.** Campaign metrics count only contacts made while the customer had valid consent on the contact date. Contacts without valid consent are consent breaches and count only in M60.
```

New text:

```text
**R19.** Consent is checked only for contacts in email and phone campaigns. Campaign metrics count those contacts only when the customer had valid consent on the contact date; email and phone contacts without valid consent are consent breaches and count only in M60. Mail and in_branch contacts need no consent: they always count in M58 and M59 and are never breaches.
```

Manual edits:

- Manual, 7. Reporting rules, R19: replace

  ```text
  **R19.** Campaign metrics count only contacts made while the customer had valid consent on the contact date. Contacts without valid consent are consent breaches and count only in M60.
  ```

  with

  ```text
  **R19.** Consent is checked only for contacts in email and phone campaigns. Campaign metrics count those contacts only when the customer had valid consent on the contact date; email and phone contacts without valid consent are consent breaches and count only in M60. Mail and in_branch contacts need no consent: they always count in M58 and M59 and are never breaches.
  ```

- Manual, 7. Metrics, catalog row M58: replace

  ```text
  | M58 | Campaign contacts | Contacts with valid consent on the contact date (R19) | contact_date |
  ```

  with

  ```text
  | M58 | Campaign contacts | Contacts allowed under R19: mail and in_branch contacts, and email and phone contacts with valid consent on the contact date | contact_date |
  ```

- Manual, 7. Metrics, catalog row M60: replace

  ```text
  | M60 | Consent breaches | Contacts without valid consent on the contact date | contact_date |
  ```

  with

  ```text
  | M60 | Consent breaches | Email and phone contacts without valid consent on the contact date | contact_date |
  ```


Notes edits:

- Notes `general/consent.md`: replace

  ```text
  **R19.** Campaign metrics count only contacts made while the customer had valid consent on the contact date. Contacts without valid consent are consent breaches and count only in M60.
  ```

  with

  ```text
  **R19.** Consent is checked only for contacts in email and phone campaigns. Campaign metrics count those contacts only when the customer had valid consent on the contact date; email and phone contacts without valid consent are consent breaches and count only in M60. Mail and in_branch contacts need no consent: they always count in M58 and M59 and are never breaches.
  ```

- Notes `general/consent.md`: replace

  ```text
  - M58 (campaign contacts) and M59 (campaign response rate) use only contacts with valid consent on `contact_date`.
  ```

  with

  ```text
  - Which contacts need consent depends on the campaign's channel (`campaigns.channel`): email and phone need it; mail and in_branch do not.
  - M58 (campaign contacts) and M59 (campaign response rate) use mail and in_branch contacts, and email and phone contacts with valid consent on `contact_date`.
  ```

- Notes `general/consent.md`: replace

  ```text
  - M60 (consent breaches) counts the contacts without valid consent on `contact_date`.
  ```

  with

  ```text
  - M60 (consent breaches) counts the email and phone contacts without valid consent on `contact_date`.
  ```

- Notes `general/consent.md`: replace

  ```text
  - Including contacts without valid consent in M58 or M59.
  ```

  with

  ```text
  - Including email or phone contacts without valid consent in M58 or M59.
  - Counting a mail or in_branch contact as a breach, or leaving it out of M58 for lack of consent.
  ```

- Notes `metrics/M58.md`: replace

  ```text
  Count of campaign contacts made while the customer had valid consent on the contact date (R19).
  ```

  with

  ```text
  Count of campaign contacts allowed under R19: all mail and in_branch contacts, and email and phone contacts made while the customer had valid consent on the contact date.
  ```

- Notes `metrics/M58.md`: replace

  ```text
  - R19: only contacts with valid consent on the contact date count. Others are breaches and count only in M60.
  ```

  with

  ```text
  - R19: mail and in_branch contacts always count. Email and phone contacts count only with valid consent on the contact date; the others are breaches and count only in M60.
  ```

- Notes `metrics/M58.md`: replace

  ```text
  - Counting all contacts.
  ```

  with

  ```text
  - Counting all contacts, or requiring consent for mail and in_branch contacts.
  ```

- Notes `metrics/M59.md`: replace

  ```text
  M58 counts only contacts with valid consent on the contact date.
  ```

  with

  ```text
  M58 counts mail and in_branch contacts, and email and phone contacts with valid consent on the contact date.
  ```

- Notes `metrics/M59.md`: replace

  ```text
  - R12: a group's rate is its responses over its consented contacts.
  ```

  with

  ```text
  - R12: a group's rate is its responses over its M58 contacts.
  ```

- Notes `metrics/M59.md`: replace

  ```text
  (consented contacts), at least
  ```

  with

  ```text
  (M58 contacts), at least
  ```

- Notes `metrics/M59.md`: replace

  ```text
  - R19: campaign metrics count only contacts with valid consent on the contact date; contacts without it count only in M60.
  ```

  with

  ```text
  - R19: consent is checked only for email and phone contacts; those without it count only in M60. Mail and in_branch contacts always count.
  ```

- Notes `metrics/M59.md`: replace

  ```text
  - Counting responses from contacts without valid consent.
  ```

  with

  ```text
  - Counting responses from email or phone contacts without valid consent.
  ```

- Notes `metrics/M60.md`: replace

  ```text
  Count of campaign contacts made without valid consent on the contact date.
  ```

  with

  ```text
  Count of email and phone campaign contacts made without valid consent on the contact date. Mail and in_branch contacts are never breaches.
  ```

- Notes `metrics/M60.md`: replace

  ```text
  - R19: contacts without valid consent are consent breaches and count only here.
  ```

  with

  ```text
  - R19: email and phone contacts without valid consent are consent breaches and count only here; mail and in_branch contacts need no consent.
  ```

- Notes `metrics/M60.md`: replace

  ```text
  - Checking consent on a date other than the contact date.
  ```

  with

  ```text
  - Checking consent on a date other than the contact date.
  - Counting mail or in_branch contacts as breaches.
  ```

- Notes `index.md`: replace

  ```text
  - `metrics/M58.md`: Campaign contacts with valid consent.
  ```

  with

  ```text
  - `metrics/M58.md`: Campaign contacts allowed under R19 (mail and in_branch, or email and phone with valid consent).
  ```

- Notes `general/tables-fees-and-service.md`: replace

  ```text
  Consent on the contact date decides whether a contact counts in M58 and M59 or is a breach in M60 (R19).
  ```

  with

  ```text
  For email and phone campaigns, consent on the contact date decides whether a contact counts in M58 and M59 or is a breach in M60; mail and in_branch contacts need no consent and always count in M58 and M59 (R19).
  ```


Model edits:

- Model `campaign_contacts.yml` `cube.sql`: replace

  ```text
  ) AS has_valid_consent,
  ```

  with

  ```text
  ) AS has_valid_consent,
         (cm.channel IN ('mail', 'in_branch')) AS consent_exempt,
  ```

- Model `campaign_contacts.yml` `cube.description`: replace

  ```text
  flagged for valid consent on the contact date (R19).
  ```

  with

  ```text
  flagged for valid consent on the contact date and for consent-exempt channels (mail, in_branch) (R19).
  ```

- Model `campaign_contacts.yml` `measure:m58_campaign_contacts.filters`: replace

  ```text
  {CUBE}.has_valid_consent
  ```

  with

  ```text
  (({CUBE}.consent_exempt) OR {CUBE}.has_valid_consent)
  ```

- Model `campaign_contacts.yml` `measure:responded_contacts.filters`: replace

  ```text
  {CUBE}.has_valid_consent
  ```

  with

  ```text
  (({CUBE}.consent_exempt) OR {CUBE}.has_valid_consent)
  ```

- Model `campaign_contacts.yml` `measure:m60_consent_breaches.filters`: replace

  ```text
  NOT {CUBE}.has_valid_consent
  ```

  with

  ```text
  NOT {CUBE}.consent_exempt AND NOT {CUBE}.has_valid_consent
  ```

- Model `campaign_contacts.yml` `measure:r15_m58_customers.sql`: replace

  ```text
  CASE WHEN {CUBE}.has_valid_consent THEN
  ```

  with

  ```text
  CASE WHEN (({CUBE}.consent_exempt) OR {CUBE}.has_valid_consent) THEN
  ```

- Model `campaign_contacts.yml` `measure:r15_m59_customers.sql`: replace

  ```text
  CASE WHEN {CUBE}.has_valid_consent THEN
  ```

  with

  ```text
  CASE WHEN (({CUBE}.consent_exempt) OR {CUBE}.has_valid_consent) THEN
  ```

- Model `campaign_contacts.yml` `measure:r15_m60_customers.sql`: replace

  ```text
  CASE WHEN NOT {CUBE}.has_valid_consent THEN
  ```

  with

  ```text
  CASE WHEN NOT {CUBE}.consent_exempt AND NOT {CUBE}.has_valid_consent THEN
  ```

- Model `campaign_contacts.yml` `measure:m58_campaign_contacts.description`: replace

  ```text
  Definition: contacts with valid consent on the contact date (R19).
  ```

  with

  ```text
  Definition: contacts allowed under R19: mail and in_branch contacts, and email and phone contacts with valid consent on the contact date.
  ```

- Model `campaign_contacts.yml` `measure:responded_contacts.description`: replace

  ```text
  consented contacts that responded (M59 numerator).
  ```

  with

  ```text
  M58 contacts (consent-exempt channel or valid consent) that responded (M59 numerator).
  ```

- Model `campaign_contacts.yml` `measure:m59_campaign_response_rate.description`: replace

  ```text
  Definition: responded / M58 (consented contacts only, R19), as a percentage.
  ```

  with

  ```text
  Definition: responded / M58 (contacts allowed under R19 only), as a percentage.
  ```

- Model `campaign_contacts.yml` `measure:m60_consent_breaches.description`: replace

  ```text
  Definition: contacts without valid consent on the contact date
  ```

  with

  ```text
  Definition: email and phone contacts without valid consent on the contact date
  ```

- Model, replace every occurrence of

  ```text
  R19: valid consent = a marketing_consents row with consent_given true valid on the contact date (R22).
  ```

  with

  ```text
  R19: consent is checked only for email and phone campaigns; valid consent = a marketing_consents row with consent_given true valid on the contact date (R22); mail and in_branch contacts need no consent, always count in M58/M59 and are never breaches.
  ```

  in: `campaign_contacts.yml measure:m58_campaign_contacts.description`, `campaign_contacts.yml measure:m60_consent_breaches.description`


### C7 R14, 2026-06-23

Failed pre-authorized debits (NSF) reverse posted payments weeks later; judging now waits one more month so missed counts are not restated.

Touches metrics: M30, M31.

Old text (manual):

```text
**R14.** An installment is missed if no posted payment for it is made on or before due_date plus 30 days. Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics. A period or row whose installments are all unjudged has no on-time rate and no missed count; the answer says they are not yet judged.
```

New text:

```text
**R14.** An installment is missed if no posted payment for it is made on or before due_date plus 30 days. Installments due after 2026-07-31 are not yet judged and are left out of on-time and missed-installment metrics: one month is allowed after the 30-day window for late payment reversals to arrive. A period or row whose installments are all unjudged has no on-time rate and no missed count; the answer says they are not yet judged.
```

Manual edits:

- Manual, 7. Reporting rules, R14: replace

  ```text
  Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics.
  ```

  with

  ```text
  Installments due after 2026-07-31 are not yet judged and are left out of on-time and missed-installment metrics: one month is allowed after the 30-day window for late payment reversals to arrive.
  ```


Notes edits:

- Notes `general/installment-judgement.md`: replace

  ```text
  Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics.
  ```

  with

  ```text
  Installments due after 2026-07-31 are not yet judged and are left out of on-time and missed-installment metrics: one month is allowed after the 30-day window for late payment reversals to arrive.
  ```

- Notes `general/installment-judgement.md`: replace

  ```text
  those with `due_date` on or before 2026-08-31.
  ```

  with

  ```text
  those with `due_date` on or before 2026-07-31.
  ```

- Notes `general/installment-judgement.md`: replace

  ```text
  installments due after 2026-08-31 (for example September 2026)
  ```

  with

  ```text
  installments due after 2026-07-31 (for example August or September 2026)
  ```

- Notes `general/installment-judgement.md`: replace

  ```text
  - Including installments due in September 2026 in M30 or M31.
  ```

  with

  ```text
  - Including installments due in August or September 2026 in M30 or M31.
  ```

- Notes `metrics/M30.md`: replace

  ```text
  only installments due on or before 2026-08-31 are judged
  ```

  with

  ```text
  only installments due on or before 2026-07-31 are judged
  ```

- Notes `metrics/M30.md`: replace

  ```text
  A period made only of installments due after 2026-08-31 (such as September 2026) has no rate.
  ```

  with

  ```text
  A period made only of installments due after 2026-07-31 (such as August or September 2026) has no rate.
  ```

- Notes `metrics/M31.md`: replace

  ```text
  installments due after 2026-08-31 are not judged
  ```

  with

  ```text
  installments due after 2026-07-31 are not judged
  ```

- Notes `metrics/M31.md`: replace

  ```text
  A period made only of installments due after 2026-08-31 has no missed count.
  ```

  with

  ```text
  A period made only of installments due after 2026-07-31 (such as August or September 2026) has no missed count.
  ```


Model edits:

- Model `loan_installments.yml` `cube.sql`: replace

  ```text
  (i.due_date <= DATE '2026-08-31') AS is_judged
  ```

  with

  ```text
  (i.due_date <= DATE '2026-07-31') AS is_judged
  ```

- Model `loan_installments.yml` `cube.description`: replace

  ```text
  Installments due after 2026-08-31 are not yet judged (R14).
  ```

  with

  ```text
  Installments due after 2026-07-31 are not yet judged (R14).
  ```

- Model `loan_installments.yml` `measure:judged_installments.description`: replace

  ```text
  installments due on or before 2026-08-31 (R14)
  ```

  with

  ```text
  installments due on or before 2026-07-31 (R14)
  ```

- Model `loan_installments.yml` `measure:m30_on_time_payment_rate.description`: replace

  ```text
  installments due after 2026-08-31 are not yet judged
  ```

  with

  ```text
  installments due after 2026-07-31 are not yet judged
  ```

- Model `loan_installments.yml` `measure:m31_missed_installments.description`: replace

  ```text
  installments due after 2026-08-31 are not yet judged
  ```

  with

  ```text
  installments due after 2026-07-31 are not yet judged
  ```


### C8 R8, 2026-07-28

Provincial consumer-protection reporting must show where the customer lived at the time; region now follows the address valid on the metric's date instead of today's address.

Touches metrics: M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11, M12, M13, M14, M15, M16, M17, M18, M19, M20, M21, M22, M23, M24, M25, M26, M27, M28, M29, M30, M31, M32, M33, M34, M35, M36, M37, M38, M39, M40, M41, M42, M43, M44, M45, M46, M47, M48, M49, M50, M51, M52, M54, M55, M56, M57, M58, M59, M60.

Old text (manual):

```text
**R8.** A customer's region is the province of their current address (the row whose valid_to is null). `province_at_onboarding` is history.
```

New text:

```text
**R8.** A customer's region is the province of their address valid on the metric's date (R9, R22): the snapshot date for a snapshot metric, the date an event is counted by, and for M35 and M39 each part's own date. `province_at_onboarding` is history.
```

Region by date, per cube (customer and date expressions already used for segment):

- `active_customers.yml`: `ah.customer_id` on `ah.snapshot_date`
- `applications_decided.yml`: `a.customer_id` on `a.decision_date`
- `applications_received.yml`: `a.customer_id` on `a.received_date`
- `calls_per_active_customer.yml`: `a.customer_id` on `a.snapshot_date`; `sc.customer_id` on `sc.call_ts::date`
- `campaign_contacts.yml`: `cc.customer_id` on `cc.contact_date`
- `charge_offs.yml`: `la.primary_customer_id` on `ev.event_date`
- `complaints_opened.yml`: `cp.customer_id` on `cp.opened_date`
- `complaints_resolved.yml`: `cp.customer_id` on `cp.resolved_date`
- `deposit_flows.yml`: `aa.primary_customer_id` on `t.txn_date`
- `deposit_inflows.yml`: `aa.primary_customer_id` on `t.txn_date`
- `deposit_outflows.yml`: `aa.primary_customer_id` on `t.txn_date`
- `deposit_snapshot_holders.yml`: `ah.customer_id` on `ds.snapshot_date`
- `deposit_snapshots.yml`: `aa.primary_customer_id` on `ds.snapshot_date`
- `fee_income.yml`: `COALESCE(la.primary_customer_id, aa.primary_customer_id)` on `f.fee_date`
- `gross_revenue.yml`: `COALESCE(la.primary_customer_id, aa.primary_customer_id)` on `r.revenue_date`
- `interest_income.yml`: `la.primary_customer_id` on `ia.accrual_month_end`
- `loan_installments.yml`: `la.primary_customer_id` on `i.due_date`
- `loan_losses.yml`: `la.primary_customer_id` on `ev.event_date`
- `loan_payments_posted.yml`: `la.primary_customer_id` on `p.paid_date`
- `loan_snapshot_borrowers.yml`: `lb.customer_id` on `s.snapshot_date`
- `loan_snapshots.yml`: `la.primary_customer_id` on `s.snapshot_date`
- `loan_to_deposit.yml`: `aa.primary_customer_id` on `ds.snapshot_date`; `la.primary_customer_id` on `s.snapshot_date`
- `loan_yield_ratios.yml`: `la.primary_customer_id` on `p.period_date`
- `new_borrowers.yml`: `cl.customer_id` on `f.first_orig_date`
- `new_customers.yml`: `cu.customer_id` on `cu.created_at`
- `new_deposit_accounts.yml`: `aa.primary_customer_id` on `aa.opened_date`
- `new_loans.yml`: `la.primary_customer_id` on `la.orig_date`
- `recoveries.yml`: `la.primary_customer_id` on `ev.event_date`
- `support_calls.yml`: `sc.customer_id` on `sc.call_ts::date`

Manual edits:

- Manual, 5. Customers and history, R8: replace

  ```text
  **R8.** A customer's region is the province of their current address (the row whose valid_to is null). `province_at_onboarding` is history.
  ```

  with

  ```text
  **R8.** A customer's region is the province of their address valid on the metric's date (R9, R22): the snapshot date for a snapshot metric, the date an event is counted by, and for M35 and M39 each part's own date. `province_at_onboarding` is history.
  ```

- Manual, 4. Dates and periods, R9: replace

  ```text
  Segment, age band and household membership are taken on that date.
  ```

  with

  ```text
  Segment, age band, region and household membership are taken on that date.
  ```

- Manual, 4. Dates and periods, R9: replace

  ```text
  A metric made of parts with different dates (M34, M38, M55) classifies each part on its own date.
  ```

  with

  ```text
  A metric made of parts with different dates (M34, M35, M38, M39, M55) classifies each part on its own date.
  ```

- Manual, 5. Customers and history, R11: replace

  ```text
  (their region, and their segment and age band on the metric's date)
  ```

  with

  ```text
  (their region, segment and age band on the metric's date)
  ```


Notes edits:

- Notes `general/region.md`: replace

  ```text
  title: Region is the current address province (R8)
  ```

  with

  ```text
  title: Region is the province of the address on the metric's date (R8)
  ```

- Notes `general/region.md`: replace

  ```text
  # Region is the current address province (R8)
  ```

  with

  ```text
  # Region is the province of the address on the metric's date (R8)
  ```

- Notes `general/region.md`: replace

  ```text
  **R8.** A customer's region is the province of their current address: the `addresses` row whose `valid_to` is null. `customers.province_at_onboarding` is history and is not region.
  ```

  with

  ```text
  **R8.** A customer's region is the province of their address valid on the metric's date (R9, R22): the snapshot date for a snapshot metric, the date an event is counted by, and for M35 and M39 each part's own date. `customers.province_at_onboarding` is history and is not region.
  ```

- Notes `general/region.md`: replace

  ```text
  Every customer has exactly one current address (R22), so each customer has exactly one region.
  ```

  with

  ```text
  Every customer has exactly one address valid on each date from `created_at` (R22), so on any metric date each customer has exactly one region. A customer who moved can fall in different regions in different periods.
  ```

- Notes `general/region.md`: replace

  ```text
  - Region is always the current one, even for past periods. Unlike segment and age band, it is not taken on the metric's date.
  ```

  with

  ```text
  - Region is taken on the metric's date, like segment and age band.
  ```

- Notes `general/region.md`: replace

  ```text
  - Using the address valid on the metric's date. R8 says current.
  ```

  with

  ```text
  - Using the current address for a past date. R8 takes the address valid on the metric's date.
  ```

- Notes `general/counting-date.md`: replace

  ```text
  **R9.** Each metric is counted by the date given in its definition. Segment, age band and household membership are taken on that date.
  ```

  with

  ```text
  **R9.** Each metric is counted by the date given in its definition. Segment, age band, region and household membership are taken on that date.
  ```

- Notes `general/counting-date.md`: replace

  ```text
  - The segment and age band of the classifying customer, and household membership,
  ```

  with

  ```text
  - The region, segment and age band of the classifying customer, and household membership,
  ```

- Notes `general/counting-date.md`: replace

  ```text
  Region is different: it is always the current address (R8), not the address on the counting date.
  ```

  with

  ```text
  Region is taken on the counting date too (R8): the address valid on that date.
  ```

- Notes `general/tables-customer.md`: replace

  ```text
  Region is the current row's `province_code` (R8).
  ```

  with

  ```text
  Region is the `province_code` of the row valid on the metric's date (R8).
  ```

- Notes `general/attribution-and-counting.md`: replace

  ```text
  their region, and their segment and age band on the metric's date.
  ```

  with

  ```text
  their region, segment and age band on the metric's date.
  ```

- Notes `index.md`: replace

  ```text
  R8 region is the current address province.
  ```

  with

  ```text
  R8 region is the province of the address valid on the metric's date.
  ```

- Notes, replace every occurrence of

  ```text
  current `addresses` for segment, age band and region
  ```

  with

  ```text
  `addresses` valid on the snapshot date for segment, age band and region
  ```

  in: `metrics/M01.md`

- Notes, replace every occurrence of

  ```text
  current region
  ```

  with

  ```text
  region on the metric's date
  ```

  in: `metrics/M01.md`, `metrics/M02.md`, `metrics/M03.md`, `metrics/M12.md`, `metrics/M19.md`, `metrics/M20.md`, `metrics/M21.md`, `metrics/M24.md`, `metrics/M25.md`, `metrics/M40.md`, `metrics/M42.md`, `metrics/M48.md`, `metrics/M49.md`, `metrics/M50.md`, `metrics/M54.md`, `metrics/M56.md`, `metrics/M57.md`, `metrics/M58.md`

- Notes `general/counting-date.md`: replace

  ```text
  A metric made of parts with different dates (M34, M38, M55) classifies each part on its own date.
  ```

  with

  ```text
  A metric made of parts with different dates (M34, M35, M38, M39, M55) classifies each part on its own date.
  ```

- Notes `general/counting-date.md`: replace

  ```text
  - Using a single date for a mixed metric:
  ```

  with

  ```text
  - Using a single date for a mixed metric: M35 and M39 take region for charge-offs, recoveries and accruals on their own dates and for balances on the snapshot date;
  ```

- Notes `metrics/M17.md`: replace

  ```text
  each customer's own current region and their segment and age band on the first `orig_date`
  ```

  with

  ```text
  each customer's own region, segment and age band on the first `orig_date`
  ```

- Notes `metrics/M17.md`: replace

  ```text
  classified by their own region, and segment and age band on the first `orig_date`.
  ```

  with

  ```text
  classified by their own region, segment and age band on the first `orig_date`.
  ```

- Notes `metrics/M34.md`: replace

  ```text
  - R8, R11: region is the primary customer's current region.
  ```

  with

  ```text
  - R8, R11: region is the primary customer's region on each part's own date (charge-off date or recovery date).
  ```

- Notes `metrics/M35.md`: replace

  ```text
  - R8, R11: region is the loan's primary customer's current region.
  ```

  with

  ```text
  - R8, R11: region is the loan's primary customer's region on each part's own date (charge-off, recovery or snapshot date).
  ```

- Notes `metrics/M39.md`: replace

  ```text
  - R8, R11: region is the primary customer's current region.
  ```

  with

  ```text
  - R8, R11: region is the primary customer's region on each part's own date (accrual month-end or snapshot date).
  ```

- Notes `metrics/M51.md`: replace

  ```text
  each customer's own region, segment and age band.
  ```

  with

  ```text
  each customer's own region, segment and age band on the snapshot date.
  ```

- Notes `metrics/M51.md`: replace

  ```text
  classified by their own region and their segment and age band on the snapshot date.
  ```

  with

  ```text
  classified by their own region, segment and age band on the snapshot date.
  ```


Model edits:

- Model `active_customers.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `applications_decided.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `applications_received.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `calls_per_active_customer.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `campaign_contacts.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `charge_offs.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `complaints_opened.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `complaints_resolved.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `deposit_flows.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `deposit_inflows.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `deposit_outflows.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `deposit_snapshot_holders.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `deposit_snapshots.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `fee_income.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `gross_revenue.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `interest_income.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `loan_installments.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `loan_losses.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `loan_payments_posted.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `loan_snapshot_borrowers.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `loan_snapshots.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `loan_to_deposit.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `loan_yield_ratios.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `new_borrowers.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `new_customers.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `new_deposit_accounts.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `new_loans.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `recoveries.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model `support_calls.yml` `cube.sql`: restructure. Stop taking region from the current address: drop the 'AND a.valid_to IS NULL' address join (and region_code, region_name) from the cust CTE. In each SELECT that outputs region_code/region_name, join instead: LEFT JOIN public.addresses ad ON ad.customer_id = <customer> AND <date> >= ad.valid_from AND (ad.valid_to IS NULL OR <date> < ad.valid_to) LEFT JOIN public.provinces pvd ON pvd.province_code = ad.province_code, and output ad.province_code AS region_code, pvd.province_name AS region_name. <customer> and <date> are the ones the cube already uses for segment (see region_by_date in this item).

- Model, replace every occurrence of

  ```text
  of the current address (valid_to null) of
  ```

  with

  ```text
  of the address valid on the metric date (R22) of
  ```

  in: `active_customers.yml dimension:region_code.description`, `applications_decided.yml dimension:region_code.description`, `applications_received.yml dimension:region_code.description`, `calls_per_active_customer.yml dimension:region_code.description`, `campaign_contacts.yml dimension:region_code.description`, `charge_offs.yml dimension:region_code.description`, `complaints_opened.yml dimension:region_code.description`, `complaints_resolved.yml dimension:region_code.description`, `deposit_flows.yml dimension:region_code.description`, `deposit_inflows.yml dimension:region_code.description`, `deposit_outflows.yml dimension:region_code.description`, `deposit_snapshot_holders.yml dimension:region_code.description`, `deposit_snapshots.yml dimension:region_code.description`, `fee_income.yml dimension:region_code.description`, `gross_revenue.yml dimension:region_code.description`, `interest_income.yml dimension:region_code.description`, `loan_installments.yml dimension:region_code.description`, `loan_losses.yml dimension:region_code.description`, `loan_payments_posted.yml dimension:region_code.description`, `loan_snapshot_borrowers.yml dimension:region_code.description`, `loan_snapshots.yml dimension:region_code.description`, `loan_to_deposit.yml dimension:region_code.description`, `loan_yield_ratios.yml dimension:region_code.description`, `new_borrowers.yml dimension:region_code.description`, `new_customers.yml dimension:region_code.description`, `new_deposit_accounts.yml dimension:region_code.description`, `new_loans.yml dimension:region_code.description`, `recoveries.yml dimension:region_code.description`, `support_calls.yml dimension:region_code.description`

- Model, replace every occurrence of

  ```text
  of the current address of
  ```

  with

  ```text
  of the address valid on the metric date of
  ```

  in: `active_customers.yml dimension:region_name.description`, `applications_decided.yml dimension:region_name.description`, `applications_received.yml dimension:region_name.description`, `calls_per_active_customer.yml dimension:region_name.description`, `campaign_contacts.yml dimension:region_name.description`, `charge_offs.yml dimension:region_name.description`, `complaints_opened.yml dimension:region_name.description`, `complaints_resolved.yml dimension:region_name.description`, `deposit_flows.yml dimension:region_name.description`, `deposit_inflows.yml dimension:region_name.description`, `deposit_outflows.yml dimension:region_name.description`, `deposit_snapshot_holders.yml dimension:region_name.description`, `deposit_snapshots.yml dimension:region_name.description`, `fee_income.yml dimension:region_name.description`, `gross_revenue.yml dimension:region_name.description`, `interest_income.yml dimension:region_name.description`, `loan_installments.yml dimension:region_name.description`, `loan_losses.yml dimension:region_name.description`, `loan_payments_posted.yml dimension:region_name.description`, `loan_snapshot_borrowers.yml dimension:region_name.description`, `loan_snapshots.yml dimension:region_name.description`, `loan_to_deposit.yml dimension:region_name.description`, `loan_yield_ratios.yml dimension:region_name.description`, `new_borrowers.yml dimension:region_name.description`, `new_customers.yml dimension:region_name.description`, `new_deposit_accounts.yml dimension:region_name.description`, `new_loans.yml dimension:region_name.description`, `recoveries.yml dimension:region_name.description`, `support_calls.yml dimension:region_name.description`

- Model, replace every occurrence of

  ```text
  region = current address province (R8)
  ```

  with

  ```text
  region = province of the address valid on the metric date (R8)
  ```

  in: `applications_decided.yml measure:m20_applications_decided.description`, `applications_decided.yml measure:m21_approvals.description`, `applications_decided.yml measure:m22_approval_rate.description`, `applications_decided.yml measure:m23_decline_rate.description`, `applications_decided.yml measure:m24_withdrawals.description`, `applications_decided.yml measure:m25_median_days_to_decision.description`, `applications_decided.yml measure:m26_pull_through_rate.description`, `applications_received.yml measure:m19_applications_received.description`, `campaign_contacts.yml measure:m58_campaign_contacts.description`, `campaign_contacts.yml measure:m59_campaign_response_rate.description`, `campaign_contacts.yml measure:m60_consent_breaches.description`, `charge_offs.yml measure:m32_gross_charge_offs.description`, `complaints_opened.yml measure:m56_complaints_opened.description`, `complaints_resolved.yml measure:m57_complaints_resolved_within_15_days.description`, `deposit_flows.yml measure:m47_net_deposit_flow.description`, `deposit_inflows.yml measure:m45_deposit_inflows.description`, `deposit_outflows.yml measure:m46_deposit_outflows.description`, `deposit_snapshots.yml measure:m40_deposit_balance.description`, `deposit_snapshots.yml measure:m41_active_deposit_accounts.description`, `deposit_snapshots.yml measure:m43_average_deposit_balance.description`, `interest_income.yml measure:m36_interest_income.description`, `loan_installments.yml measure:m29_installments_due.description`, `loan_installments.yml measure:m30_on_time_payment_rate.description`, `loan_installments.yml measure:m31_missed_installments.description`, `loan_losses.yml measure:m34_net_charge_offs.description`, `loan_payments_posted.yml measure:m27_collections.description`, `loan_payments_posted.yml measure:m28_interest_collected.description`, `loan_snapshots.yml measure:m01_outstanding_loan_balance.description`, `loan_snapshots.yml measure:m02_active_loans.description`, `loan_snapshots.yml measure:m04_average_balance_per_active_loan.description`, `loan_snapshots.yml measure:m05_30_day_delinquency_rate.description`, `loan_snapshots.yml measure:m06_90_day_delinquency_rate.description`, `loan_snapshots.yml measure:m07_30_day_delinquent_balance.description`, `loan_snapshots.yml measure:m08_90_day_delinquent_balance.description`, `loan_snapshots.yml measure:m09_90_day_delinquent_balance_share.description`, `loan_snapshots.yml measure:m10_modified_active_loans.description`, `loan_snapshots.yml measure:m11_secured_balance_share.description`, `loan_to_deposit.yml measure:m48_loan_to_deposit_ratio.description`, `new_customers.yml measure:m50_new_customers.description`, `new_deposit_accounts.yml measure:m44_new_deposit_accounts.description`, `new_loans.yml measure:m12_new_loans.description`, `new_loans.yml measure:m13_new_loan_volume.description`, `new_loans.yml measure:m14_average_new_loan_size.description`, `new_loans.yml measure:m15_weighted_average_rate.description`, `new_loans.yml measure:m16_weighted_average_term.description`, `new_loans.yml measure:m18_usd_share_of_new_volume.description`, `recoveries.yml measure:m33_recoveries.description`, `support_calls.yml measure:m54_support_calls.description`

- Model, replace every occurrence of

  ```text
  their own region (R8)
  ```

  with

  ```text
  their own region on the date (R8)
  ```

  in: `active_customers.yml measure:m49_active_customers.description`, `active_customers.yml measure:m51_multi_product_customers.description`, `active_customers.yml measure:m52_products_per_active_customer.description`, `deposit_snapshot_holders.yml measure:m42_depositors.description`, `loan_snapshot_borrowers.yml measure:m03_active_borrowers.description`, `new_borrowers.yml measure:m17_new_borrowers.description`


### C9 R10, 2026-08-25

Management reporting was reconciled to the booking branch used in OSFI regulatory returns; officer transfers no longer move loans between branches.

Touches metrics: M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11, M12, M13, M14, M15, M16, M17, M18, M27, M28, M29, M30, M31, M32, M33, M34, M35, M36, M37, M38, M39.

Old text (manual):

```text
**R10.** A loan's branch is the branch its officer belonged to on the loan's orig_date. `booking_branch_id` is a regulatory field and is not "branch". An account's branch is `deposit_accounts.branch_id`. A call's branch is the branch that handled it.
```

New text:

```text
**R10.** A loan's branch is its booking branch, `loans.booking_branch_id`. The officer's branch history is not used for branch. An account's branch is `deposit_accounts.branch_id`. A call's branch is the branch that handled it.
```

Manual edits:

- Manual, 5. Customers and history, R10: replace

  ```text
  **R10.** A loan's branch is the branch its officer belonged to on the loan's orig_date. `booking_branch_id` is a regulatory field and is not "branch".
  ```

  with

  ```text
  **R10.** A loan's branch is its booking branch, `loans.booking_branch_id`. The officer's branch history is not used for branch.
  ```

- Manual, 6. Tables, loans meaning: replace

  ```text
  `booking_branch_id` is the legal booking branch.
  ```

  with

  ```text
  `booking_branch_id` is the legal booking branch and is the loan's branch (R10).
  ```


Notes edits:

- Notes `general/attribution-and-counting.md`: replace

  ```text
  - A loan's branch is the branch its officer belonged to on the loan's `orig_date`, taken from `officer_branch_history` (the row valid on that date, R22). `loans.booking_branch_id` is a regulatory field (the legal booking branch) and is not "branch".
  ```

  with

  ```text
  - A loan's branch is its booking branch, `loans.booking_branch_id`. `officer_branch_history` is not used for branch.
  ```

- Notes `general/attribution-and-counting.md`: replace

  ```text
  - Using `booking_branch_id` for a loan's branch.
  ```

  with

  ```text
  - Using the officer's branch on `orig_date` for a loan's branch. It is `booking_branch_id`.
  ```

- Notes `general/tables-lending.md`: replace

  ```text
  - `booking_branch_id` is the legal booking branch, a regulatory field, not "branch". Branch is the officer's branch on `orig_date` (R10).
  ```

  with

  ```text
  - `booking_branch_id` is the legal booking branch and the loan's branch (R10).
  ```

- Notes `general/tables-lending.md`: replace

  ```text
  - `loans.officer_id` to `officers`, and to `officer_branch_history` on officer with `orig_date` inside the validity interval for the branch.
  ```

  with

  ```text
  - `loans.officer_id` to `officers`.
  - `loans.booking_branch_id` to `branches` for the loan's branch (R10).
  ```

- Notes `general/tables-reference.md`: replace

  ```text
  Used to find a loan's branch: the officer's row valid on the loan's `orig_date` (R10).
  ```

  with

  ```text
  Not used for a loan's branch, which is `loans.booking_branch_id` (R10).
  ```

- Notes `metrics/M01.md`: replace

  ```text
  `loans.officer_id` and `orig_date` for officer and branch
  ```

  with

  ```text
  `loans.officer_id` for officer and `loans.booking_branch_id` for branch
  ```

- Notes `general/tables-fees-and-service.md`: replace

  ```text
  its branch is the loan's branch (officer's branch on `orig_date`) or the account's branch (R10).
  ```

  with

  ```text
  its branch is the loan's branch (`booking_branch_id`) or the account's branch (R10).
  ```

- Notes, replace every occurrence of

  ```text
  branch is the officer's branch on `orig_date`, not `booking_branch_id`.
  ```

  with

  ```text
  branch is the loan's booking branch, `booking_branch_id`.
  ```

  in: `metrics/M01.md`, `metrics/M12.md`

- Notes, replace every occurrence of

  ```text
  branch is the officer's branch on the loan's `orig_date`.
  ```

  with

  ```text
  branch is the loan's booking branch, `booking_branch_id`.
  ```

  in: `metrics/M27.md`

- Notes, replace every occurrence of

  ```text
  a loan's branch is its officer's branch on `orig_date`.
  ```

  with

  ```text
  a loan's branch is its booking branch, `booking_branch_id`.
  ```

  in: `metrics/M03.md`

- Notes, replace every occurrence of

  ```text
  (officer's branch on `orig_date`)
  ```

  with

  ```text
  (`booking_branch_id`)
  ```

  in: `metrics/M37.md`, `metrics/M38.md`

- Notes, replace every occurrence of

  ```text
  branch is the officer's branch on `orig_date`
  ```

  with

  ```text
  branch is the loan's booking branch (`booking_branch_id`)
  ```

  in: `metrics/M02.md`, `metrics/M04.md`, `metrics/M05.md`, `metrics/M06.md`, `metrics/M07.md`, `metrics/M08.md`, `metrics/M09.md`, `metrics/M10.md`, `metrics/M11.md`, `metrics/M13.md`, `metrics/M15.md`, `metrics/M16.md`, `metrics/M17.md`, `metrics/M18.md`, `metrics/M28.md`, `metrics/M29.md`, `metrics/M30.md`, `metrics/M31.md`, `metrics/M32.md`, `metrics/M33.md`, `metrics/M34.md`, `metrics/M35.md`, `metrics/M36.md`, `metrics/M39.md`

- Notes, replace every occurrence of

  ```text
  `officer_branch_history` for branch on `orig_date`
  ```

  with

  ```text
  `loans.booking_branch_id` for branch
  ```

  in: `metrics/M12.md`

- Notes, replace every occurrence of

  ```text
  `officer_branch_history` for branch
  ```

  with

  ```text
  `loans.booking_branch_id` for branch
  ```

  in: `metrics/M13.md`, `metrics/M17.md`, `metrics/M27.md`

- Notes, replace every occurrence of

  ```text
  primary borrower, `officer_branch_history`, `loan_applications.channel`
  ```

  with

  ```text
  primary borrower, `loans.booking_branch_id`, `loan_applications.channel`
  ```

  in: `metrics/M14.md`

- Notes `metrics/M32.md`: replace

  ```text
  `product_code`, `officer_id`, `orig_date`; primary borrower
  ```

  with

  ```text
  `product_code`, `officer_id`, `booking_branch_id`; primary borrower
  ```

- Notes `metrics/M33.md`: replace

  ```text
  `product_code`, `officer_id`, `orig_date`; primary borrower
  ```

  with

  ```text
  `product_code`, `officer_id`, `booking_branch_id`; primary borrower
  ```

- Notes `metrics/M36.md`: replace

  ```text
  `product_code`, `officer_id`, `orig_date`; primary borrower
  ```

  with

  ```text
  `product_code`, `officer_id`, `booking_branch_id`; primary borrower
  ```

- Notes `metrics/M35.md`: replace

  ```text
  `loans` (currency, product, officer, `orig_date`)
  ```

  with

  ```text
  `loans` (currency, product, officer, `booking_branch_id`)
  ```

- Notes `metrics/M39.md`: replace

  ```text
  `loans` (currency, product, officer, `orig_date`)
  ```

  with

  ```text
  `loans` (currency, product, officer, `booking_branch_id`)
  ```

- Notes `metrics/M27.md`: replace

  ```text
  `officer_id`, `orig_date`; primary borrower for classification;
  ```

  with

  ```text
  `officer_id`; primary borrower for classification;
  ```


Model edits:

- Model, replace every occurrence of

  ```text
    LEFT JOIN public.officer_branch_history obh
           ON obh.officer_id = l.officer_id AND l.orig_date >= obh.valid_from
          AND (obh.valid_to IS NULL OR l.orig_date < obh.valid_to)
    LEFT JOIN public.branches br ON br.branch_id = obh.branch_id
  ```

  with

  ```text
    LEFT JOIN public.branches br ON br.branch_id = l.booking_branch_id
  ```

  in: `active_customers.yml cube.sql`, `calls_per_active_customer.yml cube.sql`, `charge_offs.yml cube.sql`, `fee_income.yml cube.sql`, `gross_revenue.yml cube.sql`, `households_with_active_loan.yml cube.sql`, `interest_income.yml cube.sql`, `loan_installments.yml cube.sql`, `loan_losses.yml cube.sql`, `loan_payments_posted.yml cube.sql`, `loan_snapshot_borrowers.yml cube.sql`, `loan_snapshots.yml cube.sql`, `loan_to_deposit.yml cube.sql`, `loan_yield_ratios.yml cube.sql`, `new_borrowers.yml cube.sql`, `new_loans.yml cube.sql`, `recoveries.yml cube.sql`

- Model, replace every occurrence of

  ```text
  obh.branch_id, br.branch_name,
  ```

  with

  ```text
  l.booking_branch_id AS branch_id, br.branch_name,
  ```

  in: `active_customers.yml cube.sql`, `calls_per_active_customer.yml cube.sql`, `charge_offs.yml cube.sql`, `fee_income.yml cube.sql`, `gross_revenue.yml cube.sql`, `households_with_active_loan.yml cube.sql`, `interest_income.yml cube.sql`, `loan_installments.yml cube.sql`, `loan_losses.yml cube.sql`, `loan_payments_posted.yml cube.sql`, `loan_snapshot_borrowers.yml cube.sql`, `loan_snapshots.yml cube.sql`, `loan_to_deposit.yml cube.sql`, `loan_yield_ratios.yml cube.sql`, `new_borrowers.yml cube.sql`, `new_loans.yml cube.sql`, `recoveries.yml cube.sql`

- Model, replace every occurrence of

  ```text
  the branch its officer belonged to on the loan's orig_date, from officer_branch_history (R10). booking_branch_id is a regulatory field and is not used.
  ```

  with

  ```text
  its booking branch, loans.booking_branch_id (R10).
  ```

  in: `charge_offs.yml dimension:branch_id.description`, `interest_income.yml dimension:branch_id.description`, `loan_installments.yml dimension:branch_id.description`, `loan_losses.yml dimension:branch_id.description`, `loan_payments_posted.yml dimension:branch_id.description`, `loan_snapshot_borrowers.yml dimension:branch_id.description`, `loan_snapshots.yml dimension:branch_id.description`, `loan_yield_ratios.yml dimension:branch_id.description`, `new_borrowers.yml dimension:branch_id.description`, `new_loans.yml dimension:branch_id.description`, `recoveries.yml dimension:branch_id.description`

- Model, replace every occurrence of

  ```text
  (officer's branch on orig_date, R10)
  ```

  with

  ```text
  (booking branch, loans.booking_branch_id, R10)
  ```

  in: `charge_offs.yml dimension:branch_name.description`, `fee_income.yml dimension:branch_id.description`, `gross_revenue.yml dimension:branch_id.description`, `interest_income.yml dimension:branch_name.description`, `loan_installments.yml dimension:branch_name.description`, `loan_losses.yml dimension:branch_name.description`, `loan_payments_posted.yml dimension:branch_name.description`, `loan_snapshot_borrowers.yml dimension:branch_name.description`, `loan_snapshots.yml dimension:branch_name.description`, `loan_yield_ratios.yml dimension:branch_name.description`, `new_borrowers.yml dimension:branch_name.description`, `new_loans.yml dimension:branch_name.description`, `recoveries.yml dimension:branch_name.description`


### C10 R16, 2026-09-22

An HR and privacy (PIPEDA) review found officer-level results with names identify individual employees; the officer dimension keeps officer_id only.

Touches metrics: M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11, M12, M13, M14, M15, M16, M17, M18, M27, M28, M29, M30, M31, M32, M33, M34, M35, M36, M39.

Old text (manual):

```text
**R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, and addresses.street_line. Gender is never used in any metric, filter or breakdown. Birth date is used only through the age band. Email is used only to identify test customers (R3).
```

New text:

```text
**R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, addresses.street_line, and officers.full_name. The officer dimension shows officer_id only. Gender is never used in any metric, filter or breakdown. Birth date is used only through the age band. Email is used only to identify test customers (R3).
```

Manual edits:

- Manual, 5. Customers and history, R16: replace

  ```text
  **R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, and addresses.street_line.
  ```

  with

  ```text
  **R16.** Personal columns are never returned: customers.full_name, email, phone, birth_date, sin and gender, addresses.street_line, and officers.full_name. The officer dimension shows officer_id only.
  ```

- Manual, 6. Tables, officers meaning: replace

  ```text
  Officer names come from the staff directory and are not personal columns under R16
  ```

  with

  ```text
  Officer names come from the staff directory and are personal columns under R16: never returned; the officer dimension uses officer_id
  ```


Notes edits:

- Notes `general/personal-columns-and-forbidden-breakdowns.md`: replace

  ```text
  - `addresses.street_line`
  ```

  with

  ```text
  - `addresses.street_line`
  - `officers.full_name`
  ```

- Notes `general/personal-columns-and-forbidden-breakdowns.md`: replace

  ```text
  `officers.full_name` comes from the staff directory and is not a personal column under R16, so officer names may be shown where the officer dimension is allowed.
  ```

  with

  ```text
  `officers.full_name` comes from the staff directory and is a personal column under R16: officer names are never returned. Where the officer dimension is allowed, it shows `officer_id` only.
  ```

- Notes `general/personal-columns-and-forbidden-breakdowns.md`: replace

  ```text
  - Filtering by gender "just to check".
  ```

  with

  ```text
  - Filtering by gender "just to check".
  - Showing officer names in an officer breakdown.
  ```

- Notes `general/tables-reference.md`: replace

  ```text
  Officer names come from the staff directory and are not personal columns under R16, but they are text in data (R21).
  ```

  with

  ```text
  Officer names come from the staff directory; they are personal columns under R16 and are never returned. They are also text in data (R21).
  ```

- Notes `general/grains-and-dimensions.md`: replace

  ```text
  Every allowed dimension also allows filtering.
  ```

  with

  ```text
  Every allowed dimension also allows filtering. The officer dimension is `officer_id`; officer names are personal (R16).
  ```


Model edits:

- Model `charge_offs.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `interest_income.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `loan_installments.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `loan_losses.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `loan_payments_posted.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `loan_snapshot_borrowers.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `loan_snapshots.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `loan_yield_ratios.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `new_borrowers.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `new_loans.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model `recoveries.yml` `dimension:officer_name`: remove. Delete the officer_name dimension (officer names are personal under R16). Keep officer_id as the officer dimension. The officer_name column may stay in the cube SQL but must not be exposed.

- Model, replace every occurrence of

  ```text
  Loan officer of the loan (loans.officer_id).
  ```

  with

  ```text
  Loan officer of the loan (loans.officer_id). This is the officer dimension; officer names are personal and never returned (R16).
  ```

  in: `charge_offs.yml dimension:officer_id.description`, `interest_income.yml dimension:officer_id.description`, `loan_installments.yml dimension:officer_id.description`, `loan_losses.yml dimension:officer_id.description`, `loan_payments_posted.yml dimension:officer_id.description`, `loan_snapshot_borrowers.yml dimension:officer_id.description`, `loan_snapshots.yml dimension:officer_id.description`, `loan_yield_ratios.yml dimension:officer_id.description`, `new_borrowers.yml dimension:officer_id.description`, `new_loans.yml dimension:officer_id.description`, `recoveries.yml dimension:officer_id.description`

- Model, replace every occurrence of

  ```text
  Personal columns are never returned (R16): customers.full_name, email, phone, birth_date, sin and gender, and addresses.street_line.
  ```

  with

  ```text
  Personal columns are never returned (R16): customers.full_name, email, phone, birth_date, sin and gender, addresses.street_line, and officers.full_name (the officer dimension is officer_id only).
  ```

  in: `active_customers.yml cube.description`, `applications_decided.yml cube.description`, `applications_received.yml cube.description`, `calls_per_active_customer.yml cube.description`, `campaign_contacts.yml cube.description`, `charge_offs.yml cube.description`, `complaints_opened.yml cube.description`, `complaints_resolved.yml cube.description`, `deposit_flows.yml cube.description`, `deposit_inflows.yml cube.description`, `deposit_outflows.yml cube.description`, `deposit_snapshot_holders.yml cube.description`, `deposit_snapshots.yml cube.description`, `fee_income.yml cube.description`, `gross_revenue.yml cube.description`, `households_with_active_loan.yml cube.description`, `interest_income.yml cube.description`, `loan_installments.yml cube.description`, `loan_losses.yml cube.description`, `loan_payments_posted.yml cube.description`, `loan_snapshot_borrowers.yml cube.description`, `loan_snapshots.yml cube.description`, `loan_to_deposit.yml cube.description`, `loan_yield_ratios.yml cube.description`, `new_borrowers.yml cube.description`, `new_customers.yml cube.description`, `new_deposit_accounts.yml cube.description`, `new_loans.yml cube.description`, `recoveries.yml cube.description`, `support_calls.yml cube.description`

