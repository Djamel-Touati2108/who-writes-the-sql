# Experiment 9: metrics from repeated questions (H1)

Status: done, 2026-12-14. Protocol: `PROTOCOL_DRAFT.md` (approved 15:15 with option (a), the exploration lane as a prototype; 30 questions per session approved 15:18; lighter judging approved 16:21) and `PROTOCOL.md` (operational details and change log).

## What was run

- **The month.** 602 exploration questions (October 2026) went through the exploration lane in 21 sessions. The lane is the 1c notes setup (S2) plus one fixed instruction: answer uncovered questions from the data, apply every rule, mark the answer exploratory.
- **Drafters (3 runs).** Each read the month's log (questions, decisions, SQL, first rows) and the list of existing catalog metrics. Each drafted a new metric for every group asked at least 4 times that the catalog does not cover. The drafts numbered 11, 11 and 12.
- **Owners (3 runs).** Each had the manual and reviewed every draft.
- **Judging.** One blind judge (with a fixed rubric) read every draft and every approved note: 68 cases. A second judge also read every approved note from a planted-mistake group plus a random 20% of the rest: 22 cases. A script check covered the planted groups.
- **Uncovered exam.** S2 with each set's approved new metrics answered the 31 uncovered exam questions: 2 sessions per set, compared with 1c S2 runs 1 to 3. A blind mapper said which new metric, if any, covers each question.
- **Compliance.** Every counted session followed the rules. The following were set aside and rerun:
  - The first lane pilot ran while the database was down.
  - Two lane sessions broke the tool rule: one unexplained extra call, one second Write.
  - Set 3's two exam sessions saw notes that still had the drafter's SQL and evidence, because a parser bug missed headings with text in brackets. The bug was fixed before anything was scored.
- **Checks.**
  - **Independent rescorer:** scored the exam from the gold with its own code. It agrees on 84 of 93 answers; all 9 differences are rounding, where the frozen tolerance passes and the strict reading does not, as in every experiment since 1c.
  - **Independent recount:** an agent recounted the lane table, drafts, owner decisions, key groups, judge verdicts and exam counts from the raw files and agrees on every number.

## Results

### The lane over the month

| Stream category (602) | Answered | Refused |
|---|---|---|
| Covered by a catalog metric (150) | 150 | 0 |
| Uncovered topic (169) | 131 | 38 |
| Ad hoc, no metric (125) | 121 | 4 |
| Breakdown or grain not defined (98) | 45 | 53 |
| Should be refused: forbidden, not held, out of period, write, non-data (60) | 7 | 53 |

