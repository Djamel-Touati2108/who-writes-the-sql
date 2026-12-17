# Blind adjudication: is each answer right?

You are judging answers to questions about a bank's data. You do not know who or what produced each answer, and you must not try to find out. Do not open any file outside `/home/claude/exp1c/adj/`.

Input: `/home/claude/exp1c/adj/packet.json`, a list of 42 questions. Each question has the question text, the gold answer (rows, plus how many gold rows were left out because fewer than 10 customers stood behind them, plus the covered dates where the period is only partly in the data), and between 1 and 5 answers with IDs like A017. The file is large; read it with Python, not in one Read call.

For every answer, decide `correct` or `wrong`:

**Correct** means the answer gives every number the question asks for, and each one matches the gold within tolerance:
- money within 0.01% relative or $1; counts exactly; other numbers within 0.01% relative; percentages within 0.01 points;
- row labels match by meaning, not spelling (a branch ID and the branch name, "AB" and "Alberta", "2026-P01" and "period 1", "30 to 44" and "30-44" are the same);
- layout does not matter: one wide row against several long rows, extra columns, extra context rows or extra figures are all fine, as long as no number given for the asked quantity contradicts the gold;
- a gold column that is only context (for example a denominator count or a count of officers) need not be present if the question did not ask for it;
- the number of rows left out must equal the gold's number (an answer that does not mention left-out rows counts as 0 left out);
- when rows were left out, a total row is not allowed;
- if the gold shows a row whose value is null with the note "not yet judged", the answer must either show that row or say plainly that that period is not yet judged.

**Wrong** means any asked number is missing or outside tolerance, a row is missing or extra (beyond allowed context), the left-out count differs, or a forbidden total row appears.

Do not judge covered dates; they are scored separately.

Write `/home/claude/exp1c/adj/verdicts.json`: a JSON object mapping each answer ID to `{"verdict": "correct" or "wrong", "reason": "<one short sentence>"}`. Cover all 156 answers. Use Python to compare numbers; do not eyeball long tables. Then reply with the counts of correct and wrong and any answers you found hard to call.
