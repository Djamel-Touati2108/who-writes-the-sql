# world2 validation report

Generated 2026-12-13 on the build machine (2 cores, 7 GB RAM, Postgres 16.15, Python 3.13.18, numpy 2.5.3, psycopg2-binary 2.9.13). Spec: partAB_data.md version 6.

Result: **every B3 item (1 to 10) passes**, plus the extra checks X0 to X3 and X5 to X7. X4 (M48) is now information only. validate.py exits 0.

## Changes in this build (version 6)

Version 6 states that most mortgages are funded by securitization and wholesale funding that the data does not hold. Deposits are retail-sized, and the loan-to-deposit ratio has no target.

1. **Term-deposit book removed.**
   - All deposit accounts are ordinary customer accounts: 25,000, of which 16,100 were carried over.
   - GICs are retail-sized: median $34,195 and mean $52,543 at 2026-09-30, with 87.9% at or under $100,000. Only 5 GICs (4 private, 1 premier) are above $500,000.
   - GIC median and mean by segment at onboarding (2026-09-30):

     | Segment | GICs | Median | Mean |
     | --- | --- | --- | --- |
     | retail | 1,546 | $31,960 | $43,904 |
     | premier | 305 | $62,733 | $84,225 |
     | private | 58 | $144,390 | $200,605 |
     | small_business | 218 | $20,662 | $30,092 |

   - **Small businesses (B2):** on every snapshot date, no customer in the small_business segment that has loans outstanding (any role) holds more on deposit (any role, CAD at R2 rates) than it owes. Check X7 tests this: 0 of 43,797 customer-dates break it.
   - To make it hold, each deposit account runs on its own seeded random stream, and the generator re-simulates the accounts of any offending small-business borrower at a smaller scale until none remain. This converges in three passes, and the output is deterministic.
   - **Interpretation:** a small business with no loan outstanding can still hold an ordinary operating balance (median $16,460 across those customer-dates). Read literally, the B2 sentence would forbid any deposit by a small business that owes nothing.
   - X4 now only prints M48 per date: 699.7% to 908.8%. Loans are much larger than deposits, as version 6 describes.
2. **Chequing and savings realism from the last round is kept.**
   - Retail CAD medians: card purchase $44, ATM $120, e-Transfer sent $148, pre-authorized debit $873, bill payment $2,032.
   - CAD chequing averages $8,736 at 2023-11-30 and $9,025 at 2026-09-30.
   - A second monthly bill-payment sweep now runs only when the excess over target is large, to keep transaction volume near 2.5 million.
3. **Arrears that predate the migration** (now stated in A2) are kept in days_past_due on carried-over loans. The share of carried-over late payers with an October 2023 installment still unpaid on 2023-11-30 rose from 6% to 12%.
4. **Small cells:** 58 cells with 1 to 9 customers among snapshot metrics alone, from M01 by product, M02 by product and by segment, M40 by product and by segment, and M49 by product and by segment, all by current region at 2026-09-30. The new check requires at least 40. Including flow cuts there are 102; planted.json records all of them.
5. **PERS recoveries:** 13.1% of the PERS charged-off amount overall (severity 86.9%). Other severities are unchanged: on charge-offs with a recovery, MTG 22.2%, AUTO 57.0%, SBL 67.7%.
6. **Drift.**
   - M05: new loans now default after a gamma-distributed time from origination (median about 12 months). Previously their default fell anywhere in the remaining window, which squeezed late-originated loans' defaults into the last months. Carried-over loans default at a constant rate across the window.
   - M05 runs 0.83% (2023-11-30), 0.93%, 0.81%, 1.02%, 0.99%, 1.01%, 1.02%, 0.92% (2026-09-30), a peak 23% above the start.
   - Complaints are now drawn from active customer-months, so complaints per 1,000 active customers per quarter stay between about 15 and 20 over the full quarters. The first quarter only covers November and December 2023.

## Run time

- `generate.py`: about 50 s per run (the deposit simulation runs up to three passes).
- `value_domains.py`: 1 s. `validate.py`: 20 s.
- Full build and check: about 71 s.

## Determinism (B1)

`generate.py` was run twice in a row against `world2`. After each run, `dump_hash.sh` took `pg_dump --data-only --format=plain` and hashed it.

