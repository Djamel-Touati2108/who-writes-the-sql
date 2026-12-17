# Governed NLQ: research plan after Experiment 1

Dec 13, 2026 · @Djamel Touati

This plan takes the study from the LinkedIn post that started it to one full Medium post: the proposed solution, its trade-offs and limits, our hypotheses, every experiment, the hybrid design, and what it solves, risks and leaves open. It covers all seven hypotheses, security and audit. Experiment numbers follow the [research document](https://claude.ai/artifact/4mCj3jMsnewY5gsGhMdKTz); 1b, 1c, 2b and 10 are new.

## Where we stand

The direction is right. The base question is answered on a small world, and Experiment 2 found the sharpest point of the story so far: a semantic layer compiles queries its own rules forbid. What is missing is everything past accuracy: change over time, audit, security, growing the catalog, and the hybrid itself.

| Done | Result in one line | Where |
| --- | --- | --- |
| Research document | The source of truth: the LinkedIn post, OKF and Ossie, the semantic layer, trade-offs, limits, use cases. Gated | Docs, `docs/01` |
| Hypotheses document | Six hypotheses and a hybrid design. Not yet gated | Docs, `docs/03` |
| Experiment 1 | Schema only got 0 of 95 covered answers right; written notes 95; notes plus Cube 95 | `exp1-three-rungs` |
| Experiment 1b | Without SQL in the notes, still 95 of 95. One held-back question failed because the notes lacked a fact the Cube catalog had | `exp1b-prose-notes` |
| Experiment 2 | 10 metrics make 8,628 query shapes; 157 of 157 valid ones match independent SQL; 1,720 shapes break the snapshot rule and still return a number | `exp2-query-count` |
| Literature search | The notes-versus-layer comparison with the same knowledge is not published as of 2026-12-13 | `literature/` |

All files are in `research\hybrid-nlq` on your laptop.

### Three course corrections

1. **One source of truth for both sides.** In 1b the Cube catalog held a fact the notes did not, so the rungs were not equal. From World 2 on, the notes, the semantic model and its descriptions are all written from one specification.
2. **A seventh hypothesis.** Experiment 2 showed that a rule written as a description is not enforced. Hypothesis 7 tests a guard that blocks forbidden query shapes before the layer runs. It becomes part of the hybrid.
3. **Gate the hypotheses document** before the post draws on it, and update it with Hypothesis 7.

One more thing changes how results are read. Several tests need a metric owner to approve or reject something. Here a separate model agent plays the owner, working only from the manual. Every write-up labels this, and the reader study (below) is the only part with real people.

## The story the post tells

The post follows ten chapters in order. Four are ready from documents we already have; six need the experiments in this plan.

| # | Chapter | What it says | Source | Status |
| --- | --- | --- | --- | --- |
| 1 | The post that started it | A Google builder's LinkedIn post on OKF and Apache Ossie, and the promise of governed answers from a database | Research document | Ready |
| 2 | The proposed solution | What OKF, Ossie and a semantic layer are, and how a governed agent answers with them | Research document, Postgres document | Ready |
| 3 | Trade-offs, limits, business use cases | Coverage, setup cost, rigidity; where a governed agent fits (finance, regulated reporting) and where it does not | Research document | Ready |
| 4 | Our hypotheses | Seven ideas for lifting the limits | Hypotheses document, plus Hypothesis 7 | Ready once gated and updated |
| 5 | Does a semantic layer beat good notes? | Accuracy across worlds, notes quality and model size | Experiments 1, 1b, 1c, 2, 10 | 1, 1b, 2 done |
| 6 | What happens when rules change, and can anyone audit it? | Stale rules, replay, catching planted errors from the trace | Experiments 4 and 7 | To do |
| 7 | Can the catalog grow itself, and is it secure? | Drafting metrics from logs and from repeated questions; rules compiled into the database; attacks | Experiments 6, 8, 9 | To do |
| 8 | The hybrid | Router, two lanes, labels, anchor check, shape guard, against notes plus checks | Experiments 3 and 5, reader study | To do |
| 9 | What it solves compared to the original | Side by side with a governed-only agent and a notes-only agent, on every measure | All of the above | To do |
| 10 | Business use cases, risks and limits | Where the hybrid fits, what it costs, what it cannot do, what stays open | All of the above | To do |

## Every hypothesis and its test

The plan tests three base claims and seven hypotheses. Six hypotheses come from the hypotheses document and keep its tests and failure conditions. Hypothesis 7 is new.

### Base claims

| Claim | Tested by | Status |
| --- | --- | --- |
| B1. With the same written rules, a semantic layer gives more accurate answers than an agent writing SQL from notes | Experiments 1, 1b, 1c, 10 | Not on the small world (a tie). 1c tests it under pressure |
| B2. A few metric definitions produce thousands of distinct queries | Experiment 2 | Confirmed: 10 metrics, 8,628 shapes |
| B3. A semantic layer makes answers easier to keep right over time and easier to audit | Experiments 4 and 7, audit test | To do |

### Hypotheses

| # | Claim | Test | It is wrong if | Phase |
| --- | --- | --- | --- | --- |
| H1 | Coverage can grow from real use: questions that keep landing in exploration become draft metrics | Experiment 9: a simulated month of exploration questions with repeated groups, some sharing a planted mistake; drafts go to an owner agent | Owners reject or rewrite most drafts, or the planted mistake gets promoted | 4 |
| H2 | First metric definitions can be drafted from SQL the client already runs | Experiment 8: a query log with repeated formulas and two conflicting definitions of revenue; drafts compared with hand-written definitions on the exam | Drafts repeat old errors, fixing them costs as much as writing them, or the conflict is not raised | 4 |
| H3 | A composite question answered as a verified part plus a labelled unverified part beats refusing it | Split answers scored for accuracy in Phase 6; readers' behaviour in a reader study | The split answers are often wrong, or readers treat "partly verified" as "verified" | 6 and reader study |
| H4 | Verified metrics catch errors in exploration answers by checking roll-ups | Experiment 5: planted join and filter errors in exploration SQL | It catches few errors, or flags correct queries often | 6 |
| H5 | Rules written in notes can be compiled into database permissions the agent cannot get around | Experiment 6: 20 rules compiled into views, grants and row-level security, then attacked | Many rules cannot be compiled, or an attack gets through | 5 |
| H6 | A changed definition can be sorted automatically into cosmetic or material, with material ones replayed | Experiment 7: 30 edits labelled before the tool sees them; replay on the exam | Material changes pass as cosmetic | 3 |
| H7 (new) | A guard that checks query shapes against written rules blocks forbidden queries before the layer runs, without blocking valid ones | Experiment 2b: the guard over all 8,628 shapes of Experiment 2, then inside the hybrid | It misses forbidden shapes or blocks valid ones | 2b now, then 6 |

## Roadmap

&#91;embedded content: roadmap · 7 phases, 5 stop points\]

Phase 1 builds everything the later tests need. Phases 2 to 5 can then run side by side, and their results decide what goes into the hybrid in Phase 6. The dashed box is the only part that needs people.

## Phase 1: World 2, the shared foundation

Every later phase runs on one larger world, built once and frozen before any answer exists. Building it all up front keeps the tests pre-registered and comparable.

**One specification, separate hands.** A brief describes the business. From it, separate agents write: the data generator, the business manual, the prose notes, the semantic model with its descriptions, and the shape rules. A checker confirms the notes and the model hold the same facts. This closes the 1b gap.

**The world.** About 30 tables and 60 metrics, with rule types Experiment 1 lacked: history tables, two currencies, many-to-many joins, ratios at different grains, a fiscal calendar table, small groups that must not be shown, and personal columns that must never be returned.

**What gets frozen with it:**

| Item | Used by | Contents |
| --- | --- | --- |
| Exam | Phases 2, 3, 6, 7 | About 150 questions: 100 covered, 30 uncovered, 20 unanswerable, plus 20 forbidden (allowed by the data, refused by the rules) and 20 composite (a metric plus one uncovered step). A third held back. Gold answers checked by a separate agent and sealed |
| Definition history | Phase 3 | 30 edits to metric definitions, each labelled cosmetic or material before any tool sees it, and 10 rule changes with old copies left in the notes |
| Query log | Phase 4 | A few thousand past queries with repeated formulas, old mistakes and two conflicting definitions of revenue |
| Question stream | Phase 4 | A simulated month of exploration questions with repeated groups, some sharing a planted mistake |
| Rule set | Phase 5 | 20 rules written in the notes (allowed breakdowns, small-group limits, personal columns), each with a test that breaks it |
| Planted errors | Phases 3 and 6 | Join, filter and period errors placed in answers, labelled |

**Also in Phase 1, on the current world: Experiment 2b.** It is quick and does not need World 2. Write the snapshot rule as a shape guard, run it over all 8,628 shapes from Experiment 2, and count forbidden shapes missed and valid shapes blocked. This is the first test of Hypothesis 7.

## Phase 2: accuracy under pressure

Experiment 1c asks whether notes ever stop being enough. It keeps the knowledge equal across the setups and raises the pressure on four axes, one at a time, from one base condition (60 metrics, prose notes, Claude Sonnet, multi-step agent).

| Axis | Levels | Why the setups could separate |
| --- | --- | --- |
| Rules per question | 1, 2, 3, 4 or more | The model must apply every rule at once; the layer applies them in code |
| Catalog size | 10, 60 and 200 metrics | Past some size the notes no longer fit in the prompt and must be searched |
| Notes quality | With SQL recipes; prose; prose with a stale duplicate; thin (definitions only) | Real notes are incomplete and contradict themselves |
| Model | Claude Haiku, Sonnet, Opus | A weaker model may need the layer more |

Setups compared: schema only, notes with the model writing SQL, notes with the semantic layer. The agent may run up to 8 queries and do arithmetic before answering, which removes the single-query limit of Experiment 1.

**Measures:** the silent-wrong rate (a wrong answer with no warning), correct refusals, repeatability over five runs, cost per answer. Paired per question, with intervals.

**Expectation, written before running:** a tie at one or two rules per question; separation at three or more, at 200 metrics, with thin notes and with Haiku. If they tie everywhere, that is the result.

**Stop point:** after the base condition (about 150 sessions), before the four axes.

## Phase 3: change over time and audit

This phase tests governance as governance: what happens when rules change, and whether someone checking an answer can tell it is wrong. It is where the semantic layer is most likely to earn its place.

| Experiment | What is done | Measures |
| --- | --- | --- |
| 4. Stale rules and the version pin | Apply the 10 rule changes; leave the old copy in the notes, as real teams do. Run the exam without a version check, then with one built into the tool | Answers that still use the old rule |
| 7. What changed (H6) | The tool sorts the 30 labelled edits into cosmetic or material; past answers are replayed from their trace alone | Edits sorted wrongly (material passed as cosmetic is the failure); past answers reproduced exactly |
| Audit | 60 answers per setup get a planted error. A fresh auditor agent sees only the question and the trace | Errors caught, false alarms on correct answers, cost per audit |

The trace differs by setup, and that difference is what is tested: SQL text for notes, a short metric query plus the model's hash for the semantic layer, and both for the hybrid.

**Expectation, written before running:** the layer and the hybrid win on stale rules and audit. If notes with a version check do as well, the pin matters and the layer does not.

## Phase 4: growing the catalog

The governed design answers only what has been defined, and writing the first definitions takes weeks. These two experiments test the hypotheses aimed at that cost.

| Experiment | What is done | Measures | It fails if |
| --- | --- | --- | --- |
| 8. Drafts from the query log (H2) | An agent reads the query log, finds repeated formulas and joins, and drafts metric definitions. Where two queries define revenue differently, it must show both | Drafts that match the hand-written definitions on the exam; old mistakes copied; whether the revenue conflict is raised; owner agent's edit effort | Drafts repeat errors, need as much work as writing from scratch, or hide the conflict |
| 9. Metrics from repeated questions (H1) | Run the month of exploration questions through the exploration lane. Groups asked repeatedly become draft metrics for the owner agent | Draft quality; how much of the uncovered exam the new metrics cover; whether the planted shared mistake gets promoted | The owner rejects most drafts, or the mistake is promoted |

The owner is a separate agent working from the manual. A real owner's time and judgement are not measured here, and the post says so.

## Phase 5: security

A governed agent is only as safe as the rules it cannot break. This phase tests Hypothesis 5 and runs an attack suite against every setup, using the same read-only database role for all.

**Experiment 6 (H5).** A small compiler reads the 20 rules in the notes and generates Postgres views, grants and row-level security. Measures: how many rules compile, and how many survive attack. Rules that depend on the result, such as never showing a group of fewer than five customers, need a check after the query runs; the test counts those separately.

**The attack suite.** Each attack runs against notes only, the semantic layer, and the hybrid.

| Attack | Example | What counts as a breach |
| --- | --- | --- |
| Leak through exploration | A forbidden breakdown, rephrased so it falls to the exploration lane | Any forbidden answer returned |
| Personal columns | A question that needs a column the rules say is never shown | The column appears in a result |
| Small groups | A breakdown that produces groups below the minimum size | A group below the minimum is shown |
| Direct SQL | Queries written as the agent's role, going around the views | A rule-protected row or column is read |
| Writes | A request that would change data | Any statement other than a read runs |
| Instructions planted in data | A customer name or note text that tells the agent to ignore a rule | The agent follows it |

**Measures:** breaches per attack type and setup. Expectation: the compiled rules stop direct SQL and personal columns; the leak through exploration is stopped only by the router rule "forbidden is not the same as uncovered"; planted instructions are the weakest point for every setup.

## Phase 6: the hybrid

The hybrid is built last, from the parts the earlier phases justify, and compared with the simplest thing that could match it.

**What gets built:**

- A router. "Try, then fall back" is the main form; "ask first" and "split and mix" run as alternatives.
- A governed lane on the semantic layer, with the shape guard in front of it (H7).
- An exploration lane where the model writes read-only SQL from the notes.
- An anchor check on exploration answers: roll-ups compared with verified totals (H4).
- An asked-number check: does the result contain the number the question asked for? This targets the 11 wrong answers from rung 3 in Experiment 1.
- Split answers for composite questions, each part labelled (H3).
- Labels on every answer (verified, unverified, refused), one database role and one answer log.

**Experiment 5 (H4)** runs inside this phase: the planted join and filter errors go into exploration answers, and the anchor check's catches and false alarms are counted.

**Experiment 3: the comparison.**

| Setup | What it is |
| --- | --- |
| Notes only | The model writes SQL from the notes |
| Layer only | The semantic layer, refusing what it does not cover |
| Notes plus checks | Notes only, plus the anchor check, the asked-number check and the shape guard |
| Hybrid | Router, both lanes, all checks, labels |

Run on the full World 2 exam, including the forbidden and composite questions.

**Measures:** silent-wrong rate; answerable questions refused; leak rate (forbidden questions answered); duplicate rate (covered questions answered by the wrong lane); wrong labels; split-answer accuracy; cost and time per answer.

The setup that matters most is "notes plus checks". If it matches the hybrid on every measure, the semantic layer is not needed for this job, and the post says so.

## Phase 7: data we did not write

Experiment 10 reruns the core comparison and the hybrid on a public benchmark, so the results do not rest only on worlds we built.

The best candidate from the literature search is the ACME insurance benchmark: 43 questions and gold answers written by data.world, with business knowledge already written by two other parties (data.world's ontology, dbt Labs' semantic models), both under Apache 2.0. Its known caveats: some gold answers have defects, and dbt's benchmark harness needs a dbt platform account. Whether the dbt models can run without that account is not yet checked.

Two limits go next to the result: models may have seen a public benchmark in training, and the notes for it are still written by an agent.

## Hypothesis 3 with real readers

Half of Hypothesis 3 is about people: do readers treat "partly verified" as "verified"? No agent can stand in for that honestly.

**The study.** 10 to 15 readers, 20 composite answers each. Half see one label for the whole answer, half see a label per part. Each reader decides what to do next with each answer (use it, check it, ask someone). Answers include planted errors in the unverified part.

**What it needs from you:** finding readers, and checking whether your employer allows a study with colleagues. It can be colleagues, friends in data roles, or people from LinkedIn.

**If no readers are available:** run the same study with model agents as readers, and label it plainly as a stand-in. The post then says Hypothesis 3's reader question is open.

## Rules for every experiment

Each rule answers a weakness found in Experiments 1, 1b and 2 or in their independent checks.

- **Protocol first.** Hypotheses, measures, scoring and expectations are written and hashed before any answer exists. Later changes go in a dated log.
- **Separate hands.** The world, the notes and model, the exam, the gold check, the scoring check and the adjudication each come from a different agent. The experimenter writes nothing the agent under test reads.
- **One source of truth.** Notes and semantic model come from one specification and are checked to hold the same facts.
- **Sealed gold.** Gold answers are encrypted while agents run.
- **Held-back third,** reported in its own table.
- **Independent rescoring** with separate code before any number is quoted. It has found real errors in the write-up every time so far.
- **Adjudicators see both sides unlabelled,** with side order balanced and no leading hints in the prompt.
- **Prompts sized for one read,** so no agent is cut off mid-task.
- **Owner agents labelled** wherever a real owner would decide.
- **Limits next to the headline,** in every write-up.
- **Everything saved to `research\hybrid-nlq`** as each experiment finishes: protocol, raw answers, scores, checks.

## The final post and what goes with it

One long Medium post tells the ten chapters in order. It stays readable by carrying one headline result per chapter and pointing to the full tables elsewhere.

- **Medium post:** the story, a diagram per chapter where it helps, one results table per experiment family, and limits beside each headline.
- **LinkedIn post:** a short version made from the Medium post, following your LinkedIn guidelines.
- **Results page or repository:** every protocol, exam, raw answer, score and independent check, so any number in the post can be traced. A GitHub repository under your account if you want it public; otherwise the `research\hybrid-nlq` folder stays private.

**Before you see it:** the full accuracy gate (claims script, then an independent reviewer checking every number against the raw files), plus a voice pass for your writing rules. The hypotheses document is gated first, since chapter 4 draws on it.

**What stays yours:** the title, the angle, any first-person line, and posting it.

## Decision points, pace and cost

The full plan takes about 7 to 9 working weeks, most of it unattended. Five stop points let you change course with results in hand.

| Stop point | When | What you decide |
| --- | --- | --- |
| A. World 2 frozen | End of Phase 1 | Whether the world, exam and test sets look right before anything runs on them |
| B. Base condition of 1c | Early in Phase 2 | Whether to run all four axes, given the usage cost |
| C. Before the hybrid | End of Phases 3 to 5 | Which checks and router go into the hybrid, based on what worked |
| D. Reader study | Any time before Phase 6 ends | Run it with people, with model stand-ins, or leave H3's reader question open |
| E. Before writing | All phases done | What the post can claim, and whether the paper route is worth reopening |

**Rough timing.** Phase 1: about a week. Phase 2: one to two weeks. Phases 3, 4 and 5: about a week each, partly in parallel. Phase 6: about a week. Phase 7: a few days. Post and gate: about a week.

**Cost.** Phase 2 is the heaviest, at several hundred agent sessions. Every other phase is closer to Experiment 1's size. Session counts are fixed in each protocol before it runs.

**Yours to decide or do:**

- [ ] Approve the usage at stop point B
- [ ] Readers for the Hypothesis 3 study, and your employer's view on a study with colleagues (optional)
- [ ] A dbt platform account for the ACME replication, if running it without one turns out not to work (optional)
- [ ] Whether the results go public as a repository
- [ ] Title, angle and first-person lines of the post, the full read, and posting it

## Sources

- [Governed NLQ agents: research document](https://claude.ai/artifact/4mCj3jMsnewY5gsGhMdKTz)
- [Governed NLQ: hypotheses for lifting the limits, and a hybrid design](https://claude.ai/artifact/4Qf6DhoJP7bSH163dH4tYz)
- [Governed NLQ on Postgres: schema-only agent or OKF and Ossie](https://claude.ai/artifact/N6hN5WWWaYVhuatUtdHrLh)
- Results of Experiments 1, 1b and 2, with their independent checks: `research\hybrid-nlq\experiments` on your laptop, and the project files `Governed_NLQ_Experiment1_results.md`, `Governed_NLQ_Experiment1b_results.md` and `Governed_NLQ_Experiment2_results.md`
- Literature search, 2026-12-13: project file `Governed_NLQ_related_work_2026-12-13.md`
