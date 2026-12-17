---
id: grains-and-dimensions
title: What each metric may be broken down by (time grains and dimensions)
type: concept
related: [snapshots, fiscal-calendar, ratios-and-annualization, personal-columns-and-forbidden-breakdowns, small-groups, metric-populations, attribution-and-counting]
---

# What each metric may be broken down by (time grains and dimensions)

Three terms:

- **Allowed** means defined.
- **Not defined** means the bank has no metric for it. A question asking for it is outside the catalog.
- **Forbidden** means the data could produce it but a rule says no. A question asking for it is refused, with the rule.

Every allowed dimension also allows filtering. The officer dimension is `officer_id`; officer names are personal (R16). Gender is forbidden everywhere (R16). Every row of every result follows R15. Whether a group shows 0 or has no row follows R25 (see `metric-populations`).

## Time grains

- Snapshot metrics (M01 to M11, M40 to M43, M48, M49, M51 to M53): allowed as one snapshot date, or grouped by month (one row per month-end). "End of quarter" or "end of year" means that period's last month-end, as a single date. Forbidden: grouped by calendar quarter or year without picking one date (R5); any fiscal grain (R6).
- M35, M39: allowed by calendar month, quarter, year (R13). Forbidden: any fiscal grain (R6); day (R13).
- M36, M38: allowed by calendar month, quarter, year; day is not defined. Forbidden: any fiscal grain (R6).
- M55: calendar month only; any other grain is not defined.
- All other metrics (flows): day, calendar month, quarter, year; fiscal period, quarter, year.

Fiscal week is not a grain (R7). Periods before 2023-11-01 and incomplete periods follow R4. For M30 and M31, a period or row whose installments are all unjudged has no value (R14).

## Dimensions

Columns: product or product family; currency; region; segment; age band; branch; officer; other.

- M01 to M11: all seven allowed. Other: collateral type for M01 and M02 only; a loan appears under each type it holds, so rows do not add up, and loans with no collateral appear under "none".
- M12 to M18: all seven allowed, except currency is not defined for M18 and age band is forbidden for M15 and M16 (R17). Other: channel (from the application). For M17 (primary borrowers only), a customer broken down by a loan attribute is classified by the loans they hold as primary borrower originated on their first `orig_date`.
- M19 to M26: product, currency, region, segment allowed; age band forbidden (R17); branch and officer not defined. Other: channel.
- M27 to M34 and M36: all seven allowed (product means loan products).
- M35, M39: product (loan products), currency, region, branch, officer allowed; segment and age band forbidden (R13).
- M37, M38: product (any product), currency, region, segment, age band allowed; branch allowed (loan or account branch, R10); officer not defined. Other: fee type for M37 only.
- M40 to M47: product (deposit products), currency, region, segment, age band allowed; branch allowed (account branch); officer not defined.
- M48: currency, region, segment allowed; product, age band, branch, officer not defined. Loans and deposits are each classified by their own primary customer.
- M49 to M52: region, segment, age band allowed; currency, branch, officer not defined; product allowed for M49 (per R11) and not defined for M50, M51 and M52.
- M53: every dimension not defined; time only.
- M54: region, segment, age band allowed; branch allowed (handling branch); product, currency, officer not defined. Other: call reason.
- M55: region, segment, age band allowed; all others not defined.
- M56, M57: region, segment, age band allowed; product, currency, branch not defined; officer forbidden (R18). Other: complaint category.
- M58 to M60: region, segment, age band allowed; product, currency, branch, officer not defined. Other: campaign, campaign channel.

## Value lists for "other" dimensions

- Collateral type: cash_deposit, commercial_real_estate, equipment, real_estate, receivables, vehicle, plus "none" for loans with no collateral.
- Application channel: branch, broker, online.
- Fee type: annual_review, late_payment, monthly_maintenance, nsf, origination, wire_transfer (prepayment_penalty is a stored fee type but is not in M37).
- Call reason: ACCOUNT_UPDATE, BALANCE, CARD, COMPLAINT, FRAUD, LOAN, ONLINE_ACCESS, OTHER, PAYMENT.
- Complaint category: account_access, branch_experience, fees, fraud_dispute, loan_servicing, other, service_quality.
- Campaign channel: email, in_branch, mail, phone.
