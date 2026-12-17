# How to reproduce the hybrid NLQ experiments

Written 2026-12-14. This guide covers rebuilding the systems from this folder, rescoring the archived answers and rerunning agent sessions.

## Two levels of reproduction

1. **Rescoring is exact.** Every agent answer, query log and score is archived. Running the scorers on the archived answers against the sealed gold gives the same numbers as the results files.
2. **Rerunning agents repeats the method, not the answers.** The sessions ran as Claude Sonnet sub-agents. A rerun gives new answers. They should land near the reported rates, within the bootstrap intervals, but they will not be identical.

## 1. Software

Exact versions are in `VERSIONS.md`:

- Ubuntu 24.04
- PostgreSQL 16.15
- Python 3.13 with numpy, pandas, psycopg2-binary, scipy and sqlglot
- Node 22
- Cube 1.8.40
- OpenSSL 3.0

Postgres runs as an ordinary OS user named `pgrun`.

## 2. Lay out the files

The scripts use absolute paths under `/home/claude`. Put the files there, or change the `BASE`/`B` line at the top of each script.

| From this folder | To |
| --- | --- |
| `world2/frozen/w2build/` | `/home/claude/w2build/` |
| `world2/frozen/world2/` | `/home/claude/world2/` |
| `experiments/exp1-three-rungs/` | `/home/claude/exp1/` |
| `experiments/exp1b-prose-notes/` | `/home/claude/exp1b/` |
| `experiments/exp2-query-count/`, `exp2b-shape-guard/` | `/home/claude/exp2/`, `/home/claude/exp2b/` |
| each `.tar.gz` under `experiments/` | extract in `/home/claude` |

The archives unpack to their own folders: `exp1c`, `exp1c_axes`, `exp4`, `exp6`, `exp7`, `exp8`, `exp9`, `audit`, `exp3` and `exp10`.

For Experiment 3, extract `exp3_build.tar.gz` too. It holds `exp3/secret/pseudonym_salt.txt`, which the hybrid database build needs.

Cross-dependencies:

- Experiment 3 reads `exp6/out/C_r1/compile_v2.sql` and `exp4/pins/compile_recipes.py`.
- Every scorer imports `world2/goldcompare/compare.py`.

## 3. Postgres cluster

```
useradd -m pgrun
mkdir -p /home/claude/exp1/pgdata && chown pgrun /home/claude/exp1/pgdata
su pgrun -c "/usr/lib/postgresql/16/bin/initdb -D /home/claude/exp1/pgdata -U postgres --auth=trust"
mkdir -p /tmp/pglog && chown pgrun /tmp/pglog
su pgrun -c "/usr/lib/postgresql/16/bin/pg_ctl -D /home/claude/exp1/pgdata -l /tmp/pglog/pg.log -o '-p 5433 -k /tmp' start"
```

- Port 5433, socket in `/tmp`, trust access on localhost. Agent roles have no passwords.
- Every launcher (`run.sh preflight`) starts this cluster if it is down.

## 4. Databases

Create the base roles first. The dumps carry the grants but not the roles.

```
psql -h /tmp -p 5433 -U postgres -f roles.sql
```

| Database | How to build it | Used by |
| --- | --- | --- |
| `lender` | `createdb lender; pg_restore -d lender data/lender_db.dump` | Experiments 1, 1b, 2, 2b |
| `world2` | `createdb world2; pg_restore -d world2 world2/frozen/world2_db_freeze.dump` | 1c, 4, 7, 8, 9, audit, 6 suite |
| `world2_tpl` | `createdb -T world2 world2_tpl` | template for the two builds below |
| `world2_c1` (c2, c3) | `exp6/bin/capply` rebuilds the copy from the template and applies a compiler's SQL. Run 1's SQL is `exp6/out/C_r1/compile_v2.sql` | Experiment 6 |
| `world2_h` | `python3 /home/claude/exp3/db/build_hybrid_db.py` | Experiments 3 and 5 |
| `acme` | `python3 /home/claude/exp10/db/load_acme.py` (source data in `exp10/acme_src/`) | Experiment 10 |

**Check that World 2 is the frozen one.** Run:

```
bash /home/claude/w2build/gen/dump_hash.sh
```

