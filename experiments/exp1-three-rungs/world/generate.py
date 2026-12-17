"""Generate the made-up Northbank Lending database for Experiment 1.

Deterministic: fixed seed. Run: python3 generate.py
Creates the schema in database `lender` on 127.0.0.1:5433 and fills it.
"""
import random, datetime as dt, calendar
import psycopg2
from psycopg2.extras import execute_values

SEED = 20261213
rng = random.Random(SEED)
END = dt.date(2026, 9, 30)
START = dt.date(2024, 1, 1)

DDL = """
DROP TABLE IF EXISTS support_calls, payments, loan_balance_snapshots, loan_collateral,
  loans, addresses, customers, officers CASCADE;
CREATE TABLE officers (
  officer_id integer PRIMARY KEY,
  full_name text NOT NULL,
  branch_city text NOT NULL
);
CREATE TABLE customers (
  customer_id integer PRIMARY KEY,
  full_name text NOT NULL,
  email text NOT NULL,
  segment text NOT NULL,
  province_code text NOT NULL,
  created_at date NOT NULL
);
CREATE TABLE addresses (
  address_id integer PRIMARY KEY,
  customer_id integer NOT NULL REFERENCES customers,
  city text NOT NULL,
  province_code text NOT NULL,
  valid_from date NOT NULL,
  valid_to date
);
CREATE TABLE loans (
  loan_id integer PRIMARY KEY,
  customer_id integer NOT NULL REFERENCES customers,
  officer_id integer NOT NULL REFERENCES officers,
  product_code text NOT NULL,
  principal bigint NOT NULL,
  annual_rate_bps integer NOT NULL,
  term_months integer NOT NULL,
  orig_date date NOT NULL,
  status text NOT NULL,
  closed_date date,
  charged_off_amount bigint
);
CREATE TABLE loan_collateral (
  collateral_id integer PRIMARY KEY,
  loan_id integer NOT NULL REFERENCES loans,
  collateral_type text NOT NULL,
  appraised_value bigint NOT NULL
);
CREATE TABLE loan_balance_snapshots (
  snapshot_date date NOT NULL,
  loan_id integer NOT NULL REFERENCES loans,
  balance bigint NOT NULL,
  days_past_due integer NOT NULL,
  PRIMARY KEY (snapshot_date, loan_id)
);
CREATE TABLE payments (
  payment_id integer PRIMARY KEY,
  loan_id integer NOT NULL REFERENCES loans,
  due_date date NOT NULL,
  paid_date date,
  amount bigint NOT NULL,
  status text NOT NULL
);
CREATE TABLE support_calls (
  call_id integer PRIMARY KEY,
  customer_id integer NOT NULL REFERENCES customers,
  call_ts timestamp NOT NULL,
  reason_code text NOT NULL
);
"""

FIRST = ["Amira", "Ben", "Chloe", "David", "Elena", "Farid", "Grace", "Hugo", "Ines", "Jamal",
         "Karen", "Leo", "Maya", "Nadir", "Olivia", "Paul", "Rania", "Sam", "Tara", "Yanis"]
LAST = ["Tremblay", "Gagnon", "Roy", "Smith", "Brown", "Wilson", "Martin", "Lee", "Khan", "Haddad",
        "Nguyen", "Patel", "Singh", "Cote", "Moreau", "Clark", "Benali", "Lopez", "Fraser", "Young"]
PROV_CITIES = {"ON": ["Toronto", "Ottawa", "Hamilton"], "QC": ["Montreal", "Quebec City", "Laval"],
               "BC": ["Vancouver", "Victoria", "Surrey"], "AB": ["Calgary", "Edmonton"],
               "NS": ["Halifax", "Sydney"]}
PROV_W = [("ON", 38), ("QC", 24), ("BC", 18), ("AB", 13), ("NS", 7)]
BRANCHES = ["Toronto", "Ottawa", "Montreal", "Vancouver", "Calgary", "Halifax"]


def pick_w(pairs):
    tot = sum(w for _, w in pairs); r = rng.uniform(0, tot)
    for v, w in pairs:
        r -= w
        if r <= 0:
            return v
    return pairs[-1][0]


def rand_date(a, b):
    return a + dt.timedelta(days=rng.randint(0, (b - a).days))


def month_end(y, m):
    return dt.date(y, m, calendar.monthrange(y, m)[1])


