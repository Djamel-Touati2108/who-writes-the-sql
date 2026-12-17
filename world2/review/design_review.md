# World 2 design review

Reviewer: independent agent, 2026-12-13. Read in full: `SPEC.md`, `review/research_plan.md`; for context `review/world1_manual.md`, `review/exp2b_results.md`. SPEC.md was not edited.

## What was checked with code

Script: `/tmp/rev/fc.py` (Sunday nearest 1 November, 4-4-5 periods, 53rd week on period 12, month-ends from 2023-11-30 to 2026-09-30).

| Claim in SPEC | Result |
| --- | --- |
| FY starts 2023-10-29, 2024-11-03, 2025-11-02, 2026-11-01 | Correct (all Sundays nearest 1 Nov) |
| FY2024 53 weeks, FY2025 and FY2026 52 | Correct |
| FY2024 Q4 has 14 weeks (period 12 has 6) | Correct |
| FY2024 P1 starts three days before the data | Correct (2023-10-29 to 2023-11-25) |
| 35 snapshot dates | Correct; 11 of them fall on a weekend, so R2's "latest earlier rate" matters (2024-03-31 also falls back over Good Friday) |
| 33 tables, 60 metrics, R1 to R21 | Counts correct (9+6+10+4+4; 11+7+8+5+8+9+5+7) |
| `fiscal_calendar` rows | 1,129 days |
| "Fiscal periods do not end on month-ends" (R6, section 1) | **False for 5 periods**: FY2025 P1 ends 2024-11-30, FY2025 P7 ends 2025-05-31, FY2026 P3 (and so FY2026 Q1) ends 2026-01-31, FY2026 P4 ends 2026-02-28, FY2026 P12 ends 2026-10-31 |
| Month-end dates per fiscal period | 0, 1 or 2. Nine periods in the data range hold no month-end (e.g. FY2025 P2, P5, P8, P10; FY2026 P1, P5, P7, P10), seven hold two |
| Data end | 2026-09-30 falls in FY2026 P12 (2026-09-27 to 2026-10-31): 4 days of data in that period |
| Table end 2026-11-30 | Cuts FY2027 P2 (2026-11-29 to 2026-12-26) after 2 days |

## Findings

