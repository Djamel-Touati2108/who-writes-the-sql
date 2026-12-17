-- Ad hoc realism queries behind RL.5, RL.6, RL.8, RL.13, RL.14 (read-only).
-- Run: psql -h 127.0.0.1 -p 5433 -U postgres -d world2 -v ON_ERROR_STOP=1 -c "set default_transaction_read_only=on" -f adhoc_realism.sql
set default_transaction_read_only = on;

-- RL.5 deposit balance percentiles by product at the last snapshot
select a.product_code, percentile_cont(array[0.1,0.5,0.9]) within group (order by s.balance/100.0)
from deposit_balance_snapshots s join deposit_accounts a using(account_id)
where snapshot_date='2026-09-30' group by 1;

-- RL.5 median chequing balance by current segment of the primary holder
select h.segment, percentile_cont(0.5) within group (order by s.balance/100.0)
from deposit_balance_snapshots s join deposit_accounts a using(account_id)
join account_holders ah on ah.account_id=a.account_id and ah.role='primary'
join customer_segment_history h on h.customer_id=ah.customer_id and h.valid_to is null
where s.snapshot_date='2026-09-30' and a.product_code='CHQ' group by 1;

-- RL.6 chequing transaction medians by segment on the transaction date
select h.segment, t.description, count(*), percentile_cont(0.5) within group (order by amount/100.0) med
from deposit_transactions t join account_holders ah on ah.account_id=t.account_id and ah.role='primary'
join customer_segment_history h on h.customer_id=ah.customer_id and h.valid_from<=t.txn_date and (h.valid_to is null or h.valid_to>t.txn_date)
where t.description in ('Debit card purchase','ATM withdrawal','Payroll deposit') group by 1,2 order by 2,1;

-- RL.6 transactions and maintenance fees per chequing account-month
select count(*) chq_account_months,
       (select count(*) from deposit_transactions t join deposit_accounts a using(account_id) where a.product_code='CHQ')::numeric/count(*) txn_per_month,
       (select count(*) from fees where fee_type='monthly_maintenance')::numeric/count(*) maintenance_share
from deposit_balance_snapshots s join deposit_accounts a using(account_id) where a.product_code='CHQ';

-- RL.8 charge-offs and recoveries by product
select l.product_code, count(*) n_co, round(100.0*count(*)/(select count(*) from loans l2 where l2.product_code=l.product_code),2) pct_loans,
       round(avg(c.amount)/100) avg_co, round(100.0*coalesce(sum(r.s),0)/sum(c.amount),1) rec_pct
from charge_offs c join loans l using(loan_id) left join (select loan_id, sum(amount) s from recoveries group by 1) r using(loan_id) group by 1;

-- RL.13 complaints by quarter; calls by hour
select date_trunc('quarter', opened_date)::date q, count(*) from complaints group by 1 order by 1;
select extract(hour from call_ts)::int h, count(*) from support_calls group by 1 order by 1;

-- RL.14 ages of primary borrowers at origination; customer age distribution
select l.product_code,
       count(*) filter (where age(l.orig_date, c.birth_date) >= interval '75 years') ge75,
       count(*) filter (where age(l.orig_date, c.birth_date) >= interval '90 years') ge90,
       count(*) filter (where age(l.orig_date, c.birth_date) < interval '18 years') lt18, count(*)
from loan_borrowers b join loans l using(loan_id) join customers c using(customer_id) where b.role='primary' group by 1;
select max(date_part('year', age('2026-09-30', birth_date))),
       count(*) filter (where age('2026-09-30',birth_date)>interval '100 years' and exists(select 1 from loan_borrowers b join loans l using(loan_id) where b.customer_id=c.customer_id and l.status='active'))
from customers c;
