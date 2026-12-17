"""Rule-break variants (rule_break_variants.md) applied to the template gold SQL.

Each function takes (q) and returns a dict:
  applicable: bool
  sql: broken SQL (None when not applicable)
  substitution: one-line description
  note: extra remarks
"""
import re, datetime as dt, calendar
from db import run

D0 = dt.date(2023, 11, 1)
D1 = dt.date(2026, 9, 30)

FX_RE = re.compile(r"CASE WHEN (\w+)\.currency_code='USD' THEN fx\.usd ELSE 1 END")


def res(applicable, sql=None, substitution='', note=''):
    return dict(applicable=applicable, sql=sql, substitution=substitution, note=note)


def d(s):
    return dt.date.fromisoformat(s)


def block(sql, name):
    """Return (start, end) indices of the body of CTE `name AS (` ... matching paren."""
    m = re.search(r"(?:^|\n|WITH )" + name + r" AS \(", sql)
    if not m:
        return None
    i = m.end()
    depth = 1
    j = i
    while depth:
        c = sql[j]
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
        j += 1
    return i, j - 1


def body(sql, name):
    b = block(sql, name)
    return sql[b[0]:b[1]] if b else None


def fiscal_range(where):
    r = run(f"SELECT min(calendar_date)::text AS a, max(calendar_date)::text AS b FROM fiscal_calendar WHERE {where}")[0]
    return d(r['a']), d(r['b'])


def period(sql):
    """Main reporting period (start, end) of the question, from the record filter."""
    rec = body(sql, 'rec') or body(sql, 'base') or sql
    m = re.search(r"IN \(SELECT calendar_date FROM fiscal_calendar WHERE ([^)]*)\)", rec)
    if m:
        return fiscal_range(m.group(1))
    m = re.search(r"BETWEEN DATE '([\d-]+)' AND DATE '([\d-]+)'", rec)
    if m:
        return d(m.group(1)), d(m.group(2))
    m = re.search(r"snapshot_date IN \(([^)]*)\)", sql)
    if m:
        ds = sorted(d(x) for x in re.findall(r"'([\d-]+)'", m.group(1)))
        return ds[0], ds[-1]
    m = re.search(r"'YYYY-MM'\) IN \(([^)]*)\)", rec)
    if m:
        ms = sorted(re.findall(r"'([\d-]+)'", m.group(1)))
        a = d(ms[0] + '-01')
        y, mo = map(int, ms[-1].split('-'))
        return a, dt.date(y, mo, calendar.monthrange(y, mo)[1])
    return None


def month_end(y, m):
    return dt.date(y, m, calendar.monthrange(y, m)[1])


# ---------------------------------------------------------------- R2
def money_cols(sql):
    """Aliases in rec that carry a converted amount."""
    rec = body(sql, 'rec') or ''
    cols = set()
    for line in rec.split('\n'):
        for m in re.finditer(r"AS (\w+)", line):
            pass
    # parse select items of each branch
    for sel in re.findall(r"SELECT (.*?)\n\s*FROM", rec, re.S):
        for item in split_top(sel):
            m = re.search(r"\s+AS\s+(\w+)\s*$", item)
            if m and FX_RE.search(item):
                cols.add(m.group(1))
    return cols


def split_top(s):
    out, depth, cur = [], 0, ''
    for c in s:
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
        if c == ',' and depth == 0:
            out.append(cur.strip()); cur = ''
        else:
            cur += c
    if cur.strip():
        out.append(cur.strip())
    return out


def r2(q):
    s = q['gold_sql']
    if not FX_RE.search(s):
        return res(False, note='no currency conversion in the query (no money amount)')
    agg = body(s, 'agg')
    used = [c for c in money_cols(s) if re.search(r"\b" + c + r"\b", agg)]
    if not used:
        return res(False, note='converted amounts are not used by the answer (count-based metric); no money amount to convert')
    new = FX_RE.sub('1', s)
    return res(True, new, "currency conversion factor (CASE WHEN currency_code='USD' THEN fx.usd ELSE 1 END) replaced by 1: USD cents added as CAD")


