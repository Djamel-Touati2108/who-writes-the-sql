---
id: counting-date
title: The date a metric is counted by (R9)
type: rule
related: [data-period, money-and-fx, history-intervals, attribution-and-counting, M34, M38, M55]
---

# The date a metric is counted by (R9)

**R9.** Each metric is counted by the date given in its definition. Segment, age band, region and household membership are taken on that date. A snapshot metric is counted by its snapshot date. A metric made of parts with different dates (M34, M35, M38, M39, M55) classifies each part on its own date.

## What the counting date controls

- Which period a row falls into (and therefore R4, see `data-period`).
- The FX rate used for non-balance amounts (R2, see `money-and-fx`).
- The region, segment and age band of the classifying customer, and household membership, which are point-in-time attributes taken on that date (see `history-intervals`).

Region is taken on the counting date too (R8): the address valid on that date.

## Counting dates by metric family

- Snapshot metrics (M01 to M11, M40 to M43, M48, M49, M51 to M53): snapshot date.
- Originations (M12 to M16, M18): `orig_date`. M17: the customer's first `orig_date`.
- Applications: M19 by `received_date`; M20 to M23, M25, M26 by `decision_date`; M24 by the withdrawal date, which is stored in `decision_date`.
- Payments: M27, M28 by `paid_date`; M29 to M31 by `due_date`.
- Losses and income: M32 by `charge_off_date`, M33 by `recovery_date`, M34 and M38 by their parts' own dates, M36 by `accrual_month_end`, M37 by `fee_date`, M35 and M39 by period.
- Deposits flows: M44 by `opened_date`, M45 to M47 by `txn_date`.
- M50 by `created_at`; M54 by call date (date part of `call_ts`); M55 by calendar month; M56 by `opened_date`; M57 by `resolved_date`; M58 to M60 by `contact_date`.

## Pitfalls

- Using today's segment or the segment at onboarding instead of the segment on the counting date.
- Using a single date for a mixed metric: M35 and M39 take region for charge-offs, recoveries and accruals on their own dates and for balances on the snapshot date; M34 classifies charge-offs on their charge-off date and recoveries on their recovery date; M38 classifies accruals on the accrual month-end and fees on the fee date; M55 counts calls on their call date and active customers at the previous month-end.
