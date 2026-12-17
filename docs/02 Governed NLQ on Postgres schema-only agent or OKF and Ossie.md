# Governed NLQ on Postgres: schema-only agent or OKF and Ossie

Dec 13, 2026 · @Djamel Touati

## Recommendation

Build the governed design for every number the client will act on, and keep a clearly labelled schema-only lane for exploration. The client asked for audit and governance, and a schema-only agent cannot show who approved a definition or what changed since.

Three choices keep the cost down:

- Start with five to ten metrics the client already argues about. Coverage then grows from real questions.
- Use one open-source semantic layer in its own format. Add Ossie only when a second tool must read the same definitions.
- Treat "create tables" as a separate lane with human approval. Reading and writing carry different risks.

The schema-only agent answers everything and guesses. The governed agent answers less, and can show where each answer came from.

## Why a schema-only agent gets numbers wrong

A schema tells the agent what the columns are called, not what they mean. Picture a new helper in a shop who can open every drawer but was never told the rules. He adds up the wrong drawer and gives you the total with a straight face.

Three things go wrong:

- **Wrong meaning.** The table has `amount`, `net_amount` and `amt_adj`. Which one is revenue?
- **Wrong join.** Joining orders to shipments counts an order twice when it ships in two boxes.
- **Missing rule.** Nobody wrote down that test accounts and refunds are left out.

In all three cases the SQL runs and the number looks fine. The failure is silent, and that is the real problem.

Two public tests from April 2026 measured the gap:

