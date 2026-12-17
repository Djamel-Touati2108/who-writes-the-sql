---
id: snapshots
title: Balance snapshots (R5)
type: rule
related: [data-period, fiscal-calendar, money-and-fx, tables-lending, tables-deposit, grains-and-dimensions]
---

# Balance snapshots (R5)

**R5.** A balance snapshot is a month-end state. Never add balances across snapshot dates. A snapshot metric is reported as of one snapshot date, or per snapshot date (grouped by month).

## Snapshot tables and dates

- `loan_balance_snapshots`: one row per loan per month-end while the loan is active, in the loan's currency, with `balance` and `days_past_due`.
- `deposit_balance_snapshots`: one row per account per month-end while the account is not closed, with `balance` and `status` (open or dormant).

Both have 35 snapshot dates, every calendar month-end from 2023-11-30 to 2026-09-30. There are no snapshots between month-ends and none before 2023-11-30.

## Snapshot metrics

M01 to M11, M40 to M43, M48, M49 and M51 to M53.

Allowed time grains: one snapshot date, or grouped by month (one row per month-end). "End of quarter" or "end of year" means that period's last month-end, as a single date.

Forbidden: grouping by calendar quarter or year without picking one date (R5), and any fiscal grain (R6), even where a fiscal period happens to end on a month-end.

## How the data behaves

- A loan has snapshot rows while its status is active. When it is paid off or charged off, `closed_date` is set and the snapshots stop. A balance is never negative.
- A loan's balance falls by the `principal_part` of its posted payments and rises back when a payment is reversed.
- An account's month-end balance equals the previous month-end balance plus the month's posted credits minus its posted debits.
- `days_past_due` on a carried-over loan can reflect installments due before 2023-11-01, which are not held.
- Balances convert to CAD at the rate on the snapshot date (R2). The 2026-09-30 snapshot has no rate on its date (a Bank of Canada holiday), so it uses the 2026-09-29 rate.

## Pitfalls

- Summing a balance over several months to get a "quarterly balance". Not allowed. Day-weighted averages of month-end balances appear only as the R13 denominator of M35 and M39.
- Picking a date that is not a month-end. There is no snapshot on it.
- "Active" is defined by the metric (for example balance greater than 0), not just by the presence of a snapshot row.
