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

## Extended metrics

The 140 extended metrics of `inputs/manual_addendum_extended.md` (E001 to E140) are added as new cubes named `ext_*`. No base cube, measure or dimension was changed: the 31 base YAML files are byte-identical before and after (hash check below), and the base generator's only change is in `main()` (it no longer deletes `ext_*.yml` and it calls the extension generator at the end).

### Summary

- Cubes: 103 new `ext_*` cubes (the directory now holds 31 base and 103 ext YAML files).
- Extended metric measures: 140, one per metric, each named with its ID (`e001_outstanding_loan_balance_mtg` to `e140_complaints_per_1000_active_customers`). Each description gives the addendum's definition (parsed from section E2 of the addendum, so it is quoted word for word), the base metric, the counted-by date, the rules (the manual's rules as the base metric applies them, plus the E1 variant rule), the allowed / not defined / forbidden time grains and dimensions from section E3, and the R15 text.
- R15 helpers: 140, one per extended metric (`r15_e001_customers` ... `r15_e140_customers`), counting the distinct customers behind the row on that metric's population (R25), as the base helpers do. Hidden components (`public: false`): 45.
- Dimensions: 1372 across the ext cubes (each with a description), reusing the base model's dimension factories.
- Verification: all 140 of 140 extended measures return a value for an allowed query (June 2025 sweep); dimension sweep 1280 queries (every dimension of every ext cube with all of the cube's measures), 0 failures; 49 spot checks against independently written SQL covering 76 of the 140 metrics and every family: 49 match, 0 mismatch.

### Files

| Path | What it is |
| --- | --- |
| `generate_ext_model.py` | Generator for the `ext_*.yml` cubes. Imports `generate_model.py` (its cube SQL, CTE helpers, dimension factories and description texts) and reads the addendum for names and definitions. Writes or removes only `ext_*.yml`. |
| `generate_model.py` | Unchanged cube definitions; `main()` now skips `ext_*.yml` when cleaning and then calls `generate_ext_model.main()`, so `python3 generate_model.py` rebuilds both. `python3 generate_ext_model.py` rebuilds only the ext cubes. |
| `cube/model/cubes/ext_*.yml` | The extended model (generated, do not hand-edit). |
| `ext/base_hashes_before.txt`, `ext/base_hash_check.txt` | SHA-256 of the 31 base YAML files (and `generate_model.py`) before any change, and the after-rebuild comparison. |
| `tests/ext_cube_query.py` | REST client returning error bodies, plus a read-only psql helper. |
| `tests/ext_run_all_measures.py` | Sweep: every E-measure with its R15 helper, June 2025; output `tests/ext_all_measures_2025_06.json`. |
| `tests/ext_run_dims.py` | Dimension sweep; output `tests/ext_dims_result.json`. |
| `tests/ext_spot_checks.py` | Spot checks vs independent SQL; output `tests/ext_spot_checks_result.json`. |
| `tests/ext_build_report.py` | Writes this section (rerun it after `tests/build_report.py`, which rewrites the base report). |

### How the addendum's variant rules are implemented

Every ext cube reuses a base cube's SQL verbatim (so test exclusion R3, FX with the latest-earlier-rate fallback R2, history lookups R22, primary-customer attribution R11 and branch on orig_date R10 are exactly the base model's) and wraps it in one of the patterns below.

