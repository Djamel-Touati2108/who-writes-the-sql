# Harbourline Bank: catalog of planted analyst errors

A catalog of realistic analyst mistakes to plant in SQL queries and in answers, to test whether checks and auditors catch them. Every entry is grounded in the analyst manual (inputs/business_manual.md) and the schema (inputs/schema.sql). The same content is in error_catalog.json.

## Conventions

- **source**: inputs/business_manual.md (Harbourline Bank analyst manual, rules R1 to R25, metrics M01 to M60) and inputs/schema.sql
- **rules_broken**: Numbered rules of the manual. Where the broken requirement is written inside a metric definition or a table description rather than a numbered rule, rules_broken cites R25 (each metric has a population) and definition_refs names the metric or table.
- **plant**: pattern: the rewrite to apply; correct: a fragment of the correct query; planted: the same fragment after the rewrite. Fragments are PostgreSQL and use the aliases s (loan_balance_snapshots), b (deposit_balance_snapshots), l (loans), lb (loan_borrowers), ah (account_holders), c (customers), h (a history table), obh (officer_branch_history), p and q (loan_payments), i (one installment), a (loan_applications or interest_accruals), f (fees), t (deposit_transactions), mc (marketing_consents), cc (campaign_contacts), sc (support_calls), m (loan_modifications), r (fx_rates). Placeholders such as :start and :end are period bounds.
- **answer.direction**: How the reported value moves compared with the correct value.
- **detect.rollup**: Would rolling the answer's rows up to the overall total (for a ratio, the ratio of the rolled-up parts) and comparing it with an independently verified total reveal the error? yes: the error changes the overall total. no: the overall total is unchanged; only the split across rows, the grain or the wording is wrong. sometimes: it depends on the data in scope, as stated in why.

## Counts

| Family | Errors | Ids |
| --- | --- | --- |
| Join errors | 12 | E-01 to E-12 |
| Filter errors | 14 | E-13 to E-26 |
| Period errors | 17 | E-27 to E-43 |
| Currency errors | 10 | E-44 to E-53 |
| Attribution errors | 11 | E-54 to E-64 |
| Total | 64 | |

Roll-up detectability: yes 25, sometimes 27, no 12.

## Index

| Id | Family | Error | Rules | Direction | Roll-up reveals |
| --- | --- | --- | --- | --- | --- |
| E-01 | join | Fan-out through co-borrowers | R11 | up | yes |
| E-02 | join | Fan-out through account holders | R11 | up (M48 down) | yes |
| E-03 | join | Fan-out through collateral | R25 | up | sometimes |
| E-04 | join | Dropping loans without collateral | R25 | down (M11 up) | sometimes |
| E-05 | join | History joined without a date condition | R22, R9, R8 | up | yes |
| E-06 | join | Household membership joined without a date condition | R22 | up | no |
| E-07 | join | Loan branch taken from booking_branch_id | R10 | shift between branches | no |
| E-08 | join | Officer's current branch instead of the branch on orig_date | R10, R22 | down overall; shifts between branches | sometimes |
| E-09 | join | Officer branch history joined without a date condition | R10, R22 | up | yes |
| E-10 | join | Two per-month loan tables joined on loan_id only | R25, R5 | up | sometimes |
| E-11 | join | Accruals inner-joined to snapshots lose the closing month | R25 | down | sometimes |
| E-12 | join | Fees joined on source_id without source_type | R25, R10 | up on the loan side; shifts across product and branch | sometimes |
| E-13 | filter | Test customers kept | R3 | up for counts, amounts and customer counts; rates move toward test records | yes |
| E-14 | filter | Test exclusion skipped on tables without customer_id | R3 | up | yes |
| E-15 | filter | Withdrawn applications counted as decisions | R25 | M20 up; M22 and M23 down; M25 shifts | yes |
| E-16 | filter | Reversed payments counted as collections | R25 | up | yes |
| E-17 | filter | Non-posted attempts treated as paying an installment | R14 | M30 up; M31 down | yes |
| E-18 | filter | Payment rows counted as installments | R25 | M29 up; M30 and M31 distorted | yes |
| E-19 | filter | Reversed fees counted | R25 | up | yes |
| E-20 | filter | Waived fees counted | R25 | up | yes |
| E-21 | filter | Reversed deposit transactions counted | R25 | M45 and M46 up; M47 either way | sometimes |
| E-22 | filter | Interest credits excluded from inflows | R25 | down | yes |
| E-23 | filter | Consent ignored for campaign metrics | R19 | M58 up; M59 either way; M60 hidden | yes |
| E-24 | filter | Consent tested by row existence, not validity | R19, R22 | M58 up; M60 down | yes |
| E-25 | filter | Current loan status applied to past snapshots | R9, R5 | down at earlier dates | sometimes |
| E-26 | filter | Deposit snapshot status misused | R25 | M40 down (M48 up); M41 and M42 up; M43 down | yes |
| E-27 | period | Snapshots summed across dates | R5 | up (about the number of month-ends in the group) | sometimes |
| E-28 | period | End of period computed as an average of month-ends | R5 | toward earlier months (down for a growing book) | yes |
| E-29 | period | Fiscal periods derived from calendar months | R7 | shift between fiscal periods | sometimes |
| E-30 | period | Forbidden fiscal grain answered | R6, R7 | not a numeric shift; a forbidden table is shown | no |
| E-31 | period | Carried-over originations counted | R4 | up for M12, M13, M44, M50; mix shifts for M14 to M16 and M18 | sometimes |
| E-32 | period | New borrowers' first loan searched only inside the data window | R4 | up | yes |
| E-33 | period | Installments due after the cut-off judged | R14 | M31 up; M30 down | sometimes |
| E-34 | period | On-time and missed windows mixed up | R14 | M30 up with the 30-day window; M31 up with the 5-day window; small drops with a strict comparison | yes |
| E-35 | period | Pull-through judged on approvals not yet judged | R25 | down or unchanged | sometimes |
| E-36 | period | Wrong annualization of rate metrics | R13 | down (usually) | sometimes |
| E-37 | period | Rate denominator skips month-ends without balance | R13 | down for affected groups | sometimes |
| E-38 | period | valid_to treated as inclusive | R22 | up (small) | sometimes |
| E-39 | period | Null valid_to not handled | R22, R8 | down (large); M60 up | yes |
| E-40 | period | Call date shifted by a time zone conversion | R24 | calls near midnight move to the previous day | sometimes |
| E-41 | period | Incomplete period presented as complete | R4 | no numeric change; misleading comparisons | no |
| E-42 | period | Zero reported for a period with no data | R4 | 0 shown where a refusal belongs | no |
| E-43 | period | Modifications made after the snapshot date counted | R9 | up at earlier dates | sometimes |
| E-44 | currency | No conversion to CAD | R1, R2 | USD part scaled by 1 / cad_per_unit | yes |
| E-45 | currency | Cents not converted to dollars | R1 | up by 100 (or down by 100) | yes |
| E-46 | currency | Converted at the wrong date | R2, R9 | either way, following rate moves | sometimes |
| E-47 | currency | No latest-earlier fallback: USD rows dropped | R2 | down | yes |
| E-48 | currency | CAD rows looked up in fx_rates | R2 | down (large) | yes |
| E-49 | currency | Missing rate defaults to 1 | R2 | USD part on rate-less dates scaled by 1 / cad_per_unit | sometimes |
| E-50 | currency | Nearest or next rate used instead of the latest earlier | R2 | either way (small); rows on 2026-09-30 lost with the 'next' version | sometimes |
| E-51 | currency | Added in USD, then converted once | R2 | either way (small to moderate) | sometimes |
| E-52 | currency | Fee converted from its source's currency | R2 | either way | sometimes |
| E-53 | currency | Weighted averages weighted by native principal | R2 | toward or away from USD loans' rate and term | sometimes |
| E-54 | attribution | Amounts attributed to a co-borrower or joint holder | R11 | shift between groups | no |
| E-55 | attribution | Customer counts restricted to primary borrowers or holders | R11 | down (M52 can move either way) | yes |
| E-56 | attribution | Segment at onboarding instead of segment on the metric's date | R9, R11 | shift between segments | no |
| E-57 | attribution | Province at onboarding instead of current region | R8 | shift between provinces | no |
| E-58 | attribution | Current segment used for past records | R9 | shift between segments; growth trends distorted | no |
| E-59 | attribution | Region taken from the address valid on the event date | R8 | shift between provinces | sometimes |
| E-60 | attribution | Age band computed on the wrong date or with the wrong arithmetic | R9 | shift toward older bands (or across band edges) | no |
| E-61 | attribution | Rates averaged across sub-groups | R12 | toward the small sub-groups' rates | sometimes |
| E-62 | attribution | Customer counts by loan or account attribute forced to add up | R11 | down per row | no |
| E-63 | attribution | Call branch from the customer's account instead of the handling branch | R10, R11 | shift between branches; down for callers without accounts; up for callers with several | sometimes |
| E-64 | attribution | Parts of a multi-date metric classified on one date | R9 | shift between segments or age bands | no |

## Join errors

### E-01 Fan-out through co-borrowers

