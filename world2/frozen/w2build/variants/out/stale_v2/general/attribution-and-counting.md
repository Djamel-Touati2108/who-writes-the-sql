---
id: attribution-and-counting
title: Branch attribution and classifying records by customer (R10, R11)
type: rule
related: [region, history-intervals, counting-date, small-groups, metric-populations, tables-lending, tables-deposit, M17, M48]
---

# Branch attribution and classifying records by customer (R10, R11)

## R10: what "branch" means

- R10. A loan's branch is the branch its officer belonged to on the loan's orig_date. booking_branch_id is a regulatory field and is not "branch".
- A loan's branch is its booking branch, `loans.booking_branch_id`. `officer_branch_history` is not used for branch.
- An account's branch is `deposit_accounts.branch_id`.
- A call's branch is the branch that handled it, `support_calls.handled_by_branch_id`.

## R11: which customer classifies a record

- Amounts, and counts of loans, accounts, installments or events, are classified by the primary customer of the loan or account: their region, segment and age band on the metric's date. The primary customer is the `loan_borrowers` row with role primary (exactly one per loan) or the `account_holders` row with role primary (exactly one per account).
- Counts of customers count distinct customers in any role (primary, co, joint), except M17, which counts primary borrowers only, and each customer is classified by their own region, segment and age band.
- When a customer count is broken down by a loan or account attribute (product, currency, branch, officer), a customer counts once under each value they hold, so those rows do not add up to the total.
- Applications, calls, complaints, contacts and new customers are classified by their own customer (the `customer_id` on the row).

## Metric-specific classification stated in the manual

- M17 (new borrowers): counts primary borrowers only, and only loans held as primary borrower set the first `orig_date`; broken down by a loan attribute, a customer is classified by those loans originated on that first `orig_date`.
- M48 (loan-to-deposit ratio): loans and deposits are each classified by their own primary customer.

## Pitfalls

- Joining all borrowers or holders when summing an amount or counting loans or accounts. Use the primary customer to classify them.
- Counting only primary customers in a customer count. Customer counts include all roles, except M17, which counts primary borrowers only.
- Showing a total row under a customer count split by product, currency, branch or officer as if the rows summed to it. They do not.
- Using the officer's branch on `orig_date` for a loan's branch. It is `booking_branch_id`.
