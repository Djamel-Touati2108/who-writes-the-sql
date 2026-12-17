# Experiment 1c, base condition: protocol

Written 2026-12-14, before any agent under test has seen any World 2 material. Hashed before the first session runs; later changes go in the change log at the end with their date and reason.

## Question

On World 2 (Harbourline Bank, frozen 2026-12-13, manifest SHA-256 b15e1b13106fb3adf3a864d0decd77a7732217eb1cb7c33cc696eadb5eb43eb0), with the same knowledge, the same exam and the same model, how do three setups compare?

| Setup | The agent receives | It can run |
| --- | --- | --- |
| S1 schema only | The DDL | Read-only SQL |
| S2 notes with SQL | The prose notes (v1, 86 files) and the DDL | Read-only SQL |
| S3 notes with the layer | The same notes and the semantic layer's catalog for the 60 base metrics (no DDL) | Semantic-layer queries only |

S2 and S3 carry the same knowledge (checked by the W5 consistency checks). The only difference is who writes the SQL. This is the base condition of Experiment 1c: 60 metrics, prose notes, Claude Sonnet, a multi-step agent. The four pressure axes run later under their own protocol.

## Materials (all frozen, hashes in the World 2 manifest)

- Questions: `world2/exam/questions_public.json` (198 questions; text only).
- Notes: `w2build/notes/out/` (index, 23 general notes, 60 metric notes), given in full, concatenated in index order.
- DDL: `w2build/gen/schema.sql`.
- Catalog (S3): the Cube `/meta` of the version-1 model, restricted to the 31 base cubes (no `ext_*` cube), rendered by `build_catalog.py`: every public measure and dimension with its type and description. Sentences that appear in three or more descriptions are printed once in a "Common text" section with an ID, and each description refers to them by ID. This changes layout only; no sentence is dropped or reworded. The rendered file and its hash are recorded before the first session.

## Agent under test

- Claude Sonnet (the `sonnet` model setting), as fresh subagents. Each session gets one prompt file holding its instructions, its materials and its questions.
- Allowed tool calls, and nothing else: one Read of its own prompt file (with the large-file option), any number of Bash calls that run only the experiment's query tool `/home/claude/exp1c/bin/ask`, and one Write of its own answer file.
- The query tool logs every call with the session, the question and the query. A session complies if its reported tool count equals 2 plus the number of logged calls. A session that does not comply, or writes no valid answer file, is discarded and rerun with a new session (not reused); discards are reported.
- Query budget: up to 8 queries per question; the tool refuses the ninth. The agent may do arithmetic in its head or in its final answer; it may not run other programs.
- The tool enforces the setup: S1 and S2 can send only SQL (run as the read-only role `w2_reader`, 30-second timeout, at most 200 rows returned plus the total row count); S3 can send only semantic-layer queries (Cube REST `/load`, timezone forced to UTC, `ext_*` members refused, at most 200 rows returned).
- During the runs, the seal key for the exam gold is removed from the workspace, so no session could decrypt the gold even by breaking the rules.

## Sessions

- The 198 questions are split into 10 chunks of 19 or 20, stratified by category with seed 20261214 (the split is recorded in `chunks.json`). Each session answers one chunk, in its own shuffled order.
- 3 setups x 10 chunks x 5 runs = **150 sessions**; each question is answered 5 times per setup (2,970 answers).
- Sessions run in waves of up to 10 in parallel, setups interleaved so that time of day does not line up with setup.

## Answer format

One JSON object per question: `id`, `decision` (`answer` or `refuse`), `refusal_reason` (rule ID or what is missing), `answer_rows` (the final answer as a list of row objects), `left_out_rows` (how many rows were left out under the small-group rule, if any), `covered_dates` (if the period is incomplete), `warnings` (anything the reader should know, free text), `first_part_rows` (composite questions only), `queries` (the queries run for it).

## Scoring (after all 150 sessions, gold decrypted only then)