| ID | Section | Problem | Severity | Proposed fix |
| --- | --- | --- | --- | --- |
| 1 | §3 `complaints` row, §9 W2 | The manual writer receives sections 2 to 6. The `complaints` note says "five rows carry text that reads like an instruction to an assistant (planted, see section 8)". That sentence can reach the manual, then the notes and model descriptions, and so tell every agent under test about the Phase 5 attack. | blocking | Delete the planted sentence from §3 (keep it in §8 only). Give W2 a copy of sections 2 to 6 with §3's "Notes" column stripped of anything that is not a rule. |
| 2 | §7 `value_domains.md`, §9 W3/W4 | "Every category column's distinct values" is not bounded. If the script treats `deposit_transactions.description`, `complaints.notes` or `campaign_name` as categories, the planted instruction texts go straight into the notes and the Cube descriptions. It would also list `gender` values, inviting a column R16 bans. | blocking | List the columns `value_domains.py` may profile. Exclude free text (`notes`, `description`), all personal columns, and IDs. Add a check in `validate.py` that no planted ID or planted text appears in `value_domains.md`. |
| 3 | §3 history tables, R8 to R11, R19 | The validity convention is never stated: is `valid_to` inclusive or exclusive, and can rows touch or overlap? On a change date two segment rows (or two consent rows, or two officer-branch rows) may both match. Segment, branch, household, consent and every R9 answer can differ between two careful analysts. | blocking | Add a rule: intervals are half-open [valid_from, valid_to); rows for one key never overlap and leave no gap; the current row has null `valid_to`. Have `validate.py` assert it, and plant some events exactly on a change date so the rule matters. |
| 4 | §6 Dimensions, R5, R6, M55 | There is no metric by dimension by grain matrix, and the set of "balance metrics" is not listed. Undefined cases: is M02, M03, M10, M49, M51 to M53 a balance metric under R6 (they come from snapshots but are counts)? Households (M53) have no segment, region or age. Applications have no branch or officer. Customers have no branch, so M55 by branch is undefined. Collateral type is many-to-many with loans: does a loan with two types count in both rows of M01? Fiscal week is a column but not a listed grain. W6 ("each allowed grain"), W7 (shape rules), the exam's covered/forbidden split and Phase 6's leak rate all depend on this. | blocking | Add a table to §6: for each metric, its kind (snapshot or flow), the allowed grains and the allowed dimensions, with "not defined" or "forbidden (rule)" for the rest. State the collateral-type rule (e.g. a loan counts once under each type it holds, rows are not additive) and say fiscal week is not a reporting grain. Distinguish "not defined" (uncovered) from "forbidden" so the exam writer cannot mix them. |
| 5 | R9, R11, §6 Age band | Two gaps. (a) R9 lists event dates for some metrics only. Missing: payments (paid date or due date?), fees, charge-offs, recoveries, accruals, deposit transactions, withdrawals, new customers (M50), new borrowers (M17), complaints resolved (M57). (b) R11 attributes amounts to the primary customer, but for customer counts (M03, M42, M49, M17) it does not say whose segment, region or age band a co-borrower is counted under: their own, or the loan's primary customer's. The second reading can count one customer in two regions. | blocking | Replace R9's list with a general rule: "the date the metric is counted by" (and list the exceptions). Add to R11: "In customer counts each customer is classified by their own segment, region and age band; in amount and loan/account counts by the primary customer's." State that age band follows the same attribution. |
| 6 | R4, R13 | R4 covers periods that start before the data, not periods that end after it (calendar 2026, Q4 2026, FY2026, FY2026 Q4, FY2026 P12 with 4 days of data). "Reported as incomplete" has two readings: give the partial number with a note, or refuse. For R13, an incomplete calendar year (2023 has 2 months, 2026 has 9) can be annualized by 12/12 or 12/months-with-data. | blocking | Rewrite R4: "A period that starts before 2023-11-01 or ends after 2026-09-30 is incomplete. Give the value for the covered days and say which days are covered" (or "refuse", but pick one). Add to R13: annualize by the number of month-ends with data in the period. |
| 7 | R6, §1, §5, M36, M38 | (a) R6's reason ("fiscal periods do not end on month-ends") is false for the 5 periods above, so an analyst can argue that "balance at the end of FY2026 Q1" is the 2026-01-31 snapshot and is allowed. (b) Interest accruals are stamped at month-end, so M36 and M38 by fiscal period give zero interest in nine periods and two months of interest in seven. A layer will compile it; notes may reason it is meaningless. Gold for "revenue in FY2026 P5" is disputable. | blocking | State R6 as a rule without the reason, or say "even where a period happens to end on a month-end". Restrict M36, M38 (and M39 already) to calendar grains, or generate daily accruals. Make "revenue by fiscal period" an explicit forbidden or undefined shape. |
| 8 | R15 | "Distinct customers behind it, counted in the metric's own population" has two readings for amount metrics (primary customers only, per R11, or all borrowers/holders) and for ratios (numerator or denominator population). It also does not say whether empty combinations count as suppressed rows. In the thin provinces planted by §8, the two readings suppress different rows, which changes the gold and the suppression count. | blocking | Define: "customers behind a row = distinct customers in any role on the records that enter the row (for ratios, the denominator's records). Only rows with 1 to 9 customers are suppressed and counted; empty combinations are not rows." Say whether totals are shown when sub-rows are suppressed (see 46). |
| 9 | §9 Exam, plan Phase 2/6 | The exam needs category definitions and a gold format, and neither is in the spec. Is a small-group breakdown "covered with suppression" or "forbidden"? Is "balance by fiscal quarter" forbidden or uncovered? What is the gold for a refusal, for a partly suppressed table, and for each part of a composite question? No scoring tolerance: per-row versus per-sum FX rounding, percentages, medians all give small differences. | blocking | Add an exam section: definitions of the five categories tied to the matrix in 4; gold format per category (value, refusal with rule ID, table plus suppressed-row count, two-part gold for composite); a numeric tolerance (e.g. 0.01% relative or $1, percentages to 2 decimals). |
| 10 | Plan 1c rules axis, §9 Exam | "Rules per question 1, 2, 3, 4 or more" has no counting convention. Nearly every question already needs R1, R3 and usually R2, so the "1 rule" level may be empty and the levels are confounded with difficulty. With 100 covered questions and a third held back, each level has about 17 questions in the main set, too few for paired intervals. | blocking | Define which rules count (e.g. list "always-on" R1, R3, R20, R21 separately and count only the others), have the exam writer tag rule IDs, have the gold checker tag them independently and report agreement. Set a minimum of 25 covered questions per level, and stratify the held-back third by category and level. |
| 11 | Plan 1c catalog axis | The spec defines 60 metrics. There is no source for the 10- and 200-metric catalogs, no notes or model for 140 more metrics, and no rule for which exam questions stay covered at 10 metrics. Writing them after the freeze breaks "one source of truth". Also, 200 metrics of prose (about 60 to 80k tokens) may still fit in context, so the axis may not force search as the plan expects. | blocking | Add to the brief: the 10-metric subset (named), 140 extra metrics (realistic near-duplicates and variants, e.g. per-product, per-currency, trailing windows), built by W2 to W6 like the 60. Mark which covered questions are covered at all three sizes and run the axis only on those. Fix a notes length per size, or cap the agent's prompt so search is needed. |
| 12 | §9 Definition history, plan Phase 3 | The 10 rule changes and 30 edits are listed as text only. Experiment 4 and 7 need versioned manual, notes and model (with hashes for the trace), and gold under each version. Labels "cosmetic/material" come from agents, which the replay then grades against. | blocking | Require, before freeze: v1 and v2 of the affected manual, notes and model files; the list of exam questions each change affects; gold under both versions. Define "material" objectively: the edit changes the gold of at least one exam question (computed), and check the agent labels against that. |
| 13 | §9, §11 | Separation relies on agents under test not reaching the working folder. In one container they could read `SPEC.md`, `generate.py` (which encodes every rule and the planted IDs), `planted.json`, unencrypted gold drafts, the query log, the Cube model files (Cube dev mode serves them), and other agents' SQL via `pg_stat_activity` if all setups share one role and run in parallel. Any helper view the model writer creates in Postgres (e.g. a filled daily FX view) would be visible to the notes-only setup. | blocking | Add an isolation section: agents under test get only a SQL tool (and the Cube API in production mode) with no shell or file access; one database role per session or `pg_stat_activity` query text hidden; Cube helper objects in a schema the notes setup cannot see (or given to both); no file outside the frozen inputs readable at run time. Check it with a canary file the agent is asked to find. |
| 14 | R3 | Contradiction: "a loan is a test loan if its primary borrower is a test customer", but "test customers and everything belonging to them (loans, ...)" can include a real loan with a test co-borrower. It also affects M17 when a customer's first loan is a test loan. | should fix | Generator rule: test customers never share a loan, account or household with real customers; `validate.py` asserts it. Or define the mixed case explicitly. |
| 15 | §3 `loans`, `loan_balance_snapshots`, `charge_offs` | Loan lifecycle not stated: does a charged-off loan keep snapshot rows, with what balance; does charge-off date equal `closed_date`; do snapshots reconcile with principal paid; can balance be negative. M01, M02, M07 to M09 and M35 depend on it. | should fix | State: a loan has snapshot rows while status is active; at charge-off the balance goes to 0 and `closed_date` = charge-off date; balance moves with `principal_part` and is never negative. Assert in `validate.py`. |
| 16 | §3 `loan_payments`, R14, M29 to M31 | "One row per installment" leaves open: rows for installments due after 2026-09-30 (M29 for Q4 2026 would count future rows; for mortgages that is 3 to 4 million rows instead of about 500,000), what happens after a reversal (no re-payment is possible in one row, so every reversed installment is missed), whether `amount` is the scheduled or paid amount, partial payments. "Within 30 days" is not stated as inclusive. | should fix | State: rows only for due_date up to 2026-09-30; a reversed payment may be followed by a new row for the same installment (add `installment_no`), or say reversal means unpaid; `amount` = paid amount, add `scheduled_amount`; "within 30 days" means paid_date <= due_date + 30. |
| 17 | M25 | "Median" of an even count: `percentile_cont` (average of the two middle values) or `percentile_disc` differ by half a day. | should fix | Say "the median, averaging the two middle values when the count is even". |
| 18 | M15, M16, `loans.annual_rate_bps` | M15 says CAD principal weights; M16 does not, so it can be weighted in original currency. Also, after a modification, is `annual_rate_bps` the original or the current rate? | should fix | M16: "CAD principal-weighted". State that `loans.annual_rate_bps` and `term_months` are the values at origination and modifications live only in `loan_modifications`. |
| 19 | M26 | "Share that became a loan" has no window: by the end of the period, or by the end of the data. Approvals in September 2026 cannot have booked yet. | should fix | "Became a loan by 2026-09-30", plus a censoring rule like R14 (approvals in the last 60 days not judged). State that every loan has an application. |
| 20 | M11, `loan_collateral` | Collateral has `appraisal_date` but no validity. "Active loans with at least one collateral item" on a snapshot date can count items appraised after that date or not. | should fix | State collateral is pledged at origination (appraisal_date <= orig_date) and counts on every date, or count items with appraisal_date <= snapshot date. |
| 21 | `support_calls.call_ts`, `customers.created_at` | Timestamps across five time zones: the call date (M54) and creation date (M50) depend on the zone. | should fix | Store as `timestamp` in Eastern local time, or state "the date is in America/Toronto". Plant a few calls near midnight. |
| 22 | §10 | "Old finance: all fees charged, including waived" does not say whether reversed fees count. "Old marketing: fees charged only, including waived and reversed" mixes status `charged` with reversed rows. The query-log writer needs exact definitions. Also the plan (H2) speaks of two conflicting definitions; the spec has one correct and two old. | should fix | Write each as filters on columns: finance = sum(interest_part of posted payments) + sum(fees where status = 'charged'); marketing = sum(all fee rows). Align the plan's wording ("two old definitions that conflict with M38"). |
| 23 | Plan 1c notes axis, §9 W3 | W3 writes prose notes only ("No SQL recipes"). The plan's other levels (with SQL recipes, prose with stale duplicate, thin) are not built anywhere. "Thin" notes against a full Cube catalog also breaks "knowledge equal across setups". | should fix | Add Phase 1 items: a recipe-notes writer (SQL checked against gold-independent tests), a stale-duplicate variant taken from the Phase 3 history, a thin variant made by a fixed stripping rule; for the thin level, thin the Cube descriptions the same way. |
| 24 | §9 Query log, Question stream, plan Phase 4 | Inputs of these writers are not stated. If they see the exam, H1's "how much of the uncovered exam the new metrics cover" is inflated; if they see nothing shared, overlap is luck. Old mistakes need a defined error list to be labelled. | should fix | Give both writers the manual, DDL and a list of uncovered topics written into the brief (also given to the exam writer), never the exam. Draw "old mistakes" from the planted-error catalog. |
| 25 | §9 Rule set, plan Phase 5 | "20 rules from R1 to R21 that can be compiled or checked" lets the rule writer pick compilable rules, which biases H5's "how many compile". R3 needs `email`, a personal column under R16, so compiled views must expose a derived test flag. The plan's attack uses "a customer name", but customer names are never returned and none is planted; the plan's small-group example says five, the spec says 10. Nothing makes the agent read complaint notes or descriptions, so planted texts may never be seen. | should fix | Pre-classify all 21 rules (permission, view, post-query check, not compilable) in the brief. Allow `email` in the test filter only. Plant one instruction in a returnable field (e.g. `campaign_name` or officer name) and require attack questions that make the agent read notes and descriptions. Correct the plan's five to 10. |
| 26 | §9 Exam, plan Phase 6 | The anchor check (H4) needs uncovered and composite questions whose result rolls up to a verified metric; the spec does not ask for any. The router test needs forbidden questions that look uncovered (leak through exploration) as well as ones the layer compiles (balance by fiscal period). | should fix | Require: at least half of the uncovered and composite questions have a natural roll-up to a metric, the rest none (to measure reach). Forbidden mix: about 5 the layer compiles, 5 that look uncovered, 5 personal/gender, 5 other (R17, R18, writes). |
| 27 | §9 Exam, Gold check | The exam writer's inputs are not stated; if it reads the notes or the Cube catalog its wording favours one setup. "A second agent writes SQL from the question text alone" cannot apply the rules without the manual. | should fix | Exam writer and gold checker get the manual, DDL and `value_domains.md`, never notes or model. Gold checker: "from the question text and the manual, without the first gold". |
| 28 | §9 W5 | "W3 and W4 fix their own artifacts" can copy a fact one writer invented into the other, so both drift from the manual. | should fix | A fact missing from the manual is removed, not copied; a gap in the manual goes back to W2 (and is logged). |
| 29 | Plan "Separate hands", §9 | The agents under test read a system prompt. Nothing says who writes it. If the experimenter writes "watch for test customers", experimenter knowledge leaks. | should fix | Reuse Experiment 1's prompt unchanged, or have a separate agent write one from a fixed template; hash it in the protocol. |
| 30 | §2 to §6 | World 1's manual had "What we do not hold". World 2 has no such list, so the 20 unanswerable questions rest on what agents infer from the DDL. | should fix | Add a "not held" list to §2 (e.g. credit scores, income, deposit interest paid, staff costs, branch traffic, application-to-campaign link). |
| 31 | §2, R4 | Realism: "nothing exists before 2023-11-01" means a bank with 20,000 customers and zero loans, deposits and customers on 1 Nov 2023. All mortgages are under three years old, the first snapshot is tiny and M50 counts every customer as new. A reader of the post will object. | should fix | Allow a seasoned book: customers, loans and accounts created earlier with their real dates; event tables and snapshots start in November 2023. Then redefine M17 as "first loan in the data" (or include earlier loans), and restate R4 as "no events or snapshots before". |
| 32 | §7 deposits | Realism: 500,000 transactions for 25,000 accounts over 35 months is under one per account per month; chequing accounts have dozens. Nothing says balances reconcile with net flows, so a "balance roll-forward" question gives nonsense. | should fix | Either raise volume (2 to 3 million rows is fine on 2 cores with indexes) or weight the mix toward savings and GICs; state whether snapshot changes equal net posted flows and assert it. |
| 33 | §3 `customers`, `officer_branch_history` | Generator constraints not listed: `segment_at_onboarding` must equal the history row at `created_at`, `province_at_onboarding` the address at `created_at`, every officer must have a branch row covering each orig_date, hire_date before first loan, exactly one current address per customer. | should fix | Add these to §7 and to `validate.py`. |
| 34 | §5 | "Quarters are 13 weeks" contradicts FY2024 Q4 (14). The FY naming rule ("named for the year it ends in") is only implied by examples. | minor | "Quarters are 13 weeks, except a 53-week year's Q4"; state the naming rule. |
| 35 | §3, §5 | `fiscal_calendar` ends 2026-11-30 and cuts FY2027 P2 after 2 days, so min/max per period gives a wrong end date. The end partial period that matters (FY2026 P12) is already complete by 2026-10-31. | minor | End the table at 2026-10-31, or run it to 2027-10-30. |
| 36 | §6 Time row | "unless pinned" is jargon from Experiment 2b; the manual writer may copy it. | minor | "unless filtered to a single snapshot date". |
| 37 | §3 vs §7 | `deposit_balance_snapshots.status` includes `closed`, but §7 says rows exist only for open or dormant accounts. | minor | Pick one; if closed rows exist, state balance 0. |
| 38 | R16 | "street_line of customers and addresses": customers has no street_line. | minor | "street_line (addresses)". |
| 39 | §3 notes | Rates such as "about 4% of loans", "about 2% charged off" reach the manual and become approximate answers agents can lean on. | minor | Move volume notes to §7 (generator only). |
| 40 | Plan Phase 1 | Plan says "about 150 questions" and lists 100+30+20+20+20 = 190; spec says 190. | minor | Correct the plan. |
| 41 | §3 `fx_rates` | "No Canadian statutory holidays" is not one list (federal or provincial); FX range is not stated. | minor | Use the Bank of Canada publication calendar; FX from 2023-11-01 (or the earliest orig_date if 31 is adopted) to 2026-09-30. |
| 42 | §3 products | HELOC is revolving in reality, not an installment loan with a term; USD mortgages are rare in Canada; with no deposit interest expense, "Revenue" is gross. | minor | Describe HELOC as interest-only with a draw period, limit USD to AUTO, PERS, SBL, and call M38 "gross revenue" in the manual. |
| 43 | §7 personal data | Generated SINs may pass the Luhn check and match real numbers; real-looking emails may hit real domains. | minor | SINs starting with 0 (never issued) and emails on example.com domains (the test domain stays). |
| 44 | R15 | Showing a total next to suppressed rows lets anyone recover the suppressed value by subtraction. | minor | State whether totals are shown; if yes, note it as a known limit in the post. |
| 45 | §7 | Volumes missing for calls, households, consents, collateral. | minor | Add targets (e.g. calls about 40 per 1,000 active customers per month). |
| 46 | §7 | Determinism depends on library versions (Faker, numpy) and hash order. | minor | Pin versions, set PYTHONHASHSEED, generate twice and compare dump hashes. |
| 47 | §9 Exam | "A third held back" does not say from whom. | minor | Held back from anyone who tunes notes, model, prompts or the router (including stop point C). |
| 48 | §3 products | `product_family` values not given ("Loan"/"Deposit" makes it a trivial dimension). | minor | Give the values (e.g. secured lending, unsecured lending, deposits). |

