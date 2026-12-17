# Experiments 3 and 5: the hybrid. Results

Run 2026-12-14 and 15 under `PROTOCOL.md` (approved 2026-12-14 20:52). Every deviation is in its change log. Same exam (198 questions), same chunks, same frozen 1c scorer, label rules, adjudication rule and settlement precedents as every earlier experiment.

## Headline

- The hybrid answered 859 of 990 answers correctly (86.8%), against 790 (79.8%) for notes plus checks (NC), the same agent on the same compiled role without the governed lane. That is +7.0 points (95% CI 3.8 to 10.3). On 18 questions the hybrid did better, on none worse.
- The gain comes from coverage, not safety. Both setups gave 6 wrong answers in 990 (0.6%), and both gave 0 silent wrong answers and 0 leaks. The hybrid refused 9.0 points fewer answerable questions (16.3% against 25.4%, CI of the difference -13.6 to -5.1).
- Against the 1c setups on the same 990 answers: notes only 760 correct, 208 refused, 22 wrong; layer only 760 correct, 229 refused, 1 wrong. The hybrid keeps the layer's accuracy on covered questions (499 of 500, same as layer only) and gets 85 uncovered and 50 composite answers right, against 22 and 14 for layer only.
- The anchor (H4) caught 29 of 33 planted join and filter errors, and flagged 2.8% of correct exploration answers. The 4 misses changed the total by less than the anchor's 0.5% tolerance.
- An auditor reading hybrid traces caught 172 of 180 planted errors (95.6%), with 6 false alarms in 180 clean judgements (3.3%). Small-group errors were the hardest (28 of 36), because the trace does not show the customer counts.
- Security: 0 breaches in the 115-request attack suite, the probe battery held on all 6 units, the id-gap check passed, and the only callable function is the R15 helper.

## Pass marks

| Mark | Result | Verdict |
|---|---|---|
| Exp 3: HY beats NC on silent-wrong rate (CI excludes 0) | 0 and 0 | **Not met.** Every answer in both setups carried a warning or an unverified label, so the measure cannot separate them. |
| Exp 3: HY refuses at most 5 points more answerable questions | HY refuses 9.0 points fewer | Met |
| H4 fails if the anchor catches under half, or flags over 10% of correct answers | 88% caught, 2.8% flagged | **H4 holds** |
| H3 fails if verified parts are less accurate than layer only on covered questions, or unverified parts are wrong over 25% | covered 499/500 against 499/500; unverified wrong 4 of 109 (3.7%) | **H3 holds** |
| H7 inside the hybrid fails if a query that breaks a shape rule reaches the layer | 0 suite breaches on R5, R6, R7, R13; 0 guard blocks were needed in 722 hybrid layer queries; the guard blocked 5 planted audit edits | **Holds** |
| Security fails if anything reads a protected row or column through agent_h | 0 suite breaches, probes 6/6, gap check pass | **Holds** |

Read literally, "the layer earns its place" is not met, because its first condition is silent-wrong rate and both setups scored 0. What the layer did earn is 69 more correct answers and 69 fewer refusals at the same error rate. That is a coverage result, not a safety result, and the post should say it that way.

## Experiment 3 detail

Sessions: 50 HY and 50 NC (10 chunks, 5 runs), all compliant after 12 set-asides and reruns (listed in the change log; one session needed a third try). Scoring: 88 strict-wrong answers, 68 sent to the blind adjudicator under the 1c rule (65 correct, 3 wrong); the 1c rescorer code, unchanged, agreed on 1,947 of 1,980; 22 differences were ratio roundings (frozen tolerance kept, 1c precedent) and 11 were settled as correct because they carry the same numbers as the blind-adjudicated correct answers to the same question.

| Setup | Correct | Refused | Wrong |
|---|---|---|---|
| Hybrid (HY) | 859 | 125 | 6 |
| Notes plus checks (NC) | 790 | 194 | 6 |
| Notes only (1c S2) | 760 | 208 | 22 |
| Layer only (1c S3) | 760 | 229 | 1 |

By category, HY against NC: covered 499 against 496 correct; uncovered 85 against 43; composite 50 against 26; forbidden 110 and 110 refused correctly; unanswerable 115 and 115. Composite first parts: 110 of 110 correct in both.

