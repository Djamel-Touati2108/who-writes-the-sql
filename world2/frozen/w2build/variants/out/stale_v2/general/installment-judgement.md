---
id: installment-judgement
title: Missed and judged installments (R14)
type: rule
related: [tables-lending, data-period, M29, M30, M31]
---

# Missed and judged installments (R14)

**R14.** An installment is missed if no posted payment for it is made on or before due_date plus 30 days. Installments due after 2026-08-31 are not yet judged and are left out of on-time and missed-installment metrics.

**R14.** An installment is missed if no posted payment for it is made on or before `due_date` plus 30 days. Installments due after 2026-07-31 are not yet judged and are left out of on-time and missed-installment metrics: one month is allowed after the 30-day window for late payment reversals to arrive. A period or row whose installments are all unjudged has no on-time rate and no missed count; the answer says they are not yet judged.

## What an installment is

An installment is identified by (`loan_id`, `installment_no`) in `loan_payments`. Each installment has one or more rows, one per payment attempt:

- status posted: a payment that counts. A posted payment always covers at least the scheduled amount; there are no partial payments.
- status reversed: a payment that was reversed. A reversed payment may be followed by a new row for the same installment.
- status unpaid: no `paid_date` and `amount` 0. If the installment is paid later, a new posted row follows.

Rows exist only for installments due from 2023-11-01 to 2026-09-30. Small-business loans (SBL) pay one installment every 3 months; all other loans pay monthly.

## Where R14 applies

- M30 (on-time payment rate) and M31 (missed installments) use only judged installments: those with `due_date` on or before 2026-07-31.
- A period or row made only of installments due after 2026-07-31 (for example August or September 2026) has no on-time rate and no missed count. Do not report 0 or 100 percent; say the installments are not yet judged.
- A period that mixes judged and unjudged installments uses only the judged ones.
- M29 (scheduled installments) is a plain count of distinct installments and is not limited by R14.

## Pitfalls

- Counting payment rows instead of distinct installments.
- Treating a reversed row as paid. Only posted rows count.
- Including installments due in August or September 2026 in M30 or M31.
- Reporting a zero missed count for a period with no judged installments.
- Comparing `amount` with `scheduled_amount` to decide whether an installment was covered. Not needed: any posted payment covers at least the scheduled amount.
- Using the last row's status only. An installment is paid on time, or not missed, if any posted row has a `paid_date` within the window.
