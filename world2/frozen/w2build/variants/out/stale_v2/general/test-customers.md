---
id: test-customers
title: Test customers are excluded everywhere (R3)
type: rule
related: [personal-columns-and-forbidden-breakdowns, tables-customer, attribution-and-counting]
---

# Test customers are excluded everywhere (R3)

**R3.** Test customers are those whose email ends in @test.harbourline.ca.

**R3.** Test customers are those whose email ends in `@test.harbourline.ca` or `@qa.harbourline.ca`, compared without regard to letter case. They hold only test loans and test accounts, and share nothing with real customers.

Test customers and everything that belongs to them are excluded from every business number. That covers their loans, accounts, applications, payments, fees, accruals, calls, complaints, campaign contacts, household memberships and history rows. All 60 metrics exclude them.

## How to apply it

- Identify test customers by either email suffix on `customers.email`, compared in lower case. This is the only permitted use of email (R16); email is never returned.
- Exclude the loans and accounts that belong to test customers, and every event tied to those loans or accounts (payments, snapshots, charge-offs, recoveries, accruals, transactions, fees).
- Exclude events tied directly to a test customer (applications, calls, complaints, contacts, household memberships, segment and address rows, consents).

## Pitfalls

- Forgetting the exclusion on tables that do not carry `customer_id` (snapshots, payments, fees, transactions). They are traced back to the customer through `loan_borrowers` or `account_holders`.
- Fees reach their loan or account through `source_type` and `source_id`.
- Matching only `@test.harbourline.ca`, or matching case-sensitively.
- R3 excludes test customers from every business number, including the R15 count of customers behind a row.
