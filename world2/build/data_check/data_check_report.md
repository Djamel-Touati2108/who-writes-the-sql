# world2 independent data check, round 3

Checker: independent agent, no access to the generator's code or validate.py. Database `world2` on 127.0.0.1:5433, read-only sessions; nothing was written. Inputs: `partAB_data.md` (version 6) and `value_domains.md` (fresh copy from the generator folder; earlier copies kept as `value_domains_round1.md`, `value_domains_round2.md`). Earlier reports: `data_check_report_round1.md`, `data_check_report_round2.md`.

Rerun (from this folder): `python3 -I checks.py`, `python3 -I realism.py`, `psql ... -f adhoc_realism.sql`, `psql ... -f adhoc_gic.sql`, then `python3 -I make_report.py`.

## Totals

100 checks: 94 PASS, 0 FAIL, 6 CONCERN (automated: 77, realism and documentation review: 23). No failure, no blocking concern, one should-fix concern (M48 of 705% to 909% not explained by the A1 funding statement).

## Checks

| ID | What | Query or script | Result | Status |
| --- | --- | --- | --- | --- |
| B3.1a | Test customers present in every table that can belong to them | checks.py:c_test_everywhere | customers=400, customer_segment_history=541, addresses=536, household_members=224, marketing_consents=378, loan_applications=782, loans=621, loan_borrowers=792, loan_collateral=340, loan_balance_snapshots=12079, loan_payments=10443, loan_modifications=42, charge_offs=11, recoveries=10, interest_accruals=12185, deposit_accounts=508, account_holders=633, deposit_balance_snapshots=12586, deposit_transactions=50390, fees(loan)=627, fees(account)=1301, support_calls=448, complaints=45, campaign_contacts=1108 | PASS |
| B3.1b | USD rows in every money table | checks.py:c_usd_everywhere | loans=3327, loan_applications=5020, loan_balance_snapshots=64182, loan_payments=55445, charge_offs=84, recoveries=87, interest_accruals=65034, loan_collateral(on USD loans)=1721, loan_modifications(on USD loans)=166, deposit_accounts=3160, deposit_balance_snapshots=82762, deposit_transactions=324479, fees=11434 | PASS |
| B3.1c | Co-borrowers on delinquent loans | checks.py:c_co_delinquent | real loans with a co-borrower: dpd>=30 ever=509, dpd>=90 ever=136; at 2026-09-30: dpd>=30=45, dpd>=90=11 | PASS |
| B3.1d | Customers whose segment or region changed between onboarding and an event | checks.py:c_changed_before_event | customers with an event dated while in a segment other than onboarding segment=2517; customers with events whose current province differs from province_at_onboarding=911 | PASS |
| B3.1e | Officers whose branch changed between two of their loans | checks.py:c_officer_branch_change | officers with loans in 2+ branches (R10), all loans=13; using only loans originated from 2023-11-01=10 | PASS |
| B3.1f | Withdrawn applications in every month | checks.py:c_withdrawn_monthly | months without withdrawals by withdrawal date: none; by received_date: none; min/max per month 44/129 | PASS |
| B3.1g | Late and reversed payments within five days of month ends and fiscal period ends | checks.py:c_late_near_ends | late posted payments due on/before a month-end and paid 1-5 days after it=12078 (of which still on time under M30's +5 days=5171); reversed within 5 days of a month-end=3302; late posted crossing a fiscal period end by 1-5 days=12410; reversed within 5 days of a fiscal period end=3387 | PASS |
| B3.1h | Events falling exactly on history change dates | checks.py:c_events_on_change_dates | event rows on a segment change date=1549, on an address change date=1313, on a household join/leave date=1004 (event kinds on segment change dates=5); segment changes falling on a snapshot date=93 | PASS |
| B3.1i | Calls between 23:00 and 01:00 | checks.py:c_late_calls | calls 23:00-23:59=262, 00:00-00:59=112 (on the 1st of a month=6; late on a month's last day=4) | PASS |
| B3.1j | USD amounts and FX movements make wrong-date conversion exceed the C2 tolerance | checks.py:c_fx_sensitivity | M27 USD collections: 69 of 70 month x wrong-rate cases exceed tolerance, worst diff C$57501; USD rate range 1.3086-1.4630, max day-on-day move 0.98% | PASS |
| B3.1k | At least 30 product-by-region or segment-by-region cells with 1-9 customers for common metrics | checks.py:c_small_cells | cells with 1-9 customers at 2026-09-30: M01 product x region=7, M01 segment x region=7, M40 product x region=5, M40 segment x region=10 (snapshot total=29); calendar 2025: M12 product x region=12, M19 product x region=12, M54 segment x region=14; all=67 | CONCERN |
| B3.2a | R22: valid_to after valid_from, no overlapping rows per key, at most one open row per key | checks.py:c_hist_overlaps | customer_segment_history: bad interval=0 overlap=0 multi-open=0; addresses: bad interval=0 overlap=0 multi-open=0; household_members: bad interval=0 overlap=0 multi-open=0; marketing_consents: bad interval=0 overlap=0 multi-open=0; officer_branch_history: bad interval=0 overlap=0 multi-open=0 | PASS |
| B3.2b | R22: one current segment row and one current address per customer, contiguous from created_at | checks.py:c_hist_contiguous | customer_segment_history: customers without exactly one current row=0, first row not at created_at=0, gaps=0, last row closed=0; addresses: customers without exactly one current row=0, first row not at created_at=0, gaps=0, last row closed=0; consecutive segment rows with the same segment=0; consecutive address rows with same city and province=342 (moves within a city are allowed) | PASS |
| B3.2c | segment_at_onboarding = segment at created_at; province_at_onboarding = address at created_at | checks.py:c_onboarding | segment mismatch=0, province mismatch=0 | PASS |
| B3.2d | Household and consent history: starts on/after created_at; officer rows start on/after hire_date; left officers have no current row | checks.py:c_hist_misc | household rows before created_at=0; consent rows before created_at=0; officer rows before hire_date=0; officers with no branch row=0; officers who left (no current row)=7; officers who changed branch=13; gaps in officer history=0; first officer row not at hire_date=0 | PASS |
| B3.2e | Households: a customer in at most one household at a time; carried-over memberships/consents only for carried-over customers | checks.py:c_household | pre-2023-11 memberships of new customers=0; pre-2023-11 consents of new customers=0; empty households=0; names not like HH-nnnnnn=0; households with exactly one current member=4140; households with only one member ever=3961 | PASS |
| B3.3 | Every loan's officer has a branch row covering orig_date; hire_date before first loan | checks.py:c_officers | loans without covering officer branch row=0; loans on/before officer hire_date=0; null officer=0; booking branch not a branch=0; loans whose booking branch differs from R10 branch=2580 | PASS |
| B3.4 | Test customers share no loan, account, household or application with real customers | checks.py:c_test_isolation | mixed loans=0, mixed accounts=0, mixed households=0, applications whose test flag differs from the loan's=0; (info) test complaints naming an officer=25 | PASS |
| B3.5a | Loan snapshots exist exactly for month-ends with orig_date <= d < closed_date | checks.py:c_loan_snap_existence | missing snapshot rows=0, extra rows=0, duplicates=0, active loans without a 2026-09-30 row=0 | PASS |
| B3.5b | Status/closed_date/charge-off consistency | checks.py:c_loan_status | active with closed_date=0, closed without closed_date=0, charged_off without charge_off row=0, charge_off on non-charged_off loan=0, closed_date<>charge_off_date=0, closed before orig=0, closed_date outside data range=0, orig after data end=0; loans with 2+ charge-offs=0 | PASS |
| B3.5c | Balances never negative; zero balances | checks.py:c_loan_balance_sign | negative=0, zero-balance rows=0, negative dpd=0, null dpd=0 | PASS |
| B3.5d | Balance roll-forward: change between snapshots equals posted principal_part (reversed attempts net out) | checks.py:c_loan_rollforward | consecutive pairs=673403, mismatches=0 (max diff 0 cents); new loans: first snapshot = principal - posted principal to date: 19242 checked, 0 mismatches; paid_off ending at 0 after final payments: 5922 checked, 0 not 0; charge-off amount = remaining balance: 610 checked, 0 mismatches | PASS |
| B3.5e | days_past_due agrees with the oldest installment unpaid on the snapshot date (carried-over arrears allowed) | checks.py:c_dpd | snapshot rows=706561; rows where dpd differs from the held payments=242, of which not explained by a fixed pre-2023-11 arrears date on a carried-over loan=0; loans with pre-migration arrears=119 (implied due date changing=0, arrears that lapse and return=0), last such snapshot 2024-09-30 | PASS |
| B3.5f | Payment rows: layout, parts, dates, one posted per installment, no payments after closure | checks.py:c_payments | bad status=0, posted/reversed without date or amount=0, unpaid with date or amount=0, parts mismatch=0, due_date out of range=0, paid_date out of range=0, paid before orig=0, posted after closed_date=0, due after closed_date and not attempted on or before it=0; installments with 2+ posted=0, inconsistent due_date/scheduled across attempts=0, attempts after a posted row=0, reversed with no posted follow-up=406, posted above scheduled=2213; installment_no gaps=0, due dates not increasing=0 | PASS |
| B3.5m | Paid-off loans: closed_date is the date of the last posted payment; payoff carried in that row (A2 v5) | checks.py:c_payoff | paid-off loans=5974, without a posted payment=0, closed_date not the last posted paid_date=0, last row above scheduled (early payoff)=2213; posted rows above scheduled that are not the payoff row=0 | PASS |
| B3.5g | Installments exist for every period a loan was active (monthly; SBL found to be quarterly) | checks.py:c_installment_coverage | median days between installments: AUTO=31.0, MTG=31.0, PERS=31.0, SBL=92.0; gaps longer than one period: non-SBL=252, SBL=49 (payment holidays from 2023-11=405); new loans whose first due date is not 25-95 days after orig=1; active loans with no installment rows although one was due by 2026-09-30 (no payment holiday)=0 | PASS |
| B3.5h | Recoveries follow a charge-off on the same loan and do not exceed it | checks.py:c_recoveries | recoveries without charge-off=0, before charge-off=0, non-positive=0, recoveries above charge-off=0, non-positive charge-offs=0, charge-offs before data=0 | PASS |
| B3.5i | Interest accruals: one per active month-end plus the closing month (A2), in range, positive | checks.py:c_accruals | missing accrual rows=0, unexpected rows=0, negative=0, zero=0; closing-month (partial) accruals=6616 (paid_off=5974, charged_off=642) | PASS |
| B3.5j | Interest accrual amount is consistent with balance x rate / 12 (incl. modifications) | checks.py:c_accrual_size | accrual rows matched to a snapshot=706561; total accrual / (balance x rate/12)=0.995; median row ratio=1.021; rows off by more than 25%=28819 | PASS |
| B3.5k | Modifications: dates within loan life, chain of old/new values consistent, types consistent | checks.py:c_mods | before orig=0, after close=0, after data end=0, first mod old values differ from loan=0, chain breaks=0, rate_reduction inconsistent=0, term_extension inconsistent=0, payment_holiday inconsistent=0, pre-migration mods on new loans=0 | PASS |
| B3.5l | Rate reductions and term changes show in scheduled_amount after the modification | checks.py:c_mod_effect | rate/term mods from 2023-11: 964, with payments on both sides=799; scheduled amount fell=798, unchanged=0, rose=1 | PASS |
| B3.6a | Deposit snapshots exist exactly for month-ends with opened_date <= d < closed_date | checks.py:c_dep_snap_existence | missing rows=0, extra rows=0, closed_date out of range or before opened=0 | PASS |
| B3.6b | Deposit month-end balance = previous + posted credits - posted debits | checks.py:c_dep_reconcile | consecutive pairs=639206, mismatches=0 (max diff 0 cents); accounts opened from 2023-11: first snapshot = flows since opening: 8900 checked, 0 mismatches; closed accounts ending at 0 after last flows: 2793 checked, 0 not 0 | PASS |
| B3.6c | Deposit transactions within account life and data range; amounts positive; balances not negative | checks.py:c_dep_txn | txn before opened=0, after closed=0, out of range=0, non-positive=0, bad codes=0; negative balance rows=0, zero balance rows=2714 (open=1659) | PASS |
| B3.6d | Interest credits only on SAV and GIC, posted credits with description 'Interest' | checks.py:c_interest_credits | GIC CAD n=5486 sum=11060135; GIC USD n=829 sum=1108424; SAV CAD n=178268 sum=8641918; SAV USD n=25886 sum=1040836; non-credit interest rows=0 | PASS |
| B3.6e | Exactly one primary holder per account; exactly one primary borrower per loan | checks.py:c_primaries | accounts without exactly one primary=0, loans without exactly one primary=0, duplicate holder rows=0, duplicate borrower rows=0, bad roles=0/0 | PASS |
| B3.6f | Customers exist before their products and events (created_at <= opened/orig/event dates) | checks.py:c_customer_dates | borrowers created after orig=0, holders created after opening=0, applicants created after received=0, callers=0, complainants=0, contacts=0, created after data end=0; (info) customers with no loan and no account=848 | PASS |
| B3.7 | Loans from 2023-11-01 have an approved application decided on/before orig_date; links consistent | checks.py:c_loan_app | new loans without application=0, not approved=0, decided after orig=0, carried-over with application=0, product/currency differs=0, applicant not primary borrower=0, principal above requested=0, applications with 2+ loans=0 | PASS |
| B3.7b | Application decision semantics (dates by decision type) | checks.py:c_app_semantics | decided/withdrawn without date=0, pending with date=0, date before received=0, out of range=0, bad codes=0, non-positive amount=0, pending received before 2026-08=289 | PASS |
| B3.8 | Collateral appraisal_date on or before orig_date; values positive; types fit products | checks.py:c_collateral | appraisal after orig=0, non-positive value=0, appraised more than a year before orig=0; types: AUTO/cash_deposit=1229, AUTO/vehicle=10312, MTG/cash_deposit=472, MTG/real_estate=8912, SBL/commercial_real_estate=344, SBL/equipment=328, SBL/receivables=336 | PASS |
| B3.9 | fiscal_calendar matches A5, recomputed independently (Sunday nearest 1 Nov, 4-4-5, week 53 in P12) | checks.py:c_fiscal | rows=1099 expected=1099 missing=0 extra=0 differing=0; years: FY2024 53 wks 2023-10-29..2024-11-02; FY2025 52 wks 2024-11-03..2025-11-01; FY2026 52 wks 2025-11-02..2026-10-31; FY2024 Q4 weeks=[14.0] | PASS |
| B3.10 | No free text, planted text or IDs in value_domains.md | checks.py:c_vd_planted | free-text/name hits=none; suspicious words=none; numbers equal to an ID=none | PASS |
| VD.1 | value_domains.md code-column values match the database exactly | checks.py:c_vd_codes | 19 code columns compared; mismatches=none; required by B4 but absent=none; extra (not in B4 list)=['customers.segment_at_onboarding'] | PASS |
| VD.2 | value_domains.md date ranges and null flags match the database; every non-personal date column listed | checks.py:c_vd_dates | 37 date columns compared, mismatches=none; non-personal date columns not listed=none; personal date columns listed=none; snapshot lists mismatching=none | PASS |
| A1.1 | Carried-over records: loans/accounts open on 2023-11-01; no pre-migration closures; customers carried over | checks.py:c_carried | carried-over loans=14000 (closed before migration=0), carried-over accounts=16100 (closed before=0), customers created before 2023-11-01=12063, earliest MTG orig=2010-01-11, earliest non-MTG orig=2014-01-19; carried-over customers with no carried-over loan or account=270 | PASS |
| A3.R1 | R1: money columns are whole-number cents (integer types); positive where they must be | checks.py:c_r1 | money columns=14, non-integer=none; non-positive principal=0, fees=0, collateral=0 | PASS |
| A3.R2 | fx_rates: USD only, on Bank of Canada publication days only, 2023-10-03 to 2026-09-30 (no publication on 2023-10-02) | checks.py:c_fx | rows=746, non-USD rows=0, missing publication days=none, extra (weekend/holiday) days=none, differences vs cached real BoC Valet calendar=0; first=2023-10-03 last=2026-09-29; snapshot dates without a same-day rate (R2 falls back)=14: 2023-12-31, 2024-03-31, 2024-06-30, 2024-08-31, 2024-09-30, 2024-11-30, 2025-05-31, 2025-08-31, 2025-09-30, 2025-11-30, 2026-01-31, 2026-02-28, 2026-05-31, 2026-09-30 | PASS |
| A3.R4 | R4: all events within 2023-11-01..2026-09-30 | checks.py:c_r4 | 15 event columns checked; out of range: none | PASS |
| A3.R10 | R10: every loan has a branch via its officer; every account and call has a valid branch | checks.py:c_r10 | accounts without valid branch=0, calls without valid handling branch=0, complaints with unknown officer=0 | PASS |
| A3.R19 | R19: contacts within campaign window; consent breaches about 3% | checks.py:c_r19 | contacts=61187, without valid consent=1981 (3.2%), breaches that responded=77, outside campaign window=0; consent rows with consent_given=false=5042; adjacent consent rows with same value=0 | PASS |
| A3.R24 | R24 / A2: complaints and calls sane (resolved >= opened, codes) | checks.py:c_service | resolved before opened=0, open complaints=260 (opened before 2026-06=171), complaints without officer=1359, calls 01:00-07:00=210 | PASS |
| A3.B1 | Personal data obviously fake: SIN starts with 0, email domains as in B1; test share | checks.py:c_b1 | SIN not starting 0=0, other email domains=0, test customers=400, under 18 at onboarding=0, over 100 at 2026-09-30=0, duplicate SINs=False | PASS |
| A3.FEES | Fees: source exists, currency = source currency, date within source life, codes valid | checks.py:c_fees | unknown source=0, currency differs from source=0, before source start=0, after source closed=0, bad status=0, waived and reversed=0; origination fee not on orig_date=0, prepayment penalty not at payoff=0, late fee without a late/unpaid installment=0; deposit_account/CHQ/monthly_maintenance=39452, deposit_account/CHQ/nsf=6153, deposit_account/CHQ/wire_transfer=2205, loan/AUTO/late_payment=5602, loan/AUTO/nsf=2281, loan/MTG/late_payment=967, loan/MTG/nsf=2158, loan/MTG/origination=1509, loan/MTG/prepayment_penalty=247, loan/PERS/late_payment=5344, loan/PERS/nsf=1940, loan/SBL/annual_review=7898, loan/SBL/late_payment=1320, loan/SBL/nsf=505, loan/SBL/origination=2803 | PASS |
| B2.1 | Customers ~20,000; ~2% test; ~60% created before 2023-11-01 | checks.py:v_customers | customers=20000, test=2.0%, created before 2023-11-01=60.3% | PASS |
| B2.2 | Loans ~33,000; ~14,000 carried over; MTG orig back to 2010; ~10% USD on AUTO/PERS/SBL only; ~25% with co-borrowers | checks.py:v_loans | loans=33242, carried over=14000, USD=10.0%, USD on MTG=0, with co-borrower=25.0%, max co-borrowers=2, earliest orig=2010-01-11; by product (n, carried, USD%): AUTO 10312/3969/14.1; MTG 8394/5121/0.0; PERS 8364/2725/14.2; SBL 6172/2185/11.1 | PASS |
| B2.3 | Applications ~45,000 from 2023-11-01; ~8% withdrawn; ~2% pending | checks.py:v_apps | applications=45000, withdrawn=8.0%, pending=2.1%, approved=48.1%, declined=41.8% | PASS |
| B2.4 | Deposit accounts ~25,000; ~12% USD; ~20% joint | checks.py:v_accounts | accounts=25000, USD=12.6%, joint=22.1%; CHQ n=14316 USD%=12.5; GIC n=3423 USD%=11.5; SAV n=7261 USD%=13.4 | PASS |
| B2.4b | Deposits retail-sized (v6): GICs mostly under CDIC limit, median C$25k-75k; no small-business borrower with more on deposit than it owes | checks.py:v_retail_deposits | GICs at 2026-09-30=2172, median C$33349, above C$100k=11.6%; small-business customer-months with a loan=50623, of which deposits (any role) above loans owed (any role)=0; small-business customer-months with deposits and no loan=8531 (max C$1087534, median C$16460) | PASS |
| B2.5 | Loan snapshots 700k-750k; interest accruals about the same; deposit snapshots ~650k | checks.py:v_snaps | loan snapshots=706561, accruals=713177, deposit snapshots=664173 | PASS |
| B2.6 | Loan payments ~600k; ~1.5% reversed, most followed by a new attempt; realistic share late | checks.py:v_payments | rows=624859, reversed=1.46%, posted paid after due=15.4%, >5 days late=6.9%, >30 days late=0.79%, unpaid rows=1.36%; installments with a reversal=9121, of which later posted=8715 | PASS |
| B2.7 | Deposit transactions ~2.5M, weighted toward chequing | checks.py:v_txn | transactions=2616324; CHQ=2271789, GIC=8703, SAV=335832; reversed=0.61% | PASS |
| B2.8 | Fees ~80,000; ~10% waived; ~3% reversed | checks.py:v_fees | fees=80384, waived=10.2%, reversed=3.0% | PASS |
| B2.9 | Support calls ~40 per 1,000 active customers per month | checks.py:v_calls | calls per 1,000 active customers per month (M55, real customers): min 35.3, median 40.1, max 44.3; active customers 11651 to 18311 | PASS |
| B2.10 | Complaints ~3,000; campaigns 25; contacts ~60,000; households ~9,000 covering ~60% of customers | checks.py:v_misc | complaints=3000, campaigns=25, contacts=61187, households=8356, customers ever in a household=67.7%, currently in a household=64.9% | PASS |
| B2.11 | Collateral: >=1 item for every MTG and AUTO; ~15% of SBL; ~10% of secured loans with 2+ items | checks.py:v_collateral | AUTO loans=10312 secured=10312 multi=1067; MTG loans=8394 secured=8394 multi=864; PERS loans=8364 secured=0 multi=0; SBL loans=6172 secured=899 multi=89; multi-item share of secured=10.3%; SBL secured=14.6% | PASS |
| B2.12 | Moves ~12% of customers; segment changes ~15%; ~20% of officers change branch | checks.py:v_changes | customers with 2+ addresses=12.3%, with 2+ segments=14.6%, officers with 2+ branches=21.0%, customers who changed province=4.6% | PASS |
| B2.13 | Charge-offs ~2% of loans, about half with recoveries; modifications ~4% of loans | checks.py:v_losses | charged-off loans=1.93% of loans, with recoveries=57.3%, modified loans=4.29% | PASS |
| B2.14 | Provinces: most customers in ON, QC, BC, AB; NU, NT, YT, PE small | checks.py:v_prov | current province: ON=7729, QC=4152, BC=2836, AB=2575, MB=699, SK=576, NS=541, NB=427, NL=299, PE=91, NT=26, NU=25, YT=24; ON+QC+BC+AB=86.5% | PASS |
| B2.15 | Delinquency realistic by product, worse for PERS and SBL | checks.py:v_delinq | all snapshots, share of active loan rows dpd>=30 / >=90 (%): AUTO 0.95/0.11; MTG 0.25/0.16; PERS 2.07/0.42; SBL 0.99/0.29 | PASS |
| A6.1 | Zero-balance loan snapshot rows (M02 'balance > 0' vs status active) | checks.py:a_zero_loan | zero-balance loan snapshot rows=0 on 0 loans | PASS |
| A6.2 | Deposit snapshot rows with balance 0 or dormant with balance (M40 vs M41/M43 denominators) | checks.py:a_zero_dep | at 2026-09-30: zero-balance rows=163, dormant rows=1000 (with balance=912), dormant share of balance=1.8%; zero rows by product: CHQ 163 of 13258, GIC 0 of 2172, SAV 0 of 6744 | PASS |
| A6.3 | Payment-row layout: unpaid rows followed by posted rows; reversed-only installments; posted above scheduled | checks.py:a_payment_layout | patterns per installment: posted=594197, reversed>posted=8715, unpaid>posted=4328, unpaid=4091, reversed=327, unpaid>reversed=75, reversed>unpaid=4; posted amount above scheduled=2213 (final payoff on closed_date=2213); follow-up attempt dated before the reversed attempt=0 | PASS |
| A6.4 | Collateral currency: documented as the loan's currency; values plausible in that currency | checks.py:a_collateral_ccy | collateral rows on USD loans=1721 (loans=1550), mean value/principal on USD loans=1.03 vs CAD loans=1.11; A2 states the currency: True | PASS |
| A6.5 | Reversals carry no reversal date (fees, deposit transactions, loan payments) | checks.py:a_reversal_dates | reversed deposit txns=16013, reversed fees=2410 (no reversal date stored, so a reversal is treated as never posted); reversed loan payments whose re-payment lands in a later month=2381 | PASS |
| A6.6 | Closed loans that never appear in a snapshot; approved applications without a loan (M26) | checks.py:a_misc | closed loans with no snapshot at all=84 (of which originated from 2023-11=0); approved applications with no loan=2392 (decided by 2026-08-01=2027) | PASS |
| A6.7 | M50 created_at vs first product date for customers created from 2023-11-01 | checks.py:a_m17 | customers created from 2023-11-01: with no product (applicants only)=755, first product date differs from created_at=1823 (by more than 30 days=913), total=7937; M50 counts created_at, so this is information, not a defect | PASS |
| A6.8 | Complaint officer_id meaning; calls handled outside the caller's province | checks.py:a_service_links | complaints naming an officer who never served the customer's loans=573 of 1641; calls handled by a branch outside the caller's current province=17.8% | PASS |
| RL.1 | Headline snapshot metrics M01, M02, M06, M09, M40, M48, M49 (4 dates) | realism.py (realism.md) | 2023-11-30: M01 C$2333m, M02 13896, M06 0.27%, M09 0.13%, M40 C$331m, M48 705%, M49 11651; 2024-09-30: M01 C$2730m, M02 17215, M06 0.26%, M09 0.15%, M40 C$354m, M48 772%, M49 13193; 2025-09-30: M01 C$3262m, M02 21703, M06 0.19%, M09 0.14%, M40 C$385m, M48 847%, M49 15637; 2026-09-30: M01 C$3780m, M02 26111, M06 0.23%, M09 0.22%, M40 C$416m, M48 909%, M49 18311 | PASS |
| RL.2 | Delinquency and losses over time | realism.py; checks.py:c_dpd | M05 0.83 -> 0.86 -> 0.87 -> 0.92%, M06 0.27 -> 0.26 -> 0.19 -> 0.23%; M35 2024 0.34%, 2025 0.29%, 2026 0.32%: stable, no warm-up | PASS |
| RL.3 | Delinquency by product (2026-09-30, dpd30 / dpd90 %) | realism.py | AUTO 0.93/0.10, MTG 0.24/0.19, PERS 1.89/0.43, SBL 0.96/0.31; PERS and SBL worse as B2 asks | PASS |
| RL.4 | Average loan balance by product (2026-09-30) | realism.py | AUTO C$28408, MTG C$366344, PERS C$11745, SBL C$124167: plausible | PASS |
| RL.5 | Deposit balances per account by product and segment (2026-09-30) | realism.py; adhoc_realism.sql; adhoc_gic.sql | avg CHQ C$9074, SAV C$28219, GIC C$52543; medians CHQ C$5.1k, SAV C$8.9k, GIC C$33.3k; GIC medians by segment retail C$31k, premier C$48k, private C$90k, small_business C$20k; 11.6% of GICs above C$100k; M40 per active customer C$23k | PASS |
| RL.6 | Chequing transaction sizes | adhoc_realism.sql | retail medians: debit card C$43, ATM C$120, payroll C$1,873; 5.9 transactions per account-month | PASS |
| RL.19 | GIC book (round 2 concern) | adhoc_gic.sql; checks.py:v_retail_deposits | GIC total C$112m (27% of M40), 2,127 accounts, median C$33k; new GICs open at a median C$32.5k; SBL borrowers with GICs: 346 of 2,990, avg GIC C$41k vs avg SBL C$197k | PASS |
| RL.11 | Loan-to-deposit ratio (M48) under the A1 funding statement | realism.py | M48 705% -> 772% -> 847% -> 909%; at 2026-09-30 mortgages are C$2892m (76% of M01) and the non-mortgage book (AUTO+PERS+SBL) is C$889m, 214% of deposits (C$416m) on its own; deposits grow 26% while loans grow 62% | CONCERN |
| RL.21 | B2 small-business deposit rule: reading and compliance | checks.py:v_retail_deposits; ad hoc query | segment small_business with a loan: 0 of 50,623 customer-months hold more on deposit (any role) than they owe (any role); non-borrowing small businesses hold deposits in 8,531 customer-months, median C$16.5k, max C$1.09m; 57% of SBL primary borrowers are not in the small_business segment, and 11 of them hold more on deposit than their total loans; the B2 wording does not say which 'small business' it means | CONCERN |
| RL.7 | USD share | realism.py | USD share of M01 2.6% to 3.8%; of M40 12.4% to 13.4% | PASS |
| RL.8 | Charge-off rate and recoveries by product | realism.py; adhoc_realism.sql | annualized net charge-off 2023-11..2026-09: AUTO 0.54%, MTG 0.06%, PERS 2.40%, SBL 1.41%; recovered share: MTG 59%, AUTO 30%, SBL 18%, PERS 13% | PASS |
| RL.9 | Interest yield (M39) and deposit cost | realism.py | M39 2024 4.99%, 2025 5.28%, 2026 5.31%; deposit interest / avg deposits 1.93% to 2.12% (wholesale funding cost is not held, so no margin can be read from the data) | PASS |
| RL.10 | Mortgage rates never reset | realism.py | unchanged: 2010-2019 mortgages still at about 3.2%, 2020-2022Q1 at 2.63% in 2026 | CONCERN |
| RL.12 | Growth of the bank | realism.py; B2.1 | unchanged: M01 +62% and M49 +57% in 34 months (follows B2) | CONCERN |
| RL.13 | Calls and complaints per customer | B2.9; adhoc_realism.sql | calls about 40 per 1,000 active customers per month, smooth overnight taper; complaints per 1,000 active customers per month about 5.7 (Nov-Dec 2023) and 5.8 (Q3 2026): flat | PASS |
| RL.14 | Customer and borrower ages | adhoc_realism.sql; A3.B1 | no borrower 90+ or under 18 at origination, max age 95; under-30s 12.6% | PASS |
| RL.15 | Household composition | adhoc_gic.sql | 47% single-member households, 1.66 members on average | PASS |
| RL.16 | Application timing | realism.py | median days to decision AUTO 2, PERS 1, MTG 7, SBL 18 | PASS |
| RL.17 | Fee income mix | realism.py | net fees C$4.3m to C$5.3m a year vs C$131m to C$166m interest | PASS |
| RL.18 | Payment timeliness | realism.py | on-time (M30) MTG 98.1%, AUTO 91.1%, SBL 89.2%, PERS 88.4% | PASS |
| RL.20 | Pre-migration arrears | checks.py:c_dpd | 119 carried-over loans count dpd from installments before 2023-11-01 (until 2024-09-30); A2 v6 now says so | PASS |
| DOC.3 | Snapshot dates with no same-day FX rate | checks.py:c_fx | 14 of 35 month-ends, including 2026-09-30; R2 fallback exercised | PASS |
| DOC.5 | Margins on B3 item 1 small cells | checks.py:c_small_cells | 29 snapshot cells at 2026-09-30 (28 in round 2); 67 with calendar-2025 flow cells; see B3.1k | CONCERN |


## Round 2 concerns: status

| Round 2 ID | Concern | Status | Evidence |
| --- | --- | --- | --- |
| RL.19 / RL.11 | GIC book holding M48 near 100% | Fixed, new judgement needed | GICs retail-sized (median C$33k); M48 now 705% to 909%, see RL.11 |
| B3.1k / DOC.5 | Small cells below 30 at last snapshot | Still open (minor) | 29 (was 28) |
| RL.20 | Pre-migration arrears undocumented | Fixed | A2 v6 documents it |
| RL.13 | Complaint rate rising | Fixed | flat at about 5.7 to 5.8 per 1,000 per month |
| RL.2 residual | M05 drift | Fixed | 0.83% -> 0.92% |
| RL.8 minor | PERS recoveries 4.5% | Fixed | 13% |
| RL.10 | Mortgage rates never reset | Still open (minor) | unchanged |
| RL.12 | Growth | Still open (minor, spec choice) | unchanged |

## The two judgements asked for

### (a) Is an M48 of about 700% to 900% credible under the A1 funding statement?

Not as written. A1 explains why loans exceed deposits by pointing at mortgages: "most of its mortgages" are securitized. But the mortgage argument cannot carry a ratio this high:

- At 2026-09-30, mortgages are C$2.89bn (77% of M01). Even if every mortgage were securitized, the AUTO, PERS and SBL books (C$889m) alone would be 214% of deposits (C$416m).
- NHA MBS and Canada Mortgage Bonds take only insured residential mortgages, so they cannot fund those books at all. "Most" mortgages also leaves some mortgages on deposits.
- Deposits cover 11% of loans, and the gap widens every month: deposits grow 26% over the period while loans grow 62%, taking M48 from 705% to 909%.

A careful reader would see a mortgage finance company with a small deposit franchise, not a bank whose mortgages happen to be securitized. Canadian mortgage-heavy lenders do fund heavily through securitization, but they also raise large deposit books, much of them through brokers. EQB's Q4 2024 fact sheet shows brokered deposits at 55% of its deposit mix ([EQB Q4 2024 investor fact sheet](https://filecache.investorroom.com/mr5ircnw_eqbank2/1338/Q4-2024%20-%20Investor%20Fact%20Sheet.pdf)). Their deposits are a large fraction of loans, not a tenth.

**Smallest change that makes it credible, in order of size:**

1. **Wording only (smallest).** Extend the A1 sentence so it covers what the data shows: deposits fund only about a tenth of loans, and the rest, including most consumer and business lending, comes from securitization (mortgages and auto loans) and wholesale credit facilities that the data does not hold. Also say M48 rises over the period because lending grows faster than deposits. This makes the text and data consistent, but the profile stays unusual for a bank.
2. **Smallest data change that makes it look like a Canadian specialty bank.** Add depositor-only broker-GIC customers at CDIC-sized balances (C$50k to C$90k). Each target has a cost:
   - M48 about 300%: deposits need to reach about C$1.26bn, that is C$0.84bn more, from about 9,000 to 17,000 extra customers.
   - M48 about 200%: deposits need about C$1.47bn more, from roughly 16,000 to 29,000 extra customers.

   Either way the B2 customer target (about 20,000) has to rise, or about 9,000 of the existing deposit customers would become larger broker-GIC holders, which conflicts with the retail-sized rule.
3. **A smaller mortgage share does not work on its own.** Reaching 300% with today's deposits would need the mortgage book cut from C$2.89bn to about C$0.36bn (-88%). That breaks B2's loan mix, and the non-mortgage book alone would still sit at 214%.

My recommendation: make change 1 now (one or two sentences in A1). Make change 2 only if the benchmark needs M48 to look like a typical Canadian bank rather than a specialty lender.

### (b) Is "no small business holding more on deposit than it owes the bank" soundly read as applying only to small businesses that owe the bank?

Yes, with one ambiguity to close.

- **The literal reading is absurd.** It would forbid any deposit for a small business with no loan (owes 0, holds more than 0). That would wipe out ordinary operating accounts: the data has 8,531 non-borrowing small-business customer-months with deposits, median C$16.5k, which are normal.
- **The intent was the round-2 problem.** That problem was borrowers parking C$1m+ GICs while borrowing at 8%. On the generator's reading the data complies: 0 of 50,623 small-business-segment customer-months with a loan hold more on deposit (any role) than they owe (any role).
- **Non-borrowers are not oversized either.** The largest is C$1.09m.
- **The ambiguity: "small business" can mean the segment or anyone with an SBL.** 57% of SBL primary borrowers are retail, premier or private customers. Under the SBL-borrower reading, 11 of them hold more on deposit than their total loans. That is minor, and arguably fine: these are individuals with a business loan.
- **Fix:** reword B2 to "no customer in the small_business segment who has a loan holds more on deposit than they owe; small-business deposits are otherwise operating-account sized".

## Failures

None. No check returned FAIL.

## Concerns, by severity

Blocking: none.

### Should fix

1. **M48 of 705% to 909% is not explained by A1 (RL.11).** Even the non-mortgage book alone is 214% of deposits, and securitization cannot fund it. Fix: at least the A1 wording in (a) item 1; for a bank-like profile, add depositor-only broker-GIC customers as in (a) item 2.

### Minor

2. **Small cells at the last snapshot are 29, one short of 30 (B3.1k).** This holds for M01/M40 by product or segment x region at 2026-09-30. With calendar-2025 flow metrics the total is 67. Fix: plant one or two more snapshot small cells, or say in B3 which metrics count.
3. **The B2 small-business sentence is ambiguous (RL.21).** "Small business" can mean the segment or an SBL borrower. Fix: reword as in (b).
4. **Mortgage rates never reset (RL.10), unchanged.**
5. **Growth (RL.12), unchanged; follows B2.**

## Checked and sound in round 3 (selected)

- All B3 items, A2/A3 rules (including the v6 payoff, unpaid-row, quarterly-SBL and pre-migration-arrears statements) and B2 volumes pass. Loan roll-forward and deposit reconciliation are exact (639,206 deposit month pairs).
- Deposits are now retail-sized: GIC median C$33k, 11.6% above C$100k, chequing and savings medians C$5.1k and C$8.9k.
- value_domains.md (fresh copy) matches the database and holds no free text, personal column or ID.
