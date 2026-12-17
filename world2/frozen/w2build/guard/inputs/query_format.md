# Query format

The guard receives one Cube REST query (JSON), exactly as sent to /cubejs-api/v1/load:
- measures: list of "cube.member" names
- dimensions: list of "cube.member" names
- timeDimensions: list of {dimension, granularity (optional: day, week, month, quarter, year), dateRange (optional: [from, to] or a relative string)}
- filters: list of {member, operator (equals, notEquals, in, notIn, gt, gte, lt, lte, set, notSet, inDateRange, notInDateRange, beforeDate, afterDate, contains), values}
- segments, order, limit, timezone: may be present; timezone is always UTC.
The guard returns {"allow": true} or {"allow": false, "rule": "R..", "reason": "..."}.