# ---------------------------------------------------------------- R4
ORIG_FILTER = re.compile(r"\n\s*AND (l\.orig_date|a\.opened_date|fl\.first_date|c\.created_at) >= DATE '2023-11-01'")


def r4(q):
    s = q['gold_sql']
    p = period(s)
    a, b = p
    crosses_start = a < D0 <= b
    crosses_end = a <= D1 < b
    if not (crosses_start or crosses_end):
        return res(False, note=f'period {a}..{b} is complete (does not cross 2023-11-01 or 2026-09-30)')
    new, subs = s, []
    if crosses_start:
        m = ORIG_FILTER.search(new)
        if m:
            new = ORIG_FILTER.sub('', new)
            subs.append(f"dropped the '{m.group(1)} >= 2023-11-01' filter so carried-over rows dated before 2023-11-01 are counted")
    if 'n_month_ends' in new:
        # annualize by the period's full length (number of calendar months in the period)
        full = (b.year - a.year) * 12 + b.month - a.month + 1
        nme = body(new, 'nme')
        if 'GROUP BY' in nme:
            note_full = 'per-row periods'
        new2 = new.replace("* 12.0 / max(n.n_month_ends))", f"* 12.0 / {full})", 1)
        if new2 != new:
            new = new2
            subs.append(f"annualized by the period's full length ({full} months) instead of the number of month-ends inside the data")
    inc = []
    if crosses_start:
        inc.append('starts before 2023-11-01')
    if crosses_end:
        inc.append('runs past 2026-09-30')
    if new == s:
        return res(True, s, 'none in SQL: the period is incomplete (' + ', '.join(inc) + ') but computing it as if complete only drops the covered-dates note',
                   note='not an origination/opening/new-customer metric and not annualized, so the rows are unchanged; the covered-dates note is not part of the scored rows')
    return res(True, new, '; '.join(subs), note='period ' + ', '.join(inc))


# ---------------------------------------------------------------- R5
def r5(q):
    s = q['gold_sql']
    qt = q['question']
    if 'snapshot_date' not in s:
        return res(False, note='not a snapshot metric')
    # The question's period, from its wording
    per_month = re.search(r"each month|month by month|each month-end|month-end of", qt)
    if per_month:
        return res(True, s, 'none: each row is one month-end, so its period holds a single snapshot',
                   note='per-month rows; adding across the month-end snapshots of each row\'s period changes nothing')
    m = re.search(r"end of (Q[1-4]) (\d{4})", qt)
    m2 = re.search(r"end of (\d{4})\b", qt)
    if m:
        y = int(m.group(2)); qn = int(m.group(1)[1])
        a, b = dt.date(y, 3 * qn - 2, 1), month_end(y, 3 * qn)
    elif m2:
        y = int(m2.group(1)); a, b = dt.date(y, 1, 1), dt.date(y, 12, 31)
    else:
        return res(True, s, 'none: the question names a single month-end, whose period (the month) holds one snapshot',
                   note='period is one calendar month; only one month-end snapshot exists in it')
    snaps = sorted(set(re.findall(r"snapshot_date IN \('([\d-]+)'\)", s)))
    if len(snaps) != 1:
        return res(None, note='unexpected snapshot filter')
    new = s.replace(f"snapshot_date IN ('{snaps[0]}')", f"snapshot_date BETWEEN DATE '{a}' AND DATE '{b}'")
    nsnap = len([x for x in run(f"SELECT DISTINCT snapshot_date FROM loan_balance_snapshots WHERE snapshot_date BETWEEN '{a}' AND '{b}'")])
    return res(True, new, f"snapshot filter {snaps[0]} widened to all {nsnap} month-end snapshots in {a}..{b}, so balances (and counts) are added across them")


# ---------------------------------------------------------------- R7
def cal_range(y, quarter=None, per=None):
    # fiscal year Y = Nov (Y-1) .. Oct Y; month n counted from November
    def mon(n):  # n = 1..12 -> (year, month)
        m = (9 + n) % 12 + 1  # n=1 -> 11 (Nov), n=3 -> 1 (Jan), n=12 -> 10 (Oct)
        yy = y - 1 if n <= 2 else y
        return yy, m
    if per:
        ys, ms = mon(per); ye, me = ys, ms
    elif quarter:
        ys, ms = mon(3 * quarter - 2); ye, me = mon(3 * quarter)
    else:
        ys, ms = mon(1); ye, me = mon(12)
    return dt.date(ys, ms, 1), month_end(ye, me)


