# Experiment 10: data we did not write (ACME insurance). Protocol draft

Status: draft for Djamel's review, 2026-12-14. Nothing has run. Phase 7 of the research plan.

## Why

Every result so far ran on World 2, a bank we built, with notes, exam and gold we wrote. Experiment 10 asks whether the main results survive on data, questions and business knowledge written by someone else:

1. **The 1c result:** notes only and layer only answer about as many questions right, and the layer gives fewer wrong answers.
2. **The Experiment 3 result:** the hybrid answers more questions right than notes plus checks, at the same error rate.

## The benchmark

- **ACME insurance** (data.world, "Chat with your Data", Apache 2.0): 29 tables of a small insurance company (under 1,000 rows in all), the database schema, 44 question entries with reference SQL and SPARQL, and data.world's insurance ontology with its R2RML mapping (their written business definitions and how they map to the tables).
- Questions are tagged by data.world in four groups: low or high question complexity, low or high schema complexity.
- Already downloaded from GitHub. Nothing is needed from Djamel.
- **dbt's semantic models are not public** (only dbt's harness is, and it needs a dbt Cloud account). So the layer is built here, from the same ontology the notes come from. The business knowledge still comes from data.world, not from us.

## Build (separate hands, as in every experiment)

1. **Database:** the CSVs loaded into Postgres (`acme`), read-only role `acme_reader`. A load check confirms row counts and keys.
2. **Specification:** one agent turns data.world's ontology, R2RML mapping and schema into a business specification: entities, how they join, and the measures the ontology defines. It never sees the questions.
3. **Notes and layer from the spec:** one agent writes the notes (as in World 2), another writes the Cube model and catalog. Neither sees the questions. A script checks that every catalog metric appears in the notes with the same definition.
4. **Layer check:** a checker agent writes SQL from the notes for every catalog metric and compares it with the layer's result. Mismatches are fixed in the model and logged.

## Gold

- The reference SQL from data.world is run on our database. Known issue: some reference answers have defects (fan traps were reported in the literature).
- **Independent gold:** an agent that never sees the reference SQL writes its own SQL for each question from the schema and the question.
- Where the two results agree, that is the gold. Where they differ, a blind adjudicator sees the question, both queries and both results, unlabelled and in balanced order, and picks one or marks the question defective.
- The main score uses the settled gold; a sensitivity result scores against the original reference SQL. Defective questions are reported and left out of the main score.
- Gold results are sealed (encrypted) while agents run, as before.

## Setups

| Setup | What the agent has |
|---|---|
| Notes only (S2) | Notes plus schema, SQL on `acme_reader` |
| Layer only (S3) | Layer catalog plus notes, layer queries only |
| Notes plus checks (NC) | Notes plus schema, SQL, with the anchor and the asked-number check |
| Hybrid (HY) | Router, layer plus SQL lane, anchor, asked-number check, labels |

Same prompt templates, tools, labels and model (Sonnet) as 1c and Experiment 3, adapted only for names. ACME has no privacy or governance rules, so there is no compiled role, no shape guard and no small-group check.

## Sessions

- 44 questions split into 2 chunks of 22; 3 runs per setup.
- 4 setups x 2 chunks x 3 runs = 24 answer sessions. Pilot: chunk 1, run 1 of HY and NC, checked before the rest (counted).
- Compliance as before (tool uses = parts + logged calls + 1); a non-compliant session is set aside and rerun once.

## Scoring (unchanged)

- The frozen compare.py tolerance, 1c outcome rules (correct, wrong, refused), the 1c near-miss adjudication rule and the 1c rescorer code, unchanged.
- Measures per setup, with 95% bootstrap intervals over questions: correct, wrong, refused, silent wrong; for HY also routing and labels.
- Reported by data.world's four complexity groups.

## Pass marks (proposed, for approval)

- **1c result replicates** if layer only gives fewer wrong answers than notes only (interval of the difference excludes 0). It fails to replicate if the interval includes 0 or goes the other way.
- **Experiment 3 coverage result replicates** if HY answers more questions right than NC (interval excludes 0), with a wrong rate no higher than NC's (upper bound of the difference at most 2 points).
- With 44 questions the intervals will be wide; a result that does not separate is reported as "not shown on ACME", not as a failure of the earlier result.

## Cost cuts (none touches the results)

- 3 runs instead of 5. It narrows nothing that 44 questions would not already limit; the main limit is the question count.
- 2 sessions per run instead of 3 (22 questions each, the size 1c used).
- Not rerun on ACME: Experiment 5, the audit, the attack suite and the router test. ACME has no protected data, and those results do not depend on the world.
- Independent rescore by the existing 1c rescorer code, not a new agent.
- Gold check by one agent, plus one adjudicator only for disagreements.

## Size

About 31 sessions: build 4, gold 1 or 2, answers 24, adjudication 1 or 2. Rescoring is code.

## Limits

- ACME is public, so the model may have seen the questions or reference SQL in training.
- The specification, notes and layer are written by agents from data.world's ontology; the knowledge is theirs, the wording is not.
- 44 questions give wide intervals.
- The same model family builds, answers and judges.

## Decisions for Djamel

1. Build the layer from data.world's ontology (no dbt account), as above.
2. 3 runs per setup and 2 sessions per run.
3. Pass marks as proposed.
4. Leave Experiment 5, the audit, the attack suite and the router test out of the ACME rerun.