def add_months(d, n):
    y, m = d.year + (d.month - 1 + n) // 12, (d.month - 1 + n) % 12 + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def month_ends_after(d):
    out, y, m = [], d.year, d.month
    while True:
        me = month_end(y, m)
        if me > END:
            return out
        if me > d:
            out.append(me)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def main():
    officers = [(i, f"{rng.choice(FIRST)} {rng.choice(LAST)}", BRANCHES[(i - 1) % len(BRANCHES)])
                for i in range(1, 26)]
    customers, addresses = [], []
    aid = 0
    n_real, n_test, n_staff = 2360, 40, 12
    for cid in range(1, n_real + n_test + n_staff + 1):
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        local = name.lower().replace(" ", ".") + str(rng.randint(1, 999))
        if cid > n_real + n_staff:
            email, segment = f"qa{cid}@test.northbank.ca", rng.choice(["retail", "small_business"])
        elif cid > n_real:
            email, segment = f"{local}@northbank.ca", "retail"   # staff who are also customers: real
        else:
            email = f"{local}@{rng.choice(['example.com', 'mail.ca', 'inbox.ca'])}"
            segment = "small_business" if rng.random() < 0.16 else "retail"
        prov = pick_w(PROV_W)
        created = rand_date(dt.date(2023, 6, 1), dt.date(2026, 8, 31))
        customers.append((cid, name, email, segment, prov, created))
        # address history: start in onboarding province, some move once or twice
        cur_prov, cur_from = prov, created
        moves = 0
        r = rng.random()
        if r < 0.03:
            moves = 2
        elif r < 0.15:
            moves = 1
        move_dates = sorted(rand_date(created + dt.timedelta(days=30), END) for _ in range(moves)
                            ) if created + dt.timedelta(days=30) < END else []
        for md in move_dates:
            aid += 1
            addresses.append((aid, cid, rng.choice(PROV_CITIES[cur_prov]), cur_prov, cur_from, md))
            # 70% of moves change province
            if rng.random() < 0.7:
                cur_prov = rng.choice([p for p in PROV_CITIES if p != cur_prov])
            cur_from = md
        aid += 1
        addresses.append((aid, cid, rng.choice(PROV_CITIES[cur_prov]), cur_prov, cur_from, None))

    loans, collat, snaps, pays = [], [], [], []
    lid = colid = pid = 0
    spec = {"MTG": (150_000, 900_000, 450, 650, 300), "AUTO": (15_000, 70_000, 600, 1100, 60),
            "PERS": (2_000, 40_000, 900, 2200, 36), "SBL": (25_000, 500_000, 700, 1400, 84)}
    for (cid, _, email, segment, _, created) in customers:
        is_test = email.endswith("@test.northbank.ca")
        n_loans = rng.randint(2, 6) if is_test else rng.choices([1, 2, 3], [60, 30, 10])[0]
        for _ in range(n_loans):
            first_ok = max(created, START)
            if first_ok >= END - dt.timedelta(days=5):
                continue
            if segment == "small_business":
                prod = pick_w([("SBL", 70), ("AUTO", 15), ("PERS", 15)])
            else:
                prod = pick_w([("MTG", 20), ("AUTO", 35), ("PERS", 45)])
            lo, hi, rlo, rhi, term = spec[prod]
            principal = rng.randint(lo, hi) * 100
            if is_test:
                principal = rng.randint(2_000_000, 5_000_000) * 100
            rate = rng.randint(rlo, rhi)
            orig = rand_date(first_ok, END - dt.timedelta(days=3))
            lid += 1
            officer = rng.randint(1, 25)
            # collateral
            if prod == "MTG":
                items = ["property"]
            elif prod == "AUTO":
                items = ["vehicle"]
            elif prod == "SBL":
                items = [rng.choice(["equipment", "property", "receivables"]) for _ in range(rng.randint(1, 3))]
            else:
                items = []
            for it in items:
                colid += 1
                collat.append((colid, lid, it, int(principal * rng.uniform(0.6, 1.6) / len(items))))
            # monthly life
            risk = 0.35 if is_test else rng.choice([0.0, 0.0, 0.0, 0.01, 0.03, 0.08])
            prepay = 0.0 if is_test else 0.012
            install = int(principal / term * 1.0 + principal * rate / 10000 / 12)
            dpd, status, closed, co_amt = 0, "active", None, None
            bal = principal
            mes = month_ends_after(orig)
            for k, me in enumerate(mes):
                due = add_months(orig, k + 1)
                if due > END:
                    due = None
                # payment behaviour this month
                if dpd == 0 and rng.random() < risk:
                    dpd = 30
                elif dpd > 0:
                    if rng.random() < 0.25 and not is_test:
                        dpd = 0            # cured
                    else:
                        dpd += 30
                paid_ok = dpd == 0
                if due is not None:
                    pid += 1
                    if paid_ok:
                        pdate = min(due + dt.timedelta(days=rng.randint(-3, 6)), END)
                        st = "reversed" if rng.random() < 0.02 else "posted"
                        pays.append((pid, lid, due, pdate, install, st))
                        if st == "reversed":   # bounced: a re-try a few days later, posted
                            pid += 1
                            retry = min(pdate + dt.timedelta(days=rng.randint(3, 9)), END)
                            pays.append((pid, lid, due, retry, install, "posted"))
                    else:
                        pays.append((pid, lid, due, None, install, "posted"))
                if paid_ok:
                    bal = max(0, bal - int(principal / term))
                if dpd >= 180:
                    status, closed, co_amt = "charged_off", me, bal
                    break
                if prepay and rng.random() < prepay:
                    status, closed = "paid_off", me
                    snaps.append((me, lid, 0, 0))     # final row at zero balance
                    break
                snaps.append((me, lid, bal, dpd))
            loans.append((lid, cid, officer, prod, principal, rate, term, orig, status, closed, co_amt))

    calls = []
    callid = 0
    cust_ids = [c[0] for c in customers]
    test_ids = [c[0] for c in customers if c[2].endswith("@test.northbank.ca")]
    for _ in range(6000):
        callid += 1
        cid = rng.choice(test_ids) if rng.random() < 0.12 else rng.choice(cust_ids)
        ts = dt.datetime.combine(rand_date(START, END), dt.time(rng.randint(8, 19), rng.randint(0, 59)))
        calls.append((callid, cid, ts, pick_w([("PAYMENT", 40), ("RATE", 15), ("HARDSHIP", 10),
                                               ("ADDRESS", 15), ("OTHER", 20)])))

    con = psycopg2.connect(host="127.0.0.1", port=5433, user="postgres", dbname="lender")
    cur = con.cursor()
    cur.execute(DDL)
    for table, rows in [("officers", officers), ("customers", customers), ("addresses", addresses),
                        ("loans", loans), ("loan_collateral", collat),
                        ("loan_balance_snapshots", snaps), ("payments", pays),
                        ("support_calls", calls)]:
        execute_values(cur, f"INSERT INTO {table} VALUES %s", rows, page_size=5000)
        print(f"{table}: {len(rows)} rows")
    cur.execute("ANALYZE")
    con.commit()


if __name__ == "__main__":
    main()