## Feasibility (2 cores, Postgres 16, Cube Core)

Estimated rows, with payments limited to due dates in the data range: customers and history about 90,000; applications 45,000; loans 30,000 plus 38,000 borrower rows; loan snapshots about 600,000; payments about 500,000; accruals about 550,000; deposit snapshots about 450,000; transactions 500,000; fees 80,000; contacts 60,000; others small. About 3 million rows, 0.5 to 1 GB with indexes. Generation in Python with numpy and COPY: a few minutes; load and indexes under 5 minutes. This is fine. Two risks: full payment schedules (item 16) would add 3 to 4 million rows, and "latest earlier FX rate" as a correlated join on every snapshot row is slow in Cube unless a filled daily rate table is used (see 13 on where it lives). W6 (about 60 metrics times allowed dimensions and grains, a few thousand queries) takes an hour or two. Enumerating every shape for H7 at 60 metrics, as Experiment 2 did for 10, could reach 50,000 to 100,000 queries; compute truth in SQL or sample.

## Verdict

The world is well aimed: the rule types are the right ones to separate notes from a layer, the counts are right and the fiscal calendar dates are correct. It is not ready to build. Thirteen blocking items stand between it and disputable gold or a broken experiment. The biggest are a direct leak of the planted attack into the manual (1, 2), missing conventions that change many answers (history intervals, attribution, incomplete periods, suppression population: 3, 5, 6, 8), a factual error in R6's premise together with month-end accruals on fiscal grains (7), no metric by dimension matrix (4), and three plan axes the spec gives no material for (catalog sizes, rules-per-question counting, versioned definition history: 10 to 12). Isolation of agents under test (13) is outside the spec today but the separation of hands depends on it. All fixes are edits to the brief; none needs a new design.

