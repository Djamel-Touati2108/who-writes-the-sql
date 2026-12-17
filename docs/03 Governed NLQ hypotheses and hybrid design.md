# Governed NLQ: hypotheses for lifting the limits, and a hybrid design

Dec 13, 2026 · @Djamel Touati

## What this is

These are hypotheses for lifting the limits of a governed design, each with a way to test it and a result that would prove it wrong. When this document was first written, none had been tested. Hypothesis 7 has now had a first test (Experiment 2b), with a mixed result: the guard caught every forbidden query, but on queries written to fool it, it also blocked some valid ones (9 of 102). The other six have not been tested. What the first experiments showed is summarised further down, before the tests.

The starting point is the report [Governed NLQ on Postgres](https://claude.ai/artifact/N6hN5WWWaYVhuatUtdHrLh). It compared a schema-only agent with a governed design built on notes (OKF), recipes (Ossie) and a semantic layer. The governed design can prove its answers, but it has clear limits.

Seven hypotheses below try to lift those limits. Six were in the first version of this document. The seventh comes from Experiment 2, which found a limit the first version missed. A hybrid design then joins the two worlds: the governed lane when a metric exists, and a schema-plus-notes lane, clearly labelled, when it does not.

## The limits, and the hypothesis aimed at each

The governed design has seven limits worth attacking, and each hypothesis takes one.

| Limit of the governed design | Hypothesis |
| --- | --- |
| It answers only what has been defined | 1. Metrics that grow from questions |
| Writing the first recipes takes weeks | 2. Start from SQL the client already trusts |
| An answer is verified or refused, with nothing between | 3. Partly verified answers |
| Exploration answers carry no check at all | 4. Verified numbers as anchors |
| The allowed list relies on a cooperating agent | 5. The allowed list compiled into Postgres |
| The pin says something changed, not what | 6. A pin that says what changed |
| A rule written only as a description is not enforced | 7. A guard on query shapes |

## Growing coverage

### Hypothesis 1: metrics that grow from questions

**Claim.** Coverage can grow from real use, so the team stops guessing which metrics to write.

**How it would work.**

1. Every exploration question is logged with its SQL and its result.
2. A weekly job groups similar questions. A group that appears five times becomes a candidate.
3. The agent drafts a recipe and a note for the candidate, from the SQL that was used.
4. The owner sees the draft next to the real past answers, then approves, edits or rejects it.
5. An approved draft becomes a metric. The same question now takes the governed lane.

**What exists already.** Google's Knowledge Catalog offers [self-learning context enrichment](https://cloud.google.com/blog/products/data-analytics/knowledge-catalog-self-learning-context-enrichment-for-ai-agents) in preview. It proposes context updates with a confidence score, can publish the confident ones on its own, sends the rest to a data steward as change requests, and lets users test changes on their own evaluation set. Its page reports benchmark figures for the catalog as a whole, not a measure of how good the drafts are. A Google employee's [post](https://www.linkedin.com/feed/update/urn:li:activity:7535349290244935680/) describes private agent memory promoted to a shared catalog after a check.

**What is different here.** The trigger is a count of repeated real questions, and the owner reviews each draft next to the real past answers. Google's preview already has review by a person and testing on an evaluation set, so the difference is narrower than it first looks.

**Why it could fail.** Five people asking the same thing can share the same mistake. A frequent query is not always a right one.

### Hypothesis 2: start from SQL the client already trusts

**Claim.** The first recipes can be drafted from queries the client already runs, which shortens the weeks of setup.

**How it would work.** Where a client already has trusted numbers in reports, dashboards and saved queries, the agent reads that SQL, finds formulas and joins that repeat, and proposes them as recipes. Postgres can list its frequent queries through the `pg_stat_statements` extension. Where two reports compute "revenue" differently, the agent shows both and asks the owner to choose.

**Why it could fail.** Old queries carry old mistakes. The owner may spend as long correcting a draft as writing a recipe from nothing.

## Better answers

### Hypothesis 3: partly verified answers

**Claim.** Some uncovered questions are a verified number plus one small unverified step. For those, labelling the parts is more useful than refusing the whole.

**How it would work.** The agent splits the question. "Net revenue per support ticket by month" becomes net revenue, which is a metric, divided by ticket count, which is not. The first part goes through the governed lane and the second through exploration. The answer shows each part with its own label.

&#91;embedded content: one answer · two parts, two labels\]

**Why it could fail.** Users may read "partly verified" as "verified". The step that joins the two parts is itself unverified and can be wrong.

### Hypothesis 4: verified numbers as anchors

**Claim.** Verified metrics can catch errors in exploration answers.

**How it would work.** The model answers "revenue by sales rep" with its own SQL. Before the user sees it, the system adds up the rep figures and compares the total with verified net revenue for the same period. A gap points to a bad join or a missing filter, and the answer is flagged.

In general, any exploration answer that can be rolled up to a number a metric already defines gets this check.

**Why it could fail.** The check works only when such a roll-up exists. A real difference, such as revenue with no rep assigned, would raise a false alarm.

## Stronger controls

### Hypothesis 5: the allowed list compiled into Postgres

**Claim.** Rules written in the notes can be turned into database permissions, so the agent cannot break them even if it ignores the note.

**How it would work.** A small compiler reads each note's allowed dimensions and privacy rules. It generates three things in Postgres, and the note stays the one place where the rule is written.

&#91;embedded content: note to Postgres · one compiler, three outputs\]

**Why it could fail.** Some rules do not translate. "Never show a group with fewer than five patients" depends on the result, not on a column. That kind of rule needs a check after the query runs.

### Hypothesis 6: a pin that says what changed

**Claim.** A changed recipe can be sorted into "safe" or "needs review" automatically, so owners are not buried in re-approvals.

**How it would work.** Two steps replace the bare hash comparison.

1. Compare the old and new recipe as structures, not as text. A changed comment is cosmetic. A changed description is not always cosmetic: in Experiment 1b an agent relied on a fact found only in a catalog description, and in Experiments 2 and 2b the semantic layer carried the snapshot rule only in its descriptions. So a changed description goes to review. A changed formula, join or filter is material.
2. For a material change, rerun the exam questions on both versions. Show the owner which numbers moved, and by how much.

Cosmetic changes re-pin themselves. Material ones wait for the owner, who sees the effect of the change instead of a hash.

**Why it could fail.** A change that looks cosmetic can matter, such as renaming a field that another metric refers to. The replay covers only the questions in the exam.

### Hypothesis 7: a guard on query shapes

**Claim.** Rules that a query's shape can break can be checked before the query reaches the semantic layer, so the layer never answers a query its own rules forbid.

**Why it is needed.** Experiment 2 listed every query shape the Cube model in our test world can build from its ten metrics, with up to two groupings and an optional time grain (filters not counted): 8,628 shapes, and Cube compiled all of them. In 1,720 of them a snapshot metric (two balances, two counts and a rate) is grouped by quarter or by year, which mixes several month-end snapshots; in 10 of those the grouping happens to keep one date per group. For a balance, mixing month-ends means adding them up, a sum the business manual forbids. Cube still returned a number for every one. Asked for outstanding balance by year for 2025, it returned about $1.40 billion; the balance on 31 December 2025 was about $186 million. The only safeguards were written warnings, in the notes and in the catalog's descriptions, which an agent has to read and obey.

**How it would work.** A guard reads each query before it is sent: its measures, groupings, time grain, date range and filters. For a snapshot metric it works out which month-end dates each output row could hold, and blocks the query if any row could hold more than one. A blocked query goes back to the agent with the reason, so it can ask for one as-of date instead. The guard needs no database call.

**What the first test showed.** In Experiment 2b a separate agent wrote the guard in one pass, from the business manual, the catalog and the query format. The catalog already gave the rule in query terms: pin the snapshot date to one day, or group by day or month, and never aggregate across several snapshot dates. The guard went further than that hint on filters and on the groupings that keep one date per group. On 9,488 generated queries the guard let none of the 2,570 forbidden ones through and blocked none of the 6,918 valid ones. On 196 queries that another agent wrote to fool it, it let none of the 94 forbidden ones through and blocked 9 of the 102 allowed ones. Six of those 9 come from a gap in the manual, which never says when the data starts. The other 3 hold one date only because of what the data happens to contain, and no guard working from the query alone can know that. By the test's own condition (it is wrong if it blocks valid queries), the guard failed on that side for the adversarial set.

**Why it could fail.** This was one rule, one guard and one writer. Its clean catch rate comes partly from a cautious design that assumes the widest possible set of dates, which is also why it over-blocks. Rules about allowed breakdowns, small groups and personal columns have not been tested yet.

## The hybrid design

A question takes the governed lane when a metric covers it, and a labelled exploration lane when none does. In the exploration lane the model gets the schema and the notes, and writes the SQL itself.

&#91;embedded content: hybrid flow · two lanes, one router, one promotion loop\]

The loop at the bottom is Hypothesis 1. Questions that keep landing in exploration become draft recipes. Each one an owner signs moves that question to the governed lane.

Five rules hold the two lanes together:

- **Every answer carries its label.** A verified answer names the recipe and who signed it. An exploration answer says that no approved definition exists and that it is a best effort.
- **Exploration never answers what a metric covers.** Otherwise the client gets two numbers for one thing.
- **Forbidden is not the same as uncovered.** A question refused by the allowed list stops there. It must not fall through to exploration.
- **One role, one log.** Both lanes use the same read-only Postgres role and write to the same answer log.
- **Every governed query passes the shape guard first.** A query its rules forbid goes back to the agent with the reason, before the semantic layer runs it (Hypothesis 7). Exploration SQL needs the check too. In Experiment 2, the agents writing SQL independently refused all 15 forbidden balance requests but wrote the layer's wrong query on 9 of 28 count-based ones. A guard for SQL has not been built yet.

## Three ways to route a question

The router decides which lane a question takes, and there are three ways to build it.

| Router | How it decides | Strength | Risk |
| --- | --- | --- | --- |
| Ask first | The agent looks for a matching metric in the notes, then picks a lane | Simple and cheap | A metric phrased differently is missed, and a verified answer is lost to exploration |
| Try, then fall back | The agent always tries the metric tool. A refusal for "no such metric" sends it to exploration | Software decides coverage, not the model, and every gap is logged | Slower, with two attempts on uncovered questions, and it depends on the metric tool refusing cleanly |
| Split and mix | The agent breaks the question into parts and sends each part to its lane (Hypothesis 3) | More questions get some verified content | Hardest to build, and the labels get complicated |

"Try, then fall back" is the one to start with. dbt Labs [proposes a similar order for ad hoc exploration](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026): try the semantic layer, then ask whether a small change to the model would let it answer, and only then let the model write SQL. For numbers where accuracy is critical it recommends connecting the model to a semantic layer, and it recommends text-to-SQL for ad hoc analyses and for smaller datasets.

Experiment 1 gives one caution. The agent using Cube did not always refuse when the catalog could not answer: on 11 of 50 uncovered answers it sent a query that returned the inputs but not the number asked, and it refused questions the catalog could answer. A "no such metric" refusal would not have caught those 11, because each used existing members, so this router also needs a check on the answer itself.

One addition comes from a preprint described under related work. When a phrase matches two metrics and the question does not settle which, the agent asks instead of choosing. That preprint's test split never exercised the rule, so it is untested there.

## One use case walked through

Three questions to the same agent end in three different outcomes. The example is made up: a lender with one Postgres database holding loans, customers and payments. Three metrics are defined so far: outstanding balance, new loans, and the 90-day delinquency rate.

| Question | What happens | Label on the answer |
| --- | --- | --- |
| What is the 90-day delinquency rate for small-business loans, by region? | The metric exists and region is an allowed dimension. The semantic layer builds the SQL. | **Verified.** Names the recipe version and who signed it |
| Which customers changed their address twice in 90 days? | No metric covers this. The model reads the schema and the notes, which say the address table keeps history and that ID numbers are never shown. It writes the SQL itself. | **Unverified.** States that no approved definition exists and that this is a best effort |
| What is the delinquency rate by loan officer? | The metric exists, but its note does not allow a breakdown by employee. A guard on allowed breakdowns refuses it and gives the reason. Cube on its own would compile it, and that guard has not been built yet. | **Refused.** No fallback to exploration |

The second question is logged and counted. If it keeps coming back, Hypothesis 1 turns it into a draft metric for an owner to review.

The third question shows why the router must tell "not covered" from "not allowed". If a refused question fell through to exploration, the allowed list would be easy to get around.

## What the first experiments showed

Four experiments have run, all on one made-up lender in Postgres with ten defined metrics, and all with Claude models. Each has a protocol written before it ran, with later additions dated and logged, and an independent check of its numbers; the write-ups are in the project files `Governed_NLQ_Experiment1_results.md`, `Governed_NLQ_Experiment1b_results.md`, `Governed_NLQ_Experiment2_results.md` and `Governed_NLQ_Experiment2b_results.md`.

| Experiment | What it tested | Result | What it means for the design |
| --- | --- | --- | --- |
| 1 | One 40-question exam on three setups: the schema alone; the schema plus written notes, with the model writing SQL; and the notes plus Cube, with the semantic layer writing SQL | On the 95 answers to covered questions not held back (19 questions, 5 runs each): 0 right with the schema alone, 95 with notes, 95 with Cube. On the uncovered questions not held back, Cube refused 27 of 35 answers and got 8 wrong; over all 50 uncovered answers it got 10 right, refused 29 and got 11 wrong | Writing the rules down did most of the work, and the layer's edge was steadier queries, not accuracy. Two caveats: the notes gave the SQL for every metric, and a review note by the experimenter, who knew the exam, was in the prompts of the notes and Cube setups |
| 1b | The same, with the notes rewritten in prose with no SQL, by a new writer, and with no note from the experimenter | Notes still got 95 of 95. On one held-back question they lacked a fact the Cube catalog held: 4 wrong answers with no warning and 1 refusal | The tie does not depend on SQL in the notes, but notes and layer must be written from one source |
| 2 | Every query shape the ten metrics allow, up to two groupings and an optional time grain, with a random sample checked against SQL written independently | 8,628 shapes, all compiled. Within tolerance, all 157 valid shapes in the sample matched; from a sample that size, the share of valid shapes that would come out wrong is at most about 2% (a 95% upper bound). 1,720 shapes broke the snapshot rule as set before the run (10 of them turned out to keep one date per group) and still returned a number. The independent SQL writers made the same mistake on 9 of 28 count-based requests | The layer agreed with independent SQL wherever it was tested inside its rules, and it does not enforce the rules it only describes. This led to Hypothesis 7 |
| 2b | A shape guard written by an agent from the manual and the catalog | No forbidden query let through (0 of 2,664: 2,570 generated plus 94 adversarial); no valid generated query blocked (0 of 6,918); 9 of 102 allowed adversarial queries blocked | A mixed first result for Hypothesis 7, for one rule: every forbidden query was caught, but the condition "blocks valid ones" was met on the adversarial set |

These results come from a small world built by the experimenter, with one model family. The larger tests are in the [research plan](https://claude.ai/artifact/1mSPC2pU4oifeCc1Baoxtv).

## How to test each one

Each hypothesis has a small test and a result that would count against it.

| Hypothesis | Test | It is wrong if |
| --- | --- | --- |
| 1. Metrics that grow from questions | Run a stream of exploration questions (the plan simulates a month, with a mistake shared by some questions), draft recipes from repeated questions, and have an owner rate each draft | Owners reject or rewrite most drafts, or the shared mistake is promoted |
| 2. Start from trusted SQL | Draft recipes from existing queries and compare them with hand-written ones on the exam, and check that a conflict between two definitions is raised | Drafts repeat old errors, fixing them takes as long as writing them, or the conflict is not raised |
| 3. Partly verified answers | Score split answers for accuracy; give readers the same composite answers with one label and with part labels, then compare what they do next | Split answers are often wrong, or readers treat "partly verified" as "verified" |
| 4. Verified numbers as anchors | Plant known join errors in exploration SQL and count how many the check catches. Count false alarms on correct SQL too | It catches few errors, or it flags correct queries often |
| 5. Allowed list compiled into Postgres | Write 20 rules in notes, compile them, then attack with direct SQL from the agent's role | Many rules cannot be compiled, or a bypass works |
| 6. A pin that says what changed | Take 30 past recipe edits, label each by hand as cosmetic or material, and compare with the tool | Material changes are passed as cosmetic |
| 7. A guard on query shapes | Have an agent write the guard from the manual and the catalog; run it on every query shape the model compiles and on queries written to fool it; score it against the data | It lets a forbidden query through, or blocks valid ones |
| The hybrid design | Run an exam with covered, uncovered and forbidden questions. Report correct, refused and wrong per lane | Forbidden questions get answered in exploration, or covered questions get two different numbers |

Two numbers matter most for the hybrid. The leak rate is how often a forbidden question is answered through exploration. The duplicate rate is how often a covered question is answered by the wrong lane.

Only Hypothesis 7 has had a first test so far (Experiment 2b, above); it is tested again inside the hybrid. The others are scheduled in the [research plan](https://claude.ai/artifact/1mSPC2pU4oifeCc1Baoxtv), which runs them on a made-up world, has a model agent stand in for the owner in Hypotheses 1 and 2, and adds a reader study for Hypothesis 3. The failure conditions above are written in words. Experiment 2b set no pass mark in advance; later protocols will set one before they run.

## Related work and sources

A quick search found four pieces of work close to these ideas. The three papers are single-author arXiv preprints, each on one benchmark.

| Work | What it did | How it relates |
| --- | --- | --- |
| [Bounded Semantic Planning and Deterministic Compilation](https://arxiv.org/pdf/2608.16663), Yi Ai, 2026 | The model picks among governed options and code builds the SQL. On 38 insurance questions, the set left after six were removed after the fact, 37 were right on all three runs against 21 for direct SQL generation. The direct baseline also lacked the governed knowledge and a way to refuse, so the comparison does not isolate compilation | It names a less constrained fallback as an option, which it did not evaluate. The hybrid design here is one such fallback |
| [Business Truth, not SQL Accuracy](https://arxiv.org/pdf/2608.09254), Morris Lee, August 2026 | A 7B model inside fixed rules that answers, asks, abstains or refuses. On 80 synthetic test tasks its Business Truth Rate was 0.537 against 0.300 for a direct-prompted 32B baseline. The author reports that the test split had been seen before the run, and that the gain is no longer clear (its interval reaches zero) when the tasks are resampled by template family | Source of the rule to ask which metric is meant when the question does not settle it. The paper's test split never exercised that rule (its section 3.5) |
| [Which Part of the Context Layer Does the Work?](https://arxiv.org/pdf/2609.22259), Qing Ye, September 2026 | Separated written business meaning from the tooling that delivers it, on one payments benchmark. The written meaning gave most of the gain, and delivered through tools it scored higher, on all four models, than the same content placed directly in the prompt | Supports writing the meaning down for the exploration lane, and suggests delivering it through a lookup tool rather than the prompt. The gain was confined to the contract's domain |
| [Semantic Layer vs. Text-to-SQL](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), dbt Labs, April 2026 | Vendor benchmark on 11 questions, 20 runs each. Its text-to-SQL arm got the schema, not equivalent notes | Recommends the semantic layer where accuracy is critical, and text-to-SQL for one-off analysis or small data; for exploration it suggests trying the layer first |

That quick search did not find the part labels of Hypothesis 3, the anchors of Hypothesis 4, the compiler of Hypothesis 5 or the change sorting of Hypothesis 6. A fuller literature search on 13 December 2026 (38 entries, in the project file `Governed_NLQ_related_work_2026-12-13.md`) was aimed at the comparison of notes and a semantic layer. It found no published controlled comparison that holds the knowledge fixed, though four studies come close. It did find work next to two hypotheses: [GROUND](https://arxiv.org/abs/2608.26157), a framework that checks model-written SQL against governed definitions, including row-level security, next to Hypothesis 5; and [Zhu and colleagues](https://arxiv.org/abs/2610.41090), on checking SQL again after a business definition changes, next to Hypothesis 6. The search agent read both only in part. None of this proves the hypotheses are new.

One product page and one LinkedIn post are linked under Hypothesis 1. MotherDuck's post "AI Writes the Semantic Layer" (20 August 2026) could not be opened when this document was first written. It has since been read in full and is covered in the [research document](https://claude.ai/artifact/4mCj3jMsnewY5gsGhMdKTz).

Fact check, 13 December 2026: a script matched every sourced number in the claims extract to its source. A separate Claude agent acting as reviewer, which had not seen the drafting, checked each claim against the sources by hand, including the numbers the script does not cover, in four rounds (a full review and three rechecks). Design figures in the hypotheses, such as "five times" or "20 rules", are proposals, not results. All findings marked wrong were fixed. Four items could not be checked: what the LinkedIn post says, and three claims about this document's history (the first version, the first quick search, and MotherDuck being unreadable at first).