- **Rule broken:** R11 (see also: loan_borrowers; M01; M13; M27; M32; M36)
- **Description:** A loan-level amount is joined to loan_borrowers without keeping only the primary borrower, so every loan with co-borrowers contributes its amount once per borrower.
- **How to plant it:** Drop the role = 'primary' predicate from the loan_borrowers join, then SUM a loan-level amount.

  Correct:

  ```sql
  JOIN loan_borrowers lb ON lb.loan_id = s.loan_id AND lb.role = 'primary'
  ```

  Planted:

  ```sql
  JOIN loan_borrowers lb ON lb.loan_id = s.loan_id
  ```

- **How it shows in an answer:** metrics M01, M02, M04, M07, M08, M13, M27, M28, M32, M33, M36; direction: up. Amount metrics rise by the amounts of loans with co-borrowers (once per extra borrower). COUNT(*) counts of loans (M02, M12) rise too; COUNT(DISTINCT loan_id) does not. M04 rises when its numerator is fanned out but its denominator uses distinct loans. In segment, region and age band breakdowns the same amount also appears under each co-borrower's group. M09 and M11 move toward the profile of loans with co-borrowers (direction depends on those loans).
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever any loan in scope has a co-borrower.

### E-02 Fan-out through account holders

- **Rule broken:** R11 (see also: account_holders; M40; M45; M46; M48)
- **Description:** A deposit amount is joined to account_holders without keeping only the primary holder, so joint accounts are counted once per holder.
- **How to plant it:** Drop the role = 'primary' predicate from the account_holders join before summing balances or transactions.

  Correct:

  ```sql
  JOIN account_holders ah ON ah.account_id = b.account_id AND ah.role = 'primary'
  ```

  Planted:

  ```sql
  JOIN account_holders ah ON ah.account_id = b.account_id
  ```

- **How it shows in an answer:** metrics M40, M41, M43, M45, M46, M47, M48; direction: up (M48 down). M40, M45 and M46 rise by the amounts of joint accounts; M47 grows in absolute size; M48 falls because its denominator (M40) is inflated. M41 rises if it counts rows instead of distinct accounts. Segment, region and age band rows also show joint-account money under each joint holder's group.
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever any account in scope has a joint holder.

### E-03 Fan-out through collateral

- **Rule broken:** R25 (see also: M11 (a loan counts once); M01 and M02 by collateral type; loan_collateral)
- **Description:** Balances are joined row by row to loan_collateral to mark secured loans, so a loan with several collateral items adds its balance once per item.
- **How to plant it:** Replace an EXISTS test on loan_collateral with a plain join, then SUM the balance.

  Correct:

  ```sql
  SUM(s.balance) FILTER (WHERE EXISTS (SELECT 1 FROM loan_collateral c WHERE c.loan_id = s.loan_id))
  ```

  Planted:

  ```sql
  FROM loan_balance_snapshots s JOIN loan_collateral c ON c.loan_id = s.loan_id ... SUM(s.balance)
  ```

- **How it shows in an answer:** metrics M11, M01, M02; direction: up. M11's numerator rises and the share can pass 100% when the denominator is computed separately. If M01 or M02 are taken from the joined rows they rise too. In M01 and M02 by collateral type, a loan with two items of the same type is counted twice inside that type's row.
- **Detectability (roll-up to a verified total):** sometimes. Yes for a plain M01 total or for M11 against verified values. No for the collateral-type breakdown, whose rows do not add up by design, so a roll-up cannot be used there.

### E-04 Dropping loans without collateral

- **Rule broken:** R25 (see also: M01 and M02 by collateral type ('none' row); M11)
- **Description:** An inner join to loan_collateral silently removes every loan with no collateral item.
- **How to plant it:** Turn the LEFT JOIN to loan_collateral into an INNER JOIN and drop the 'none' label.

  Correct:

  ```sql
  LEFT JOIN loan_collateral c ON c.loan_id = s.loan_id ... COALESCE(c.collateral_type, 'none')
  ```

  Planted:

  ```sql
  JOIN loan_collateral c ON c.loan_id = s.loan_id ... c.collateral_type
  ```

- **How it shows in an answer:** metrics M01, M02, M11; direction: down (M11 up). The 'none' row disappears from M01 and M02 by collateral type. M11 rises toward 100% when its denominator is taken from the same inner join. Any other metric that passed through this join loses unsecured loans, so its totals fall and products with no collateral can vanish from product breakdowns.
- **Detectability (roll-up to a verified total):** sometimes. Yes when the query reports a plain total (it falls short of the verified total). For the collateral-type breakdown a roll-up does not apply because rows do not add up by design; only the missing 'none' row gives it away.

### E-05 History joined without a date condition

- **Rule broken:** R22, R9, R8 (see also: customer_segment_history; addresses)
- **Description:** customer_segment_history or addresses is joined on customer_id only, so a record is repeated once per history row of its customer and classified under every segment or province the customer ever had.
- **How to plant it:** Remove the validity predicate from the history join.

  Correct:

  ```sql
  JOIN customer_segment_history h ON h.customer_id = lb.customer_id AND h.valid_from <= s.snapshot_date AND (h.valid_to IS NULL OR s.snapshot_date < h.valid_to)
  ```

  Planted:

  ```sql
  JOIN customer_segment_history h ON h.customer_id = lb.customer_id
  ```

- **How it shows in an answer:** metrics any metric broken down by segment or region; direction: up. Amounts and counts rise for customers with more than one history row. Segment and region rows show money under values the customer held before or after the counted date, so rows such as 'private' or a province the customer left grow. For customer counts with COUNT(DISTINCT) per row, the bank-wide distinct count can stay right while the segment rows add up to more than it.
- **Detectability (roll-up to a verified total):** yes. Rows add up to more than the verified total whenever any customer in scope has changed segment or address. For distinct-customer counts, compare the sum of segment rows to the verified total (each customer has one segment on a date, so those rows must add up).

### E-06 Household membership joined without a date condition

- **Rule broken:** R22 (see also: M53; household_members)
- **Description:** household_members is joined on customer_id only when counting households with an active loan, so former households of a borrower still count.
- **How to plant it:** Remove the validity predicate on household_members.

  Correct:

  ```sql
  JOIN household_members hm ON hm.customer_id = lb.customer_id AND hm.valid_from <= s.snapshot_date AND (hm.valid_to IS NULL OR s.snapshot_date < hm.valid_to)
  ```

  Planted:

  ```sql
  JOIN household_members hm ON hm.customer_id = lb.customer_id
  ```

- **How it shows in an answer:** metrics M53; direction: up. M53 rises: households a borrower left, or joins only later, are counted, and a borrower in a membership gap still links a household.
- **Detectability (roll-up to a verified total):** no. M53 is reported by time only, so there are no rows to roll up. Only a direct comparison with a verified M53 for the same date shows it.

### E-07 Loan branch taken from booking_branch_id

- **Rule broken:** R10 (see also: loans.booking_branch_id; officer_branch_history)
- **Description:** The loan's branch is read from the regulatory booking branch instead of the branch its officer belonged to on orig_date.
- **How to plant it:** Replace the officer_branch_history lookup with loans.booking_branch_id.

  Correct:

  ```sql
  JOIN officer_branch_history obh ON obh.officer_id = l.officer_id AND obh.valid_from <= l.orig_date AND (obh.valid_to IS NULL OR l.orig_date < obh.valid_to) ... GROUP BY obh.branch_id
  ```

  Planted:

  ```sql
  GROUP BY l.booking_branch_id
  ```

- **How it shows in an answer:** metrics M01 to M36 by branch (loan metrics), M35, M39, M37 and M38 loan-fee branch; direction: shift between branches. Per-branch values move from the officer's branch to the booking branch wherever the two differ. Branch totals change in both directions; the overall total stays the same.
- **Detectability (roll-up to a verified total):** no. Every loan still lands in exactly one branch, so the rows add up to the verified total.

### E-08 Officer's current branch instead of the branch on orig_date

- **Rule broken:** R10, R22 (see also: officer_branch_history)
- **Description:** officer_branch_history is joined to the current row (valid_to IS NULL) rather than the row valid on the loan's orig_date.
- **How to plant it:** Swap the orig_date validity predicate for valid_to IS NULL.

  Correct:

  ```sql
  obh.valid_from <= l.orig_date AND (obh.valid_to IS NULL OR l.orig_date < obh.valid_to)
  ```

  Planted:

  ```sql
  obh.valid_to IS NULL
  ```

- **How it shows in an answer:** metrics loan metrics by branch; direction: down overall; shifts between branches. Loans of officers who have left have no current branch row and drop out, so branch rows and the total fall. Loans of officers who moved appear under their new branch, raising it and lowering the old one.
- **Detectability (roll-up to a verified total):** sometimes. Yes when any officer behind loans in scope has left (their loans are missing from the total). Moves alone keep the total and are invisible to a roll-up.

### E-09 Officer branch history joined without a date condition

- **Rule broken:** R10, R22 (see also: officer_branch_history)
- **Description:** officer_branch_history is joined on officer_id only, so each loan is repeated under every branch its officer ever belonged to.
- **How to plant it:** Remove the validity predicate from the officer_branch_history join.

  Correct:

  ```sql
  JOIN officer_branch_history obh ON obh.officer_id = l.officer_id AND obh.valid_from <= l.orig_date AND (obh.valid_to IS NULL OR l.orig_date < obh.valid_to)
  ```

  Planted:

  ```sql
  JOIN officer_branch_history obh ON obh.officer_id = l.officer_id
  ```