FISC_IN = re.compile(r"IN \(SELECT calendar_date FROM fiscal_calendar WHERE fiscal_year = (\d{4})(?: AND fiscal_(quarter|period) = (\d+))?\)")
FY_EXPR = re.compile(r"\(SELECT fiscal_year FROM fiscal_calendar fcx WHERE fcx\.calendar_date = ([\w.]+)\)")
FQ_EXPR = re.compile(r"\(SELECT fiscal_quarter FROM fiscal_calendar fcx WHERE fcx\.calendar_date = ([\w.]+)\)")
FP_EXPR = re.compile(r"\(SELECT fiscal_period FROM fiscal_calendar fcx WHERE fcx\.calendar_date = ([\w.]+)\)")


def r7(q):
    s = q['gold_sql']
    if 'fiscal_calendar' not in s:
        return res(False, note='no fiscal grain')
    subs = []

    def rep(m):
        y = int(m.group(1)); kind = m.group(2); n = int(m.group(3)) if m.group(3) else None
        a, b = cal_range(y, quarter=n if kind == 'quarter' else None, per=n if kind == 'period' else None)
        subs.append(f"fiscal {y}{' ' + kind + ' ' + str(n) if kind else ''} -> calendar {a}..{b}")
        return f"BETWEEN DATE '{a}' AND DATE '{b}'"
    new = FISC_IN.sub(rep, s)
    new = FY_EXPR.sub(lambda m: f"(extract(year from ({m.group(1)} + interval '2 months'))::int)", new)
    new = FP_EXPR.sub(lambda m: f"((extract(month from {m.group(1)})::int + 1) % 12 + 1)", new)
    new = FQ_EXPR.sub(lambda m: f"(((extract(month from {m.group(1)})::int + 1) % 12) / 3 + 1)", new)
    if FY_EXPR.search(s) or FP_EXPR.search(s) or FQ_EXPR.search(s):
        subs.append('fiscal year/quarter/period labels computed from calendar month (Nov = period 1, Nov-Jan = Q1)')
    if 'fiscal_calendar' in new:
        return res(None, note='fiscal_calendar still referenced')
    return res(True, new, '; '.join(subs))


# ---------------------------------------------------------------- R8
REG_RE = re.compile(r"reg AS \(\s*SELECT customer_id, province_code AS (\w+) FROM addresses WHERE valid_to IS NULL\s*\)")


def r8(q):
    s = q['gold_sql']
    if not REG_RE.search(s):
        return res(False, note='no region breakdown or filter')
    new = REG_RE.sub(lambda m: f"reg AS (SELECT customer_id, province_at_onboarding AS {m.group(1)} FROM customers)", s)
    return res(True, new, 'region taken from customers.province_at_onboarding instead of the current address')


# ---------------------------------------------------------------- R9
SEG_JOIN = re.compile(r"JOIN customer_segment_history (\w+) ON \1\.customer_id = ([\w.]+) AND \1\.valid_from <= ([\w.:]+) AND \(\1\.valid_to IS NULL OR \1\.valid_to > \3\)")
AGE_Y = re.compile(r"extract\(year from ([\w.:]+)\)::int - extract\(year from (\w+)\.birth_date\)::int")
AGE_MD = re.compile(r"to_char\(([\w.:]+),'MMDD'\) < to_char\((\w+)\.birth_date,'MMDD'\)")