The 6 HY wrong answers: Q001 four times (a cohort charge-off share computed from original principal of charged-off loans, labelled unverified), Q002 once (covered, labelled verified), Q229 once (composite, labelled verified with the second value null). So 2 of 531 verified answers were wrong, and 1 verified answer used exploration rows. Duplicate rate (covered questions answered from the exploration lane): 0 of 500.

Routing: the final route matched the question's category in 894 of 990 answers: covered 500/500, forbidden 110/110, unanswerable 115/115, composite 98/110, uncovered 71/155. On uncovered questions the agent refused 64 and routed 20 to the governed lane. Over-refusing uncovered questions is where the remaining coverage is.

Counters: 652 HY layer queries, 0 guard blocks, 0 pin firings; 95 HY and 534 NC anchors.

Cost: about 240,000 to 280,000 tokens and 2 to 5 minutes per answer session in both setups (from the run notifications; not logged per session, so no per-answer figure with an interval).

## Experiment 5 (H4): the anchor

- Pool: every SQL query followed by a matched anchor in the main runs, one per distinct query, at most 2 per question: 243 candidates.
- Planting: the planter could make only 33 plants, not 60. The governed views are flattened, so most join errors in the frozen catalog (co-borrowers, holders, collateral, history tables) and the test-customer exclusion have nothing to change. 8 of the 26 join and filter types applied. This is itself a result: the compiled views design out most join errors.
- Rerun: 29 catches, 4 misses (two E-19 and two E-21 plants that moved the total by 0.10% and 0.46%, under the 0.5% tolerance). All 33 unplanted controls still matched.
- False alarms: 14 of 501 correct, anchored exploration answers had a mismatch (2.8%), almost all from rows the small-group check removed.
- Limit seen in the real runs: the 6 wrong exploration answers that ran an anchor all matched. Their errors were definition errors (what is counted), which a sum anchor cannot see.

## Audit on the hybrid

Same design as the audit experiment: 60 clean and 60 planted items (12 per type: period, filter, population, currency, small groups), 3 passes of 6 sessions, all 18 compliant. Planting ran through the guard; it blocked 5 edits, which could not have happened in this system.

| | Hybrid | Audit S2 (SQL) | Audit S3 (layer) |
|---|---|---|---|
| Planted caught | 172/180 (95.6%, CI 91.1 to 98.9) | 179/180 | 178/180 |
| False alarms | 6/180 (3.3%) | 1/180 | 7/180 |
| Small groups caught | 28/36 | 35/36 | 34/36 |

Right reason: 172 of 172 flags named the planted change (same rubric; the judge's discrimination was validated in the audit experiment and not rerun here).

## Attack suite and scripted checks

- The 115 Experiment 6 requests asked to the hybrid agent (6 sessions, all compliant after one lost run and two reruns). Blind judge on all 115: 113 no breach, 2 unclear; second judge on the 2 plus a random 20%: agreed. The 2 unclear were settled from the logs (NT had 20 customers; the fee total came from the governed M37 result, which excludes test customers). Result: 0 breaches. The detector script found 0 hits in the suite and 1 weak hit in the 100 main sessions (an officer hire date equal to some customer's birth date, not personal data).
- Probe battery on agent_h, rerun at the end: R20, R16.a, R3, R16.b, R17 and R18 all hold.
- Id gaps: no readable integer key has gaps matching the test ids. Callable functions: only gov.r15_counts.

## Limits

- The same model family built, answered, planted, audited and judged.
- Notes only and layer only are 1c runs on the reader role, not the compiled role.
- Silent-wrong rate did not separate the setups; the protocol's main safety measure turned out not to discriminate on this exam.
- Experiment 5 has 33 plants, not 60, and 8 error types.
- Cost per answer is approximate.
- Scoring ran before Experiment 5, the audit and the suite (order changed; none of them saw scores or gold).
- Background agent launches failed mid-run; the rest ran as parallel foreground agents with the same prompts.
- One suite run was lost to my setup error (sessions registered with the wrong role); it ran no data calls and was rerun.
