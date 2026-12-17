RULES = r"""## How each rule is implemented

| Rule | Implementation |
| --- | --- |
| R1 money | Every money column is converted per row as `amount / 100.0 * rate` (cents to dollars) inside the cube SQL; measures sum the converted CAD column. No rounding is applied. |
| R2 FX | CTE `fx`: one row per calendar day 2023-10-03 to 2026-09-30 with the latest USD `cad_per_unit` on or before that day (weekends, holidays, month-ends without a rate, and 2026-09-30, a Bank of Canada holiday, which uses the last rate, dated 2026-09-29). CAD converts at 1. Balances use the snapshot date; payments `paid_date`; principal `orig_date`; charge-offs and recoveries their own dates; accruals `accrual_month_end` in the loan's currency; a fee converts from its own `currency_code` at `fee_date` (as the revised R2 says); transactions `txn_date`. Each row is converted, then added. |
| R3 test customers | CTE `cust` keeps customers whose email does not end in `@test.harbourline.ca` (400 test customers). `loan_attr` and `acct_attr` drop loans and accounts with any test borrower or holder (none are mixed). Every fact cube joins `cust`, `loan_attr` or `acct_attr`, so applications, payments, fees, accruals, calls, complaints, contacts, household memberships and history rows of test customers drop out. |
| R4 data period | Origination, opening and new-customer cubes (`new_loans`, `new_borrowers`, `new_deposit_accounts`, `new_customers`) filter their date to 2023-11-01 to 2026-09-30 in SQL, so carried-over rows never count. Other facts exist only in that range. Refusing periods outside the data and flagging incomplete periods cannot be enforced in Cube; every measure description states R4. |
| R5 snapshots | Snapshot metrics live in cubes whose time dimension is `snapshot_date`; descriptions say one date or month grouping only (one row per month-end), never quarter or year grouping and never sums across dates. Cube cannot block quarter or year granularity. |
| R6 fiscal | No fiscal dimensions in the snapshot cubes, `loan_yield_ratios` (M35, M39), `interest_income` (M36) or `gross_revenue` (M38), so those metrics cannot be cut by a fiscal grain (the revised R6 names M36 and M38). |
| R7 fiscal calendar | `fiscal_year`, `fiscal_quarter`, `fiscal_period` come only from `fiscal_calendar`, joined on the counted-by date of each flow cube. Fiscal week is not exposed. |
| R8 region | `region_code` / `region_name` = province of the address with `valid_to IS NULL` (exactly one per customer, checked). `province_at_onboarding` is not used. |
| R9 counted-by date | Each cube's time dimension is the metric's counted-by date; segment and age band are looked up on that date. M34, M38 and M55 use union cubes in which each part has its own date and is classified on its own date. |
| R10 branch | All attribute joins (products, officers, branches, addresses, campaigns) are LEFT joins, so a null key never drops a record (F26); the data has no null officer, branch or handling-branch keys and no orphans. Loan branch = the officer's `officer_branch_history` row valid on `orig_date` (all 33,242 loans match exactly one row). `booking_branch_id` is never used. Account branch = `deposit_accounts.branch_id`. Call branch = `handled_by_branch_id`. Fees and gross revenue use the loan or account branch. |
| R11 attribution | Amounts and counts of loans, accounts, installments and events are attributed to the loan's or account's primary customer. Customer counts (M03, M17, M42, M49, M51, M52) are separate customer-grain cubes over all roles: each customer is classified by their own region, segment and age band, and `count_distinct` makes a customer count once under each product, currency, branch or officer value. Applications, calls, complaints, contacts and new customers use their own customer. |
| R12 ratios | Every rate or average is a `number` measure dividing two summed components (`NULLIF` on the denominator), never an average of rates. |
| R13 | `loan_yield_ratios` holds net charge-off parts, interest accruals and month-end balances, each on its own date. M35 = 100 x (NCO x 12 / n) / (sum of month-end M01 / n) = 100 x 12 x NCO / (sum of month-end M01), with n = every month-end snapshot in the period within the data, including those on which the group has no balance (the revised R13 says so; a missing month-end adds 0 to the sum). n cancels, so partial years (2023: 2 month-ends, 2026: 9) are annualized correctly. M39 is the same with interest income. Segment and age band are not in the cube. Day grain is forbidden (stated) and fiscal grains are absent. |
| R14 judging | `loan_installments` has one row per (loan_id, installment_no), with flags for a posted payment on or before due_date + 5 and + 30 days and `is_judged` = due_date on or before 2026-08-31. M30 and M31 use judged installments only; M29 counts all of them. A period or row whose installments are all unjudged has no on-time rate and no missed count: M30 returns null (NULLIF on the judged count) and M31 returns null (`CASE WHEN judged = 0 THEN NULL`), and both descriptions tell the answer to say they are not yet judged (checked in C12 and C35). The manual now states there are no partial payments, so "a posted payment" needs no amount test; the model never had one. |
| R15 small rows | Cube cannot suppress rows. Each metric has its own helper `r15_mNN_customers` in its own cube. It counts the distinct customers, in any role, on the records of that metric's population (R25) that enter the row; for a ratio, the denominator's population; for a count of customers, the customers counted. Implementation: every fact row carries `party_ids`, the comma-separated customer ids of its loan's borrowers, its account's holders or its own customer; the helper is `COUNT(DISTINCT)` over `unnest(string_to_array(string_agg(CASE WHEN <population> THEN party_ids END, ','), ','))`. A helper value of 0 means the group has no population records, so it is not a row. The populations are listed per metric in each helper's description and in the table below. |
| R25 populations | M07, M08 and the numerators of M09, M11 and M18 are sums of `CASE WHEN <condition> THEN amount ELSE 0 END` over the population (active loans; loans originated), so a group with population records and none qualifying shows 0, not null. M32, M33, M45 and M46 each have their own cube holding only their own records (`charge_offs`, `recoveries`, `deposit_inflows`, `deposit_outflows`), so a group with none of them has no row. M34 (`loan_losses`) and M47 (`deposit_flows`) keep both parts and are signed sums (0 when parts cancel). |
| R16 personal columns | No personal column is exposed, and every fact cube's description lists the R16 personal columns and the section 8 not-held list. `birth_date` is used only inside the age-band CASE; email only for the R3 test; gender, names, phone, SIN and street line never appear. Officer names are allowed (staff directory). Age bands use Postgres `age()`, which gives someone born on 29 February their birthday on 1 March in other years, as the revised manual says (checked: 2000-02-29 is 24 on 2025-02-28 and 25 on 2025-03-01). |
| R17 | The application cubes have no age band dimension. |
| R18 | The complaint cubes expose no officer and no customer member. The R15 join key `record_id`, which equals customer_id there, is a raw SQL column and not a queryable member. |
| R19 consent | `has_valid_consent` = a `marketing_consents` row with `consent_given` true valid on the contact date (R22 interval). M58 and M59 use consented contacts only; M60 counts the rest (no row, or a withdrawal row). |
| R20 | The model is read-only SQL; no database object was created. |
| R21 | Free text (complaint notes, transaction descriptions) is not used; campaign names are a dimension only. |
| R22 history | Every history lookup uses `valid_from <= d AND (valid_to IS NULL OR d < valid_to)`, so on a change date the new row applies. |
| R23 median | M25 = `PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY days)` over decided applications, which averages the two middle values for an even count (checked against explicit middle-value SQL in C09). |
| R24 call dates | `call_date = call_ts::date` (call_ts is already Toronto local time). Query with timezone UTC (the default) so Cube does not shift it. |
"""