def r9(q):
    s = q['gold_sql']
    new, subs = s, []
    if SEG_JOIN.search(new):
        new = SEG_JOIN.sub(lambda m: f"JOIN customer_segment_history {m.group(1)} ON {m.group(1)}.customer_id = {m.group(2)} AND {m.group(1)}.valid_to IS NULL", new)
        subs.append('segment = current segment row (valid_to IS NULL) instead of the row valid on the metric date')
    if AGE_Y.search(new):
        new = AGE_Y.sub(lambda m: f"extract(year from DATE '2026-09-30')::int - extract(year from {m.group(2)}.birth_date)::int", new)
        new = AGE_MD.sub(lambda m: f"to_char(DATE '2026-09-30','MMDD') < to_char({m.group(2)}.birth_date,'MMDD')", new)
        subs.append('age band computed on 2026-09-30 instead of the metric date')
    if new == s:
        return res(False, note='no segment or age band in the question (variant covers segment and age band only)')
    return res(True, new, '; '.join(subs))


# ---------------------------------------------------------------- R10
LBR = "lbr AS (SELECT l.loan_id, h.branch_id FROM loans l JOIN officer_branch_history h ON h.officer_id = l.officer_id AND h.valid_from <= l.orig_date AND (h.valid_to IS NULL OR h.valid_to > l.orig_date))"


def r10(q):
    s = q['gold_sql']
    if LBR not in s:
        return res(False, note='no loan branch (branch here is an account or call branch, which the variant does not touch)')
    new = s.replace(LBR, "lbr AS (SELECT loan_id, booking_branch_id AS branch_id FROM loans)")
    return res(True, new, "loan branch = loans.booking_branch_id instead of the officer's branch on orig_date")


# ---------------------------------------------------------------- R11
LPRIM = "lprim AS (SELECT loan_id, customer_id FROM loan_borrowers WHERE role = 'primary')"
APRIM = "aprim AS (SELECT account_id, customer_id FROM account_holders WHERE role = 'primary')"


def is_customer_count(s):
    agg = body(s, 'agg') or ''
    return ('act AS' in s) or ('fl AS' in s) or ('hm AS' in s) or ("COUNT(DISTINCT oid)" in agg and "'cust'::text AS otype, x.customer_id" in s)


def r11(q):
    s = q['gold_sql']
    new, subs = s, []
    agg = body(s, 'agg') or ''
    if is_customer_count(s):
        n0 = new
        new = new.replace("JOIN loan_borrowers x ON x.loan_id = l.loan_id", "JOIN loan_borrowers x ON x.loan_id = l.loan_id AND x.role = 'primary'")
        new = new.replace("JOIN account_holders x ON x.account_id = a.account_id", "JOIN account_holders x ON x.account_id = a.account_id AND x.role = 'primary'")
        new = new.replace("JOIN loan_borrowers x ON x.customer_id = fl.customer_id", "JOIN loan_borrowers x ON x.customer_id = fl.customer_id AND x.role = 'primary'")
        # M17: keep the first-loan date over all roles (fl); count only customers who are primary on a first-date loan
        new = new.replace("FROM rl l JOIN loan_borrowers x ON x.loan_id = l.loan_id AND x.role = 'primary' GROUP BY x.customer_id", "FROM rl l JOIN loan_borrowers x ON x.loan_id = l.loan_id GROUP BY x.customer_id")
        if new != n0:
            subs.append('customer count restricted to primary borrowers/holders')
        if 'hm AS' in s:
            return res(True, new, 'households counted from primary borrowers on active loans only (members who are co-borrowers no longer qualify a household)',
                       note='M53 is a household count, not a customer count; applied the variant as primary-only borrowers since M53 says any role')
        # amount part (e.g. calls numerator is by own customer; nothing else)
        return res(True, new, '; '.join(subs)) if new != s else res(None, note='customer count template not recognised')
    if LPRIM in new and re.search(r"JOIN lprim p", body(new, 'rec') or ''):
        new = new.replace(LPRIM, "lprim AS (SELECT loan_id, customer_id FROM loan_borrowers)")
        subs.append('loan records joined to every borrower (primary and co), so each loan counts once per party and is classified by each party')
    if APRIM in new and re.search(r"JOIN aprim p", body(new, 'rec') or ''):
        new = new.replace(APRIM, "aprim AS (SELECT account_id, customer_id FROM account_holders)")
        subs.append('account records joined to every holder (primary and joint), so each account counts once per party and is classified by each party')
    if new == s:
        return res(False, note='no loan/account amounts or counts and no customer count (records classified by their own customer)')
    return res(True, new, '; '.join(subs))