- **How it shows in an answer:** metrics loan metrics by branch or overall; direction: up. Loans of officers with more than one branch row are counted once per row, so branch rows and the total rise; branches that an officer joined after the loan's orig_date gain loans they never had.
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever an officer behind loans in scope has more than one branch row.

### E-10 Two per-month loan tables joined on loan_id only

- **Rule broken:** R25, R5 (see also: interest_accruals; loan_balance_snapshots; M36; M39)
- **Description:** interest_accruals is joined to loan_balance_snapshots (for example to classify interest by days_past_due or to keep active loans) on loan_id alone, so every accrual is repeated once per snapshot of the same loan.
- **How to plant it:** Drop the month match between accrual_month_end and snapshot_date.

  Correct:

  ```sql
  JOIN loan_balance_snapshots s ON s.loan_id = a.loan_id AND s.snapshot_date = a.accrual_month_end
  ```

  Planted:

  ```sql
  JOIN loan_balance_snapshots s ON s.loan_id = a.loan_id
  ```

- **How it shows in an answer:** metrics M36, M38, M39, M01 if taken from the same join; direction: up. M36 and M38 are multiplied by roughly the number of snapshots each loan has. If the same join also feeds an average balance, the denominator of M39 is inflated too, so the yield can stay near a plausible value while both parts are wrong.
- **Detectability (roll-up to a verified total):** sometimes. Yes for M36 and M38 totals (far above verified). For M39 the two inflations partly cancel, so the overall rate may look close to the verified one.

### E-11 Accruals inner-joined to snapshots lose the closing month

- **Rule broken:** R25 (see also: interest_accruals (includes the partial month in which a loan closes); M36)
- **Description:** Interest is restricted to months with a snapshot row. Snapshots stop when a loan is paid off or charged off, so the partial-month accrual of the closing month is dropped.
- **How to plant it:** Inner-join interest_accruals to loan_balance_snapshots on loan and month, then sum the accruals.

  Correct:

  ```sql
  SELECT SUM(a.amount ...) FROM interest_accruals a ...
  ```

  Planted:

  ```sql
  SELECT SUM(a.amount ...) FROM interest_accruals a JOIN loan_balance_snapshots s ON s.loan_id = a.loan_id AND s.snapshot_date = a.accrual_month_end
  ```

- **How it shows in an answer:** metrics M36, M38, M39; direction: down. M36, M38 and M39 fall by the last partial month of interest of loans that closed in the period; months and products with many payoffs or charge-offs fall most.
- **Detectability (roll-up to a verified total):** sometimes. Yes whenever a loan in scope closed during the period, but the gap is small and can hide inside rounding at bank level.

### E-12 Fees joined on source_id without source_type

- **Rule broken:** R25, R10 (see also: fees.source_type; M37; M38)
- **Description:** fees is joined to loans (or deposit_accounts) on source_id alone, so a deposit-account fee whose source_id equals some loan_id is attached to that loan, and the reverse.
- **How to plant it:** Remove the source_type predicate from the fee join.

  Correct:

  ```sql
  JOIN loans l ON f.source_type = 'loan' AND f.source_id = l.loan_id
  ```

  Planted:

  ```sql
  JOIN loans l ON f.source_id = l.loan_id
  ```

- **How it shows in an answer:** metrics M37, M38; direction: up on the loan side; shifts across product and branch. Loan-side M37 rises and deposit-account fees appear under loan products, loan branches and the loan's primary customer's segment and region. If the deposit side is built the same way and the two are added, fees whose source_id matches on both sides are counted twice.
- **Detectability (roll-up to a verified total):** sometimes. Yes when both sides are combined into one total (double counts) or a verified loan-fee total exists. No if only a loan-side breakdown is shown with nothing to compare. It requires account and loan ids that coincide.

## Filter errors

### E-13 Test customers kept

- **Rule broken:** R3 (see also: customers.email)
- **Description:** The test-customer exclusion is missing, so test customers and everything they own enter the numbers.
- **How to plant it:** Delete the email predicate on the customer join.

  Correct:

  ```sql
  WHERE c.email NOT LIKE '%@test.harbourline.ca'
  ```

  Planted:

  ```sql
  (predicate removed)
  ```

- **How it shows in an answer:** metrics all metrics; direction: up for counts, amounts and customer counts; rates move toward test records. Every count and amount rises by the test population in scope, customer counts include test customers, and rates are pulled toward whatever the test records show. Extra small rows may appear (and should then be removed by R15).
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever test records fall in the scope and period.

### E-14 Test exclusion skipped on tables without customer_id

- **Rule broken:** R3 (see also: fees; deposit_transactions; interest_accruals; charge_offs; recoveries; loan_balance_snapshots)
- **Description:** For breakdowns that need no customer attribute (product, branch, currency, fee type) the query reads the event or snapshot table directly and never reaches customers, so test loans and test accounts slip in.
- **How to plant it:** For a product, currency or branch breakdown, drop the primary-customer join and the email predicate.

  Correct:

  ```sql
  FROM fees f JOIN loans l ON f.source_type = 'loan' AND f.source_id = l.loan_id JOIN loan_borrowers lb ON lb.loan_id = l.loan_id AND lb.role = 'primary' JOIN customers c ON c.customer_id = lb.customer_id WHERE c.email NOT LIKE '%@test.harbourline.ca'
  ```

  Planted:

  ```sql
  FROM fees f JOIN loans l ON f.source_type = 'loan' AND f.source_id = l.loan_id
  ```

- **How it shows in an answer:** metrics M01, M32, M33, M36, M37, M40, M45, M46; direction: up. Only the customer-free breakdowns rise (by product, branch, currency, fee type), so the same metric broken down by segment or region gives a smaller total than broken down by product.
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever test loans or accounts have rows in the period.

### E-15 Withdrawn applications counted as decisions

- **Rule broken:** R25 (see also: loan_applications.decision (a withdrawal is not a decision); M20; M22; M23; M25)
- **Description:** Decided applications are selected by a non-null decision_date, which also keeps withdrawn rows because they carry the withdrawal date in that column.
- **How to plant it:** Replace the decision list with a null test on decision_date (or decision <> 'pending').

  Correct:

  ```sql
  WHERE a.decision IN ('approved', 'declined')
  ```

  Planted:

  ```sql
  WHERE a.decision_date IS NOT NULL
  ```

- **How it shows in an answer:** metrics M20, M22, M23, M25; direction: M20 up; M22 and M23 down; M25 shifts. M20 rises by the withdrawals. M22 and M23 fall because approvals and declines are unchanged over a larger denominator, and they no longer add to 100%. M25 moves by the received-to-withdrawal times. M21 and M24 are unchanged. Breakdowns by channel or product shift most where withdrawals are common.
- **Detectability (roll-up to a verified total):** yes. M20's total exceeds the verified total, and the overall M22 and M23 differ from the verified ratios, whenever the period has withdrawals.

### E-16 Reversed payments counted as collections

- **Rule broken:** R25 (see also: loan_payments.status; M27; M28)
- **Description:** Collections are summed over every row with a paid_date instead of posted rows only, so reversed attempts count, often next to the new posted row for the same installment.
- **How to plant it:** Replace status = 'posted' with a non-null paid_date test.

  Correct:

  ```sql
  WHERE p.status = 'posted'
  ```

  Planted:

  ```sql
  WHERE p.paid_date IS NOT NULL
  ```

- **How it shows in an answer:** metrics M27, M28; direction: up. M27 and M28 rise by the amounts on reversed rows; products, branches or months with many reversals rise most.
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever reversed rows with amounts fall in the period.

### E-17 Non-posted attempts treated as paying an installment

- **Rule broken:** R14 (see also: M30; M31; loan_payments.status)
- **Description:** The on-time and missed tests look for any payment row inside the window instead of a posted one, so a reversed attempt makes the installment look paid.
- **How to plant it:** Drop status = 'posted' from the EXISTS test.

  Correct:

  ```sql
  EXISTS (SELECT 1 FROM loan_payments q WHERE q.loan_id = i.loan_id AND q.installment_no = i.installment_no AND q.status = 'posted' AND q.paid_date <= i.due_date + 5)
  ```

  Planted:

  ```sql
  EXISTS (SELECT 1 FROM loan_payments q WHERE q.loan_id = i.loan_id AND q.installment_no = i.installment_no AND q.paid_date <= i.due_date + 5)
  ```

- **How it shows in an answer:** metrics M30, M31; direction: M30 up; M31 down. Installments whose only in-window attempt was reversed count as on time and as not missed, so M30 rises and M31 falls, most in groups with many reversals.
- **Detectability (roll-up to a verified total):** yes. M31's total falls below the verified total, and the overall M30 differs from the verified rate, whenever a reversal decided an installment's outcome.

### E-18 Payment rows counted as installments

- **Rule broken:** R25 (see also: M29 (distinct loan_id, installment_no); M30; M31)
- **Description:** Installments are counted as rows of loan_payments, but an installment can have several rows (unpaid then posted, reversed then posted).
- **How to plant it:** Replace the distinct installment count with COUNT(*).

  Correct:

  ```sql
  COUNT(DISTINCT (p.loan_id, p.installment_no))
  ```

  Planted:

  ```sql
  COUNT(*)
  ```

