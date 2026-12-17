-- Round 2: GIC book profile behind RL.19 (read-only).
set default_transaction_read_only = on;
with g as (select s.account_id, s.balance/100.0 bal, h.customer_id, sh.segment from deposit_balance_snapshots s join deposit_accounts a using(account_id)
  join account_holders h on h.account_id=a.account_id and h.role='primary'
  join customer_segment_history sh on sh.customer_id=h.customer_id and sh.valid_from<='2026-09-30' and (sh.valid_to is null or sh.valid_to>'2026-09-30')
  where s.snapshot_date='2026-09-30' and a.product_code='GIC' and h.customer_id not in (select customer_id from customers where email like '%@test.harbourline.ca'))
select segment, count(*) accts, count(distinct customer_id) holders, round(sum(bal)/1e6,1) total_mn, round(percentile_cont(0.5) within group (order by bal)) med,
       round(percentile_cont(0.9) within group (order by bal)) p90, round(max(bal)) mx, count(*) filter (where bal>100000) over_cdic
from g group by 1 order by 1;
with gh as (select h.customer_id, sum(s.balance)/100.0 gic from deposit_balance_snapshots s join deposit_accounts a using(account_id)
            join account_holders h on h.account_id=a.account_id and h.role='primary' where s.snapshot_date='2026-09-30' and a.product_code='GIC' group by 1),
lb as (select b.customer_id, sum(s.balance)/100.0 loan from loan_balance_snapshots s join loan_borrowers b on b.loan_id=s.loan_id and b.role='primary'
       join loans l on l.loan_id=s.loan_id where s.snapshot_date='2026-09-30' and l.product_code='SBL' group by 1)
select count(*) sbl_borrowers, count(gh.customer_id) with_gic, round(avg(gh.gic)) avg_gic, round(avg(lb.loan)) avg_sbl, count(*) filter (where gh.gic>lb.loan) gic_exceeds_loan
from lb left join gh using(customer_id);
select count(*), round(percentile_cont(0.5) within group (order by amount/100.0)) median_opening
from deposit_transactions t join deposit_accounts a using(account_id) where a.product_code='GIC' and t.description='Opening deposit' and a.opened_date>='2023-11-01';
select round(100.0*count(*) filter (where n=1)/count(*),1) single_member_households_pct, round(avg(n),2) avg_members
from (select household_id, count(distinct customer_id) n from household_members group by 1) z;
