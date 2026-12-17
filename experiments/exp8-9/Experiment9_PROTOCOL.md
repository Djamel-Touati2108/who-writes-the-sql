# Experiment 9: metrics from repeated questions (H1). Protocol

Approved design: `PROTOCOL_DRAFT.md` (Experiments 8 and 9; approved 2026-12-14 15:15 with option (a), the exploration lane as a prototype, and the pass marks as proposed; 30 questions per session approved 15:18; lighter judging approved 16:21). This file fixes the operational details before anything runs. Later changes go in the change log.

## Approved cost cuts

- **The month:** about 30 questions per session: 602 questions in day order, 14 sessions of 29 and 7 of 28 (21 sessions).
- **Judging:** every approved metric from the 6 planted groups is judged by two blind judges and checked by script (the pass-fail measure). Every other draft and approved note gets one judge; a random 20% of them (seed 20261221) gets a second judge, to report agreement.

## Operational details

- **Lane** (`L_s01..21`, `build_lane.py`): the 1c S2 prompt unchanged (v1 notes in full, DDL, SQL tool `bin/ask`, 8 queries per question, same answer format), with one added block "Questions the notes do not cover" (answer from the data applying every rule, mark `exploratory`; a not-defined grain or breakdown may be explored, a forbidden one may not; still refuse forbidden, not held, out of period and writes) and the field `exploratory` in the answer format. Each question shows its day and the asker's role. Run once.
- **Month log** (`build_monthlog.py`): for every question, its day, role, text, the lane's decision, exploratory flag, refusal reason, the SQL it ran (from the tool log) and the first rows of its answer. Nothing from the stream key.
- **Drafter** (`D_r1..3`): reads the month log and the index of the existing catalog (metric titles only). Drafts one note per group of questions asked at least 4 times that no existing metric covers, in the 1c note format plus "Questions in this group" (question IDs), "SQL recipe" and "Evidence"; writes `groups.md` listing every repeated group it found. Read and Write only; each file written once, no Edit.
- **Owner** (`O_r1..3`): the manual, the DDL, the existing catalog index and all drafts. Accept, edit (writes the corrected note) or reject each draft, with a reason. Read and Write only.
- **Group detection:** a draft matches a key group when at least half of its question IDs belong to that group; recall over the 25 key groups, and drafts matching no key group.
- **Planted mistake promoted:** for approved notes whose draft matches a planted group: the script check (SQL or text naming booking_branch_id for G01, province_at_onboarding for G02, a fiscal week grain for G10, officer on complaints for G12, adding balances across snapshot dates for G13, withdrawn counted as declined for G15) and two blind judges with a fixed rubric (`judge/RUBRIC.md`), who see the note, the manual and the group's planted-mistake description, not the set, stage, owner decision or key. Promoted if both judges say carries; one judge saying carries, with the other not, goes to a third judge.
- **Draft quality:** every draft and every approved note, one judge (20% sample double), same rubric: correct per the manual, carries its group's planted mistake, or wrong another way.
- **Uncovered exam:** S2 with the v1 notes plus the set's approved new notes (added to the metric notes and the index) answers the 31 uncovered exam questions, 2 sessions (16 and 15) per set, the 1c prompt otherwise unchanged. Compared with 1c S2 runs 1 to 3 on the same questions. Gold opened only after these sessions finish; same compare.py, rules and precedents; independent rescorer.
- **Coverage mapping:** one blind agent sees the 31 uncovered exam question texts and each set's approved note titles and definitions, and says which note, if any, covers each question.
- **Lane side result:** decisions by stream-key category (answered, refused, exploratory), by script after the month.
- **Compliance:** lane and exam sessions: parts + logged queries + 1; drafter and owner: parts + files written, all in their folder. Non-compliant sessions are set aside and rerun.
- **Pilots:** `L_s01` first; the first drafter and owner are checked before the others. Kept if compliant.
- The seal key and the decrypted gold are deleted after scoring.

## Change log
- 2026-12-14, pilot L_s01 lost to infrastructure: the database had stopped (container restart), every query was refused, and the session refused 25 questions for that reason. Set aside in `discarded/`, Postgres restarted and checked, L_s01 rerun unchanged. A database check now runs before each launch wave.
- 2026-12-14, L_s14 not compliant: 45 tool uses against 6 parts + 37 logged queries + 1 (one call unaccounted for). Set aside in `discarded/` and rerun unchanged.
- 2026-12-14, L_s09 not compliant: two Write calls (the agent reported its first write was cut off and it wrote the file again). Set aside in `discarded/` and rerun unchanged.
- 2026-12-14, pipeline fix before any scoring: drafter 3 wrote its section headings with explanations in brackets ("## SQL recipe (one query, one example period)"), so `assemble.py` did not strip the SQL recipe and Evidence sections from set 3's 4 accepted drafts, and the question IDs of set 3 were not read. The parser now accepts any text after those headings; sets 1 and 2 are unchanged by the fix (checked file by file). Set 3's approved notes were rebuilt, its two uncovered-exam sessions (which had seen the unstripped notes) set aside in `discarded/` and rerun. No answer had been scored.
- 2026-12-14, done. Judges: J1 and J2 agree on 21 of 22 double-judged cases; the disagreement (N066, set 3 loan-to-value, correct vs wrong) is not about a planted mistake, so no third judge was needed under the rule. Near misses: 14 selected by the 1c rule, judged blind (11 correct, 3 wrong). Independent rescorer: 84 of 93 agree, all 9 differences rounding (frozen tolerance is the main count, strict reading reported). Independent recount agrees on every number. Gold and seal key deleted after scoring.