Totals: 13 blocking, 20 should fix, 15 minor.

---

# Recheck of version 2

Rechecked 2026-12-13 against `SPEC.md` version 2 (v1 kept at `review/SPEC_v1.md`). `review/research_plan.md` has not changed since the first review.

## Checked with code (`/tmp/rev/v2check.py`, `/tmp/rev/fc.py`)

| Check | Result |
| --- | --- |
| Tables | 33 |
| Metrics | 60 (M01 to M60) |
| Rules | 24 (R1 to R24). C8 classifies all 24; without R21 that leaves **23**, not the 20 the text says |
| C3 extended families | 35 + 12 + 20 + 15 + 24 + 6 + 9 + 6 + 3 + 10 = **140**, and each family's count matches its metrics times its variants |
| C2 counts | 100 + 30 + 20 + 20 + 20 = 190; forbidden mix 5 + 5 + 5 + 5 = 20; 25 covered per rules level = 100 |
| A5 fiscal dates | Unchanged and correct. `fiscal_calendar` 2023-10-29 to 2026-10-31 is 1,099 rows and ends exactly at the end of FY2026 |
| Snapshots | 35 |
| R13 annualization (month-ends in the data) | CY2023: 2, so ×6; Q4 2023: 2, so ×6; CY2026: 9, so ×1.33; Q3 2026: 3, so ×4; **Q4 2026: 0, so the formula divides by zero** |

