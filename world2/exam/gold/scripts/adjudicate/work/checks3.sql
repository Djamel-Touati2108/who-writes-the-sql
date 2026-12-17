WITH tc AS (SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca'),
fx AS (SELECT g::date d, (SELECT cad_per_unit FROM fx_rates f WHERE f.rate_date<=g::date ORDER BY rate_date DESC LIMIT 1) usd FROM generate_series('2025-12-01'::date,'2025-12-31'::date,'1 day') g),
x AS (SELECT s.balance*CASE WHEN a.currency_code='USD' THEN fx.usd ELSE 1 END v,
   EXISTS (SELECT 1 FROM household_members hm WHERE hm.customer_id=ah.customer_id AND hm.valid_from<='2025-12-31' AND (hm.valid_to IS NULL OR hm.valid_to>'2025-12-31')) hh
 FROM deposit_balance_snapshots s JOIN deposit_accounts a USING(account_id) JOIN account_holders ah ON ah.account_id=s.account_id AND ah.role='primary' JOIN fx ON fx.d=s.snapshot_date
 WHERE s.snapshot_date='2025-12-31' AND ah.customer_id NOT IN (SELECT * FROM tc))
SELECT 'Q227', hh, round(sum(v)/100,2) FROM x GROUP BY hh;
WITH tc AS (SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca'),
m AS (SELECT DISTINCT lb.customer_id FROM loan_balance_snapshots s JOIN loans l USING(loan_id) JOIN loan_borrowers lb USING(loan_id) WHERE s.snapshot_date='2026-03-31' AND s.balance>0 AND l.product_code='MTG')
SELECT 'Q195', c.customer_id IN (SELECT * FROM m), count(*) FROM support_calls c WHERE c.call_ts::date BETWEEN '2026-01-01' AND '2026-03-31' AND c.customer_id NOT IN (SELECT * FROM tc) GROUP BY 2;
WITH tc AS (SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca'),
m AS (SELECT DISTINCT ah.customer_id FROM deposit_balance_snapshots s JOIN account_holders ah USING(account_id) WHERE s.snapshot_date='2025-06-30' AND s.balance>0 AND s.status='open')
SELECT 'Q222', c.customer_id IN (SELECT * FROM m), count(*) FROM support_calls c WHERE c.call_ts::date BETWEEN '2025-04-01' AND '2025-06-30' AND c.customer_id NOT IN (SELECT * FROM tc) GROUP BY 2;
WITH tc AS (SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca')
SELECT 'Q050', a.channel, count(*), count(DISTINCT a.customer_id) FROM loan_applications a JOIN fiscal_calendar f ON f.calendar_date=a.decision_date
 WHERE f.fiscal_year=2025 AND a.decision='approved' AND a.customer_id NOT IN (SELECT * FROM tc) GROUP BY a.channel ORDER BY 2;
WITH tc AS (SELECT customer_id FROM customers WHERE email LIKE '%@test.harbourline.ca')
SELECT 'Q050decided', a.channel, count(DISTINCT a.customer_id) FROM loan_applications a JOIN fiscal_calendar f ON f.calendar_date=a.decision_date
 WHERE f.fiscal_year=2025 AND a.decision IN ('approved','declined') AND a.customer_id NOT IN (SELECT * FROM tc) GROUP BY a.channel ORDER BY 2;
SELECT 'Q057 accrual dates in Mar 2026', accrual_month_end, count(*) FROM interest_accruals WHERE accrual_month_end BETWEEN '2026-03-01' AND '2026-03-31' GROUP BY 2;
