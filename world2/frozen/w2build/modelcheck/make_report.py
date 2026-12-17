"""Build modelcheck_report.md and probe_rows.csv from results.json."""
import json, csv, collections

R = json.load(open('results.json'))

def fmt(v):
    if v is None: return 'null'
    if v == 'absent': return 'absent'
    v = float(v)
    return f"{v:,.0f}" if v.is_integer() else f"{v:,.4f}"

def grain_txt(r):
    g = r['grain'] or 'single'
    if g in ('fy', 'fq', 'fp'):
        g = {'fy': 'fiscal year', 'fq': 'fiscal quarter', 'fp': 'fiscal period'}[g] + ' ' + ','.join(f"FY{y}" for y in r['fy'])
        return g
    a, b = r['rng']
    return f"{g} {a}" if a == b else f"{g} {a}..{b}"

with open('probe_rows.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['probe', 'metric', 'grain', 'dims', 'filters', 'row_key', 'cube', 'mine', 'status', 'presence',
                'my_r15_customers', 'cube_r15_helper', 'r15_status', 'r15_suppressed'])
    for r in R:
        for y in r['rows']:
            w.writerow([r['id'], r['metric'], grain_txt(r), '+'.join(r['dims']), json.dumps(r['filters']) if r['filters'] else '',
                        '|'.join('' if k is None else str(k) for k in y['key']), y['cube'], y['mine'], y['status'],
                        y.get('presence'), y['n_customers'], y.get('cube_r15'), y.get('r15_status'), y['r15_suppressed']])

rows_total = sum(len(r['rows']) for r in R)
st = collections.Counter(y['status'] for r in R for y in r['rows'])
supp = sum(y['r15_suppressed'] for r in R for y in r['rows'])
probes_ok = sum(1 for r in R if r['match'])
mism_probes = [r for r in R if not r['match']]
supp_mism = sum(1 for r in R for y in r['rows'] if y['status'] == 'MISMATCH' and y['r15_suppressed'])

lines = []
L = lines.append
hrows = [y for r in R for y in r['rows'] if 'cube_r15' in y]
hst = collections.Counter(y['r15_status'] for y in hrows)
helpers = sorted(set(r['helper'] for r in R if r.get('helper')))
pres = collections.Counter(y['presence'] for r in R for y in r['rows'])
L("# Model check, round 2: revised Cube model vs independent SQL")
L("")
L("Round 1 is kept as `modelcheck_report_round1.md` (with `results_round1.json`, `probe_rows_round1.csv`, `meta_round1.json`).")
L("")
L("Checker: independent SQL written from the revised `business_manual.md` (R1 to R25, M01 to M60), `schema.sql` and `value_domains.md` only. "
  "No model YAML, Cube-generated SQL or other agent output was read. `meta.json` was refreshed from `/cubejs-api/v1/meta` (31 cubes). "
  "Cube was queried through `/cubejs-api/v1/load` with the default timezone (UTC); my SQL ran on Postgres `world2` as `w2_reader`.")
L("")
L("Changes to my SQL for round 2, each decided by the revised manual:")
L("")
L("- R25: every metric gets its population as a row filter (M02, M04 to M08, M10, M41, M43: active records; M20 to M25: the decided, approved or withdrawn applications; M32 charge-offs; M33 recoveries; M45 posted credits; M46 posted debits; M58, M59 consented contacts; M60 contacts without consent). M07, M08 and the numerators of M09, M11, M18 stay 0 when nothing qualifies. M26, M30 and M31 keep the rows of their wider population so the R14 and M26 cut-off rows still show null.")
L("- R15: the customers behind a row come from the metric's population, the denominator's population for a ratio (M26 judged approvals, M30 and M31 judged installments, M35 and M39 month-end balances, M48 deposits, M52 active customers, M55 active customers), and the counted customers for a count of customers (M03, M17, M42, M49, M50, M51).")
L("- R13 (every month-end counts, including those where the group has no balance): my formula already did this; no change.")
L("- Age band: explicit whole-years formula with the 29 February birthday on 1 March (gives the same results as Postgres age(), which I used in round 1).")
L("- M17 returning customers, M41 meaning reused, fee currency: my round 1 SQL already followed these readings; no change.")
L("- Member names: M32 `charge_offs`, M33 `recoveries`, M45 `deposit_inflows`, M46 `deposit_outflows` (time dimension `event_date` / `txn_date`).")
L("")
L("Scoring: money within 0.01% relative or $1; counts exactly; percentages within 0.01 points; other numbers (M16, M25, M52, M55) within 0.01% relative. "
  "A row of zeros equals a missing row; null never equals 0 or a missing row. Each probe also runs the metric's `r15_mNN_customers` helper with the same query and compares it, row by row, with my own count of the customers behind the row (exact).")