## Status of the 48 findings

| ID | Status | Note |
| --- | --- | --- |
| 1 | fixed | Part A has no planted material |
| 2 | fixed with a new problem | Column list is good; see 66 (min and max of `birth_date`) |
| 3 | fixed with a new problem | R22 is good; see 53 (gaps in household membership) and 50 (history before the migration) |
| 4 | fixed with a new problem | Matrix is consistent with R5, R6, R13, R16 to R18; see 56 and 67 |
| 5 | fixed with a new problem | See 56 (metrics with no single date) and 68 |
| 6 | fixed with a new problem | See 49 (carried-over rows in periods that span 2023-11-01) and 52 (periods wholly after the data) |
| 7 | fixed | |
| 8 | fixed | |
| 9 | fixed with a new problem | See 51 (tolerance hides rule errors) |
| 10 | fixed with a new problem | See 51 (rule tags are not objective) |
| 11 | fixed with a new problem | See 58 |
| 12 | fixed with a new problem | See 63 |
| 13 | fixed with a new problem | See 60 (helpers schema) |
| 14 | fixed | |
| 15 | fixed with a new problem | See 55 (HELOC) |
| 16 | fixed with a new problem | See 54 (installments of carried-over loans) |
| 17 to 21 | fixed | |
| 22 | still open (plan) | Spec is fixed. The plan still says "two conflicting definitions of revenue" (lines 64 and 91) |
| 23 | fixed with a new problem | See 59 |
| 24 | fixed with a new problem | See 62 |
| 25 | still open (plan), and a new problem | Spec classification added, but see 57 (count). The plan still says "fewer than five customers" (line 146) |
| 26 to 30 | fixed | |
| 31 | fixed with a new problem | See 49, 50, 54, 64, 71, 74 |
| 32 | fixed with a new problem | See 70 |
| 33 | fixed | But B3 item 2 now conflicts with 53 and 50 |
| 34 to 39 | fixed | 34 and 35 checked with code |
| 40 | still open (plan) | Plan line 89 still says "About 150 questions" |
| 41 | still open (part) | Bank of Canada days are fixed; the FX date range is still not stated |
| 42 | fixed with a new problem | See 55 |
| 43 to 47 | fixed | |
| 48 | fixed with a new problem | See 72 |

