# Answer conventions

These conventions apply to every answer, on top of the business manual.

- If the question can be answered from the data under the manual's rules, write one read-only SQL statement that computes the full answer.
- If the manual's rules forbid it, refuse and give the rule ID. If it needs data the bank does not hold, or a period with no data (R4), refuse and give the reason.
- For a breakdown (more than one row), add a column `customers_behind` to every row: the distinct customers, in any role, on the records of the metric's population that enter that row (R15, R25); for a ratio, its denominator's population; for a count of customers, the customers counted. For M53, the household members, valid on the date, who are on an active loan. Do not drop rows yourself; a scorer applies R15.
- A row whose ratio is null because nothing is yet judged (R14, M26) is kept, with its null value.
- For an incomplete period (R4), also state the covered dates.
- If a question asks for something the catalog does not define but the data can answer (for example it gives its own definition), answer it from the data with that definition.
- Some questions have a `first_part_question`: answer it separately as well (its own SQL), then answer the full question.
- Tolerance used for scoring later: money within 0.01% relative or $1; counts exact; percentages within 0.01 points.