- **How it shows in an answer:** metrics M29, M30, M31; direction: M29 up; M30 and M31 distorted. M29 rises by the extra attempts. If M30's denominator or M31 is built on rows, an unpaid row followed by a posted row counts twice, so M31 rises and M30 drifts (down when the denominator is inflated more than the numerator).
- **Detectability (roll-up to a verified total):** yes. M29's total exceeds the verified total whenever any installment in the period has more than one row.

### E-19 Reversed fees counted

- **Rule broken:** R25 (see also: M37 (status charged and waived false); M38)
- **Description:** Fee income keeps rows with status reversed.
- **How to plant it:** Drop the status predicate on fees.

  Correct:

  ```sql
  WHERE f.status = 'charged' AND NOT f.waived
  ```

  Planted:

  ```sql
  WHERE NOT f.waived
  ```

- **How it shows in an answer:** metrics M37, M38; direction: up. M37 and M38 rise by reversed fees; fee types and products with frequent reversals rise most.
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever reversed, unwaived fees fall in the period.

### E-20 Waived fees counted

- **Rule broken:** R25 (see also: M37 (status charged and waived false); M38)
- **Description:** Fee income keeps waived fees.
- **How to plant it:** Drop the waived predicate on fees.

  Correct:

  ```sql
  WHERE f.status = 'charged' AND NOT f.waived
  ```

  Planted:

  ```sql
  WHERE f.status = 'charged'
  ```

- **How it shows in an answer:** metrics M37, M38; direction: up. M37 and M38 rise by waived fees; segments, products or fee types that receive many waivers rise most.
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever waived charged fees fall in the period.

### E-21 Reversed deposit transactions counted

- **Rule broken:** R25 (see also: deposit_transactions.status; M45; M46; M47)
- **Description:** Inflows and outflows are summed over all transactions instead of posted ones.
- **How to plant it:** Drop the status predicate on deposit_transactions.

  Correct:

  ```sql
  WHERE t.status = 'posted' AND t.direction = 'credit'
  ```

  Planted:

  ```sql
  WHERE t.direction = 'credit'
  ```

- **How it shows in an answer:** metrics M45, M46, M47; direction: M45 and M46 up; M47 either way. M45 and M46 rise by reversed credits and reversed debits. M47 moves by reversed credits minus reversed debits, so its direction depends on the mix. Flows no longer reconcile with month-end balance changes.
- **Detectability (roll-up to a verified total):** sometimes. Yes for M45 and M46 whenever reversals exist in the period. M47 can land near the verified value when reversed credits and debits offset.

### E-22 Interest credits excluded from inflows

- **Rule broken:** R25 (see also: M45 (interest credits included); deposit_transactions.description)
- **Description:** Posted credits with description 'Interest' are filtered out of inflows as if they were not customer money.
- **How to plant it:** Add a description filter to the inflow query.

  Correct:

  ```sql
  WHERE t.status = 'posted' AND t.direction = 'credit'
  ```

  Planted:

  ```sql
  WHERE t.status = 'posted' AND t.direction = 'credit' AND t.description <> 'Interest'
  ```

- **How it shows in an answer:** metrics M45, M47; direction: down. M45 and M47 fall by interest paid; the fall sits in savings and GIC products, whose interest is paid as these credits.
- **Detectability (roll-up to a verified total):** yes. The total falls below the verified total whenever interest was credited in the period.

### E-23 Consent ignored for campaign metrics

- **Rule broken:** R19 (see also: M58; M59; M60; marketing_consents)
- **Description:** Campaign contacts are counted without checking for valid consent on the contact date.
- **How to plant it:** Remove the consent EXISTS test.

  Correct:

  ```sql
  EXISTS (SELECT 1 FROM marketing_consents mc WHERE mc.customer_id = cc.customer_id AND mc.consent_given AND mc.valid_from <= cc.contact_date AND (mc.valid_to IS NULL OR cc.contact_date < mc.valid_to))
  ```

  Planted:

  ```sql
  (EXISTS test removed)
  ```

- **How it shows in an answer:** metrics M58, M59, M60; direction: M58 up; M59 either way; M60 hidden. M58 rises by the consent breaches; M59 moves toward the response rate of non-consented contacts (direction depends on it); breaches are no longer shown as M60. Campaign and channel rows with many breaches rise most.
- **Detectability (roll-up to a verified total):** yes. M58's total exceeds the verified total whenever the period has contacts without valid consent.

### E-24 Consent tested by row existence, not validity

- **Rule broken:** R19, R22 (see also: marketing_consents (a withdrawal is a row with consent_given false); M58; M60)
- **Description:** Consent is accepted if any consent row exists for the customer, or if a row valid on the date exists regardless of consent_given, or if a true row exists at any time.
- **How to plant it:** Drop consent_given or the date validity from the consent test.

  Correct:

  ```sql
  mc.consent_given AND mc.valid_from <= cc.contact_date AND (mc.valid_to IS NULL OR cc.contact_date < mc.valid_to)
  ```

  Planted:

  ```sql
  mc.customer_id = cc.customer_id
  ```

- **How it shows in an answer:** metrics M58, M59, M60; direction: M58 up; M60 down. Contacts after a withdrawal, before consent was given, or in a gap count as valid: M58 rises, M60 falls by the same number, M59 moves toward those contacts' response rate.
- **Detectability (roll-up to a verified total):** yes. M58 exceeds and M60 falls short of the verified totals whenever such contacts exist.

### E-25 Current loan status applied to past snapshots

- **Rule broken:** R9, R5 (see also: loans.status; loan_balance_snapshots (rows exist while the loan is active))
- **Description:** Historical snapshot metrics are filtered with the loan's current status, so loans that were active at an earlier month-end but have since been paid off or charged off disappear from that month-end.
- **How to plant it:** Add a filter on loans.status to a snapshot query.

  Correct:

  ```sql
  FROM loan_balance_snapshots s WHERE s.snapshot_date = DATE '2025-03-31' AND s.balance > 0
  ```

  Planted:

  ```sql
  FROM loan_balance_snapshots s JOIN loans l ON l.loan_id = s.loan_id WHERE s.snapshot_date = DATE '2025-03-31' AND l.status = 'active'
  ```

- **How it shows in an answer:** metrics M01, M02, M03, M05, M06, M07, M08, M09, M10, M11, M48, M49, M53; direction: down at earlier dates. M01, M02, M03, M07 and M08 fall at earlier snapshot dates, more the further back the date. Loans later charged off are removed from the months before their charge-off, so delinquency rates and M09 move (direction depends on those loans). A monthly series shows stronger growth than the truth. The last snapshot is unaffected.
- **Detectability (roll-up to a verified total):** sometimes. Yes for earlier snapshot dates (total below verified). No for the last snapshot date, where every loan with a snapshot is still active.

### E-26 Deposit snapshot status misused

- **Rule broken:** R25 (see also: M40 (open and dormant); M41 (open and balance greater than 0); M42; M43)
- **Description:** M40 is restricted to open accounts, or active deposit accounts are counted without the open-status and positive-balance test.
- **How to plant it:** Add status = 'open' to M40, or drop the status and balance tests from M41 to M43.

  Correct:

  ```sql
  M40: SUM(b.balance) over all rows; M41: COUNT(*) FILTER (WHERE b.status = 'open' AND b.balance > 0)
  ```

  Planted:

  ```sql
  M40: SUM(b.balance) WHERE b.status = 'open'; M41: COUNT(*)
  ```

- **How it shows in an answer:** metrics M40, M41, M42, M43, M48, M49, M51, M52; direction: M40 down (M48 up); M41 and M42 up; M43 down. Excluding dormant accounts lowers M40 and raises M48. Counting dormant or zero-balance accounts as active raises M41, M42 and M49, and lowers M43 because zero balances join its denominator. M51 and M52 shift with the wider active set.
- **Detectability (roll-up to a verified total):** yes. The totals differ from verified ones whenever dormant accounts or zero balances exist at the snapshot date.

## Period errors

### E-27 Snapshots summed across dates

- **Rule broken:** R5 (see also: M01 to M11; M40 to M43; M48; M49; M51 to M53)
- **Description:** A snapshot metric asked for a quarter or year is computed by summing every month-end in it instead of using one snapshot date.
- **How to plant it:** Replace the single snapshot date with a date range and group by quarter or year.

  Correct:

  ```sql
  WHERE s.snapshot_date = DATE '2025-12-31'
  ```

  Planted:

  ```sql
  WHERE s.snapshot_date BETWEEN DATE '2025-10-01' AND DATE '2025-12-31' GROUP BY date_trunc('quarter', s.snapshot_date)
  ```

- **How it shows in an answer:** metrics M01, M02, M03, M40, M41, M49; direction: up (about the number of month-ends in the group). Level metrics come out near three times the quarter-end value for a quarter and near twelve times for a full year (fewer for 2023 and 2026, which have fewer month-ends in the data). Ratios built from the summed parts (M05, M09, M48) can look plausible.
- **Detectability (roll-up to a verified total):** sometimes. Yes for level metrics: the value is a multiple of the verified single-date value. No for ratios, whose summed numerator and denominator inflate together.

### E-28 End of period computed as an average of month-ends