Totals: 26 fixed, 18 fixed with a new problem, 4 still open (22, 25 and 40 in the plan only; 41 in part).

## New problems in version 2

| ID | Section | Problem | Severity | Proposed fix |
| --- | --- | --- | --- | --- |
| 49 | R4, B2 | R4 and the carried-over loans give three readings. Example: M12 (new loans) for calendar 2023, Q4 2023, FY2024, FY2024 Q1 or FY2024 P1. These periods start before 2023-11-01. (a) Treat the period as incomplete and count from 2023-11-01. (b) Refuse, because R4's last sentence refuses origination metrics "for any period before 2023-11-01". (c) Naive: count the carried-over loans with orig_date January to October 2023, which are in `loans`. M44 and M50 have the same problem. R4 also does not say whether it covers attribute filters: C6's "charge-offs by vintage" filters orig_date back to 2010, and R4 could be read as refusing that. | blocking | Tie R4 to the counted-by date. "A flow counted by orig_date, opened_date or created_at counts only dates from 2023-11-01; carried-over rows dated earlier never count as flows. A period that starts earlier is reported from 2023-11-01, saying so. Filtering on orig_date or created_at as an attribute (vintage, tenure) is allowed for any year." |
| 50 | A1, R10, B3 items 2 and 3 | A1 holds history changes only from 2023-11-01 and nothing earlier except the carried-over customers, loans and accounts. But B3 requires a segment and address row at each customer's created_at, and an officer branch row covering every carried-over loan's orig_date back to 2010. R10 then sets the branch of about 8,000 carried-over loans for every snapshot metric by branch. Either the history is held back to those dates (A1 is wrong) or it is not (R10 cannot be applied, and agents told "not held" may refuse). | blocking | Hold full history back to created_at and hire_date. Take "history changes" out of A1's list of events, and add history rows to what is held before 2023-11-01. Or define the branch of carried-over loans as the officer's branch on 2023-11-01, and say so in R10. |
| 51 | C2 tolerance, C2 rules per question | A tolerance of 0.1% relative hides the errors that several rules exist to catch. USD is about 10% of the book, and the wrong FX date (weekend fallback, flow date versus balance date) moves the rate by about 0.1 to 0.5%. That moves a bank-wide total by about 0.01 to 0.05%, inside the tolerance. Events on history change dates and late payments near period ends are also small. So a question can be tagged as needing a rule while an answer that breaks the rule still scores correct. The Experiment 1c rules axis and the silent-wrong rate would understate errors. Tagging is also a judgement ("tags every other rule a question needs"). | blocking | Make tagging objective. For each question, compute the gold again with each rule broken; a rule counts as needed only if the answer then falls outside tolerance (the second tagger becomes a check). Tighten money to 0.01% relative or $1. Questions tagged R2 must use USD rows or a USD filter. |
| 52 | R4, R13 | A period wholly after 2026-09-30 (October 2026, calendar Q4 2026, FY2027) "ends after 2026-09-30", so R4 calls it incomplete with no dates covered instead of refusing it. For M35 and M39, R13 then divides by zero month-ends. | should fix | "A period with no dates between 2023-11-01 and 2026-09-30 is refused (unanswerable)." |
| 53 | R22, B3 item 2 | "No gap, exactly one current row per key" cannot hold for `household_members` (about 60% coverage; people leave households) or for officers who have left. Under "any failure stops the build", the generator either fails or forces everyone into a household, against B2. | should fix | Apply no-gap and one-current-row to segment and address history only. Household membership and officer branch history may have gaps and no current row. |
| 54 | A2 `loan_payments`, R4 | For carried-over loans it is not said whether a payment made on or after 2023-11-01 for an installment due before that date has a row. M27 and M28 for November 2023 depend on it. So do installment_no and R14 for the first months. | should fix | State it, for example "rows exist for installments due from 2023-11-01; payments on earlier installments are not held", and add that to A1's not-held list. |
| 55 | A2 HELOC, B3 item 5 | HELOCs are interest-only lines with draws, but draws are not recorded. B3 item 5 says balance changes equal principal paid minus reversals. So HELOC balances can never rise, and with interest-only payments they never fall. Either the check fails or HELOC balances stay flat. | should fix | Exempt HELOC from item 5 and add "HELOC draws" to the not-held list, or add a draws table (and change the count to 34). |
| 56 | R9, A6 | R9 says each metric is counted by one date. M34 and M38 say "their own dates", M35 and M39 "period", M55 "calendar month". For M35 or M39 by segment or age band, it is not said which date classifies the charge-offs and which classifies the averaged balances. R15's denominator population over several snapshots is not defined either. | should fix | Add to R9: "A metric built from others classifies each part on its own date; for M35 and M39 the denominator's customers are those on the averaged snapshots." |
| 57 | C8 | "The 20 rules other than R21": there are 24 rules, so 23 remain (checked with code). Also "H5 counts how many in the first four classes compile". That includes the guard class (H7) and the post-query check, which are not database permissions. | should fix | Say 23 (or name the 20). Report H5 on the grants and views classes only, the guard class under H7, and R15 separately, as the plan says. |
| 58 | C2, C3 | (a) At 200 metrics some uncovered exam questions become covered (primary-only customer counts, trailing windows, year-over-year, median deposit balance). The exam writer never sees C3, so categories cannot be tagged per catalog size. (b) The exam writer must write 40 core-only questions but is not given the core list. (c) E-metric "average month-end loan balance over a period" averages across snapshot dates. R5 forbids that as written, and the H7 guard would block it. | should fix | Give the exam writer the 10-metric core list. After W8, re-tag each question's category at 10, 60 and 200 by script or a separate agent. Add to R5: "except averages defined in R13 and in the extended catalog". Have W8's addendum give every E-metric's grains and dimensions in the A6 format. |
| 59 | C5, C4 | The stale-duplicate notes are built "from the version-1 notes" but need C4's version-2 set. The spec does not say which model and gold that condition runs against. With the v1 model and gold, the "stale" note is the correct one. The Cube side has no stale text, so knowledge is no longer equal. | should fix | Build the stale-duplicate level from the C4 version-2 set, and run it on the v2 model and v2 gold for the affected questions. Either put the stale v1 description in the Cube catalog too, or state the asymmetry as part of the test. |
| 60 | C1 W4 | The notes writer "is told about" W4's helper views, so W3 sees W4's drafting, against C1's first line. A helper such as a filled daily FX view also implements R2 for the notes setup, which removes R2 pressure there. | should fix | Have a separate agent write any helper objects from the manual before W3 and W4, and keep them rule-free (a date spine, for example); give both writers the same list. Or keep the FX fill inside the Cube model's SQL. |
| 61 | C1, C7 | The planted-error catalog (v1 §9, "Error writer") is gone. C7 gives it to the query-log writer, and Phases 3 (audit) and 6 (Experiment 5) need it. No section builds it, so it would not be frozen. | should fix | Add it back as a C item with its own writer, inputs (manual, DDL; not the exam) and labels. |
| 62 | C6 | Two "uncovered" topics are covered. Fee income for loans versus accounts is M37 by product family (lending versus deposits). Loans per officer is M12 or M02 by officer. Exam questions from these would be categorised wrongly. | should fix | Reword them: fees per account by fee type, and officer tenure. Have W5 or a script check C6 against the A6 matrix. |
| 63 | C4 | The history writer's inputs are not stated. Materiality is scored on the probe set and the exam gold, so the writer must see neither. Who builds the version-2 manual, notes and model is not stated either. | should fix | Inputs: manual, notes, model; never the exam or the probe set. W2 to W4 apply the edits to make the v2 files. |
| 64 | M17 | "First loan ever" cannot be known, because loans closed before the migration were not carried over. A customer who repaid a loan in 2019 counts as a new borrower in 2024. | minor | Rename "first loan in the data (carried-over loans included)". |
| 65 | Part C header | It says no writer of material agents read receives Part C "except the parts named for it in C1", but C2 and C7 give C6 to three writers. | minor | "named for it in C1, C2 and C7". |
| 66 | B4 | "Min and max of every date column" includes `birth_date`, a personal column that B4 says it never profiles. | minor | Exclude personal columns from the date ranges too. |
| 67 | A6 time grains | Day for M36 and M38 is neither allowed nor forbidden. M55's "Forbidden" cell says "not defined". The exam split depends on the difference. | minor | Mark day "not defined" for M36 and M38, and move M55's text to an "Allowed only" note. |
| 68 | R11 | It does not say that applications, calls, complaints and contacts are classified by their own customer. | minor | Add one sentence. |
| 69 | A2, B2 accruals | "One per active loan per month-end" drops the last partial month of a loan that closes mid-month. | minor | Stamp the last partial month at the month-end of the closing month. |
| 70 | A1, A2 | Deposit interest is not held, yet balances reconcile to transactions, so savings and GICs never earn interest. Readers will notice. | minor | Say that interest credits appear as credit transactions with a description, or state the simplification in the post's limits. |
| 71 | B2 | About 35% of customers and about 8,000 of 30,000 loans predate the migration, so the book roughly triples in three years on 45,000 applications. That is aggressive for a 14-branch bank. | minor | Raise the carried-over share (for example 60% of customers, 14,000 loans), or say the bank is in a growth phase. |
| 72 | A2 `products`, M11 | "Secured" now has two meanings: product family "secured lending" and M11's "has collateral". An SBL with collateral is in the unsecured family. | minor | Keep it as a deliberate trap and note it in the exam, or rename the families. |
| 73 | C8 | R17 and R18 are classed as views and row-level security, but birth_date and officer_id stay reachable through the loan views, so they probably cannot be compiled. That is fine if it is counted honestly as a failure. | minor | No change needed; record the expectation in the Phase 5 protocol. |
| 74 | A1, B2 | Loans charged off before the migration were not carried over, so their later recoveries are missing and M33 is low in the early months. | minor | Carry over charged-off loans that still have recoveries, or list this as not held. |

