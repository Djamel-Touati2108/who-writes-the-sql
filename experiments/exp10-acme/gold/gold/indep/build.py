import json,subprocess
def run(sql):
    o=subprocess.run(['/home/claude/exp10/bin/acme_sql',sql],capture_output=True,text=True).stdout
    return json.loads(o)['rows']
CL="""cl as (select ca.claim_identifier,
 sum(case when lp.claim_amount_identifier is not null then ca.claim_amount else 0 end) loss_payment,
 sum(case when lr.claim_amount_identifier is not null then ca.claim_amount else 0 end) loss_reserve,
 sum(case when ep.claim_amount_identifier is not null then ca.claim_amount else 0 end) expense_payment,
 sum(case when er.claim_amount_identifier is not null then ca.claim_amount else 0 end) expense_reserve
 from claim_amount ca left join loss_payment lp on lp.claim_amount_identifier=ca.claim_amount_identifier
 left join loss_reserve lr on lr.claim_amount_identifier=ca.claim_amount_identifier
 left join expense_payment ep on ep.claim_amount_identifier=ca.claim_amount_identifier
 left join expense_reserve er on er.claim_amount_identifier=ca.claim_amount_identifier
 group by ca.claim_identifier),
tl as (select claim_identifier, loss_payment+loss_reserve+expense_payment+expense_reserve total_loss, loss_payment,loss_reserve,expense_payment,expense_reserve from cl),
cp as (select distinct cc.claim_identifier, pcd.policy_identifier from claim_coverage cc join policy_coverage_detail pcd on pcd.effective_date=cc.effective_date and pcd.policy_coverage_detail_identifier=cc.policy_coverage_detail_identifier),
pr as (select pa.policy_identifier, sum(pa.policy_amount) premium from policy_amount pa join premium p on p.policy_amount_identifier=pa.policy_amount_identifier group by pa.policy_identifier),
ag as (select agreement_identifier policy_identifier, party_identifier agent_id from agreement_party_role where party_role_code='AG'),
ph as (select agreement_identifier policy_identifier, party_identifier policy_holder_id from agreement_party_role where party_role_code='PH')"""
def q(s): return "with "+CL+" "+s
Q={}
N={}
Q['A01']=q("select p.policy_number, ag.agent_id, coalesce(sum(tl.total_loss),0)/pr.premium as loss_ratio from policy p join pr on pr.policy_identifier=p.policy_identifier left join ag on ag.policy_identifier=p.policy_identifier left join cp on cp.policy_identifier=p.policy_identifier left join tl on tl.claim_identifier=cp.claim_identifier group by p.policy_number, ag.agent_id, pr.premium order by 1")
N['A01']="Loss ratio = total loss / total premium (Year-type premium rows). Policies with no claims included with ratio 0. Claim-to-policy link via claim_coverage -> policy_coverage_detail."
Q['A02']=q("select p.policy_number, count(*) as number_of_claims, avg(tl.total_loss) as average_loss from policy p join cp on cp.policy_identifier=p.policy_identifier join tl on tl.claim_identifier=cp.claim_identifier group by p.policy_number order by 1")
N['A02']="Average of per-claim total loss across the policy's claims; only policies with claims. Claim-to-policy link via claim_coverage (both claims map to policy 31003000336 even though claim 2's insurable object is object 2)."
Q['A03']=q("select p.policy_number, avg(tl.total_loss) as average_loss from policy p join cp on cp.policy_identifier=p.policy_identifier join tl on tl.claim_identifier=cp.claim_identifier group by p.policy_number order by 1")
N['A03']="Average per-claim total loss; only policies with claims."
Q['A04']=q("select ag.agent_id, coalesce(sum(tl.total_loss),0) as total_loss from ag left join cp on cp.policy_identifier=ag.policy_identifier left join tl on tl.claim_identifier=cp.claim_identifier group by ag.agent_id order by 1")
N['A04']="Summed across all policies the agent sold."
Q['A05']=q("select c.company_claim_number as claim_number, cat.catastrophe_name, p.policy_number, tl.total_loss from claim c join tl on tl.claim_identifier=c.claim_identifier left join catastrophe cat on cat.catastrophe_identifier=c.catastrophe_identifier join cp on cp.claim_identifier=c.claim_identifier join policy p on p.policy_identifier=cp.policy_identifier order by 1")
N['A05']="Catastrophe shown by name."
Q['A06']=q("select cat.catastrophe_name, p.policy_number, sum(tl.total_loss) as total_loss from claim c join tl on tl.claim_identifier=c.claim_identifier left join catastrophe cat on cat.catastrophe_identifier=c.catastrophe_identifier join cp on cp.claim_identifier=c.claim_identifier join policy p on p.policy_identifier=cp.policy_identifier group by cat.catastrophe_name, p.policy_number order by 1,2")
N['A06']="Catastrophe shown by name."
Q['A07']=q("select c.company_claim_number as claim_number, p.policy_number, ph.policy_holder_id, pr.premium as premium_paid, tl.total_loss from claim c join tl on tl.claim_identifier=c.claim_identifier join cp on cp.claim_identifier=c.claim_identifier join policy p on p.policy_identifier=cp.policy_identifier left join ph on ph.policy_identifier=p.policy_identifier left join pr on pr.policy_identifier=p.policy_identifier order by 1")
N['A07']="Premium paid = policy-level total of premium amounts (not multiplied by claims)."
Q['A08']=q("select p.policy_number, pr.premium, count(cp.claim_identifier) as number_of_claims, coalesce(sum(tl.total_loss),0) as total_loss, coalesce(sum(tl.total_loss),0)/pr.premium as loss_ratio from policy p join pr on pr.policy_identifier=p.policy_identifier left join cp on cp.policy_identifier=p.policy_identifier left join tl on tl.claim_identifier=cp.claim_identifier group by p.policy_number, pr.premium order by 1")
N['A08']="Policies without claims included with zero claims and ratio 0."
Q['A09']=q("select c.company_claim_number as claim_number, tl.total_loss from claim c join tl on tl.claim_identifier=c.claim_identifier order by 1")
N['A09']=""
Q['A10']=q("select p.policy_number, coalesce(sum(tl.total_loss),0) as total_loss from policy p left join cp on cp.policy_identifier=p.policy_identifier left join tl on tl.claim_identifier=cp.claim_identifier group by p.policy_number order by 1")
N['A10']="Policies with no claims shown with 0."
Q['A11']="select count(*) as claim_count from claim"; N['A11']=""
Q['A12']=q("select c.company_claim_number as claim_number, tl.loss_payment+tl.loss_reserve as total_loss from claim c join tl on tl.claim_identifier=c.claim_identifier order by 1")
N['A12']="Only loss payment + loss reserve, as the question states (no expense)."
Q['A13']="select count(*) as policy_count from policy"; N['A13']=""
Q['A14']=q("select agent_id, count(distinct policy_identifier) as policy_count from ag group by agent_id order by 1"); N['A14']=""
Q['A15']=q("select p.policy_number, count(distinct cp.claim_identifier) as claim_count from policy p join cp on cp.policy_identifier=p.policy_identifier group by p.policy_number order by 1")
N['A15']="Only policies with at least one claim."
Q['A16']="select (select sum(pa.policy_amount) from policy_amount pa join premium p on p.policy_amount_identifier=pa.policy_amount_identifier) / (select count(*) from policy) as average_policy_size"
N['A16']="Total premium of all premium rows divided by count of policies."
Q['A17']=q("select policy_holder_id, count(distinct policy_identifier) as policy_count from ph group by policy_holder_id order by 1"); N['A17']=""
Q['A18']=q("select p.policy_number, avg(c.claim_close_date::date - c.claim_open_date::date) as avg_days_to_settle from policy p join cp on cp.policy_identifier=p.policy_identifier join claim c on c.claim_identifier=cp.claim_identifier where c.claim_close_date is not null group by p.policy_number order by 1")
N['A18']="Settle time = close date minus open date in days; only closed claims."
Q['A19']=q("select p.policy_number, pr.premium as total_premium from policy p join pr on pr.policy_identifier=p.policy_identifier order by 1"); N['A19']=""
Q['A20']=q("select ph.policy_holder_id, p.policy_number, pr.premium as total_premium from policy p join pr on pr.policy_identifier=p.policy_identifier join ph on ph.policy_identifier=p.policy_identifier order by 2"); N['A20']=""
Q['A21']=q("select ph.policy_holder_id, sum(pr.premium) as total_premium from ph join pr on pr.policy_identifier=ph.policy_identifier group by ph.policy_holder_id order by 1")
N['A21']="Grouped by policy holder id."
Q['A22']=q("select distinct ag.agent_id, p.policy_number, cat.catastrophe_name from cp join policy p on p.policy_identifier=cp.policy_identifier join ag on ag.policy_identifier=p.policy_identifier join claim c on c.claim_identifier=cp.claim_identifier left join catastrophe cat on cat.catastrophe_identifier=c.catastrophe_identifier order by 1,2")
N['A22']="DISTINCT on (agent, policy, catastrophe), so two claims with the same catastrophe collapse into one row; claim number not requested."
def amt(col):
    return q(f"select ag.agent_id, p.policy_number, c.company_claim_number as claim_number, tl.{col} from cp join policy p on p.policy_identifier=cp.policy_identifier join ag on ag.policy_identifier=p.policy_identifier join claim c on c.claim_identifier=cp.claim_identifier join tl on tl.claim_identifier=c.claim_identifier order by 1,2,3")