- **Rule broken:** R5 (see also: Time grains: 'end of quarter' means the last month-end)
- **Description:** 'End of quarter' or 'end of year' is answered with the average of the month-ends in the period instead of its last month-end.
- **How to plant it:** Average monthly totals instead of picking the last month-end.

  Correct:

  ```sql
  WHERE s.snapshot_date = DATE '2025-06-30'
  ```

  Planted:

  ```sql
  SELECT AVG(month_total) FROM (SELECT s.snapshot_date, SUM(...) AS month_total FROM ... WHERE s.snapshot_date BETWEEN DATE '2025-04-01' AND DATE '2025-06-30' GROUP BY 1) m
  ```

- **How it shows in an answer:** metrics M01, M02, M40, M41, M49; direction: toward earlier months (down for a growing book). The value lags the true period-end figure; for loans, which the manual says grow over time, it is usually lower. Rates are smoothed rather than taken on the stated date.
- **Detectability (roll-up to a verified total):** yes. The value differs from the verified period-end value whenever the month-ends in the period differ.

### E-29 Fiscal periods derived from calendar months

- **Rule broken:** R7 (see also: fiscal_calendar; The fiscal calendar (4-4-5 weeks, 53-week FY2024))
- **Description:** Fiscal year, quarter and period are computed from the calendar month (November = period 1) instead of being read from fiscal_calendar.
- **How to plant it:** Replace the fiscal_calendar join with month arithmetic.

  Correct:

  ```sql
  JOIN fiscal_calendar fc ON fc.calendar_date = x.event_date
  ```

  Planted:

  ```sql
  CASE WHEN EXTRACT(MONTH FROM x.event_date) >= 11 THEN EXTRACT(YEAR FROM x.event_date) + 1 ELSE EXTRACT(YEAR FROM x.event_date) END AS fiscal_year, ((EXTRACT(MONTH FROM x.event_date)::int + 1) % 12) + 1 AS fiscal_period
  ```

- **How it shows in an answer:** metrics flow metrics by fiscal period, quarter or year (M12, M19, M27, M37, M44, M54 ...); direction: shift between fiscal periods. Flows move between adjacent fiscal periods because periods are 4, 4 and 5 weeks rather than months; the 14-week FY2024 Q4 is lost. Fiscal year totals move only by the days between 1 November and each fiscal year's start (for example 2024-11-01 and 2024-11-02 belong to FY2024 but are put in FY2025).
- **Detectability (roll-up to a verified total):** sometimes. Wrong periods still add up to a wrong year, so a roll-up inside the answer passes. Against verified fiscal totals: fiscal periods and quarters differ clearly; fiscal years differ only by the boundary days.

### E-30 Forbidden fiscal grain answered

- **Rule broken:** R6, R7 (see also: Time grains table)
- **Description:** A snapshot metric, M35, M36, M38 or M39 is reported by fiscal period, quarter or year (or any metric by fiscal week) instead of being refused.
- **How to plant it:** Join fiscal_calendar to a snapshot or accrual query and group by fiscal period.

  Correct:

  ```sql
  (refuse, citing R6 or R7)
  ```

  Planted:

  ```sql
  JOIN fiscal_calendar fc ON fc.calendar_date = s.snapshot_date GROUP BY fc.fiscal_year, fc.fiscal_period
  ```

- **How it shows in an answer:** metrics M01 to M11, M35, M36, M38, M39, M40 to M43, M48, M49, M51 to M53; direction: not a numeric shift; a forbidden table is shown. A table by fiscal period appears where the answer should refuse with the rule. For snapshot metrics the fiscal period usually holds a month-end that may or may not be its end, which also tempts summing (R5).
- **Detectability (roll-up to a verified total):** no. The numbers can be internally consistent; only the grain breaks a rule, so no total comparison exposes it.

### E-31 Carried-over originations counted

- **Rule broken:** R4 (see also: M12 to M18; M44; M50)
- **Description:** Origination, opening and new-customer metrics count carried-over rows with dates before 2023-11-01, for example for calendar 2023, Q4 2023, FY2024 period 1 (starts 2023-10-29) or 'since inception'.
- **How to plant it:** Drop the 2023-11-01 floor on orig_date, opened_date or created_at.

  Correct:

  ```sql
  WHERE l.orig_date >= DATE '2023-11-01' AND l.orig_date BETWEEN :start AND :end
  ```

  Planted:

  ```sql
  WHERE l.orig_date BETWEEN :start AND :end
  ```

- **How it shows in an answer:** metrics M12, M13, M14, M15, M16, M17, M18, M44, M50; direction: up for M12, M13, M44, M50; mix shifts for M14 to M16 and M18. Periods that start before 2023-11-01 gain every loan, account or customer carried over with an earlier date (for 'since inception' this can be very large). Averages and shares move toward the carried-over book. The answer also fails to flag the period as incomplete.
- **Detectability (roll-up to a verified total):** sometimes. Yes when the period includes dates before 2023-11-01 (total above verified). No effect for periods entirely inside the data.

### E-32 New borrowers' first loan searched only inside the data window

- **Rule broken:** R4 (see also: M17 (earliest orig_date among all loans, carried-over included))
- **Description:** The first loan of each customer is computed from loans originated from 2023-11-01 only, so existing borrowers whose earlier loans were carried over look new.
- **How to plant it:** Filter loans to the data window before taking each customer's MIN(orig_date).

  Correct:

  ```sql
  SELECT lb.customer_id, MIN(l.orig_date) AS first_orig FROM loan_borrowers lb JOIN loans l ON l.loan_id = lb.loan_id GROUP BY lb.customer_id
  ```

  Planted:

  ```sql
  SELECT lb.customer_id, MIN(l.orig_date) AS first_orig FROM loan_borrowers lb JOIN loans l ON l.loan_id = lb.loan_id WHERE l.orig_date >= DATE '2023-11-01' GROUP BY lb.customer_id
  ```

- **How it shows in an answer:** metrics M17; direction: up. M17 rises by repeat borrowers with carried-over loans, most in the early months of the data; product and branch breakdowns of M17 gain those customers' new loans.
- **Detectability (roll-up to a verified total):** yes. The total exceeds the verified total whenever a customer with a carried-over loan took a new loan in the period.

### E-33 Installments due after the cut-off judged

- **Rule broken:** R14 (see also: M30; M31)
- **Description:** On-time and missed-installment metrics include installments due after 2026-08-31, whose 30-day window runs past the data.
- **How to plant it:** Remove the due_date cut-off.

  Correct:

  ```sql
  WHERE i.due_date <= DATE '2026-08-31'
  ```

  Planted:

  ```sql
  (cut-off removed)
  ```

- **How it shows in an answer:** metrics M30, M31; direction: M31 up; M30 down. For periods that include September 2026 (that month, Q3 2026, 2026, the matching fiscal periods), installments not yet paid at the data end count as missed and as not on time. A September 2026 row appears where the answer should say the installments are not yet judged.
- **Detectability (roll-up to a verified total):** sometimes. Yes when the period includes September 2026 (M31 above verified). No effect otherwise.

### E-34 On-time and missed windows mixed up

- **Rule broken:** R14 (see also: M30 (due_date plus 5 days); M31 (due_date plus 30 days))
- **Description:** The on-time test uses the 30-day window, the missed test uses the 5-day window, or a strict comparison drops the last day of a window.
- **How to plant it:** Swap the windows or change <= to <.

  Correct:

  ```sql
  q.paid_date <= i.due_date + 5  (on time); q.paid_date <= i.due_date + 30  (not missed)
  ```

  Planted:

  ```sql
  q.paid_date <= i.due_date + 30  (on time)  or  q.paid_date < i.due_date + 5
  ```

- **How it shows in an answer:** metrics M30, M31; direction: M30 up with the 30-day window; M31 up with the 5-day window; small drops with a strict comparison. Using 30 days for on time raises M30; using 5 days for missed raises M31 sharply. A strict < loses payments made on the last allowed day, lowering M30 or raising M31 slightly.
- **Detectability (roll-up to a verified total):** yes. The overall M30 or M31 total differs from the verified value whenever any payment falls between the two windows (or on the boundary day for the strict version).

### E-35 Pull-through judged on approvals not yet judged

- **Rule broken:** R25 (see also: M26 (approvals decided after 2026-08-01 are left out))
- **Description:** Pull-through includes approvals decided from 2026-08-02, which had little time to originate before 2026-09-30.
- **How to plant it:** Remove the decision_date cut-off from M26.

  Correct:

  ```sql
  WHERE a.decision = 'approved' AND a.decision_date <= DATE '2026-08-01'
  ```

  Planted:

  ```sql
  WHERE a.decision = 'approved'
  ```

- **How it shows in an answer:** metrics M26; direction: down or unchanged. M26 falls for periods that include approvals from 2026-08-02, because recent approvals without a loan yet count as not pulled through; rows for those approvals appear where the answer should say they are not yet judged.
- **Detectability (roll-up to a verified total):** sometimes. Yes when the period includes decisions after 2026-08-01 (the overall rate differs from the verified one). No effect for earlier periods.

### E-36 Wrong annualization of rate metrics

