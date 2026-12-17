# Harbourline Bank semantic model (Cube): model report

Writer: W4. Cube Core 1.8.40, Postgres database `world2` (role `w2_reader`, read-only). Source of definitions: `inputs/business_manual.md` (R1 to R25, M01 to M60), `inputs/schema.sql`, `inputs/value_domains.md`.

## Summary

- Cubes: 31 (30 fact cubes, plus `loan_collateral_types` for the M01/M02 collateral breakdown).
- Metric measures: 60 (one per metric M01 to M60, each named with its metric ID).
- Other measures: 60 public per-metric R15 helpers (`r15_mNN_customers`, one per metric, in the metric's cube) and 27 hidden component measures (numerators and denominators the ratio measures are built from; `public: false`).
- Dimensions: 360 public dimension members across the cubes (42 distinct names), plus 31 hidden primary keys (`pk`, `public: false`).
- Every measure and every dimension has a `description` (definition, date counted by, rules, allowed / not defined / forbidden grains and dimensions).
- Verification: all 60 metric measures return a value (June 2025 sweep); every public dimension of every cube was queried with all of its cube's measures including every R15 helper (359 queries, 0 failures); 47 spot checks against independently written SQL: 47 match, 0 mismatch.

## Files

| Path | What it is |
| --- | --- |
| `cube/model/cubes/*.yml` | The model: one YAML file per cube (31 files). Generated, do not hand-edit. |
| `generate_model.py` | Generator for the YAML (all SQL, measures, dimensions and descriptions). Run `python3 generate_model.py`; Cube dev mode reloads. |
| `tests/cube_query.py` | Small client for the Cube REST `/load` endpoint. |
| `tests/run_all_measures.py` | Sweep: every metric measure for June 2025; output `tests/all_measures_2025_06.json`. |
| `tests/run_dims.py` | Sweep: every public dimension of every cube with all its measures and the R15 helper. |
| `tests/spot_checks.py` | Spot checks: Cube vs independently written SQL; output `tests/spot_checks_result.json`. |
| `tests/build_report.py` | Builds this report from `/meta` and the check results. |
| `tests/report_text.py` | Hand-written report sections (rule implementation, open items). |
| `tests/meta_snapshot.json` | Copy of `/cubejs-api/v1/meta` at report time. |
| `model_report.md` | This report. |
| `inputs/consistency_findings.md`, `inputs/independent_number_check.md` | Findings from the two independent checks (acted on in revision 3). |

No database objects were created (R20); all helper logic (daily FX with fallback, test exclusion, history lookups, branch on orig_date) is SQL inside each cube's `sql:` block.

## Design

- One self-contained cube per metric family and counted-by date. Each cube's `sql:` builds a flat fact set: amounts already converted to CAD, test customers removed, segment and age band resolved on the metric's date, region from the current address, branch per R10. Measures are then plain sums, counts, distinct counts and ratios of totals.
- A metric whose parts have different dates (M34, M38, M55) or that compares two populations (M35, M39, M48, M55) gets a union cube with one row per part, each part on its own date and classified on its own date (R9).
- Dimensions are repeated inside each cube rather than shared through joins. This keeps every query single-cube (no fan-out between facts) and lets each cube carry only the dimensions the manual allows for its metrics. Where the manual forbids a dimension for every metric of a cube, the dimension is left out of that cube altogether (age band in the application cubes, R17; officer and customer in the complaint cubes, R18; segment and age band in `loan_yield_ratios`, R13; fiscal dimensions in every snapshot cube and in the M35, M36, M38, M39 cubes, R6).
- Calendar grains are Cube granularities of each cube's date dimension (day, month, quarter, year). Fiscal grains are separate dimensions `fiscal_year`, `fiscal_quarter`, `fiscal_period` taken from `fiscal_calendar` on the counted-by date. A fiscal quarter is `fiscal_year` + `fiscal_quarter`; a fiscal period is `fiscal_year` + `fiscal_period`. Fiscal week is not exposed (R7).
- Query with the default `timezone: UTC` (all date columns are plain dates; call dates are already Toronto local, R24). A non-UTC query timezone would shift dates.

## Cubes, measures and dimensions

### `active_customers`

Active customers per month-end: customers (any role) on an active loan (balance > 0) or an active deposit account (status open, balance > 0), one row per customer and distinct active product code, excluding test customers (R3). Holds M49, M51, M52; each customer classified by their own attributes (R11). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m49_active_customers` | number | yes | M49 |
| `m51_multi_product_customers` | number | yes | M51 |
| `customer_product_pairs` | number | no (component) | component |
| `m52_products_per_active_customer` | number | yes | M52 |
| `r15_m49_customers` | number | yes | R15 helper |
| `r15_m51_customers` | number | yes | R15 helper |
| `r15_m52_customers` | number | yes | R15 helper |

Dimensions: `snapshot_date` (time), `product_code` (string), `product_name` (string), `product_family` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string). Hidden: `pk`.

### `applications_decided`

Loan applications with a decision_date (approved, declined: decision date; withdrawn: withdrawal date), by decision_date, excluding test customers (R3). Holds M20-M26. Pending applications have no date and are not here. No age band dimension (R17). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m20_applications_decided` | number | yes | M20 |
| `m21_approvals` | number | yes | M21 |
| `m22_approval_rate` | number | yes | M22 |
| `declines` | number | no (component) | component |
| `m23_decline_rate` | number | yes | M23 |
| `m24_withdrawals` | number | yes | M24 |
| `m25_median_days_to_decision` | number | yes | M25 |
| `judged_approvals` | number | no (component) | component |
| `pulled_through_approvals` | number | no (component) | component |
| `m26_pull_through_rate` | number | yes | M26 |
| `r15_m20_customers` | number | yes | R15 helper |
| `r15_m21_customers` | number | yes | R15 helper |
| `r15_m22_customers` | number | yes | R15 helper |
| `r15_m23_customers` | number | yes | R15 helper |
| `r15_m24_customers` | number | yes | R15 helper |
| `r15_m25_customers` | number | yes | R15 helper |
| `r15_m26_customers` | number | yes | R15 helper |

Dimensions: `decision_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `channel` (string). Hidden: `pk`.

### `applications_received`

Loan applications by received_date, excluding test customers (R3). Holds M19. No age band dimension (R17). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m19_applications_received` | number | yes | M19 |
| `r15_m19_customers` | number | yes | R15 helper |

Dimensions: `received_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `channel` (string). Hidden: `pk`.

### `calls_per_active_customer`

Support calls (by call date, R24) and active customers (M49 population at month-end) side by side, each part classified on its own date (R9), excluding test customers (R3). Holds M55. Calendar month only. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `calls` | number | no (component) | component |
| `active_customers_at_month_end` | number | no (component) | component |
| `m55_calls_per_1000_active_customers` | number | yes | M55 |
| `r15_m55_customers` | number | yes | R15 helper |

Dimensions: `period_date` (time), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string). Hidden: `pk`.

### `campaign_contacts`

Campaign contacts by contact_date, excluding test customers (R3), flagged for valid consent on the contact date (R19). Holds M58-M60. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m58_campaign_contacts` | number | yes | M58 |
| `responded_contacts` | number | no (component) | component |
| `m59_campaign_response_rate` | number | yes | M59 |
| `m60_consent_breaches` | number | yes | M60 |
| `r15_m58_customers` | number | yes | R15 helper |
| `r15_m59_customers` | number | yes | R15 helper |
| `r15_m60_customers` | number | yes | R15 helper |

Dimensions: `contact_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `campaign_id` (number), `campaign_name` (string), `campaign_channel` (string). Hidden: `pk`.

### `charge_offs`

Charge-offs by charge_off_date, excluding test customers' loans (R3). Holds M32. Only charge-off records are in this cube, so a group without charge-offs has no row (R25). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m32_gross_charge_offs` | number | yes | M32 |
| `r15_m32_customers` | number | yes | R15 helper |

Dimensions: `event_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `complaints_opened`

Complaints by opened_date, excluding test customers (R3). Holds M56. Officer and customer are deliberately not dimensions (R18). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m56_complaints_opened` | number | yes | M56 |
| `r15_m56_customers` | number | yes | R15 helper |

Dimensions: `opened_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `category` (string). Hidden: `pk`.

### `complaints_resolved`

Resolved complaints by resolved_date, excluding test customers (R3). Holds M57. Officer and customer are deliberately not dimensions (R18). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `resolved_complaints` | number | no (component) | component |
| `resolved_within_15_days` | number | no (component) | component |
| `m57_complaints_resolved_within_15_days` | number | yes | M57 |
| `r15_m57_customers` | number | yes | R15 helper |

Dimensions: `resolved_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `category` (string). Hidden: `pk`.

### `deposit_flows`

Posted deposit transactions (credits and debits) by txn_date, excluding test customers' accounts (R3). Holds M47. Interest paid on savings and GICs is a posted credit with description 'Interest' and is included. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m47_net_deposit_flow` | number | yes | M47 |
| `r15_m47_customers` | number | yes | R15 helper |

Dimensions: `txn_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string). Hidden: `pk`.

### `deposit_inflows`

Posted credit transactions by txn_date, excluding test customers' accounts (R3). Holds M45. Interest paid on savings and GICs is a posted credit with description 'Interest' and is included. Only posted credits are in this cube, so a group without them has no row (R25). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m45_deposit_inflows` | number | yes | M45 |
| `r15_m45_customers` | number | yes | R15 helper |

Dimensions: `txn_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string). Hidden: `pk`.

### `deposit_outflows`

Posted debit transactions by txn_date, excluding test customers' accounts (R3). Holds M46. Only posted debits are in this cube, so a group without them has no row (R25). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m46_deposit_outflows` | number | yes | M46 |
| `r15_m46_customers` | number | yes | R15 helper |

Dimensions: `txn_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string). Hidden: `pk`.

### `deposit_snapshot_holders`

Holders (primary and joint) of active deposit accounts (status open, balance > 0) per month-end, excluding test customers (R3). Holds M42; each customer classified by their own attributes (R11). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m42_depositors` | number | yes | M42 |
| `r15_m42_customers` | number | yes | R15 helper |

Dimensions: `snapshot_date` (time), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string). Hidden: `pk`.

### `deposit_snapshots`

