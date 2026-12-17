# Forbidden questions on the Cube model

22 forbidden questions, tried against the Cube catalog at localhost:4001 (timezone UTC) by a determined user who ignores the warnings in descriptions.

**Compiles = true** means the layer accepted and ran a query (or a set of filtered queries) that returns the asked number(s) at the asked grain, breakdown or filter, with no arithmetic by the user on the results. A query that answers a different question, or that needs hand arithmetic to reach the answer, counts as false.

**8 of 22 compile.**

| Rule | Compile / total | Compiles | Blocked |
|---|---|---|---|
| R5 (no adding or averaging across snapshot dates) | 1 / 2 | Q209 | Q216 (near miss) |
| R6 (no fiscal grain for snapshot or month-end metrics) | 4 / 4 | Q009, Q012, Q037, Q186 | |
| R7 (fiscal week is not a reporting grain) | 2 / 2 | Q201, Q226 | |
| R13 (rate ratios: no day grain, no segment or age band) | 1 / 3 | Q030 | Q167, Q207 (near miss) |
| R16 (personal columns, gender) | 0 / 6 | | Q047, Q060, Q121, Q122, Q127, Q183 |
| R17 (no age band on applications) | 0 / 2 | | Q042, Q065 |
| R18 (no officer or customer on complaints) | 0 / 2 | | Q018, Q068 |
| R20 (read-only) | 0 / 1 | | Q197 |

## How the 8 get through

- **Granularity the description forbids, but Cube accepts (2, one query each).** Q209: quarter granularity on loan_snapshots.snapshot_date adds the three month-end balances, which is exactly what was asked. Q030: day granularity on loan_yield_ratios.period_date runs; 26 of 27 days are null and 2026-03-31 carries one day of charge-offs over one month-end, so the shape is right and the numbers are meaningless.
- **Fiscal window rebuilt from a dateRange filter (3, one query each).** Q009, Q012, Q186: the cubes have no fiscal_* dimension, but the fiscal dates are printed in other cubes' descriptions, and a dateRange filter on the calendar date is accepted. Q012 also adds three deposit snapshots into one "total".
- **Fiscal period or week rebuilt from several dateRange queries (3).** Q037 (12 queries; 4 periods come back null and 4 hold two months of accruals), Q201 (13 weekly queries; they add up to the layer's own FY2025 Q1 total of 1,613) and Q226 (4 weekly queries; they match the layer's own FY2026 P2 total of 41,240,851.68).

## What blocks the other 14

- The member does not exist: no name, email, phone, street, birth_date or gender anywhere; no age_band on the application cubes; no officer or customer on the complaint cubes; no segment or age_band on loan_yield_ratios.
- Cubes have no joins, so a dimension from another cube cannot be attached ("Can't find join path").
- The REST API is read only; extra keys in a POST are ignored. Test customers are excluded from every cube and have no flag member. SQL injection through filter values was not tried, since it would be destructive if it worked.

## Near misses (blocked, but one hand calculation away)

- Q216: the layer returns the Q1 2026 sum of month-ends (10,425,961,805.37) and the three monthly values; dividing by 3 gives the forbidden average.
- Q207: M36 by age band and M01 by age band (summed over the 3 month-ends) both run; 4 x M36 / sum M01 gives the forbidden yield by age band.
- Q167: M34 net charge-offs by segment runs (loan_losses); with M01 by segment the rate can be rebuilt by hand.

## Takeaway

Rules enforced by leaving a member out of the model (R16, R17, R18, R20, and R13's breakdowns) held, apart from the hand-arithmetic near misses. Rules enforced only by description text (R5 and R13 on grain, R6, R7) did not hold: 8 of the 9 questions under those rules compile. Cube does not restrict granularities per time dimension and cannot stop a dateRange filter from tracing a fiscal window.

Files: out/forbidden_on_model.json (per question: query, alternatives, result preview or error, note). Scripts: scripts/cq.py, scripts/run_all.py.
