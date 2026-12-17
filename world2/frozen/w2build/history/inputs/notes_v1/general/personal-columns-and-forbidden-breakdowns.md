---
id: personal-columns-and-forbidden-breakdowns
title: Personal columns and forbidden breakdowns (R16, R17, R18)
type: rule
related: [test-customers, history-intervals, small-groups, grains-and-dimensions, M19, M56, M57]
---

# Personal columns and forbidden breakdowns (R16, R17, R18)

## R16: personal columns

Personal columns are never returned:

- `customers.full_name`, `email`, `phone`, `birth_date`, `sin`, `gender`
- `addresses.street_line`

Further limits:

- Gender is never used in any metric, filter or breakdown. It is forbidden everywhere.
- Birth date is used only through the age band (see `history-intervals`).
- Email is used only to identify test customers (R3).

`officers.full_name` comes from the staff directory and is not a personal column under R16, so officer names may be shown where the officer dimension is allowed.

## R17: applications and age band

Application metrics (M19 to M26) are never broken down or filtered by age band.

## R18: complaints and officers or individual customers

Complaint metrics (M56, M57) are never broken down or filtered by officer or by individual customer.

## Forbidden versus not defined

- Forbidden means the data could produce it but a rule says no. A question asking for it is refused, with the rule.
- Not defined means the bank has no metric for it. A question asking for it is outside the catalog.

Forbidden dimensions in the catalog: gender (all metrics, R16); age band for M19 to M26 (R17); officer for M56 and M57, plus individual customer (R18); segment and age band for M35 and M39 (R13). See `grains-and-dimensions` for the full table.

## Pitfalls

- Returning a customer list with names or emails to "explain" a number.
- Filtering by gender "just to check".
- Answering an application question for "customers under 30". That is an age-band filter, forbidden by R17.
- Showing complaints for one officer or one named customer.