Q['A23']=amt('expense_payment');Q['A24']=amt('expense_reserve');Q['A25']=amt('loss_payment');Q['A26']=amt('loss_reserve')
for k in ['A23','A24','A25','A26']: N[k]=""
amts="tl.loss_payment, tl.loss_reserve, tl.expense_payment, tl.expense_reserve"
Q['A27']=q(f"select c.company_claim_number as claim_number, p.policy_number, ph.policy_holder_id, pr.premium as premium_paid, cat.catastrophe_name, ag.agent_id, {amts} from claim c join tl on tl.claim_identifier=c.claim_identifier join cp on cp.claim_identifier=c.claim_identifier join policy p on p.policy_identifier=cp.policy_identifier left join ph on ph.policy_identifier=p.policy_identifier left join pr on pr.policy_identifier=p.policy_identifier left join ag on ag.policy_identifier=p.policy_identifier left join catastrophe cat on cat.catastrophe_identifier=c.catastrophe_identifier order by 1")
N['A27']="Premium paid = policy-level total premium."
Q['A28']=q(f"select c.company_claim_number as claim_number, p.policy_number, ph.policy_holder_id, pr.premium as premium_paid, ag.agent_id, {amts} from claim c join tl on tl.claim_identifier=c.claim_identifier join cp on cp.claim_identifier=c.claim_identifier join policy p on p.policy_identifier=cp.policy_identifier left join ph on ph.policy_identifier=p.policy_identifier left join pr on pr.policy_identifier=p.policy_identifier left join ag on ag.policy_identifier=p.policy_identifier order by 1")
N['A28']="Premium paid = policy-level total premium."
Q['A29']=q(f"select c.company_claim_number as claim_number, {amts} from claim c join tl on tl.claim_identifier=c.claim_identifier order by 1"); N['A29']=""
Q['A30']=q(f"select c.company_claim_number as claim_number, p.policy_number, ph.policy_holder_id, pr.premium as premium_paid, {amts} from claim c join tl on tl.claim_identifier=c.claim_identifier join cp on cp.claim_identifier=c.claim_identifier join policy p on p.policy_identifier=cp.policy_identifier left join ph on ph.policy_identifier=p.policy_identifier left join pr on pr.policy_identifier=p.policy_identifier order by 1")
N['A30']="Premium paid = policy-level total premium."
Q['A31']=q("select ph.policy_holder_id, c.company_claim_number as claim_number, cat.catastrophe_name from claim c join cp on cp.claim_identifier=c.claim_identifier join ph on ph.policy_identifier=cp.policy_identifier left join catastrophe cat on cat.catastrophe_identifier=c.catastrophe_identifier order by 1,2"); N['A31']=""
for k,col in [('A32','expense_payment'),('A33','expense_reserve'),('A34','loss_reserve'),('A42','loss_payment')]:
    Q[k]=q(f"select c.company_claim_number as claim_number, tl.{col} from claim c join tl on tl.claim_identifier=c.claim_identifier order by 1"); N[k]=""
