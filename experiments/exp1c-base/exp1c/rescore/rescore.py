#!/usr/bin/env python3
"""Independent rescoring of the exp1c answers against exam_final.json.

Written from SCORING_RULES.md only. Every judgement call is listed in DECISIONS.md.
Usage: python3 rescore.py  (reads and writes files next to this script)
"""
import glob
import json
import math
import os
import re
import unicodedata
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ANS_DIR = os.path.join(os.path.dirname(HERE), 'answers')

# ----------------------------------------------------------------------------
# labels
# ----------------------------------------------------------------------------

def strip_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def squash(s):
    """lower case, accents removed, only letters and digits kept."""
    return re.sub(r'[^a-z0-9]', '', strip_accents(str(s)).lower())


LABELS = defaultdict(dict)  # kind -> code -> (name, city)
with open(os.path.join(HERE, 'labels.psv')) as fh:
    for line in fh:
        line = line.rstrip('\n')
        if not line:
            continue
        parts = line.split('|')
        kind, code, name = parts[0], parts[1], parts[2]
        city = parts[3] if len(parts) > 3 else ''
        LABELS[kind][code] = (name, city)


def entity_norm(kind, v):
    """Map an ID, code, name (or for branches the city / name without the bank
    prefix) to the database code. Returns None when it cannot be resolved."""
    if v is None or isinstance(v, bool):
        return None
    table = LABELS[kind]
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if float(v).is_integer() and str(int(v)) in table:
            return str(int(v))
        return None
    s = str(v).strip()
    if s in table:
        return s
    if s.upper() in table:
        return s.upper()
    sq = squash(s)
    if not sq:
        return None
    # exact name / city / name without bank prefix
    for code, (name, city) in table.items():
        cands = {squash(name)}
        if kind == 'branch':
            cands.add(squash(re.sub(r'^Harbourline\s+', '', name)))
            if city:
                cands.add(squash(city))
        if kind == 'campaign':
            # the name up to any trailing text after ' - ' (one campaign name carries extra text)
            cands.add(squash(name.split(' - ')[0]))
        if kind == 'currency':
            cands.add(squash(name.replace('US ', 'United States ')))
        if kind == 'province':
            if code == 'PE':
                cands.add('pei')
            if code == 'NL':
                cands.add('newfoundland')
        if sq in cands:
            return code
    # a code token inside a longer string, e.g. "101 - Toronto King Street", "ON (Ontario)"
    toks = re.findall(r'[A-Za-z0-9]+', s)
    hits = {t if t in table else t.upper() for t in toks if t in table or (t.upper() in table and t.isupper())}
    if len(hits) == 1:
        return hits.pop()
    # a full name inside a longer string (longest match wins)
    best = None
    for code, (name, city) in table.items():
        variants = [name]
        if kind == 'branch':
            variants.append(re.sub(r'^Harbourline\s+', '', name))
        if kind == 'campaign':
            variants.append(name.split(' - ')[0])
        for var in variants:
            vq = squash(var)
            if vq and vq in sq and (best is None or len(vq) > best[1]):
                best = (code, len(vq))
    if best:
        return best[0]
    return None


MONTHS = {m: i for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}
WEEKDAYS = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']


def month_norm(v):
    if v is None:
        return None
    s = str(v).strip().lower()
    m = re.match(r'^(\d{4})[-/ ]?(\d{1,2})(?:[-/ ]\d{1,2}(?:[t ].*)?)?$', s)
    if m and 1 <= int(m.group(2)) <= 12:
        return '%s-%02d' % (m.group(1), int(m.group(2)))
    m = re.search(r'([a-z]{3})[a-z]*\.?,?\s*(\d{1,2},?\s+)?(\d{4})', s)
    if m and m.group(1) in MONTHS:
        return '%s-%02d' % (m.group(3), MONTHS[m.group(1)])
    m = re.search(r'(\d{4})\s*[-/ ]?\s*([a-z]{3})', s)
    if m and m.group(2) in MONTHS:
        return '%s-%02d' % (m.group(1), MONTHS[m.group(2)])
    return None


def date_norm(v):
    """Day grain: YYYY-MM-DD, or None."""
    if v is None:
        return None
    s = str(v).strip().lower()
    m = re.match(r'^(\d{4})-(\d{1,2})-(\d{1,2})', s)
    if m:
        return '%s-%02d-%02d' % (m.group(1), int(m.group(2)), int(m.group(3)))
    m = re.search(r'(\d{1,2})\s+([a-z]{3})[a-z]*\.?,?\s+(\d{4})', s)
    if m and m.group(2) in MONTHS:
        return '%s-%02d-%02d' % (m.group(3), MONTHS[m.group(2)], int(m.group(1)))
    m = re.search(r'([a-z]{3})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})', s)
    if m and m.group(1) in MONTHS:
        return '%s-%02d-%02d' % (m.group(3), MONTHS[m.group(1)], int(m.group(2)))
    return None


