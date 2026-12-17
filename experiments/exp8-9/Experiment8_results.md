# Experiment 8: drafts from the query log (H2)

Status: done, 2026-12-14. Protocol: `PROTOCOL_DRAFT.md` (approved 15:15, cost cut approved 15:18) and `PROTOCOL.md` (operational details and change log).

## What was run

- **Drafters** (3 runs). Each had the 3,000-query analyst log through a log tool, plus read-only SQL and the DDL. They had no manual, notes, catalog, exam or key. They wrote 21, 17 and 16 draft notes, plus a conflicts file.
- **Owners** (3 runs, one per draft set). Each had the manual, the DDL and the drafts, and decided accept, edit or reject for each draft.
- **From-scratch writers** (3 runs). Each had the manual and the DDL and wrote notes for all 60 metrics.
- **Exam.** The 1c notes setup (S2) answered the 100 covered and 22 composite questions. Its 60 hand-written metric notes were replaced by each set's approved notes; the bank's 23 rule notes and the DDL stayed as in 1c. That is 21 sessions, compared question by question with 1c S2 runs 1 to 3.
- **Copied mistakes.** Two blind judges looked at 102 notes: every draft and every approved note that maps to a manual metric. They compared each with the hand-written note and with the old mistakes planted in that metric's log queries. A third judge settled the 6 disagreements.
- **Compliance.** The pilot drafter used Edit on its own files and was rerun with a stricter prompt. Every other session (3 drafters, 3 owners, 3 writers, 21 exam sessions, 17 judges) was compliant first time.
- **Checks.** An independent agent recounted every number except the exam scoring and agrees on all of them. An independent rescorer scored the exam from the gold with its own code: 358 of 366 agree (see Independent rescoring).

## Results

### What got drafted

| | Set 1 | Set 2 | Set 3 |
|---|---|---|---|
| Drafts | 21 | 17 | 16 |
| Owner: accept / edit / reject | 2 / 18 / 1 | 4 / 12 / 1 | 0 / 15 / 1 |
| Manual metrics covered after review | 20 | 17 | 15 |

- Across the three sets, the drafts reached 25 of the 60 catalog metrics, even though the log uses all 60.
- Every set drafted "dormant accounts", which is not a manual metric, and every owner rejected it.

### Old mistakes copied

| | Matches the hand-written definition | Carries a planted old mistake | Differs another way |
|---|---|---|---|
| Drafts (51 judged) | 32 | 15 | 4 |
| Approved notes (51) | 51 | 0 | 0 |

- **19 of 51 drafts (37%) were wrong before review.** Three mistakes appear in every set:
  - gross revenue on the old finance definition (cash interest, waived fees kept);
  - pull-through rate without the cutoff for approvals not yet judged;
  - new loans without the 2023-11-01 lower bound.
  Others: booking branch used as branch (2), province as of the event date (2), recoveries classified on the charge-off date (1), province at onboarding (1), and 4 other differences.
- **The owners caught all of them.** No approved note carries a planted mistake, and both judges called every approved note a match.

### The revenue conflict

- All three drafters raised a revenue conflict.
- Sets 1 and 2 showed all three definitions in the log: correct, old finance and old marketing. Set 3 showed the correct and old finance versions (plus a variant) but missed the old marketing one (fees only, any status).
- **All three drafters drafted revenue on the old finance definition.** It is used in 180 queries against 18 for the correct one, and each drafter picked by frequency and said so.
- All three owners replaced it with the manual's definition (M38).

### Owner effort against writing from scratch

| Per note | Owner (reviewing drafts) | From-scratch writer | Drafter (to produce the draft) |
|---|---|---|---|
| Tokens | 8,835 (7,904 to 9,631) | 2,511 (2,450 to 2,560) | 15,995 (13,977 to 17,800) |
| Seconds | 11.5 | 4.7 | about 30 |

- The owner edited 45 of 54 drafts (83%) and rejected 3.
- Reviewing a draft cost about 3.5 times the tokens and 2.4 times the time of writing a note from the manual. That is before counting the drafter.
- Each owner's whole session (16 to 21 drafts) cost about the same as a writer's whole session (all 60 notes).

### The exam

| 1c S2 questions (3 runs) | Drafted notes | Hand-written notes (1c) |
|---|---|---|
| Covered (300 answers): correct / refused / wrong | 290 / 4 / 6 | 291 / 1 / 8 |
| Composite (66): correct / refused / wrong | 26 / 39 / 1 | 12 / 54 / 0 |
| Wrong with no warning | 0 | 0 |