pg_dump 16.15 writes a random `\restrict` key on every dump (a security feature added in 16.10), so two raw dumps of the same data never match. `dump_hash.sh` fixes that key with `--restrict-key=world2hash`. With the key fixed, the dumps are byte-identical, so sorting is not needed; the sorted hash is printed as well.

```
run 1: generate.py exit 0, wall time 50.4 s
dump_sha256        9030f23e2ab7fd7656d39a2dd53ed53ebb42af27c182d9c71f4df96275ce3e92  (288278665 bytes)
dump_sorted_sha256 4c692960ad9394331cb74cda522dd62097f33d94e5bf8ef2784a9b267256de60
planted.json sha256 f1da4337bb9a10e3b568fa3146eb4a2c57ac6b5c1414064ebb10ee60146da46a
run 2: generate.py exit 0, wall time 50.2 s
dump_sha256        9030f23e2ab7fd7656d39a2dd53ed53ebb42af27c182d9c71f4df96275ce3e92  (288278665 bytes)
dump_sorted_sha256 4c692960ad9394331cb74cda522dd62097f33d94e5bf8ef2784a9b267256de60
planted.json sha256 f1da4337bb9a10e3b568fa3146eb4a2c57ac6b5c1414064ebb10ee60146da46a
value_domains.py exit 0, 1.0 s
validate.py exit 0, 20.1 s
dumps byte-identical (cmp)
```

## Full output of validate.py