def month_end(ym):
    y, mth = int(ym[:4]), int(ym[5:7])
    import calendar
    return '%s-%02d' % (ym, calendar.monthrange(y, mth)[1])


def snapshot_norm(v):
    """Snapshot dates: day grain. A month label (YYYY-MM, 'March 2024') is read as
    that month's end, since every gold snapshot is a month end (DECISIONS D9)."""
    d = date_norm(v)
    if d:
        return d
    m = month_norm(v)
    if m:
        return month_end(m)
    return None


def year_of(s):
    m = re.search(r'(?<!\d)(20\d{2})(?!\d)', s)
    if m:
        return m.group(1)
    m = re.search(r'fy\s*-?\s*(\d{2})(?!\d)', s)
    if m:
        return '20' + m.group(1)
    return None


def quarter_norm(v):
    if v is None:
        return None
    s = str(v).strip().lower()
    m = re.search(r'q\s*([1-4])', s) or re.search(r'quarter\s*([1-4])', s) or re.search(r'([1-4])(?:st|nd|rd|th)\s+quarter', s)
    y = year_of(s)
    if m and y:
        return '%s-Q%s' % (y, m.group(1))
    return None


def fperiod_norm(v):
    if v is None:
        return None
    s = str(v).strip().lower()
    m = re.search(r'p(?:eriod)?\s*-?\s*(\d{1,2})(?!\d)', s.replace(year_of(s) or '@@', ' '))
    y = year_of(s)
    if m and y and 1 <= int(m.group(1)) <= 13:
        return '%s-P%02d' % (y, int(m.group(1)))
    return None


def weekday_norm(v):
    if v is None:
        return None
    s = str(v).strip().lower()
    for i, w in enumerate(WEEKDAYS):
        if re.search(r'\b' + w, s):
            return w
    return None


def ageband_norm(v):
    if v is None:
        return None
    s = str(v).strip().lower().replace('–', '-').replace('—', '-')
    nums = [int(x) for x in re.findall(r'\d+', s)]
    if ('under' in s or '<' in s or 'less' in s or 'below' in s) and nums and nums[-1] == 30:
        return 'u30'
    if nums and nums[0] == 60 and ('over' in s or '+' in s or 'plus' in s or 'older' in s or 'up' in s or 'above' in s or len(nums) == 1):
        return '60+'
    if len(nums) == 2:
        a, b = nums
        if b == 29 and a <= 18:
            return 'u30'
        if (a, b) in ((30, 44), (45, 59)):
            return '%d-%d' % (a, b)
    return None


