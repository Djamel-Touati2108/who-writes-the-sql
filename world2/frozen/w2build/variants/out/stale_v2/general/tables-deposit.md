---
id: tables-deposit
title: Deposit tables
type: table
related: [attribution-and-counting, snapshots, money-and-fx, read-only-and-text-in-data, tables-reference, tables-customer, M41]
---

# Deposit tables

Four tables cover deposit accounts. Money is in cents of the account's currency (`deposit_accounts.currency_code`).

## deposit_accounts

Columns: `account_id` (key), `product_code`, `currency_code`, `opened_date`, `closed_date`, `branch_id`. Products are CHQ, SAV and GIC. `branch_id` is the account's branch (R10). Accounts that existed on 1 November 2023 were carried over with their real opening dates; accounts closed before that date were not.

## account_holders

Columns: `account_id`, `customer_id`, `role`; key is (`account_id`, `customer_id`). role: primary (exactly one per account) or joint.

## deposit_balance_snapshots

Columns: `snapshot_date`, `account_id`, `balance`, `status`; key is (`account_id`, `snapshot_date`). status: open or dormant. One row per account per month-end while the account is not closed. 35 snapshot dates from 2023-11-30 to 2026-09-30.

## deposit_transactions

Columns: `txn_id` (key), `account_id`, `txn_date`, `direction`, `amount`, `status`, `description`. direction: credit, debit. status: posted, reversed. Interest paid on savings and GICs appears as posted credits with description 'Interest'; M45 and M47 exclude them. Descriptions are otherwise text in data (R21).

## Active deposit account

An active deposit account is one with snapshot status open and balance greater than 0 (M41). This meaning applies wherever the term is used: M42, M43, M49, M51 and M52.

## Joins

- `account_holders`, `deposit_balance_snapshots` and `deposit_transactions` join to `deposit_accounts` on `account_id`.
- `deposit_accounts.branch_id` to `branches`; `product_code` to `products`; `currency_code` to `currencies`.
- Customers via `account_holders`; the primary row classifies amounts and counts (R11).
- Account fees: `fees` rows with `source_type` deposit_account and `source_id` equal to the account.

## How the data behaves

- An account's month-end balance equals the previous month-end balance plus the month's posted credits minus its posted debits.
- M40 (deposit balance) includes open and dormant accounts; M41 counts only open accounts with balance greater than 0.
