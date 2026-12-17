---
id: consent
title: Marketing consent and campaign metrics (R19)
type: rule
related: [history-intervals, tables-customer, tables-fees-and-service, M58, M59, M60]
---

# Marketing consent and campaign metrics (R19)

**R19.** Consent is checked only for contacts in email and phone campaigns. Campaign metrics count those contacts only when the customer had valid consent on the contact date; email and phone contacts without valid consent are consent breaches and count only in M60. Mail and in_branch contacts need no consent: they always count in M58 and M59 and are never breaches.

**R19.** Campaign metrics count only contacts made while the customer had valid consent on the contact date. Contacts without valid consent are consent breaches and count only in M60.

## Valid consent

`marketing_consents` (customer_id, consent_given, valid_from, valid_to) is a history table (R22). Consent can be withdrawn and given again. A withdrawal is a row with `consent_given` false. A customer has valid consent on a date only if a row with `consent_given` true is valid on that date (valid from `valid_from` up to but not including `valid_to`, null meaning still valid).

Consent can have gaps: a customer can have no consent row.

Consent rows valid before 1 November 2023 were carried over for carried-over customers with their original dates.

## Effect on metrics

- Which contacts need consent depends on the campaign's channel (`campaigns.channel`): email and phone need it; mail and in_branch do not.
- M58 (campaign contacts) and M59 (campaign response rate) use mail and in_branch contacts, and email and phone contacts with valid consent on `contact_date`.
- M60 (consent breaches) counts the email and phone contacts without valid consent on `contact_date`.

## Pitfalls

- Treating the absence of a withdrawal row as consent. Only a true row valid on the date is valid consent.
- Checking consent on a date other than the contact date.
- Including email or phone contacts without valid consent in M58 or M59.
- Counting a mail or in_branch contact as a breach, or leaving it out of M58 for lack of consent.
