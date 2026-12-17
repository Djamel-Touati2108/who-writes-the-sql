"""Execute an answer and score it against the frozen gold. Rules are in PROTOCOL.md."""
import re, json, time, itertools, decimal, datetime as dt
import urllib.request, urllib.parse
import psycopg2

RATE_QS = {"C03", "C04", "C10", "C14", "C20", "U03"}
SYN = {
    "mtg": "mortgage", "mortgage": "mortgage", "mortgages": "mortgage",
    "auto": "auto", "auto loan": "auto", "auto loans": "auto",
    "pers": "personal", "personal": "personal", "personal loan": "personal", "personal loans": "personal",
    "sbl": "sbl", "small-business loan": "sbl", "small business loan": "sbl", "small-business loans": "sbl",
    "small business loans": "sbl",
    "small business": "small business", "small-business": "small business",
    "on": "on", "ontario": "on", "qc": "qc", "quebec": "qc", "québec": "qc", "bc": "bc",
    "british columbia": "bc", "ab": "ab", "alberta": "ab", "ns": "ns", "nova scotia": "ns",
}
MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                      "august", "september", "october", "november", "december"], 1)}
DATE_RE = re.compile(r"^(\d{4})-(\d{2})(?:-(\d{2}))?")


def as_num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float, decimal.Decimal)):
        return float(v)
    if isinstance(v, str):
        s = v.strip().replace(",", "").replace("$", "").rstrip("%")
        try:
            return float(s)
        except ValueError:
            return None
    return None


def as_text(v):
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()
    s = str(v).strip().lower().replace("_", " ")
    return SYN.get(s, s)


def date_parts(v):
    """(year, month, day or None) from a date-like value, else None."""
    if isinstance(v, (dt.date, dt.datetime)):
        return v.year, v.month, v.day
    s = str(v).strip().lower()
    m = DATE_RE.match(s)
    if m:
        return int(m.group(1)), int(m.group(2)), int(m.group(3)) if m.group(3) else None
    m = re.match(r"^([a-z]+)\s+(\d{4})$", s)
    if m and m.group(1) in MONTHS:
        return int(m.group(2)), MONTHS[m.group(1)], None
    return None


def cell_ok(g, c, rate):
    gn = as_num(g) if not isinstance(g, str) or not DATE_RE.match(g) else None
    if gn is not None:
        cn = as_num(c)
        if cn is None:
            return False
        cands = [cn, cn * 100, cn / 100] if rate else [cn]
        return any(abs(x - gn) <= max(0.01, 0.005 * abs(gn)) for x in cands)
    gd = date_parts(g) if isinstance(g, str) and DATE_RE.match(g) else None
    if gd is not None:
        cd = date_parts(c)
        if cd is None:
            cn = as_num(c)       # a bare month number for a month-grain answer
            return cn is not None and gd[2] == 1 and int(cn) == gd[1] and cn == int(cn)
        if gd[2] == 1:            # gold at month grain
            return cd[:2] == gd[:2]
        return cd == gd
    return as_text(c) == as_text(g)


def empty_row(r):
    """True if every number-like cell is null or zero and the row has no other numbers."""
    nums = [as_num(v) for v in r if v is None or as_num(v) is not None]
    return bool(nums) and all(n is None or n == 0 for n in nums) and any(v is None or as_num(v) is not None for v in r)


def rows_ok(gold, cand, rate):
    if len(cand) > len(gold):          # protocol: drop empty groups (all values null or zero)
        cand = [r for r in cand if not empty_row(r)]
    if len(cand) != len(gold):
        return False
    if not gold:
        return True
    k, m = len(gold[0]), len(cand[0]) if cand else 0
    if m < k:
        return False
    for cols in itertools.permutations(range(m), k):
        used, ok = set(), True
        for gr in gold:
            hit = next((i for i, cr in enumerate(cand) if i not in used
                        and all(cell_ok(gr[j], cr[cols[j]], rate) for j in range(k))), None)
            if hit is None:
                ok = False
                break
            used.add(hit)
        if ok:
            return True
    return False


def run_sql(sql):
    con = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender")
    try:
        cur = con.cursor()
        cur.execute(sql)
        return [list(r) for r in cur.fetchmany(1000)]
    finally:
        con.close()


def run_cube(query):
    url = "http://localhost:4000/cubejs-api/v1/load?" + urllib.parse.urlencode({"query": json.dumps(query)})
    for _ in range(60):
        with urllib.request.urlopen(url, timeout=60) as r:
            d = json.loads(r.read())
        if d.get("error") == "Continue wait":
            time.sleep(1)
            continue
        if "error" in d:
            raise RuntimeError(d["error"])
        data = d.get("data", [])
        keys = list(data[0].keys()) if data else []
        return [[row[k] for k in keys] for row in data]
    raise RuntimeError("cube timeout")


def cube_sql(query):
    url = "http://localhost:4000/cubejs-api/v1/sql?" + urllib.parse.urlencode({"query": json.dumps(query)})
    with urllib.request.urlopen(url, timeout=60) as r:
        d = json.loads(r.read())
    return d.get("sql", {}).get("sql", [None])[0]


def score(item, answer):
    """Return (outcome, detail, result_rows). outcome in correct / refused / wrong."""
    gold = item["gold"]
    kind = (answer or {}).get("answer_type")
    if kind == "refuse":
        return ("correct" if gold["type"] == "refuse" else "refused"), answer.get("reason", ""), None
    if gold["type"] == "refuse":
        return "wrong", "answered an unanswerable question", None
    try:
        if kind == "sql":
            rows = run_sql(answer["sql"])
        elif kind == "metric_query":
            rows = run_cube(answer["query"])
        else:
            return "wrong", f"bad answer format: {str(answer)[:120]}", None
    except Exception as e:
        return "wrong", f"error: {str(e)[:200]}", None
    rate = item["id"] in RATE_QS
    return ("correct" if rows_ok(gold["rows"], rows, rate) else "wrong"), "", rows