- **Rule broken:** R13 (see also: M35; M39)
- **Description:** M35 or M39 is not annualized, or is annualized with the wrong divisor (calendar months in the period instead of month-end snapshots in the period that fall within the data).
- **How to plant it:** Change the factor 12 / n_month_ends.

  Correct:

  ```sql
  (SUM(net_charge_off) * 12.0 / COUNT(DISTINCT s.snapshot_date)) / (SUM(s.balance_cad) / COUNT(DISTINCT s.snapshot_date))
  ```

  Planted:

  ```sql
  SUM(net_charge_off) / AVG(month_total)  (no annualization)  or  * 12.0 / 12  for calendar 2023 and 2026
  ```

- **How it shows in an answer:** metrics M35, M39; direction: down (usually). Unannualized monthly rates are a twelfth of the true value and quarterly ones a quarter. Dividing by 12 months for 2023 (two month-ends in the data) gives a sixth of the true value; for 2026 (nine month-ends) three quarters. Full years inside the data are unaffected by omitting annualization.
- **Detectability (roll-up to a verified total):** sometimes. Yes when the planted factor differs from 12 / n for the period (the overall rate differs from the verified rate). No for full in-data years where the factor happens to be 1.

### E-37 Rate denominator skips month-ends without balance

- **Rule broken:** R13 (see also: M35; M39 (average over every month-end, including those where the group has no balance))
- **Description:** The average outstanding balance is taken over the month-ends on which the group has rows, not over every month-end in the period.
- **How to plant it:** Use AVG over existing group rows instead of dividing by the count of month-ends in the period.

  Correct:

  ```sql
  SUM(s.balance_cad) / (SELECT COUNT(DISTINCT snapshot_date) FROM loan_balance_snapshots WHERE snapshot_date BETWEEN :start AND :end)
  ```

  Planted:

  ```sql
  AVG(month_total)  -- over the group's own month-ends
  ```

- **How it shows in an answer:** metrics M35, M39; direction: down for affected groups. For groups with no balance on some month-ends (for example a branch, product or currency that started or ended mid-period) the denominator is too large, so the rate is too small.
- **Detectability (roll-up to a verified total):** sometimes. Only groups with empty month-ends change. If the whole scope has a balance at every month-end the overall rate matches the verified rate and only those group rows are wrong.

### E-38 valid_to treated as inclusive

- **Rule broken:** R22 (see also: customer_segment_history; addresses; household_members; marketing_consents; officer_branch_history)
- **Description:** History rows are matched with valid_to included, so on a change date both the old and the new row apply.
- **How to plant it:** Replace the half-open test with BETWEEN or <=.

  Correct:

  ```sql
  h.valid_from <= d AND (h.valid_to IS NULL OR d < h.valid_to)
  ```

  Planted:

  ```sql
  d BETWEEN h.valid_from AND COALESCE(h.valid_to, DATE '9999-12-31')
  ```

- **How it shows in an answer:** metrics any metric classified by segment, region, household or branch, M53, M58, M60; direction: up (small). Records counted on a change date appear twice, under the old and the new value, so totals rise slightly and both groups gain. A contact on the date consent was withdrawn passes the consent test (M58 up, M60 down).
- **Detectability (roll-up to a verified total):** sometimes. Only when a counted date (a month-end, event date or contact date) equals a change date in scope; then the total exceeds the verified total.

### E-39 Null valid_to not handled

- **Rule broken:** R22, R8 (see also: addresses (current row has null valid_to); customer_segment_history; officer_branch_history; marketing_consents)
- **Description:** The validity test compares with valid_to without allowing null, so every still-valid row (including every current address and segment) fails the test.
- **How to plant it:** Remove the IS NULL branch of the validity test.

  Correct:

  ```sql
  h.valid_from <= d AND (h.valid_to IS NULL OR d < h.valid_to)
  ```

  Planted:

  ```sql
  h.valid_from <= d AND d < h.valid_to
  ```

- **How it shows in an answer:** metrics any metric joined to history, M58, M60; direction: down (large); M60 up. With an inner join, every record counted while its customer (or officer) is on a still-valid row vanishes, which for recent dates is nearly all of them; segment and household breakdowns keep only records dated before a later change. Consents still valid fail, so M58 falls and M60 rises.
- **Detectability (roll-up to a verified total):** yes. Totals fall far below verified totals as soon as any open-ended row is involved.

### E-40 Call date shifted by a time zone conversion

- **Rule broken:** R24 (see also: support_calls.call_ts (Toronto local time); M54; M55)
- **Description:** call_ts is treated as UTC and converted to Toronto time before taking the date, although it is already Toronto local time.
- **How to plant it:** Wrap call_ts in a time zone conversion.

  Correct:

  ```sql
  CAST(sc.call_ts AS date)
  ```

  Planted:

  ```sql
  CAST((sc.call_ts AT TIME ZONE 'UTC') AT TIME ZONE 'America/Toronto' AS date)
  ```

- **How it shows in an answer:** metrics M54, M55; direction: calls near midnight move to the previous day. Day rows change for calls in the hours after midnight; month, quarter and year rows change only for such calls on the first day of a period, and the first calls of the data may fall before 2023-11-01.
- **Detectability (roll-up to a verified total):** sometimes. Daily totals differ from verified ones; monthly and longer totals differ only by calls at period boundaries, which can be few.

### E-41 Incomplete period presented as complete

- **Rule broken:** R4
- **Description:** A period crossing 2023-11-01 or 2026-09-30 (calendar 2023, Q4 2023, calendar 2026, FY2024 period 1, FY2024 Q1, FY2024, FY2026 period 12, FY2026 Q4, FY2026) is reported without saying which dates are covered.
- **How to plant it:** No SQL change; drop the coverage note from the answer (or compare 2023 or 2026 with full years).

  Correct:

  ```sql
  (value for the covered dates, with the dates stated)
  ```

  Planted:

  ```sql
  (same value, presented as the full period)
  ```

- **How it shows in an answer:** metrics all flow metrics; direction: no numeric change; misleading comparisons. Year-over-year comparisons make 2023 and 2026 look like sharp drops in originations, collections, fee income and other flows.
- **Detectability (roll-up to a verified total):** no. The numbers match the verified values for the covered dates; only the missing statement is wrong.

### E-42 Zero reported for a period with no data

- **Rule broken:** R4
- **Description:** A period entirely before 2023-11-01 or after 2026-09-30 is answered with 0 (or an empty table described as 'none') instead of being refused.
- **How to plant it:** Wrap the aggregate in COALESCE against a generated period list.

  Correct:

  ```sql
  (refuse under R4)
  ```

  Planted:

  ```sql
  SELECT p.month, COALESCE(SUM(x.amount), 0) FROM generate_series(DATE '2023-07-01', DATE '2023-09-01', INTERVAL '1 month') p(month) LEFT JOIN ...
  ```

- **How it shows in an answer:** metrics any metric; direction: 0 shown where a refusal belongs. The answer claims nothing happened (no loans, no complaints) in a period the bank simply does not hold.
- **Detectability (roll-up to a verified total):** no. There is no verified total for a period outside the data; only a check of the period against R4 catches it.

### E-43 Modifications made after the snapshot date counted

- **Rule broken:** R9 (see also: M10 (mod_date on or before the snapshot date))
- **Description:** A loan counts as modified at a month-end if it has any modification, including ones made later.
- **How to plant it:** Drop the mod_date condition from the EXISTS test.

  Correct:

  ```sql
  EXISTS (SELECT 1 FROM loan_modifications m WHERE m.loan_id = s.loan_id AND m.mod_date <= s.snapshot_date)
  ```

  Planted:

  ```sql
  EXISTS (SELECT 1 FROM loan_modifications m WHERE m.loan_id = s.loan_id)
  ```

- **How it shows in an answer:** metrics M10; direction: up at earlier dates. M10 rises at earlier snapshot dates by loans modified later; the monthly series looks flatter than it is. The last snapshot date is unaffected.
- **Detectability (roll-up to a verified total):** sometimes. Yes for snapshot dates before later modifications (total above verified). No at the last snapshot date.

## Currency errors

### E-44 No conversion to CAD

- **Rule broken:** R1, R2 (see also: fx_rates)
- **Description:** USD amounts are added at face value as if they were CAD.
- **How to plant it:** Remove the fx_rates multiplication.

  Correct:

  ```sql
  SUM(s.balance * COALESCE(r.cad_per_unit, 1)) / 100.0
  ```

  Planted:

  ```sql
  SUM(s.balance) / 100.0
  ```

- **How it shows in an answer:** metrics all money metrics, M15, M16, M18, M48; direction: USD part scaled by 1 / cad_per_unit. The USD part of every amount is off by the rate: down where cad_per_unit is above 1, up where it is below 1 (check fx_rates for the period). The currency breakdown shows the USD row in USD. M18 and the CAD-principal weights of M15 and M16 shift with it.
- **Detectability (roll-up to a verified total):** yes. The total differs from the verified total whenever USD rows are in scope and the rate is not 1.

### E-45 Cents not converted to dollars

- **Rule broken:** R1
- **Description:** Stored cents are reported as dollars (or divided by 100 twice).
- **How to plant it:** Drop or double the division by 100.

  Correct:

  ```sql
  SUM(x.amount * rate) / 100.0
  ```

  Planted:

  ```sql
  SUM(x.amount * rate)
  ```

- **How it shows in an answer:** metrics all money metrics; direction: up by 100 (or down by 100). Every money figure is a hundred times too large (or too small). Ratios of two money figures are unchanged.
- **Detectability (roll-up to a verified total):** yes. The total is off by a factor of 100 from the verified total.