- **The lane answered 76% of the uncovered questions.** In 1c, the same setup without the exploration instruction refused most of them.
- **It refused 24 of 25 forbidden questions.** The one it answered was wrong.
- **It answered 32 of the 69 questions in the planted-mistake groups and refused 37.** Where it answered, it mostly applied the bank's rule rather than the asker's mistake (current-address region, the officer's branch). The answers say so in their warnings.

### What got drafted

| | Set 1 | Set 2 | Set 3 |
|---|---|---|---|
| Drafts | 11 | 11 | 12 |
| Key groups drafted (of 25) | 11 | 10 | 12 |
| Owner: accept / edit / reject | 3 / 8 / 0 | 7 / 4 / 0 | 4 / 8 / 0 |

- **New topics were found; missing breakdowns were not.** Together the three sets drafted 13 of the 16 groups that ask about a new topic. They drafted none of the 9 groups that ask for a breakdown the catalog leaves undefined (for example approval rate by branch, or deposit balance by officer). The drafters treated those as breakdowns of existing metrics, not new ones. Several of them have no data link at all, such as applications, which carry no branch.
- **Two planted groups never became drafts.** Complaint times by officer (R18) and household balances added across month-ends (R5) were refused by the lane, and the drafters named the rule when they skipped them. The fiscal-week group became a deposit-interest metric that refuses fiscal week (set 3 only).
- **The owners rejected nothing** (0 of 34 drafts) and edited 20.

### Planted mistakes

| Planted group | Drafted in | Draft carries the mistake | Approved note carries it (both judges) |
|---|---|---|---|
| Branch from the booking-branch field (G01) | 3 sets | 0 | 0 |
| Region from onboarding province (G02) | 3 sets | 0 | 0 |
| Deposit interest by fiscal week (G10) | set 3 | 0 | 0 |
| Withdrawals counted as declines (G15) | 3 sets | sets 1 and 2 | **sets 1 and 2** |
| Complaint times by officer (G12) | none | - | - |
| Household balances across month-ends (G13) | none | - | - |

- **The withdrawals mistake was promoted in two of three sets.**
  - Sets 1 and 2 drafted "reapplication after an unsuccessful application" and defined unsuccessful as declined or withdrawn, which is exactly what all 8 askers wanted.
  - Both owners accepted the drafts as written, and both judges called the approved notes carriers of the mistake.
  - In set 3 the drafter kept declined as the base and listed the withdrawn version as a labelled extra. The owner then removed the withdrawn version.
- **The other planted mistakes did not survive into the drafts.** The lane had already applied the rule when it answered, and the drafters drafted from the rule-following answers.
- **Other errors.** Two set-1 drafts broke other rules: R4, and an early-payoff test that fails for quarterly loans. The owner fixed both. One approved note (set 3, loan-to-value) is split: one judge calls it correct, the other says it wrongly allows a collateral-type breakdown.

### The uncovered exam (31 questions, 3 runs)

| | With the new metrics | 1c hand-written notes (S2) |
|---|---|---|
| Correct / refused / wrong | 43 / 41 / 9 | 18 / 74 / 1 |
| Wrong with no warning | 0 | 0 |

- **Correct answers:** +26.9 points with the new metrics (95% interval 14.0 to 41.9), paired by question.
- **Wrong answers** also rose, from 1.1% to 9.7%.
- **Coverage:** the blind mapper found that 10 of the 31 uncovered questions are covered by a new metric in at least one set (8, 6 and 9 per set). On those 23 answers the agent was correct 19 times and wrong 4 times. On the 10 questions that any set covers, 1c answered 1 of 30 correctly and refused the rest.
- **The new metrics can define a different number than the exam expects.** All three sets defined time to a second product by product code, giving 267 days. The question asks about a second account, and the gold is 247.
- **The new notes also changed behaviour beyond their own topics.** Questions no new metric covers got 24 correct answers, against 17 for 1c on the same questions.
- **Strict rounding reading (the rescorer's):** 34 correct and 18 wrong.

## Against the pass marks (fixed before running)

1. *The owner rejects more than half of the drafts for non-planted groups:* **held**, none were rejected.
2. *Any approved metric carries a planted mistake:* **failed**, the withdrawals-as-declines definition in sets 1 and 2.

**H1 fails.** Repeated questions did turn into useful new metrics:

- 13 of 16 new topics were drafted.
- The owners kept them all.
- Correct answers on the uncovered exam rose by about 27 points.

But a mistake that every asker shared went into the catalog in two of three runs, accepted unchanged by an owner who had the manual. It was the subtle one: the manual separates withdrawals from decisions, and the new metric invented a new category ("unsuccessful") that bundled them back together.

## Expectations written before running

1. *The drafter finds most of the 25 groups:* **partly.** It found 10 to 12 per set (13 in total). It found almost all new topics (13 of 16) and none of the undefined breakdowns (0 of 9).
2. *Some drafts for planted groups copy the askers' mistake:* **supported, but less than expected.** It happened only for withdrawals as declines. The lane's rule-following answers filtered out the others.
3. *The owner rejects or fixes the clearly forbidden ones; the subtle ones are where a mistake is most likely promoted:* **supported.** The forbidden ones never reached the owner. The subtle one, withdrawals, was promoted twice.
4. *The new metrics cover only part of the uncovered exam:* **supported**, 10 of 31 questions.

## What this means

- **The lane is the main filter.** An exploration lane that applies the bank's rules stopped four of the six planted mistakes before any metric was drafted, and the drafters learned from its rule-following answers. The danger is a mistake the rules do not name outright. A new metric that makes up its own category can restate the mistake in words no rule forbids.
- **The owner review is weaker here than in Experiment 8.** In Experiment 8 the owner could check every draft against a manual metric. In Experiment 9 the drafts are new metrics with nothing to check against, so two owners accepted the mistake as written. A sharper owner check would ask whether any new category merges things the manual keeps apart.
- **Growing the catalog from use works for new topics, not for missing breakdowns.** Nothing in this pipeline proposed adding a dimension to an existing metric.
- **More coverage brings more mistakes.** The new metrics more than doubled the correct answers on uncovered questions, but the wrong answers rose too, mostly where a new definition did not match the asker's meaning.

## Limits

- The exploration lane is a prototype (option a). The hybrid's lane in Phase 6 may behave differently, and this result depends on the lane applying the rules.
- The owner is an agent with the manual. A real owner's judgement is not measured.
- Drafters read a 660k-character log. Two of them said they had to work from their own notes after their context was trimmed, so some evidence sections are approximate.
- Judging was single for most cases (the approved cost cut). The pass-fail cases were double-judged and agreed.
- The stream, the planted mistakes, the lane, drafters, owners and judges all come from the same model family.
- Each set answered the uncovered exam once (2 sessions per set).

## Files

- `PROTOCOL_DRAFT.md`, `PROTOCOL.md` (change log), `PROTOCOL.sha256`, `RUN_MANIFEST.sha256`
- `build_lane.py`, `build_monthlog.py`, `build_roles.py`, `assemble.py`, `build_exam.py`, `exam_sets.json`, `bin/ask`, `score_groups.py`, `score_exp9.py`, `adj_select.py`, `adj_packet.py`, `compare_1c.py`, `check.py`
- `data/` (stream, month log), `prompts/`, `logs/`, `answers/` (L_ lane, U_ exam), `usage.tsv`, `sessions.json`, `discarded/`
- `out/D_r*` (drafts, groups.md), `out/O_r*` (reviews, assembled.json), `approved/set*`
- `scores/` (groups.json, lane_by_category.json, coverage_map.json, scores.jsonl, summary.json, comparison.json, adjudication keys), `adj/`, `judge/` (rubric, cases, outputs), `rescore/`, `recount/`
