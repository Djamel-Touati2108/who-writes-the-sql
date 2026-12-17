---
id: medians-and-time-zone
title: Medians and Toronto time (R23, R24)
type: rule
related: [counting-date, tables-fees-and-service, M25, M54, M55]
---

# Medians and Toronto time (R23, R24)

## R23: medians

Medians average the two middle values when the count is even.

The only median in the catalog is M25 (median business days to decision).

## R24: times

Times are Toronto local time. A call's date is the date part of `call_ts`.

`support_calls.call_ts` is a timestamp without time zone, and the manual says it is in Toronto local time. The call date used by M54 and M55 is its date part.

## Pitfalls

- Using a median function that returns one of the two middle values instead of their average.
- Shifting `call_ts` to another time zone before taking the date.