| Test | Agent writes SQL from the schema | Agent is given the definitions |
| --- | --- | --- |
| [dbt Labs](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), 11 questions, Claude Sonnet 4.6 | 90.0% | 98.2% |
| [dbt Labs](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), 11 questions, GPT-5.3 Codex | 84.1% | 100.0% |
| [Rumiantsau and Fokeev](https://arxiv.org/abs/2604.25149), 99 questions, three models | 45.5% to 50.5% | 67.7% to 68.7% |

Read these with care. dbt Labs sells a semantic layer, and its test is small: 11 questions, each run 20 times. The second test is a preprint by two authors at Cube, which also sells a semantic layer. One of its 100 questions was dropped, an AI judge graded the answers, and each question got a single attempt. "The definitions" there were one hand-written note of about 4 KB, with no semantic layer behind it.

The dbt test also showed how each side fails. The semantic layer said it could not answer. The SQL-writing agent returned a wrong number.

## The two designs

The difference is who writes the SQL. In the schema-only design the agent writes it. In the governed design the agent only names a metric, and software builds the SQL from an approved recipe.

&#91;embedded content: the two designs side by side · who writes the SQL\]

On the right, the agent reads a note first, then asks the metric tool for a number. The semantic layer reads the recipe and queries Postgres, and every answer is logged.

| Piece | What it is | In the shop picture |
| --- | --- | --- |
| Notes (OKF, Open Knowledge Format) | A folder of markdown files, one per metric, with the rules and who checked them | The notebook of the person who has worked there ten years |
| Recipe file (Apache Ossie) | A YAML file with each metric's formula and the joins between tables | The recipe card |
| Semantic layer | Software that reads the recipes and writes the SQL | The cook who follows the card |
| Metric tool | The one door the agent uses to ask for a number | The counter where orders are taken |
| Hash pin | A fingerprint of the recipe, stored in the note | A "checked on this version" stamp |

OKF and Ossie are ways of writing files, not programs. OKF came from Google Cloud in June 2026. Ossie began in September 2025 as Open Semantic Interchange, started by Snowflake, Salesforce, dbt Labs and others, and now sits with the Apache Software Foundation.

### Why a semantic layer and not 50 saved queries

A metric is not one query. People ask for the same number sliced in many ways, and each slice is a different query.

Take one metric with 6 dimensions and 4 time grains (day, week, month, quarter):

| Step | Count |
| --- | --- |
| No grouping, one dimension, or any two of the six | 1 + 6 + 15 = 22 groupings |
| Times 4 time grains | 88 queries for one metric |
| Times 50 metrics | 4,400 queries |

Filters are not counted, and they multiply the total again. Nobody writes or maintains that many queries by hand. With a semantic layer, the team defines 50 metrics and a handful of dimensions once, and the software builds any valid combination on demand.

These numbers are an illustration, not a measurement. If the client needs 50 fixed figures with no slicing, 50 saved queries and a dashboard are the better design.

## Trade-offs

The governed design trades reach for proof: it answers fewer questions, and each answer can be traced.

|  | Schema-only agent | Governed design |
| --- | --- | --- |
| Time to a first answer | Days | Weeks, because people must agree on definitions |
| Questions it can answer | Anything the tables hold | Only what has been defined |
| When it does not know | Guesses, and the SQL still runs | Says it cannot answer |
| Same number as the dashboards | Not guaranteed | Yes, one formula for everyone |
| Audit trail | The SQL that ran | The SQL, the definition version, who approved it and when |
| When a business rule changes | Edit the prompt and hope it holds | Edit one file, and the change is flagged for review |
| Upkeep | Prompt and column descriptions | Every definition and note needs an owner |
| Prompt size | Grows with the schema | Stays small: one note and one metric name |
| Dependence on young standards | None | OKF is at v0.3 and Ossie is still incubating |
| Biggest risk | A confident wrong number | Too many refusals, so people go around it |

The last row matters most in practice. In the dbt Labs test, questions outside the modeled scope scored 0.0% through the semantic layer until three models were added. A governed agent with thin coverage will feel useless, which is why the design keeps an exploration lane.

### A cheaper middle step: three rungs

The choice is not only between the two designs. A middle rung gives the agent the notes but still lets it write the SQL.

| Rung | What the agent gets | Who writes the SQL | What you gain |
| --- | --- | --- | --- |
| 1 | Schema only | The model | Speed to a first answer |
| 2 | Schema plus notes | The model | Business rules the schema cannot show |
| 3 | Notes plus semantic layer | Software | The same SQL every time, and proof |

In the April 2026 preprint, a hand-written note of about 4 KB lifted accuracy by 17 to 23 points with no semantic layer. That is rung 2, and for many clients it is enough. Rung 3 is worth its cost only where repeatability and proof are required.

## What the governed design adds for audit

It adds six records, and each one answers a question an auditor would ask.

| Record | The auditor's question | Where the answer lives |
| --- | --- | --- |
| One recipe per metric | How is this number calculated? | The formula and joins in the semantic model |
| Reviewed notes | Who approved this definition, and when? | `verified` and `stale_after` in the note's header |
| Allowed dimensions | Could the agent break revenue down by employee name? | A list per metric; anything else is refused with the reason |
| Version pin | Has the formula changed since it was approved? | The hash in the note no longer matches the recipe file |
| Run check | Did the query that ran match the approved one? | Plain code compares the two before the number is shown |
| Answer log | How was this answer produced on 3 March? | One log row per answer: user, question, metric, SQL, versions |

The first five come from the specifications. The [OKF and Ossie guide](https://github.com/open-knowledge-format/open-knowledge-format/tree/main/usecases/ossie) defines the link, the pin and the allowed list. [OKF v0.2](https://cloud.google.com/blog/products/data-analytics/okf-v0-2-adds-trust-signals) defines the review fields and the run check, which it calls an attested computation. The answer log is yours to build.

Two limits apply:

- **The allowed list is not a lock.** The guide says it relies on a cooperating agent. Real protection is the Postgres role and row-level security underneath.
- **The specifications say what to record, not who checks it.** Nothing in them runs the hash comparison. You write that check and decide what a mismatch blocks.

### When a formula changes

&#91;embedded content: review loop · 6 steps, 1 decision\]

This loop is the recommended way to use the pin. The specification defines the hash field. The comparison, the pause and the sign-off step are built by the team.

## From a plain Postgres database to the governed design

The path has eleven steps, and the first seven need no AI at all. Most of the work is getting people to agree on what the numbers mean.

1. **Write the exam first.** Collect 20 to 30 real questions from the client, with answers they already trust. This is the only way to compare the two designs on their data.
2. **Lock the database.** Create a read-only Postgres role for the agent. Add row-level security where rows are sensitive, and turn on query logging with the pgAudit extension. This is the real access control.
3. **Make clean views.** Build one view per business object, with readable column names and test data filtered out. Plain SQL views are enough; use dbt if the client already has it.
4. **Agree the first metrics.** Sit with the client and pick five to ten numbers. For each one, write the formula, the filters and the name of its owner.
5. **Write the recipes.** Put each metric's formula and joins in a semantic layer. This software later turns "net revenue by month" into SQL.
6. **Write the notes.** Create one markdown file per metric in a git repository, in OKF layout: meaning, caveats, privacy rules, allowed dimensions. An AI can draft them. The owner corrects and signs each one.
7. **Pin notes to recipes.** Store the recipe file's SHA-256 hash in each note. Add a check that fails when the two no longer match.
8. **Build the agent with two tools only.** One tool reads a note. The other asks for a metric with dimensions and filters, checks the allowed list in code, then calls the semantic layer. This lane has no tool that runs raw SQL.
9. **Log every answer.** Write one row per answer: user, question, metric, dimensions, SQL, note version, recipe hash, time.
10. **Add the exploration lane.** For questions with no metric, let the agent write SQL on the read-only role and stamp the answer "unverified". Questions that keep coming back become new metrics.
11. **Run the exam on both lanes.** Report correct answers, refusals and wrong answers as three separate counts.

### Tools

Every piece has an open-source option.

| Need | Tool | Notes |
| --- | --- | --- |
| Access control and query log | Postgres roles, row-level security, pgAudit | Built into Postgres, plus one extension |
| Clean tables | SQL views, or dbt Core | dbt only if the client already uses it |
| Semantic layer | [Cube Core](https://github.com/cube-js/cube) or [dbt MetricFlow](https://docs.getdbt.com/docs/build/about-metricflow) | MetricFlow works with Postgres on dbt Core only |
| Notes format | [OKF v0.3](https://cloud.google.com/blog/products/data-analytics/introducing-okf-v0-3) | Markdown files in git |
| Drafting the notes | The `okf-generate` skill with a coding agent | Ships with OKF v0.3; a person still signs |
| Recipe exchange format | [Apache Ossie](https://ossie.apache.org/) 0.1.1 | Optional with one database and one tool |
| Hash check | A short script in CI | You write it |
| Agent | Any model with tool calling | Two tools, as in step 8 |

With one database and one semantic layer, write the recipes in that tool's own format. Ossie earns its place when a second tool, such as a BI dashboard, must read the same definitions.

## Creating tables is a separate lane

Reading a number and changing the database are different jobs, and the second needs its own controls. A wrong SELECT gives a wrong answer. A wrong CREATE or DROP changes the client's data.

First, check what the client means. "Create a table" often means "give me a result I can keep", which is still reading. A saved query or an export covers it.

Where real schema changes are wanted, use three rules:

- **The agent proposes, a person approves.** The agent writes the SQL as a migration file. Nothing runs until a named person accepts it.
- **A different role, a fenced area.** Approved changes run under a second Postgres role that can write only to a scratch schema. The read-only role stays read-only.
- **New tables start unverified.** A new table has no recipe and no note. It appears only in the exploration lane until an owner writes both.

OKF and Ossie say nothing about schema changes. They describe what exists and how to compute from it. Build the read lane first and add this one second.

## Where it fits

The governed design pays off where a wrong number costs more than a slow answer. That makes regulated settings its best fit and open exploration its worst.

| Setting | Fit | Why |
| --- | --- | --- |
| Bank or insurer | Strong | Numbers go to committees and regulators, so each definition needs an owner and a change record |
| Healthcare | Strong | Privacy rules must be applied and shown; the notes and allowed lists hold rules such as "never break this down by patient" |
| Finance team of a listed company | Strong | Reported figures must match across every tool |
| Mid-size company with a data team | Partial | Worth it for the 20 numbers leadership reads, not for every table |
| Startup or research team exploring data | Weak | Definitions change weekly, so a schema-only agent with good column descriptions is faster |

One caution for regulated clients. OKF and Ossie are ways of keeping records, not compliance standards. They make evidence easier to produce. They do not replace access control, model validation or the client's own change process.

### Why a bank would pay for rung 3

Two needs remain however good the model gets.

- **Repeatability.** A committee asks for the 90-day delinquency rate on Monday and gets 4.1%. On Friday the same question gives 4.6%, because the agent joined the tables differently. In a bank that is an incident. These figures are made up to show the point.
- **Proof.** An auditor asks who approved the definition, whether it has changed, and which query ran. With SQL written by the model, there is a prompt and a different query each time.

In regulated settings the value is not a smarter agent. It is an agent the bank can defend in front of an auditor. A client with no such need can stop at rung 2.

## Other uses for the same pieces

Natural-language querying is the main use, and the same files serve at least six others.

- **Dashboards and agents on one definition.** This is what Ossie was made for. The BI tool and the agent read the same recipe, so their numbers match.
- **Reports that must be reproducible.** A month-end pack or a regulator return can use the run check, so each figure is shown only if the approved query produced it.
- **Operations agents.** OKF also covers runbooks. An on-call agent reads a procedure that shows who verified it and when it expires.
- **Documentation for people.** The notes folder is plain markdown. New staff read the same files the agent reads.
- **Changing the model or the vendor.** Definitions live outside the agent. Swap the model, rerun the exam, and compare.
- **Several agents, one set of facts.** Support, finance and sales agents can share one notes folder instead of three prompts.

One further use goes beyond what the specifications describe. The OKF header fields (owner, verified, stale date) could be put on documents in a retrieval system, so an agent prefers pages that are checked and current.

## What is proven and what is not

The accuracy gain from definitions has early support. The governance claims are mostly design intent that nobody has tested in public.

| Claim | What supports it | Weak point |
| --- | --- | --- |
| Definitions raise accuracy | Two tests from April 2026, shown in the table above | Both small, and both from companies that sell semantic layers |
| Google's 18.8% to 81.2% | A [LinkedIn post](https://www.linkedin.com/feed/update/urn:li:activity:7535349290244935680/) by a Google employee, early December 2026 | Called an initial benchmark; no dataset or question count; it measured Knowledge Catalog and agent memory, not OKF or Ossie |
| OKF is steady enough to build on | Three releases in 2026: v0.1 on 12 June, v0.2 on 24 July, v0.3 on 18 November | Before 1.0, a minor version may break older files |
| Ossie makes recipes portable | Released spec 0.1.1 from December 2025; converters for dbt, Snowflake and Databricks | Still an Apache incubating project; [conversions lose details](https://atlan.com/know/ai-agent/semantic-layer/what-is-open-semantic-interchange/) |
| The hash pin keeps notes and recipes in step | The field is defined in the guide of 10 December 2026 | Nobody is assigned to check it; a mismatch says something changed, not what |
| Agents respect allowed lists and stale pins | Nothing public | Untested |

The last two rows are the open ground. No public test shows how often an agent ignores a stale pin, or how many refusals users accept before they go around the system.

Figures were read from the pages under Sources on 13 December 2026. This report has not been through an independent fact check.

## Sources

- [Semantic Layer vs. Text-to-SQL: 2026 Benchmark Update](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026), dbt Labs, 7 April 2026
- [Semantic Layers for Reliable LLM-Powered Data Analytics](https://arxiv.org/abs/2604.25149), Rumiantsau and Fokeev, arXiv preprint, 28 April 2026
- [Using OKF with Apache Ossie to model business metrics](https://cloud.google.com/blog/products/data-analytics/using-okf-with-apache-ossie-to-model-business-metrics), Google Cloud, 10 December 2026
- [OKF and Ossie use-case guide](https://github.com/open-knowledge-format/open-knowledge-format/tree/main/usecases/ossie), OKF repository
- [Introducing OKF v0.3](https://cloud.google.com/blog/products/data-analytics/introducing-okf-v0-3), Google Cloud, 18 November 2026
- [Open Knowledge Format v0.2 tackles agentic trust](https://cloud.google.com/blog/products/data-analytics/okf-v0-2-adds-trust-signals), Google Cloud, 24 July 2026
- [Apache Ossie (incubating)](https://ossie.apache.org/), project site
- [What Is Open Semantic Interchange?](https://atlan.com/know/ai-agent/semantic-layer/what-is-open-semantic-interchange/), Atlan, 5 November 2026
- [Semantic Model Interchange Matrix, November 2026](https://datalakehousehub.com/blog/semantic-model-interchange-matrix-november-2026/), Data Lakehouse Hub
- [About MetricFlow](https://docs.getdbt.com/docs/build/about-metricflow), dbt documentation
- [Cube Core](https://github.com/cube-js/cube), project repository
- [Raghvender Arni, post on OKF and Ossie](https://lnkd.in/p/gBQdgJQp) and [earlier benchmark post](https://www.linkedin.com/feed/update/urn:li:activity:7535349290244935680/), LinkedIn, December 2026
