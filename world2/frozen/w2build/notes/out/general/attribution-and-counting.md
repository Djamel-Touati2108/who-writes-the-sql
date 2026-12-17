---
id: attribution-and-counting
title: Branch attribution and classifying records by customer (R10, R11)
type: rule
related: [region, history-intervals, counting-date, small-groups, metric-populations, tables-lending, tables-deposit, M17, M48]
---

# Branch attribution and classifying records by customer (R10, R11)

## R10: what "branch" means

- A loan's branch is the branch its officer belonged to on the loan's `orig_date`, taken from `officer_branch_history` (the row valid on that date, R22). `loans.booking_branch_id` is a regulatory field (the legal booking branch) and is not "branch".
- An account's branch is `deposit_accounts.branch_id`.
- A call's branch is the branch that handled it, `support_calls.handled_by_branch_id`.

## R11: which customer classifies a record

- Amounts, and counts of loans, accounts, installments or events, are classified by the primary customer of the loan or account: their region, and their segment and age band on the metric's date. The primary customer is the `loan_borrowers` row with role primary (exactly one per loan) or the `account_holders` row with role primary (exactly one per account).
- Counts of customers count distinct customers in any role (primary, co, joint), and each customer is classified by their own region, segment and age band.
- When a customer count is broken down by a loan or account attribute (product, currency, branch, officer), a customer counts once under each value they hold, so those rows do not add up to the total.
- Applications, calls, complaints, contacts and new customers are classified by their own customer (the `customer_id` on the row).

## Metric-specific classification stated in the manual

- M17 (new borrowers): broken down by a loan attribute, a customer is classified by the loans originated on their first `orig_date`.
- M48 (loan-to-deposit ratio): loans and deposits are each classified by their own primary customer.

## Pitfalls

- Joining all borrowers or holders when summing an amount or counting loans or accounts. Use the primary customer to classify them.
- Counting only primary customers in a customer count. Customer counts include all roles.
- Showing a total row under a customer count split by product, currency, branch or officer as if the rows summed to it. They do not.
- Using `booking_branch_id` for a loan's branch.