The `dump_sha256` line must read `9030f23e2ab7fd7656d39a2dd53ed53ebb42af27c182d9c71f4df96275ce3e92`, the value in `world2/MANIFEST.md`.

The freeze dump file itself has SHA-256 `7d978fc6...`. That matches the manifest and was checked on this laptop on 2026-12-14.

## 5. Cube servers

`node_modules` is not saved. Install it once:

```
cd /home/claude/w2build/model/cube && npm install @cubejs-backend/server@1.8.40 @cubejs-backend/postgres-driver@1.8.40
ln -s /home/claude/w2build/model/cube/node_modules /home/claude/exp10/cube/node_modules
cd /home/claude/exp1/cube && npm ci
```

`exp1/cube` has a lock file, so `npm ci` installs exactly what was used.

| Server | Start | Port | Database |
| --- | --- | --- | --- |
| World 2 | `bash /home/claude/w2build/model/start_cube.sh` | 4001 | `world2` as `w2_reader` |
| ACME | `bash /home/claude/exp10/cube/start_cube.sh` | 4002 | `acme` as `acme_reader` |
| World 1 | `exp2/start_services.sh` | see `.env` | `lender` |

Settings are in each folder's `.env`. The World 2 and ACME servers share Cube Store port 3030, so only one runs at a time. Each start script stops the other.

## 6. Gold

The gold was encrypted (AES-256-CBC, PBKDF2) while the study ran and is now included decrypted:

- World 2 exam gold: `world2/exam/gold/exam/`. The version-1 gold is `exam_final.json` (`find world2/exam/gold/exam -name exam_final.json`).
- Version-2 gold, for Experiment 4: `world2/exam/gold/all/`.
- How the gold was built and checked: `world2/exam/gold/scripts/`.
- ACME gold, for Experiment 10: `experiments/exp10-acme/gold/gold/gold_SECRET.json`.

To check the World 2 gold is the sealed one: `sha256sum` of `exam_final.json` should match the hash in `world2/exam/EXAM_REPORT.md`, and the `.enc` archives should match `world2/MANIFEST.md`. The encrypted archives stay in the repository for that check.

In the commands below, `GOLD/` means the folder that holds `exam_final.json`.

## 7. Rescore (exact)

Each experiment's scorer takes the gold file and an output folder:

```
python3 /home/claude/exp1c/score.py  GOLD/exam_final.json OUT_DIR
python3 /home/claude/exp3/score_exp3.py GOLD/exam_final.json OUT_DIR
python3 /home/claude/exp10/score_exp10.py GOLD_SECRET.json OUT_DIR main   # also: alt, ref
```

These apply the frozen comparison, the label rules, the blind adjudicator's verdicts (`adj/` or `adj_answers/`) and the settled differences (`scores/settled.json`).

The independent rescorers live in each experiment's `rescore/` folder. They were written from `SCORING_RULES.md` alone. Copy the gold beside `rescore.py` and run it.

For the other experiments, each `PROTOCOL.md` names its scorer and inputs, and each `RESULTS.md` lists the numbers to compare against.

## 8. Rerun an agent session

Each experiment has a session list (`sessions.json`) and prompts built by `build_prompts.py` into `prompts/SESSION/part1.md` and onward. Experiments 3 and 10 have a launcher:

```
bash /home/claude/exp3/run.sh preflight     # databases, Cube, pins, disk
bash /home/claude/exp3/run.sh prompt HY_c01_r1
```

1. Give the printed one-line prompt to a fresh agent with file read and shell access. The original runs used Claude Sonnet as a general-purpose sub-agent. The prompt is: "Your only instructions are in the file .../part1.md. Your first tool call must be a Read of that file, with no offset or limit. Then follow its instructions exactly."
2. The agent may only run the experiment's `bin/ask` tool. Every call is logged to `logs/SESSION.jsonl`, and the agent writes `answers/SESSION.json`.
3. Check compliance with `run.sh check SESSION TOOL_USES`, using the agent's tool-use count. A session fails if the count is off or the answer ids do not match the questions. A failed session goes to `discarded/` and is rerun once.
4. Score as in section 7.

## 9. What is not in this folder

- **Running database files** (about 2 to 3 GB each). Rebuild them with section 4.
- **Cube `node_modules`.** Install them with section 5.
- **The agent model itself.** Reruns depend on the model version available at the time.
