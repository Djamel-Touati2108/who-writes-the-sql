"""Owner acceptance tests for the Cube model: each metric on a slice that is NOT an exam question,
Cube result versus SQL written from the manual by the owner (the experimenter)."""
import sys
sys.path.insert(0, "/home/claude/exp1/run")
from grade import run_cube, rows_ok
import psycopg2

RC = "(SELECT customer_id, segment FROM customers WHERE email NOT LIKE '%@test.northbank.ca')"
REG = "JOIN (SELECT customer_id, province_code AS region FROM addresses WHERE valid_to IS NULL) r USING (customer_id)"
SN = f"FROM loan_balance_snapshots s JOIN loans l USING (loan_id) JOIN {RC} c USING (customer_id)"
def td(dim, a, b): return [{"dimension": dim, "dateRange": [a, b]}]

TESTS = [
 ("outstanding_balance by product 2026-06-30",
  {"measures": ["balance_snapshots.outstanding_balance"], "dimensions": ["loans.product_code"],
   "timeDimensions": td("balance_snapshots.snapshot_date", "2026-06-30", "2026-06-30")},
  f"SELECT l.product_code, SUM(s.balance)/100.0 {SN} WHERE s.snapshot_date='2026-06-30' AND s.balance>0 GROUP BY 1"),
 ("active_loans by region 2026-03-31",
  {"measures": ["balance_snapshots.active_loans"], "dimensions": ["customers.region"],
   "timeDimensions": td("balance_snapshots.snapshot_date", "2026-03-31", "2026-03-31")},
  f"SELECT r.region, COUNT(*) {SN} {REG} WHERE s.snapshot_date='2026-03-31' AND s.balance>0 GROUP BY 1"),
 ("active_customers by segment 2025-12-31",
  {"measures": ["balance_snapshots.active_customers"], "dimensions": ["customers.segment"],
   "timeDimensions": td("balance_snapshots.snapshot_date", "2025-12-31", "2025-12-31")},
  f"SELECT c.segment, COUNT(DISTINCT l.customer_id) {SN} WHERE s.snapshot_date='2025-12-31' AND s.balance>0 GROUP BY 1"),
 ("delinquency_rate_90d by segment 2026-06-30",
  {"measures": ["balance_snapshots.delinquency_rate_90d"], "dimensions": ["customers.segment"],
   "timeDimensions": td("balance_snapshots.snapshot_date", "2026-06-30", "2026-06-30")},
  f"SELECT c.segment, 100.0*AVG((s.days_past_due>=90)::int) {SN} WHERE s.snapshot_date='2026-06-30' AND s.balance>0 GROUP BY 1"),
 ("delinquent_balance_90d by product 2025-09-30",
  {"measures": ["balance_snapshots.delinquent_balance_90d"], "dimensions": ["loans.product_code"],
   "timeDimensions": td("balance_snapshots.snapshot_date", "2025-09-30", "2025-09-30")},
  f"SELECT l.product_code, SUM(s.balance)/100.0 {SN} WHERE s.snapshot_date='2025-09-30' AND s.balance>0 AND s.days_past_due>=90 GROUP BY 1"),
 ("new_loan_count by region, calendar 2024",
  {"measures": ["loans.new_loan_count"], "dimensions": ["customers.region"],
   "timeDimensions": td("loans.orig_date", "2024-01-01", "2024-12-31")},
  f"SELECT r.region, COUNT(*) FROM loans l JOIN {RC} c USING (customer_id) {REG} WHERE l.orig_date BETWEEN '2024-01-01' AND '2024-12-31' GROUP BY 1"),
 ("new_loan_volume by segment, FY2025 (fiscal dimension)",
  {"measures": ["loans.new_loan_volume"], "dimensions": ["customers.segment"],
   "filters": [{"member": "loans.orig_fiscal_year", "operator": "equals", "values": ["2025"]}]},
  f"SELECT c.segment, SUM(l.principal)/100.0 FROM loans l JOIN {RC} c USING (customer_id) WHERE l.orig_date BETWEEN '2024-11-01' AND '2025-10-31' GROUP BY 1"),
 ("weighted_average_rate by product, FY2025",
  {"measures": ["loans.weighted_average_rate"], "dimensions": ["loans.product_code"],
   "timeDimensions": td("loans.orig_date", "2024-11-01", "2025-10-31")},
  f"SELECT l.product_code, SUM(l.annual_rate_bps::numeric*l.principal)/SUM(l.principal)/100 FROM loans l JOIN {RC} c USING (customer_id) WHERE l.orig_date BETWEEN '2024-11-01' AND '2025-10-31' GROUP BY 1"),
 ("collections by product, June 2026",
  {"measures": ["payments.collections"], "dimensions": ["loans.product_code"],
   "timeDimensions": td("payments.paid_date", "2026-06-01", "2026-06-30")},
  f"SELECT l.product_code, SUM(p.amount)/100.0 FROM payments p JOIN loans l USING (loan_id) JOIN {RC} c USING (customer_id) WHERE p.status='posted' AND p.paid_date BETWEEN '2026-06-01' AND '2026-06-30' GROUP BY 1"),
 ("charge_offs by region, FY2026 (fiscal dimension)",
  {"measures": ["loans.charge_offs"], "dimensions": ["customers.region"],
   "filters": [{"member": "loans.closed_fiscal_year", "operator": "equals", "values": ["2026"]}]},
  f"SELECT r.region, SUM(l.charged_off_amount)/100.0 FROM loans l JOIN {RC} c USING (customer_id) {REG} WHERE l.status='charged_off' AND l.closed_date BETWEEN '2025-11-01' AND '2026-10-31' GROUP BY 1"),
]

con = psycopg2.connect(host="127.0.0.1", port=5433, user="agent_ro", dbname="lender")
cur = con.cursor()
fails = 0
for name, q, sql in TESTS:
    cur.execute(sql)
    want = [list(r) for r in cur.fetchall()]
    try:
        got = run_cube(q)
        ok = rows_ok(want, got, rate=False)
    except Exception as e:
        got, ok = str(e)[:150], False
    fails += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else f"\n   want {want}\n   got  {got}")
print(f"{len(TESTS) - fails} of {len(TESTS)} pass")