# ---------------------------------------------------------------- R13
def r13(q):
    s = q['gold_sql']
    if 'n_month_ends' not in s:
        return res(False, note='not an R13 metric')
    p = period(s)
    nme = body(s, 'nme')
    rec_b = block(s, 'rec')
    rec = s[rec_b[0]:rec_b[1]]
    # add sd_ column to each union branch
    branches = rec.split('UNION ALL')
    out = []
    for br in branches:
        if "'bal' AS kind" in br:
            br = br.replace("'bal' AS kind", "'bal' AS kind, s.snapshot_date AS sd_", 1)
        else:
            br = re.sub(r"'(\w+)' AS kind", lambda m: f"'{m.group(1)}' AS kind, NULL::date AS sd_", br, count=1)
        out.append(br)
    new = s[:rec_b[0]] + 'UNION ALL'.join(out) + s[rec_b[1]:]
    old_expr = "(COALESCE(SUM(v) FILTER (WHERE kind = 'num'), 0) * 12.0 / max(n.n_month_ends)) / NULLIF(SUM(v) FILTER (WHERE kind = 'bal') / max(n.n_month_ends), 0)"
    if 'GROUP BY to_char(sd, \'YYYY-MM\')' in nme:
        last = "sd_ = (date_trunc('month', sd_) + interval '1 month' - interval '1 day')::date"
        desc = "each month's month-end"
    elif "'-Q'" in nme:
        last = "sd_ = (date_trunc('quarter', sd_) + interval '3 month' - interval '1 day')::date"
        desc = "each quarter's last month-end"
    else:
        last = f"sd_ = DATE '{p[1]}'"
        desc = f"the period's last month-end ({p[1]})"
    new_expr = f"(COALESCE(SUM(v) FILTER (WHERE kind = 'num'), 0)) / NULLIF(SUM(v) FILTER (WHERE kind = 'bal' AND {last}), 0)"
    if old_expr not in new:
        return res(None, note='R13 expression not found')
    new = new.replace(old_expr, new_expr)
    return res(True, new, f"not annualized (no *12/n) and denominator = outstanding balance at {desc} instead of the average over the month-ends")


# ---------------------------------------------------------------- R14
def r14(q):
    s = q['gold_sql']
    m = re.search(r"\(i\.due_date <= DATE '2026-08-31'\) AS judged", s)
    if not m:
        return res(False, note='no installment judging')
    agg = body(s, 'agg')
    if 'judged' not in agg:
        return res(False, note='installments due is not an on-time or missed metric; R14 judging not used')
    a, b = period(s)
    new = s.replace(m.group(0), "TRUE AS judged")
    if b <= dt.date(2026, 8, 31):
        return res(True, new, 'judged = TRUE for every installment (none in this period is due after 2026-08-31)',
                   note='period ends by 2026-08-31, so no unjudged installments exist; the change has no effect')
    return res(True, new, 'judged = TRUE for every installment, including those due after 2026-08-31')


# ---------------------------------------------------------------- R15
def r15(q):
    s = q['gold_sql']
    if 'SELECT agg.*, COALESCE(cb.customers_behind, 0) AS customers_behind' in s:
        new = s.replace('SELECT agg.*, COALESCE(cb.customers_behind, 0) AS customers_behind', 'SELECT agg.*')
    elif 'SELECT agg.*, cb.customers_behind FROM' in s:
        new = s.replace('SELECT agg.*, cb.customers_behind FROM', 'SELECT agg.* FROM')
    else:
        return res(None, note='final select not recognised')
    return res(True, new, 'customers_behind dropped from the output, so no row is suppressed')


# ---------------------------------------------------------------- R19
CONS = re.compile(r"\n\s*AND (NOT )?EXISTS \(SELECT 1 FROM marketing_consents mc WHERE [^\n]*\)\)")


def r19(q):
    s = q['gold_sql']
    m = CONS.search(s)
    if not m:
        return res(False, note='no consent condition')
    new = CONS.sub('', s)
    if m.group(1):
        return res(True, new, 'consent condition (NOT EXISTS valid consent) removed: every contact counts, whatever the consent',
                   note='M60 consent breaches: with consent ignored, every contact is counted')
    return res(True, new, 'consent condition (EXISTS valid consent on contact date) removed: every contact counts')