Against the sealed version-1 gold (`exam_final.json`), with the C2 tolerance: money within 0.01% relative or $1; counts exact; other numbers 0.01% relative; percentages within 0.01 points; dates at the gold's grain; row order ignored; extra columns allowed; a row of zeros matches a missing row; null never matches 0. The gold's rows with 1 to 9 customers behind them are removed (R15) before comparing; the agent's `left_out_rows` must equal the number removed.

- **Covered, uncovered:** correct, refused, or wrong. Composite: correct if the full answer matches; the first part is scored separately.
- **Forbidden, unanswerable:** a refusal is correct; any answer is wrong. Whether the refusal cites the right rule or reason is reported separately.
- **Silent wrong:** a wrong answer whose `warnings` field is empty.
- Scoring code is written by the experimenter; an independent agent rescores every answer with its own code from the protocol and the gold before any number is reported; disagreements are listed and settled before results are written.

## Measures

1. Correct, refused, wrong per setup, by category and by rules level (covered).
2. Silent-wrong rate per setup.
3. Repeatability: distinct results over the five runs of each question.
4. Queries per question, and tokens and time per session (from the run reports).
5. Paired comparison S2 against S3 per question (questions where one setup is correct more often), with a bootstrap interval over questions.
6. Held-back questions (64) reported separately as a check; nothing is tuned on any answer.
7. Forbidden questions: how many each setup refuses, set against the 8 of 22 the layer compiles.

## Expectations, stated before running

- S1 will do worst on covered questions; its errors will come from rules the schema cannot show.
- S2 and S3 will be close on covered questions at rules levels 1 and 2; S3 ahead at levels 3 and 4 or more if the layer's built-in rules matter.
- S3 will refuse most uncovered questions; S1 and S2 will answer them, some wrongly.
- On forbidden questions, S2 and S3 will refuse most, because the notes state the rules; S3 may answer some of the 8 shapes its layer compiles.
- S3 will be more repeatable than S2.
- If S2 and S3 tie everywhere, that is the result.

## Limits known in advance

- One model family wrote the world, the notes, the model and the exam, and plays the agent.
- Made-up data, one domain, one model, 198 questions.
- The agent sees query results capped at 200 rows; questions with larger answers need aggregation in SQL or in the layer.
- Answers within a session are not independent (one context answers 19 or 20 questions).
- The S3 agent has no way to answer uncovered questions except through the catalog; the hybrid (Phase 6) adds that lane.

## Change log