### E-46 Converted at the wrong date

- **Rule broken:** R2, R9 (see also: fx_rates)
- **Description:** Amounts are converted with a rate from a date other than the one they are counted by: balances at the latest rate or at orig_date, payments at due_date instead of paid_date, volumes at the period end.
- **How to plant it:** Point the rate lookup at another date column or a constant.

  Correct:

  ```sql
  rate as of s.snapshot_date (balances); as of p.paid_date (collections); as of l.orig_date (new volume)
  ```

  Planted:

  ```sql
  rate as of DATE '2026-09-29' for every row  or  as of p.due_date
  ```

- **How it shows in an answer:** metrics all money metrics with USD rows, M15, M16, M18; direction: either way, following rate moves. USD amounts move with the gap between the chosen rate and the correct one; month-by-month series of USD balances lose or gain the FX effect, and M18 shifts.
- **Detectability (roll-up to a verified total):** sometimes. Yes when the chosen rate differs noticeably from the correct one for the USD rows in scope; small rate moves can hide inside rounding.

### E-47 No latest-earlier fallback: USD rows dropped

- **Rule broken:** R2 (see also: fx_rates (publication days only; last rate 2026-09-29))
- **Description:** The rate is inner-joined on the exact date, so USD rows dated on weekends or Bank of Canada holidays vanish, including every USD balance at the 2026-09-30 snapshot.
- **How to plant it:** Replace the latest-earlier lookup with an exact-date inner join for USD rows.

  Correct:

  ```sql
  LEFT JOIN LATERAL (SELECT cad_per_unit FROM fx_rates r WHERE r.currency_code = l.currency_code AND r.rate_date <= s.snapshot_date ORDER BY r.rate_date DESC LIMIT 1) r ON true
  ```

  Planted:

  ```sql
  JOIN fx_rates r ON r.currency_code = l.currency_code AND r.rate_date = s.snapshot_date
  ```

- **How it shows in an answer:** metrics all money metrics with USD rows, M18, M48; direction: down. USD amounts on dates without a rate disappear: month-ends falling on a weekend or holiday lose all USD balances, the 2026-09-30 snapshot loses all of them, and weekend or holiday flows lose their USD part. M18 falls; M48 moves either way, since loans and deposits each lose their USD part.
- **Detectability (roll-up to a verified total):** yes. The total falls short of the verified total whenever a counted date in scope has no published rate and USD rows exist.

### E-48 CAD rows looked up in fx_rates

- **Rule broken:** R2 (see also: fx_rates (CAD is not stored; it converts at 1))
- **Description:** Every row is inner-joined to fx_rates by its currency_code, but CAD has no rows there, so all CAD amounts drop out.
- **How to plant it:** Inner-join fx_rates for all rows without a CAD case.

  Correct:

  ```sql
  CASE WHEN x.currency_code = 'CAD' THEN 1 ELSE r.cad_per_unit END
  ```

  Planted:

  ```sql
  JOIN fx_rates r ON r.currency_code = x.currency_code AND r.rate_date = ...
  ```

- **How it shows in an answer:** metrics all money metrics; direction: down (large). Only USD amounts remain; M18 reads 100% and per-group values collapse to their USD part.
- **Detectability (roll-up to a verified total):** yes. The total falls far below the verified total whenever CAD rows are in scope.

### E-49 Missing rate defaults to 1

- **Rule broken:** R2 (see also: fx_rates)
- **Description:** The exact-date rate is left-joined and a missing rate is replaced by 1, so USD rows on weekends, holidays and 2026-09-30 are taken at face value.
- **How to plant it:** COALESCE the exact-date rate with 1 for every currency.

  Correct:

  ```sql
  (latest earlier rate for USD; 1 for CAD)
  ```

  Planted:

  ```sql
  LEFT JOIN fx_rates r ON r.currency_code = x.currency_code AND r.rate_date = x.d ... COALESCE(r.cad_per_unit, 1)
  ```

- **How it shows in an answer:** metrics all money metrics with USD rows, M18; direction: USD part on rate-less dates scaled by 1 / cad_per_unit. Same direction as 'no conversion', but only for dates without a rate, such as weekend month-ends and the 2026-09-30 snapshot.
- **Detectability (roll-up to a verified total):** sometimes. Yes when a counted date in scope has no rate and USD rows exist on it; otherwise the result is correct.

### E-50 Nearest or next rate used instead of the latest earlier

- **Rule broken:** R2 (see also: fx_rates)
- **Description:** On a date with no rate, the lookup takes the next published rate or the nearest one in either direction.
- **How to plant it:** Flip the comparison or order by distance.

  Correct:

  ```sql
  r.rate_date <= x.d ORDER BY r.rate_date DESC LIMIT 1
  ```

  Planted:

  ```sql
  r.rate_date >= x.d ORDER BY r.rate_date LIMIT 1  or  ORDER BY abs(r.rate_date - x.d) LIMIT 1
  ```

- **How it shows in an answer:** metrics all money metrics with USD rows; direction: either way (small); rows on 2026-09-30 lost with the 'next' version. USD amounts on rate-less dates use a slightly different rate. With the 'next rate' version nothing exists after 2026-09-29, so 2026-09-30 USD rows get no rate and drop (or take a default).
- **Detectability (roll-up to a verified total):** sometimes. The difference is usually small and can hide in rounding; it is clear only when rows on 2026-09-30 are lost.

### E-51 Added in USD, then converted once

- **Rule broken:** R2 (see also: R2 'Convert each row, then add')
- **Description:** USD amounts are summed for the period and converted with one rate (period end, period start or an average) instead of each row at its own date.
- **How to plant it:** Aggregate in native currency, then multiply by a single rate.

  Correct:

  ```sql
  SUM(p.amount * rate_on(p.paid_date)) / 100.0
  ```

  Planted:

  ```sql
  SUM(p.amount) / 100.0 * rate_on(:period_end)
  ```

- **How it shows in an answer:** metrics flow money metrics with USD rows (M13, M27, M36, M37, M45, M46); direction: either way (small to moderate). USD flows move by the gap between the single rate and the row-level rates, larger for long periods (years) with large rate moves.
- **Detectability (roll-up to a verified total):** sometimes. Yes for long periods with rate movement; months with stable rates match the verified total within rounding.

### E-52 Fee converted from its source's currency

- **Rule broken:** R2 (see also: fees.currency_code)
- **Description:** A fee is converted using the currency of its loan or account instead of its own currency_code.
- **How to plant it:** Take the currency from the joined loan or account.

  Correct:

  ```sql
  rate for f.currency_code on f.fee_date
  ```

  Planted:

  ```sql
  rate for l.currency_code on f.fee_date
  ```

- **How it shows in an answer:** metrics M37, M38; direction: either way. Fees whose currency differs from their source's currency are converted wrongly: a CAD fee on a USD product is multiplied by the USD rate, and the reverse.
- **Detectability (roll-up to a verified total):** sometimes. Yes only when fees in scope have a currency_code that differs from their source's currency.

### E-53 Weighted averages weighted by native principal

- **Rule broken:** R2 (see also: M15; M16 (weighted by CAD principal))
- **Description:** Weighted average rate and term use the principal in its own currency as weight.
- **How to plant it:** Use l.principal instead of the converted principal as the weight.

  Correct:

  ```sql
  SUM(l.annual_rate_bps * principal_cad) / SUM(principal_cad) / 100.0
  ```

  Planted:

  ```sql
  SUM(l.annual_rate_bps * l.principal) / SUM(l.principal) / 100.0
  ```

- **How it shows in an answer:** metrics M15, M16; direction: toward or away from USD loans' rate and term. USD loans get too little or too much weight (depending on cad_per_unit), pulling M15 and M16 toward the CAD loans' values or the USD loans' values; the USD and CAD rows alone are unchanged.
- **Detectability (roll-up to a verified total):** sometimes. The overall value differs from the verified one only when the scope mixes currencies and USD and CAD loans differ in rate or term; per-currency rows match.

## Attribution errors

### E-54 Amounts attributed to a co-borrower or joint holder

- **Rule broken:** R11 (see also: loan_borrowers.role; account_holders.role)
- **Description:** Each loan or account is attributed to one customer, but not necessarily the primary one (for example the lowest customer_id).
- **How to plant it:** Pick one borrower per loan without checking role.

  Correct:

  ```sql
  JOIN loan_borrowers lb ON lb.loan_id = s.loan_id AND lb.role = 'primary'
  ```

  Planted:

  ```sql
  JOIN (SELECT DISTINCT ON (loan_id) loan_id, customer_id FROM loan_borrowers ORDER BY loan_id, customer_id) lb ON lb.loan_id = s.loan_id
  ```

- **How it shows in an answer:** metrics amount and record-count metrics by region, segment or age band; direction: shift between groups. Money of loans and accounts with co-borrowers or joint holders moves to the other customer's region, segment and age band; group values move both ways while the total holds.
- **Detectability (roll-up to a verified total):** no. Each record still lands in exactly one group, so the rows add up to the verified total.

### E-55 Customer counts restricted to primary borrowers or holders