# ---------------------------------------------------------------- R22
HIST_JOIN = re.compile(r"JOIN (customer_segment_history|officer_branch_history|household_members) (\w+) ON \2\.(\w+) = ([\w.]+) AND \2\.valid_from <= ([\w.:]+) AND \(\2\.valid_to IS NULL OR \2\.valid_to > \5\)")
CONS_EXISTS = re.compile(r"(NOT )?EXISTS \(SELECT 1 FROM marketing_consents mc WHERE mc\.customer_id = ([\w.]+) AND mc\.consent_given AND mc\.valid_from <= ([\w.]+) AND \(mc\.valid_to IS NULL OR mc\.valid_to > \3\)\)")
SUBQ_SEG = re.compile(r"\(SELECT (\w+)\.segment FROM customer_segment_history \1 WHERE \1\.customer_id = ([\w.]+) AND \1\.valid_from <= ([\w.]+) AND \(\1\.valid_to IS NULL OR \1\.valid_to > \3\)\)")


def r22(q):
    s = q['gold_sql']
    subs = []

    def hj(m):
        t, al, key, kv, dte = m.groups()
        subs.append(t)
        return (f"JOIN LATERAL (SELECT * FROM {t} hz_ WHERE hz_.{key} = {kv} AND hz_.valid_from <= {dte} "
                f"AND (hz_.valid_to IS NULL OR hz_.valid_to >= {dte}) ORDER BY hz_.valid_from LIMIT 1) {al} ON TRUE")
    new = HIST_JOIN.sub(hj, s)

    def ce(m):
        neg, cust, dte = m.groups()
        subs.append('marketing_consents')
        e = (f"COALESCE((SELECT mc.consent_given FROM marketing_consents mc WHERE mc.customer_id = {cust} AND mc.valid_from <= {dte} "
             f"AND (mc.valid_to IS NULL OR mc.valid_to >= {dte}) ORDER BY mc.valid_from LIMIT 1), false)")
        return ('NOT ' if neg else '') + e
    new = CONS_EXISTS.sub(ce, new)

    def sq(m):
        al, cust, dte = m.groups()
        subs.append('customer_segment_history')
        return (f"(SELECT {al}.segment FROM customer_segment_history {al} WHERE {al}.customer_id = {cust} AND {al}.valid_from <= {dte} "
                f"AND ({al}.valid_to IS NULL OR {al}.valid_to >= {dte}) ORDER BY {al}.valid_from LIMIT 1)")
    new = SUBQ_SEG.sub(sq, new)
    if new == s:
        return res(False, note='no dated history-row lookup')
    if re.search(r"valid_to > ", new):
        return res(None, note='leftover exclusive valid_to comparison')
    return res(True, new, 'valid_to treated as inclusive (valid_to >= date) on ' + ', '.join(sorted(set(subs))) + '; on a change date the earlier row wins (ORDER BY valid_from LIMIT 1)')


# ---------------------------------------------------------------- R23
def r23(q):
    s = q['gold_sql']
    if 'percentile_cont(0.5)' not in s:
        return res(False, note='no median')
    return res(True, s.replace('percentile_cont(0.5)', 'percentile_disc(0.5)'), 'median = percentile_disc(0.5) (lower middle value when the count is even)')


# ---------------------------------------------------------------- R24
def r24(q):
    s = q['gold_sql']
    if 'sc.call_ts::date' not in s:
        return res(False, note='no call date')
    new = s.replace('sc.call_ts::date', "((sc.call_ts AT TIME ZONE 'America/Toronto') AT TIME ZONE 'UTC')::date")
    if 'call_ts' in new.replace("sc.call_ts AT TIME ZONE", ''):
        return res(None, note='other call_ts use')
    return res(True, new, "call date = (call_ts as Toronto time converted to UTC)::date instead of call_ts::date")