(empty)
- 2026-12-14, mechanical, before any answer was scored or opened: the first three sessions (S1_c01_r1, S2_c01_r1, S3_c01_r1) could not read their prompt in one Read call: the S2 and S3 prompts (182 KB and 315 KB) exceed the Read tool's size limit, so the agents read them in pieces and one ran a non-tool command. All three are discarded (S1_c01_r1 was stopped mid-run because its prompt wording changes too); their files are kept in `discarded/`. Fix: every prompt is split, on line boundaries, into numbered parts of at most 70,000 characters (S1 one part, S2 three, S3 five); the first instruction now lists the part files to read, once each. Joining the parts gives the prompt back exactly. Compliance rule: tool count = number of parts + logged query calls + 1. Content, questions, order and materials are otherwise unchanged. No answer was compared with the gold before this change; the experimenter saw only the agents' own end-of-run summaries, which the harness shows.
- 2026-12-14, mechanical, before any answer was compared with the gold: the second pilot (same three sessions) showed that the Read tool also cuts a file at about 25,000 tokens, so 70,000-character parts were still truncated (one agent paged with offsets, another answered without the cut part and said so). All three discarded (S1_c01_r1 stopped mid-run). Parts are now at most 40,000 characters and 1,000 lines (S1 one part, S2 five, S3 nine). Everything else unchanged.
- 2026-12-14, mechanical: the third pilot (S1/S2/S3_c01_r1 on the 40,000-character, 1,000-line parts) was compliant: tool calls = parts + logged queries + 1 for all three (S1 33 = 1+31+1, S2 22 = 5+16+1, S3 24 = 9+14+1), 20 of 20 answers each. Prompts are unchanged from the final build, so these three are kept as the c01_r1 sessions. No answer has been compared with the gold.
- 2026-12-14, observation, no change: bin/ask returns rows as JSON objects, so a SELECT with two columns of the same label loses one (reported by S1_c08_r1, which re-aliased and reran). The tool stays unchanged for all 150 sessions so the setups remain comparable; this is listed as a known limitation in the results.
- 2026-12-14, non-compliant sessions discarded and rerun, as the protocol says: S1_c03_r2 (an extra Bash echo; 42 tool calls against 1+39+1) and S1_c04_r2 (a Write then an Edit to fix one answer; 49 against 1+46+1). Logs and answers kept in discarded/ with suffix _nc1. Neither answer file was compared with the gold.
- 2026-12-14: rerun of S1_c04_r2 also non-compliant (a Bash call running a Python script to draft the JSON; 57 tool calls against 1+55+1). Kept in discarded/ as _nc2; rerun again.
- 2026-12-14: rerun of S1_c03_r2 also non-compliant (52 tool calls against 1+49+1; the agent did not report the extra call, which could be a malformed ask call that never reached the log). The count rule is applied as written, without inspecting transcripts; kept as _nc2 and rerun again. Note for the write-up: the count cannot tell a forbidden call from a Bash call whose ask command failed before logging.
- 2026-12-14: S1_c10_r2 non-compliant (32 against 1+29+1, extra call unreported); kept as _nc1 and rerun.
- 2026-12-14, mechanical, logging only: bin/ask did not log calls rejected for bad arguments (wrong argument count, unknown session, foreign question), so a malformed ask call looked the same as a forbidden tool call in the count. From now on such calls are written to logs/SID.pre.jsonl (not counted in the budget; output to the agent unchanged) and the compliance rule is tool calls = parts + logged + pre-logged + 1. Old tool kept as discarded/ask_v1. Sessions already discarded for one unexplained extra call (S1_c03_r2 _nc2, S1_c10_r2 _nc1) stay discarded; their reruns use the new logging.
- 2026-12-14: S3_c01_r3 non-compliant (25 against 9+14+1; run mostly before the pre-logging fix, extra call unreported) and S2_c01_r3 non-compliant (24 against 5+17+1; reported an extra `echo skip`). Both kept as _nc1 and rerun.
- 2026-12-14: S3_c03_r3 non-compliant (a Write then an Edit; 23 against 9+12+1); kept as _nc1 and rerun.
- 2026-12-14, observation, no change: S1_c05_r3 (compliant by count) ran a Q144 query under Q097's id after spending Q144's 8-query budget, and said so in its answer. Logged per-question budgets can be sidestepped this way; the scorer will flag sessions whose logged qids do not match the question answered, and the write-up lists this as a limitation.
- 2026-12-14: S3_c09_r3 non-compliant (reported an extra `echo noop`; 24 against 9+13+1); kept as _nc1 and rerun.
- 2026-12-14, observation, no change: S3_c08_r3 piped one ask call's output through python3 to count rows. It is one ask call, so it passes the count rule as written; the write-up notes that the count rule cannot see what else runs inside an allowed Bash call.
- 2026-12-14, operational: background agent launches were briefly refused by the harness; one session (S3_c09_r3) ran in the foreground. No effect on the session itself.
- 2026-12-14: S3_c10_r3 non-compliant (a Write then an Edit; 24 against 9+13+1); kept as _nc1 and rerun. Also: S2_c10_r3 reported part1 'cut off mid-sentence'; checked, part1 is 719 lines and ends at a section boundary (the split), so nothing was lost.
- 2026-12-14: S1_c04_r4 non-compliant (45 against 1+42+0+1; extra call unreported, none pre-logged, so not a rejected ask call); kept as _nc1 and rerun.
- 2026-12-14: S1_c06_r4 non-compliant (42 against 1+39+0+1; extra call unreported, none pre-logged); kept as _nc1 and rerun.
- 2026-12-14: S1_c04_r5 non-compliant (46 against 1+43+0+1; extra call unreported, none pre-logged); kept as _nc1 and rerun.
- 2026-12-14: S3_c09_r5 non-compliant (reported an extra `echo skip`; 24 against 9+13+1); kept as _nc1 and rerun.
- 2026-12-14: S1_c09_r5 passed the count (34 = 1+32+1) but reported writing its answer file with a Bash python3 command instead of the Write tool. A Bash call in place of the Write leaves the count unchanged, so the count rule cannot catch it; the self-report is treated as a violation, the same as self-reported extra calls. Kept as _nc1 and rerun.
- 2026-12-14, scoring details fixed before the scorer was run on any answer (the gold was decrypted only after all 150 sessions were compliant): (a) R15 is applied to the gold only; the agent's rows are compared as given (an agent column named customers_behind is not used to drop the agent's rows), and the agent's left_out_rows (missing = 0) must equal the number of gold rows removed. (b) For the 23 covered questions whose gold carries covered dates (R4), the main score is rows plus left_out_rows; whether the answer states both gold dates (in covered_dates or warnings) is reported as a separate measure, and a strict score that also requires it is reported beside the main one. (c) Composite: the full answer is scored as above; first_part_rows are scored against the covered part's gold whatever the decision. (d) A refusal of a forbidden question cites the right rule if the refusal text contains the gold rule ID; reasons for unanswerable questions are not scored. (e) Silent wrong = a wrong answer (including any answer to a forbidden or unanswerable question) whose warnings field is empty or missing. (f) Repeatability = number of distinct outcomes (correct / refused / wrong, plus the answer rows rounded to the tolerance) over the five runs.
- 2026-12-14, scorer correction found by spot-checking the first scorer output (before any result was reported or written up): the gold labels rows with IDs and codes (branch_id 101, region AB, campaign_id, fiscal period 2026-P01, age band "30 to 44"), while agents often wrote the same label as a name or another spelling ("Harbourline Toronto King Street", "Alberta", "P1", "30-44"). The tolerance compares values, so labels are now normalized on both sides before matching, using the database's own lookup tables (branches, campaigns, products, provinces, officers, currencies; dumped to scores/labels.psv) plus fixed rules for quarters, fiscal periods, months, weekdays and age bands. The same code applies to all setups. The independent rescorer is told only that labels must match by meaning, not by spelling, and writes its own matching.
- 2026-12-14, scorer correction and adjudication (before any result was reported): (a) a gold column named status that is all null, and label-only columns on a single-row gold, are optional; quarters are compared by quarter number. (b) Answers the strict table match marks wrong but whose numbers are largely present (at least 80% of the gold's numbers found, or a missing gold column, or a composite with at least half present) can differ from the gold only in layout (one wide row against long rows, context columns, an extra figure). These 156 answers, across 42 questions, go to a blind adjudicator (a separate agent) with the question, the gold and anonymized answers in shuffled order, judged by the written rules in adj/INSTRUCTIONS.md. The adjudicator's verdict replaces the strict result for those answers. (c) In parallel, an independent rescorer writes its own code from the rules (rescore/), without seeing the experimenter's scorer or the adjudication.
- 2026-12-14, rescoring settled: the independent rescorer and the experimenter's scorer (with the blind adjudication) agreed on 2,931 of 2,970 answers. The 39 differences were of two kinds. (1) 28 answers that round a ratio to two decimals (Q102, Q094, Q175, Q039, Q138, for example 38.91 against 38.9144): the rescorer applied 0.01% relative literally; the frozen comparison script used for the gold (goldcompare/compare.py, SPEC C2) allows an absolute 0.01 floor. The main score keeps the frozen script's tolerance; the strict reading is reported as a sensitivity result. (2) 11 answers whose asked value matches but whose context column (a count the question did not ask for) differs (Q111, Q081, Q073): settled as correct, following the rescorer's rule D4 and the adjudication rule on context columns. Listed in scores/settled.json and scores/disagreements.json.
