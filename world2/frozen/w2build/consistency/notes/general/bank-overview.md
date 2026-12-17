---
id: bank-overview
title: Harbourline Bank at a glance
type: concept
related: [data-period, money-and-fx, M48, data-not-held]
---

# Harbourline Bank at a glance

Harbourline Bank is a made-up Canadian bank with lending and deposits. It has 14 branches in 9 provinces and territories, about 60 loan officers and about 20,000 customers. Some customers are cross-border clients who hold USD products. The bank reports everything in Canadian dollars (see `money-and-fx`).

The manual is the bank's single source of business definitions. Rules have IDs R1 to R25 and metrics have IDs M01 to M60. Cite them by ID.

## Funding and why loans dwarf deposits

Harbourline is lending-focused. Customer deposits fund only about a tenth of its loans. Mortgages are funded mainly through government-backed mortgage securitization (NHA mortgage-backed securities and Canada Mortgage Bonds), auto loans through auto-loan securitization, and the rest of lending through wholesale credit facilities.

The loans stay on the bank's books and in this data. The securitization and wholesale funding do not. So loans are many times larger than deposits, and the gap widens over time because lending grows faster than deposits. This is the context for the loan-to-deposit ratio (M48).

## Products

Product families (from `products`):

- mortgage lending: MTG (Residential Mortgage)
- consumer lending: AUTO (Auto Loan), PERS (Personal Loan)
- business lending: SBL (Small Business Loan)
- deposits: CHQ (Chequing Account), SAV (Savings Account), GIC (Guaranteed Investment Certificate)

## Where to go next

- Data period and the 1 November 2023 migration: `data-period`
- What the data does not contain: `data-not-held`
- Table groups: `tables-reference`, `tables-customer`, `tables-lending`, `tables-deposit`, `tables-fees-and-service`