| Variant (E1) | Implementation |
| --- | --- |
| Fixed attribute (product, currency, deposit product, segment, channel) | One cube per fixed value: `SELECT b.* FROM (<base SQL>) b WHERE b.<attribute> = '<value>'` (e.g. `ext_loan_snapshots_mtg` holds E001, E005, E009, E013). Because the restriction is in the cube SQL, a group without records of that value has no row (R25), which matters for E029 to E032 and the deposit flows. The fixed attribute (and product family for a product version) is not a dimension of the cube, so it cannot be a breakdown or filter. Segment is the base cube's segment (primary customer on the counted date for M01, M12, M13; the applicant's on decision_date for M22; the customer's own for M49, M51). Currency is the loan's or account's own currency; money is still CAD per row (R2). Collateral type joins the base `loan_collateral_types` cube from the E001-E008, E037-E038, E084-E087 and E123 cubes (E009-E016 share the E001-E008 cube; the description marks collateral type as not defined for them). |
| 60-day and 120-day thresholds (E108-E113) | `ext_loan_snapshots_dpd` on the unchanged `loan_snapshots` SQL; the balances are `CASE WHEN balance > 0 AND days_past_due >= 60/120 THEN balance_cad ELSE 0 END`, so a group with active loans and none over the threshold shows 0 (R25). No collateral join (not defined). |
| Trailing windows (E049-E068) | One cube per base fact set and window length (`ext_trailing_3m_*`, `ext_trailing_12m_*`). Each record is repeated once for every calendar month-end D (`as_of_date`) whose window contains its own counted date (`CROSS JOIN LATERAL generate_series(0, n-1)`), keeping its own CAD conversion, segment and age band (R9). Filtering one `as_of_date` gives the whole window computed once; month granularity gives one row per month-end. `window_start`, `covered_from`, `covered_to` and `window_complete` say which dates a window covers (R4): as-of dates run until the window no longer overlaps the data (3-month to 2026-11-30, 12-month to 2027-08-31), and incomplete windows are flagged. No fiscal dimensions (not defined, or forbidden for E059, E060, E063, E064). Separate 3- and 12-month cubes keep R25 exact for the charge-off versions (no row when the window has none). |
| Year-over-year (E123-E128) | One cube per metric (`ext_yoy_*`): the base SQL in a CTE, unioned with itself as `part = 'current'` on its own date and `part = 'earlier'` placed one year later; each record keeps its own conversion and classification (R9, R11). Snapshots: an earlier month-end moves to the month-end of the same month a year later (2024-02-29 to 2025-02-28), earlier copies kept only up to 2026-09-30. Flows: `report_date` = date + 1 year for calendar month, quarter and year; `report_day` for day grain, where an earlier 29 February has no same day a year later and is left out (so 2025-02-28 compares with 2024-02-28 only, while February 2025 compares with all of February 2024); `fiscal_year` = the record's fiscal year + 1 for the earlier part with the same quarter and period numbers, so fiscal periods of different lengths compare as they are. The measure is `100 * (current - earlier) / NULLIF(earlier, 0)`: null when either period has no records or the earlier value is 0. The R15 helper is the smaller of the two customer counts, so it is 0 when either period has no records (E1: such a group has no row). |
| Primary-only (E129-E131) | E129 and E130 restrict the base `loan_snapshot_borrowers` and `deposit_snapshot_holders` SQL to role primary; E131 builds active holdings from `loan_attr.primary_customer_id` and `acct_attr.primary_customer_id` (same CTEs). Customers are classified by their own region, segment and age band; `count_distinct` makes a customer count once under each value of the loans or accounts they hold as primary. |
| Ratios (E134-E140) and E135 | Union cubes with one row per part, each part on its own date and classified as its base metric classifies it (the base cubes' SQL for each part, so M49's active customers, M02's active loans, M03's and M42's customers are exactly the base populations). Numerators are `COALESCE(..., 0)` so a group with denominator records and no numerator records shows 0; denominators use `NULLIF`, so a group without denominator records returns null, and its R15 helper (denominator customers) is 0. E135's scheduled amount takes, per (loan_id, installment_no), the row with the lowest payment_id (`DISTINCT ON ... ORDER BY payment_id`), converted at the rate on its due_date. |
| Medians (E132, E133) | `PERCENTILE_CONT(0.5)` over CAD principal of the loans originated, and over the CAD balance of active deposit accounts (cube restricted to M41's population); one value per loan or account, taken over the whole group (R23), checked against explicit middle-value SQL. |
| Identifier length | Every ext cube has a short `sql_alias` (`x001` ...), because `cube__measure` aliases longer than Postgres' 63-character limit were truncated and broke result mapping. The generator asserts that every member alias fits. |

### Cubes and extended measures

| Cube | Extended metrics | Time dimension(s) |
| --- | --- | --- |
| `ext_active_customers_premier` | `e101_active_customers_premier`, `e105_multi_product_customers_premier` | `snapshot_date` |
| `ext_active_customers_private` | `e102_active_customers_private`, `e106_multi_product_customers_private` | `snapshot_date` |
| `ext_active_customers_retail` | `e100_active_customers_retail`, `e104_multi_product_customers_retail` | `snapshot_date` |
| `ext_active_customers_small_business` | `e103_active_customers_small_business`, `e107_multi_product_customers_small_business` | `snapshot_date` |
| `ext_active_deposit_accounts` | `e133_median_deposit_balance` | `snapshot_date` |
| `ext_active_primary_customers` | `e131_active_primary_customers` | `snapshot_date` |
| `ext_applications_decided_branch` | `e117_approvals_branch`, `e120_approval_rate_branch` | `decision_date` |
| `ext_applications_decided_broker` | `e119_approvals_broker`, `e122_approval_rate_broker` | `decision_date` |
| `ext_applications_decided_online` | `e118_approvals_online`, `e121_approval_rate_online` | `decision_date` |
| `ext_applications_decided_premier` | `e097_approval_rate_premier` | `decision_date` |
| `ext_applications_decided_private` | `e098_approval_rate_private` | `decision_date` |
| `ext_applications_decided_retail` | `e096_approval_rate_retail` | `decision_date` |
| `ext_applications_decided_small_business` | `e099_approval_rate_small_business` | `decision_date` |
| `ext_applications_per_1000_active_customers` | `e134_applications_per_1000_active_customers` | `period_date` |
| `ext_applications_received_branch` | `e114_applications_received_branch` | `received_date` |
| `ext_applications_received_broker` | `e116_applications_received_broker` | `received_date` |
| `ext_applications_received_online` | `e115_applications_received_online` | `received_date` |
| `ext_charge_offs_auto` | `e030_gross_charge_offs_auto` | `event_date` |
| `ext_charge_offs_mtg` | `e029_gross_charge_offs_mtg` | `event_date` |
| `ext_charge_offs_pers` | `e031_gross_charge_offs_pers` | `event_date` |
| `ext_charge_offs_sbl` | `e032_gross_charge_offs_sbl` | `event_date` |
| `ext_collections_vs_scheduled` | `e135_collections_as_a_share_of_scheduled_amount_due` | `event_date` |
| `ext_complaints_per_1000_active_customers` | `e140_complaints_per_1000_active_customers` | `period_date` |
| `ext_deposit_balance_per_depositor` | `e138_deposit_balance_per_depositor` | `snapshot_date` |
| `ext_deposit_inflows_cad` | `e045_deposit_inflows_cad_accounts` | `txn_date` |
| `ext_deposit_inflows_chq` | `e078_deposit_inflows_chq` | `txn_date` |
| `ext_deposit_inflows_gic` | `e080_deposit_inflows_gic` | `txn_date` |
| `ext_deposit_inflows_sav` | `e079_deposit_inflows_sav` | `txn_date` |
| `ext_deposit_inflows_usd` | `e046_deposit_inflows_usd_accounts` | `txn_date` |
| `ext_deposit_outflows_cad` | `e047_deposit_outflows_cad_accounts` | `txn_date` |
| `ext_deposit_outflows_chq` | `e081_deposit_outflows_chq` | `txn_date` |
| `ext_deposit_outflows_gic` | `e083_deposit_outflows_gic` | `txn_date` |
| `ext_deposit_outflows_sav` | `e082_deposit_outflows_sav` | `txn_date` |
| `ext_deposit_outflows_usd` | `e048_deposit_outflows_usd_accounts` | `txn_date` |
| `ext_deposit_snapshots_cad` | `e043_deposit_balance_cad_accounts` | `snapshot_date` |
| `ext_deposit_snapshots_chq` | `e069_deposit_balance_chq`, `e072_active_deposit_accounts_chq` | `snapshot_date` |
| `ext_deposit_snapshots_gic` | `e071_deposit_balance_gic`, `e074_active_deposit_accounts_gic` | `snapshot_date` |
| `ext_deposit_snapshots_sav` | `e070_deposit_balance_sav`, `e073_active_deposit_accounts_sav` | `snapshot_date` |
| `ext_deposit_snapshots_usd` | `e044_deposit_balance_usd_accounts` | `snapshot_date` |
| `ext_interest_income_auto` | `e034_interest_income_auto` | `accrual_month_end` |
| `ext_interest_income_mtg` | `e033_interest_income_mtg` | `accrual_month_end` |
| `ext_interest_income_per_active_loan` | `e137_interest_income_per_active_loan` | `period_date` |
| `ext_interest_income_pers` | `e035_interest_income_pers` | `accrual_month_end` |
| `ext_interest_income_sbl` | `e036_interest_income_sbl` | `accrual_month_end` |
| `ext_loan_payments_auto` | `e026_collections_auto` | `paid_date` |
| `ext_loan_payments_cad` | `e041_collections_cad_loans` | `paid_date` |
| `ext_loan_payments_mtg` | `e025_collections_mtg` | `paid_date` |
| `ext_loan_payments_pers` | `e027_collections_pers` | `paid_date` |
| `ext_loan_payments_sbl` | `e028_collections_sbl` | `paid_date` |
| `ext_loan_payments_usd` | `e042_collections_usd_loans` | `paid_date` |
| `ext_loan_snapshots_auto` | `e002_outstanding_loan_balance_auto`, `e006_active_loans_auto`, `e010_90_day_delinquency_rate_auto`, `e014_90_day_delinquent_balance_auto` | `snapshot_date` |
| `ext_loan_snapshots_cad` | `e037_outstanding_loan_balance_cad_loans` | `snapshot_date` |
| `ext_loan_snapshots_dpd` | `e108_60_day_delinquency_rate`, `e109_120_day_delinquency_rate`, `e110_60_day_delinquent_balance`, `e111_120_day_delinquent_balance`, `e112_60_day_delinquent_balance_share`, `e113_120_day_delinquent_balance_share` | `snapshot_date` |
| `ext_loan_snapshots_mtg` | `e001_outstanding_loan_balance_mtg`, `e005_active_loans_mtg`, `e009_90_day_delinquency_rate_mtg`, `e013_90_day_delinquent_balance_mtg` | `snapshot_date` |
| `ext_loan_snapshots_pers` | `e003_outstanding_loan_balance_pers`, `e007_active_loans_pers`, `e011_90_day_delinquency_rate_pers`, `e015_90_day_delinquent_balance_pers` | `snapshot_date` |
| `ext_loan_snapshots_premier` | `e085_outstanding_loan_balance_premier` | `snapshot_date` |
| `ext_loan_snapshots_private` | `e086_outstanding_loan_balance_private` | `snapshot_date` |
| `ext_loan_snapshots_retail` | `e084_outstanding_loan_balance_retail` | `snapshot_date` |
| `ext_loan_snapshots_sbl` | `e004_outstanding_loan_balance_sbl`, `e008_active_loans_sbl`, `e012_90_day_delinquency_rate_sbl`, `e016_90_day_delinquent_balance_sbl` | `snapshot_date` |
| `ext_loan_snapshots_small_business` | `e087_outstanding_loan_balance_small_business` | `snapshot_date` |
| `ext_loan_snapshots_usd` | `e038_outstanding_loan_balance_usd_loans` | `snapshot_date` |
| `ext_loans_per_active_borrower` | `e139_active_loans_per_active_borrower` | `snapshot_date` |
| `ext_net_fee_income_per_active_customer` | `e136_net_fee_income_per_active_customer` | `period_date` |
| `ext_new_deposit_accounts_chq` | `e075_new_deposit_accounts_chq` | `opened_date` |
| `ext_new_deposit_accounts_gic` | `e077_new_deposit_accounts_gic` | `opened_date` |
| `ext_new_deposit_accounts_sav` | `e076_new_deposit_accounts_sav` | `opened_date` |
| `ext_new_loans_auto` | `e018_new_loans_auto`, `e022_new_loan_volume_auto` | `orig_date` |
| `ext_new_loans_cad` | `e039_new_loan_volume_cad_loans` | `orig_date` |
| `ext_new_loans_median` | `e132_median_new_loan_size` | `orig_date` |
| `ext_new_loans_mtg` | `e017_new_loans_mtg`, `e021_new_loan_volume_mtg` | `orig_date` |
| `ext_new_loans_pers` | `e019_new_loans_pers`, `e023_new_loan_volume_pers` | `orig_date` |
| `ext_new_loans_premier` | `e089_new_loans_premier`, `e093_new_loan_volume_premier` | `orig_date` |
| `ext_new_loans_private` | `e090_new_loans_private`, `e094_new_loan_volume_private` | `orig_date` |
| `ext_new_loans_retail` | `e088_new_loans_retail`, `e092_new_loan_volume_retail` | `orig_date` |
| `ext_new_loans_sbl` | `e020_new_loans_sbl`, `e024_new_loan_volume_sbl` | `orig_date` |
| `ext_new_loans_small_business` | `e091_new_loans_small_business`, `e095_new_loan_volume_small_business` | `orig_date` |
| `ext_new_loans_usd` | `e040_new_loan_volume_usd_loans` | `orig_date` |
| `ext_primary_borrowers` | `e129_active_primary_borrowers` | `snapshot_date` |
| `ext_primary_depositors` | `e130_primary_depositors` | `snapshot_date` |
| `ext_trailing_12m_charge_offs` | `e056_trailing_12_month_gross_charge_offs` | `as_of_date` |
| `ext_trailing_12m_collections` | `e054_trailing_12_month_collections` | `as_of_date` |
| `ext_trailing_12m_complaints_opened` | `e068_trailing_12_month_complaints_opened` | `as_of_date` |
| `ext_trailing_12m_gross_revenue` | `e064_trailing_12_month_gross_revenue` | `as_of_date` |
| `ext_trailing_12m_interest_income` | `e060_trailing_12_month_interest_income` | `as_of_date` |
| `ext_trailing_12m_net_charge_offs` | `e058_trailing_12_month_net_charge_offs` | `as_of_date` |
| `ext_trailing_12m_net_fee_income` | `e062_trailing_12_month_net_fee_income` | `as_of_date` |
| `ext_trailing_12m_new_loans` | `e050_trailing_12_month_new_loans`, `e052_trailing_12_month_new_loan_volume` | `as_of_date` |
| `ext_trailing_12m_support_calls` | `e066_trailing_12_month_support_calls` | `as_of_date` |
| `ext_trailing_3m_charge_offs` | `e055_trailing_3_month_gross_charge_offs` | `as_of_date` |
| `ext_trailing_3m_collections` | `e053_trailing_3_month_collections` | `as_of_date` |
| `ext_trailing_3m_complaints_opened` | `e067_trailing_3_month_complaints_opened` | `as_of_date` |
| `ext_trailing_3m_gross_revenue` | `e063_trailing_3_month_gross_revenue` | `as_of_date` |
| `ext_trailing_3m_interest_income` | `e059_trailing_3_month_interest_income` | `as_of_date` |
| `ext_trailing_3m_net_charge_offs` | `e057_trailing_3_month_net_charge_offs` | `as_of_date` |
| `ext_trailing_3m_net_fee_income` | `e061_trailing_3_month_net_fee_income` | `as_of_date` |
| `ext_trailing_3m_new_loans` | `e049_trailing_3_month_new_loans`, `e051_trailing_3_month_new_loan_volume` | `as_of_date` |
| `ext_trailing_3m_support_calls` | `e065_trailing_3_month_support_calls` | `as_of_date` |
| `ext_yoy_active_customers` | `e128_active_customers_year_over_year_change` | `report_date` |
| `ext_yoy_collections` | `e125_collections_year_over_year_change` | `report_date`, `report_day` |
| `ext_yoy_deposit_balance` | `e127_deposit_balance_year_over_year_change` | `report_date` |
| `ext_yoy_interest_income` | `e126_interest_income_year_over_year_change` | `report_date` |
| `ext_yoy_new_loan_volume` | `e124_new_loan_volume_year_over_year_change` | `report_date`, `report_day` |
| `ext_yoy_outstanding_loan_balance` | `e123_outstanding_loan_balance_year_over_year_change` | `report_date` |

### Measure sweep (June 2025; snapshot and as-of metrics at 2025-06-30)

Each measure was queried with its R15 helper and the cube's first time dimension, dateRange 2025-06-01 to 2025-06-30. Fixed-attribute versions add up to their base metric in the base sweep (for example E001 to E004 sum to M01, E100 to E103 to M49, E114 to E116 to M19), and the June ratios equal the base values divided (E134 = 1,000 x M19 / M49, E137 = M36 / M02, E139 = M02 / M03).

| ID | Measure | Value | R15 helper |
| --- | --- | --- | --- |
| E001 | `ext_loan_snapshots_mtg.e001_outstanding_loan_balance_mtg` | 2435179105.930000 | 6776 |
| E002 | `ext_loan_snapshots_auto.e002_outstanding_loan_balance_auto` | 180354349.926682 | 5688 |
| E003 | `ext_loan_snapshots_pers.e003_outstanding_loan_balance_pers` | 51331184.564672 | 3924 |
| E004 | `ext_loan_snapshots_sbl.e004_outstanding_loan_balance_sbl` | 454132920.639822 | 3031 |
| E005 | `ext_loan_snapshots_mtg.e005_active_loans_mtg` | 6575 | 6776 |
| E006 | `ext_loan_snapshots_auto.e006_active_loans_auto` | 6176 | 5688 |
| E007 | `ext_loan_snapshots_pers.e007_active_loans_pers` | 4218 | 3924 |
| E008 | `ext_loan_snapshots_sbl.e008_active_loans_sbl` | 3587 | 3031 |
| E009 | `ext_loan_snapshots_mtg.e009_90_day_delinquency_rate_mtg` | 0.121673 | 6776 |
| E010 | `ext_loan_snapshots_auto.e010_90_day_delinquency_rate_auto` | 0.161917 | 5688 |
| E011 | `ext_loan_snapshots_pers.e011_90_day_delinquency_rate_pers` | 0.450450 | 3924 |
| E012 | `ext_loan_snapshots_sbl.e012_90_day_delinquency_rate_sbl` | 0.334541 | 3031 |
| E013 | `ext_loan_snapshots_mtg.e013_90_day_delinquent_balance_mtg` | 2613006.820000 | 6776 |
| E014 | `ext_loan_snapshots_auto.e014_90_day_delinquent_balance_auto` | 390173.537578 | 5688 |
| E015 | `ext_loan_snapshots_pers.e015_90_day_delinquent_balance_pers` | 258724.194070 | 3924 |
| E016 | `ext_loan_snapshots_sbl.e016_90_day_delinquent_balance_sbl` | 1231425.579182 | 3031 |
| E017 | `ext_new_loans_mtg.e017_new_loans_mtg` | 97 | 144 |
| E018 | `ext_new_loans_auto.e018_new_loans_auto` | 181 | 218 |
| E019 | `ext_new_loans_pers.e019_new_loans_pers` | 159 | 174 |
| E020 | `ext_new_loans_sbl.e020_new_loans_sbl` | 122 | 158 |
| E021 | `ext_new_loans_mtg.e021_new_loan_volume_mtg` | 42170200 | 144 |
| E022 | `ext_new_loans_auto.e022_new_loan_volume_auto` | 7577838.320000 | 218 |
| E023 | `ext_new_loans_pers.e023_new_loan_volume_pers` | 2732768.060000 | 174 |
| E024 | `ext_new_loans_sbl.e024_new_loan_volume_sbl` | 17088337.040000 | 158 |
| E025 | `ext_loan_payments_mtg.e025_collections_mtg` | 19811413.880000 | 6619 |
| E026 | `ext_loan_payments_auto.e026_collections_auto` | 5316151.637754 | 5291 |
| E027 | `ext_loan_payments_pers.e027_collections_pers` | 2487406.516101 | 3604 |
| E028 | `ext_loan_payments_sbl.e028_collections_sbl` | 11641085.895346 | 1195 |
| E029 | `ext_charge_offs_mtg.e029_gross_charge_offs_mtg` | 287354.450000 | 1 |
| E030 | `ext_charge_offs_auto.e030_gross_charge_offs_auto` | 54605.840000 | 3 |
| E031 | `ext_charge_offs_pers.e031_gross_charge_offs_pers` | 158851.571950 | 10 |
| E032 | `ext_charge_offs_sbl.e032_gross_charge_offs_sbl` | 304669.530000 | 1 |
| E033 | `ext_interest_income_mtg.e033_interest_income_mtg` | 8615535 | 6792 |
| E034 | `ext_interest_income_auto.e034_interest_income_auto` | 1135963.919860 | 5734 |
| E035 | `ext_interest_income_pers.e035_interest_income_pers` | 545633.455570 | 3987 |
| E036 | `ext_interest_income_sbl.e036_interest_income_sbl` | 3227071.489888 | 3050 |
| E037 | `ext_loan_snapshots_cad.e037_outstanding_loan_balance_cad_loans` | 3010117771.100000 | 11132 |
| E038 | `ext_loan_snapshots_usd.e038_outstanding_loan_balance_usd_loans` | 110879789.961176 | 1389 |
| E039 | `ext_new_loans_cad.e039_new_loan_volume_cad_loans` | 65177300 | 608 |
| E040 | `ext_new_loans_usd.e040_new_loan_volume_usd_loans` | 4391843.420000 | 81 |
| E041 | `ext_loan_payments_cad.e041_collections_cad_loans` | 36059736.810000 | 10331 |
| E042 | `ext_loan_payments_usd.e042_collections_usd_loans` | 3196321.119201 | 1174 |
| E043 | `ext_deposit_snapshots_cad.e043_deposit_balance_cad_accounts` | 327867633.430000 | 12742 |
| E044 | `ext_deposit_snapshots_usd.e044_deposit_balance_usd_accounts` | 46502652.494684 | 1889 |
| E045 | `ext_deposit_inflows_cad.e045_deposit_inflows_cad_accounts` | 81460082.610000 | 11843 |
| E046 | `ext_deposit_inflows_usd.e046_deposit_inflows_usd_accounts` | 11411899.957005 | 1733 |
| E047 | `ext_deposit_outflows_cad.e047_deposit_outflows_cad_accounts` | 80581102.320000 | 9577 |
| E048 | `ext_deposit_outflows_usd.e048_deposit_outflows_usd_accounts` | 11016884.542252 | 1333 |
| E049 | `ext_trailing_3m_new_loans.e049_trailing_3_month_new_loans` | 1691 | 1959 |
| E050 | `ext_trailing_12m_new_loans.e050_trailing_12_month_new_loans` | 6540 | 6175 |
| E051 | `ext_trailing_3m_new_loans.e051_trailing_3_month_new_loan_volume` | 204881121.140000 | 1959 |
| E052 | `ext_trailing_12m_new_loans.e052_trailing_12_month_new_loan_volume` | 817505476.390000 | 6175 |
| E053 | `ext_trailing_3m_collections.e053_trailing_3_month_collections` | 118682542.665552 | 11263 |
| E054 | `ext_trailing_12m_collections.e054_trailing_12_month_collections` | 426021767.066744 | 11465 |
| E055 | `ext_trailing_3m_charge_offs.e055_trailing_3_month_gross_charge_offs` | 2870651.539036 | 62 |
| E056 | `ext_trailing_12m_charge_offs.e056_trailing_12_month_gross_charge_offs` | 12422012.925223 | 227 |
| E057 | `ext_trailing_3m_net_charge_offs.e057_trailing_3_month_net_charge_offs` | 1913009.539764 | 109 |
| E058 | `ext_trailing_12m_net_charge_offs.e058_trailing_12_month_net_charge_offs` | 9001169.946385 | 284 |
| E059 | `ext_trailing_3m_interest_income.e059_trailing_3_month_interest_income` | 40449006.423224 | 11557 |
| E060 | `ext_trailing_12m_interest_income.e060_trailing_12_month_interest_income` | 149626849.390499 | 11734 |
| E061 | `ext_trailing_3m_net_fee_income.e061_trailing_3_month_net_fee_income` | 1313803.944695 | 4084 |
| E062 | `ext_trailing_12m_net_fee_income.e062_trailing_12_month_net_fee_income` | 4789930.336150 | 7636 |
| E063 | `ext_trailing_3m_gross_revenue.e063_trailing_3_month_gross_revenue` | 41762810.367919 | 11996 |
| E064 | `ext_trailing_12m_gross_revenue.e064_trailing_12_month_gross_revenue` | 154416779.726649 | 12340 |
| E065 | `ext_trailing_3m_support_calls.e065_trailing_3_month_support_calls` | 1741 | 1633 |
| E066 | `ext_trailing_12m_support_calls.e066_trailing_12_month_support_calls` | 6546 | 5277 |
| E067 | `ext_trailing_3m_complaints_opened.e067_trailing_3_month_complaints_opened` | 227 | 225 |
| E068 | `ext_trailing_12m_complaints_opened.e068_trailing_12_month_complaints_opened` | 982 | 942 |
| E069 | `ext_deposit_snapshots_chq.e069_deposit_balance_chq` | 98309201.503530 | 10222 |
| E070 | `ext_deposit_snapshots_sav.e070_deposit_balance_sav` | 168968558.215248 | 5793 |
| E071 | `ext_deposit_snapshots_gic.e071_deposit_balance_gic` | 107092526.205906 | 2486 |
| E072 | `ext_deposit_snapshots_chq.e072_active_deposit_accounts_chq` | 10413 | 9864 |
| E073 | `ext_deposit_snapshots_sav.e073_active_deposit_accounts_sav` | 5493 | 5595 |
| E074 | `ext_deposit_snapshots_gic.e074_active_deposit_accounts_gic` | 2152 | 2486 |
| E075 | `ext_new_deposit_accounts_chq.e075_new_deposit_accounts_chq` | 169 | 215 |
| E076 | `ext_new_deposit_accounts_sav.e076_new_deposit_accounts_sav` | 61 | 69 |
| E077 | `ext_new_deposit_accounts_gic.e077_new_deposit_accounts_gic` | 34 | 42 |
| E078 | `ext_deposit_inflows_chq.e078_deposit_inflows_chq` | 85886113.540223 | 9776 |
| E079 | `ext_deposit_inflows_sav.e079_deposit_inflows_sav` | 4492668.859032 | 5806 |
| E080 | `ext_deposit_inflows_gic.e080_deposit_inflows_gic` | 2493200.167750 | 273 |
| E081 | `ext_deposit_outflows_chq.e081_deposit_outflows_chq` | 86423643.525526 | 9729 |
| E082 | `ext_deposit_outflows_sav.e082_deposit_outflows_sav` | 2848747.816619 | 1249 |
| E083 | `ext_deposit_outflows_gic.e083_deposit_outflows_gic` | 2325595.520107 | 47 |
| E084 | `ext_loan_snapshots_retail.e084_outstanding_loan_balance_retail` | 1922315706.017000 | 8428 |
| E085 | `ext_loan_snapshots_premier.e085_outstanding_loan_balance_premier` | 536992081.479676 | 2584 |
| E086 | `ext_loan_snapshots_private.e086_outstanding_loan_balance_private` | 97391330.317172 | 538 |
| E087 | `ext_loan_snapshots_small_business.e087_outstanding_loan_balance_small_business` | 564298443.247328 | 2432 |
| E088 | `ext_new_loans_retail.e088_new_loans_retail` | 353 | 434 |
| E089 | `ext_new_loans_premier.e089_new_loans_premier` | 88 | 108 |
| E090 | `ext_new_loans_private.e090_new_loans_private` | 18 | 22 |
| E091 | `ext_new_loans_small_business.e091_new_loans_small_business` | 100 | 125 |
| E092 | `ext_new_loans_retail.e092_new_loan_volume_retail` | 40365059.800000 | 434 |
| E093 | `ext_new_loans_premier.e093_new_loan_volume_premier` | 13268517.860000 | 108 |
| E094 | `ext_new_loans_private.e094_new_loan_volume_private` | 2825618.220000 | 22 |
| E095 | `ext_new_loans_small_business.e095_new_loan_volume_small_business` | 13109947.540000 | 125 |
| E096 | `ext_applications_decided_retail.e096_approval_rate_retail` | 53.074866 | 722 |
| E097 | `ext_applications_decided_premier.e097_approval_rate_premier` | 53.254438 | 161 |
| E098 | `ext_applications_decided_private.e098_approval_rate_private` | 48.484848 | 32 |
| E099 | `ext_applications_decided_small_business.e099_approval_rate_small_business` | 57.416268 | 202 |
| E100 | `ext_active_customers_retail.e100_active_customers_retail` | 10261 | 10261 |
| E101 | `ext_active_customers_premier.e101_active_customers_premier` | 2524 | 2524 |
| E102 | `ext_active_customers_private.e102_active_customers_private` | 531 | 531 |
| E103 | `ext_active_customers_small_business.e103_active_customers_small_business` | 1664 | 1664 |
| E104 | `ext_active_customers_retail.e104_multi_product_customers_retail` | 7437 | 7437 |
| E105 | `ext_active_customers_premier.e105_multi_product_customers_premier` | 1945 | 1945 |
| E106 | `ext_active_customers_private.e106_multi_product_customers_private` | 385 | 385 |
| E107 | `ext_active_customers_small_business.e107_multi_product_customers_small_business` | 1371 | 1371 |
| E108 | `ext_loan_snapshots_dpd.e108_60_day_delinquency_rate` | 0.408640 | 11454 |
| E109 | `ext_loan_snapshots_dpd.e109_120_day_delinquency_rate` | 0.160537 | 11454 |
| E110 | `ext_loan_snapshots_dpd.e110_60_day_delinquent_balance` | 6493314.995372 | 11454 |
| E111 | `ext_loan_snapshots_dpd.e111_120_day_delinquent_balance` | 3580263.920830 | 11454 |
| E112 | `ext_loan_snapshots_dpd.e112_60_day_delinquent_balance_share` | 0.208053 | 11454 |
| E113 | `ext_loan_snapshots_dpd.e113_120_day_delinquent_balance_share` | 0.114715 | 11454 |
| E114 | `ext_applications_received_branch.e114_applications_received_branch` | 544 | 527 |
| E115 | `ext_applications_received_online.e115_applications_received_online` | 446 | 440 |
| E116 | `ext_applications_received_broker.e116_applications_received_broker` | 275 | 272 |
| E117 | `ext_applications_decided_branch.e117_approvals_branch` | 276 | 272 |
| E118 | `ext_applications_decided_online.e118_approvals_online` | 198 | 197 |
| E119 | `ext_applications_decided_broker.e119_approvals_broker` | 149 | 148 |
| E120 | `ext_applications_decided_branch.e120_approval_rate_branch` | 53.384913 | 506 |
| E121 | `ext_applications_decided_online.e121_approval_rate_online` | 48.768473 | 401 |
| E122 | `ext_applications_decided_broker.e122_approval_rate_broker` | 63.135593 | 233 |
| E123 | `ext_yoy_outstanding_loan_balance.e123_outstanding_loan_balance_year_over_year_change` | 20.139743 | 9710 |
| E124 | `ext_yoy_new_loan_volume.e124_new_loan_volume_year_over_year_change` | 20.483344 | 564 |
| E125 | `ext_yoy_collections.e125_collections_year_over_year_change` | 30.580475 | 9077 |
| E126 | `ext_yoy_interest_income.e126_interest_income_year_over_year_change` | 27.578972 | 9743 |
| E127 | `ext_yoy_deposit_balance.e127_deposit_balance_year_over_year_change` | 7.060435 | 11679 |
| E128 | `ext_yoy_active_customers.e128_active_customers_year_over_year_change` | 18.344130 | 12658 |
| E129 | `ext_primary_borrowers.e129_active_primary_borrowers` | 10177 | 10177 |
| E130 | `ext_primary_depositors.e130_primary_depositors` | 12545 | 12545 |
| E131 | `ext_active_primary_customers.e131_active_primary_customers` | 14666 | 14666 |
| E132 | `ext_new_loans_median.e132_median_new_loan_size` | 43100 | 686 |
| E133 | `ext_active_deposit_accounts.e133_median_deposit_balance` | 7156.245000 | 13155 |
| E134 | `ext_applications_per_1000_active_customers.e134_applications_per_1000_active_customers` | 84.445928 | 14980 |
| E135 | `ext_collections_vs_scheduled.e135_collections_as_a_share_of_scheduled_amount_due` | 118.372722 | 10859 |
| E136 | `ext_net_fee_income_per_active_customer.e136_net_fee_income_per_active_customer` | 28.349851 | 14980 |
| E137 | `ext_interest_income_per_active_loan.e137_interest_income_per_active_loan` | 657.920017 | 11454 |
| E138 | `ext_deposit_balance_per_depositor.e138_deposit_balance_per_depositor` | 28458.402579 | 13155 |
| E139 | `ext_loans_per_active_borrower.e139_active_loans_per_active_borrower` | 1.794657 | 11454 |
| E140 | `ext_complaints_per_1000_active_customers.e140_complaints_per_1000_active_customers` | 5.340454 | 14980 |

### Spot checks (Cube vs own SQL)

The SQL for each check is in `tests/ext_spot_checks.py`, written separately from the model SQL with the base spot checks' helpers: FX by a per-row lookup of the latest USD rate on or before the date, test customers by `right(email, 20)`, segment / region / primary customer / branch / age band by correlated subqueries. Trailing windows and year-over-year periods are written as explicit date ranges (not by the model's row expansion or one-year shift), medians by explicit middle-value averaging, E135's installments by a `MIN(payment_id)` subquery. Tolerance: relative 1e-6. Values are rounded to 6 decimals for display; full values are in `tests/ext_spot_checks_result.json`.

| Family | Metrics checked |
| --- | --- |
| Loan product versions (E001-E036) | E001, E004, E005, E008, E009, E012, E013, E016, E018, E019, E022, E023, E026, E031, E034 |
| Currency versions (E037-E048) | E037, E038, E040, E042, E044, E046, E048 |
| Trailing 3-month and 12-month (E049-E068) | E049, E050, E051, E052, E054, E056, E058, E059, E060, E062, E064, E065, E067 |
| Deposit product versions (E069-E083) | E070, E073, E075, E077, E079, E082 |
| Segment versions (E084-E107) | E085, E087, E090, E094, E096, E099, E102, E106 |
| 60-day and 120-day versions (E108-E113) | E108, E109, E110, E111, E112, E113 |
| Channel versions (E114-E122) | E114, E117, E120 |
| Year-over-year change (E123-E128) | E123, E124, E125, E126, E127, E128 |
| Primary-only versions (E129-E131) | E129, E130, E131 |
| Other (medians and ratios) (E132-E140) | E132, E133, E134, E135, E136, E137, E138, E139, E140 |

#### X01: E001, E005, E009, E013 (MTG) and R15 helper r15_e005 by region, snapshot 2026-03-31: MATCH

Cube query: `{"measures": ["ext_loan_snapshots_mtg.e001_outstanding_loan_balance_mtg", "ext_loan_snapshots_mtg.e005_active_loans_mtg", "ext_loan_snapshots_mtg.e009_90_day_delinquency_rate_mtg", "ext_loan_snapshots_mtg.e013_90_day_delinquent_balance_mtg", "ext_loan_snapshots_mtg.r15_e005_customers"], "dimensions": ["ext_loan_snapshots_mtg.region_code"], "timeDimensions": [{"dimension": "ext_loan_snapshots_mtg.snapshot_date", "dateRange": ["2026-03-31", "2026-03-31"]}]}`

| Row | e001_outstanding_loan_balance_mtg (Cube / SQL) | e005_active_loans_mtg (Cube / SQL) | e009_90_day_delinquency_rate_mtg (Cube / SQL) | e013_90_day_delinquent_balance_mtg (Cube / SQL) | r15_e005_customers (Cube / SQL) |
| --- | --- | --- | --- | --- | --- |
| AB | 345510077.130000 / 345510077.130000 | 948 / 948 | 0.105485 / 0.105485 | 369900 / 369900 | 1152 / 1152 |
| BC | 395647698.150000 / 395647698.150000 | 1061 / 1061 | 0.188501 / 0.188501 | 452198.030000 / 452198.030000 | 1288 / 1288 |
| MB | 92903564.140000 / 92903564.140000 | 257 / 257 | 0 / 0 | 0 / 0 | 317 / 317 |
| NB | 57915755.610000 / 57915755.610000 | 153 / 153 | 0 / 0 | 0 / 0 | 189 / 189 |
| NL | 32079521.670000 / 32079521.670000 | 87 / 87 | 0 / 0 | 0 / 0 | 114 / 114 |
| NS | 63045805.870000 / 63045805.870000 | 169 / 169 | 0 / 0 | 0 / 0 | 208 / 208 |
| NT | 1332073.560000 / 1332073.560000 | 5 / 5 | 0 / 0 | 0 / 0 | 7 / 7 |
| NU | 2772842.290000 / 2772842.290000 | 10 / 10 | 0 / 0 | 0 / 0 | 14 / 14 |
| ON | 1054574740.790000 / 1054574740.790000 | 2850 / 2850 | 0.140351 / 0.140351 | 1850826.650000 / 1850826.650000 | 3310 / 3310 |
| PE | 13984787.690000 / 13984787.690000 | 40 / 40 | 2.500000 / 2.500000 | 424124.710000 / 424124.710000 | 49 / 49 |
| QC | 557469814.590000 / 557469814.590000 | 1542 / 1542 | 0.389105 / 0.389105 | 2382253.410000 / 2382253.410000 | 1815 / 1815 |
| SK | 82878559.230000 / 82878559.230000 | 216 / 216 | 0.462963 / 0.462963 | 266703.600000 / 266703.600000 | 263 / 263 |
| YT | 5111200.700000 / 5111200.700000 | 15 / 15 | 0 / 0 | 0 / 0 | 20 / 20 |

#### X02: E004, E008, E012, E016 (SBL) by branch (officer's branch on orig_date, R10), snapshot 2024-12-31: MATCH

Cube query: `{"measures": ["ext_loan_snapshots_sbl.e004_outstanding_loan_balance_sbl", "ext_loan_snapshots_sbl.e008_active_loans_sbl", "ext_loan_snapshots_sbl.e012_90_day_delinquency_rate_sbl", "ext_loan_snapshots_sbl.e016_90_day_delinquent_balance_sbl"], "dimensions": ["ext_loan_snapshots_sbl.branch_id"], "timeDimensions": [{"dimension": "ext_loan_snapshots_sbl.snapshot_date", "dateRange": ["2024-12-31", "2024-12-31"]}]}`

| Row | e004_outstanding_loan_balance_sbl (Cube / SQL) | e008_active_loans_sbl (Cube / SQL) | e012_90_day_delinquency_rate_sbl (Cube / SQL) | e016_90_day_delinquent_balance_sbl (Cube / SQL) |
| --- | --- | --- | --- | --- |
| 101 | 57807995.359488 / 57807995.359488 | 505 / 505 | 0.396040 / 0.396040 | 292796.140000 / 292796.140000 |
| 102 | 44433990.251680 / 44433990.251680 | 350 / 350 | 0.285714 / 0.285714 | 68450.280000 / 68450.280000 |
| 103 | 58027447.210656 / 58027447.210656 | 403 / 403 | 0 / 0 | 0 / 0 |
| 104 | 50871449.478432 / 50871449.478432 | 385 / 385 | 0.259740 / 0.259740 | 126718.050000 / 126718.050000 |
| 105 | 28599010.149824 / 28599010.149824 | 222 / 222 | 0.450450 / 0.450450 | 84061.420000 / 84061.420000 |
| 106 | 38525845.704016 / 38525845.704016 | 309 / 309 | 0.323625 / 0.323625 | 92500 / 92500 |
| 107 | 20551945.608576 / 20551945.608576 | 142 / 142 | 0.704225 / 0.704225 | 481441.901616 / 481441.901616 |
| 108 | 29357269.223408 / 29357269.223408 | 222 / 222 | 0 / 0 | 0 / 0 |
| 109 | 20594979.155984 / 20594979.155984 | 162 / 162 | 0.617284 / 0.617284 | 355907.120000 / 355907.120000 |
| 110 | 17698474.750496 / 17698474.750496 | 124 / 124 | 1.612903 / 1.612903 | 171812.410000 / 171812.410000 |
| 111 | 11943034.480896 / 11943034.480896 | 87 / 87 | 0 / 0 | 0 / 0 |
| 112 | 11994214.163312 / 11994214.163312 | 95 / 95 | 0 / 0 | 0 / 0 |
| 113 | 7720438.088800 / 7720438.088800 | 67 / 67 | 0 / 0 | 0 / 0 |
| 114 | 3484281.728736 / 3484281.728736 | 38 / 38 | 0 / 0 | 0 / 0 |

#### X03: E018, E022 (AUTO) by application channel, calendar 2025-Q3: MATCH

Cube query: `{"measures": ["ext_new_loans_auto.e018_new_loans_auto", "ext_new_loans_auto.e022_new_loan_volume_auto"], "dimensions": ["ext_new_loans_auto.application_channel"], "timeDimensions": [{"dimension": "ext_new_loans_auto.orig_date", "dateRange": ["2025-07-01", "2025-09-30"]}]}`

| Row | e018_new_loans_auto (Cube / SQL) | e022_new_loan_volume_auto (Cube / SQL) |
| --- | --- | --- |
| branch | 170 / 170 | 7686601.920000 / 7686601.920000 |
| broker | 254 / 254 | 11049401.610000 / 11049401.610000 |
| online | 189 / 189 | 8112918.090000 / 8112918.090000 |

#### X04: E019, E023 (PERS) by fiscal quarter, fiscal year 2025: MATCH

Cube query: `{"measures": ["ext_new_loans_pers.e019_new_loans_pers", "ext_new_loans_pers.e023_new_loan_volume_pers"], "dimensions": ["ext_new_loans_pers.fiscal_year", "ext_new_loans_pers.fiscal_quarter"], "filters": [{"member": "ext_new_loans_pers.fiscal_year", "operator": "equals", "values": ["2025"]}]}`

| Row | e019_new_loans_pers (Cube / SQL) | e023_new_loan_volume_pers (Cube / SQL) |
| --- | --- | --- |
| 2025, 1 | 452 / 452 | 8368607.260000 / 8368607.260000 |
| 2025, 2 | 487 / 487 | 8782926.280000 / 8782926.280000 |
| 2025, 3 | 503 / 503 | 9244711.180000 / 9244711.180000 |
| 2025, 4 | 495 / 495 | 9211485.160000 / 9211485.160000 |

#### X05: E026 (AUTO collections) by segment of the primary customer on paid_date, February 2024: MATCH

Cube query: `{"measures": ["ext_loan_payments_auto.e026_collections_auto"], "dimensions": ["ext_loan_payments_auto.segment"], "timeDimensions": [{"dimension": "ext_loan_payments_auto.paid_date", "dateRange": ["2024-02-01", "2024-02-29"]}]}`

| Row | e026_collections_auto (Cube / SQL) |
| --- | --- |
| premier | 577808.782955 / 577808.782955 |
| private | 143951.560485 / 143951.560485 |
| retail | 2452472.101575 / 2452472.101575 |
| small_business | 334641.912456 / 334641.912456 |

#### X06: E031 (PERS gross charge-offs) and r15_e031 by region, calendar 2025 (R25: only regions with PERS charge-offs are rows): MATCH

Cube query: `{"measures": ["ext_charge_offs_pers.e031_gross_charge_offs_pers", "ext_charge_offs_pers.r15_e031_customers"], "dimensions": ["ext_charge_offs_pers.region_code"], "timeDimensions": [{"dimension": "ext_charge_offs_pers.event_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`

| Row | e031_gross_charge_offs_pers (Cube / SQL) | r15_e031_customers (Cube / SQL) |
| --- | --- | --- |
| AB | 244141.096159 / 244141.096159 | 21 / 21 |
| BC | 365303.594630 / 365303.594630 | 20 / 20 |
| MB | 25994.376036 / 25994.376036 | 2 / 2 |
| NB | 36577.610000 / 36577.610000 | 1 / 1 |
| NL | 27013.880000 / 27013.880000 | 2 / 2 |
| NS | 5821.660000 / 5821.660000 | 1 / 1 |
| ON | 429209.836504 / 429209.836504 | 41 / 41 |
| PE | 9726.160000 / 9726.160000 | 1 / 1 |
| QC | 314221.016645 / 314221.016645 | 24 / 24 |
| SK | 37832.460000 / 37832.460000 | 1 / 1 |

#### X07: E034 (AUTO interest income) by age band of the primary customer, March 2026: MATCH

Cube query: `{"measures": ["ext_interest_income_auto.e034_interest_income_auto"], "dimensions": ["ext_interest_income_auto.age_band"], "timeDimensions": [{"dimension": "ext_interest_income_auto.accrual_month_end", "dateRange": ["2026-03-01", "2026-03-31"]}]}`

| Row | e034_interest_income_auto (Cube / SQL) |
| --- | --- |
| 30 to 44 | 425985.633616 / 425985.633616 |
| 45 to 59 | 387408.866896 / 387408.866896 |
| 60 and over | 366675.841232 / 366675.841232 |
| under 30 | 169741.361664 / 169741.361664 |

#### X08: E037 (CAD loans) and E038 (USD loans) outstanding balance by product, snapshot 2025-12-31: MATCH

Cube query: `{"measures": ["ext_loan_snapshots_cad.e037_outstanding_loan_balance_cad_loans"], "dimensions": ["ext_loan_snapshots_cad.product_code"], "timeDimensions": [{"dimension": "ext_loan_snapshots_cad.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`

Cube query: `{"measures": ["ext_loan_snapshots_usd.e038_outstanding_loan_balance_usd_loans"], "dimensions": ["ext_loan_snapshots_usd.product_code"], "timeDimensions": [{"dimension": "ext_loan_snapshots_usd.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`

| Row | e037_outstanding_loan_balance_cad_loans (Cube / SQL) | e038_outstanding_loan_balance_usd_loans (Cube / SQL) |
| --- | --- | --- |
| AUTO | 164234037.140000 / 164234037.140000 | 37029655.270692 / 37029655.270692 |
| MTG | 2609648908.690000 / 2609648908.690000 | null / null |
| PERS | 46724511.750000 / 46724511.750000 | 10270074.273228 / 10270074.273228 |
| SBL | 441102507.220000 / 441102507.220000 | 80813849.242896 / 80813849.242896 |

#### X09: E040 (USD new loan volume, principal at the orig_date rate) by product, calendar 2024: MATCH

Cube query: `{"measures": ["ext_new_loans_usd.e040_new_loan_volume_usd_loans"], "dimensions": ["ext_new_loans_usd.product_code"], "timeDimensions": [{"dimension": "ext_new_loans_usd.orig_date", "dateRange": ["2024-01-01", "2024-12-31"]}]}`

| Row | e040_new_loan_volume_usd_loans (Cube / SQL) |
| --- | --- |
| AUTO | 15705346.840000 / 15705346.840000 |
| PERS | 5373417.320000 / 5373417.320000 |
| SBL | 36532742.410000 / 36532742.410000 |

#### X10: E042 (USD collections, rate on paid_date) by month, 2026-Q1: MATCH

Cube query: `{"measures": ["ext_loan_payments_usd.e042_collections_usd_loans"], "timeDimensions": [{"dimension": "ext_loan_payments_usd.paid_date", "dateRange": ["2026-01-01", "2026-03-31"], "granularity": "month"}]}`

| Row | e042_collections_usd_loans (Cube / SQL) |
| --- | --- |
| 2026-01-01 | 4299721.564951 / 4299721.564951 |
| 2026-02-01 | 3765904.203586 / 3765904.203586 |
| 2026-03-01 | 3808718.407920 / 3808718.407920 |

#### X11: E044 (USD deposit balance) by product, snapshot 2026-09-30 (no rate that day: R2 falls back to 2026-09-29): MATCH

Cube query: `{"measures": ["ext_deposit_snapshots_usd.e044_deposit_balance_usd_accounts"], "dimensions": ["ext_deposit_snapshots_usd.product_code"], "timeDimensions": [{"dimension": "ext_deposit_snapshots_usd.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`

| Row | e044_deposit_balance_usd_accounts (Cube / SQL) |
| --- | --- |
| CHQ | 15033235.870896 / 15033235.870896 |
| GIC | 11242353.622879 / 11242353.622879 |
| SAV | 25342701.456085 / 25342701.456085 |

#### X12: E046 (USD inflows) and E048 (USD outflows) by product, May 2025: MATCH

Cube query: `{"measures": ["ext_deposit_inflows_usd.e046_deposit_inflows_usd_accounts"], "dimensions": ["ext_deposit_inflows_usd.product_code"], "timeDimensions": [{"dimension": "ext_deposit_inflows_usd.txn_date", "dateRange": ["2025-05-01", "2025-05-31"]}]}`

Cube query: `{"measures": ["ext_deposit_outflows_usd.e048_deposit_outflows_usd_accounts"], "dimensions": ["ext_deposit_outflows_usd.product_code"], "timeDimensions": [{"dimension": "ext_deposit_outflows_usd.txn_date", "dateRange": ["2025-05-01", "2025-05-31"]}]}`

| Row | e046_deposit_inflows_usd_accounts (Cube / SQL) | e048_deposit_outflows_usd_accounts (Cube / SQL) |
| --- | --- | --- |
| CHQ | 10982180.955385 / 10982180.955385 | 10878649.906010 / 10878649.906010 |
| GIC | 130362.739129 / 130362.739129 | 159993.331735 / 159993.331735 |
| SAV | 790473.361966 / 790473.361966 | 480811.827657 / 480811.827657 |

#### X13: E049, E051 trailing 3-month new loans and volume by product, as of 2025-03-31 (window 2025-01-01 to 2025-03-31): MATCH

Cube query: `{"measures": ["ext_trailing_3m_new_loans.e049_trailing_3_month_new_loans", "ext_trailing_3m_new_loans.e051_trailing_3_month_new_loan_volume"], "dimensions": ["ext_trailing_3m_new_loans.product_code"], "timeDimensions": [{"dimension": "ext_trailing_3m_new_loans.as_of_date", "dateRange": ["2025-03-31", "2025-03-31"]}]}`

| Row | e049_trailing_3_month_new_loans (Cube / SQL) | e051_trailing_3_month_new_loan_volume (Cube / SQL) |
| --- | --- | --- |
| AUTO | 560 / 560 | 24006290.340000 / 24006290.340000 |
| MTG | 291 / 291 | 112477600 / 112477600 |
| PERS | 486 / 486 | 9008148.230000 / 9008148.230000 |
| SBL | 310 / 310 | 53296173.720000 / 53296173.720000 |

#### X14: E050, E052 trailing 12-month new loans and volume, one row per as-of month-end 2024-04-30 to 2024-06-30, with covered_from and window_complete (incomplete windows, R4): MATCH

Cube query: `{"measures": ["ext_trailing_12m_new_loans.e050_trailing_12_month_new_loans", "ext_trailing_12m_new_loans.e052_trailing_12_month_new_loan_volume"], "dimensions": ["ext_trailing_12m_new_loans.covered_from", "ext_trailing_12m_new_loans.window_complete"], "timeDimensions": [{"dimension": "ext_trailing_12m_new_loans.as_of_date", "dateRange": ["2024-04-01", "2024-06-30"], "granularity": "month"}]}`

| Row | e050_trailing_12_month_new_loans (Cube / SQL) | e052_trailing_12_month_new_loan_volume (Cube / SQL) |
| --- | --- | --- |
| 2024-04-01, 2023-11-01, false | 2351 / 2351 | 295619514.130000 / 295619514.130000 |
| 2024-05-01, 2023-11-01, false | 2912 / 2912 | 367240502.270000 / 367240502.270000 |
| 2024-06-01, 2023-11-01, false | 3375 / 3375 | 424982212.330000 / 424982212.330000 |

#### X15: E054 trailing 12-month collections by currency, as of 2025-09-30 (window 2024-10-01 to 2025-09-30): MATCH

Cube query: `{"measures": ["ext_trailing_12m_collections.e054_trailing_12_month_collections"], "dimensions": ["ext_trailing_12m_collections.currency_code"], "timeDimensions": [{"dimension": "ext_trailing_12m_collections.as_of_date", "dateRange": ["2025-09-30", "2025-09-30"]}]}`

| Row | e054_trailing_12_month_collections (Cube / SQL) |
| --- | --- |
| CAD | 413552367.300000 / 413552367.300000 |
| USD | 38204350.127547 / 38204350.127547 |

#### X16: E056 trailing 12-month gross charge-offs and E058 net charge-offs by product, as of 2026-09-30 (window 2025-10-01 to 2026-09-30): MATCH

Cube query: `{"measures": ["ext_trailing_12m_charge_offs.e056_trailing_12_month_gross_charge_offs"], "dimensions": ["ext_trailing_12m_charge_offs.product_code"], "timeDimensions": [{"dimension": "ext_trailing_12m_charge_offs.as_of_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`

Cube query: `{"measures": ["ext_trailing_12m_net_charge_offs.e058_trailing_12_month_net_charge_offs"], "dimensions": ["ext_trailing_12m_net_charge_offs.product_code"], "timeDimensions": [{"dimension": "ext_trailing_12m_net_charge_offs.as_of_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`

| Row | e056_trailing_12_month_gross_charge_offs (Cube / SQL) | e058_trailing_12_month_net_charge_offs (Cube / SQL) |
| --- | --- | --- |
| AUTO | 1794252.787876 / 1794252.787876 | 1180976.378246 / 1180976.378246 |
| MTG | 4731685.150000 / 4731685.150000 | 2335841.250000 / 2335841.250000 |
| PERS | 1763197.940829 / 1763197.940829 | 1461718.225080 / 1461718.225080 |
| SBL | 9244444.717482 / 9244444.717482 | 6992598.969005 / 6992598.969005 |

#### X17: E059 (3-month) and E060 (12-month) trailing interest income by segment (each accrual's own month-end), as of 2025-12-31: MATCH

Cube query: `{"measures": ["ext_trailing_3m_interest_income.e059_trailing_3_month_interest_income"], "dimensions": ["ext_trailing_3m_interest_income.segment"], "timeDimensions": [{"dimension": "ext_trailing_3m_interest_income.as_of_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`

Cube query: `{"measures": ["ext_trailing_12m_interest_income.e060_trailing_12_month_interest_income"], "dimensions": ["ext_trailing_12m_interest_income.segment"], "timeDimensions": [{"dimension": "ext_trailing_12m_interest_income.as_of_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`

| Row | e059_trailing_3_month_interest_income (Cube / SQL) | e060_trailing_12_month_interest_income (Cube / SQL) |
| --- | --- | --- |
| premier | 7748084.379125 / 7748084.379125 | 27338668.036404 / 27338668.036404 |
| private | 1308689.215349 / 1308689.215349 | 4802570.046121 / 4802570.046121 |
| retail | 25872508.257681 / 25872508.257681 | 96692450.292200 / 96692450.292200 |
| small_business | 9959634.276479 / 9959634.276479 | 37660340.265701 / 37660340.265701 |

#### X18: E062 trailing 12-month net fee income and E064 trailing 12-month gross revenue by product family, as of 2025-06-30 (window 2024-07-01 to 2025-06-30): MATCH

Cube query: `{"measures": ["ext_trailing_12m_net_fee_income.e062_trailing_12_month_net_fee_income"], "dimensions": ["ext_trailing_12m_net_fee_income.product_family"], "timeDimensions": [{"dimension": "ext_trailing_12m_net_fee_income.as_of_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`

Cube query: `{"measures": ["ext_trailing_12m_gross_revenue.e064_trailing_12_month_gross_revenue"], "dimensions": ["ext_trailing_12m_gross_revenue.product_family"], "timeDimensions": [{"dimension": "ext_trailing_12m_gross_revenue.as_of_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`

| Row | e062_trailing_12_month_net_fee_income (Cube / SQL) | e064_trailing_12_month_gross_revenue (Cube / SQL) |
| --- | --- | --- |
| business lending | 3279869.914650 / 3279869.914650 | 37913137.466301 / 37913137.466301 |
| consumer lending | 207762.584400 / 207762.584400 | 18553872.363248 / 18553872.363248 |
| deposits | 336401.337100 / 336401.337100 | 336401.337100 / 336401.337100 |
| mortgage lending | 965896.500000 / 965896.500000 | 97613368.560000 / 97613368.560000 |

#### X19: E065 trailing 3-month support calls and E067 trailing 3-month complaints opened by region, as of 2026-02-28 (window 2025-12-01 to 2026-02-28): MATCH

Cube query: `{"measures": ["ext_trailing_3m_support_calls.e065_trailing_3_month_support_calls"], "dimensions": ["ext_trailing_3m_support_calls.region_code"], "timeDimensions": [{"dimension": "ext_trailing_3m_support_calls.as_of_date", "dateRange": ["2026-02-28", "2026-02-28"]}]}`

Cube query: `{"measures": ["ext_trailing_3m_complaints_opened.e067_trailing_3_month_complaints_opened"], "dimensions": ["ext_trailing_3m_complaints_opened.region_code"], "timeDimensions": [{"dimension": "ext_trailing_3m_complaints_opened.as_of_date", "dateRange": ["2026-02-28", "2026-02-28"]}]}`

| Row | e065_trailing_3_month_support_calls (Cube / SQL) | e067_trailing_3_month_complaints_opened (Cube / SQL) |
| --- | --- | --- |
| AB | 273 / 273 | 30 / 30 |
| BC | 298 / 298 | 52 / 52 |
| MB | 78 / 78 | 10 / 10 |
| NB | 38 / 38 | 6 / 6 |
| NL | 28 / 28 | 4 / 4 |
| NS | 55 / 55 | 10 / 10 |
| NT | 3 / 3 | null / null |
| NU | 1 / 1 | null / null |
| ON | 720 / 720 | 97 / 97 |
| PE | 6 / 6 | 1 / 1 |
| QC | 442 / 442 | 50 / 50 |
| SK | 64 / 64 | 7 / 7 |
| YT | 3 / 3 | null / null |

#### X20: E070 (SAV balance) and E073 (active SAV accounts) by account branch, snapshot 2025-03-31: MATCH

Cube query: `{"measures": ["ext_deposit_snapshots_sav.e070_deposit_balance_sav", "ext_deposit_snapshots_sav.e073_active_deposit_accounts_sav"], "dimensions": ["ext_deposit_snapshots_sav.branch_id"], "timeDimensions": [{"dimension": "ext_deposit_snapshots_sav.snapshot_date", "dateRange": ["2025-03-31", "2025-03-31"]}]}`

| Row | e070_deposit_balance_sav (Cube / SQL) | e073_active_deposit_accounts_sav (Cube / SQL) |
| --- | --- | --- |
| 101 | 33998665.472404 / 33998665.472404 | 1048 / 1048 |
| 102 | 14259777.537294 / 14259777.537294 | 438 / 438 |
| 103 | 19138276.539726 / 19138276.539726 | 617 / 617 |
| 104 | 23418656.543018 / 23418656.543018 | 856 / 856 |
| 105 | 6250318.352220 / 6250318.352220 | 264 / 264 |
| 106 | 17980959.783066 / 17980959.783066 | 559 / 559 |
| 107 | 6607813.998806 / 6607813.998806 | 194 / 194 |
| 108 | 11325845.490300 / 11325845.490300 | 372 / 372 |
| 109 | 9952602.333158 / 9952602.333158 | 321 / 321 |
| 110 | 6254771.604396 / 6254771.604396 | 202 / 202 |
| 111 | 8600226.374258 / 8600226.374258 | 154 / 154 |
| 112 | 4300861.189624 / 4300861.189624 | 156 / 156 |
| 113 | 2085359.593606 / 2085359.593606 | 100 / 100 |
| 114 | 1988422.080994 / 1988422.080994 | 79 / 79 |

#### X21: E075 (CHQ) and E077 (GIC) new deposit accounts by fiscal year (opened_date from 2023-11-01, R4): MATCH

Cube query: `{"measures": ["ext_new_deposit_accounts_chq.e075_new_deposit_accounts_chq"], "dimensions": ["ext_new_deposit_accounts_chq.fiscal_year"]}`

Cube query: `{"measures": ["ext_new_deposit_accounts_gic.e077_new_deposit_accounts_gic"], "dimensions": ["ext_new_deposit_accounts_gic.fiscal_year"]}`

| Row | e075_new_deposit_accounts_chq (Cube / SQL) | e077_new_deposit_accounts_gic (Cube / SQL) |
| --- | --- | --- |
| 2024 | 1456 / 1456 | 333 / 333 |
| 2025 | 1909 / 1909 | 406 / 406 |
| 2026 | 1978 / 1978 | 367 / 367 |

#### X22: E079 (SAV inflows) and E082 (SAV outflows) by age band of the primary holder on txn_date, August 2025: MATCH

Cube query: `{"measures": ["ext_deposit_inflows_sav.e079_deposit_inflows_sav"], "dimensions": ["ext_deposit_inflows_sav.age_band"], "timeDimensions": [{"dimension": "ext_deposit_inflows_sav.txn_date", "dateRange": ["2025-08-01", "2025-08-31"]}]}`

Cube query: `{"measures": ["ext_deposit_outflows_sav.e082_deposit_outflows_sav"], "dimensions": ["ext_deposit_outflows_sav.age_band"], "timeDimensions": [{"dimension": "ext_deposit_outflows_sav.txn_date", "dateRange": ["2025-08-01", "2025-08-31"]}]}`

| Row | e079_deposit_inflows_sav (Cube / SQL) | e082_deposit_outflows_sav (Cube / SQL) |
| --- | --- | --- |
| 30 to 44 | 1056632.627125 / 1056632.627125 | 1021810.039008 / 1021810.039008 |
| 45 to 59 | 1182857.906605 / 1182857.906605 | 1565359.358297 / 1565359.358297 |
| 60 and over | 1941171.546314 / 1941171.546314 | 1141510.006087 / 1141510.006087 |
| under 30 | 349334.689497 / 349334.689497 | 116271.293466 / 116271.293466 |

#### X23: E085 (premier) and E087 (small_business) outstanding loan balance by product (segment of the primary on the snapshot date), snapshot 2024-09-30: MATCH

Cube query: `{"measures": ["ext_loan_snapshots_premier.e085_outstanding_loan_balance_premier"], "dimensions": ["ext_loan_snapshots_premier.product_code"], "timeDimensions": [{"dimension": "ext_loan_snapshots_premier.snapshot_date", "dateRange": ["2024-09-30", "2024-09-30"]}]}`

Cube query: `{"measures": ["ext_loan_snapshots_small_business.e087_outstanding_loan_balance_small_business"], "dimensions": ["ext_loan_snapshots_small_business.product_code"], "timeDimensions": [{"dimension": "ext_loan_snapshots_small_business.snapshot_date", "dateRange": ["2024-09-30", "2024-09-30"]}]}`

| Row | e085_outstanding_loan_balance_premier (Cube / SQL) | e087_outstanding_loan_balance_small_business (Cube / SQL) |
| --- | --- | --- |
| AUTO | 24618566.693920 / 24618566.693920 | 13761300.345010 / 13761300.345010 |
| MTG | 380817633.480000 / 380817633.480000 | 234033250.640000 / 234033250.640000 |
| PERS | 6999753.912255 / 6999753.912255 | 3205070.304995 / 3205070.304995 |
| SBL | 24516551.919925 / 24516551.919925 | 249478829.035880 / 249478829.035880 |

#### X24: E090, E094 (private: primary's segment on orig_date) new loans and volume by application channel, calendar 2025: MATCH

Cube query: `{"measures": ["ext_new_loans_private.e090_new_loans_private", "ext_new_loans_private.e094_new_loan_volume_private"], "dimensions": ["ext_new_loans_private.application_channel"], "timeDimensions": [{"dimension": "ext_new_loans_private.orig_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`

| Row | e090_new_loans_private (Cube / SQL) | e094_new_loan_volume_private (Cube / SQL) |
| --- | --- | --- |
| branch | 89 / 89 | 11377709.900000 / 11377709.900000 |
| broker | 42 / 42 | 7334045.170000 / 7334045.170000 |
| online | 85 / 85 | 6417443.780000 / 6417443.780000 |

#### X25: E096 (retail) and E099 (small_business) approval rate (applicant's segment on decision_date) by channel, calendar 2025: MATCH

Cube query: `{"measures": ["ext_applications_decided_retail.e096_approval_rate_retail"], "dimensions": ["ext_applications_decided_retail.channel"], "timeDimensions": [{"dimension": "ext_applications_decided_retail.decision_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`

Cube query: `{"measures": ["ext_applications_decided_small_business.e099_approval_rate_small_business"], "dimensions": ["ext_applications_decided_small_business.channel"], "timeDimensions": [{"dimension": "ext_applications_decided_small_business.decision_date", "dateRange": ["2025-01-01", "2025-12-31"]}]}`

| Row | e096_approval_rate_retail (Cube / SQL) | e099_approval_rate_small_business (Cube / SQL) |
| --- | --- | --- |
| branch | 51.465352 / 51.465352 | 50.732951 / 50.732951 |
| broker | 58.881256 / 58.881256 | 56.800000 / 56.800000 |
| online | 50.321449 / 50.321449 | 49.807692 / 49.807692 |

#### X26: E102 (private active customers) and E106 (private multi-product customers) by region, snapshot 2026-06-30: MATCH

Cube query: `{"measures": ["ext_active_customers_private.e102_active_customers_private", "ext_active_customers_private.e106_multi_product_customers_private"], "dimensions": ["ext_active_customers_private.region_code"], "timeDimensions": [{"dimension": "ext_active_customers_private.snapshot_date", "dateRange": ["2026-06-30", "2026-06-30"]}]}`

| Row | e102_active_customers_private (Cube / SQL) | e106_multi_product_customers_private (Cube / SQL) |
| --- | --- | --- |
| AB | 99 / 99 | 66 / 66 |
| BC | 111 / 111 | 79 / 79 |
| MB | 20 / 20 | 15 / 15 |
| NB | 12 / 12 | 7 / 7 |
| NL | 8 / 8 | 6 / 6 |
| NS | 20 / 20 | 15 / 15 |
| NU | 1 / 1 | 1 / 1 |
| ON | 278 / 278 | 197 / 197 |
| PE | 4 / 4 | 3 / 3 |
| QC | 129 / 129 | 88 / 88 |
| SK | 26 / 26 | 19 / 19 |
| YT | 2 / 2 | 1 / 1 |

#### X27: E108 to E113 (60- and 120-day delinquency rate, balance, share) by product, snapshot 2025-09-30: MATCH

Cube query: `{"measures": ["ext_loan_snapshots_dpd.e108_60_day_delinquency_rate", "ext_loan_snapshots_dpd.e109_120_day_delinquency_rate", "ext_loan_snapshots_dpd.e110_60_day_delinquent_balance", "ext_loan_snapshots_dpd.e111_120_day_delinquent_balance", "ext_loan_snapshots_dpd.e112_60_day_delinquent_balance_share", "ext_loan_snapshots_dpd.e113_120_day_delinquent_balance_share"], "dimensions": ["ext_loan_snapshots_dpd.product_code"], "timeDimensions": [{"dimension": "ext_loan_snapshots_dpd.snapshot_date", "dateRange": ["2025-09-30", "2025-09-30"]}]}`

| Row | e108_60_day_delinquency_rate (Cube / SQL) | e109_120_day_delinquency_rate (Cube / SQL) | e110_60_day_delinquent_balance (Cube / SQL) | e111_120_day_delinquent_balance (Cube / SQL) | e112_60_day_delinquent_balance_share (Cube / SQL) | e113_120_day_delinquent_balance_share (Cube / SQL) |
| --- | --- | --- | --- | --- | --- | --- |
| AUTO | 0.334397 / 0.334397 | 0.106399 / 0.106399 | 732178.481318 / 732178.481318 | 275905.625647 / 275905.625647 | 0.377192 / 0.377192 | 0.142136 / 0.142136 |
| MTG | 0.160983 / 0.160983 | 0.117079 / 0.117079 | 4198113.190000 / 4198113.190000 | 2868484.740000 / 2868484.740000 | 0.166452 / 0.166452 | 0.113733 / 0.113733 |
| PERS | 0.763530 / 0.763530 | 0.224568 / 0.224568 | 581895.660619 / 581895.660619 | 122196.864225 / 122196.864225 | 1.074113 / 1.074113 | 0.225562 / 0.225562 |
| SBL | 0.442939 / 0.442939 | 0.182387 / 0.182387 | 2062070.698259 / 2062070.698259 | 960411.368396 / 960411.368396 | 0.419461 / 0.419461 | 0.195364 / 0.195364 |

#### X28: E114 (received), E117 (approvals), E120 (approval rate), branch channel, by product, calendar 2024: MATCH

Cube query: `{"measures": ["ext_applications_received_branch.e114_applications_received_branch"], "dimensions": ["ext_applications_received_branch.product_code"], "timeDimensions": [{"dimension": "ext_applications_received_branch.received_date", "dateRange": ["2024-01-01", "2024-12-31"]}]}`

Cube query: `{"measures": ["ext_applications_decided_branch.e117_approvals_branch", "ext_applications_decided_branch.e120_approval_rate_branch"], "dimensions": ["ext_applications_decided_branch.product_code"], "timeDimensions": [{"dimension": "ext_applications_decided_branch.decision_date", "dateRange": ["2024-01-01", "2024-12-31"]}]}`

| Row | e114_applications_received_branch (Cube / SQL) | e117_approvals_branch (Cube / SQL) | e120_approval_rate_branch (Cube / SQL) |
| --- | --- | --- | --- |
| AUTO | 1182 / 1182 | 664 / 664 | 62.819300 / 62.819300 |
| MTG | 798 / 798 | 435 / 435 | 59.834938 / 59.834938 |
| PERS | 1862 / 1862 | 745 / 745 | 45.124167 / 45.124167 |
| SBL | 2615 / 2615 | 1148 / 1148 | 49.122807 / 49.122807 |

#### X29: E123 outstanding loan balance YoY by product, 2025-02-28 vs 2024-02-29, with r15_e123 (smaller of the two customer counts): MATCH

Cube query: `{"measures": ["ext_yoy_outstanding_loan_balance.e123_outstanding_loan_balance_year_over_year_change", "ext_yoy_outstanding_loan_balance.r15_e123_customers"], "dimensions": ["ext_yoy_outstanding_loan_balance.product_code"], "timeDimensions": [{"dimension": "ext_yoy_outstanding_loan_balance.report_date", "dateRange": ["2025-02-28", "2025-02-28"]}]}`

| Row | e123_outstanding_loan_balance_year_over_year_change (Cube / SQL) | r15_e123_customers (Cube / SQL) |
| --- | --- | --- |
| AUTO | 38.142441 / 38.142441 | 4157 / 4157 |
| MTG | 16.905490 / 16.905490 | 5723 / 5723 |
| PERS | 35.772472 / 35.772472 | 2764 / 2764 |
| SBL | 49.183483 / 49.183483 | 2028 / 2028 |

#### X30: E124 new loan volume YoY by fiscal year: FY2025 vs FY2024 (FY2024 incomplete: from 2023-11-01) and FY2026 vs FY2025: MATCH

Cube query: `{"measures": ["ext_yoy_new_loan_volume.e124_new_loan_volume_year_over_year_change"], "dimensions": ["ext_yoy_new_loan_volume.fiscal_year"], "filters": [{"member": "ext_yoy_new_loan_volume.fiscal_year", "operator": "equals", "values": ["2025", "2026"]}]}`

| Row | e124_new_loan_volume_year_over_year_change (Cube / SQL) |
| --- | --- |
| 2025 | 20.106279 / 20.106279 |
| 2026 | -3.058931 / -3.058931 |

#### X31: E125 collections YoY by day (report_day), 2025-02-27 to 2025-03-01: 2025-02-28 compares with 2024-02-28 only: MATCH

Cube query: `{"measures": ["ext_yoy_collections.e125_collections_year_over_year_change"], "timeDimensions": [{"dimension": "ext_yoy_collections.report_day", "dateRange": ["2025-02-27", "2025-03-01"], "granularity": "day"}]}`

| Row | e125_collections_year_over_year_change (Cube / SQL) |
| --- | --- |
| 2025-02-27 | 15.676274 / 15.676274 |
| 2025-02-28 | 412.510528 / 412.510528 |
| 2025-03-01 | -4.917200 / -4.917200 |

#### X32: E125 collections YoY by month, February 2025 vs February 2024 (the earlier month includes 2024-02-29): MATCH

Cube query: `{"measures": ["ext_yoy_collections.e125_collections_year_over_year_change"], "timeDimensions": [{"dimension": "ext_yoy_collections.report_date", "dateRange": ["2025-02-01", "2025-02-28"], "granularity": "month"}]}`

| Row | e125_collections_year_over_year_change (Cube / SQL) |
| --- | --- |
| 2025-02-01 | 29.078126 / 29.078126 |

#### X33: E126 interest income YoY by product, calendar 2025-Q3 vs 2024-Q3: MATCH

Cube query: `{"measures": ["ext_yoy_interest_income.e126_interest_income_year_over_year_change"], "dimensions": ["ext_yoy_interest_income.product_code"], "timeDimensions": [{"dimension": "ext_yoy_interest_income.report_date", "dateRange": ["2025-07-01", "2025-09-30"]}]}`

| Row | e126_interest_income_year_over_year_change (Cube / SQL) |
| --- | --- |
| AUTO | 32.960584 / 32.960584 |
| MTG | 21.086257 / 21.086257 |
| PERS | 25.418519 / 25.418519 |
| SBL | 36.968290 / 36.968290 |

#### X34: E127 deposit balance YoY by currency, 2025-11-30 vs 2024-11-30: MATCH

Cube query: `{"measures": ["ext_yoy_deposit_balance.e127_deposit_balance_year_over_year_change"], "dimensions": ["ext_yoy_deposit_balance.currency_code"], "timeDimensions": [{"dimension": "ext_yoy_deposit_balance.report_date", "dateRange": ["2025-11-30", "2025-11-30"]}]}`

| Row | e127_deposit_balance_year_over_year_change (Cube / SQL) |
| --- | --- |
| CAD | 9.805334 / 9.805334 |
| USD | 5.874004 / 5.874004 |

#### X35: E128 active customers YoY by segment (each customer's own segment on each date), 2026-09-30 vs 2025-09-30: MATCH

Cube query: `{"measures": ["ext_yoy_active_customers.e128_active_customers_year_over_year_change"], "dimensions": ["ext_yoy_active_customers.segment"], "timeDimensions": [{"dimension": "ext_yoy_active_customers.report_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`

| Row | e128_active_customers_year_over_year_change (Cube / SQL) |
| --- | --- |
| premier | 28.100412 / 28.100412 |
| private | 34.744268 / 34.744268 |
| retail | 13.286385 / 13.286385 |
| small_business | 17.818389 / 17.818389 |

#### X36: E129 active primary borrowers by product (customer counts once under each product held as primary), snapshot 2025-06-30: MATCH

Cube query: `{"measures": ["ext_primary_borrowers.e129_active_primary_borrowers"], "dimensions": ["ext_primary_borrowers.product_code"], "timeDimensions": [{"dimension": "ext_primary_borrowers.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`

| Row | e129_active_primary_borrowers (Cube / SQL) |
| --- | --- |
| AUTO | 4882 / 4882 |
| MTG | 4978 / 4978 |
| PERS | 3593 / 3593 |
| SBL | 2114 / 2114 |

#### X37: E130 primary depositors by currency, snapshot 2024-12-31: MATCH

Cube query: `{"measures": ["ext_primary_depositors.e130_primary_depositors"], "dimensions": ["ext_primary_depositors.currency_code"], "timeDimensions": [{"dimension": "ext_primary_depositors.snapshot_date", "dateRange": ["2024-12-31", "2024-12-31"]}]}`

| Row | e130_primary_depositors (Cube / SQL) |
| --- | --- |
| CAD | 11011 / 11011 |
| USD | 1313 / 1313 |

#### X38: E131 active primary customers by region and in total, snapshot 2026-09-30: MATCH

Cube query: `{"measures": ["ext_active_primary_customers.e131_active_primary_customers"], "dimensions": ["ext_active_primary_customers.region_code"], "timeDimensions": [{"dimension": "ext_active_primary_customers.snapshot_date", "dateRange": ["2026-09-30", "2026-09-30"]}]}`

| Row | e131_active_primary_customers (Cube / SQL) |
| --- | --- |
| AB | 2321 / 2321 |
| BC | 2534 / 2534 |
| MB | 642 / 642 |
| NB | 386 / 386 |
| NL | 258 / 258 |
| NS | 477 / 477 |
| NT | 25 / 25 |
| NU | 22 / 22 |
| ON | 6798 / 6798 |
| PE | 82 / 82 |
| QC | 3762 / 3762 |
| SK | 526 / 526 |
| YT | 22 / 22 |

#### X39: E132 median new loan size by product (explicit middle-value median, R23), calendar 2025-Q2: MATCH

Cube query: `{"measures": ["ext_new_loans_median.e132_median_new_loan_size"], "dimensions": ["ext_new_loans_median.product_code"], "timeDimensions": [{"dimension": "ext_new_loans_median.orig_date", "dateRange": ["2025-04-01", "2025-06-30"]}]}`

| Row | e132_median_new_loan_size (Cube / SQL) |
| --- | --- |
| AUTO | 38800 / 38800 |
| MTG | 373200 / 373200 |
| PERS | 15000 / 15000 |
| SBL | 128100 / 128100 |

#### X40: E133 median deposit balance of active accounts by product (explicit middle-value median), snapshot 2025-12-31: MATCH

Cube query: `{"measures": ["ext_active_deposit_accounts.e133_median_deposit_balance"], "dimensions": ["ext_active_deposit_accounts.product_code"], "timeDimensions": [{"dimension": "ext_active_deposit_accounts.snapshot_date", "dateRange": ["2025-12-31", "2025-12-31"]}]}`

| Row | e133_median_deposit_balance (Cube / SQL) |
| --- | --- |
| CHQ | 5597.880000 / 5597.880000 |
| GIC | 34200.100000 / 34200.100000 |
| SAV | 9943.710000 / 9943.710000 |

#### X41: E134 applications per 1,000 active customers and r15_e134 (active customers) by segment, January 2026: MATCH

Cube query: `{"measures": ["ext_applications_per_1000_active_customers.e134_applications_per_1000_active_customers", "ext_applications_per_1000_active_customers.r15_e134_customers"], "dimensions": ["ext_applications_per_1000_active_customers.segment"], "timeDimensions": [{"dimension": "ext_applications_per_1000_active_customers.period_date", "dateRange": ["2026-01-01", "2026-01-31"]}]}`

| Row | e134_applications_per_1000_active_customers (Cube / SQL) | r15_e134_customers (Cube / SQL) |
| --- | --- | --- |
| premier | 82.361016 / 82.361016 | 2914 / 2914 |
| private | 83.200000 / 83.200000 | 625 / 625 |
| retail | 75.772503 / 75.772503 | 11165 / 11165 |
| small_business | 126.554895 / 126.554895 | 1849 / 1849 |

#### X42: E135 collections as a share of scheduled amount due by product, June 2025 (payments by paid_date, installments by due_date): MATCH

Cube query: `{"measures": ["ext_collections_vs_scheduled.e135_collections_as_a_share_of_scheduled_amount_due"], "dimensions": ["ext_collections_vs_scheduled.product_code"], "timeDimensions": [{"dimension": "ext_collections_vs_scheduled.event_date", "dateRange": ["2025-06-01", "2025-06-30"]}]}`

| Row | e135_collections_as_a_share_of_scheduled_amount_due (Cube / SQL) |
| --- | --- |
| AUTO | 110.478196 / 110.478196 |
| MTG | 134.506951 / 134.506951 |
| PERS | 109.237331 / 109.237331 |
| SBL | 102.608323 / 102.608323 |

#### X43: E136 net fee income per active customer by age band (fees: primary of the fee's loan or account on fee_date; active customers: own age on the month-end), November 2024: MATCH

Cube query: `{"measures": ["ext_net_fee_income_per_active_customer.e136_net_fee_income_per_active_customer"], "dimensions": ["ext_net_fee_income_per_active_customer.age_band"], "timeDimensions": [{"dimension": "ext_net_fee_income_per_active_customer.period_date", "dateRange": ["2024-11-01", "2024-11-30"]}]}`

| Row | e136_net_fee_income_per_active_customer (Cube / SQL) |
| --- | --- |
| 30 to 44 | 28.641477 / 28.641477 |
| 45 to 59 | 32.393828 / 32.393828 |
| 60 and over | 17.664991 / 17.664991 |
| under 30 | 10.305894 / 10.305894 |

#### X44: E137 interest income per active loan by branch, April 2025: MATCH

Cube query: `{"measures": ["ext_interest_income_per_active_loan.e137_interest_income_per_active_loan"], "dimensions": ["ext_interest_income_per_active_loan.branch_id"], "timeDimensions": [{"dimension": "ext_interest_income_per_active_loan.period_date", "dateRange": ["2025-04-01", "2025-04-30"]}]}`

| Row | e137_interest_income_per_active_loan (Cube / SQL) |
| --- | --- |
| 101 | 695.390261 / 695.390261 |
| 102 | 658.126668 / 658.126668 |
| 103 | 682.567441 / 682.567441 |
| 104 | 646.534848 / 646.534848 |
| 105 | 634.289914 / 634.289914 |
| 106 | 680.812034 / 680.812034 |
| 107 | 633.569589 / 633.569589 |
| 108 | 657.893191 / 657.893191 |
| 109 | 626.992699 / 626.992699 |
| 110 | 664.450289 / 664.450289 |
| 111 | 684.562630 / 684.562630 |
| 112 | 642.417931 / 642.417931 |
| 113 | 653.809530 / 653.809530 |
| 114 | 629.110985 / 629.110985 |

#### X45: E138 deposit balance per depositor by product (M40 by account, M42 customers once per product), snapshot 2025-06-30: MATCH

Cube query: `{"measures": ["ext_deposit_balance_per_depositor.e138_deposit_balance_per_depositor"], "dimensions": ["ext_deposit_balance_per_depositor.product_code"], "timeDimensions": [{"dimension": "ext_deposit_balance_per_depositor.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`

| Row | e138_deposit_balance_per_depositor (Cube / SQL) |
| --- | --- |
| CHQ | 9966.464062 / 9966.464062 |
| GIC | 43078.248675 / 43078.248675 |
| SAV | 30199.921039 / 30199.921039 |

#### X46: E139 active loans per active borrower by segment (loans by the primary's segment, borrowers by their own), snapshot 2025-06-30: MATCH

Cube query: `{"measures": ["ext_loans_per_active_borrower.e139_active_loans_per_active_borrower"], "dimensions": ["ext_loans_per_active_borrower.segment"], "timeDimensions": [{"dimension": "ext_loans_per_active_borrower.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`

| Row | e139_active_loans_per_active_borrower (Cube / SQL) |
| --- | --- |
| premier | 1.705793 / 1.705793 |
| private | 1.630380 / 1.630380 |
| retail | 1.648564 / 1.648564 |
| small_business | 2.744235 / 2.744235 |

#### X47: E140 complaints per 1,000 active customers by region, March 2025: MATCH

Cube query: `{"measures": ["ext_complaints_per_1000_active_customers.e140_complaints_per_1000_active_customers"], "dimensions": ["ext_complaints_per_1000_active_customers.region_code"], "timeDimensions": [{"dimension": "ext_complaints_per_1000_active_customers.period_date", "dateRange": ["2025-03-01", "2025-03-31"]}]}`

| Row | e140_complaints_per_1000_active_customers (Cube / SQL) |
| --- | --- |
| AB | 6.406834 / 6.406834 |
| BC | 5.760922 / 5.760922 |
| MB | 3.831418 / 3.831418 |
| NB | 3.257329 / 3.257329 |
| NL | 4.651163 / 4.651163 |
| NS | 10.781671 / 10.781671 |
| NT | 0 / 0 |
| NU | 0 / 0 |
| ON | 4.604052 / 4.604052 |
| PE | 0 / 0 |
| QC | 2.956636 / 2.956636 |
| SK | 4.618938 / 4.618938 |
| YT | 0 / 0 |

#### X48: E001, E005 (MTG) by collateral type (a loan under each type it holds; 'none' without collateral), snapshot 2025-06-30: MATCH

Cube query: `{"measures": ["ext_loan_snapshots_mtg.e001_outstanding_loan_balance_mtg", "ext_loan_snapshots_mtg.e005_active_loans_mtg"], "dimensions": ["loan_collateral_types.collateral_type"], "timeDimensions": [{"dimension": "ext_loan_snapshots_mtg.snapshot_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`

| Row | e001_outstanding_loan_balance_mtg (Cube / SQL) | e005_active_loans_mtg (Cube / SQL) |
| --- | --- | --- |
| cash_deposit | 128559549.390000 / 128559549.390000 | 336 / 336 |
| real_estate | 2435179105.930000 / 2435179105.930000 | 6575 / 6575 |

#### X49: E123 outstanding loan balance YoY by collateral type, 2025-06-30 vs 2024-06-30 (join fan-out handled per part): MATCH

Cube query: `{"measures": ["ext_yoy_outstanding_loan_balance.e123_outstanding_loan_balance_year_over_year_change"], "dimensions": ["loan_collateral_types.collateral_type"], "timeDimensions": [{"dimension": "ext_yoy_outstanding_loan_balance.report_date", "dateRange": ["2025-06-30", "2025-06-30"]}]}`

| Row | e123_outstanding_loan_balance_year_over_year_change (Cube / SQL) |
| --- | --- |
| cash_deposit | 24.099566 / 24.099566 |
| commercial_real_estate | 26.251989 / 26.251989 |
| equipment | 36.174281 / 36.174281 |
| none | 37.772607 / 37.772607 |
| real_estate | 16.410507 / 16.410507 |
| receivables | 32.704224 / 32.704224 |
| vehicle | 31.927625 / 31.927625 |

### Base model unchanged

SHA-256 of the 31 base YAML files and of `generate_model.py` were recorded before any change (`ext/base_hashes_before.txt`). After the final `python3 generate_model.py` (which rewrites the base YAML and then the ext YAML):

```
Base YAML files (31): before vs after the final rebuild
RESULT: all 31 identical
Combined hash of the 31 base files, concatenated in name order: before c1abe4e1172e4814def43a7162b336124ad786b2f2e64a76470c8467fc265e90
                                                               after  c1abe4e1172e4814def43a7162b336124ad786b2f2e64a76470c8467fc265e90
Files in cube/model/cubes: 134 (103 ext_*)
generate_model.py: before e66011faced88c09ab34386861bc5cb938178dc934c863fa3138007de9a2d3aa, after ef9f1040212d4c8b4af85ecce6ff3661e32dcee4f6c0657a00fd6502b26c59c8 (changed in main() only: skips ext_*.yml when cleaning, then calls generate_ext_model.main())
Base metric values: all 60 base metric measures re-queried for June 2025 (snapshots 2025-06-30) after the rebuild equal tests/all_measures_2025_06.json exactly (string comparison): 0 differ.
```

### Points the addendum leaves open, and how I decided

1. **Trailing as-of dates after the data.** E1 says a window crossing 2026-09-30 is incomplete and is reported for the dates covered, so as-of month-ends run until the window no longer overlaps the data (3-month to 2026-11-30, 12-month to 2027-08-31), flagged by `window_complete = false` with `covered_from` / `covered_to`. Windows entirely outside the data have no rows (refused, R4).
2. **Year-over-year at day grain and 29 February.** E1 compares a day with the same month and day one year earlier. 2025-02-28 compares with 2024-02-28; 2024-02-29 has no same day in 2025 and is left out of day comparisons (`report_day`) but belongs to February 2024 for the month, quarter and year comparisons (`report_date`). Checked in X31 and X32.
3. **Year-over-year periods after the data.** Earlier flow records are kept when placed after 2026-09-30, because a calendar year 2026 or FY2026 comparison needs the whole of 2025 (or FY2025) as its earlier value (E1: neither value is trimmed). Periods entirely after the data then show rows with only an earlier part; their change is null and the helper is 0 (R4: refused).
4. **Fixed attribute as a cube, not a measure filter.** One cube per fixed value keeps R25 ("a group without records has no row") exact for every version, at the cost of more cubes (66 of the 103).
5. **E009 to E016 and collateral type.** E3 allows collateral type for E001 to E008 but not E009 to E016, which live in the same per-product cube; the join is present and the descriptions say not defined (as the base model does for M04 to M11).
6. **E100 to E103 by product** use the products of the customer's active loans and accounts (as M49 does, R11); the same cube holds E104 to E107, for which product is not defined (stated in the dimension descriptions).
7. **E136** uses M37's own classification for the numerator (the primary customer of the fee's loan or account, on fee_date) and M49's for the denominator; **E134** classifies applications by the applicant on received_date (as M19).
8. **E135 grains**: the addendum lists E135 with the flow grains, including fiscal ones, so its cube has fiscal dimensions on each part's own date.

### What I could not implement in Cube (stated in descriptions instead)

- As in the base model, Cube cannot refuse a query: forbidden or undefined grains that remain possible are stated in the descriptions (quarter or year granularity on snapshot, as-of and YoY snapshot cubes; day on E033-E036 and E126; any grain but calendar month on E134, E136, E137, E140; `report_date` at day grain on E124 and E125, where `report_day` must be used; collateral type with E009-E016; product with E104-E107).
- R4 refusal and incomplete-period notes, and R15 suppression: the answering layer applies them, using `covered_from` / `covered_to` / `window_complete` for trailing windows and the R15 helpers (for YoY, the smaller of the two periods' counts).
- YoY "no row": a group with records in only one of the two periods returns a row with a null change (not no row); its R15 helper is 0, which marks it as not a row. The same holds for ratio groups without denominator records, and for count measures sharing a cube with other records (as in the base model).
