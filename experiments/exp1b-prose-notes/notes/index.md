---
type: index
title: Northbank Lending data notes
description: Start here. What these notes cover and where to find each rule and metric.
---

# Northbank Lending data notes

These notes explain how Northbank Lending defines its business numbers and how those definitions map onto the tables in our Postgres database. Read them before you answer any business question from the data. They are written for analysts, whether human or AI.

Everything here comes from the business manual, which is the only source of business definitions. The database schema does not repeat any of it. When the manual is silent or unclear on a point you need, the notes say so plainly. In that case, tell whoever asked about the gap. Do not quietly pick an answer for them.

## How to use the notes

1. Read the conventions note first. Its rules apply to every number we report: money in dollars, test accounts excluded, fiscal versus calendar periods, region from the current address, snapshot rules and so on.
2. Then open the note for the metric you need. Each metric note gives the meaning, the exact definition, the date it is filtered on, its unit, which conventions matter most for it, and the usual traps.
3. If a question involves something we do not hold (credit scores, income, loan applications, branch staffing or costs), it cannot be answered from our data. The conventions note covers this.

## The notes

Rules for every number:

- [conventions.md](conventions.md): money, test accounts, dates and fiscal periods, region, products, balance snapshots and what "active" means, joins that repeat rows, payments, other tables, and what we do not hold.

Metrics measured as of a snapshot date:

- [outstanding-balance.md](outstanding-balance.md): outstanding balance as of a date.
- [active-loans.md](active-loans.md): number of active loans as of a date.
- [active-customers.md](active-customers.md): number of distinct customers with at least one active loan as of a date.
- [delinquency-rate-90.md](delinquency-rate-90.md): 90-day delinquency rate as of a date (a share of loans, in percent).
- [delinquent-balance-90.md](delinquent-balance-90.md): 90-day delinquent balance as of a date.

Metrics measured over a period:

- [new-loans.md](new-loans.md): number of new loans originated in a period.
- [new-loan-volume.md](new-loan-volume.md): principal of the new loans originated in a period.
- [weighted-average-rate.md](weighted-average-rate.md): principal-weighted average interest rate of loans originated in a period.
- [collections.md](collections.md): payments actually collected in a period.
- [charge-offs.md](charge-offs.md): amounts charged off on loans closed as charged off in a period.

## The tables at a glance

- customers: one row per customer, including email (used to spot test accounts), segment, and the province at onboarding.
- addresses: address history per customer. The row with no valid_to date is the current address and gives the customer's region.
- loans: one row per loan, linked to a customer and an officer. Holds product code, principal, rate, term, origination date, status, closed date and charged-off amount.
- loan_balance_snapshots: one row per loan per month-end, with balance and days past due.
- payments: one row per scheduled installment of a loan.
- loan_collateral: zero or more collateral items per loan.
- officers: loan officers and the city of their branch.
- support_calls: customer calls to the support line, with a reason code.

The manual defines metrics only on loans, snapshots and payments, with customers and addresses used for test accounts and region. It defines no metric on officers, collateral or support calls.