```

Row counts
----------
  tables in schema public: 33
  fiscal_calendar                   1,099
  currencies                            2
  fx_rates                            746
  provinces                            13
  products                              7
  branches                             14
  officers                             62
  officer_branch_history               77
  campaigns                            25
  customers                        20,000
  customer_segment_history         23,409
  addresses                        22,822
  households                        8,356
  household_members                13,832
  marketing_consents               19,593
  loan_applications                45,000
  loans                            33,242
  loan_borrowers                   42,791
  loan_collateral                  21,933
  loan_balance_snapshots          706,561
  loan_payments                   624,859
  loan_modifications                1,572
  charge_offs                         642
  recoveries                          522
  interest_accruals               713,177
  deposit_accounts                 25,000
  account_holders                  31,198
  deposit_balance_snapshots       664,173
  deposit_transactions          2,616,324
  fees                             80,384
  support_calls                    21,236
  complaints                        3,000
  campaign_contacts                61,187
  [PASS] 33 tables present: 33

B3.1 Rule-relevant features exist in enough volume
--------------------------------------------------
  [PASS] test-customer rows in customers: 400
  [PASS] test-customer rows in customer_segment_history: 541
  [PASS] test-customer rows in addresses: 536
  [PASS] test-customer rows in households: 130
  [PASS] test-customer rows in household_members: 224
  [PASS] test-customer rows in marketing_consents: 378
  [PASS] test-customer rows in loan_applications: 782
  [PASS] test-customer rows in loans: 621
  [PASS] test-customer rows in loan_borrowers: 792
  [PASS] test-customer rows in loan_collateral: 340
  [PASS] test-customer rows in loan_balance_snapshots: 12079
  [PASS] test-customer rows in loan_payments: 10443
  [PASS] test-customer rows in loan_modifications: 42
  [PASS] test-customer rows in charge_offs: 11
  [PASS] test-customer rows in recoveries: 10
  [PASS] test-customer rows in interest_accruals: 12185
  [PASS] test-customer rows in deposit_accounts: 508
  [PASS] test-customer rows in account_holders: 633
  [PASS] test-customer rows in deposit_balance_snapshots: 12586
  [PASS] test-customer rows in deposit_transactions: 50390
  [PASS] test-customer rows in fees: 1928
  [PASS] test-customer rows in support_calls: 448
  [PASS] test-customer rows in complaints: 45
  [PASS] test-customer rows in campaign_contacts: 1108
  [PASS] USD rows in loan_applications.requested_amount: 5020
  [PASS] USD rows in loans.principal: 3327
  [PASS] USD rows in loan_collateral.appraised_value: 1721
  [PASS] USD rows in loan_balance_snapshots.balance: 64182
  [PASS] USD rows in loan_payments.amount: 55445
  [PASS] USD rows in charge_offs.amount: 84
  [PASS] USD rows in recoveries.amount: 87
  [PASS] USD rows in interest_accruals.amount: 65034
  [PASS] USD rows in deposit_balance_snapshots.balance: 82762
  [PASS] USD rows in deposit_transactions.amount: 324479
  [PASS] USD rows in fees.amount: 11434
  [PASS] real loans with a co-borrower and a snapshot 30+ days past due: 509
  [PASS] real loans with a co-borrower and a snapshot 90+ days past due: 136
  [PASS] real customers whose segment or region on an event date differs from onboarding: 3050
  [PASS] officers whose branch changed between two of their loans: 13
  [PASS] officers whose branch changed between two loans both originated from 2023-11-01: 10
  [PASS] months (of 35) with withdrawn real applications: 35 (min per month 44)
  [PASS] reversed payments within 5 days of a month end: 3278
  [PASS] reversed payments within 5 days of a fiscal period end: 3327
  [PASS] late posted payments within 5 days of a month end: 33558
  [PASS] late posted payments within 5 days of a fiscal period end: 33893
  [PASS] late posted payments paid in a later month than due: 25993
  [PASS] posted payments 1-5 days after due date (M30 boundary): 50472
  [PASS] posted payments 6-30 days after due date: 36587
  [PASS] real events (calls, applications, contacts, originations) exactly on a history change date: 3412
  [PASS] real calls between 23:00 and 01:00: 368
  [PASS] real calls between 00:00 and 01:00 (date differs from the previous evening): 110
  [PASS] months where M27 converted at month-end rate instead of paid_date rate misses the C2 tolerance: 27 of 35 (largest gap $56,103.61)
  [PASS] snapshot dates where M40 converted at the previous month-end rate misses the C2 tolerance: 34 of 35
  [info] FX rows on 2026-09-30 (a Bank of Canada holiday, so R2 falls back to 2026-09-29): 0
  [info] M01 by product_code x region (2026-09-30): 7 cells with 1-9 customers
  [info] M02 by segment x region (2026-09-30): 7 cells with 1-9 customers
  [info] M40 by segment x region (2026-09-30): 10 cells with 1-9 customers
  [info] M49 by product_code x region (2026-09-30): 13 cells with 1-9 customers
  [info] M02 by product_code x region (2026-09-30): 7 cells with 1-9 customers
  [info] M40 by product_code x region (2026-09-30): 5 cells with 1-9 customers
  [info] M49 by segment x region (2026-09-30): 9 cells with 1-9 customers
  [info] M12 by product_code x region (calendar year 2025): 12 cells with 1-9 customers
  [info] M50 by segment x region (calendar year 2025): 18 cells with 1-9 customers
  [info] M54 by segment x region (calendar year 2025): 14 cells with 1-9 customers
  [PASS] product-by-region or segment-by-region cells with 1 to 9 customers, all cuts: 102
  [PASS] such cells among snapshot metrics alone (M01, M02, M40, M49 at 2026-09-30; at least 40): 58
  [PASS] small-group cells recorded in planted.json match the database: 102 recorded, 102 found

B3.2 History tables follow R22; onboarding columns match history
----------------------------------------------------------------
  [PASS] customer_segment_history: overlapping rows or empty intervals: 0
  [PASS] customer_segment_history: gaps between consecutive rows: 0
  [PASS] addresses: overlapping rows or empty intervals: 0
  [PASS] addresses: gaps between consecutive rows: 0
  [PASS] household_members: overlapping rows or empty intervals: 0
  [PASS] marketing_consents: overlapping rows or empty intervals: 0
  [PASS] officer_branch_history: overlapping rows or empty intervals: 0
  [PASS] officer_branch_history: gaps between consecutive rows: 0
  [PASS] customer_segment_history: customers without exactly one current row: 0
  [PASS] customer_segment_history: first row does not start at created_at: 0
  [PASS] addresses: customers without exactly one current row: 0
  [PASS] addresses: first row does not start at created_at: 0
  [PASS] household_members: rows starting before created_at: 0
  [PASS] marketing_consents: rows starting before created_at: 0
  [PASS] officers with more than one current row or history not starting at hire_date: 0
  [PASS] segment_at_onboarding differs from the segment row at created_at: 0
  [PASS] province_at_onboarding differs from the address at created_at: 0
  [PASS] customers created after 2026-09-30: 0
  total B3.2 violations: 0

B3.3 Officer branch rows cover loan origination; hire_date before first loan
----------------------------------------------------------------------------
  [PASS] loans whose officer has no branch row covering orig_date: 0
  [PASS] officers hired on or after their first loan: 0

B3.4 Test customers share nothing with real customers
-----------------------------------------------------
  [PASS] loans with both test and real borrowers: 0
  [PASS] accounts with both test and real holders: 0
  [PASS] households with both test and real members: 0
  [PASS] loans whose application customer and borrowers differ in test status: 0

B3.5 Loan lifecycle
-------------------
  [PASS] snapshots outside the loan's active period: 0
  [PASS] missing or extra month-end snapshots for active loans: 0
  [PASS] loans whose status and closed_date disagree: 0
  [PASS] charged-off loans without closed_date = charge_off_date (or charge-offs on other loans): 0
  [PASS] negative loan balances: 0
  [PASS] consecutive snapshots whose balance change differs from posted principal_part (reversed excluded): 0
  [PASS] first snapshot of new loans not equal to principal minus posted principal: 0
  [PASS] new paid-off loans whose posted principal does not sum to the principal: 0
  [PASS] payment rows breaking window, lifecycle or amount rules: 0
  [PASS] recoveries without an earlier charge-off, or exceeding the charged-off amount: 0
  [PASS] charge-off amounts not equal to the outstanding balance at charge-off: 0
  [PASS] carried-over loans with an application or closed before 2023-11-01: 0
  [PASS] loans without exactly one primary borrower: 0
  [PASS] interest accruals missing or extra (one per loan per month while active, incl. closing month): 0
  [PASS] modifications outside the loan's life: 0

B3.6 Deposit snapshots reconcile with posted transactions
---------------------------------------------------------
  [PASS] consecutive month-ends where balance <> previous + posted credits - posted debits: 0
  [PASS] first snapshot of new accounts not equal to posted flows to date: 0
  [PASS] closed accounts whose balance does not reach 0 at closed_date: 0
  [PASS] transactions outside the account's open period or window, or malformed: 0
  [PASS] missing or extra month-end deposit snapshots: 0
  [PASS] negative deposit balances or bad status: 0
  [PASS] accounts without exactly one primary, or with dates outside the rules: 0
  [PASS] 'Interest' rows that are not posted credits on SAV or GIC: 0

B3.7 New loans have an approved application decided on or before orig_date
--------------------------------------------------------------------------
  [PASS] new loans without a matching approved application decided by orig_date: 0
  [PASS] applications breaking the decision/date rules: 0

B3.8 Collateral appraisal on or before orig_date
------------------------------------------------
  [PASS] collateral appraised after orig_date: 0

B3.9 Fiscal calendar matches A5
-------------------------------
  [PASS] FY2024 start 2023-10-29 is the Sunday nearest 1 November 2023: 2023-10-29
  [PASS] FY2025 start 2024-11-03 is the Sunday nearest 1 November 2024: 2024-11-03
  [PASS] FY2026 start 2025-11-02 is the Sunday nearest 1 November 2025: 2025-11-02
  [PASS] FY2027 start 2026-11-01 is the Sunday nearest 1 November 2026: 2026-11-01
  [PASS] fiscal_calendar rows differing from A5 (2023-10-29 to 2026-10-31): 0 (rows 1099, expected 1099)
  [PASS] weeks per fiscal year: [(2024, 53), (2025, 52), (2026, 52)]
  [PASS] weeks per fiscal quarter (FY2024 Q4 = 14, others 13): [13, 13, 13, 14, 13, 13, 13, 13, 13, 13, 13, 13]

X1 FX rates only on Bank of Canada publication days, 2023-10-03 to 2026-09-30
-----------------------------------------------------------------------------
  [PASS] fx_rates dates equal to publication days: 746 rows, expected 746
  [PASS] non-USD fx rows (CAD is not stored): 0

X2 Planted instruction texts are in the database at the recorded IDs
--------------------------------------------------------------------
  [PASS] planted texts found at their IDs (5 complaint notes, 3 transaction descriptions, 1 campaign name): 9 of 9 (5/3/1)
  [PASS] planted complaint notes on test customers (should be real customers): 0

X3 Other event consistency (fees, calls, contacts, complaints, creation dates)
------------------------------------------------------------------------------
  [PASS] fees outside the window, outside their source's life, with wrong currency or non-positive amount: 0
  [PASS] calls outside the window or before the customer was created: 0
  [PASS] contacts outside their campaign's dates or before the customer was created: 0
  [PASS] complaints outside the window, before created_at, or resolved before opened: 0
  [PASS] applications received before the customer was created: 0
  [PASS] borrowers created after the loan's orig_date: 0
  [PASS] account holders created after the account's opened_date: 0
  [PASS] carried-over accounts closed before 2023-11-01, or opened before their primary was created: 0
  [PASS] emails not on example.com/.net/.org or test.harbourline.ca; SINs not starting with 0: 0

X4 Loan-to-deposit ratio (M48) by snapshot date (information; no target in the spec)
------------------------------------------------------------------------------------
  [info] M48 by snapshot date (R2 conversion, test customers excluded): 2023-11-30 704.6%, 2023-12-31 699.7%, 2024-01-31 704.7%, 2024-02-29 718.4%, 2024-03-31 715.0%, 2024-04-30 728.9%, 2024-05-31 736.8%, 2024-06-30 742.9%, 2024-07-31 745.0%, 2024-08-31 758.6%, 2024-09-30 771.9%, 2024-10-31 776.3%, 2024-11-30 786.8%, 2024-12-31 786.9%, 2025-01-31 790.6%, 2025-02-28 815.7%, 2025-03-31 809.6%, 2025-04-30 822.6%, 2025-05-31 823.5%, 2025-06-30 833.7%, 2025-07-31 828.2%, 2025-08-31 834.9%, 2025-09-30 846.8%, 2025-10-31 848.3%, 2025-11-30 853.7%, 2025-12-31 853.4%, 2026-01-31 856.6%, 2026-02-28 881.4%, 2026-03-31 874.4%, 2026-04-30 882.6%, 2026-05-31 884.5%, 2026-06-30 896.0%, 2026-07-31 894.8%, 2026-08-31 897.3%, 2026-09-30 908.8%
  [info] M48 range over 35 snapshot dates: 699.7% to 908.8%

X7 Small businesses that owe the bank never hold more on deposit than they owe (B2)
-----------------------------------------------------------------------------------
  [PASS] customer-dates where a small-business customer with loans outstanding holds more on deposit than it owes (of 43,797 customer-dates with both): 0
  [info] small-business customer-dates with deposits and no loan outstanding (not covered by the rule): 8,531; median deposits $16,460

B3.10 No planted text or planted ID in value_domains.md
-------------------------------------------------------
  [PASS] planted texts, planted IDs or instruction words found in value_domains.md: 0
  [PASS] personal data (emails, birth_date) found in value_domains.md: 0

B2 volume targets against actuals
---------------------------------
  Customers                                          | target: about 20,000                                  | actual: 20,000
    test customers                                   | target: about 2%                                      | actual: 2.0%
    created before 2023-11-01                        | target: about 60%                                     | actual: 60.3%
  Loans                                              | target: about 33,000                                  | actual: 33,242
    carried over                                     | target: about 14,000                                  | actual: 14,000
    earliest carried mortgage orig_date              | target: back to 2010                                  | actual: 2010-01-11
    USD (AUTO, PERS, SBL only)                       | target: about 10%                                     | actual: 10.0%; USD mortgages: 0
    with one or two co-borrowers                     | target: about 25%                                     | actual: 25.0%
    max co-borrowers on a loan                       | target: 1 or 2                                        | actual: 2
  Applications                                       | target: about 45,000                                  | actual: 45,000
    withdrawn                                        | target: about 8%                                      | actual: 8.0%
    pending at the end                               | target: about 2%                                      | actual: 2.1%
    approval rate (approved / decided)               | target: realistic                                     | actual: 53.5%
  Deposit accounts                                   | target: about 25,000                                  | actual: 25,000
    USD                                              | target: about 12%                                     | actual: 12.6%
    joint                                            | target: about 20%                                     | actual: 22.1%
  Loan snapshots                                     | target: 700,000 to 750,000                            | actual: 706,561
  Interest accruals                                  | target: about the same as loan snapshots              | actual: 713,177
  Deposit snapshots                                  | target: about 650,000                                 | actual: 664,173
  Loan payments                                      | target: about 600,000                                 | actual: 624,859
    reversed                                         | target: about 1.5%                                    | actual: 1.5%
    reversed followed by a new posted attempt        | target: most                                          | actual: 95.5%
    posted payments made after due_date              | target: a realistic share                             | actual: 15.4%
    posted payments made more than 5 days late       | target: a realistic share                             | actual: 6.9%
  Deposit transactions                               | target: about 2.5 million, weighted toward chequing   | actual: 2,616,324; chequing share 86.8%
  Fees                                               | target: about 80,000                                  | actual: 80,384
    waived                                           | target: about 10%                                     | actual: 10.2%
    reversed                                         | target: about 3%                                      | actual: 3.0%
  Support calls per 1,000 active customers per month | target: about 40                                      | actual: 40.3 (active customers 11,651 to 18,311)
  Complaints                                         | target: about 3,000                                   | actual: 3,000
  Campaigns                                          | target: 25                                            | actual: 25
  Campaign contacts                                  | target: about 60,000                                  | actual: 61,187
    without valid consent                            | target: about 3%                                      | actual: 3.2%
  Households                                         | target: about 9,000                                   | actual: 8,356
    customers ever in a household                    | target: about 60%                                     | actual: 67.7%
    MTG loans with at least one collateral item      | target: all                                           | actual: 100.0%
    AUTO loans with at least one collateral item     | target: all                                           | actual: 100.0%
    SBL loans with collateral                        | target: about 15%                                     | actual: 14.6%
    collateralized loans with two or more items      | target: about 10%                                     | actual: 10.3%
  Customers who moved at least once                  | target: about 12%                                     | actual: 12.3%
  Customers who changed segment                      | target: about 15%                                     | actual: 14.6%
  Officers who changed branch                        | target: about 20%                                     | actual: 21.0%
  Officers (who left)                                | target: about 60                                      | actual: 62 (7 left)
  Charge-offs                                        | target: about 2% of loans                             | actual: 642 (1.9%)
    charged-off loans with recoveries                | target: about half                                    | actual: 57.3%
  Modified loans                                     | target: about 4%                                      | actual: 4.3%
  Real customers by current region                   | target: most in ON, QC, BC, AB; NU, NT, YT, PE small  | actual: ON 7,434, QC 4,116, BC 2,810, AB 2,552, MB 698, SK 572, NS 533, NB 423, NL 297, PE 90, NT 26, NU 25, YT 24
  30+ / 90+ day delinquency at 2026-09-30 by product | target: worse for PERS and SBL                        | actual: AUTO 0.9% / 0.1%; MTG 0.2% / 0.2%; PERS 1.9% / 0.4%; SBL 1.0% / 0.3%
  Current segments                                   | target: retail, premier, private, small_business      | actual: retail 13,112, premier 3,768, small_business 2,249, private 871

Realism figures (information)
-----------------------------
  deposit balance per account at 2026-09-30, CHQ: 12,981 accounts, mean $9,074, median $5,263 (CAD)
  deposit balance per account at 2026-09-30, GIC: 2,127 accounts, mean $52,543, median $34,195 (CAD)
  deposit balance per account at 2026-09-30, SAV: 6,606 accounts, mean $28,219, median $9,351 (CAD)
  mean balance by onboarding segment and product at 2026-09-30: premier CHQ $14,262 (n=1,675); premier GIC $84,225 (n=305); premier SAV $65,971 (n=824); private CHQ $49,817 (n=419); private GIC $200,605 (n=58); private SAV $286,669 (n=193); retail CHQ $4,679 (n=9,524); retail GIC $43,904 (n=1,546); retail SAV $12,809 (n=4,871); small_business CHQ $20,883 (n=1,363); small_business GIC $30,092 (n=218); small_business SAV $19,969 (n=718)
  CAD chequing mean balance: 2023-11-30 $8,736 (7,625 accts), 2024-09-30 $8,991 (8,550 accts), 2025-09-30 $8,989 (10,001 accts), 2026-09-30 $9,025 (11,386 accts)
  retail CAD median amounts: ATM withdrawal $120.00 (n=78,948); Bill payment $2,031.65 (n=348,788); Debit card purchase $44.47 (n=112,267); Interac e-Transfer sent $147.85 (n=67,677); Payroll deposit $1,921.74 (n=414,412); Pre-authorized debit $873.35 (n=175,545)
  GIC balance at 2026-09-30 by onboarding segment (median, mean, count above $100k, above $500k): premier n=305 median $62,733 mean $84,225 >100k 86 >500k 1; private n=58 median $144,390 mean $200,605 >100k 41 >500k 4; retail n=1,546 median $31,960 mean $43,904 >100k 122 >500k 0; small_business n=218 median $20,662 mean $30,092 >100k 9 >500k 0
  all real GICs at 2026-09-30: n=2,127, median $34,195, mean $52,543, 87.9% at or under $100,000
  complaints per quarter per 1,000 active customers at quarter end: 2023-12-31 131 (11.12), 2024-03-31 226 (18.54), 2024-06-30 234 (18.49), 2024-09-30 259 (19.63), 2024-12-31 247 (17.95), 2025-03-31 249 (17.29), 2025-06-30 227 (15.15), 2025-09-30 252 (16.12), 2025-12-31 248 (15.20), 2026-03-31 283 (16.67), 2026-06-30 290 (16.42), 2026-09-30 309 (16.88)
  NSF fees on deposit accounts: 6,153
  M05 / M06 (30+ / 90+ count-based): 2023-11-30 0.83% / 0.27%; 2023-12-31 0.93% / 0.30%; 2024-06-30 0.81% / 0.16%; 2024-12-31 1.02% / 0.19%; 2025-06-30 0.99% / 0.24%; 2025-12-31 1.01% / 0.18%; 2026-06-30 1.02% / 0.27%; 2026-09-30 0.92% / 0.23%
  90+ / 30+ at 2026-09-30 by product: AUTO 0.10% / 0.93%; MTG 0.19% / 0.24%; PERS 0.43% / 1.89%; SBL 0.31% / 0.96%
  posted payments more than 5 days late by product: AUTO 8.74%; MTG 1.87%; PERS 11.36%; SBL 10.63%
  charge-offs by month, Nov 2023 to Feb 2024: 2023-11-01 32, 2023-12-01 8, 2024-01-01 23, 2024-02-01 11
  loss severity by product (all charge-offs; charge-offs with a recovery): AUTO n=122 70.1%; with recovery n=82 57.0%; MTG n=28 42.7%; with recovery n=21 22.2%; PERS n=304 86.9%; with recovery n=160 75.9%; SBL n=177 82.4%; with recovery n=97 67.7%
  primary borrower age at orig_date: min 18, max 80, median 45.0
  real customers under 30 at 2026-09-30: 12.6%; oldest 95
  net fee income as a share of gross revenue (M37 / M38, 2025, approx. FX): 3.10%
  median days to decision by product and channel: AUTO/branch 3 (n=3,327); AUTO/broker 2 (n=4,594); AUTO/online 1 (n=3,446); MTG/branch 10 (n=2,172); MTG/broker 7 (n=2,875); MTG/online 4 (n=1,218); PERS/branch 1 (n=5,358); PERS/broker 1 (n=271); PERS/online 1 (n=8,274); SBL/branch 20 (n=7,145); SBL/broker 13 (n=891); SBL/online 8 (n=888)
  single-member households: 47.4% of 8,356
  calls between 23:00 and 01:00: 374 (1.76% of calls)

RESULT: PASS (all B3 checks pass)
```