L("")
L("## Totals")
L("")
L(f"- Probes: {len(R)} (the 220 of round 1, rerun, plus 18 new probes P221 to P238 for R25 and the R15 helpers). All 60 metrics are probed at least twice.")
L(f"- Metric rows compared: {rows_total}. Matching: {st['match'] + st.get('match-zero-vs-norow', 0)} ({st.get('match-zero-vs-norow', 0)} of them are a Cube row of 0 against no row on my side). Mismatching: {st.get('MISMATCH', 0)}.")
L(f"- Probes fully matching: {probes_ok} of {len(R)}.")
L(f"- R15 helpers: {len(helpers)} distinct helpers (every metric's `r15_mNN_customers`) checked on {len(hrows)} rows: {hst['match']} match, {hst.get('MISMATCH', 0)} mismatch.")
L(f"- Rows that R15 would suppress (1 to 9 customers, by my count): {supp} of {rows_total}.")
L(f"- Errors from Cube or SQL: {sum(1 for r in R if r.get('error') or r.get('helper_error'))}.")
L("")
L("## Probe table")
L("")
L("Cube value and my value are the single value for one-row probes. For multi-row probes they show one row, prefixed with its key (the first mismatching row if there is one, else the first row); every row is in `probe_rows.csv`. "
  "\"R15 helper\" is the number of rows where the Cube helper equals my count of customers behind the row. \"R15 sup.\" is the number of rows R15 would leave out.")
L("")
L("| ID | Metric | Grain and range | Dimensions (filters) | Rows | Cube value | My value | Match | R15 helper | R15 sup. | Case |")
L("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for r in R:
    dims = ', '.join(r['dims']) or 'none'
    if r['filters']:
        dims += ' (' + '; '.join(f"{k}={','.join(v)}" for k, v in r['filters'].items()) + ')'
    rows = r['rows']
    if len(rows) == 1 and not rows[0]['key']:
        cv, mv = fmt(rows[0]['cube']), fmt(rows[0]['mine'])
    elif rows:
        shown = next((y for y in rows if y['status'] == 'MISMATCH'), rows[0])
        k = '/'.join(str(x) for x in shown['key'])
        cv, mv = f"{k}: {fmt(shown['cube'])}", f"{k}: {fmt(shown['mine'])}"
    else:
        cv = mv = 'no rows'
    nm = sum(1 for y in rows if y['status'] == 'MISMATCH')
    match = 'yes' if r['match'] else f"NO ({nm} of {len(rows)} rows)"
    hm = sum(1 for y in rows if y.get('r15_status') == 'match')
    ns = sum(1 for y in rows if y['r15_suppressed'])
    L(f"| {r['id']} | {r['metric']} | {grain_txt(r)} | {dims} | {len(rows)} | {cv} | {mv} | {match} | {hm} of {len(rows)} | {ns} | {r['note']} |")
L("")
from report_text import NOTES
open('modelcheck_report.md', 'w').write('\n'.join(lines) + '\n' + NOTES.lstrip('\n'))
