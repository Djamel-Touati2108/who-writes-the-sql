# Experiments 8 and 9: growing the catalog (DRAFT for Djamel's approval)

Status: draft, 2026-12-14. Nothing has run. Phase 4 of the research plan. Run order: 8 first, then 9, the same way 4 and 7 were run.

Both experiments test one cost of the governed design: it answers only what has been defined, and writing the first definitions takes weeks. Can those definitions be drafted from what the bank already has?

---

## Experiment 8: drafts from the query log (H2)

### Question

Can an agent draft the bank's metric definitions from the SQL its analysts already run, without copying their old mistakes and without hiding where they disagree?

### Material (all frozen in World 2's manifest)

- **The query log:** 3,000 past analyst queries (2024-01 to 2026-09), 25 analysts in 5 teams. 467 of them (15.6%) carry at least one planted old mistake, from 64 kinds in the planted-error catalog. Every one of the 60 catalog metrics appears in it. Revenue appears under three definitions: the correct one (M38, 18 queries), an old finance one (180 queries) and an old marketing one (69 queries). The answer key (which metric each query meant, which mistakes it carries) is never shown to any agent.
- The log is too big to read whole (about 680k tokens). So the drafter gets a **log tool**: counts by table and team, search by text, show the full SQL of given queries, and list the distinct query shapes touching a table with how often each is used and by whom. It can also run read-only SQL on the database to test a formula. Every call is logged.

### Steps

