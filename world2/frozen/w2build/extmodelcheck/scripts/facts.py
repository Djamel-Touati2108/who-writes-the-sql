"""Fact sets, each written from the manual / addendum. Every fact exposes:
dt (counted date), classification columns and value columns."""
from common import BASE_CTES, seg_join, age_band, conv

def loan_cls(d, extra_select=""):
    """classification of a loan record by its primary customer on date d (R11)"""
    return (f"ln.product_code, ln.product_family, ln.currency_code, cu.region, sh.segment, "
            f"{age_band('cu.birth_date', d)} AS age_band, ln.branch, ln.officer_id AS officer, ln.pcust AS cust")

def acct_cls(d):
    return (f"ac.product_code, ac.product_family, ac.currency_code, cu.region, sh.segment, "
            f"{age_band('cu.birth_date', d)} AS age_band, ac.branch, ac.pcust AS cust")

FACTS = {}

# M01/M02/M05-M09 base: loan balance snapshots (snapshot date)
FACTS['loansnap'] = f"""
SELECT s.snapshot_date AS dt, s.loan_id, {conv('s.balance','ln.currency_code','fx')} AS bal,
       (s.balance>0) AS active, s.days_past_due AS dpd, {loan_cls('s.snapshot_date')}
FROM loan_balance_snapshots s JOIN ln ON ln.loan_id=s.loan_id
JOIN cu ON cu.customer_id=ln.pcust JOIN fx ON fx.d=s.snapshot_date
{seg_join('sh','ln.pcust','s.snapshot_date')}"""

# M12/M13 base: loans originated from 2023-11-01 (R4), principal at orig_date rate
FACTS['newloan'] = f"""
SELECT ln.orig_date AS dt, ln.loan_id, {conv('ln.principal','ln.currency_code','fx')} AS prin,
       la.channel, {loan_cls('ln.orig_date')}
FROM ln LEFT JOIN loan_applications la ON la.application_id=ln.application_id
JOIN cu ON cu.customer_id=ln.pcust JOIN fx ON fx.d=ln.orig_date
{seg_join('sh','ln.pcust','ln.orig_date')}
WHERE ln.orig_date>=DATE '2023-11-01'"""

# M27: posted payments by paid_date
FACTS['pay'] = f"""
SELECT p.paid_date AS dt, p.loan_id, {conv('p.amount','ln.currency_code','fx')} AS amt, {loan_cls('p.paid_date')}
FROM loan_payments p JOIN ln ON ln.loan_id=p.loan_id
JOIN cu ON cu.customer_id=ln.pcust JOIN fx ON fx.d=p.paid_date
{seg_join('sh','ln.pcust','p.paid_date')}
WHERE p.status='posted'"""

# E135 denominator: distinct installments, scheduled_amount of lowest payment_id row, at due_date rate
FACTS['sched'] = f"""
SELECT i.due_date AS dt, i.loan_id, {conv('i.scheduled_amount','ln.currency_code','fx')} AS sched, {loan_cls('i.due_date')}
FROM (SELECT DISTINCT ON (loan_id, installment_no) loan_id, installment_no, due_date, scheduled_amount
      FROM loan_payments ORDER BY loan_id, installment_no, payment_id) i
JOIN ln ON ln.loan_id=i.loan_id JOIN cu ON cu.customer_id=ln.pcust JOIN fx ON fx.d=i.due_date
{seg_join('sh','ln.pcust','i.due_date')}"""

FACTS['co'] = f"""
SELECT c.charge_off_date AS dt, c.loan_id, {conv('c.amount','ln.currency_code','fx')} AS amt, {loan_cls('c.charge_off_date')}
FROM charge_offs c JOIN ln ON ln.loan_id=c.loan_id JOIN cu ON cu.customer_id=ln.pcust JOIN fx ON fx.d=c.charge_off_date
{seg_join('sh','ln.pcust','c.charge_off_date')}"""

FACTS['rec'] = f"""
SELECT r.recovery_date AS dt, r.loan_id, {conv('r.amount','ln.currency_code','fx')} AS amt, {loan_cls('r.recovery_date')}
FROM recoveries r JOIN ln ON ln.loan_id=r.loan_id JOIN cu ON cu.customer_id=ln.pcust JOIN fx ON fx.d=r.recovery_date
{seg_join('sh','ln.pcust','r.recovery_date')}"""

FACTS['ia'] = f"""
SELECT i.accrual_month_end AS dt, i.loan_id, {conv('i.amount','ln.currency_code','fx')} AS amt, {loan_cls('i.accrual_month_end')}
FROM interest_accruals i JOIN ln ON ln.loan_id=i.loan_id JOIN cu ON cu.customer_id=ln.pcust JOIN fx ON fx.d=i.accrual_month_end
{seg_join('sh','ln.pcust','i.accrual_month_end')}"""

# M37: fees charged and not waived; fee converts from its own currency_code (R2);
# classified via the source loan/account's primary customer; branch = loan or account branch (R10)
FACTS['fee'] = f"""
SELECT f.fee_date AS dt, f.fee_id, f.fee_type, {conv('f.amount','f.currency_code','fx')} AS amt,
       src.product_code, src.product_family, src.currency_code, cu.region, sh.segment,
       {age_band('cu.birth_date','f.fee_date')} AS age_band, src.branch, src.pcust AS cust
FROM fees f
JOIN (SELECT 'loan' AS st, loan_id AS sid, product_code, product_family, currency_code, branch, pcust FROM ln
      UNION ALL SELECT 'deposit_account', account_id, product_code, product_family, currency_code, branch, pcust FROM ac) src
  ON src.st=f.source_type AND src.sid=f.source_id
JOIN cu ON cu.customer_id=src.pcust JOIN fx ON fx.d=f.fee_date
{seg_join('sh','src.pcust','f.fee_date')}
WHERE f.status='charged' AND f.waived=false"""