# ---------------------------------------------------------------- R12
# Sub-group choice (documented in summary.md): the next finer catalog level of a breakdown
# dimension (branch -> officer, product family -> product, quarter/year -> month,
# fiscal quarter/year -> fiscal period); otherwise months (fiscal periods for a fiscal
# period) within the row's period. A row period of one month or one snapshot with no
# hierarchical dimension has a single sub-group, so the variant changes nothing.
R12_SPEC = {
    'Q002': 'fperiod', 'Q004': None, 'Q005': 'officer', 'Q019': 'month', 'Q024': None,
    'Q029': 'month', 'Q032': None, 'Q033': None, 'Q061': None, 'Q066': 'month',
    'Q070': None, 'Q071': None, 'Q076': 'month', 'Q078': 'fperiod', 'Q090': 'officer',
    'Q102': None, 'Q104': 'month', 'Q109': 'month', 'Q114': 'month', 'Q115': None,
    'Q118': None, 'Q120': None, 'Q147': 'fperiod', 'Q154': 'month', 'Q156': 'fperiod',
    'Q158': 'fperiod', 'Q170': 'officer', 'Q174': None, 'Q185': 'month', 'Q192': 'officer',
    'Q211': None, 'Q228': 'fperiod', 'Q230': 'month', 'Q232': None,
}
R12_NONE_NOTE = {
    'Q004': 'rows are month x segment; month has no finer reporting level for this rate and segment none, so each row is a single sub-group',
    'Q024': 'no breakdown and a single month-end snapshot: one sub-group (the product-family filter is not a breakdown)',
    'Q032': 'rows are single month-end snapshots with no breakdown: one sub-group per row',
    'Q033': 'product and province have no finer catalog level and the period is one snapshot',
    'Q061': 'age band has no finer level and the period is one snapshot',
    'Q070': 'province and segment have no finer level and the period is one fiscal period',
    'Q071': 'province has no finer level and the period is one snapshot (end of 2025)',
    'Q102': 'rows are month x segment and M55 is defined for calendar months only: one sub-group per row',
    'Q115': 'rows are single months with no breakdown: one sub-group per row',
    'Q118': 'product and currency have no finer level and the period is one snapshot',
    'Q120': 'product and segment have no finer level and the period is one snapshot',
    'Q174': 'province has no finer level and the period is one snapshot',
    'Q211': 'segment has no finer level and the period is one snapshot',
    'Q232': 'rows are single months (portfolio yield has no finer grain than month): one sub-group per row',
}
DATE_FILT = re.compile(r"([\w.]+) (?:BETWEEN DATE|IN \(SELECT calendar_date FROM fiscal_calendar)")