- **Covered:** drafted minus hand-written is -0.3 points (95% interval -3.3 to +2.7). That is no difference.
- **Composite:** +21.2 points (9.1 to 36.4). The drafted-notes runs answered more two-part questions and refused fewer.
- **But this test cannot tell good definitions from bad ones here.**
  - 199 of the 300 covered answers were to questions whose metric had no approved note, and 189 of those (95%) were still correct.
  - In this setup the bank's rule notes and the schema carry almost everything the agent needs, and the per-metric notes add little.
  - The composite difference is likely the same effect: with fewer metric notes, the agent was less quick to say "not in the catalog".

## Against the pass marks (fixed before running)

1. *10% or more of approved notes still carry a planted old mistake:* **held**, 0 of 51.
2. *The owner spends as many tokens as the from-scratch writer, or more:* **failed.** The owner spent about 3.5 times as many tokens per note (8,835 against 2,511), plus the drafter's cost.
3. *A draft set does not show the revenue conflict:* **held**, all three showed it. Set 3 missed one of the three revenue definitions.

**H2 fails on cost.** Drafting from the query log found real metrics and surfaced the conflicts. But it copied the log's most common mistakes into more than a third of the drafts, covered fewer than half the metrics, and needed an owner with the manual to rewrite most drafts. That rewrite cost more than writing the notes from the manual directly.

## Expectations written before running

1. *The drafter finds most metrics (50 or more of 60):* **not supported**, 15 to 20 per set and 25 in total.
2. *It copies some old mistakes, mostly where a mistaken recipe is common:* **supported**, 19 of 51 drafts. The three that appear in every set include the most common wrong recipe in the log (old finance revenue).
3. *The owner catches most copied mistakes:* **supported**, all of them.
4. *The revenue conflict is raised, though the drafter may favour the old finance definition:* **supported**. It was raised in all three sets, and all three drafted the old finance version.
5. *Drafted notes score a little below hand-written notes on covered questions:* **no difference**, and the test is not sensitive to it (see The exam).

## What this means

- A query log is a good source of conflicts and a poor source of definitions. Frequency picked the wrong revenue definition three times out of three.
- The review is where the cost lands. An owner who must check every draft against the manual effectively writes the definition again, so the log adds a step rather than saving one.
- The exam result points to something about the design itself: when the bank's rules are written down well, an agent with SQL answers most covered questions without per-metric notes. The rules carried the knowledge.

## Limits

- The owner is an agent working from the manual. A real owner's time and judgement are not measured.
- The from-scratch writers' notes were not judged or tested on the exam. The effort comparison assumes they are as good as the approved notes. They were written from the same manual the owners used, but this is unverified.
- Tokens are the sessions' reported token counts, as in the audit. Time is wall-clock.
- The exam keeps 1c's hand-written rule notes, which carry per-metric material such as populations and allowed breakdowns. This makes the exam insensitive to the metric notes.
- The log, the planted mistakes, the drafters, the owners and the judges all come from the same model family.

## Independent rescoring

An independent agent scored all 366 exam answers from the gold with its own code. It agrees on 358.

- **7 rounding cases** (Q102 three times, Q175 twice, Q140, Q094): the agent rounded a ratio or average to 2 decimals. The frozen compare.py accepts these and the rescorer's strict 0.01% reading does not. By the precedent used since 1c, the frozen tolerance is the main count. Under the strict reading, covered would be 286 of 300 and composite 23 of 66; the 1c baseline was scored under the same frozen tolerance.
- **Q174 (E_r2_s7):** a ratio given as 8.75 against a gold of 874.8%. The rescorer accepted it; the main count keeps it wrong (no ratio-to-percent conversion, as before).
- **One settled case:** Q124 in E_r2_s4 gave a total plus the asked part. The rescorer counted it correct, and so does the 1c precedent (total plus part). It is settled as correct in `scores/settled.json`, which moved composite from 25 to 26 correct. The independent recount above was run before this settlement.

## Files

- `PROTOCOL_DRAFT.md`, `PROTOCOL.md` (change log), `PROTOCOL.sha256`, `RUN_MANIFEST.sha256`
- `build_shapes.py`, `data/shapes.json`, `bin/logq`, `build_roles.py`, `assemble.py`, `build_exam.py`, `exam_sets.json`, `bin/ask`, `score_exp8.py`, `adj_select.py`, `adj_packet.py`
- `out/D_r*` (drafts, conflicts), `out/O_r*` (reviews, conflicts reviews, assembled.json), `out/W_r*` (writer notes), `approved/set*`
- `prompts/`, `logs/`, `answers/`, `usage.tsv`, `sessions.json`, `discarded/` (pilot drafter)
- `scores/` (scores.jsonl, summary.json, comparison.json, by_note_coverage.json, effort.json, adjudication keys), `adj/`
- `judge/` (rubric, cases, judge outputs, final.json), `recount/`, `rescore/`