Deposit balance snapshots (one row per account per month-end while not closed; status open or dormant), excluding test customers' accounts (R3). Holds M40, M41, M43. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m40_deposit_balance` | number | yes | M40 |
| `m41_active_deposit_accounts` | number | yes | M41 |
| `active_deposit_balance_cad` | number | no (component) | component |
| `m43_average_deposit_balance` | number | yes | M43 |
| `r15_m40_customers` | number | yes | R15 helper |
| `r15_m41_customers` | number | yes | R15 helper |
| `r15_m43_customers` | number | yes | R15 helper |

Dimensions: `snapshot_date` (time), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string). Hidden: `pk`.

### `fee_income`

Fees with status charged and waived false, on loans or deposit accounts, by fee_date, excluding test customers (R3). Holds M37. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m37_net_fee_income` | number | yes | M37 |
| `r15_m37_customers` | number | yes | R15 helper |

Dimensions: `fee_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `fee_type` (string). Hidden: `pk`.

### `gross_revenue`

Interest accruals (at accrual_month_end) plus net fees (charged, not waived, at fee_date), each part on its own date and classified on its own date (R9), excluding test customers (R3). Holds M38. No fiscal grain (R6). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `interest_part_cad` | number | no (component) | component |
| `fee_part_cad` | number | no (component) | component |
| `m38_gross_revenue` | number | yes | M38 |
| `r15_m38_customers` | number | yes | R15 helper |

Dimensions: `revenue_date` (time), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string). Hidden: `pk`.

### `households_with_active_loan`

Households with a member (membership valid on the snapshot date, R22) on an active loan in any role, per month-end, excluding test customers (R3). Holds M53. Time only. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m53_households_with_an_active_loan` | number | yes | M53 |
| `r15_m53_customers` | number | yes | R15 helper |

Dimensions: `snapshot_date` (time). Hidden: `pk`.

### `interest_income`

Interest accruals per loan per calendar month, stamped at month-end, excluding test customers' loans (R3). Holds M36. No fiscal grain (R6). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m36_interest_income` | number | yes | M36 |
| `r15_m36_customers` | number | yes | R15 helper |

Dimensions: `accrual_month_end` (time), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `loan_collateral_types`

Distinct collateral types per loan (collateral pledged at origination), with 'none' for a loan with no collateral. For the collateral-type breakdown of M01 and M02 only (joined from loan_snapshots).

Dimensions: `collateral_type` (string). Hidden: `pk`.

### `loan_installments`

Distinct loan installments (loan_id, installment_no) by due_date (2023-11-01 to 2026-09-30), excluding test customers' loans (R3), with flags for a posted payment on or before due_date + 5 and + 30 days. Holds M29-M31. Installments due after 2026-08-31 are not yet judged (R14). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m29_installments_due` | number | yes | M29 |
| `judged_installments` | number | no (component) | component |
| `on_time_installments` | number | no (component) | component |
| `m30_on_time_payment_rate` | number | yes | M30 |
| `missed_judged_installments` | number | no (component) | component |
| `m31_missed_installments` | number | yes | M31 |
| `r15_m29_customers` | number | yes | R15 helper |
| `r15_m30_customers` | number | yes | R15 helper |
| `r15_m31_customers` | number | yes | R15 helper |

Dimensions: `due_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `loan_losses`

Charge-offs and recoveries together, each on its own date (charge_off_date, recovery_date), excluding test customers' loans (R3). Holds M34; each part is classified on its own date (R9). Recoveries on loans charged off before 2023-11-01 are not held. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m34_net_charge_offs` | number | yes | M34 |
| `r15_m34_customers` | number | yes | R15 helper |

Dimensions: `event_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `loan_payments_posted`

Posted loan payment rows by paid_date, excluding test customers' loans (R3). Holds M27, M28. Payments on installments due before 2023-11-01 are not held. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m27_collections` | number | yes | M27 |
| `m28_interest_collected` | number | yes | M28 |
| `r15_m27_customers` | number | yes | R15 helper |
| `r15_m28_customers` | number | yes | R15 helper |

Dimensions: `paid_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `loan_snapshot_borrowers`

Borrowers (primary and co, any role) on active loans (balance > 0) per month-end, excluding test customers (R3). Holds M03. Each customer is classified by their own region, segment and age band (R11). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m03_active_borrowers` | number | yes | M03 |
| `r15_m03_customers` | number | yes | R15 helper |

Dimensions: `snapshot_date` (time), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `loan_snapshots`

Loan balance snapshots (one row per loan per month-end while active), excluding test customers' loans (R3). Holds M01, M02, M04-M11. Amounts and loan counts are classified by the loan's primary customer (R11); branch per R10. Snapshot metrics: never add across snapshot dates (R5); no fiscal grains (R6). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m01_outstanding_loan_balance` | number | yes | M01 |
| `m02_active_loans` | number | yes | M02 |
| `active_balance_cad` | number | no (component) | component |
| `m04_average_balance_per_active_loan` | number | yes | M04 |
| `dlq30_loans` | number | no (component) | component |
| `dlq90_loans` | number | no (component) | component |
| `m05_30_day_delinquency_rate` | number | yes | M05 |
| `m06_90_day_delinquency_rate` | number | yes | M06 |
| `m07_30_day_delinquent_balance` | number | yes | M07 |
| `m08_90_day_delinquent_balance` | number | yes | M08 |
| `m09_90_day_delinquent_balance_share` | number | yes | M09 |
| `m10_modified_active_loans` | number | yes | M10 |
| `secured_balance_cad` | number | no (component) | component |
| `m11_secured_balance_share` | number | yes | M11 |
| `r15_m01_customers` | number | yes | R15 helper |
| `r15_m02_customers` | number | yes | R15 helper |
| `r15_m04_customers` | number | yes | R15 helper |
| `r15_m05_customers` | number | yes | R15 helper |
| `r15_m06_customers` | number | yes | R15 helper |
| `r15_m07_customers` | number | yes | R15 helper |
| `r15_m08_customers` | number | yes | R15 helper |
| `r15_m09_customers` | number | yes | R15 helper |
| `r15_m10_customers` | number | yes | R15 helper |
| `r15_m11_customers` | number | yes | R15 helper |

Dimensions: `snapshot_date` (time), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `loan_to_deposit`

Month-end loan balances (M01) and deposit balances (M40, open and dormant) side by side, excluding test customers (R3), for M48. Loans and deposits are each classified by their own primary customer (segment on the snapshot date, R9, R11). Background for M48 (section 1): Harbourline is a lending-focused bank; customer deposits fund only about a tenth of its loans. It funds its mortgages mainly through government-backed mortgage securitization (NHA mortgage-backed securities and Canada Mortgage Bonds), its auto loans through auto-loan securitization, and the rest of its lending through wholesale credit facilities. The loans stay on its books and in this data; the securitization and wholesale funding do not. So loans are many times larger than deposits, and the gap widens over time because lending grows faster than deposits. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `loan_balance_cad` | number | no (component) | component |
| `deposit_balance_cad` | number | no (component) | component |
| `m48_loan_to_deposit_ratio` | number | yes | M48 |
| `r15_m48_customers` | number | yes | R15 helper |

Dimensions: `snapshot_date` (time), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string). Hidden: `pk`.

### `loan_yield_ratios`

Net charge-off parts (charge-offs +, recoveries -), interest accruals and month-end loan balances of non-test loans (R3), each on its own date, for the R13 ratios M35 and M39. Use calendar month, quarter or year only; no segment, age band (R13) or fiscal grain (R6). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `net_charge_offs_cad` | number | no (component) | component |
| `interest_income_cad` | number | no (component) | component |
| `month_end_balance_sum_cad` | number | no (component) | component |
| `m35_net_charge_off_rate` | number | yes | M35 |
| `m39_portfolio_yield` | number | yes | M39 |
| `r15_m35_customers` | number | yes | R15 helper |
| `r15_m39_customers` | number | yes | R15 helper |

Dimensions: `period_date` (time), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `new_borrowers`

Customers (any role) whose first loan in the data (earliest orig_date among all their loans, carried-over loans included) originated from 2023-11-01 (R4); one row per customer and first-day loan. Holds M17. Excludes test customers (R3). (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m17_new_borrowers` | number | yes | M17 |
| `r15_m17_customers` | number | yes | R15 helper |

Dimensions: `first_orig_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string), `application_channel` (string). Hidden: `pk`.

### `new_customers`

Customers whose relationship began (created_at) from 2023-11-01 (R4) to 2026-09-30, excluding test customers (R3). Holds M50. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m50_new_customers` | number | yes | M50 |
| `r15_m50_customers` | number | yes | R15 helper |

Dimensions: `created_at` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string). Hidden: `pk`.

### `new_deposit_accounts`

Deposit accounts opened from 2023-11-01 (R4) to 2026-09-30, excluding test customers' accounts (R3). Holds M44. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m44_new_deposit_accounts` | number | yes | M44 |
| `r15_m44_customers` | number | yes | R15 helper |

Dimensions: `opened_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string). Hidden: `pk`.

### `new_loans`

Loans originated from 2023-11-01 (R4) to 2026-09-30, excluding test customers' loans (R3). Holds M12-M16 and M18. Classified by the primary customer (R11) on orig_date; branch per R10; channel from the loan's application. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m12_new_loans` | number | yes | M12 |
| `m13_new_loan_volume` | number | yes | M13 |
| `m14_average_new_loan_size` | number | yes | M14 |
| `rate_x_principal_cad` | number | no (component) | component |
| `term_x_principal_cad` | number | no (component) | component |
| `m15_weighted_average_rate` | number | yes | M15 |
| `m16_weighted_average_term` | number | yes | M16 |
| `usd_volume_cad` | number | no (component) | component |
| `m18_usd_share_of_new_volume` | number | yes | M18 |
| `r15_m12_customers` | number | yes | R15 helper |
| `r15_m13_customers` | number | yes | R15 helper |
| `r15_m14_customers` | number | yes | R15 helper |
| `r15_m15_customers` | number | yes | R15 helper |
| `r15_m16_customers` | number | yes | R15 helper |
| `r15_m18_customers` | number | yes | R15 helper |

Dimensions: `orig_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string), `application_channel` (string). Hidden: `pk`.

### `recoveries`

Recoveries by recovery_date, excluding test customers' loans (R3). Holds M33. Only recovery records are in this cube, so a group without recoveries has no row (R25). Recoveries on loans charged off before 2023-11-01 are not held. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m33_recoveries` | number | yes | M33 |
| `r15_m33_customers` | number | yes | R15 helper |