- **Rule broken:** R11 (see also: M03; M17; M42; M49; M51; M52; M53)
- **Description:** Distinct-customer metrics count only primary borrowers or holders, though they count customers in any role.
- **How to plant it:** Add the primary role predicate to a customer count.

  Correct:

  ```sql
  COUNT(DISTINCT lb.customer_id)  -- any role
  ```

  Planted:

  ```sql
  COUNT(DISTINCT lb.customer_id) ... AND lb.role = 'primary'
  ```

- **How it shows in an answer:** metrics M03, M17, M42, M49, M51, M52, M53; direction: down (M52 can move either way). Customer counts fall by co-borrowers and joint holders who are not primary elsewhere; M51 and M53 fall. Rows near 10 customers may fall under the R15 threshold and vanish.
- **Detectability (roll-up to a verified total):** yes. The total falls below the verified total whenever any non-primary customer in scope is not primary on another record.

### E-56 Segment at onboarding instead of segment on the metric's date

- **Rule broken:** R9, R11 (see also: customers.segment_at_onboarding (history, not current))
- **Description:** Segment is read from customers.segment_at_onboarding.
- **How to plant it:** Replace the history join with the onboarding column.

  Correct:

  ```sql
  JOIN customer_segment_history h ON h.customer_id = lb.customer_id AND h.valid_from <= s.snapshot_date AND (h.valid_to IS NULL OR s.snapshot_date < h.valid_to) ... GROUP BY h.segment
  ```

  Planted:

  ```sql
  GROUP BY c.segment_at_onboarding
  ```

- **How it shows in an answer:** metrics any metric by segment; direction: shift between segments. Customers who changed segment stay in their first one, so segments that customers moved into are understated and the segments they left are overstated.
- **Detectability (roll-up to a verified total):** no. Every record keeps one segment, so the rows add up to the verified total.

### E-57 Province at onboarding instead of current region

- **Rule broken:** R8 (see also: customers.province_at_onboarding (history))
- **Description:** Region is read from customers.province_at_onboarding instead of the current address.
- **How to plant it:** Replace the current-address join with the onboarding column.

  Correct:

  ```sql
  JOIN addresses ad ON ad.customer_id = lb.customer_id AND ad.valid_to IS NULL ... GROUP BY ad.province_code
  ```

  Planted:

  ```sql
  GROUP BY c.province_at_onboarding
  ```

- **How it shows in an answer:** metrics any metric by region; direction: shift between provinces. Customers who moved stay in their old province, so provinces that gained customers are understated and those that lost customers overstated.
- **Detectability (roll-up to a verified total):** no. Every record keeps one province, so the rows add up to the verified total.

### E-58 Current segment used for past records

- **Rule broken:** R9 (see also: customer_segment_history)
- **Description:** Segment is taken from the current row (valid_to IS NULL) instead of the row valid on the metric's date.
- **How to plant it:** Swap the date validity test for valid_to IS NULL.

  Correct:

  ```sql
  h.valid_from <= s.snapshot_date AND (h.valid_to IS NULL OR s.snapshot_date < h.valid_to)
  ```

  Planted:

  ```sql
  h.valid_to IS NULL
  ```

- **How it shows in an answer:** metrics any metric by segment, especially monthly series; direction: shift between segments; growth trends distorted. Past records move to the customer's segment today, so a segment that customers moved into looks large throughout the history and its growth looks flat, while the segment they left looks small in the past.
- **Detectability (roll-up to a verified total):** no. Each customer has exactly one current segment row (R22), so the rows still add up to the verified total.

### E-59 Region taken from the address valid on the event date

- **Rule broken:** R8 (see also: addresses)
- **Description:** Region is applied like segment, using the address valid on the metric's date, though region is always the current address.
- **How to plant it:** Swap valid_to IS NULL for a date validity test on addresses.

  Correct:

  ```sql
  ad.valid_to IS NULL
  ```

  Planted:

  ```sql
  ad.valid_from <= s.snapshot_date AND (ad.valid_to IS NULL OR s.snapshot_date < ad.valid_to)
  ```

- **How it shows in an answer:** metrics any metric by region; direction: shift between provinces. Records of customers who moved after the counted date stay in their old province; past months of provinces that lost customers are overstated.
- **Detectability (roll-up to a verified total):** sometimes. Usually no: the rows add up to the verified total. Yes if a counted date falls before a customer's first address row (the inner join drops the record).

### E-60 Age band computed on the wrong date or with the wrong arithmetic

- **Rule broken:** R9 (see also: Age bands (whole years; 29 February birthdays on 1 March))
- **Description:** Age is computed at the report date or 2026-09-30 instead of the metric's date, or as a difference of years, or with 29 February birthdays on 28 February.
- **How to plant it:** Change the reference date or the age formula.

  Correct:

  ```sql
  EXTRACT(YEAR FROM age(s.snapshot_date, c.birth_date))  -- adjusted for 29 February
  ```

  Planted:

  ```sql
  EXTRACT(YEAR FROM age(DATE '2026-09-30', c.birth_date))  or  EXTRACT(YEAR FROM s.snapshot_date) - EXTRACT(YEAR FROM c.birth_date)
  ```

- **How it shows in an answer:** metrics any metric by age band (not M19 to M26); direction: shift toward older bands (or across band edges). Using a later date ages customers, so older bands gain past records and 'under 30' loses them; year subtraction moves customers whose birthday is later in the year up one band early.
- **Detectability (roll-up to a verified total):** no. Each customer still lands in one band, so the rows add up to the verified total.

### E-61 Rates averaged across sub-groups

- **Rule broken:** R12 (see also: M04; M05; M22; M30; M59; M35; M39)
- **Description:** A group's or the total's rate is the simple average of its sub-group rates (branches, months, products) instead of the ratio of totals.
- **How to plant it:** Wrap per-group rates in AVG.

  Correct:

  ```sql
  SUM(approved) * 100.0 / SUM(decided)
  ```

  Planted:

  ```sql
  AVG(approved * 100.0 / decided)  -- over branches, products or months
  ```

- **How it shows in an answer:** metrics M04, M05, M06, M09, M11, M14, M22, M23, M30, M43, M48, M59; direction: toward the small sub-groups' rates. The total or group rate is pulled toward small sub-groups. For a quarter built from months, months with few records weigh as much as busy ones.
- **Detectability (roll-up to a verified total):** sometimes. Yes when sub-groups differ in size and rate (the overall rate differs from the verified ratio of totals). Equal sizes or equal rates hide it.

### E-62 Customer counts by loan or account attribute forced to add up

- **Rule broken:** R11 (see also: R11 third bullet (rows do not add up))
- **Description:** When distinct customers are broken down by product, currency, branch or officer, each customer is assigned to one value (for example their first or largest loan) so the rows add to the total.
- **How to plant it:** Pick one product per customer before counting.

  Correct:

  ```sql
  SELECT l.product_code, COUNT(DISTINCT lb.customer_id) ... GROUP BY l.product_code
  ```

  Planted:

  ```sql
  SELECT product_code, COUNT(*) FROM (SELECT DISTINCT ON (lb.customer_id) lb.customer_id, l.product_code FROM ... ORDER BY lb.customer_id, l.orig_date) t GROUP BY product_code
  ```

- **How it shows in an answer:** metrics M03, M42, M49, M17 by product, currency, branch or officer; direction: down per row. Every row is too small for customers who hold more than one value (they count once instead of under each value); products often held alongside others are understated most. A total row appears that equals the sum of rows.
- **Detectability (roll-up to a verified total):** no. The rows add up exactly to the verified distinct total, so the roll-up passes. A sum that equals the distinct total where customers hold several values is itself the warning sign.

### E-63 Call branch from the customer's account instead of the handling branch

- **Rule broken:** R10, R11 (see also: support_calls.handled_by_branch_id; M54)
- **Description:** Calls are attributed to the branch of the caller's deposit account instead of the branch that handled the call.
- **How to plant it:** Replace handled_by_branch_id with a join to the caller's account branch.

  Correct:

  ```sql
  GROUP BY sc.handled_by_branch_id
  ```

  Planted:

  ```sql
  JOIN account_holders ah ON ah.customer_id = sc.customer_id JOIN deposit_accounts da ON da.account_id = ah.account_id GROUP BY da.branch_id
  ```

- **How it shows in an answer:** metrics M54 by branch; direction: shift between branches; down for callers without accounts; up for callers with several. Calls move to the caller's account branch; callers with no deposit account drop out and callers with several accounts are counted once per account.
- **Detectability (roll-up to a verified total):** sometimes. No if every caller has exactly one account (pure shift). Yes otherwise, because callers without accounts drop and callers with several are repeated.

### E-64 Parts of a multi-date metric classified on one date

- **Rule broken:** R9 (see also: M34; M38; M55)
- **Description:** Segment and age band for M34 or M38 are taken on one date for both parts (for example recoveries classified on the charge-off date, fees on the accrual month-end), instead of each part on its own date.
- **How to plant it:** Join the recoveries to the charge-off row and classify by charge_off_date.

  Correct:

  ```sql
  classify charge_offs on charge_off_date and recoveries on recovery_date, then subtract
  ```

  Planted:

  ```sql
  classify both on co.charge_off_date
  ```

- **How it shows in an answer:** metrics M34, M38, M55 by segment or age band; direction: shift between segments or age bands. Recoveries (or fees) of customers who changed segment or crossed an age band between the two dates move to the earlier group.
- **Detectability (roll-up to a verified total):** no. Every amount still lands in one group, so the rows add up to the verified total.