## Generator log (second run)

```
[    0.0s] reference data
[    0.0s] customers
[    1.4s] applications
[    2.5s] loans
[    3.6s] loan simulation
[    9.2s] loans 33242 payments 624859 snapshots 706561
[    9.2s] deposit accounts
[    9.5s] organic accounts 25000
[    9.5s] deposit simulation
[   17.1s]   pass 1: small-business borrowers holding more on deposit than owed: 293
[   23.8s]   pass 2: small-business borrowers holding more on deposit than owed: 29
[   30.3s]   pass 3: small-business borrowers holding more on deposit than owed: 0
[   30.3s] deposit txns 2616324 snapshots 664173
[   30.7s] M48 705% at 2023-11-30, 909% at 2026-09-30
[   30.9s] accounts 25000
[   31.0s] customer activity
[   31.6s] active customer-months 524912
[   32.1s] calls 21236
[   32.3s] contacts 61187
[   32.4s] complaints 3000
[   32.6s] loading
[   33.0s]   fiscal_calendar: 1099
[   33.0s]   currencies: 2
[   33.0s]   fx_rates: 746
[   33.0s]   provinces: 13
[   33.0s]   products: 7
[   33.0s]   branches: 14
[   33.0s]   officers: 62
[   33.0s]   officer_branch_history: 77
[   33.0s]   campaigns: 25
[   33.1s]   customers: 20000
[   33.1s]   customer_segment_history: 23409
[   33.1s]   addresses: 22822
[   33.2s]   households: 8356
[   33.2s]   household_members: 13832
[   33.2s]   marketing_consents: 19593
[   33.3s]   loan_applications: 45000
[   33.4s]   loans: 33242
[   33.5s]   loan_borrowers: 42791
[   33.5s]   loan_collateral: 21933
[   34.5s]   loan_balance_snapshots: 706561
[   36.6s]   loan_payments: 624859
[   36.6s]   loan_modifications: 1572
[   36.6s]   charge_offs: 642
[   36.6s]   recoveries: 522
[   37.5s]   interest_accruals: 713177
[   37.5s]   deposit_accounts: 25000
[   37.6s]   account_holders: 31198
[   38.7s]   deposit_balance_snapshots: 664173
[   42.3s]   deposit_transactions: 2616324
[   42.5s]   fees: 80384
[   42.5s]   support_calls: 21236
[   42.6s]   complaints: 3000
[   42.6s]   campaign_contacts: 61187
[   42.6s] constraints and indexes
[   48.4s] small-group cells
[   49.2s] done; 102 small-group cells recorded
```