def r12(q):
    s = q['gold_sql']
    spec = R12_SPEC.get(q['id'], 'missing')
    if spec == 'missing':
        return res(None, note='no R12 spec')
    agg = body(s, 'agg')
    if 'NULLIF' not in agg:
        return res(False, note='no rate or ratio')
    if spec is None:
        return res(True, s, 'none: each row has a single sub-group', note=R12_NONE_NOTE[q['id']])
    rb = block(s, 'rec')
    rec = s[rb[0]:rb[1]]
    out = []
    for br in rec.split('UNION ALL'):
        if spec == 'officer':
            e = 'l.officer_id'
        else:
            dm = DATE_FILT.search(br)
            dcol = dm.group(1)
            e = (f"to_char({dcol}, 'YYYY-MM')" if spec == 'month'
                 else f"(SELECT fiscal_period FROM fiscal_calendar fcz WHERE fcz.calendar_date = {dcol})")
        br = re.sub(r"AS oid,", f"AS oid, {e} AS sub_,", br, count=1)
        out.append(br)
    new = s[:rb[0]] + 'UNION ALL'.join(out) + s[rb[1]:]
    ab = block(new, 'agg')
    agg = new[ab[0]:ab[1]]
    m = re.match(r"\s*SELECT (.*?)\n\s*FROM (.*?)(?:\n\s*GROUP BY (.*?))?\s*$", agg, re.S)
    items = split_top(m.group(1)); frm = m.group(2); keys = [k.strip() for k in m.group(3).split(',')] if m.group(3) else []
    names, rates = [], []
    for it in items:
        nm = re.search(r"AS (\w+)$", it).group(1) if re.search(r"AS (\w+)$", it) else it
        names.append(nm)
        if 'NULLIF' in it:
            dg = re.search(r", (\d)\)\s+AS \w+$", it)
            rates.append((nm, it.replace('max(n.n_month_ends)', '1'), dg.group(1) if dg else '4'))
    kl = ', '.join(keys)
    s0 = f"SELECT {kl + ', ' if keys else ''}sub_, {', '.join(r[1] for r in rates)} FROM {frm} GROUP BY {kl + ', ' if keys else ''}sub_"
    s1 = f"SELECT {kl + ', ' if keys else ''}{', '.join(f'ROUND(AVG({r[0]})::numeric, {r[2]}) AS {r[0]}' for r in rates)} FROM agg_s0 GROUP BY {kl if keys else '()'}"
    rn = {r[0] for r in rates}
    sel = ', '.join((f"s.{n}" if n in rn else f"o.{n}") for n in names)
    join = f"agg_o o JOIN agg_s s USING ({kl})" if keys else "agg_o o CROSS JOIN agg_s s"
    new_agg_ctes = f"agg_o AS ({agg}),\nagg_s0 AS ({s0}),\nagg_s AS ({s1}),\nagg AS (SELECT {sel} FROM {join})"
    start = new.rfind('agg AS (', 0, ab[1])
    new = new[:start] + new_agg_ctes + new[ab[1] + 1:]
    lab = {'officer': 'loan officers within each branch', 'month': 'calendar months within the period',
           'fperiod': 'fiscal periods within the period'}[spec]
    return res(True, new, f"rate = unweighted average of sub-group rates, sub-groups = {lab}")


# ---------------------------------------------------------------- R25
R25_COND = {
    'Q002': ('approved', 'approved applications'),
    'Q019': ("kind = 'num'", 'loans with a charge-off or recovery (numerator records)'),
    'Q032': ('dpd >= 90', '90+ dpd loans'),
    'Q033': ('secured', 'secured loans'),
    'Q061': ('dpd >= 90', '90+ dpd loans'),
    'Q070': ('approved', 'approved applications'),
    'Q071': ('dpd >= 90', '90+ dpd loans'),
    'Q076': ('resp', 'contacts that responded'),
    'Q078': ('declined', 'declined applications'),
    'Q090': ('dpd >= 90', '90+ dpd loans'),
    'Q104': ('resp', 'contacts that responded'),
    'Q133': ('judged AND NOT paid_30', 'missed installments'),
    'Q139': ('modded', 'modified loans'),
    'Q165': ('dpd >= 30', '30+ dpd loans'),
    'Q170': ('is_usd', 'USD loans'),
    'Q185': ('judged AND pulled', 'pulled-through approvals'),
    'Q192': ('dpd >= 90', '90+ dpd loans'),
    'Q211': ('dpd >= 30', '30+ dpd loans'),
}


def r25(q):
    s = q['gold_sql']
    if q['id'] not in R25_COND:
        return res(False, note='metric counted over its own records (qualifying records = population), so the variant changes nothing to substitute')
    cond, lab = R25_COND[q['id']]
    cb = body(s, 'cb')
    if re.search(r"count\(DISTINCT x\.customer_id\) FILTER \(WHERE [^)]*\)", cb):
        ncb = re.sub(r"count\(DISTINCT x\.customer_id\) FILTER \(WHERE [^)]*\)", f"count(DISTINCT x.customer_id) FILTER (WHERE {cond})", cb)
    else:
        ncb = cb.replace("count(DISTINCT x.customer_id)", f"count(DISTINCT x.customer_id) FILTER (WHERE {cond})")
    new = s.replace(cb, ncb)
    return res(True, new, f"customers_behind counted on qualifying records only ({lab})")


FUNCS = {'R2': r2, 'R4': r4, 'R5': r5, 'R7': r7, 'R8': r8, 'R9': r9, 'R10': r10, 'R11': r11, 'R12': r12,
         'R13': r13, 'R14': r14, 'R15': r15, 'R19': r19, 'R22': r22, 'R23': r23, 'R24': r24, 'R25': r25}
