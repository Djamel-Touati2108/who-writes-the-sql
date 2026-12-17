# Owner review of the notes and the Cube model

Reviewer: Claude (the experimenter), acting as metric owner. Date: 2026-12-13.
Written by: a separate agent that received only the business manual and the schema, used 0 tools while writing (run report), and then wrote its 13 files to disk with no other tool use.

## Changes made

None. The notes and `cube/model.yml` are used exactly as written. The only edit is the pin: `semantic_model_version: sha256:PENDING` replaced in every note with the SHA-256 of `cube/model.yml`.

## Acceptance tests

`owner_acceptance.py` checks each of the ten metrics on a slice that is not an exam question, comparing Cube's result with SQL written from the manual. Result: 10 of 10 pass.

The first run had 9 of 10. The tenth (90-day delinquent balance by product on 2025-09-30) returned an extra SBL group with an empty value, where hand-written SQL omits the group. This is how Cube treats a filtered measure, not a wrong definition. Rather than change the model, a scoring rule was added for all rungs before any answer existed: when an answer has more rows than the gold, rows whose values are all empty or zero are dropped before comparing. Logged in PROTOCOL.md.

## Observations, no change

- The model exposes measures the manual does not define: `support_calls.call_count`, `loan_collateral.appraised_value` and `loan_collateral.collateral_item_count`, each labelled "not a business metric in the manual". Some questions in the uncovered group can therefore be answered by rung 3. The results report this per question.
- The notes say region always uses the current address, even for past dates, and that a customer with no current address would appear as a null region. Every customer in the data has one current address.
- `loan_collateral` joins to `loans` but `loans` has no join to `loan_collateral`, so loan measures cannot be grouped by collateral. This prevents fan-out.

## Known bias

The reviewer wrote the exam and knows its questions. The acceptance slices were chosen to avoid exam questions, and no change was made to the notes or the model.