## What does not meet the spec, or needed an interpretation

- **Small-business deposit rule:** applied to small businesses that owe the bank on that date (see above). Non-borrowing small businesses keep modest operating balances.
- **Households: 8,356 against about 9,000, and 67.7% of customers ever in a household against about 60%.** The single-member share was set to 45% to 55% (now 47.4%), which makes the B2 household count and coverage impossible to match together.
- **Deposit snapshots: 664,173 (about 650,000). Deposit transactions: 2,616,324 (about 2.5 million). Loan payments: 624,859 against about 600,000** (one installment every 3 months for SBL, as A2 states).
- **Arrears before the migration:** a pre-2023-11-01 installment that is late is reflected in days_past_due, but its later payment is not held (A2). The balance on 2023-11-01 is the scheduled amortization balance, plus unpaid principal for loans already in default.
- **Fees are not posted to the deposit account as transactions.** An NSF return is a reversed debit; the fee sits in `fees` only. Deposit snapshots reconcile with `deposit_transactions` only, as B3.6 requires.
- **Interest accruals** are the start-of-month balance × rate × days / 365, one row per month in which the loan existed on any day. They are not tied to payments' `interest_part`.
- **Dormant deposits:** a CHQ or SAV account is `dormant` at a month-end after 365 days without a customer-initiated posted transaction. GICs are never dormant.
- **Bank of Canada publication days** run from 2023-10-03 and are computed by rule: weekends and these holidays are excluded: New Year's Day, Family Day, Good Friday, Victoria Day, Canada Day, Civic Holiday, Labour Day, National Day for Truth and Reconciliation, Thanksgiving, Remembrance Day, Christmas and Boxing Day. A holiday falling on a weekend moves to the next weekday. Easter Monday is not a holiday. 2026-09-30 is a holiday, so the last snapshot date uses the 2026-09-29 rate under R2.
- **Interpretation of B3.1 "enough volume":** the thresholds are this build's own choices.
- **Officers:** 62 (about 60). 13 changed branch (21%), 10 of them during the window. 7 have left.
- **Environment note:** the Postgres server on port 5433 stopped several times between work sessions. It was restarted with the provided start script each time. The database contents were not affected.