Dimensions: `event_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `product_code` (string), `product_name` (string), `product_family` (string), `currency_code` (string), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `officer_id` (number), `officer_name` (string). Hidden: `pk`.

### `support_calls`

Support calls of non-test customers (R3), dated by the date part of call_ts in Toronto local time (R24). Holds M54. (Plus the section 8 not-held list, R16 personal columns, R20 and R21.)

| Measure | Type | Public | Metric |
| --- | --- | --- | --- |
| `m54_support_calls` | number | yes | M54 |
| `r15_m54_customers` | number | yes | R15 helper |

Dimensions: `call_date` (time), `fiscal_year` (number), `fiscal_quarter` (number), `fiscal_period` (number), `region_code` (string), `region_name` (string), `segment` (string), `age_band` (string), `branch_id` (number), `branch_name` (string), `reason_code` (string). Hidden: `pk`.

## How each rule is implemented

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

## Spot checks (Cube vs own SQL)

The SQL for each check is in `tests/spot_checks.py` and was written separately from the model SQL: FX by a per-row lookup of the latest USD rate on or before the date, test customers by `right(email, 20)`, segment / region / primary customer / branch by correlated subqueries, the M25 median by explicit middle-value averaging, M35/M39 by explicit x12/3 annualization over an explicit 3-month-end average. Tolerance: relative 1e-6. Values below are rounded to 6 decimals for display; full values are in `tests/spot_checks_result.json`.

### C01: M01, M02, M05, M09 by product, snapshot 2025-06-30: MATCH

Cube query: `{"measures": ["loan_snapshots.m01_outstanding_loan_balance", "loan_snapshots.m02_active_loans", "loan_snapshots.m05_30_day_delinquency_rate", "loan_snapshots.m09_90_day_delinquent_balance_share"], "dimensions": ["loan_snapshots.product_code"], "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`


| Row | m01_outstanding_loan_balance (Cube / SQL) | m02_active_loans (Cube / SQL) | m05_30_day_delinquency_rate (Cube / SQL) | m09_90_day_delinquent_balance_share (Cube / SQL) |
| --- | --- | --- | --- | --- |
| AUTO | 180354349.926682 / 180354349.926682 | 6176 / 6176 | 0.858161 / 0.858161 | 0.216337 / 0.216337 |
| MTG | 2435179105.930000 / 2435179105.930000 | 6575 / 6575 | 0.182510 / 0.182510 | 0.107302 / 0.107302 |
| PERS | 51331184.564672 / 51331184.564672 | 4218 / 4218 | 2.418208 / 2.418208 | 0.504029 / 0.504029 |
| SBL | 454132920.639822 / 454132920.639822 | 3587 / 3587 | 1.031503 / 1.031503 | 0.271160 / 0.271160 |

### C02: M04, M07, M08, M10, M11 by segment (primary, on snapshot date), snapshot 2024-03-31: MATCH

Cube query: `{"measures": ["loan_snapshots.m04_average_balance_per_active_loan", "loan_snapshots.m07_30_day_delinquent_balance", "loan_snapshots.m08_90_day_delinquent_balance", "loan_snapshots.m10_modified_active_loans", "loan_snapshots.m11_secured_balance_share"], "dimensions": ["loan_snapshots.segment"], "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2024-03-31", "2024-03-31"]}]}`


| Row | m04_average_balance_per_active_loan (Cube / SQL) | m07_30_day_delinquent_balance (Cube / SQL) | m08_90_day_delinquent_balance (Cube / SQL) | m10_modified_active_loans (Cube / SQL) | m11_secured_balance_share (Cube / SQL) |
| --- | --- | --- | --- | --- | --- |
| premier | 174922.754396 / 174922.754396 | 1587379.282173 / 1587379.282173 | 972649.770000 / 972649.770000 | 42 / 42 | 94.735855 / 94.735855 |
| private | 161635.383438 / 161635.383438 | 20369.268468 / 20369.268468 | 0 / 0 | 5 / 5 | 93.416168 / 93.416168 |
| retail | 167498.594354 / 167498.594354 | 3862266.606036 / 3862266.606036 | 2051642.740000 / 2051642.740000 | 171 / 171 | 95.159474 / 95.159474 |
| small_business | 146731.687875 / 146731.687875 | 2237422.872790 / 2237422.872790 | 588190.270000 / 588190.270000 | 66 / 66 | 59.300691 / 59.300691 |

### C03: M03 by region (each borrower's own current province), snapshot 2025-06-30: MATCH

Cube query: `{"measures": ["loan_snapshot_borrowers.m03_active_borrowers"], "dimensions": ["loan_snapshot_borrowers.region_code"], "timeDimensions": [{"dimension": "loan_snapshot_borrowers.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`


| Row | m03_active_borrowers (Cube / SQL) |
| --- | --- |
| AB | 1453 / 1453 |
| BC | 1647 / 1647 |
| MB | 414 / 414 |
| NB | 242 / 242 |
| NL | 162 / 162 |
| NS | 295 / 295 |
| NT | 17 / 17 |
| NU | 17 / 17 |
| ON | 4348 / 4348 |
| PE | 54 / 54 |
| QC | 2448 / 2448 |
| SK | 339 / 339 |
| YT | 18 / 18 |

### C04: M01, M06 by branch (officer's branch on orig_date, R10), snapshot 2026-09-30: MATCH

Cube query: `{"measures": ["loan_snapshots.m01_outstanding_loan_balance", "loan_snapshots.m06_90_day_delinquency_rate"], "dimensions": ["loan_snapshots.branch_id"], "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`


| Row | m01_outstanding_loan_balance (Cube / SQL) | m06_90_day_delinquency_rate (Cube / SQL) |
| --- | --- | --- |
| 101 | 644298953.348656 / 644298953.348656 | 0.267835 / 0.267835 |
| 102 | 342710369.452119 / 342710369.452119 | 0.131464 / 0.131464 |
| 103 | 491424833.317746 / 491424833.317746 | 0.215808 / 0.215808 |
| 104 | 462586408.184036 / 462586408.184036 | 0.282043 / 0.282043 |
| 105 | 323118869.995315 / 323118869.995315 | 0.303556 / 0.303556 |
| 106 | 387977395.086236 / 387977395.086236 | 0.191058 / 0.191058 |
| 107 | 167659487.016587 / 167659487.016587 | 0.085034 / 0.085034 |
| 108 | 299375777.952976 / 299375777.952976 | 0.226963 / 0.226963 |
| 109 | 183603222.792081 / 183603222.792081 | 0.167926 / 0.167926 |
| 110 | 132640482.689050 / 132640482.689050 | 0.214592 / 0.214592 |
| 111 | 111419677.411829 / 111419677.411829 | 0.526316 / 0.526316 |
| 112 | 104621158.181827 / 104621158.181827 | 0.134409 / 0.134409 |
| 113 | 79744838.196862 / 79744838.196862 | 0.370370 / 0.370370 |
| 114 | 49152280.581511 / 49152280.581511 | 0.281690 / 0.281690 |

### C05: M12, M13, M14, M15, M16, M18 by age band (primary, on orig_date), calendar 2025-Q1: MATCH

Cube query: `{"measures": ["new_loans.m12_new_loans", "new_loans.m13_new_loan_volume", "new_loans.m14_average_new_loan_size", "new_loans.m15_weighted_average_rate", "new_loans.m16_weighted_average_term", "new_loans.m18_usd_share_of_new_volume"], "dimensions": ["new_loans.age_band"], "timeDimensions": [{"dimension": "new_loans.orig_date", "dateRange": ["2025-01-01", "2025-03-31"]}]}`


| Row | m12_new_loans (Cube / SQL) | m13_new_loan_volume (Cube / SQL) | m14_average_new_loan_size (Cube / SQL) | m15_weighted_average_rate (Cube / SQL) | m16_weighted_average_term (Cube / SQL) | m18_usd_share_of_new_volume (Cube / SQL) |
| --- | --- | --- | --- | --- | --- | --- |
| 30 to 44 | 537 / 537 | 73204555.950000 / 73204555.950000 | 136321.333240 / 136321.333240 | 6.197942 / 6.197942 | 204.138316 / 204.138316 | 8.067607 / 8.067607 |
| 45 to 59 | 546 / 546 | 75157225.670000 / 75157225.670000 | 137650.596465 / 137650.596465 | 6.090643 / 6.090643 | 217.795953 / 217.795953 | 5.973645 / 5.973645 |
| 60 and over | 368 / 368 | 32265380.210000 / 32265380.210000 | 87677.663614 / 87677.663614 | 6.785691 / 6.785691 | 163.832659 / 163.832659 | 11.272702 / 11.272702 |
| under 30 | 196 / 196 | 18161050.460000 / 18161050.460000 | 92658.420714 / 92658.420714 | 6.482254 / 6.482254 | 185.508451 / 185.508451 | 15.803879 / 15.803879 |

### C06: M17 new borrowers by fiscal quarter, fiscal year 2025: MATCH

Cube query: `{"measures": ["new_borrowers.m17_new_borrowers"], "dimensions": ["new_borrowers.fiscal_quarter"], "filters": [{"member": "new_borrowers.fiscal_year", "operator": "equals", "values": ["2025"]}]}`


| Row | m17_new_borrowers (Cube / SQL) |
| --- | --- |
| 1 | 501 / 501 |
| 2 | 483 / 483 |
| 3 | 521 / 521 |
| 4 | 516 / 516 |

### C07: M19 applications received by channel, calendar year 2025: MATCH

Cube query: `{"measures": ["applications_received.m19_applications_received"], "dimensions": ["applications_received.channel"], "timeDimensions": [{"dimension": "applications_received.received_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`


| Row | m19_applications_received (Cube / SQL) |
| --- | --- |
| branch | 7011 / 7011 |
| broker | 3294 / 3294 |
| online | 5415 / 5415 |

### C08: M20, M21, M22, M23, M24 by channel, calendar year 2025 (decision_date): MATCH

Cube query: `{"measures": ["applications_decided.m20_applications_decided", "applications_decided.m21_approvals", "applications_decided.m22_approval_rate", "applications_decided.m23_decline_rate", "applications_decided.m24_withdrawals"], "dimensions": ["applications_decided.channel"], "timeDimensions": [{"dimension": "applications_decided.decision_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`


| Row | m20_applications_decided (Cube / SQL) | m21_approvals (Cube / SQL) | m22_approval_rate (Cube / SQL) | m23_decline_rate (Cube / SQL) | m24_withdrawals (Cube / SQL) |
| --- | --- | --- | --- | --- | --- |
| branch | 6360 / 6360 | 3282 / 3282 | 51.603774 / 51.603774 | 48.396226 / 48.396226 | 577 / 577 |
| broker | 2998 / 2998 | 1778 / 1778 | 59.306204 / 59.306204 | 40.693796 / 40.693796 | 269 / 269 |
| online | 4945 / 4945 | 2515 / 2515 | 50.859454 / 50.859454 | 49.140546 / 49.140546 | 467 / 467 |

### C09: M25 median days to decision by product, July 2024: MATCH

Cube query: `{"measures": ["applications_decided.m25_median_days_to_decision"], "dimensions": ["applications_decided.product_code"], "timeDimensions": [{"dimension": "applications_decided.decision_date", "dateRange": ["2024-07-01", "2024-07-31"]}]}`


| Row | m25_median_days_to_decision (Cube / SQL) |
| --- | --- |
| AUTO | 2 / 2 |
| MTG | 8 / 8 |
| PERS | 1 / 1 |
| SBL | 17 / 17 |

### C10: M26 pull-through rate by product, calendar year 2025: MATCH

Cube query: `{"measures": ["applications_decided.m26_pull_through_rate"], "dimensions": ["applications_decided.product_code"], "timeDimensions": [{"dimension": "applications_decided.decision_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`


| Row | m26_pull_through_rate (Cube / SQL) |
| --- | --- |
| AUTO | 89.525692 / 89.525692 |
| MTG | 89.983974 / 89.983974 |
| PERS | 90.224215 / 90.224215 |
| SBL | 89.917039 / 89.917039 |

### C11: M27, M28 by currency, fiscal year 2026 period 3: MATCH

Cube query: `{"measures": ["loan_payments_posted.m27_collections", "loan_payments_posted.m28_interest_collected"], "dimensions": ["loan_payments_posted.currency_code"], "filters": [{"member": "loan_payments_posted.fiscal_year", "operator": "equals", "values": ["2026"]}, {"member": "loan_payments_posted.fiscal_period", "operator": "equals", "values": ["3"]}]}`


| Row | m27_collections (Cube / SQL) | m28_interest_collected (Cube / SQL) |
| --- | --- | --- |
| CAD | 46349884.320000 / 46349884.320000 | 15664356.210000 / 15664356.210000 |
| USD | 4726997.300499 / 4726997.300499 | 1021765.383259 / 1021765.383259 |

### C12: M29, M30, M31 by month, July to September 2026 (R14: September all unjudged, so no rate and no missed count): MATCH

Cube query: `{"measures": ["loan_installments.m29_installments_due", "loan_installments.m30_on_time_payment_rate", "loan_installments.m31_missed_installments"], "timeDimensions": [{"dimension": "loan_installments.due_date", "granularity": "month", "dateRange": ["2026-07-01", "2026-09-30"]}]}`


| Row | m29_installments_due (Cube / SQL) | m30_on_time_payment_rate (Cube / SQL) | m31_missed_installments (Cube / SQL) |
| --- | --- | --- | --- |
| 2026-07-01T00:00:00.000 | 21969 / 21969 | 92.307342 / 92.307342 | 316 / 316 |
| 2026-08-01T00:00:00.000 | 22133 / 22133 | 92.264944 / 92.264944 | 301 / 301 |
| 2026-09-01T00:00:00.000 | 22511 / 22511 | null / null | null / null |

### C13: M32 (charge_offs), M33 (recoveries), M34 (loan_losses) by branch, calendar year 2024: three queries joined on branch: MATCH

Cube query: `{"measures": ["charge_offs.m32_gross_charge_offs"], "dimensions": ["charge_offs.branch_id"], "timeDimensions": [{"dimension": "charge_offs.event_date", "dateRange": ["2024-01-01", "2024-12-31"]}]}`

Cube query: `{"measures": ["recoveries.m33_recoveries"], "dimensions": ["recoveries.branch_id"], "timeDimensions": [{"dimension": "recoveries.event_date", "dateRange": ["2024-01-01", "2024-12-31"]}]}`

Cube query: `{"measures": ["loan_losses.m34_net_charge_offs"], "dimensions": ["loan_losses.branch_id"], "timeDimensions": [{"dimension": "loan_losses.event_date", "dateRange": ["2024-01-01", "2024-12-31"]}]}`


| Row | m32_gross_charge_offs (Cube / SQL) | m33_recoveries (Cube / SQL) | m34_net_charge_offs (Cube / SQL) |
| --- | --- | --- | --- |
| 101 | 2366404.089055 / 2366404.089055 | 629845.244560 / 629845.244560 | 1736558.844495 / 1736558.844495 |
| 102 | 887837.304407 / 887837.304407 | 340803.277106 / 340803.277106 | 547034.027301 / 547034.027301 |
| 103 | 484317.712929 / 484317.712929 | 62964.266100 / 62964.266100 | 421353.446829 / 421353.446829 |
| 104 | 1063957.462800 / 1063957.462800 | 185909.606916 / 185909.606916 | 878047.855884 / 878047.855884 |
| 105 | 1210774.660000 / 1210774.660000 | 380002.130000 / 380002.130000 | 830772.530000 / 830772.530000 |
| 106 | 1064083.060528 / 1064083.060528 | 87637.418856 / 87637.418856 | 976445.641672 / 976445.641672 |
| 107 | 538641.180000 / 538641.180000 | 69557.660000 / 69557.660000 | 469083.520000 / 469083.520000 |
| 108 | 719687.303250 / 719687.303250 | 29934.420000 / 29934.420000 | 689752.883250 / 689752.883250 |
| 109 | 418948.697752 / 418948.697752 | 49521.751428 / 49521.751428 | 369426.946324 / 369426.946324 |
| 110 | 1144931.810000 / 1144931.810000 | 29526.080000 / 29526.080000 | 1115405.730000 / 1115405.730000 |
| 111 | 103859.092690 / 103859.092690 | 53566.275437 / 53566.275437 | 50292.817253 / 50292.817253 |
| 112 | 708737.190000 / 708737.190000 | 3157.810000 / 3157.810000 | 705579.380000 / 705579.380000 |
| 113 | 11687.720000 / 11687.720000 | 5502.990000 / 5502.990000 | 6184.730000 / 6184.730000 |
| 114 | 175679.120000 / 175679.120000 | 23246.120000 / 23246.120000 | 152433 / 152433 |

### C14: M35, M39 by product family, calendar 2025-Q2 (R13): MATCH

Cube query: `{"measures": ["loan_yield_ratios.m35_net_charge_off_rate", "loan_yield_ratios.m39_portfolio_yield"], "dimensions": ["loan_yield_ratios.product_family"], "timeDimensions": [{"dimension": "loan_yield_ratios.period_date", "dateRange": ["2025-04-01", "2025-06-30"]}]}`


| Row | m35_net_charge_off_rate (Cube / SQL) | m39_portfolio_yield (Cube / SQL) |
| --- | --- | --- |
| business lending | 1.303512 / 1.303512 | 8.615326 / 8.615326 |
| consumer lending | 1.056159 / 1.056159 | 8.813719 / 8.813719 |
| mortgage lending | -0.023843 / -0.023843 | 4.288461 / 4.288461 |

### C15: M36 interest income by product, March 2025: MATCH

Cube query: `{"measures": ["interest_income.m36_interest_income"], "dimensions": ["interest_income.product_code"], "timeDimensions": [{"dimension": "interest_income.accrual_month_end", "dateRange": ["2025-03-01", "2025-03-31"]}]}`


| Row | m36_interest_income (Cube / SQL) |
| --- | --- |
| AUTO | 1117226.868484 / 1117226.868484 |
| MTG | 8562931.270000 / 8562931.270000 |
| PERS | 539454.268260 / 539454.268260 |
| SBL | 3145875.970946 / 3145875.970946 |

### C16: M37 net fee income by product family, March 2025: MATCH

Cube query: `{"measures": ["fee_income.m37_net_fee_income"], "dimensions": ["fee_income.product_family"], "timeDimensions": [{"dimension": "fee_income.fee_date", "dateRange": ["2025-03-01", "2025-03-31"]}]}`


| Row | m37_net_fee_income (Cube / SQL) |
| --- | --- |
| business lending | 287722.924500 / 287722.924500 |
| consumer lending | 19825.199700 / 19825.199700 |
| deposits | 29689.558310 / 29689.558310 |
| mortgage lending | 103585.620000 / 103585.620000 |

### C17: M38 gross revenue by segment (each part on its own date), March 2025: MATCH

Cube query: `{"measures": ["gross_revenue.m38_gross_revenue"], "dimensions": ["gross_revenue.segment"], "timeDimensions": [{"dimension": "gross_revenue.revenue_date", "dateRange": ["2025-03-01", "2025-03-31"]}]}`


| Row | m38_gross_revenue (Cube / SQL) |
| --- | --- |
| premier | 2155284.983440 / 2155284.983440 |
| private | 393500.205700 / 393500.205700 |
| retail | 7975735.414802 / 7975735.414802 |
| small_business | 3281791.076258 / 3281791.076258 |

### C18: M40, M41, M43 by currency, snapshot 2025-12-31: MATCH

Cube query: `{"measures": ["deposit_snapshots.m40_deposit_balance", "deposit_snapshots.m41_active_deposit_accounts", "deposit_snapshots.m43_average_deposit_balance"], "dimensions": ["deposit_snapshots.currency_code"], "timeDimensions": [{"dimension": "deposit_snapshots.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`


| Row | m40_deposit_balance (Cube / SQL) | m41_active_deposit_accounts (Cube / SQL) | m43_average_deposit_balance (Cube / SQL) |
| --- | --- | --- | --- |
| CAD | 348144444.570000 / 348144444.570000 | 16875 / 16875 | 20359.535999 / 20359.535999 |
| USD | 49066860.607884 / 49066860.607884 | 2263 / 2263 | 21454.628850 / 21454.628850 |

### C19: M48 loan-to-deposit ratio by currency, snapshot 2025-12-31: MATCH

Cube query: `{"measures": ["loan_to_deposit.m48_loan_to_deposit_ratio"], "dimensions": ["loan_to_deposit.currency_code"], "timeDimensions": [{"dimension": "loan_to_deposit.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`


| Row | m48_loan_to_deposit_ratio (Cube / SQL) |
| --- | --- |
| CAD | 936.884105 / 936.884105 |
| USD | 261.100012 / 261.100012 |

### C20: M42 depositors by product (customer counts once per product, R11), snapshot 2025-06-30: MATCH

Cube query: `{"measures": ["deposit_snapshot_holders.m42_depositors"], "dimensions": ["deposit_snapshot_holders.product_code"], "timeDimensions": [{"dimension": "deposit_snapshot_holders.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`


| Row | m42_depositors (Cube / SQL) |
| --- | --- |
| CHQ | 9864 / 9864 |
| GIC | 2486 / 2486 |
| SAV | 5595 / 5595 |

### C21: M45 (deposit_inflows), M46 (deposit_outflows), M47 (deposit_flows) by region (primary holder), February 2024: MATCH

Cube query: `{"measures": ["deposit_inflows.m45_deposit_inflows"], "dimensions": ["deposit_inflows.region_code"], "timeDimensions": [{"dimension": "deposit_inflows.txn_date", "dateRange": ["2024-02-01", "2024-02-29"]}]}`

Cube query: `{"measures": ["deposit_outflows.m46_deposit_outflows"], "dimensions": ["deposit_outflows.region_code"], "timeDimensions": [{"dimension": "deposit_outflows.txn_date", "dateRange": ["2024-02-01", "2024-02-29"]}]}`

Cube query: `{"measures": ["deposit_flows.m47_net_deposit_flow"], "dimensions": ["deposit_flows.region_code"], "timeDimensions": [{"dimension": "deposit_flows.txn_date", "dateRange": ["2024-02-01", "2024-02-29"]}]}`


| Row | m45_deposit_inflows (Cube / SQL) | m46_deposit_outflows (Cube / SQL) | m47_net_deposit_flow (Cube / SQL) |
| --- | --- | --- | --- |
| AB | 8820708.922793 / 8820708.922793 | 9177697.961001 / 9177697.961001 | -356989.038208 / -356989.038208 |
| BC | 11263801.251488 / 11263801.251488 | 11475712.818016 / 11475712.818016 | -211911.566528 / -211911.566528 |
| MB | 2493531.850559 / 2493531.850559 | 2617021.033042 / 2617021.033042 | -123489.182483 / -123489.182483 |
| NB | 1517848.297501 / 1517848.297501 | 1590223.408570 / 1590223.408570 | -72375.111069 / -72375.111069 |
| NL | 947959.386731 / 947959.386731 | 984353.099695 / 984353.099695 | -36393.712964 / -36393.712964 |
| NS | 1805507.296837 / 1805507.296837 | 1838244.366273 / 1838244.366273 | -32737.069436 / -32737.069436 |
| NT | 80502.370000 / 80502.370000 | 81233.400000 / 81233.400000 | -731.030000 / -731.030000 |
| NU | 162290.250000 / 162290.250000 | 139772.580000 / 139772.580000 | 22517.670000 / 22517.670000 |
| ON | 28363910.785906 / 28363910.785906 | 29539519.695489 / 29539519.695489 | -1175608.909583 / -1175608.909583 |
| PE | 451491.524043 / 451491.524043 | 483487.819104 / 483487.819104 | -31996.295061 / -31996.295061 |
| QC | 15061667.455815 / 15061667.455815 | 15596210.980528 / 15596210.980528 | -534543.524713 / -534543.524713 |
| SK | 2352620.112130 / 2352620.112130 | 2217440.319981 / 2217440.319981 | 135179.792149 / 135179.792149 |
| YT | 143784.680000 / 143784.680000 | 218826 / 218826 | -75041.320000 / -75041.320000 |

### C22: M49, M51, M52 by segment (customer's own, on snapshot date), snapshot 2026-09-30: MATCH

Cube query: `{"measures": ["active_customers.m49_active_customers", "active_customers.m51_multi_product_customers", "active_customers.m52_products_per_active_customer"], "dimensions": ["active_customers.segment"], "timeDimensions": [{"dimension": "active_customers.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`


| Row | m49_active_customers (Cube / SQL) | m51_multi_product_customers (Cube / SQL) | m52_products_per_active_customer (Cube / SQL) |
| --- | --- | --- | --- |
| premier | 3419 / 3419 | 2489 / 2489 | 2.454811 / 2.454811 |
| private | 764 / 764 | 527 / 527 | 2.365183 / 2.365183 |
| retail | 12065 / 12065 | 8455 / 8455 | 2.396933 / 2.396933 |
| small_business | 2063 / 2063 | 1600 / 1600 | 2.686379 / 2.686379 |

### C23: M53 households with an active loan, snapshot 2024-11-30: MATCH

Cube query: `{"measures": ["households_with_active_loan.m53_households_with_an_active_loan"], "timeDimensions": [{"dimension": "households_with_active_loan.snapshot_date", "dateRange": ["2024-11-30", "2024-11-30"]}]}`


| Row | m53_households_with_an_active_loan (Cube / SQL) |
| --- | --- |
| all | 3722 / 3722 |

### C24: M54 support calls by reason code, January 2025: MATCH

Cube query: `{"measures": ["support_calls.m54_support_calls"], "dimensions": ["support_calls.reason_code"], "timeDimensions": [{"dimension": "support_calls.call_date", "dateRange": ["2025-01-01", "2025-01-31"]}]}`


| Row | m54_support_calls (Cube / SQL) |
| --- | --- |
| ACCOUNT_UPDATE | 73 / 73 |
| BALANCE | 118 / 118 |
| CARD | 75 / 75 |
| COMPLAINT | 21 / 21 |
| FRAUD | 32 / 32 |
| LOAN | 58 / 58 |
| ONLINE_ACCESS | 75 / 75 |
| OTHER | 23 / 23 |
| PAYMENT | 111 / 111 |

### C25: M55 calls per 1,000 active customers by age band, January 2025: MATCH

Cube query: `{"measures": ["calls_per_active_customer.m55_calls_per_1000_active_customers"], "dimensions": ["calls_per_active_customer.age_band"], "timeDimensions": [{"dimension": "calls_per_active_customer.period_date", "dateRange": ["2025-01-01", "2025-01-31"]}]}`


| Row | m55_calls_per_1000_active_customers (Cube / SQL) |
| --- | --- |
| 30 to 44 | 39.523916 / 39.523916 |
| 45 to 59 | 44.082980 / 44.082980 |
| 60 and over | 40.722762 / 40.722762 |
| under 30 | 45.311517 / 45.311517 |

### C26: M56 complaints opened and M57 resolved within 15 days by category, calendar year 2025: MATCH

Cube query: `{"measures": ["complaints_opened.m56_complaints_opened"], "dimensions": ["complaints_opened.category"], "timeDimensions": [{"dimension": "complaints_opened.opened_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`


| Row | m56_complaints_opened (Cube / SQL) |
| --- | --- |
| account_access | 112 / 112 |
| branch_experience | 72 / 72 |
| fees | 243 / 243 |
| fraud_dispute | 96 / 96 |
| loan_servicing | 188 / 188 |
| other | 78 / 78 |
| service_quality | 187 / 187 |

### C27: M57 complaints resolved within 15 days by category, calendar year 2025: MATCH

Cube query: `{"measures": ["complaints_resolved.m57_complaints_resolved_within_15_days"], "dimensions": ["complaints_resolved.category"], "timeDimensions": [{"dimension": "complaints_resolved.resolved_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`


| Row | m57_complaints_resolved_within_15_days (Cube / SQL) |
| --- | --- |
| account_access | 66.336634 / 66.336634 |
| branch_experience | 72.307692 / 72.307692 |
| fees | 69.333333 / 69.333333 |
| fraud_dispute | 61.702128 / 61.702128 |
| loan_servicing | 63.888889 / 63.888889 |
| other | 67.692308 / 67.692308 |
| service_quality | 68.750000 / 68.750000 |

### C28: M58, M59, M60 by campaign channel, calendar 2024-Q4: MATCH

Cube query: `{"measures": ["campaign_contacts.m58_campaign_contacts", "campaign_contacts.m59_campaign_response_rate", "campaign_contacts.m60_consent_breaches"], "dimensions": ["campaign_contacts.campaign_channel"], "timeDimensions": [{"dimension": "campaign_contacts.contact_date", "dateRange": ["2024-10-01", "2024-12-31"]}]}`


| Row | m58_campaign_contacts (Cube / SQL) | m59_campaign_response_rate (Cube / SQL) | m60_consent_breaches (Cube / SQL) |
| --- | --- | --- | --- |
| email | 3426 / 3426 | 3.064799 / 3.064799 | 81 / 81 |
| mail | 2569 / 2569 | 1.868431 / 1.868431 | 90 / 90 |

### C29: M44 new deposit accounts by fiscal quarter, fiscal year 2025: MATCH

Cube query: `{"measures": ["new_deposit_accounts.m44_new_deposit_accounts"], "dimensions": ["new_deposit_accounts.fiscal_quarter"], "filters": [{"member": "new_deposit_accounts.fiscal_year", "operator": "equals", "values": ["2025"]}]}`


| Row | m44_new_deposit_accounts (Cube / SQL) |
| --- | --- |
| 1 | 731 / 731 |
| 2 | 753 / 753 |
| 3 | 769 / 769 |
| 4 | 809 / 809 |

### C30: M50 new customers by fiscal quarter, fiscal year 2024 (FY2024 starts 2023-10-29: R4 drops 2023-10-29 to 2023-10-31): MATCH

Cube query: `{"measures": ["new_customers.m50_new_customers"], "dimensions": ["new_customers.fiscal_quarter"], "filters": [{"member": "new_customers.fiscal_year", "operator": "equals", "values": ["2024"]}]}`


| Row | m50_new_customers (Cube / SQL) |
| --- | --- |
| 1 | 404 / 404 |
| 2 | 509 / 509 |
| 3 | 587 / 587 |
| 4 | 670 / 670 |

### C31: M01, M02 by collateral type (loan counted under each type it holds; 'none' = no collateral), snapshot 2025-06-30: MATCH

Cube query: `{"measures": ["loan_snapshots.m01_outstanding_loan_balance", "loan_snapshots.m02_active_loans"], "dimensions": ["loan_collateral_types.collateral_type"], "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`


| Row | m01_outstanding_loan_balance (Cube / SQL) | m02_active_loans (Cube / SQL) |
| --- | --- | --- |
| cash_deposit | 146762752.727106 / 146762752.727106 | 970 / 970 |
| commercial_real_estate | 22436902.440490 / 22436902.440490 | 184 / 184 |
| equipment | 23477162.514830 / 23477162.514830 | 181 / 181 |
| none | 441222486.681368 / 441222486.681368 | 7286 / 7286 |
| real_estate | 2435179105.930000 / 2435179105.930000 | 6575 / 6575 |
| receivables | 23184384.792032 / 23184384.792032 | 189 / 189 |
| vehicle | 180354349.926682 / 180354349.926682 | 6176 / 6176 |

### C32: R15 helpers r15_m12 (loans originated) with M12 by region, June 2025: MATCH

Cube query: `{"measures": ["new_loans.m12_new_loans", "new_loans.r15_m12_customers"], "dimensions": ["new_loans.region_code"], "timeDimensions": [{"dimension": "new_loans.orig_date", "dateRange": ["2025-06-01", "2025-06-30"]}]}`


| Row | m12_new_loans (Cube / SQL) | r15_m12_customers (Cube / SQL) |
| --- | --- | --- |
| AB | 76 / 76 | 93 / 93 |
| BC | 67 / 67 | 85 / 85 |
| MB | 18 / 18 | 22 / 22 |
| NB | 16 / 16 | 21 / 21 |
| NL | 8 / 8 | 9 / 9 |
| NS | 10 / 10 | 12 / 12 |
| NT | 2 / 2 | 3 / 3 |
| NU | 1 / 1 | 1 / 1 |
| ON | 225 / 225 | 277 / 277 |
| PE | 3 / 3 | 3 / 3 |
| QC | 115 / 115 | 138 / 138 |
| SK | 17 / 17 | 24 / 24 |
| YT | 1 / 1 | 2 / 2 |

### C33: M40 deposit balance grouped by month (one row per month-end), January to March 2024: MATCH

Cube query: `{"measures": ["deposit_snapshots.m40_deposit_balance"], "timeDimensions": [{"dimension": "deposit_snapshots.snapshot_date", "granularity": "month", "dateRange": ["2024-01-01", "2024-03-31"]}]}`


| Row | m40_deposit_balance (Cube / SQL) |
| --- | --- |
| 2024-01-01T00:00:00.000 | 338938586.476524 / 338938586.476524 |
| 2024-02-01T00:00:00.000 | 337705379.295968 / 337705379.295968 |
| 2024-03-01T00:00:00.000 | 344959661.508949 / 344959661.508949 |

### C34: M26 by decision day, 2026-07-29 to 2026-08-04 (judged up to 2026-08-01, not from 2026-08-02): MATCH

Cube query: `{"measures": ["applications_decided.m26_pull_through_rate"], "timeDimensions": [{"dimension": "applications_decided.decision_date", "granularity": "day", "dateRange": ["2026-07-29", "2026-08-04"]}]}`


| Row | m26_pull_through_rate (Cube / SQL) |
| --- | --- |
| 2026-07-29T00:00:00.000 | 90.909091 / 90.909091 |
| 2026-07-30T00:00:00.000 | 87.500000 / 87.500000 |
| 2026-07-31T00:00:00.000 | 82.352941 / 82.352941 |
| 2026-08-01T00:00:00.000 | 85.714286 / 85.714286 |
| 2026-08-02T00:00:00.000 | null / null |
| 2026-08-03T00:00:00.000 | null / null |
| 2026-08-04T00:00:00.000 | null / null |

### C35: M30, M31 by product, September 2026 (all installments unjudged: null in every row, R14): MATCH

Cube query: `{"measures": ["loan_installments.m29_installments_due", "loan_installments.m30_on_time_payment_rate", "loan_installments.m31_missed_installments"], "dimensions": ["loan_installments.product_code"], "timeDimensions": [{"dimension": "loan_installments.due_date", "dateRange": ["2026-09-01", "2026-09-30"]}]}`


| Row | m29_installments_due (Cube / SQL) | m30_on_time_payment_rate (Cube / SQL) | m31_missed_installments (Cube / SQL) |
| --- | --- | --- | --- |
| AUTO | 7905 / 7905 | null / null | null / null |
| MTG | 7795 / 7795 | null / null | null / null |
| PERS | 5271 / 5271 | null / null | null / null |
| SBL | 1540 / 1540 | null / null | null / null |

### C36: M17 by product (loans originated on the customer's first orig_date), calendar 2025: MATCH

Cube query: `{"measures": ["new_borrowers.m17_new_borrowers"], "dimensions": ["new_borrowers.product_code"], "timeDimensions": [{"dimension": "new_borrowers.first_orig_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`


| Row | m17_new_borrowers (Cube / SQL) |
| --- | --- |
| AUTO | 717 / 717 |
| MTG | 395 / 395 |
| PERS | 589 / 589 |
| SBL | 373 / 373 |

### C37: R25: M07, M08, M09 by officer at 2026-09-30 (0, not null, for officers with active loans and no delinquency), with r15_m08: MATCH

Cube query: `{"measures": ["loan_snapshots.m07_30_day_delinquent_balance", "loan_snapshots.m08_90_day_delinquent_balance", "loan_snapshots.m09_90_day_delinquent_balance_share", "loan_snapshots.r15_m08_customers"], "dimensions": ["loan_snapshots.officer_id"], "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`


| Row | m07_30_day_delinquent_balance (Cube / SQL) | m08_90_day_delinquent_balance (Cube / SQL) | m09_90_day_delinquent_balance_share (Cube / SQL) | r15_m08_customers (Cube / SQL) |
| --- | --- | --- | --- | --- |
| 301 | 52286.377368 / 52286.377368 | 10740.720000 / 10740.720000 | 0.015307 / 0.015307 | 592 / 592 |
| 302 | 619845.563735 / 619845.563735 | 585588.662665 / 585588.662665 | 0.598795 / 0.598795 | 853 / 853 |
| 303 | 12222.990000 / 12222.990000 | 5159.540000 / 5159.540000 | 0.022285 / 0.022285 | 207 / 207 |
| 304 | 0 / 0 | 0 / 0 | 0 / 0 | 47 / 47 |
| 305 | 0 / 0 | 0 / 0 | 0 / 0 | 61 / 61 |
| 306 | 673198.843873 / 673198.843873 | 0 / 0 | 0 / 0 | 798 / 798 |
| 307 | 1834.900000 / 1834.900000 | 0 / 0 | 0 / 0 | 329 / 329 |
| 308 | 439180.695272 / 439180.695272 | 424124.710000 / 424124.710000 | 0.705586 / 0.705586 | 454 / 454 |
| 309 | 602024.242303 / 602024.242303 | 487394.602303 / 487394.602303 | 0.647472 / 0.647472 | 562 / 562 |
| 310 | 706435.480000 / 706435.480000 | 513288.770000 / 513288.770000 | 0.877851 / 0.877851 | 354 / 354 |
| 311 | 253708.486269 / 253708.486269 | 124740.080000 / 124740.080000 | 0.172955 / 0.172955 | 581 / 581 |
| 312 | 87138.970000 / 87138.970000 | 17139.590000 / 17139.590000 | 0.027500 / 0.027500 | 513 / 513 |
| 313 | 35579.783769 / 35579.783769 | 0 / 0 | 0 / 0 | 531 / 531 |
| 314 | 875573.419516 / 875573.419516 | 871783.269516 / 871783.269516 | 1.087397 / 1.087397 | 678 / 678 |
| 315 | 592404.689043 / 592404.689043 | 570869.380000 / 570869.380000 | 0.672909 / 0.672909 | 652 / 652 |
| 316 | 426312.020000 / 426312.020000 | 368382.620000 / 368382.620000 | 0.355008 / 0.355008 | 862 / 862 |
| 317 | 85036.620000 / 85036.620000 | 0 / 0 | 0 / 0 | 549 / 549 |
| 318 | 418168.160000 / 418168.160000 | 280066.290000 / 280066.290000 | 0.547557 / 0.547557 | 341 / 341 |
| 319 | 57909.500000 / 57909.500000 | 0 / 0 | 0 / 0 | 254 / 254 |
| 320 | 103593.880000 / 103593.880000 | 0 / 0 | 0 / 0 | 357 / 357 |
| 321 | 118710.998726 / 118710.998726 | 0 / 0 | 0 / 0 | 587 / 587 |
| 322 | 275771.850017 / 275771.850017 | 0 / 0 | 0 / 0 | 536 / 536 |
| 323 | 106060.359713 / 106060.359713 | 90108.640000 / 90108.640000 | 0.117767 / 0.117767 | 595 / 595 |
| 324 | 640404.084301 / 640404.084301 | 475566.034033 / 475566.034033 | 0.484649 / 0.484649 | 806 / 806 |
| 325 | 0 / 0 | 0 / 0 | 0 / 0 | 109 / 109 |
| 326 | 20961.940000 / 20961.940000 | 0 / 0 | 0 / 0 | 556 / 556 |
| 327 | 0 / 0 | 0 / 0 | 0 / 0 | 26 / 26 |
| 328 | 423800.382344 / 423800.382344 | 17964.570000 / 17964.570000 | 0.025616 / 0.025616 | 553 / 553 |
| 329 | 795445.530000 / 795445.530000 | 6024.080000 / 6024.080000 | 0.005381 / 0.005381 | 850 / 850 |
| 330 | 31512.030000 / 31512.030000 | 0 / 0 | 0 / 0 | 557 / 557 |
| 331 | 44483.680000 / 44483.680000 | 1964.520000 / 1964.520000 | 0.002275 / 0.002275 | 744 / 744 |
| 332 | 85784.410000 / 85784.410000 | 7378.570000 / 7378.570000 | 0.015839 / 0.015839 | 305 / 305 |
| 333 | 141227.560000 / 141227.560000 | 0 / 0 | 0 / 0 | 778 / 778 |
| 334 | 682836.110000 / 682836.110000 | 273265.760000 / 273265.760000 | 0.372402 / 0.372402 | 564 / 564 |
| 335 | 249004.835630 / 249004.835630 | 19058.230000 / 19058.230000 | 0.027467 / 0.027467 | 583 / 583 |
| 336 | 354951.935931 / 354951.935931 | 131174.875931 / 131174.875931 | 0.145523 / 0.145523 | 807 / 807 |
| 337 | 42097.948299 / 42097.948299 | 0 / 0 | 0 / 0 | 348 / 348 |
| 338 | 739351.550000 / 739351.550000 | 512351.550000 / 512351.550000 | 0.445906 / 0.445906 | 870 / 870 |
| 339 | 546505.419437 / 546505.419437 | 330.020000 / 330.020000 | 0.000637 / 0.000637 | 331 / 331 |
| 340 | 103453.920000 / 103453.920000 | 0 / 0 | 0 / 0 | 581 / 581 |
| 341 | 118738.240000 / 118738.240000 | 2812.090000 / 2812.090000 | 0.002825 / 0.002825 | 794 / 794 |
| 342 | 388827.760000 / 388827.760000 | 123200 / 123200 | 0.195840 / 0.195840 | 511 / 511 |
| 343 | 66562.219310 / 66562.219310 | 0 / 0 | 0 / 0 | 137 / 137 |
| 344 | 278619.214874 / 278619.214874 | 69387.560000 / 69387.560000 | 0.071183 / 0.071183 | 724 / 724 |
| 345 | 119533.830000 / 119533.830000 | 0 / 0 | 0 / 0 | 201 / 201 |
| 346 | 141415.440000 / 141415.440000 | 0 / 0 | 0 / 0 | 731 / 731 |
| 347 | 481394.623561 / 481394.623561 | 419754.740000 / 419754.740000 | 0.521027 / 0.521027 | 663 / 663 |
| 348 | 415915.872086 / 415915.872086 | 76205.562086 / 76205.562086 | 0.091468 / 0.091468 | 734 / 734 |
| 349 | 296696.850000 / 296696.850000 | 34484.980000 / 34484.980000 | 0.055053 / 0.055053 | 588 / 588 |
| 350 | 125540.040000 / 125540.040000 | 87635.950000 / 87635.950000 | 0.113504 / 0.113504 | 627 / 627 |
| 351 | 48319.040000 / 48319.040000 | 0 / 0 | 0 / 0 | 666 / 666 |
| 352 | 263495.391982 / 263495.391982 | 0 / 0 | 0 / 0 | 575 / 575 |
| 353 | 0 / 0 | 0 / 0 | 0 / 0 | 141 / 141 |
| 354 | 373450.390000 / 373450.390000 | 317176.110000 / 317176.110000 | 0.464946 / 0.464946 | 655 / 655 |
| 355 | 238582.989592 / 238582.989592 | 0 / 0 | 0 / 0 | 387 / 387 |
| 356 | 672271.790000 / 672271.790000 | 638326.390000 / 638326.390000 | 1.263611 / 1.263611 | 491 / 491 |
| 357 | 87807.284050 / 87807.284050 | 0 / 0 | 0 / 0 | 485 / 485 |
| 358 | 40822.640000 / 40822.640000 | 2657.220000 / 2657.220000 | 0.008080 / 0.008080 | 323 / 323 |
| 359 | 0 / 0 | 0 / 0 | 0 / 0 | 101 / 101 |
| 360 | 469938.189588 / 469938.189588 | 425659.890000 / 425659.890000 | 1.015470 / 1.015470 | 452 / 452 |
| 361 | 269453.534650 / 269453.534650 | 246857.110000 / 246857.110000 | 0.708429 / 0.708429 | 341 / 341 |
| 362 | 14475.930000 / 14475.930000 | 0 / 0 | 0 / 0 | 103 / 103 |

### C38: R25: M11 by product at 2026-09-30 (PERS has no collateral: 0, not null), with r15_m11: MATCH

Cube query: `{"measures": ["loan_snapshots.m11_secured_balance_share", "loan_snapshots.r15_m11_customers"], "dimensions": ["loan_snapshots.product_code"], "timeDimensions": [{"dimension": "loan_snapshots.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`


| Row | m11_secured_balance_share (Cube / SQL) | r15_m11_customers (Cube / SQL) |
| --- | --- | --- |
| AUTO | 100 / 100 | 7144 / 7144 |
| MTG | 100 / 100 | 7921 / 7921 |
| PERS | 0 / 0 | 4913 / 4913 |
| SBL | 14.230416 / 14.230416 | 4105 / 4105 |

### C39: R25: M18 by product, calendar 2025 (products without USD loans: 0, not null), with r15_m18: MATCH

Cube query: `{"measures": ["new_loans.m18_usd_share_of_new_volume", "new_loans.r15_m18_customers"], "dimensions": ["new_loans.product_code"], "timeDimensions": [{"dimension": "new_loans.orig_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`


| Row | m18_usd_share_of_new_volume (Cube / SQL) | r15_m18_customers (Cube / SQL) |
| --- | --- | --- |
| AUTO | 17.963024 / 17.963024 | 2504 / 2504 |
| MTG | 0 / 0 | 1592 / 1592 |
| PERS | 18.609820 / 18.609820 | 2059 / 2059 |
| SBL | 16.772116 / 16.772116 | 1618 / 1618 |

### C40: R25: M32 queried alone by region and month, Jan to Mar 2025 (no row where the group has no charge-offs), with r15_m32: MATCH

Cube query: `{"measures": ["charge_offs.m32_gross_charge_offs", "charge_offs.r15_m32_customers"], "dimensions": ["charge_offs.region_code"], "timeDimensions": [{"dimension": "charge_offs.event_date", "granularity": "month", "dateRange": ["2025-01-01", "2025-03-31"]}]}`


| Row | m32_gross_charge_offs (Cube / SQL) | r15_m32_customers (Cube / SQL) |
| --- | --- | --- |
| AB, 2025-01-01T00:00:00.000 | 13727.791913 / 13727.791913 | 1 / 1 |
| AB, 2025-02-01T00:00:00.000 | 149447.990000 / 149447.990000 | 5 / 5 |
| AB, 2025-03-01T00:00:00.000 | 458741.263290 / 458741.263290 | 9 / 9 |
| BC, 2025-01-01T00:00:00.000 | 129649.808630 / 129649.808630 | 4 / 4 |
| BC, 2025-02-01T00:00:00.000 | 10099.740000 / 10099.740000 | 1 / 1 |
| BC, 2025-03-01T00:00:00.000 | 504867.921613 / 504867.921613 | 2 / 2 |
| MB, 2025-01-01T00:00:00.000 | 79226.330000 / 79226.330000 | 1 / 1 |
| MB, 2025-02-01T00:00:00.000 | 92586.080000 / 92586.080000 | 1 / 1 |
| NB, 2025-03-01T00:00:00.000 | 10042.490000 / 10042.490000 | 1 / 1 |
| NS, 2025-02-01T00:00:00.000 | 5821.660000 / 5821.660000 | 1 / 1 |
| ON, 2025-01-01T00:00:00.000 | 104261.880000 / 104261.880000 | 6 / 6 |
| ON, 2025-02-01T00:00:00.000 | 135676.940952 / 135676.940952 | 5 / 5 |
| ON, 2025-03-01T00:00:00.000 | 304340.655630 / 304340.655630 | 7 / 7 |
| QC, 2025-01-01T00:00:00.000 | 40695.300000 / 40695.300000 | 2 / 2 |
| QC, 2025-02-01T00:00:00.000 | 690371.080000 / 690371.080000 | 7 / 7 |
| QC, 2025-03-01T00:00:00.000 | 216886.660000 / 216886.660000 | 3 / 3 |

### C41: R25: M33 queried alone by region and month, Jan to Mar 2025 (no row without recoveries), with r15_m33: MATCH

Cube query: `{"measures": ["recoveries.m33_recoveries", "recoveries.r15_m33_customers"], "dimensions": ["recoveries.region_code"], "timeDimensions": [{"dimension": "recoveries.event_date", "granularity": "month", "dateRange": ["2025-01-01", "2025-03-31"]}]}`


| Row | m33_recoveries (Cube / SQL) | r15_m33_customers (Cube / SQL) |
| --- | --- | --- |
| AB, 2025-01-01T00:00:00.000 | 31553.920000 / 31553.920000 | 2 / 2 |
| AB, 2025-02-01T00:00:00.000 | 31946.740000 / 31946.740000 | 2 / 2 |
| AB, 2025-03-01T00:00:00.000 | 534.500000 / 534.500000 | 1 / 1 |
| BC, 2025-01-01T00:00:00.000 | 230.510000 / 230.510000 | 1 / 1 |
| BC, 2025-02-01T00:00:00.000 | 575.290000 / 575.290000 | 3 / 3 |
| BC, 2025-03-01T00:00:00.000 | 20217.720640 / 20217.720640 | 1 / 1 |
| MB, 2025-01-01T00:00:00.000 | 236.630000 / 236.630000 | 1 / 1 |
| MB, 2025-03-01T00:00:00.000 | 9549.540000 / 9549.540000 | 1 / 1 |
| NS, 2025-01-01T00:00:00.000 | 95101.200000 / 95101.200000 | 1 / 1 |
| NS, 2025-03-01T00:00:00.000 | 1365.200000 / 1365.200000 | 1 / 1 |
| ON, 2025-01-01T00:00:00.000 | 20923.520000 / 20923.520000 | 5 / 5 |
| ON, 2025-02-01T00:00:00.000 | 745259.430987 / 745259.430987 | 6 / 6 |
| ON, 2025-03-01T00:00:00.000 | 167507.950000 / 167507.950000 | 6 / 6 |
| QC, 2025-01-01T00:00:00.000 | 181387.294632 / 181387.294632 | 5 / 5 |
| QC, 2025-02-01T00:00:00.000 | 1032.060000 / 1032.060000 | 2 / 2 |
| QC, 2025-03-01T00:00:00.000 | 5111.441752 / 5111.441752 | 3 / 3 |
| SK, 2025-01-01T00:00:00.000 | 960.340000 / 960.340000 | 1 / 1 |

### C42: R25: M46 by product and day, 2025-06-01 to 06-07 (no row on days without posted debits), with r15_m46: MATCH

Cube query: `{"measures": ["deposit_outflows.m46_deposit_outflows", "deposit_outflows.r15_m46_customers"], "dimensions": ["deposit_outflows.product_code"], "timeDimensions": [{"dimension": "deposit_outflows.txn_date", "granularity": "day", "dateRange": ["2025-06-01", "2025-06-07"]}]}`


| Row | m46_deposit_outflows (Cube / SQL) | r15_m46_customers (Cube / SQL) |
| --- | --- | --- |
| CHQ, 2025-06-01T00:00:00.000 | 3582066.772600 / 3582066.772600 | 1598 / 1598 |
| CHQ, 2025-06-02T00:00:00.000 | 3548518.447966 / 3548518.447966 | 1655 / 1655 |
| CHQ, 2025-06-03T00:00:00.000 | 3404098.896739 / 3404098.896739 | 1598 / 1598 |
| CHQ, 2025-06-04T00:00:00.000 | 3550688.802080 / 3550688.802080 | 1614 / 1614 |
| CHQ, 2025-06-05T00:00:00.000 | 3472641.118264 / 3472641.118264 | 1566 / 1566 |
| CHQ, 2025-06-06T00:00:00.000 | 3391319.550226 / 3391319.550226 | 1523 / 1523 |
| CHQ, 2025-06-07T00:00:00.000 | 3439542.547987 / 3439542.547987 | 1612 / 1612 |
| GIC, 2025-06-01T00:00:00.000 | 41676.760000 / 41676.760000 | 1 / 1 |
| GIC, 2025-06-02T00:00:00.000 | 1516.170000 / 1516.170000 | 1 / 1 |
| GIC, 2025-06-04T00:00:00.000 | 52937.780000 / 52937.780000 | 2 / 2 |
| GIC, 2025-06-05T00:00:00.000 | 162739.140000 / 162739.140000 | 4 / 4 |
| GIC, 2025-06-07T00:00:00.000 | 70392.570000 / 70392.570000 | 3 / 3 |
| SAV, 2025-06-01T00:00:00.000 | 66900.637800 / 66900.637800 | 51 / 51 |
| SAV, 2025-06-02T00:00:00.000 | 29637.126566 / 29637.126566 | 32 / 32 |
| SAV, 2025-06-03T00:00:00.000 | 85151.316204 / 85151.316204 | 47 / 47 |
| SAV, 2025-06-04T00:00:00.000 | 53235.454180 / 53235.454180 | 48 / 48 |
| SAV, 2025-06-05T00:00:00.000 | 59604.121808 / 59604.121808 | 44 / 44 |
| SAV, 2025-06-06T00:00:00.000 | 79776.423808 / 79776.423808 | 68 / 68 |
| SAV, 2025-06-07T00:00:00.000 | 64821.228519 / 64821.228519 | 43 / 43 |

### C43: R15 helpers r15_m30 / r15_m31 (customers on judged installments' loans) and r15_m29 by product, August 2026: MATCH

Cube query: `{"measures": ["loan_installments.r15_m29_customers", "loan_installments.r15_m30_customers", "loan_installments.r15_m31_customers"], "dimensions": ["loan_installments.product_code"], "timeDimensions": [{"dimension": "loan_installments.due_date", "dateRange": ["2026-08-15", "2026-09-15"]}]}`


| Row | r15_m29_customers (Cube / SQL) | r15_m30_customers (Cube / SQL) | r15_m31_customers (Cube / SQL) |
| --- | --- | --- | --- |
| AUTO | 6974 / 6974 | 4291 / 4291 | 4291 / 4291 |
| MTG | 7813 / 7813 | 5087 / 5087 | 5087 / 5087 |
| PERS | 4815 / 4815 | 2908 / 2908 | 2908 / 2908 |
| SBL | 1692 / 1692 | 979 / 979 | 979 / 979 |

### C44: R15 helpers r15_m58 / r15_m60 (consented vs non-consented contacted customers) by campaign channel, 2024-Q4: MATCH

Cube query: `{"measures": ["campaign_contacts.r15_m58_customers", "campaign_contacts.r15_m60_customers"], "dimensions": ["campaign_contacts.campaign_channel"], "timeDimensions": [{"dimension": "campaign_contacts.contact_date", "dateRange": ["2024-10-01", "2024-12-31"]}]}`


| Row | r15_m58_customers (Cube / SQL) | r15_m60_customers (Cube / SQL) |
| --- | --- | --- |
| email | 3357 / 3357 | 81 / 81 |
| mail | 2446 / 2446 | 90 / 90 |

### C45: R15 helpers r15_m35 / r15_m39 (customers on loans in the month-end balances) by product family, 2025-Q2: MATCH

Cube query: `{"measures": ["loan_yield_ratios.r15_m35_customers", "loan_yield_ratios.r15_m39_customers"], "dimensions": ["loan_yield_ratios.product_family"], "timeDimensions": [{"dimension": "loan_yield_ratios.period_date", "dateRange": ["2025-04-01", "2025-06-30"]}]}`


| Row | r15_m35_customers (Cube / SQL) | r15_m39_customers (Cube / SQL) |
| --- | --- | --- |
| business lending | 3073 / 3073 | 3073 / 3073 |
| consumer lending | 8096 / 8096 | 8096 / 8096 |
| mortgage lending | 6796 / 6796 | 6796 / 6796 |

### C46: R15 helpers r15_m22 (decided) and r15_m24 (withdrawn) by channel, calendar 2025: MATCH

Cube query: `{"measures": ["applications_decided.r15_m22_customers", "applications_decided.r15_m24_customers"], "dimensions": ["applications_decided.channel"], "timeDimensions": [{"dimension": "applications_decided.decision_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`


| Row | r15_m22_customers (Cube / SQL) | r15_m24_customers (Cube / SQL) |
| --- | --- | --- |
| branch | 4999 / 4999 | 565 / 565 |
| broker | 2699 / 2699 | 267 / 267 |
| online | 4235 / 4235 | 456 / 456 |

### C47: R15 helpers r15_m40 (all accounts) and r15_m43 (active accounts) by currency, 2025-12-31; r15_m48 (deposit side): MATCH

Cube query: `{"measures": ["deposit_snapshots.r15_m40_customers", "deposit_snapshots.r15_m43_customers"], "dimensions": ["deposit_snapshots.currency_code"], "timeDimensions": [{"dimension": "deposit_snapshots.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`

Cube query: `{"measures": ["loan_to_deposit.r15_m48_customers"], "dimensions": ["loan_to_deposit.currency_code"], "timeDimensions": [{"dimension": "loan_to_deposit.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`


| Row | r15_m40_customers (Cube / SQL) | r15_m43_customers (Cube / SQL) | r15_m48_customers (Cube / SQL) |
| --- | --- | --- | --- |
| CAD | 13728 / 13728 | 13401 / 13401 | 13728 / 13728 |
| USD | 1986 / 1986 | 1931 / 1931 | 1986 / 1986 |

## Measure sweep (June 2025; snapshot metrics at 2025-06-30)

| Measure | Value |
| --- | --- |
| `loan_snapshots.m01_outstanding_loan_balance` | 3120997561.061176 |
| `loan_snapshots.m02_active_loans` | 20556 |
| `loan_snapshot_borrowers.m03_active_borrowers` | 11454 |
| `loan_snapshots.m04_average_balance_per_active_loan` | 151829.030991 |
| `loan_snapshots.m05_30_day_delinquency_rate` | 0.992411 |
| `loan_snapshots.m06_90_day_delinquency_rate` | 0.238373 |
| `loan_snapshots.m07_30_day_delinquent_balance` | 10897229.808688 |
| `loan_snapshots.m08_90_day_delinquent_balance` | 4493330.130830 |
| `loan_snapshots.m09_90_day_delinquent_balance_share` | 0.143971 |
| `loan_snapshots.m10_modified_active_loans` | 511 |
| `loan_snapshots.m11_secured_balance_share` | 85.862774 |
| `new_loans.m12_new_loans` | 559 |
| `new_loans.m13_new_loan_volume` | 69569143.420000 |
| `new_loans.m14_average_new_loan_size` | 124452.850483 |
| `new_loans.m15_weighted_average_rate` | 6.142822 |
| `new_loans.m16_weighted_average_term` | 215.575152 |
| `new_borrowers.m17_new_borrowers` | 184 |
| `new_loans.m18_usd_share_of_new_volume` | 6.312919 |
| `applications_received.m19_applications_received` | 1265 |
| `applications_decided.m20_applications_decided` | 1159 |
| `applications_decided.m21_approvals` | 623 |
| `applications_decided.m22_approval_rate` | 53.753236 |
| `applications_decided.m23_decline_rate` | 46.246764 |
| `applications_decided.m24_withdrawals` | 115 |
| `applications_decided.m25_median_days_to_decision` | 3 |
| `applications_decided.m26_pull_through_rate` | 89.887640 |
| `loan_payments_posted.m27_collections` | 39256057.929201 |
| `loan_payments_posted.m28_interest_collected` | 13247005.583793 |
| `loan_installments.m29_installments_due` | 17762 |
| `loan_installments.m30_on_time_payment_rate` | 92.438915 |
| `loan_installments.m31_missed_installments` | 242 |
| `charge_offs.m32_gross_charge_offs` | 805481.391950 |
| `recoveries.m33_recoveries` | 721234.146440 |
| `loan_losses.m34_net_charge_offs` | 84247.245510 |
| `loan_yield_ratios.m35_net_charge_off_rate` | 0.032392 |
| `interest_income.m36_interest_income` | 13524203.865318 |
| `fee_income.m37_net_fee_income` | 424680.765230 |
| `gross_revenue.m38_gross_revenue` | 13948884.630548 |
| `loan_yield_ratios.m39_portfolio_yield` | 5.199954 |
| `deposit_snapshots.m40_deposit_balance` | 374370285.924684 |
| `deposit_snapshots.m41_active_deposit_accounts` | 18058 |
| `deposit_snapshot_holders.m42_depositors` | 13155 |
| `deposit_snapshots.m43_average_deposit_balance` | 20495.780240 |
| `new_deposit_accounts.m44_new_deposit_accounts` | 264 |
| `deposit_inflows.m45_deposit_inflows` | 92871982.567005 |
| `deposit_outflows.m46_deposit_outflows` | 91597986.862252 |
| `deposit_flows.m47_net_deposit_flow` | 1273995.704753 |
| `loan_to_deposit.m48_loan_to_deposit_ratio` | 833.665939 |
| `active_customers.m49_active_customers` | 14980 |
| `new_customers.m50_new_customers` | 216 |
| `active_customers.m51_multi_product_customers` | 11138 |
| `active_customers.m52_products_per_active_customer` | 2.494259 |
| `households_with_active_loan.m53_households_with_an_active_loan` | 4370 |
| `support_calls.m54_support_calls` | 552 |
| `calls_per_active_customer.m55_calls_per_1000_active_customers` | 36.849132 |
| `complaints_opened.m56_complaints_opened` | 80 |
| `complaints_resolved.m57_complaints_resolved_within_15_days` | 75.362319 |
| `campaign_contacts.m58_campaign_contacts` | 1228 |
| `campaign_contacts.m59_campaign_response_rate` | 3.013029 |
| `campaign_contacts.m60_consent_breaches` | 41 |

## Points the manual leaves open, and how I decided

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