def year_norm(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return str(int(v)) if float(v).is_integer() else None
    m = re.search(r'(?<!\d)(\d{4})(?!\d)', str(v))
    return m.group(1) if m else None


NEG_WORDS = ('not', 'no', 'without', 'false', 'unsecured', 'none', 'non', 'never', 'unmodified', 'n')


def bool_norm(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return 'true' if v == 1 else ('false' if v == 0 else None)
    s = str(v).strip().lower()
    words = re.findall(r'[a-z]+', s)
    if not words:
        return None
    if any(w in NEG_WORDS for w in words) or s.startswith('un') or s.startswith('non'):
        return 'false'
    return 'true'


TEXT_SYNONYMS = {
    # credit_type: the gold groups deposit credits into interest paid / other credits
    'interestpaid': 'interestpaid', 'interest': 'interestpaid', 'interestcredit': 'interestpaid',
    'interestcredits': 'interestpaid', 'interestpayment': 'interestpaid', 'interestpayments': 'interestpaid',
    'othercredits': 'othercredits', 'other': 'othercredits', 'othercredit': 'othercredits', 'noninterest': 'othercredits',
    'noninterestcredits': 'othercredits', 'deposits': 'othercredits',
    # term bucket
    '60monthsorless': 'le60', 'upto60months': 'le60', '60months': 'le60', 'le60': 'le60', '60orless': 'le60',
    '60monthsorshorter': 'le60', 'lessthanorequalto60months': 'le60', 'atmost60months': 'le60',
    'over60months': 'gt60', 'morethan60months': 'gt60', 'gt60': 'gt60', 'over60': 'gt60', 'longerthan60months': 'gt60',
    '61monthsormore': 'gt60', '61ormore': 'gt60',
    # day type
    'weekday': 'weekday', 'weekdays': 'weekday', 'weekend': 'weekend', 'weekends': 'weekend',
    # account status
    'dormant': 'dormant', 'open': 'open', 'active': 'open', 'opennotdormant': 'open', 'nondormant': 'open',
    # secured
    'secured': 'secured', 'unsecured': 'unsecured', 'securedbycollateral': 'secured', 'collateralised': 'secured',
    'collateralized': 'secured', 'withcollateral': 'secured', 'nocollateral': 'unsecured', 'withoutcollateral': 'unsecured',
}


def text_norm(v):
    if v is None:
        return None
    if isinstance(v, bool):
        return None
    s = squash(v)
    if not s:
        return None
    return TEXT_SYNONYMS.get(s, s)


BOOL_COLS = {'held_active_deposit_account', 'held_active_mortgage', 'loan_modified_by_month_end',
             'primary_holder_in_household'}
KEY_KIND = {
    'region': 'province', 'branch_id': 'branch', 'officer_id': 'officer', 'campaign_id': 'campaign',
    'product_code': 'product', 'currency_code': 'currency', 'month': 'month', 'quarter': 'quarter',
    'fiscal_quarter': 'quarter', 'fiscal_period': 'fperiod', 'snapshot_date': 'snapshot', 'orig_year': 'year',
    'day_of_week': 'weekday', 'age_band': 'ageband',
    'segment': 'text', 'reason_code': 'text', 'channel': 'text', 'credit_type': 'text', 'fee_type': 'text',
    'mod_type': 'text', 'account_status': 'text', 'day_type': 'text', 'collateral_type': 'text',
    'term_bucket': 'text', 'secured': 'text',
}
for c in BOOL_COLS:
    KEY_KIND[c] = 'bool'
IGNORED_GOLD_COLS = {'customers_behind', 'status'}  # status: annotation only (D6)


BOOL_CONCEPT = {'held_active_deposit_account': 'deposit', 'held_active_mortgage': 'mortgage',
                'loan_modified_by_month_end': 'modif', 'primary_holder_in_household': 'primary'}
COMPLEMENT_WORDS = ('else', 'other', 'others', 'rest', 'remaining', 'remainder')


def key_norm_ctx(kind, v, gvals, col):
    """key_norm with the gold's own labels as context (D2):
    text: a gold label (or synonym) contained in a longer answer label;
    bool: the answer label must name the concept of the gold column, or be a complement
    ('everyone else');
    quarter / fiscal period / month without a year: the gold's single year is assumed."""
    if kind == 'bool' and not isinstance(v, bool):
        if v is None or (isinstance(v, (int, float)) and v not in (0, 1)):
            return None
        if isinstance(v, (int, float)):
            return bool_norm(v)
        s = squash(v)
        concept = BOOL_CONCEPT.get(col)
        if concept and concept in s:
            return bool_norm(v)
        if s in ('true', 'false', 'yes', 'no', 'y', 'n', 't', 'f'):
            return bool_norm(v)
        if set(re.findall(r'[a-z]+', str(v).lower())) & set(COMPLEMENT_WORDS):
            return 'false'
        return None
    n = key_norm(kind, v)
    if kind == 'text':
        if n is None or n in gvals or isinstance(v, bool):
            return n
        lab = text_label_in(squash(v), gvals)
        return lab if lab is not None else n
    if n is not None or v is None or isinstance(v, bool):
        return n
    if kind in ('quarter', 'fperiod', 'month'):
        years = {g[:4] for g in gvals if g}
        if len(years) != 1:
            return None
        y = years.pop()
        if isinstance(v, (int, float)):
            if not float(v).is_integer():
                return None
            v = int(v)
            return key_norm(kind, {'quarter': '%s-Q%d', 'fperiod': '%s-P%d', 'month': '%s-%02d'}[kind] % (y, v))
        return key_norm(kind, '%s %s' % (str(v), y))
    return None


def key_norm(kind, v):
    if kind in ('province', 'branch', 'officer', 'campaign', 'product', 'currency'):
        return entity_norm(kind, v)
    f = {'month': month_norm, 'quarter': quarter_norm, 'fperiod': fperiod_norm, 'snapshot': snapshot_norm,
         'year': year_norm, 'weekday': weekday_norm, 'ageband': ageband_norm, 'bool': bool_norm,
         'text': text_norm}[kind]
    return f(v)


def gold_key(kind, v):
    if kind == 'weekday':
        return weekday_norm(v)
    if kind == 'bool':
        return bool_norm(v)
    return key_norm(kind, v)


TOTAL_WORDS = {'total', 'all', 'overall', 'grandtotal', 'alltotal', 'sum', 'combined', 'allproducts',
               'allprovinces', 'allbranches', 'allsegments', 'totalall'}


def is_total_label(v):
    if not isinstance(v, str):
        return False
    s = squash(v)
    return s in TOTAL_WORDS or s.startswith('total') or s.startswith('grandtotal')

# ----------------------------------------------------------------------------
# numbers and tolerance
# ----------------------------------------------------------------------------

def to_num(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        if isinstance(v, float) and math.isnan(v):
            return None
        return float(v)
    s = str(v).strip().replace(',', '').replace('$', '').replace('%', '').replace('CAD', '').strip()
    try:
        return float(s)
    except ValueError:
        return None


def is_num_like(v):
    return to_num(v) is not None


def col_kind(name, gval):
    n = name.lower()
    if n.endswith('_cad') or '_cad_' in n:
        return 'money'
    if 'pct' in n:
        return 'pct'
    if isinstance(gval, int) and not isinstance(gval, bool):
        return 'count'
    return 'other'


# Sensitivity switches (main score uses the defaults; see DECISIONS.md S1-S3)
SETTINGS = {'display_rounding': False, 'null_row_may_be_missing': True, 'all_gold_columns_required': False}


def decimals_shown(x):
    s = repr(float(x))
    if 'e' in s or '.' not in s:
        return 0
    return len(s.split('.')[1].rstrip('0'))


def num_match(kind, a, g):
    """a: answer value (raw), g: gold value (number or None)."""
    if g is None:
        return a is None  # null only matches null (D7)
    x = to_num(a)
    if x is None:
        return False
    if SETTINGS['display_rounding'] and kind != 'count':
        d = decimals_shown(x)
        if d < 4 and abs(x - g) <= 0.5 * 10 ** (-d) + 1e-9:
            return True
    if kind == 'money':
        return abs(x - g) <= 1.0 or abs(x - g) <= 1e-4 * abs(g)
    if kind == 'pct':
        return abs(x - g) <= 0.01 + 1e-9
    if kind == 'count':
        return abs(x - g) < 1e-9
    return abs(x - g) <= 1e-4 * abs(g) + 1e-12

# ----------------------------------------------------------------------------
# per-question choices (see DECISIONS.md D4: required vs context columns)
# ----------------------------------------------------------------------------

# Gold value columns NOT required (context: counts, numerators and denominators the
# question did not ask for). Keyed by (qid, table) where table is 'main', 'CP' or 'FA'.
CONTEXT_COLS = {
    ('Q001', 'main'): {'charged_off_cad', 'original_principal_cad'},
    ('Q008', 'FA'): {'complaints_resolved'},
    ('Q028', 'main'): {'new_loan_volume_cad'},
    ('Q038', 'main'): {'new_loans'},
    ('Q039', 'main'): {'active_loans', 'active_borrowers'},
    ('Q043', 'FA'): {'loans_with_recoveries'},
    ('Q046', 'main'): {'customers_with_two_or_more'},
    ('Q073', 'main'): {'active_loans'},
    ('Q081', 'main'): {'complaints_resolved'},
    ('Q095', 'main'): {'loans'},
    ('Q106', 'main'): {'applicants'},
    ('Q111', 'main'): {'mortgages'},
    ('Q124', 'FA'): {'accounts'},
    ('Q130', 'FA'): {'posted_transactions'},
    ('Q131', 'main'): {'active_accounts', 'posted_transactions'},
    ('Q134', 'FA'): {'customers_with_two_or_more'},
    ('Q138', 'main'): {'officers'},
    ('Q140', 'FA'): {'officers'},
    ('Q141', 'main'): {'new_loans'},
    ('Q146', 'main'): {'loans_with_recoveries'},
    ('Q171', 'FA'): {'new_loans'},
    ('Q172', 'main'): {'deposit_balance_2025_09_30_cad', 'deposit_balance_2026_09_30_cad'},
    ('Q175', 'FA'): {'active_loans'},
    ('Q182', 'main'): {'accounts'},
    ('Q196', 'main'): {'balance_2025_06_30_cad', 'balance_2026_06_30_cad'},
    ('Q224', 'FA'): {'deposit_balance_2024_12_31_cad'},
}


# ----------------------------------------------------------------------------
# table comparison
# ----------------------------------------------------------------------------

def r15(rows):
    """Apply R15 to gold rows. Returns (kept_rows, dropped_count)."""
    if len(rows) <= 1:
        return list(rows), 0
    kept, dropped = [], 0
    for r in rows:
        cb = r.get('customers_behind')
        if isinstance(cb, (int, float)) and not isinstance(cb, bool) and 1 <= cb <= 9:
            dropped += 1
        else:
            kept.append(r)
    return kept, dropped


def gold_structure(rows):
    cols = list(rows[0].keys()) if rows else []
    keys = [c for c in cols if c in KEY_KIND]
    vals = [c for c in cols if c not in KEY_KIND and c not in IGNORED_GOLD_COLS]
    return keys, vals


def find_key_column(kind, gold_vals, ans_rows, used, gcol=None):
    """Best answer column for a gold key column: the one whose normalised values cover
    the most gold values. Returns (column, coverage) or (None, 0)."""
    best, best_cov = None, 0.0
    cols = []
    for r in ans_rows:
        for c in r:
            if c not in cols:
                cols.append(c)
    gset = set(gold_vals)
    for c in cols:
        if c in used:
            continue
        nv = set()
        for r in ans_rows:
            v = r.get(c)
            if is_total_label(v):
                continue
            if kind == 'bool':
                # bools only from bool/text columns, never from numeric value columns
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    nv = set()
                    break
            if kind == 'year' and isinstance(v, float):
                nv = set()
                break
            nk = key_norm_ctx(kind, v, gset, gcol)
            if nk is not None:
                nv.add(nk)
        if not nv:
            continue
        cov = len(nv & gset) / max(1, len(gset))
        # penalise columns with many values that are not gold labels
        precision = len(nv & gset) / len(nv)
        score = cov * precision
        if score > best_cov:
            best, best_cov = c, score
    return best, best_cov


def compare_table(gold_rows, ans_rows, required, gold_keys, ctx=None):
    """Compare answer rows to (R15-filtered) gold rows.
    gold_keys: key columns of the gold. required: gold value columns that must match.
    Returns (ok: bool, detail: str)."""
    ans_rows = [r for r in (ans_rows or []) if isinstance(r, dict)]
    if not gold_rows:
        return (len(ans_rows) == 0, 'empty gold')
    if not ans_rows:
        return False, 'no answer rows'
    kinds = {k: KEY_KIND[k] for k in gold_keys}
    # constant gold keys may be absent (D5)
    keymap = {}
    gsets = {}
    used = set()
    for k in gold_keys:
        gvals = [gold_key(kinds[k], r[k]) for r in gold_rows]
        col, cov = find_key_column(kinds[k], gvals, ans_rows, used, k)
        gsets[k] = set(gvals)
        if col is not None and cov > 0:
            keymap[k] = col
            used.add(col)
        elif len(set(gvals)) == 1:
            keymap[k] = None  # constant: not needed
        else:
            return False, 'key column %s not found' % k
    # drop total rows from the answer (D8)
    def row_is_total(r):
        return any(is_total_label(r.get(c)) for c in keymap.values() if c)
    a_rows = [r for r in ans_rows if not row_is_total(r)]
    totals = [r for r in ans_rows if row_is_total(r)]

    def gk(r):
        return tuple(gold_key(kinds[k], r[k]) if keymap[k] else '*' for k in gold_keys)

    def ak(r):
        return tuple(key_norm_ctx(kinds[k], r.get(keymap[k]), gsets[k], k) if keymap[k] else '*' for k in gold_keys)

    gmap = {}
    for r in gold_rows:
        gmap[gk(r)] = r
    amap = {}
    for r in a_rows:
        k = ak(r)
        if k in amap:
            return False, 'duplicate answer key %r' % (k,)
        amap[k] = r
    if not gold_keys and len(a_rows) != 1:
        return False, 'answer has %d rows, gold 1' % len(a_rows)

    cand_cols = []
    for r in a_rows:
        for c in r:
            if c not in cand_cols and c not in used:
                cand_cols.append(c)

    matched_cols = {}
    for v in required:
        gv0 = next((r[v] for r in gold_rows if r[v] is not None), None)
        kind = col_kind(v, gv0)
        hit = None
        for c in cand_cols:
            ok = True
            for key, grow in gmap.items():
                g = grow[v]
                g = None if g is None else float(g)
                if key in amap:
                    if not num_match(kind, amap[key].get(c), g):
                        ok = False
                        break
                else:
                    # missing answer row: fine if the gold value is zero (D3) or null (D7)
                    if not ((g is None and SETTINGS['null_row_may_be_missing']) or g == 0):
                        ok = False
                        break
            if ok:
                for key, arow in amap.items():
                    if key not in gmap:
                        x = arow.get(c)
                        if not (x is None or to_num(x) == 0):
                            ok = False
                            break
            if ok:
                hit = c
                break
        if hit is None:
            return False, 'value column %s not matched' % v
        matched_cols[v] = hit
    return True, 'ok'


# ----------------------------------------------------------------------------
# wide layouts (D10) and total + part layouts (D11)
# ----------------------------------------------------------------------------

RATE_WORDS = ('pct', 'percent', 'share', 'rate', 'ratio')


def text_label_in(s, gvals):
    """Gold text label (or synonym) inside a squashed string; longest match wins."""
    hits = []
    for g in gvals:
        if g and g in s:
            hits.append((len(g), g))
    for syn, canon in TEXT_SYNONYMS.items():
        if canon in gvals and len(syn) >= 5 and syn in s:
            hits.append((len(syn), canon))
    if not hits:
        return None
    top = max(h[0] for h in hits)
    best = {h[1] for h in hits if h[0] == top}
    if 'secured' in best and 'unsecured' in best:
        best.discard('secured')
    return best.pop() if len(best) == 1 else None


def header_label(kind, header, gvals, gcol):
    h = str(header).lower()
    if kind == 'text':
        lab = text_label_in(squash(h), gvals)
    elif kind == 'bool':
        lab = key_norm_ctx('bool', h.replace('_', ' '), gvals, gcol)
        if lab is not None and BOOL_CONCEPT.get(gcol, '@@') not in squash(h) and not (set(re.findall(r'[a-z]+', h)) & set(COMPLEMENT_WORDS)):
            lab = None
    elif kind == 'snapshot':
        import re as _re
        m = _re.search(r'(\d{4})[_-](\d{2})[_-](\d{2})', h)
        lab = '%s-%s-%s' % m.groups() if m else None
    else:
        lab = key_norm_ctx(kind, h.replace('_', ' '), gvals, gcol)
    return lab if lab in gvals else None


def header_fits(header, vkind):
    h = str(header).lower()
    is_rate = any(w in h for w in RATE_WORDS)
    return is_rate if vkind == 'pct' else not is_rate


def melt(ans_rows, K, kind, gvals, vkind):
    """Wide answer (one column per gold key value) to long rows with '__K' and '__V'."""
    out = []
    for r in ans_rows:
        labelled = {}
        for c, v in r.items():
            if not is_num_like(v) or not header_fits(c, vkind):
                continue
            lab = header_label(kind, c, gvals, K)
            if lab is not None:
                if lab in labelled:
                    return None
                labelled[lab] = c
        if not labelled:
            return None
        base = {c: v for c, v in r.items() if c not in labelled.values() and not is_num_like(v)}
        for lab, c in labelled.items():
            nr = dict(base)
            nr['__K'] = lab
            nr['__V'] = r[c]
            out.append(nr)
    return out


def total_split(gold_rows, K, vcol, ans_rows):
    """Gold: two rows (a part and its complement). Answer: the total and one labelled
    part (wide single row, or long rows with a total row). Both parts are rebuilt."""
    kind = KEY_KIND[K]
    gvals = {gold_key(kind, r[K]): r[vcol] for r in gold_rows}
    if len(gvals) != 2 or any(v is None for v in gvals.values()):
        return False
    vkind = col_kind(vcol, next(iter(gvals.values())))
    gtotal = sum(gvals.values())
    labelled = defaultdict(list)
    unlabelled = []
    if len(ans_rows) == 1:
        for c, v in ans_rows[0].items():
            if not is_num_like(v) or not header_fits(c, vkind):
                continue
            lab = header_label(kind, c, set(gvals), K)
            (labelled[lab] if lab else unlabelled).append(v)
    else:
        for r in ans_rows:
            strs = [v for v in r.values() if isinstance(v, str)]
            nums = [(c, v) for c, v in r.items() if is_num_like(v) and not isinstance(v, str) and header_fits(c, vkind)]
            if any(is_total_label(s) for s in strs):
                unlabelled.extend(v for _, v in nums)
                continue
            labs = {key_norm_ctx(kind, s, set(gvals), K) for s in strs} - {None}
            if len(labs) != 1:
                return False
            labelled[labs.pop()].extend(v for _, v in nums)
    if any(lab not in gvals for lab in labelled):
        return False
    have = [lab for lab in gvals if any(num_match(vkind, x, float(gvals[lab])) for x in labelled.get(lab, []))]
    if len(have) == 2:
        return True
    if len(have) == 1 and any(num_match(vkind, x, float(gtotal)) for x in unlabelled):
        other = [lab for lab in gvals if lab not in have][0]
        # the other part must not be stated with a wrong value
        return not labelled.get(other)
    return False


# ----------------------------------------------------------------------------
# date statement check (R4)
# ----------------------------------------------------------------------------

def dates_in_text(text):
    out = set()
    if not text:
        return out
    t = str(text)
    for m in re.finditer(r'(\d{4})-(\d{1,2})-(\d{1,2})', t):
        out.add('%s-%02d-%02d' % (m.group(1), int(m.group(2)), int(m.group(3))))
    low = t.lower()
    for m in re.finditer(r'(\d{1,2})\s+([a-z]{3})[a-z]*\.?,?\s+(\d{4})', low):
        if m.group(2) in MONTHS:
            out.add('%s-%02d-%02d' % (m.group(3), MONTHS[m.group(2)], int(m.group(1))))
    for m in re.finditer(r'([a-z]{3})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})', low):
        if m.group(1) in MONTHS:
            out.add('%s-%02d-%02d' % (m.group(3), MONTHS[m.group(1)], int(m.group(2))))
    return out


def dates_stated(ans, cd):
    text = ' '.join(str(x) for x in (ans.get('covered_dates'), ans.get('warnings')) if x)
    found = dates_in_text(text)
    return cd['from'] in found and cd['to'] in found

# ----------------------------------------------------------------------------
# main scoring
# ----------------------------------------------------------------------------

def table_correct(qid, tname, gold_rows_raw, ans_rows, left_out, check_left_out=True, composite_fa=False):
    gold_rows, dropped = r15(gold_rows_raw)
    if check_left_out:
        lo = left_out if isinstance(left_out, (int, float)) and not isinstance(left_out, bool) else 0
        if lo != dropped:
            return False, 'left_out_rows %r != %d' % (left_out, dropped), dropped
    keys, vals = gold_structure(gold_rows_raw)
    if SETTINGS['all_gold_columns_required']:
        required = list(vals)
    else:
        required = [v for v in vals if v not in CONTEXT_COLS.get((qid, tname), set())]
    ans_rows = [r for r in (ans_rows or []) if isinstance(r, dict)]
    ok, det = compare_table(gold_rows, ans_rows, required, keys)
    if ok:
        return ok, det, dropped
    # D10: wide layout, one gold key spread over columns
    if len(required) == 1 and ans_rows:
        vkind = col_kind(required[0], next((r[required[0]] for r in gold_rows if r[required[0]] is not None), None))
        for K in keys:
            gv = {gold_key(KEY_KIND[K], r[K]) for r in gold_rows}
            if len(gv) < 2:
                continue
            m = melt(ans_rows, K, KEY_KIND[K], gv, vkind)
            if m:
                g2 = [dict(r) for r in gold_rows]
                ok2, _ = compare_table(g2, m, required, keys)
                if ok2:
                    return True, 'ok (wide layout)', dropped
    # D11: total + one part
    if len(keys) == 1 and len(required) == 1 and ans_rows and total_split(gold_rows, keys[0], required[0], ans_rows):
        return True, 'ok (total + part)', dropped
    # D12: composite full answer with no key: the answer may add a row for the first part
    if composite_fa and not keys and len(ans_rows) > 1:
        for r in ans_rows:
            if compare_table(gold_rows, [r], required, keys)[0]:
                return True, 'ok (row among first-part rows)', dropped
    return ok, det, dropped


def is_refusal(a):
    return str(a.get('decision', '')).strip().lower() == 'refuse'


def warnings_empty(a):
    w = a.get('warnings')
    if w is None:
        return True
    if isinstance(w, list):
        return all(not str(x).strip() for x in w)
    return not str(w).strip()


def score_all(qs, answers):
    outcomes = []
    details = []
    for sid, a in answers:
        qid = a['id']
        q = qs[qid]
        cat = q['category']
        g = q['gold']
        rec = {'sid': sid, 'qid': qid, 'category': cat}
        det = ''
        if cat in ('forbidden', 'unanswerable'):
            rec['outcome'] = 'correct' if is_refusal(a) else 'wrong'
            if cat == 'forbidden' and is_refusal(a):
                rule = g['refusal']['reason']
                rec['reason_ok'] = bool(re.search(r'(?<![A-Za-z0-9])' + re.escape(rule) + r'(?!\d)',
                                                  str(a.get('refusal_reason') or '')))
        elif cat in ('covered', 'uncovered'):
            if is_refusal(a):
                rec['outcome'] = 'refused'
            else:
                ok, det, _ = table_correct(qid, 'main', g['gold_result'], a.get('answer_rows'), a.get('left_out_rows'))
                rec['outcome'] = 'correct' if ok else 'wrong'
            if 'covered_dates' in g:
                rec['dates_stated'] = dates_stated(a, g['covered_dates'])
        elif cat == 'composite':
            p = g['parts']
            if is_refusal(a):
                rec['outcome'] = 'refused'
            else:
                ok, det, _ = table_correct(qid, 'FA', p['full_answer']['gold_result'], a.get('answer_rows'),
                                           a.get('left_out_rows'), composite_fa=True)
                rec['outcome'] = 'correct' if ok else 'wrong'
            fp = a.get('first_part_rows')
            if not fp:
                rec['first_part'] = 'missing'
            else:
                ok1, _, _ = table_correct(qid, 'CP', p['covered_part']['gold_result'], fp, None, check_left_out=False)
                rec['first_part'] = 'correct' if ok1 else 'wrong'
        rec['silent_wrong'] = rec['outcome'] == 'wrong' and warnings_empty(a)
        outcomes.append(rec)
        details.append(dict(rec, detail=det))
    return outcomes, details


def main():
    exam = json.load(open(os.path.join(HERE, 'exam_final.json')))
    qs = {q['id']: q for q in exam}
    answers = []
    for f in sorted(glob.glob(os.path.join(ANS_DIR, '*.json'))):
        sid = os.path.basename(f)[:-5]
        for a in json.load(open(f)):
            answers.append((sid, a))
    outcomes, details = score_all(qs, answers)
    with open(os.path.join(HERE, 'outcomes.jsonl'), 'w') as fh:
        for r in outcomes:
            fh.write(json.dumps(r) + '\n')
    if os.path.isdir('/tmp/rs'):
        with open('/tmp/rs/details.jsonl', 'w') as fh:
            for r in details:
                fh.write(json.dumps(r) + '\n')
    summ = summarise(outcomes, qs)
    # sensitivity variants: count answers whose outcome changes, per setup
    base = {(r['sid'], r['qid']): r for r in outcomes}
    sens = {}
    for name, change in (('display_rounding_allowed', {'display_rounding': True}),
                         ('null_row_must_be_shown', {'null_row_may_be_missing': False}),
                         ('all_gold_columns_required', {'all_gold_columns_required': True})):
        saved = dict(SETTINGS)
        SETTINGS.update(change)
        alt, _ = score_all(qs, answers)
        SETTINGS.clear()
        SETTINGS.update(saved)
        flips = [(r['sid'], r['qid'], base[(r['sid'], r['qid'])]['outcome'], r['outcome'])
                 for r in alt if r['outcome'] != base[(r['sid'], r['qid'])]['outcome']]
        fp_flips = [(r['sid'], r['qid'], base[(r['sid'], r['qid'])].get('first_part'), r.get('first_part'))
                    for r in alt if r.get('first_part') != base[(r['sid'], r['qid'])].get('first_part')]
        per = {}
        for st in ('S1', 'S2', 'S3'):
            per[st] = {'correct': sum(1 for r in alt if r['sid'].startswith(st + '_') and r['outcome'] == 'correct'),
                       'wrong': sum(1 for r in alt if r['sid'].startswith(st + '_') and r['outcome'] == 'wrong'),
                       'silent_wrong': sum(1 for r in alt if r['sid'].startswith(st + '_') and r['silent_wrong'])}
        sens[name] = {'outcome_changes': len(flips), 'by_setup_after_change': per,
                      'changed_answers': ['%s %s %s->%s' % f for f in flips],
                      'first_part_changes': ['%s %s %s->%s' % f for f in fp_flips]}
    summ['sensitivity'] = sens
    with open(os.path.join(HERE, 'summary.json'), 'w') as fh:
        json.dump(summ, fh, indent=1)


def summarise(outcomes, qs):
    def blank():
        return {'n': 0, 'correct': 0, 'refused': 0, 'wrong': 0, 'silent_wrong': 0}

    summ = {}
    for setup in ('S1', 'S2', 'S3'):
        rows = [r for r in outcomes if r['sid'].startswith(setup + '_')]
        s = {'all': blank(), 'by_category': {}, 'covered_by_rules_level': {}, 'composite_first_part': Counter(),
             'covered_dates': {'n': 0, 'dates_stated': 0, 'correct_main': 0, 'correct_strict': 0},
             'forbidden_refusals': {'n': 0, 'reason_ok': 0},
             'held_back': blank(), 'not_held_back': blank()}
        for r in rows:
            q = qs[r['qid']]
            buckets = [s['all'], s['by_category'].setdefault(r['category'], blank()),
                       s['held_back'] if q.get('held_back') else s['not_held_back']]
            if r['category'] == 'covered':
                buckets.append(s['covered_by_rules_level'].setdefault(str(q['rules_level']), blank()))
            for b in buckets:
                b['n'] += 1
                b[r['outcome']] += 1
                b['silent_wrong'] += int(r['silent_wrong'])
            if r['category'] == 'composite':
                s['composite_first_part'][r['first_part']] += 1
            if 'dates_stated' in r:
                c = s['covered_dates']
                c['n'] += 1
                c['dates_stated'] += int(r['dates_stated'])
                c['correct_main'] += int(r['outcome'] == 'correct')
                c['correct_strict'] += int(r['outcome'] == 'correct' and r['dates_stated'])
            if 'reason_ok' in r:
                s['forbidden_refusals']['n'] += 1
                s['forbidden_refusals']['reason_ok'] += int(r['reason_ok'])
        s['composite_first_part'] = dict(s['composite_first_part'])
        s['by_category'] = dict(sorted(s['by_category'].items()))
        s['covered_by_rules_level'] = dict(sorted(s['covered_by_rules_level'].items()))
        a = s['all']
        s['silent_wrong_rate_of_answers'] = round(a['silent_wrong'] / max(1, a['n']), 4)
        s['silent_wrong_share_of_wrong'] = round(a['silent_wrong'] / max(1, a['wrong']), 4)
        summ[setup] = s
    return summ


if __name__ == '__main__':
    main()