OPEN_ITEMS = r"""## Points the manual leaves open, and how I decided

The revised manual now states four choices that were open items in the first version, and the model follows its wording: M17 by a loan attribute is classified by the loans originated on the customer's first orig_date; loans with no collateral appear under collateral type "none"; for M48 loans and deposits are each classified by their own primary customer; the M26 judging cut-off is decision_date after 2026-08-01 (from 2026-08-02). Still open:

1. **"Active" loans.** M02 uses balance > 0. All 706,561 loan snapshot rows have balance > 0, so M01 over all rows equals M01 over active loans. Deposit snapshots do have zero balances (2,714 rows); M40 includes them (open and dormant, per the definition), M41 to M43 exclude them.
2. **R25 populations for count metrics (my reading).** The manual names the population only for M07, M08, M09, M11, M18, M32, M33, M45 and M46. For the others I took the population from the definition's wording: where a condition qualifies a base set in the same way as M07 (M10 "active loans with at least one modification", M31 "judged installments with no posted payment"), the population is the base set, so a group with none qualifying shows 0 and is a row; where the metric counts a named set (M21 approved, M24 withdrawn, M41 and M43 active deposit accounts, M58/M59 consented contacts, M60 contacts without consent, per R19), the population is that set. The R15 helpers follow the same choice.
3. **M10** counts any modification type (rate_reduction, term_extension, payment_holiday), including modifications carried over with dates before 2023-11-01, since the definition only asks for a mod_date on or before the snapshot date.
3. **M26** uses the application's product, currency and channel; "a loan originated by 2026-09-30" is any loan linked by application_id.
4. **Applications by segment.** M19 takes the applicant's segment on received_date; M20 to M26 on decision_date (the withdrawal date for M24). Pending applications have no date: they count in M19 only.
5. **Day differences** (M25, M57, R14) are calendar-day differences between dates.
6. **Age** is whole years from Postgres `age(date, birth_date)`.
7. **Rounding.** The manual gives none; values are full precision numerics (rates are numeric(10,4)). Round only for display.
8. **M37 / M38 currency** is the fee's own currency (in this data it always equals its loan's or account's currency; that observation is in this report only, not in any description). M38 interest parts use the loan currency.
9. **M55 by region, segment or age band.** Numerator: calls, classified by the caller on the call date. Denominator: active customers (M49 population) classified on the month-end. A call from a customer who is not active still counts (M54 counts all calls).
10. **M49 by product** uses the products of the customer's active loans and active deposit accounts, so rows do not add up (R11).
11. **M35 / M39 for a group with numerator but no month-end balance** returns null (NULLIF on the denominator).
12. **M44** counts accounts opened in the period even if closed later; M12 likewise counts loans later paid off or charged off.
13. **Labels.** Product, region, branch and officer each come as code / id plus name; they are the same grouping.
14. **Dev mode.** Cube dev mode lets hidden (`public: false`) members be queried. Only primary keys are hidden members here; record_type / record_id are raw columns, so customer ids are not queryable through the complaint cubes (R18). In production mode hidden members are not queryable at all.

## Changes for the revised manual (second pass)

| Manual change | Model change |
| --- | --- |
| Last FX rate dated 2026-09-29 (2026-09-30 is a holiday) | No logic change (the fallback already covered it). Every money measure's description now ends with the R2 fallback sentence naming 2026-09-29. |
| No partial payments | No change needed (M30, M31 test for a posted payment, not an amount). |
| R14: an all-unjudged period or row has no on-time rate and no missed count | M31 changed from a `count` to a `number` measure that returns null when the judged count is 0 (new hidden component `missed_judged_installments`). M30 already returned null. Descriptions of M30, M31 and the cube say so. New check C35; C12 now expects null for September 2026. |
| M17 classified by the loans originated on the first orig_date | Already implemented that way; the M17 definition text now quotes the manual. New check C36 (M17 by product). |
| M26 cut-off "after 2026-08-01 (from 2026-08-02)" | Logic unchanged (decision_date <= 2026-08-01 is judged); description reworded. New check C34 across the cut-off by day. |
| Collateral type "none" | `loan_collateral_types` now adds a 'none' row for every loan without collateral, so the breakdown has a "none" row instead of null. C31 updated. |
| M48 loans and deposits each by their own primary customer | Already implemented; M48 dimension text and cube description state it. |
| M50 by product not defined | M50 description lists product and product family as not defined (it already said so). |

**Description audit.** I re-read every description sentence against the manual and removed what the manual does not say: "calendar week is not defined" (now: not among the allowed grains), the blanket "anything else is not defined" (now: dimensions not listed are not in the manual's table), "collateral type not defined for M03 to M11" (now: collateral type is for M01 and M02 only), "carried-over modifications included" on M10, the data observation that a fee's currency equals its source's currency, "actively held" wording on M49 product dimensions, and the R15 helper's advice to filter by a member that does not exist. Remaining non-manual text is limited to how the model computes something (for example "Model computation" in M35 / M39, "returns null", "technical primary key") and is labelled as such.

## Changes for revision 3 (revised manual, consistency findings, independent number check)

| Item | Change |
| --- | --- |
| R25, M07, M08, numerators of M09, M11, M18 | Now `CASE WHEN ... ELSE 0 END` sums: 0, not null, for a group with population records (the number check's P060, P195 to P200, P219 cases; spot checks C02, C37, C38, C39). |
| R25, M32, M33, M45, M46 | Moved to their own cubes `charge_offs`, `recoveries`, `deposit_inflows`, `deposit_outflows`, which hold only their own records, so a group with none has no row (the number check's P201, P202, P217 cases; checks C40, C41, C42). M34 stays in `loan_losses`, M47 in `deposit_flows`, both as signed sums. |
| F03, revised R15 | `record_parties` and its join removed. One helper per metric (`r15_m01_customers` to `r15_m60_customers`, 60 in all) counts the customers, any role, on that metric's population; each description names the population. Checked against SQL in C32, C37 to C47. |
| F01 | Every time dimension, fiscal dimension and grain text says "quarter" or "year" without "fiscal" means the calendar one (R7). |
| F02, F17 | Fiscal dimensions and the flow grain text carry the fiscal facts: FY2024 to FY2027 start dates, 53/52 weeks, 4-4-5 periods, quarter-to-period mapping, FY2024 Q4 of 14 weeks, FY2024 (Q1, P1) and FY2026 (Q4, P12) incomplete, FY2027 entirely after the data. |
| F04 | M48 and the `loan_to_deposit` cube carry the section 1 funding explanation. |
| F05, F06 (and F10, F11, F14) | Every fact cube description lists the section 8 not-held items and the R16 personal columns, with R20 (read-only) and R21 (text in data); R3 descriptions name the email suffix. |
| F12 | The days_past_due caveat is on M05, M06, M07, M08 and M09. |
| F18 | The R2 text names the publication-days-only rule and the 2023-10-03 start. |
| F25 | M48's rules text now says region and segment only (no age band). |
| F26 | Attribute joins are LEFT joins; verified there are no null officer_id, deposit branch_id or handled_by_branch_id values and no orphan keys. |
| R2 fee currency, R6, R13, age on 29 February, M17 returning customers, M41 meaning | Already implemented that way; the descriptions now state each in the manual's words (M41's definition is named on M41, M42, M43, M49, M51, M52; verified in SQL: every "active deposit account" test is `status = 'open' AND balance > 0`). |
| Time zone (number check, other observation) | Every time dimension says to query with timezone UTC. |

Not acted on (minor findings, by choice): F07 bank profile, F08 migration detail, F09, F13 payment mechanics, F15, F16, F19 to F24, F27 (unchanged reliance on descriptions for grain bans), F28 (notes only).

## What I could not implement in Cube (stated in descriptions instead)

- **Blocking forbidden or undefined queries.** Cube cannot refuse a query. Where a forbidden or undefined dimension applies to every metric of a cube, it is left out of that cube (age band in application cubes; officer and customer in complaint cubes; segment and age band in `loan_yield_ratios`; fiscal dimensions in snapshot cubes and in the M35, M36, M38, M39 cubes; gender everywhere). What remains possible but is forbidden or undefined, and is stated in the descriptions:
  - quarter or year granularity (without picking one date) on snapshot cubes (R5), and week granularity anywhere (not among the allowed grains);
  - day granularity for M35 / M39 (forbidden, R13) and for M36 / M38 (not defined);
  - any grain other than calendar month for M55 (not defined);
  - currency for M18 (not defined; the dimension exists for M12 to M17 in the same cube);
  - collateral type with M04 to M11 (the manual allows it for M01 and M02 only; the join sits on the same cube; M03 lives in another cube with no collateral join);
  - fee type for anything but M37 (only in the M37 cube, so effectively enforced).
- **R4** refusal of periods outside 2023-11-01 to 2026-09-30 and the incomplete-period note: the cube returns what exists (nothing outside, partial values for crossing periods).
- **R15** suppression of rows with 1 to 9 customers, the count of suppressed rows and the no-total rule: the per-metric helpers give the count; the answering layer must apply it.
- **R25 "no row" for count metrics in shared cubes**: Cube returns 0 rather than no row for a count whose population is empty in a group while the cube has other records there (for example M21 approvals in a group with only declines, M24 withdrawals, M60 breaches). The metric's `r15_mNN_customers` helper is 0 in exactly those rows, which marks them as not rows.
"""