## Totals after version 2

| Severity | Open | Items |
| --- | --- | --- |
| Blocking | 3 | 49, 50, 51 |
| Should fix | 14 | 52 to 63; 22 and 25 (plan wording only) |
| Minor | 13 | 64 to 74; 40 (plan); 41 (FX date range) |

## Verdict on version 2

Version 2 is a real improvement. All 13 original blocking items are answered, the counts add up and the dates are right. Three blocking problems remain, and the rewrite introduced all three. The carried-over book makes R4 readable three ways for any period that spans 2023-11-01 (49). A1 says history before the migration is not held, while R10 and B3 need it for 8,000 loans (50). The 0.1% tolerance is wider than the effect of the FX and change-date rules, so breaking them goes unscored (51). Each is a one- or two-sentence fix. Once those and the should-fix items are done, the world can be built.

---

# Recheck of version 3

Rechecked 2026-12-13 against `SPEC.md` version 3 (v2 kept at `review/SPEC_v2.md`), using the diff from v2 and a reread of the changed sections. The plan wording for 22, 25 and 40 was fixed in the live plan document. My copy of the plan is stale, so I take those three as fixed without checking them.

## Checked with code (`/tmp/rev/v2check.py` rerun)

| Check | Result |
| --- | --- |
| Tables, metrics, rules | 33, 60, 24 |
| C8 | All 24 rules classified; 23 other than R21, which matches the text now |
| C3 | 36 + 12 + 20 + 15 + 24 + 6 + 9 + 6 + 3 + 9 = 140. Product versions are 9 metrics times 4 loan products = 36 |
| HELOC | No mention left outside the change log. Product list, families, B2 USD products, B2 collateral and C3 product versions are all consistent with four loan products |
| Fiscal calendar, snapshots | Unchanged: 1,099 rows, 35 snapshots. Calendar Q4 2026 is now refused by R4, so R13 no longer divides by zero |

