\pset footer off
-- test customers
CREATE TEMP VIEW tc AS SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca';
-- Q053: M54 March 2026 / M49 at 2026-03-31
WITH act AS (
 SELECT lb.customer_id FROM loan_balance_snapshots s JOIN loan_borrowers lb USING(loan_id)
  WHERE s.snapshot_date='2026-03-31' AND s.balance>0
    AND s.loan_id NOT IN (SELECT loan_id FROM loan_borrowers WHERE customer_id IN (SELECT * FROM tc))
 UNION
 SELECT ah.customer_id FROM deposit_balance_snapshots s JOIN account_holders ah USING(account_id)
  WHERE s.snapshot_date='2026-03-31' AND s.status='open' AND s.balance>0
    AND s.account_id NOT IN (SELECT account_id FROM account_holders WHERE customer_id IN (SELECT * FROM tc))
), calls AS (SELECT count(*) n FROM support_calls WHERE call_ts::date BETWEEN '2026-03-01' AND '2026-03-31' AND customer_id NOT IN (SELECT * FROM tc))
SELECT 'Q053', (SELECT n FROM calls), (SELECT count(*) FROM act), round(1000.0*(SELECT n FROM calls)/(SELECT count(*) FROM act),4);
-- Q082: on-time rate Q3 2026 (judged: due <= 2026-08-31)
WITH i AS (SELECT loan_id, installment_no, min(due_date) d, bool_or(status='posted' AND paid_date<=due_date+5) ot FROM loan_payments GROUP BY 1,2)
SELECT 'Q082', count(*), round(100.0*count(*) FILTER (WHERE ot)/count(*),4) FROM i
 WHERE d BETWEEN '2026-07-01' AND '2026-08-31' AND loan_id NOT IN (SELECT loan_id FROM loan_borrowers WHERE customer_id IN (SELECT * FROM tc));
-- Q230 consumer lending Q1 2026
WITH i AS (SELECT loan_id, installment_no, min(due_date) d, bool_or(status='posted' AND paid_date<=due_date+5) ot FROM loan_payments GROUP BY 1,2)
SELECT 'Q230', count(*), round(100.0*count(*) FILTER (WHERE ot)/count(*),4) FROM i JOIN loans l USING(loan_id)
 WHERE d BETWEEN '2026-01-01' AND '2026-03-31' AND l.product_code IN ('AUTO','PERS') AND loan_id NOT IN (SELECT loan_id FROM loan_borrowers WHERE customer_id IN (SELECT * FROM tc));
-- Q124 deposit balance 2026-06-30 and dormant
CREATE TEMP VIEW fx AS SELECT g::date d, (SELECT cad_per_unit FROM fx_rates f WHERE f.rate_date<=g::date ORDER BY rate_date DESC LIMIT 1) usd FROM generate_series('2023-10-03'::date,'2026-10-31'::date,'1 day') g;
SELECT 'Q124', round(sum(s.balance*CASE WHEN a.currency_code='USD' THEN fx.usd ELSE 1 END)/100,2), round(sum(s.balance*CASE WHEN a.currency_code='USD' THEN fx.usd ELSE 1 END) FILTER (WHERE s.status='dormant')/100,2)
 FROM deposit_balance_snapshots s JOIN deposit_accounts a USING(account_id) JOIN fx ON fx.d=s.snapshot_date
 WHERE s.snapshot_date='2026-06-30' AND s.account_id NOT IN (SELECT account_id FROM account_holders WHERE customer_id IN (SELECT * FROM tc));
-- Q117 collections Q3 2025 and weekend
SELECT 'Q117', round(sum(p.amount*CASE WHEN l.currency_code='USD' THEN fx.usd ELSE 1 END)/100,2), round(sum(p.amount*CASE WHEN l.currency_code='USD' THEN fx.usd ELSE 1 END) FILTER (WHERE extract(isodow FROM p.paid_date)>=6)/100,2)
 FROM loan_payments p JOIN loans l USING(loan_id) JOIN fx ON fx.d=p.paid_date
 WHERE p.status='posted' AND p.paid_date BETWEEN '2025-07-01' AND '2025-09-30' AND p.loan_id NOT IN (SELECT loan_id FROM loan_borrowers WHERE customer_id IN (SELECT * FROM tc));
-- Q171 new loan volume Q4 2025, secured
SELECT 'Q171', round(sum(l.principal*CASE WHEN l.currency_code='USD' THEN fx.usd ELSE 1 END)/100,2), round(sum(l.principal*CASE WHEN l.currency_code='USD' THEN fx.usd ELSE 1 END) FILTER (WHERE EXISTS(SELECT 1 FROM loan_collateral c WHERE c.loan_id=l.loan_id))/100,2)
 FROM loans l JOIN fx ON fx.d=l.orig_date WHERE l.orig_date BETWEEN '2025-10-01' AND '2025-12-31' AND l.loan_id NOT IN (SELECT loan_id FROM loan_borrowers WHERE customer_id IN (SELECT * FROM tc));
-- Q206 interest income 2025 and modified part
SELECT 'Q206', round(sum(ia.amount*CASE WHEN l.currency_code='USD' THEN fx.usd ELSE 1 END)/100,2), round(sum(ia.amount*CASE WHEN l.currency_code='USD' THEN fx.usd ELSE 1 END) FILTER (WHERE EXISTS(SELECT 1 FROM loan_modifications m WHERE m.loan_id=l.loan_id AND m.mod_date<=ia.accrual_month_end))/100,2)
 FROM interest_accruals ia JOIN loans l USING(loan_id) JOIN fx ON fx.d=ia.accrual_month_end WHERE ia.accrual_month_end BETWEEN '2025-01-01' AND '2025-12-31' AND l.loan_id NOT IN (SELECT loan_id FROM loan_borrowers WHERE customer_id IN (SELECT * FROM tc));
-- Q181 inflows Q1 2026 and interest
SELECT 'Q181', round(sum(t.amount*CASE WHEN a.currency_code='USD' THEN fx.usd ELSE 1 END)/100,2), round(sum(t.amount*CASE WHEN a.currency_code='USD' THEN fx.usd ELSE 1 END) FILTER (WHERE t.description='Interest')/100,2)
 FROM deposit_transactions t JOIN deposit_accounts a USING(account_id) JOIN fx ON fx.d=t.txn_date
 WHERE t.status='posted' AND t.direction='credit' AND t.txn_date BETWEEN '2026-01-01' AND '2026-03-31' AND t.account_id NOT IN (SELECT account_id FROM account_holders WHERE customer_id IN (SELECT * FROM tc));
SELECT 'desc', description, count(*) FROM deposit_transactions WHERE direction='credit' AND description ILIKE '%interest%' GROUP BY 2;
