---
id: fiscal-calendar
title: Calendar and fiscal periods (R7, R6)
type: rule
related: [data-period, snapshots, ratios-and-annualization, grains-and-dimensions, tables-reference]
---

# Calendar and fiscal periods (R7, R6)

## R7: the fiscal calendar

- The fiscal year starts on the Sunday nearest 1 November and is named for the calendar year it ends in.
- Fiscal quarters have periods of 4, 4 and 5 weeks.
- Fiscal dates come only from `fiscal_calendar`.
- "Quarter" or "year" without the word "fiscal" means the calendar quarter or year.
- Fiscal week is not a reporting grain.

`fiscal_calendar` has one row per day from 2023-10-29 to 2026-10-31, with `calendar_date` (the key), `fiscal_year`, `fiscal_quarter`, `fiscal_period` and `fiscal_week`.

Facts from the manual:

- FY2024 starts 2023-10-29, FY2025 starts 2024-11-03, FY2026 starts 2025-11-02, FY2027 starts 2026-11-01.
- FY2024 has 53 weeks; FY2025 and FY2026 have 52. The 53rd week is added to period 12, so FY2024 Q4 has 14 weeks. All other quarters have 13 weeks.
- Fiscal periods are numbered 1 to 12 within the year. Quarter 1 holds periods 1 to 3, and so on.
- FY2024 period 1 starts three days before the data (R4). FY2026 period 12 runs past the end of the data. A period that crosses a data boundary is incomplete under R4 (see `data-period`).

## R6: what may not be reported by fiscal grain

Snapshot metrics, metrics with an averaged-balance denominator (R13), interest income (M36) and gross revenue (M38) are not reported by fiscal period, fiscal quarter or fiscal year, even where a fiscal period happens to end on a month-end.

In catalog terms, fiscal grains are forbidden for M01 to M11, M40 to M43, M48, M49, M51 to M53 (snapshots), M35 and M39 (averaged-balance denominator), M36 and M38. M55 is defined for calendar month only.

The manual's grain table lists every other metric, including M37 net fee income, as a flow metric that may be reported by day, calendar month, quarter and year, and by fiscal period, quarter and year. See `grains-and-dimensions`.

## Pitfalls

- Treating "Q3" as fiscal. Without "fiscal" it is the calendar quarter.
- Taking fiscal periods from anywhere other than `fiscal_calendar`.
- Reporting by fiscal week. It is not a grain.
- Reporting an incomplete fiscal period without saying which dates are covered.
