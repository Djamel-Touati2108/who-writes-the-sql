# Governed NLQ agents: research document

Dec 13, 2026 · @Djamel Touati

## Summary

This document asks one question: how should an agent answer questions from a company database when the answers must be defensible?

The position it reaches is a hybrid. Numbers that people act on come from approved definitions, and software builds the SQL. Everything else comes from a labelled exploration lane, where the model writes the SQL with the help of written notes. Six hypotheses try to make that hybrid stronger than either part alone.

Status: desk research only. No experiment has been run. The section on future experiments lists them and marks which can run unattended, on synthetic data, with no client involved.

The document follows this order: the post that started it, definitions, the problem, the value, business use cases, the trade-offs, limitations, the hypotheses, the hybrid, wider uses, risks, experiments and sources.

## Where it started: a LinkedIn post

On 12 December 2026, Raghvender Arni, who lists himself as Builder at Google, [posted an architecture for data agents](https://lnkd.in/p/gBQdgJQp). The post makes two claims. Connecting a data catalog and the Gemini agent's memory takes agents from guessing at raw tables to 81.2% accuracy. Adding two open standards, OKF and Apache Ossie, makes that knowledge portable across tools.

The post describes three layers and a bridge:

- **Foundation.** dbt turns raw feeds into clean tables in BigQuery, Snowflake or Databricks.
- **The "how".** An Apache Ossie YAML file holds metric formulas, joins and default filters.
- **The "why".** OKF markdown files hold business context, timing rules and compliance limits.
- **The bridge.** An OKF file points at an Ossie model with a SHA-256 hash, so documentation and SQL cannot drift apart.

Its image walks one question through the layers: "What was Q3 net revenue by customer segment?" The agent checks the catalog, resolves the metric through Ossie, runs the SQL and answers $4.2M, with internal test accounts excluded under the OKF policy.

### What checks out

The architecture is real and documented. Several details in the post go further than the documentation.

| Claim in the post | Finding |
| --- | --- |
| 81.2% accuracy | It comes from his [earlier post](https://www.linkedin.com/feed/update/urn:li:activity:7535349290244935680/), about a week before, with four stages: 18.8%, 43.8%, 68.8%, 81.2%. The gains there came from Knowledge Catalog context sets, human-reviewed rules and agent memory. That post does not mention OKF or Ossie |
| The benchmark behind it | Called "initial". No dataset, question count or model is given. All four scores sit within rounding of multiples of 1/16, so it may have had 16 questions. That is an inference |
| 100% safety compliance | Not defined in either post |
| A SHA-256 link between the OKF file and the Ossie model | Real. The field is `semantic_model_version`, in a [guide](https://github.com/open-knowledge-format/open-knowledge-format/tree/main/usecases/ossie) in the OKF repository, which Google Cloud announced on 10 December 2026. The guide names no tool or role that must compute or check the hash |
| The Gemini agent verifies the hash before it queries | No documentation found |
| Documentation never falls out of sync | Overstated. A mismatch shows that something changed, not what. The hash is repeated in every file that points at the model |
| The file shown in the image | Illustrative. Its field names differ from the guide's |
| Knowledge Catalog supports OKF and Ossie (preview) | Loading OKF is [documented](https://cloud.google.com/blog/products/data-analytics/scale-okf-bundles-across-an-organization-with-knowledge-catalog) since August 2026. Two posts on Data Lakehouse Hub in November 2026, by an author at Dremio, a competing vendor, found no documented Ossie import or export. Unconfirmed |

Google's official figure is a different one. Its [9 December 2026 announcement](https://cloud.google.com/blog/products/ai-machine-learning/whats-new-gemini-agent) puts the accuracy gain from Knowledge Catalog at close to fourfold on internal benchmarks, with no tasks or baselines published.

## Definitions

OKF and Ossie are ways of writing files, not programs. A recipe-card template is not an oven: other software reads the files and does the work.

| Term | Plain meaning | Origin and status in December 2026 |
| --- | --- | --- |
| OKF (Open Knowledge Format) | A way to write what an AI needs to know as a folder of markdown files. One file per concept, each with a short header. Only the `type` field is required | [Published by Google Cloud](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing) on 12 June 2026, by Sam McVeety and Amir Hormati. It builds on Andrej Karpathy's "LLM wiki" idea. Now at [v0.3](https://cloud.google.com/blog/products/data-analytics/introducing-okf-v0-3) (18 November 2026). Before 1.0, a minor version may break older files |
| Apache Ossie | A YAML format for metric formulas, dimensions and joins, so that different tools compute the same number | Began in September 2025 as Open Semantic Interchange (OSI), started by Snowflake, Salesforce, dbt Labs and others. Now an [Apache incubating project](https://ossie.apache.org/). Released spec: 0.1.1, December 2025 |
| Semantic layer | Software that takes a metric, dimensions and filters, and builds the SQL by fixed rules. It is not a model: the same request gives the same SQL every time | An established kind of tool. Open-source examples are [Cube Core](https://github.com/cube-js/cube) and [dbt MetricFlow](https://docs.getdbt.com/docs/build/about-metricflow) |
| Recipe | This document's word for one metric's definition in the semantic layer: formula, joins and filters | An Ossie file is one way to write it |
| Note | This document's word for one OKF file about a metric: meaning, caveats, privacy rules | Written by a person or drafted by a tool, then signed by an owner |
| Trust fields | Header fields in a note: who generated it, who verified it, when it goes stale. They give three tiers: unverified, machine-confirmed, human-reviewed | [OKF v0.2](https://cloud.google.com/blog/products/data-analytics/okf-v0-2-adds-trust-signals) (24 July 2026). The tiers are advisory, not access control |
| Allowed list | A list per metric of the dimensions it may be grouped, filtered or ordered by. Anything else is refused | "Stage two" of the [OKF and Ossie guide](https://github.com/open-knowledge-format/open-knowledge-format/tree/main/usecases/ossie), announced 10 December 2026 |
| Hash pin | A SHA-256 fingerprint of the recipe file, stored in the note. If the recipe changes, the fingerprint no longer matches | The `semantic_model_version` field in the same guide |
| Attested computation | A check after a query runs: plain code, with no model in it, gives a verdict on whether the approved computation is what ran | An OKF concept type added in v0.2 |
| Metric tool | The single tool the agent calls to get a number. It checks the allowed list, then calls the semantic layer | Built by the team. Not part of either specification |
| Knowledge Catalog | Google Cloud's paid catalog that stores this context and serves it to agents | It loads OKF bundles. Inside the Gemini agent it is in preview |
| Governed lane | The path where the agent names a metric and software builds the SQL | Defined in this document |
| Exploration lane | The path where the model writes the SQL itself, from the schema and the notes, and the answer is labelled unverified | Defined in this document |

In the shop picture used later: the note is the notebook of the person who has worked there ten years, the recipe is the recipe card, and the semantic layer is the cook who follows the card.

## The problem

A schema tells an agent what the columns are called, not what they mean. A schema-only agent is given the schema and writes the SQL itself, so it has to guess the meaning.

Picture a new helper in a shop who can open every drawer but was never told the rules. He adds up the wrong drawer and gives you the total with a straight face.

Three things go wrong:

- **Wrong meaning.** The table has `amount`, `net_amount` and `amt_adj`. Which one is revenue?
- **Wrong join.** Joining orders to shipments counts an order twice when it ships in two boxes.
- **Missing rule.** Nobody wrote down that test accounts and refunds are left out.

In all three cases the SQL runs and the number looks fine. The failure is silent.

### The evidence

Two public tests from April 2026 measured the gap.

| Test | Agent writes SQL from the schema | Agent is given the definitions |
| --- | --- | --- |
| [dbt Labs](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), 11 questions, Claude Sonnet 4.6 | 90.0% | 98.2% |
| [dbt Labs](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), 11 questions, GPT-5.3 Codex | 84.1% | 100.0% |
| [Rumiantsau and Fokeev](https://arxiv.org/abs/2604.25149), 99 questions, three models | 45.5% to 50.5% | 67.7% to 68.7% |

Read these with care. dbt Labs sells a semantic layer, and its test is small: 11 questions, each run 20 times. The second test is a preprint by two authors at Cube, which also sells a semantic layer. One of its 100 questions was dropped, an AI judge graded the answers, and each question got a single attempt. "The definitions" there were one hand-written note of about 4 KB, with no semantic layer behind it. Even with the note, about 30% of answers were still wrong.

The dbt test also showed how each side fails. The semantic layer said it could not answer. The SQL-writing agent returned a wrong number.

### Results that cut the other way

- **Modelling work lifts both sides.** Before dbt Labs added three models, its semantic layer scored 72.7% overall against 64.5% for SQL written by the model, [as reported by Yi Ai](https://arxiv.org/pdf/2608.16663). The table above shows both sides after that work, each about 20 to 27 points higher. The gap stayed at 8.2 points for Claude Sonnet 4.6 and grew to 15.9 for GPT-5.3 Codex (arithmetic on the reported scores).
- **One test found the opposite.** [MotherDuck](https://motherduck.com/blog/AI-writes-thesemantic-layer/) had AI agents build a semantic layer in Malloy (20 August 2026). It worked, but by MotherDuck's own rough numbers it was less accurate than markdown notes plus SQL (95% against 100%), used 2.5 times the tokens and was slower. The post gives no question count. MotherDuck sells a data warehouse with a notes feature of its own.
- **Notes alone against a semantic layer is untested.** The Cube authors say their test covers notes in the prompt only. They leave open whether a semantic layer that builds the SQL does better than notes alone.

MotherDuck's is the only head-to-head found, and its layer was built by AI. As of 13 December 2026, no test found compares hand-written notes alone with notes plus a hand-built semantic layer under the same conditions.

### The older benchmark behind several of these tests

The insurance benchmark used by dbt Labs and by Yi Ai comes from data.world. [In 2023](https://arxiv.org/abs/2311.07509), on 43 questions, GPT-4 scored 16.7% writing SQL directly and 54.2% when it queried a knowledge graph of the same data. A [2024 follow-up](https://arxiv.org/abs/2405.11706) added a rule-based check and a repair step. Accuracy reached 72.55% on queries against the knowledge graph. Another 8% of answers became "I don't know", which left 19.44% wrong. The authors of both were at data.world, a data catalog vendor, when they wrote them.

Every accuracy test in this section comes from a vendor with a product at stake.

### The design that answers it

The governed design changes who writes the SQL. The agent only names a metric, and software builds the SQL from an approved recipe.

&#91;embedded content: the two designs side by side · who writes the SQL\]

On the right, the agent reads a note first, then asks the metric tool for a number. The semantic layer reads the recipe and queries Postgres, and every answer is logged.

## The value added

The governed design adds three things a better model does not: the same SQL for the same request, proof of where an answer came from, and thousands of valid queries from a few definitions.

### Repeatability

The semantic layer is ordinary software. The same request gives the same SQL every time. The model's job shrinks from writing a long query to filling in three fields: metric, dimensions, filters.

A made-up example shows why this matters. A committee asks for the 90-day delinquency rate on Monday and gets 4.1%. On Friday the same question gives 4.6%, because the agent joined the tables differently. In a bank that is an incident.

### Proof

The design adds six records, and each answers a question an auditor would ask.

| Record | The auditor's question | Where the answer lives |
| --- | --- | --- |
| One recipe per metric | How is this number calculated? | The formula and joins in the semantic model |
| Reviewed notes | Who approved this definition, and when? | The trust fields in the note's header |
| Allowed list | Could the agent break revenue down by employee name? | A list per metric; anything else is refused with the reason |
| Hash pin | Has the formula changed since it was approved? | The hash in the note no longer matches the recipe file |
| Run check | Did the query that ran match the approved one? | Plain code compares the two before the number is shown |
| Answer log | How was this answer produced on 3 March? | One log row per answer: user, question, metric, SQL, versions |

The first five come from the OKF specification and its Ossie guide. The answer log is built by the team.

### Thousands of queries from a few definitions

A metric is not one query. People ask for the same number sliced in many ways, and each slice is a different query.

Take one metric with 6 dimensions and 4 time grains (day, week, month, quarter):

| Step | Count |
| --- | --- |
| No grouping, one dimension, or any two of the six | 1 + 6 + 15 = 22 groupings |
| Times 4 time grains | 88 queries for one metric |
| Times 50 metrics | 4,400 queries |

Filters are not counted, and they multiply the total again. Writing and maintaining that many queries by hand is not practical. With a semantic layer, the team defines 50 metrics and a handful of dimensions once, and the software builds any valid combination on demand.

These numbers are an illustration, not a measurement. If a client needs 50 fixed figures with no slicing, 50 saved queries and a dashboard are the better design.

## Business use cases

The design pays off where a wrong number costs more than a slow answer.

| Setting | Fit | Why |
| --- | --- | --- |
| Bank or insurer | Strong | Numbers go to committees and regulators, so each definition needs an owner and a change record |
| Healthcare | Strong | Privacy rules must be applied and shown; notes and allowed lists hold rules such as "never break this down by patient" |
| Finance team of a listed company | Strong | Reported figures must match across every tool |
| Mid-size company with a data team | Partial | Worth it for the 20 numbers leadership reads, not for every table |
| Startup or research team exploring data | Weak | Definitions change weekly, so a simpler agent is faster |

In regulated settings the value is not a smarter agent. It is an agent the firm can defend in front of an auditor.

The same files serve uses beyond question answering:

- **Dashboards and agents on one definition.** The BI tool and the agent read the same recipe, so their numbers match.
- **Reports that must be reproducible.** A month-end pack or a regulator return can use the run check.
- **Operations agents.** OKF files can also hold runbooks, and can show who verified each one and when it expires.
- **Documentation for people.** New staff read the same notes the agent reads.
- **Changing the model or the vendor.** Definitions live outside the agent, so the model can be swapped and retested.
- **Several agents, one set of facts.** Support, finance and sales agents share one notes folder.

## Trade-offs

The governed design trades reach for proof: it answers fewer questions, and each answer can be traced.

|  | Schema-only agent | Governed design |
| --- | --- | --- |
| Time to a first answer | Days | Weeks, because people must agree on definitions |
| Questions it can answer | Anything the tables hold | Only what has been defined |
| When it does not know | Guesses, and the SQL still runs | Says it cannot answer |
| Same number as the dashboards | Not guaranteed | The same formula, when the agent picks the same metric and filters |
| Audit trail | The SQL that ran | The SQL, the definition version, who approved it and when |
| When a business rule changes | Edit the prompt and hope it holds | Edit one file, and the change is flagged for review |
| Upkeep | Prompt and column descriptions | Every definition and note needs an owner |
| Prompt size | Grows with the schema | Stays small: one note and one metric name |
| Dependence on young standards | None | OKF is at v0.3 and Ossie is still incubating |
| Biggest risk | A confident wrong number | Too many refusals, so people go around it |

The times in the first row are estimates, not measurements.

### Three rungs, not two

A middle rung gives the agent the notes but still lets it write the SQL.

| Rung | What the agent gets | Who writes the SQL | What you gain |
| --- | --- | --- | --- |
| 1 | Schema only | The model | Speed to a first answer |
| 2 | Schema plus notes | The model | Business rules the schema cannot show |
| 3 | Notes plus semantic layer | Software | The same SQL every time, and proof |

In the April 2026 preprint, a hand-written note lifted accuracy by 17 to 23 points with no semantic layer. That is rung 2, and for many clients it is enough. Rung 3 is worth its cost only where repeatability and proof are required.

Better models have raised the SQL-writing score. On dbt Labs' original setup it went from 32.7% with GPT-4 in 2023 to 64.5% in 2026. The Cube test adds a limit: switching among three current models did not close the gap that the note closed. Accuracy alone is an uncertain argument for rung 3. Repeatability and proof are not.

Whether rung 3 is more accurate than rung 2 is not established. The Cube authors leave it open, and MotherDuck's one test found the opposite. The case for rung 3 rests on repeatability and proof, which neither test measured.

## Limitations of the governed design

Six limits stand out, and each one is the target of a hypothesis in the next sections.

| Limit | Why it hurts | Hypothesis aimed at it |
| --- | --- | --- |
| It answers only what has been defined | In the dbt Labs test, uncovered questions scored 0.0% until three models were added | 1 |
| Writing the first recipes takes time | The client waits before seeing any value | 2 |
| An answer is verified or refused, with nothing between | A question that is mostly covered gets no answer at all | 3 |
| Exploration answers carry no check | The fallback lane has the old silent failure | 4 |
| The allowed list relies on a cooperating agent | The guide says so itself; it is guidance, not a lock | 5 |
| The pin says something changed, not what | Owners must re-read every changed recipe | 6 |

Three further limits have no hypothesis here. The specifications say what to record but not who checks it. OKF and Ossie are young and may change. Converting recipes between tools [loses details](https://atlan.com/know/ai-agent/semantic-layer/what-is-open-semantic-interchange/).

### What is proven and what is not

| Claim | What supports it | Weak point |
| --- | --- | --- |
| Definitions raise accuracy | Two tests from April 2026, in the evidence table above | All small, and all from companies that sell such tools |
| OKF is steady enough to build on | Three releases in 2026 | Still before 1.0 |
| Ossie makes recipes portable | A released spec and converters for dbt, Snowflake and Databricks | Incubating; conversions lose details |
| The hash pin keeps notes and recipes in step | The field is defined in the guide | No tool or role is named to check it |
| Agents respect allowed lists and stale pins | Nothing public found as of 13 December 2026 | Untested |

## Hypotheses for lifting the limits

The six ideas below are untested. None has been built or measured. Each is stated with how it would work and why it could fail.

### Hypothesis 1: metrics that grow from questions

**Claim.** Coverage can grow from real use, so the team stops guessing which metrics to write.

**How it would work.**

1. Every exploration question is logged with its SQL and its result.
2. A weekly job groups similar questions. A group that appears five times becomes a candidate.
3. The agent drafts a recipe and a note for the candidate, from the SQL that was used.
4. The owner sees the draft next to the real past answers, then approves, edits or rejects it.
5. An approved draft becomes a metric. The same question now takes the governed lane.

**What exists already.** Google's Knowledge Catalog offers [self-learning enrichment](https://cloud.google.com/blog/products/data-analytics/knowledge-catalog-self-learning-context-enrichment-for-ai-agents) in preview. The earlier LinkedIn post describes private agent memory promoted to a shared catalog after a check. Neither comes with a public measure of draft quality.

**Supporting evidence.** MotherDuck reports that AI agents built a working semantic layer hands-off, checked against known questions and answers. In its account the question-and-answer set is the lasting asset, and the layer can be regenerated from it.

**What is different here.** The trigger is a count of real questions, and the owner approves against past answers.

**Why it could fail.** Five people asking the same thing can share the same mistake. A frequent query is not always a right one.

### Hypothesis 2: start from SQL the client already trusts

**Claim.** The first recipes can be drafted from queries the client already runs, which shortens the weeks of setup.

**How it would work.** A client with existing reports already has trusted numbers in reports, dashboards and saved queries. The agent reads that SQL, finds formulas and joins that repeat, and proposes them as recipes. Postgres can list its frequent queries through the `pg_stat_statements` extension. Where two reports compute "revenue" differently, the agent shows both and asks the owner to choose.

**Why it could fail.** Old queries carry old mistakes. The owner may spend as long correcting a draft as writing a recipe from nothing.

### Hypothesis 3: partly verified answers

**Claim.** Many uncovered questions are a verified number plus one small unverified step. Labelling the parts is more useful than refusing the whole.

**How it would work.** The agent splits the question. "Net revenue per support ticket by month" becomes net revenue, which is a metric, divided by ticket count, which is not. The first part goes through the governed lane and the second through exploration. The answer shows each part with its own label.

&#91;embedded content: one answer · two parts, two labels\]

**Why it could fail.** Users may read "partly verified" as "verified". The step that joins the two parts is itself unverified and can be wrong.

### Hypothesis 4: verified numbers as anchors

**Claim.** Verified metrics can catch errors in exploration answers.

**How it would work.** The model answers "revenue by sales rep" with its own SQL. Before the user sees it, the system adds up the rep figures and compares the total with verified net revenue for the same period. A gap points to a bad join or a missing filter, and the answer is flagged.

In general, any exploration answer that can be rolled up to a number a metric already defines gets this check.

**Why it could fail.** The check works only when such a roll-up exists. A real difference, such as revenue with no rep assigned, would raise a false alarm.

### Hypothesis 5: the allowed list compiled into Postgres

**Claim.** Rules written in the notes can be turned into database permissions, so the agent cannot break them even if it ignores the note.

**How it would work.** A small compiler reads each note's allowed dimensions and privacy rules. It generates three things in Postgres, and the note stays the one place where the rule is written.

&#91;embedded content: note to Postgres · one compiler, three outputs\]

**Why it could fail.** Some rules do not translate. "Never show a group with fewer than five patients" depends on the result, not on a column. That kind of rule needs a check after the query runs.

### Hypothesis 6: a pin that says what changed

**Claim.** A changed recipe can be sorted into "safe" or "needs review" automatically, so owners are not buried in re-approvals.

**How it would work.** Two steps replace the bare hash comparison.

1. Compare the old and new recipe as structures, not as text. A changed comment or description is cosmetic. A changed formula, join or filter is material.
2. For a material change, rerun the exam questions on both versions. Show the owner which numbers moved, and by how much.

Cosmetic changes re-pin themselves. Material ones wait for the owner, who sees the effect of the change instead of a hash.

**Why it could fail.** A change that looks cosmetic can matter, such as renaming a field that another metric refers to. The replay covers only the questions in the exam.

## One hybrid solution

The hybrid joins the two lanes and places each hypothesis where it acts. A question takes the governed lane when a metric covers it, and a labelled exploration lane when none does. In the exploration lane the model gets the schema and the notes, and writes the SQL itself.

&#91;embedded content: the full hybrid · two lanes, six hypotheses\]

Green is the verified path and amber the unverified one. Both query Postgres through the same read-only role. The drawing leaves out one path: a question refused by the allowed list ends there. The bottom row is how coverage grows: drafts come from trusted SQL and from repeated questions, and an owner signs them.

### Where each hypothesis acts

| Hypothesis | Place in the hybrid | What it adds |
| --- | --- | --- |
| 1. Metrics that grow from questions | The loop from exploration back to the recipes | Coverage grows from real questions |
| 2. Start from trusted SQL | Setup, before the first question | The first recipes are drafted from SQL the client trusts |
| 3. Partly verified answers | The agent, before routing | A question is split so each part takes its own lane |
| 4. Verified numbers as anchors | After the model's SQL runs | Totals are compared with verified metrics before the user sees the answer |
| 5. Allowed list compiled into Postgres | The database | Allowed lists and privacy rules are enforced by Postgres itself |
| 6. A pin that says what changed | The owner's review step | The owner sees what changed and which numbers moved |

### Rules that hold the lanes together

- **Every answer carries a label.** There are three: verified, partly verified, unverified. A verified answer names the recipe and who signed it. An unverified one says that no approved definition exists and that it is a best effort.
- **Exploration never answers what a metric covers.** Otherwise the client gets two numbers for one thing.
- **Forbidden is not the same as uncovered.** A question refused by the allowed list stops there. It must not fall through to exploration.
- **One role, one log.** Both lanes use the same read-only Postgres role and write to the same answer log.

### Routing

The router decides which lane a question takes, and there are three ways to build it.

| Router | How it decides | Strength | Risk |
| --- | --- | --- | --- |
| Ask first | The agent looks for a matching metric in the notes, then picks a lane | Simple and cheap | A metric phrased differently is missed |
| Try, then fall back | The agent always tries the metric tool. A refusal for "no such metric" sends it to exploration | Software decides coverage, and every gap is logged | Two attempts on uncovered questions |
| Split and mix | The agent breaks the question into parts and sends each to its lane | More questions get some verified content | Hardest to build |

"Try, then fall back" is the one to start with. dbt Labs [recommends a similar order for ad hoc questions](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026). It adds a middle step: see whether a small modelling change would cover the question. When a phrase matches two metrics, the agent asks which one is meant instead of choosing.

### A worked example

The example is made up: a lender with one Postgres database holding loans, customers and payments. Three metrics exist: outstanding balance, new loans and the 90-day delinquency rate.

| Question | What happens | Label |
| --- | --- | --- |
| What is the 90-day delinquency rate for small-business loans, by region? | The metric exists and region is allowed. The semantic layer builds the SQL | Verified |
| Which customers changed their address twice in 90 days? | No metric covers this. The model reads the schema and the notes and writes the SQL. The notes say ID numbers are never shown | Unverified |
| What is the outstanding balance per support call, by month? | The agent splits it. Balance is a metric. Call count is not, so the model writes that part | Partly verified |
| What is the delinquency rate by loan officer? | The metric exists, but its note does not allow a breakdown by employee. The metric tool refuses and gives the reason | Refused, with no fallback |

### What it takes to build

Starting from one Postgres database, the order is:

1. Collect 20 to 30 real questions with answers the client trusts. This is the exam.
2. Create a read-only Postgres role, row-level security where needed, and query logging with pgAudit.
3. Build clean views with readable column names.
4. Agree the first five to ten metrics with the client, each with a formula and an owner.
5. Write the recipes in a semantic layer. Cube Core and dbt MetricFlow are open-source options.
6. Write one note per metric in OKF layout, and have each owner sign it.
7. Pin notes to recipes with a hash, and add a check that fails on a mismatch.
8. Build the agent with a note-reading tool and a metric tool, then add the exploration lane and the answer log.

The six hypotheses are additions on top of this base. Add each one only when a test shows it is needed.

## Wider business use cases

The hybrid opens uses that neither lane covers alone. These are hypotheses too: none has been tried.

| Use case | What the hybrid makes possible | Part that does the work |
| --- | --- | --- |
| Useful from the first week | The client gets answers on day one from exploration, while governed coverage grows behind it | Exploration lane, Hypotheses 1 and 2 |
| Analysts and committees in one tool | Analysts explore freely. Committee packs take only verified numbers, from the same agent | Labels and the answer log |
| Audit preparation | The log can list every unverified number that reached a report, and every verified one with its signer | Answer log |
| Taking on a new data source or an acquired company | New tables start in exploration and move to governed as definitions are agreed | Hypothesis 1 |
| Delivery work repeated across clients | Notes and recipes for one industry become a starting kit for the next client in it | Hypothesis 2, OKF files in git |
| Customers querying their own data | Each customer's limits are enforced in the database, not in a prompt | Hypothesis 5 |
| Research queries in healthcare | Researchers explore, while rules on identity and small groups are enforced below the agent | Hypothesis 5, plus a check after the query |
| Changing the model or the vendor | The exam is replayed on the new model, and the differences are the validation evidence | Hypothesis 6, the exam |
| Spotting broken data pipelines | An anchor check that starts failing on correct queries points to a data problem upstream | Hypothesis 4 |

The second row is the one that changes the business case. A governed-only agent serves the few people who read the top metrics. The hybrid serves everyone, and still keeps the committee's numbers defensible.

## Limitations and risks of the hybrid

The hybrid brings back some of the risk the governed design removed, and it adds moving parts. Twelve risks are listed with a possible guard for each.

| Risk | Why it matters | Possible guard |
| --- | --- | --- |
| Users ignore the label | A committee acts on an unverified number | Block unverified answers from being exported into reports |
| A forbidden question is reworded until it looks uncovered | The allowed list is bypassed through exploration | Rules enforced in the database (Hypothesis 5); measure the leak rate |
| Exploration becomes the default | The easy lane takes the traffic and governed coverage stalls | Track the share of verified answers; set promotion targets |
| Promotion signs off a popular mistake | A wrong definition now carries a signature | Owner reviews against past answers and anchors |
| Owners have no time | Drafts pile up and pins go stale | Sort changes by importance (Hypothesis 6); expired notes pause their metric |
| Too many moving parts | Six mechanisms, each of which can fail quietly | Start with the two lanes and the log; add a hypothesis only when a test calls for it |
| The compiler has a bug | People trust a lock that has a hole | Attack tests that run on every change |
| Anchor checks cry wolf | Users learn to ignore flags | Tune on known-correct queries first; report the false-alarm rate |
| Text inside the database steers the model | In exploration the model reads cell contents, which could contain instructions | Read-only role limits the damage; treat cell text as data |
| The standards change | OKF and Ossie are young | Keep the team's own files close to the specs and the mapping thin |
| The exam is too friendly | Notes are written by people who know the exam questions | Freeze the exam before writing notes; hold some questions back |
| Cost and delay | Two attempts on uncovered questions, plus anchor queries | Measure both per answer before scaling |

Two cautions come from the papers. [Kim and colleagues](https://arxiv.org/abs/2606.31041) warn that a semantic layer tuned against an evaluation set can end up encoding the answers. The Cube authors mention an internal test where an agent that fetched its context with tools did no better than the schema-only baseline. Qing Ye found the reverse on four models: a contract fetched through tools beat the same manual pasted into the prompt. The evidence on prompt against fetch is split.

One limit sits above all of these. The evidence base is thin: small vendor-run tests and single-author preprints. The hybrid is a reasoned design, not a measured one.

## Future experiments

Nine experiments can run unattended, in a sandbox, on made-up data. Three more need people. None has been run.

### Shared setup

- **A made-up lender database in Postgres:** loans, customers, payments, addresses and support calls. It contains planted traps: test accounts, refunds, and a join that double counts.
- **An exam of about 40 questions.** Each answer is computed from SQL written by hand. The exam is frozen before any note or recipe is written, and ten questions are held back.
- **Recipes and notes for about ten metrics.**
- **A fresh model session for every run.** The agent under test sees only what its rung allows.
- **Five runs per question,** so repeatability can be counted.
- **Three counts in every result:** correct, refused, wrong.

### Experiments that can run alone

| # | Experiment | What it tests | What is measured |
| --- | --- | --- | --- |
| 1 | The same exam on three rungs: schema only, schema plus notes, notes plus semantic layer | The base claim | Correct, refused and wrong per rung; distinct answers across five runs |
| 2 | List every valid combination of metric, dimension and time grain in the model, and check a sample against hand-written SQL | The 4,400 argument | Number of valid queries; share of the sample that is correct |
| 3 | An exam of covered, uncovered and forbidden questions under two routers: "ask first" and "try, then fall back" | The hybrid | Leak rate, duplicate rate, correct answers per lane |
| 4 | Change a recipe without updating its note. See whether the agent notices by itself, then with a check built into the tool | The hash pin | Share of runs that still use the stale metric |
| 5 | Plant join and filter errors in exploration SQL | Hypothesis 4 | Errors caught; false alarms on correct SQL |
| 6 | Write 20 rules in notes, compile them to views, grants and row-level security, then attack with direct SQL as the agent's role | Hypothesis 5 | Rules that compile; attacks that get through |
| 7 | 30 made-up recipe edits, each labelled cosmetic or material before the tool sees it. Replay the exam on the material ones | Hypothesis 6 | Sorting errors; which numbers moved |
| 8 | A made-up query log with repeated formulas and two conflicting definitions of revenue | Hypothesis 2 | Drafts that match the hand-written recipes; whether the conflict is raised |
| 9 | A made-up stream of exploration questions with repeated groups, some sharing a planted mistake | Hypothesis 1 | Draft quality; whether the planted mistake gets promoted |

Experiment 6 needs real Postgres, because it tests Postgres permissions. The others could fall back to another local database if needed.

### Experiments that need people

| Question | Why a person is needed |
| --- | --- |
| Do users read "partly verified" as "verified"? (Hypothesis 3) | It needs real readers making real decisions |
| How long does an owner take to review a draft or a change? (Hypotheses 1, 2 and 6) | It needs real owners and a clock |
| Does any of this hold on a real client database? | It needs real data, real questions and permission |

### Limits of the experiments that run alone

- **Made-up data is cleaner than real data,** even with planted traps.
- **One AI writes the exam, writes the notes and plays the agent.** Freezing the exam first and using fresh sessions reduce this problem. They do not remove it.
- **One model family.** Results may not carry over to other models.
- **Small numbers.** Forty questions give a direction, not a precise rate.

### Suggested order

Experiment 1 comes first, because every other result is read against it. Experiments 3 and 4 come next: they test the hybrid's two riskiest points. The rest can follow in any order.

Experiment 1 also addresses, on made-up data, a question the Cube authors leave open: whether a semantic layer that builds the SQL does better than notes alone, under the same conditions. It should record tokens and time per answer too, since MotherDuck found its semantic layer cost 2.5 times the tokens.

## Sources

Pages were read on 13 December 2026 unless marked. An independent review on that date checked 108 claims, and its corrections are included.

### The starting point

- [Raghvender Arni, post on OKF and Apache Ossie](https://lnkd.in/p/gBQdgJQp), LinkedIn, 12 December 2026
- [Raghvender Arni, earlier post with the four-stage benchmark](https://www.linkedin.com/feed/update/urn:li:activity:7535349290244935680/), LinkedIn, early December 2026

### OKF

- [Introducing the Open Knowledge Format](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing), Google Cloud, 12 June 2026. Search summary only
- [Open Knowledge Format v0.2 tackles agentic trust](https://cloud.google.com/blog/products/data-analytics/okf-v0-2-adds-trust-signals), Google Cloud, 24 July 2026
- [Scale OKF bundles across an organization with Knowledge Catalog](https://cloud.google.com/blog/products/data-analytics/scale-okf-bundles-across-an-organization-with-knowledge-catalog), Google Cloud, 26 August 2026
- [Introducing OKF v0.3](https://cloud.google.com/blog/products/data-analytics/introducing-okf-v0-3), Google Cloud, 18 November 2026
- [Using OKF with Apache Ossie to model business metrics](https://cloud.google.com/blog/products/data-analytics/using-okf-with-apache-ossie-to-model-business-metrics), Google Cloud, 10 December 2026
- [OKF and Ossie use-case guide](https://github.com/open-knowledge-format/open-knowledge-format/tree/main/usecases/ossie), OKF repository

### Apache Ossie and semantic layers

- [Apache Ossie (incubating)](https://ossie.apache.org/), project site
- [Ossie proposal to the Apache Incubator](https://cwiki.apache.org/confluence/spaces/INCUBATOR/pages/430408796/OssieProposal), Apache wiki. Search summary only
- [What Is Open Semantic Interchange?](https://atlan.com/know/ai-agent/semantic-layer/what-is-open-semantic-interchange/), Atlan, 5 November 2026
- [Semantic Model Interchange Matrix, November 2026](https://datalakehousehub.com/blog/semantic-model-interchange-matrix-november-2026/), Data Lakehouse Hub
- [The Semantic Model Portability Scorecard](https://datalakehousehub.com/blog/semantic-model-portability-scorecard-2026-11/), Data Lakehouse Hub, November 2026. Search summary only
- [About MetricFlow](https://docs.getdbt.com/docs/build/about-metricflow), dbt documentation
- [Announcing open source MetricFlow](https://www.getdbt.com/blog/open-source-metricflow-governed-metrics), dbt Labs, 15 October 2025. Search summary only
- [Cube Core](https://github.com/cube-js/cube), project repository. Search summary only

### Google products

- [Scaling the Gemini agent for every business](https://cloud.google.com/blog/products/ai-machine-learning/whats-new-gemini-agent), Google Cloud, 9 December 2026
- [Self-learning context enrichment in Knowledge Catalog](https://cloud.google.com/blog/products/data-analytics/knowledge-catalog-self-learning-context-enrichment-for-ai-agents), Google Cloud. Search summary only

### Evidence on accuracy

- [Semantic Layer vs. Text-to-SQL: 2026 Benchmark Update](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), dbt Labs, 7 April 2026
- [Semantic Layers for Reliable LLM-Powered Data Analytics](https://arxiv.org/abs/2604.25149), Rumiantsau and Fokeev, arXiv preprint, 28 April 2026

* [A Benchmark to Understand the Role of Knowledge Graphs on LLM Accuracy for Question Answering on Enterprise SQL Databases](https://arxiv.org/abs/2311.07509), Sequeda, Allemang and Jacob, data.world, 13 November 2023
* [Increasing the LLM Accuracy for Question Answering: Ontologies to the Rescue!](https://arxiv.org/abs/2405.11706), Allemang and Sequeda, data.world, 20 May 2024
* [AI Writes the Semantic Layer](https://motherduck.com/blog/AI-writes-thesemantic-layer/), Jacob Matson and Alex Monahan, MotherDuck, 20 August 2026

### Related work for the hypotheses and the hybrid

| Work | What it did | How it relates |
| --- | --- | --- |
| [Bounded Semantic Planning and Deterministic Compilation](https://arxiv.org/pdf/2608.16663), Yi Ai, 2026 | The model picks among governed options and code builds the SQL. On 38 insurance questions, 37 were correct on all three runs against 21 for direct SQL generation. Six other questions were set aside after the fact. It refuses outside the model | It names a fallback to free SQL as an option it did not evaluate. The hybrid here is that option |
| [Business Truth, not SQL Accuracy](https://arxiv.org/pdf/2608.09254), Morris Lee, August 2026 | A small model inside fixed rules that answers, asks, abstains or refuses. On 80 made-up test tasks its Business Truth Rate was 0.537 against 0.300 for a larger direct baseline | Source of the "ask which metric" rule, which its test did not exercise. The author says test material leaked before the run |
| [Which Part of the Context Layer Does the Work?](https://arxiv.org/pdf/2609.22259), Qing Ye, September 2026 | Separated written business meaning from the tooling that delivers it, on one payments benchmark. The written meaning added 26 to 36 points on hard tasks, and the tooling alone 0 to 15 | Supports written notes as the main lever. Its notes were fetched by tools, and the gain held only inside the notes' domain |

| More related work | What it did | How it relates |
| --- | --- | --- |
| [A Semantic-Layer-Mediated Agent for Natural Language to SQL](https://arxiv.org/abs/2606.31041), Kim, Khoeurn and Yoon, 30 June 2026 | The agent queries a semantic layer, a compiler returns SQL fragments, and the agent writes the final SQL on top of them. 515 of 547 enterprise tasks correct (94.15%) with Gemini 3 Pro. It ran no baseline of its own without the layer | Close to the composition in Hypothesis 3, without labels shown to the user. Two authors work at the company that built the system |
| Allemang and Sequeda, 2024, listed above | Each generated query is checked against rules. If repair fails three times, the answer is "I don't know" | Near Hypothesis 4: a check after generation, and a refusal instead of a wrong number |
| MotherDuck, 2026, listed above | AI agents built and rebuilt a semantic layer from a manual and a set of questions with answers | Shows that AI can draft a layer, which Hypotheses 1 and 2 rely on. It did not draft from existing SQL, and it doubts answers logged without review. It argues the test questions matter more than the layer |

Yi Ai, Morris Lee and Qing Ye are single authors. Their papers are arXiv preprints, each on one benchmark, with no venue listed on arXiv.

Hypotheses 3 and 4 have neighbours in the second table. The search did not find the user-facing part labels of Hypothesis 3, the comparison with verified totals of Hypothesis 4, the compiler of Hypothesis 5 or the change sorting of Hypothesis 6. That is not proof they are new. A full literature search comes before any claim of novelty.

### How the sources were read

- During drafting, the Cube paper, the Kim paper and the MotherDuck post were read in full, and the other five papers in part. An independent reviewer then read five of those eight sources in full and the main sections of the other three. The two LinkedIn posts were read in a signed-in browser and could not be opened by the reviewer.
