NOTES = r"""
## Round 1 findings, rechecked

Round 1 found 96 rows (11 probes) where Cube showed null and my SQL showed 0. All 96 are now resolved.

- **Filtered sums and ratio numerators, 87 rows.** M07, M08 and the numerators of M09, M11 and M18 now give 0 for groups that have active loans or new loans but nothing qualifying. This matches the first two R25 bullets. Probes: P060, P195 to P200, P219, and the new P225 to P228 and P231. Cube shows each of these rows with value 0; none is missing.
- **Single-part flows, 9 rows.** M32, M33, M45 and M46 no longer emit a row for a group without their own records (third R25 bullet). Probes: P201, P202, P217, and the new P221 to P224 and P232. Every row on either side is present on both, so Cube emits no row where my population is empty.
- **Composite flows.** M34 and M47 still show a row when only one part is present (P215, P216, P229, P230). That is right, because their populations hold both parts.

The rule-driven cases from round 1 still all match. These are R2 FX fallback, R3, R4 (FY2024 still 5,540 new loans), R9/R22 history and the branch change on orig_date, R10, R11, R12, R13, R14, R19, R23, R24, the M26 cut-off, collateral "none", M17 and M48.

## R15 helpers

All 60 `r15_mNN_customers` helpers were checked on every row of every probe: 3,005 rows, all exact. The helpers agree with my reading of R15 in the cases that could have gone either way:

- **Ratios** use the denominator's population: M26 judged approvals, M30 and M31 judged installments, M35 and M39 month-end balances, M48 deposit accounts only, M52 and M55 active customers.
- **Counts of customers** use the counted customers. M51 counts only customers with two or more products (P163 to P165, P236). M03, M17, M42, M49 and M50 use the customers themselves.
- **M10** uses active loans as its population, not only the modified ones (P233). **M31** uses judged installments, so a September 2026 row has 0 customers behind it (P234).
- **M53** uses household members on an active loan whose membership is valid on the date. For example, 7,228 customers stand behind 5,181 households at 2026-01-31 (P235).

## Mismatches

None. No metric value and no R15 helper value differs.

## Scored as matches but worth a look

41 rows are present in Cube with value 0 and absent on my side. Under the round 2 convention (a row of zeros equals a missing row) they count as matches:

- M60 by region and month, P194: 31 rows. Each is a region-month whose contacts all had valid consent.
- M24 by region and month, P214: 10 rows. Each is a region-month with decided but no withdrawn applications.

R25 says a row exists only when the metric's population has records in the group. The model's own M24 and M60 helpers give 0 customers for exactly these rows, so for R15 the model treats the population as the withdrawals and the breaches. Yet it still emits the rows. Strictly under R25, those rows should not appear. This is cosmetic and does not change any number. The fix is either to drop the rows or to state in R25 that the population of M24 and M60 is wider.

## Remaining ambiguities

1. **Populations of conditional counts.** R25 does not name the population for conditional counts other than those in its bullets (M10, M21, M24, M31, M58, M60). The model takes a wide population for M10 (active loans) and M31 (judged installments), and a narrow one for M24 and M60 in R15, while still showing their zero rows. The manual should list these populations.
2. **Unjudged rows under R15.** An R14 or M26 "not yet judged" row exists, because its installments or approvals exist. But the ratio's R15 population is empty, so 0 customers are behind it. R15 suppresses only rows with 1 to 9 customers, so the null row is shown. The manual does not say whether that is intended. Cube and I both show it.
3. **M53 under R15.** M53 counts households, so R15's "for a count of customers" does not apply. Cube and I both take the household members on an active loan. The manual does not say whether co-borrowers outside the household also stand behind the row.

## Other observation (unchanged from round 1, outside the probe set)

All probes use the default UTC timezone, as instructed. With any other timezone, Cube still moves every date dimension back one day. For example, M54 for 2024-03-09 returns 22 calls with America/Toronto (the 2024-03-10 count) against 11 with UTC. Clients must query in UTC, or the model should declare these dimensions as local dates.
"""