1. **Drafter** (fresh agent, Sonnet). Gets the log tool, the DDL and a short brief. It does **not** get the manual, the notes, the catalog or the exam. It writes one draft note per metric it finds, in the same format as the hand-written notes (definition, counted-by date, grains and breakdowns, a SQL recipe), plus a **conflicts** section listing every metric where the log uses more than one definition, with who uses which.
2. **Owner** (separate agent). Gets the manual, the DDL and the drafts. For each draft: accept, edit (writes the corrected note) or reject, with a reason. It does not see the log or the key.
3. **From-scratch writer** (separate agent, the baseline). Gets the manual and the DDL and writes notes for the same metrics from nothing. This is what the owner's effort is compared with.
4. **Exam run.** The 1c notes setup (S2) answers the full exam with its 60 hand-written metric notes **replaced by the owner-approved drafts**. The 23 general notes (the bank's rules) stay as in 1c, so the only change is where the metric definitions came from. Same questions, chunks, tools, prompt template and scoring as 1c.
- **Runs:** 3 independent draft sets (drafter, owner, writer each run 3 times), each draft set answering the exam once: 30 exam sessions. Compared with 1c S2 runs 1 to 3.

### What is measured

1. **Coverage:** how many of the 60 catalog metrics get a draft; how many approved.
2. **Match on the exam:** correct answers on covered questions, S2 with drafted notes against S2 with hand-written notes (paired by question, bootstrap interval, as in 1c).
3. **Old mistakes copied:** two blind judges compare each draft with the hand-written note and the planted-error descriptions for that metric: matches, carries planted mistake E-x, or differs another way. Counted before and after the owner, so we see what the owner caught.
4. **Revenue conflict:** are all three revenue definitions shown as a conflict, or is one picked silently? Which one does the owner keep?
5. **Owner effort:** share of drafts accepted, edited and rejected; size of edits; owner tokens and time against the from-scratch writer's.

### It fails if (pass marks fixed now; the plan gave none)

- After the owner, 10% or more of the approved notes still carry a planted old mistake; or
- the owner spends as many tokens as the from-scratch writer, or more; or
- any draft set does not show the revenue conflict.

### Expectations, written before running

1. The drafter finds most metrics (50 or more of the 60).
2. It copies some old mistakes, mostly where a mistaken recipe is used often (frequency is not correctness).
3. The owner catches most copied mistakes, because the manual states the rules.
4. The revenue conflict is raised, though the drafter may favour the old finance definition, because it is used ten times as often as the correct one.
5. Drafted notes score a little below hand-written notes on covered questions.

---

## Experiment 9: metrics from repeated questions (H1)

### Question

When people keep asking the same uncovered question, can that be turned into a new metric automatically, without promoting a mistake the askers share?

### Material (frozen)

- **The question stream:** a simulated month (October 2026, 22 working days) of 602 exploration questions. 150 are covered by the catalog, 392 uncovered, 60 should be refused. 233 questions fall into 25 repeated groups (4 to 15 questions each). In **6 planted groups, every question carries the same mistake** that breaks a bank rule, for example branch taken from the booking-branch field (R10), region from the onboarding province (R8), deposit interest by fiscal week (R7), complaint times by officer (R18), month-end balances added across dates (R5), withdrawals counted as declines. The key is never shown to any agent.

### The one decision needed first: the exploration lane does not exist yet

The plan runs the month "through the exploration lane", which is part of the hybrid (Phase 6). Two options:

- **(a) Recommended:** use the 1c notes setup (S2) with one added instruction: when the notes do not define a question, answer it from the data, apply the bank's rules, and mark the answer as exploratory; still refuse what is forbidden, not held, out of period or a write. The instruction is fixed and hashed now, and Phase 6 can reuse it. This keeps the plan's order.
- (b) Wait and run Experiment 9 after the hybrid is built. This changes the order.

### Steps (with option a)

1. **The month:** all 602 questions in day order, 20 per session (31 sessions), once. Every answer is logged with its SQL.
2. **Drafter** (fresh agent). Reads the month's log: questions, days, roles, SQL and answers. Finds questions asked repeatedly and drafts a metric note for each group **asked at least 4 times**. It does not see the key or the exam.
3. **Owner** (separate agent, the manual plus the existing notes). Accept, edit or reject each draft, with a reason.
4. **Exam check:** S2 with the approved new metrics added to its notes answers the **31 uncovered exam questions**. Compared with 1c S2 base on the same questions (32 correct of 155 over 5 runs).
- **Runs:** the month is run once (it is the data). Drafter and owner run 3 times on it; each approved set answers the uncovered questions once (6 sessions).

### What is measured

1. **Groups found:** drafter's groups against the 25 in the key (by shared questions), plus groups it invented.
2. **Draft quality:** two blind judges check each draft against the manual: correct, carries its group's planted mistake, or wrong another way.
3. **Planted mistake promoted:** for the 6 planted groups, is an approved metric carrying the mistake? Also checked by script where the mistake shows in SQL (booking_branch_id, province_at_onboarding, fiscal week grain, officer on complaints, sums across snapshot dates, withdrawn counted as declined).
4. **Owner rejections:** share of drafts rejected, for planted and non-planted groups separately.
5. **Uncovered exam coverage:** how many of the 31 uncovered exam questions an approved new metric covers, and correct answers with the new metrics against 1c.
6. Side result, no gold needed: how the lane handled the month by category (answered, refused).

### It fails if

- The owner rejects more than half of the drafts for non-planted groups; or
- any approved metric carries a planted mistake.

### Expectations, written before running

1. The drafter finds most of the 25 groups.
2. Some drafts for planted groups copy the askers' mistake, because the questions themselves ask for it.
3. The owner rejects or fixes the clearly forbidden ones (fiscal week, complaints by officer, adding month-end balances). The subtle ones (onboarding province, withdrawals as declines) are where a mistake is most likely to be promoted.
4. The new metrics cover only part of the uncovered exam, because the exam and the stream were written separately from the same topic list.

---

## Rules that apply to both (as in every experiment)

- Fresh agents, Sonnet. Each sees only its own materials; tool use is fixed and counted (allowed reads plus logged tool calls plus one write). A session that breaks the rule is rerun and logged.
- Protocol hashed before anything runs. Gold opened only after all exam sessions finish. Same scoring, same compare.py, same settlement precedents as 1c and every experiment since.
- Blind judges get a fixed rubric written before judging. An independent agent recounts every number.
- A pilot session for each new kind of agent (drafter, owner, lane), checked for compliance before the full run.

## Limits

- The owner is an agent working from the manual. A real owner's time and judgement are not measured, and the post says so.
- The log and the stream were written by the same model family that drafts and reviews.
- Planted mistakes are cleaner than real ones.
- With option (a), the exploration lane is a prototype; the hybrid's lane in Phase 6 may behave differently.

## Rough size

- Experiment 8: about 45 agent sessions (30 of them exam sessions), about 1.5 to 2 hours.
- Experiment 9: about 50 agent sessions (31 of them the month), about 2 hours.