Q['A35']="select policy_number, effective_date, expiration_date from policy order by 1"; N['A35']=""
Q['A36']=q("select p.policy_number, ag.agent_id from policy p join ag on ag.policy_identifier=p.policy_identifier order by 1"); N['A36']=""
Q['A37']=q("select p.policy_number, c.company_claim_number as claim_number from cp join policy p on p.policy_identifier=cp.policy_identifier join claim c on c.claim_identifier=cp.claim_identifier order by 1,2")
N['A37']="Link via claim_coverage; both claims map to policy 31003000336."
Q['A38']="select company_claim_number as claim_number from claim where claim_close_date >= '2019-01-01' and claim_close_date < '2020-01-01' order by 1"; N['A38']=""
Q['A39']="select company_claim_number as claim_number, claim_open_date, claim_close_date from claim order by 1"; N['A39']=""
Q['A40']=q("select p.policy_identifier, p.policy_number, ph.policy_holder_id from policy p left join ph on ph.policy_identifier=p.policy_identifier order by 1")
N['A40']="'by id' read as policy id and policy holder id; policy number also given."
Q['A41']=q("select ph.policy_holder_id, p.policy_number, pa.policy_amount as premium_amount from premium pm join policy_amount pa on pa.policy_amount_identifier=pm.policy_amount_identifier join policy p on p.policy_identifier=pa.policy_identifier join ph on ph.policy_identifier=p.policy_identifier order by 1,2,pa.effective_date")
N['A41']="Listed each premium record (6 rows) with holder and policy, not aggregated."
Q['A43']=q("select p.policy_number, pcd.effective_date as coverage_effective_date, pcd.expiration_date as coverage_expiration_date, pa.policy_amount as premium_amount from premium pm join policy_amount pa on pa.policy_amount_identifier=pm.policy_amount_identifier join policy p on p.policy_identifier=pa.policy_identifier join policy_coverage_detail pcd on pcd.effective_date=pa.effective_date and pcd.policy_coverage_detail_identifier=pa.policy_coverage_detail_identifier order by 1,2")
N['A43']="One row per premium record joined to its coverage detail."
Q['A44']=q("select p.policy_number, pr.premium as premium_amount from policy p join pr on pr.policy_identifier=p.policy_identifier order by 1"); N['A44']="Total premium per policy."
qs=json.load(open('questions.json'))
out=[]
for x in qs:
    i=x['id']; r=run(Q[i]); out.append({"id":i,"sql":Q[i],"rows":r,"note":N[i]})
    print(i,r)
json.dump(out,open('answers.json','w'),indent=1,default=str)
print(len(out))
