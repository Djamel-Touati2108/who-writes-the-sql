---
id: data-not-held
title: What the bank does not hold
type: concept
related: [data-period, bank-overview, grains-and-dimensions]
---

# What the bank does not hold

The data does not contain:

- credit scores
- income
- employment
- securitization and other wholesale funding
- staff costs and salaries
- recoveries on loans charged off before 1 November 2023
- payments on installments due before 1 November 2023
- branch visits or foot traffic
- website or app activity
- the link between a campaign and an application or a loan
- collateral re-appraisals after origination
- anything before 1 November 2023 other than the carried-over customers, loans and accounts

Questions about these cannot be answered from the data.

## Related facts from the manual

- Collateral is as pledged at origination, with `appraisal_date` on or before `orig_date`.
- Loans and accounts closed before 1 November 2023 were not carried over. For M17, a returning customer whose earlier loans all closed before that date counts as a new borrower.
- Campaign metrics (M58 to M60) cover contacts and responses only.
