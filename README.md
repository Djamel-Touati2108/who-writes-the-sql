# Who writes the SQL?

Notes vs. a semantic layer vs. a hybrid for AI data agents. This repository holds everything behind the study: a synthetic bank, a 198-question exam, the protocols, every agent answer and trace, the scorers and the scores.

The question: when an AI agent answers business questions from a warehouse, should it write the SQL itself from written business rules, or should a semantic layer (here Cube) build the SQL from approved metric definitions? The knowledge is held the same in both setups. Only the form changes.

Write-up: *The Most Dangerous Answer Your AI Data Agent Gives Looks Exactly Like a Right One* (Medium, link to come).

## Headline results

Wrong answers out of 990 per setup (198 questions, 5 runs) on the synthetic bank:

| Setup | Claude Sonnet | Gemini 3.8 Flash |
| --- | ---: | ---: |
| Notes, agent writes SQL | 22 | 135 (107 with no warning) |
| Semantic layer | 1 | 9 |
| Thin notes, agent writes SQL | 709 | 728 |
| Thin notes, semantic layer | 109 | 85 |
| Notes plus checks | 6 | 19 |
| Hybrid (layer first, labelled SQL for the rest) | 6 | 16 |

- The hybrid answered more questions right than notes plus checks: +7.0 points on Claude (interval 3.8 to 10.3) and +3.4 on Gemini (1.7 to 5.5). On Claude the pass mark set beforehand (a lower silent-wrong rate) was not met, because both setups scored 0.
- On a small outside benchmark (ACME insurance, 44 questions) the layer result did not hold on Claude. See `experiments/exp10-acme` and `experiments/exp10g-acme-gemini`.
- Three ideas for cheaper upkeep failed: metric drafts from the query log (Exp 8), metrics promoted from repeated questions (Exp 9) and rules compiled into database permissions (Exp 6).

Each experiment folder has its protocol, written before the run, and a results file that reports the negative findings next to the positive ones.

## What is here

| Folder | Contents |
| --- | --- |
| `world2/` | Harbourline Bank, the synthetic world: specification, design review, generator, business manual, notes, Cube model, checks, the exam and the frozen database dump |
| `experiments/` | One folder per experiment: protocol, results, runs and scores. Large runs are in `.tar.gz` archives |
| `experiments/independent-checker-scripts/` | A second scorer written from the scoring rules alone |
| `data/` | The smaller `lender` database used by Experiments 1, 1b, 2 and 2b |
| `docs/` | The research document, the hypotheses and the research plan (Markdown and PDF) |
| `literature/` | The related-work review (38 works) |
| `REPRODUCE.md` | How to rebuild the databases and Cube servers, rescore the archived answers and rerun a session |
| `VERSIONS.md`, `roles.sql` | Software versions and the base database roles |
| `STATUS.md` | The running status log kept during the study: what was done, how it was checked, where the files are |

Start with `world2/exam/EXAM_REPORT.md` for the exam, then `experiments/exp1c-base/RESULTS.md` for the core comparison.

| Experiment | Folder | Question |
| --- | --- | --- |
| 1, 1b | `exp1-three-rungs`, `exp1b-prose-notes` | First pilot on a small lender database |
| 2, 2b | `exp2-query-count`, `exp2b-shape-guard` | How many queries a layer builds; a guard for forbidden shapes |
| 1c base | `exp1c-base` | Notes vs. layer on the full exam (Claude) |
| 1c axes | `exp1c-axes` | Thin and stale notes |
| 4, 7 | `exp4-version-pin`, `exp7-what-changed` | A SHA-256 pin on metric definitions, and a pin that says what changed |
| Audit | `audit` | Can a fresh auditor catch planted errors in SQL and layer traces? |
| 8, 9 | `exp8-9` | Drafting metrics from logs and repeated questions |
| 6 | `exp6` | Compiling the rules into database permissions, then attacking them |
| 3, 5 | `exp3-5-hybrid` | The hybrid and its anchor check |
| 10, 10-G | `exp10-acme`, `exp10g-acme-gemini` | ACME insurance, on Claude and Gemini |
| 12 | `exp12-world2-gemini` | The headline comparisons repeated on Gemini |

## Reproducing

Rescoring the archived answers against the included gold reproduces every reported number exactly. Rerunning the agents repeats the method, not the answers, because models are not deterministic. Steps are in `REPRODUCE.md`. The stack is Postgres 16.15 and Cube Core 1.8.40.

## What is and is not here

- **The gold answers are included, decrypted.** World 2: `world2/exam/gold/` (`exam/` holds the exam gold, `all/` adds the version-2 gold used by Experiment 4, `scripts/` holds how the gold was built and checked). ACME: `experiments/exp10-acme/gold/`. They were sealed during the study and released once it finished. `exam_final.json` matches the SHA-256 recorded in `world2/exam/EXAM_REPORT.md`, and the encrypted archives match `world2/MANIFEST.md`.
- **LiveSQLBench (Experiment 11)** was downloaded under its owners' terms and never run. None of its data is included.
- **Paper texts** read for the literature review are not included; the review cites each one.
- **API keys** are not included anywhere.

## How the work was done

I designed the study, wrote or approved every protocol before it ran and made each call along the way. Claude agents built the world, ran the Claude sessions and did the scoring. The Gemini sessions ran through a small runner I wrote that gives Gemini the same prompt and the same tools.

## Licence

- Code: MIT (`LICENSE`).
- Documents, the synthetic bank and its data: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
- The ACME insurance data in `experiments/exp10-acme` and `experiments/exp10g-acme-gemini` comes from [datadotworld/cwd-benchmark-data](https://github.com/datadotworld/cwd-benchmark-data) under the Apache License 2.0 (`licenses/APACHE-2.0-acme-data.txt`).

## Citation

Djamel Touati. *Who writes the SQL? Notes, a semantic layer and a hybrid for AI data agents.* 2026. https://github.com/Djamel-Touati2108/who-writes-the-sql