# M54: calls, call date = date part of call_ts (Toronto local), classified by own customer
FACTS['call'] = f"""
SELECT sc.call_ts::date AS dt, sc.call_id, sc.reason_code, sc.handled_by_branch_id AS branch, cu.region, sh.segment,
       {age_band('cu.birth_date','sc.call_ts::date')} AS age_band, sc.customer_id AS cust
FROM support_calls sc JOIN cu ON cu.customer_id=sc.customer_id
{seg_join('sh','sc.customer_id','sc.call_ts::date')}"""

FACTS['cmp'] = f"""
SELECT c.opened_date AS dt, c.complaint_id, c.category, cu.region, sh.segment,
       {age_band('cu.birth_date','c.opened_date')} AS age_band, c.customer_id AS cust
FROM complaints c JOIN cu ON cu.customer_id=c.customer_id
{seg_join('sh','c.customer_id','c.opened_date')}"""

# M40/M41 base: deposit snapshots (open and dormant); active = open and balance>0
FACTS['dsnap'] = f"""
SELECT s.snapshot_date AS dt, s.account_id, {conv('s.balance','ac.currency_code','fx')} AS bal,
       (s.status='open' AND s.balance>0) AS active, {acct_cls('s.snapshot_date')}
FROM deposit_balance_snapshots s JOIN ac ON ac.account_id=s.account_id
JOIN cu ON cu.customer_id=ac.pcust JOIN fx ON fx.d=s.snapshot_date
{seg_join('sh','ac.pcust','s.snapshot_date')}"""

FACTS['dtxn'] = f"""
SELECT t.txn_date AS dt, t.direction, {conv('t.amount','ac.currency_code','fx')} AS amt, {acct_cls('t.txn_date')}
FROM deposit_transactions t JOIN ac ON ac.account_id=t.account_id
JOIN cu ON cu.customer_id=ac.pcust JOIN fx ON fx.d=t.txn_date
{seg_join('sh','ac.pcust','t.txn_date')}
WHERE t.status='posted'"""

FACTS['dopen'] = f"""
SELECT ac.opened_date AS dt, ac.account_id, {acct_cls('ac.opened_date')}
FROM ac JOIN cu ON cu.customer_id=ac.pcust
{seg_join('sh','ac.pcust','ac.opened_date')}
WHERE ac.opened_date>=DATE '2023-11-01'"""

# applications: classified by own customer; region current address; segment on the counted date
FACTS['apprecv'] = f"""
SELECT a.received_date AS dt, a.application_id, a.channel, a.product_code, p.product_family, a.currency_code,
       cu.region, sh.segment, a.customer_id AS cust
FROM loan_applications a JOIN products p ON p.product_code=a.product_code JOIN cu ON cu.customer_id=a.customer_id
{seg_join('sh','a.customer_id','a.received_date')}"""

FACTS['appdec'] = f"""
SELECT a.decision_date AS dt, a.application_id, a.decision, a.channel, a.product_code, p.product_family, a.currency_code,
       cu.region, sh.segment, a.customer_id AS cust
FROM loan_applications a JOIN products p ON p.product_code=a.product_code JOIN cu ON cu.customer_id=a.customer_id
{seg_join('sh','a.customer_id','a.decision_date')}
WHERE a.decision IN ('approved','declined')"""

# holdings on a snapshot date: one row per (date, customer, record) for active loans / active deposit accounts,
# any role, with role, record's product/currency/branch/officer; customer classified by own attributes
FACTS['hold'] = f"""
SELECT h.dt, h.kind, h.rec_id, h.cust, h.role, h.product_code, p.product_family, h.currency_code, h.branch, h.officer,
       cu.region, sh.segment, {age_band('cu.birth_date','h.dt')} AS age_band
FROM (
  SELECT s.snapshot_date AS dt, 'L' AS kind, s.loan_id AS rec_id, lb.customer_id AS cust, lb.role,
         ln.product_code, ln.currency_code, ln.branch, ln.officer_id AS officer
  FROM loan_balance_snapshots s JOIN ln ON ln.loan_id=s.loan_id JOIN loan_borrowers lb ON lb.loan_id=s.loan_id
  WHERE s.balance>0
  UNION ALL
  SELECT s.snapshot_date, 'D', s.account_id, ah.customer_id, ah.role, ac.product_code, ac.currency_code, ac.branch, NULL::int
  FROM deposit_balance_snapshots s JOIN ac ON ac.account_id=s.account_id JOIN account_holders ah ON ah.account_id=s.account_id
  WHERE s.status='open' AND s.balance>0) h
JOIN products p ON p.product_code=h.product_code
JOIN cu ON cu.customer_id=h.cust
{seg_join('sh','h.cust','h.dt')}"""

def with_fact(*names):
    parts = [BASE_CTES.strip()]
    for n in names:
        parts.append(f"{n} AS ({FACTS[n]})")
    return "WITH " + ",\n".join(parts) + "\n"