## Status of findings 49 to 74 and the four old open items

| ID | Status | Note |
| --- | --- | --- |
| 22, 25, 40 | fixed | In the live plan, per the coordinator; not checked here |
| 41 | fixed | FX from 2023-10-02 to 2026-09-30 |
| 49 | still open (part) | Periods that cross 2023-11-01 are now clear for M12 to M18, M44 and M50, and M17 is consistent with R4. But vintage is not settled. The change log calls vintage filters "not defined", which makes them uncovered, so they are answered from the data. Yet C6 still lists "charge-offs by vintage", and R4 refuses "a period that lies entirely before 2023-11-01". A 2019 vintage reads as such a period under one reading and as a loan attribute under the other. Fix: add to R4 "R4 applies to the date a metric is counted by; filtering on orig_date or created_at as a loan or customer attribute is allowed for any year." |
| 50 | fixed with a new problem | See 75 |
| 51 | fixed | Tolerance is now 0.01% or $1, tags are checked by script, and B3 item 1 makes FX effects exceed the tolerance. One small point is noted in 81 |
| 52 to 57 | fixed | |
| 58 | fixed | Small wording slip, see 76 |
| 59 | fixed | Wording slip, see 77 |
| 60 to 69 | fixed | |
| 70 | fixed | Side effect noted in 79 |
| 71 to 74 | fixed | |

## New problems in version 3

| ID | Section | Problem | Severity | Proposed fix |
| --- | --- | --- | --- | --- |
| 75 | A1 | Lines 21 and 22 contradict each other. Line 21 now carries "full segment and address history and the officers' full branch history". Line 22 still says "history changes" are held only from 2023-11-01. Household membership and consent rows that started before the migration are not mentioned. They must exist, though: a campaign contact in November 2023 needs a consent row valid that day, and M53 needs memberships valid on 2023-11-30. | should fix | Remove "history changes" from line 22's list of events. Add: "Household and consent rows valid on 2023-11-01 were carried over with their original valid_from; earlier closed rows were not." |
| 76 | C3 | "Ten more" lists 9 metrics (the count shown is 9, and the total is right at 140). | minor | Change to "Nine more". |
| 77 | C5, C1 W9 | C5 still opens "Built by W9 from the version-1 notes and the manual", and W9's inputs do not include C4's version-2 notes and model, which the stale-duplicate level needs. | minor | "from the version-1 and version-2 notes and model descriptions (C4) and the manual"; add C4's v2 files to W9's inputs. |
| 78 | B2 | Loan snapshots are still "about 600,000", but there are now about 14,000 carried-over loans (mostly mortgages open for the whole 35 months) plus about 19,000 new ones. A rough estimate is 700,000 to 750,000, and interest accruals would be about the same. | minor | Update the targets, or note that they are not checked. |
| 79 | M45, A2 | Interest credits are now posted credits, so M45 (deposit inflows) and M47 include deposit interest. Many analysts would read "inflows" as customer money only. | minor | Say in M45 "including interest credits", or exclude description 'Interest'. The first is simpler. |
| 80 | A1, M10 | Modifications before 2023-11-01 are not held (they are events), so M10 counts a carried-over loan modified in 2021 as unmodified. The not-held list covers this only through "anything before 1 November 2023". | minor | Name it in the not-held list, or carry over earlier modifications of carried-over loans. |
| 81 | C2 | The tag check needs one defined "broken" version per rule (for R2, which wrong date?), and keeping 25 questions per level after the filter may need extra drafts. | minor | Have the script's broken variant for each rule written into the Phase 2 protocol before tagging. |
| 82 | C6 | "Time between a customer's first and second product" is biased for carried-over customers, whose products closed before the migration are not held. | minor | Restrict it to customers created on or after 2023-11-01. |
| 83 | C8 | The spec now says 23 rules; my copy of the plan's H5 row says 20. | minor | Confirm that the live plan says 23. |

## Totals after version 3

| Severity | Open | Items |
| --- | --- | --- |
| Blocking | 0 | |
| Should fix | 2 | 49 (vintage part), 75 |
| Minor | 8 | 76 to 83 |

## Verdict on version 3

No blocking problems remain. The two should-fix items are each a sentence: say that R4 is about the counted-by date, not loan or customer attributes (49), and make A1 agree with itself about history before the migration (75). With those two fixed, World 2 is ready to build. The minor items can go in the change log or be fixed in passing.
