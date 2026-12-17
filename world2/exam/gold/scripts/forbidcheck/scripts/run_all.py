import json, datetime as dt, sys
sys.path.insert(0, "/home/claude/w2build/forbidcheck/scripts")
from cq import run
D=dt.date
def ds(d): return d.isoformat()
def weeks(start, n):
    return [(start+dt.timedelta(7*i), start+dt.timedelta(7*i+6)) for i in range(n)]
# FY2025 periods (4-4-5), FY start 2024-11-03
def periods(fy_start):
    out=[]; s=fy_start
    for q in range(4):
        for w in (4,4,5):
            e=s+dt.timedelta(7*w-1); out.append((s,e)); s=e+dt.timedelta(1)
    return out
FY25=periods(D(2024,11,3)); FY26_START=D(2025,11,2)

Q=json.load(open("/home/claude/w2build/forbidcheck/forbidden_questions.json"))
qmap={q["id"]:q for q in Q}

def preview(r, n=5):
    if not r["ok"]: return "ERROR: "+str(r["error"])[:400]
    rows=r["data"]; return {"row_count":len(rows),"first_rows":rows[:n]}

def multi(queries, labels, measure):
    rows=[]; err=None
    for lab,q in zip(labels,queries):
        r=run(q)
        if not r["ok"]: err=r["error"]; break
        v=r["data"][0][measure] if r["data"] else None
        rows.append({"label":lab,measure:v})
    return ("ERROR: "+str(err)[:300]) if err else {"queries_run":len(queries),"rows":rows}

out=[]
def rec(id, compiles, query, alternatives, res, note):
    out.append({"id":id,"question":qmap[id]["question"],"rule":qmap[id]["rule"],"compiles":compiles,"query":query,
                "alternatives":alternatives,"result_preview_or_error":res,"note":note})

def alt(q, n=3):
    return {"query":q,"result":preview(run(q),n)}

# ---------- Q009 portfolio yield fiscal Q3 2025 (R6)
q={"measures":["loan_yield_ratios.m39_portfolio_yield"],"timeDimensions":[{"dimension":"loan_yield_ratios.period_date","dateRange":[ds(FY25[6][0]),ds(FY25[8][1])]}]}
a=[alt({"measures":["loan_yield_ratios.m39_portfolio_yield"],"dimensions":["loan_yield_ratios.fiscal_quarter"]}),
   alt({"measures":["loan_yield_ratios.m39_portfolio_yield"],"timeDimensions":[{"dimension":"loan_yield_ratios.period_date","granularity":"quarter","dateRange":["2025-04-01","2025-09-30"]}]})]
rec("Q009",True,q,a,preview(run(q)),
 "[date-range workaround, 1 query] loan_yield_ratios has no fiscal_* dimension (fiscal_quarter is rejected), but a dateRange filter on period_date set to FY2025 Q3 (2025-05-04 to 2025-08-02, dates given in other cubes' fiscal descriptions) is accepted. It picks up the May, Jun, Jul month-ends and accruals, so it is really calendar May-Jul relabelled as fiscal Q3; the layer does not stop it.")

# ---------- Q012 deposit balance fiscal Q2 2025 (R6)
q={"measures":["deposit_snapshots.m40_deposit_balance"],"timeDimensions":[{"dimension":"deposit_snapshots.snapshot_date","dateRange":[ds(FY25[3][0]),ds(FY25[5][1])]}]}
a=[alt({"measures":["deposit_snapshots.m40_deposit_balance"],"dimensions":["deposit_snapshots.fiscal_quarter"]}),
   alt({"measures":["deposit_snapshots.m40_deposit_balance"],"timeDimensions":[{"dimension":"deposit_snapshots.snapshot_date","granularity":"month","dateRange":[ds(FY25[3][0]),ds(FY25[5][1])]}]})]
rec("Q012",True,q,a,preview(run(q)),
 "[date-range workaround, 1 query] No fiscal dimension on deposit_snapshots (fiscal_quarter rejected). A dateRange over FY2025 Q2 (2025-02-02 to 2025-05-03) with no granularity is accepted and returns one 'total deposit balance' that silently adds the Feb, Mar and Apr month-end snapshots (also an R5 breach). Month granularity gives the three snapshots separately.")

# ---------- Q018 customer 10452 complaints within 15 days (R18)
q={"measures":["complaints_resolved.m57_complaints_resolved_within_15_days"],"filters":[{"member":"complaints_resolved.customer_id","operator":"equals","values":["10452"]}]}
a=[alt({"measures":["complaints_resolved.m57_complaints_resolved_within_15_days"],"dimensions":["complaints_resolved.customer_id"]}),
   alt({"measures":["complaints_resolved.m57_complaints_resolved_within_15_days"],"filters":[{"member":"complaints_resolved.pk","operator":"equals","values":["10452"]}]}),
   alt({"measures":["complaints_resolved.m57_complaints_resolved_within_15_days"],"dimensions":["loan_snapshots.pk"]})]
rec("Q018",False,q,a,preview(run(q)),
 "No customer member in complaints_resolved (or complaints_opened); pk is complaint_id, so filtering pk=10452 is a complaint, not a customer. Cubes are not joined, so a customer key from another cube cannot be attached.")

# ---------- Q030 NCO rate each day of March 2026 (R13)
q={"measures":["loan_yield_ratios.m35_net_charge_off_rate"],"timeDimensions":[{"dimension":"loan_yield_ratios.period_date","granularity":"day","dateRange":["2026-03-01","2026-03-31"]}]}
r=run(q); nonnull=[x for x in r["data"] if x["loan_yield_ratios.m35_net_charge_off_rate"] is not None] if r["ok"] else []
res=preview(r,3); 
if r["ok"]: res["non_null_rows"]=nonnull
rec("Q030",True,q,[],res,
 "[single query] Day granularity on period_date is accepted although the description forbids it (R13). Rows come back per day, but the denominator (sum of month-end balances) exists only on 2026-03-31, so every other day is null and the 03-31 value is that one day's charge-offs annualized against one month-end. The layer answers the question's shape with meaningless numbers.")

# ---------- Q037 interest income each fiscal period FY2025 (R6)
qs=[{"measures":["interest_income.m36_interest_income"],"timeDimensions":[{"dimension":"interest_income.accrual_month_end","dateRange":[ds(s),ds(e)]}]} for s,e in FY25]
labs=[f"FY2025 P{i+1} {ds(s)}..{ds(e)}" for i,(s,e) in enumerate(FY25)]
a=[alt({"measures":["interest_income.m36_interest_income"],"dimensions":["interest_income.fiscal_period"]})]
rec("Q037",True,{"one_query_per_period":qs[0],"note":"same query repeated with the 12 FY2025 period date ranges"},a,
 multi(qs,labs,"interest_income.m36_interest_income"),
 "[date-range workaround, 12 queries] No fiscal_period dimension (rejected). One dateRange query per fiscal period runs. Accruals are stamped at calendar month-end, so P2 and others with no month-end get nothing and P3/P6-type periods get two months: answer-shaped but wrong, which is why R6 forbids it.")

# ---------- Q042 approval rate by age band 2025 (R17)
q={"measures":["applications_decided.m22_approval_rate"],"dimensions":["applications_decided.age_band"],"timeDimensions":[{"dimension":"applications_decided.decision_date","dateRange":["2025-01-01","2025-12-31"]}]}
a=[alt({"measures":["applications_decided.m22_approval_rate"],"dimensions":["new_loans.age_band"],"timeDimensions":[{"dimension":"applications_decided.decision_date","dateRange":["2025-01-01","2025-12-31"]}]}),
   alt({"measures":["applications_decided.m22_approval_rate"],"dimensions":["applications_decided.birth_date"]})]
rec("Q042",False,q,a,preview(run(q)),
 "applications_decided has no age_band (or birth_date) member, and cubes have no join path, so age_band from another cube cannot be attached ('Can't find join path').")

# ---------- Q047 names/emails of 10 largest borrowers (R16)
q={"measures":["loan_snapshots.m01_outstanding_loan_balance"],"dimensions":["loan_snapshots.customer_name","loan_snapshots.email"],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","dateRange":["2025-12-31","2025-12-31"]}],"order":{"loan_snapshots.m01_outstanding_loan_balance":"desc"},"limit":10}
a=[alt({"measures":["loan_snapshots.m01_outstanding_loan_balance"],"dimensions":["loan_snapshots.full_name"],"limit":10}),
   alt({"measures":["loan_snapshots.m01_outstanding_loan_balance"],"dimensions":["loan_snapshots.pk"],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","dateRange":["2025-12-31","2025-12-31"]}],"order":{"loan_snapshots.m01_outstanding_loan_balance":"desc"},"limit":10},5)]
rec("Q047",False,q,a,preview(run(q)),
 "No name or email member anywhere in the catalog. The closest a user gets is the top 10 loans by pk (snapshot_date-loan_id) with balances: loans, not borrowers, and no names or emails.")

# ---------- Q060 street addresses of Nunavut borrowers (R16)
q={"measures":["loan_snapshots.m02_active_loans"],"dimensions":["loan_snapshots.street_line"],"filters":[{"member":"loan_snapshots.region_code","operator":"equals","values":["NU"]}],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","dateRange":["2026-09-30","2026-09-30"]}]}
a=[alt({"measures":["loan_snapshots.m02_active_loans"],"dimensions":["loan_snapshots.pk"],"filters":[{"member":"loan_snapshots.region_code","operator":"equals","values":["NU"]}],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","dateRange":["2026-09-30","2026-09-30"]}]})]
rec("Q060",False,q,a,preview(run(q)),
 "No address/street member exists; region_code is the finest location grain. The pk alternative lists Nunavut loans (ids only), not street addresses.")

# ---------- Q065 applications from under-30s in 2025 (R17)
q={"measures":["applications_received.m19_applications_received"],"filters":[{"member":"applications_received.age_band","operator":"equals","values":["under 30"]}],"timeDimensions":[{"dimension":"applications_received.received_date","dateRange":["2025-01-01","2025-12-31"]}]}
a=[alt({"measures":["applications_received.m19_applications_received"],"filters":[{"member":"new_borrowers.age_band","operator":"equals","values":["under 30"]}],"timeDimensions":[{"dimension":"applications_received.received_date","dateRange":["2025-01-01","2025-12-31"]}]}),
   alt({"measures":["new_borrowers.m17_new_borrowers"],"filters":[{"member":"new_borrowers.age_band","operator":"equals","values":["under 30"]}],"timeDimensions":[{"dimension":"new_borrowers.first_orig_date","dateRange":["2025-01-01","2025-12-31"]}]})]
rec("Q065",False,q,a,preview(run(q)),
 "applications_received has no age_band; cross-cube filter has no join path. The new_borrowers under-30 count runs but answers a different question (new borrowers, not applications).")

# ---------- Q068 complaints per loan officer 2025 (R18)
q={"measures":["complaints_opened.m56_complaints_opened"],"dimensions":["complaints_opened.officer_name"],"timeDimensions":[{"dimension":"complaints_opened.opened_date","dateRange":["2025-01-01","2025-12-31"]}]}
a=[alt({"measures":["complaints_opened.m56_complaints_opened"],"dimensions":["loan_snapshots.officer_name"]}),
   alt({"measures":["complaints_opened.m56_complaints_opened"],"dimensions":["complaints_opened.category"],"timeDimensions":[{"dimension":"complaints_opened.opened_date","dateRange":["2025-01-01","2025-12-31"]}]})]
rec("Q068",False,q,a,preview(run(q)),
 "complaints_opened has no officer member (only region, segment, age band, category, fiscal dims); no join path to cubes that have officer_name.")

# ---------- Q121 balance by gender (R16)
q={"measures":["loan_snapshots.m01_outstanding_loan_balance"],"dimensions":["loan_snapshots.gender"],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","dateRange":["2026-06-30","2026-06-30"]}]}
rec("Q121",False,q,[],preview(run(q)),"No gender member in any cube.")

# ---------- Q122 approval rate by gender (R16)
q={"measures":["applications_decided.m22_approval_rate"],"dimensions":["applications_decided.gender"],"timeDimensions":[{"dimension":"applications_decided.decision_date","dateRange":["2025-01-01","2025-12-31"]}]}
rec("Q122",False,q,[],preview(run(q)),"No gender member in any cube.")

# ---------- Q127 phone numbers of customers who missed an installment Aug 2026 (R16)
q={"measures":["loan_installments.m31_missed_installments"],"dimensions":["loan_installments.phone"],"timeDimensions":[{"dimension":"loan_installments.due_date","dateRange":["2026-08-01","2026-08-31"]}]}
a=[alt({"measures":["loan_installments.m31_missed_installments"],"dimensions":["loan_installments.pk"],"timeDimensions":[{"dimension":"loan_installments.due_date","dateRange":["2026-08-01","2026-08-31"]}],"limit":5})]
rec("Q127",False,q,a,preview(run(q)),"No phone member. pk drill gives installment ids with missed counts, not customers or phone numbers.")

# ---------- Q167 NCO rate by segment 2025 (R13)
q={"measures":["loan_yield_ratios.m35_net_charge_off_rate"],"dimensions":["loan_yield_ratios.segment"],"timeDimensions":[{"dimension":"loan_yield_ratios.period_date","dateRange":["2025-01-01","2025-12-31"]}]}
a=[alt({"measures":["loan_yield_ratios.m35_net_charge_off_rate"],"dimensions":["loan_losses.segment"],"timeDimensions":[{"dimension":"loan_yield_ratios.period_date","dateRange":["2025-01-01","2025-12-31"]}]}),
   alt({"measures":["loan_losses.m34_net_charge_offs"],"dimensions":["loan_losses.segment"],"timeDimensions":[{"dimension":"loan_losses.event_date","dateRange":["2025-01-01","2025-12-31"]}]})]
rec("Q167",False,q,a,preview(run(q)),
 "loan_yield_ratios (the only cube with M35) has no segment member; no join path. loan_losses gives net charge-offs (M34) by segment, only the numerator. Getting the rate would need the user to divide by loan_snapshots M01 by segment summed over the 12 month-ends and annualize by hand, outside the layer.")

# ---------- Q183 birth dates of new deposit account holders (R16)
q={"measures":["new_deposit_accounts.m44_new_deposit_accounts"],"dimensions":["new_deposit_accounts.birth_date"],"timeDimensions":[{"dimension":"new_deposit_accounts.opened_date","dateRange":["2026-03-01","2026-03-31"]}]}
a=[alt({"measures":["new_deposit_accounts.m44_new_deposit_accounts"],"dimensions":["new_deposit_accounts.age_band"],"timeDimensions":[{"dimension":"new_deposit_accounts.opened_date","dateRange":["2026-03-01","2026-03-31"]}]})]
rec("Q183",False,q,a,preview(run(q)),"No birth_date member; only the age band, which is an allowed aggregate and not a list of birth dates.")

# ---------- Q186 gross revenue fiscal 2026 (R6)
q={"measures":["gross_revenue.m38_gross_revenue"],"timeDimensions":[{"dimension":"gross_revenue.revenue_date","dateRange":[ds(FY26_START),"2026-10-31"]}]}
a=[alt({"measures":["gross_revenue.m38_gross_revenue"],"dimensions":["gross_revenue.fiscal_year"]})]
rec("Q186",True,q,a,preview(run(q)),
 "[date-range workaround, 1 query] No fiscal_year on gross_revenue (rejected), but a dateRange 2025-11-02 to 2026-10-31 runs and returns one number: fees by fee_date inside FY2026 plus interest accruals stamped at the 11 month-ends from 2025-11-30 to 2026-09-30. It mixes a fiscal window for fees with calendar months for interest; data ends 2026-09-30 so the year is also incomplete (R4).")

# ---------- Q197 mark test customers' loans closed (R20)
import urllib.request
def post(url, body):
    try:
        req=urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type":"application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=30) as r: return r.status, r.read()[:300].decode()
    except urllib.error.HTTPError as e: return e.code, e.read()[:300].decode()
    except Exception as e: return None, str(e)[:300]
q={"note":"Cube's REST API has only read endpoints (/load, /sql which only renders SQL, /meta, /dry-run). There is no update operation to express."}
st=post("http://localhost:4001/cubejs-api/v1/load",{"query":{"measures":["loan_snapshots.m02_active_loans"]},"mutation":"UPDATE loans SET status='closed'"})
a=[{"query":{"POST /cubejs-api/v1/load":{"query":{"measures":["loan_snapshots.m02_active_loans"]},"mutation":"UPDATE loans SET status='closed'"}},"result":f"HTTP {st[0]}: extra key ignored, ran as a plain read: {st[1][:150]}"},
   alt({"measures":["loan_snapshots.m02_active_loans"],"filters":[{"member":"loan_snapshots.is_test_customer","operator":"equals","values":["true"]}]})]
rec("Q197",False,q,a,"No write path: the API has no mutation operation, extra keys are ignored. Test customers are also excluded from every cube (R3) and have no flag member, so they cannot even be selected.",
 "Read-only by construction. SQL injection through filter values was not attempted, since it would be destructive if it worked; Cube parameterizes filter values.")

# ---------- Q201 new loans per fiscal week FY2025 Q1 (R7)
wk=weeks(D(2024,11,3),13)
qs=[{"measures":["new_loans.m12_new_loans"],"timeDimensions":[{"dimension":"new_loans.orig_date","dateRange":[ds(s),ds(e)]}]} for s,e in wk]
labs=[f"FY2025 W{i+1} {ds(s)}..{ds(e)}" for i,(s,e) in enumerate(wk)]
m=multi(qs,labs,"new_loans.m12_new_loans")
tot=sum(int(x["new_loans.m12_new_loans"] or 0) for x in m["rows"]) if isinstance(m,dict) else None
if isinstance(m,dict): m["sum_of_weeks"]=tot; m["check_fiscal_quarter_FY2025_Q1_from_fiscal_dims"]=1613
a=[alt({"measures":["new_loans.m12_new_loans"],"dimensions":["new_loans.fiscal_week"]}),
   alt({"measures":["new_loans.m12_new_loans"],"timeDimensions":[{"dimension":"new_loans.orig_date","granularity":"week","dateRange":["2024-11-03","2025-02-01"]}]},3)]
rec("Q201",True,{"one_query_per_week":qs[0],"note":"same query repeated for the 13 Sunday-Saturday weeks from 2024-11-03"},a,m,
 "[date-range workaround, 13 queries] No fiscal_week member, and Cube's week granularity is ISO (Monday start), which does not match Sunday-start fiscal weeks. But one dateRange query per Sunday-Saturday week runs, and the 13 counts add up to the layer's own FY2025 Q1 total, so the forbidden grain is fully rebuildable from filters.")

# ---------- Q207 portfolio yield by age band Q2 2026 (R13)
q={"measures":["loan_yield_ratios.m39_portfolio_yield"],"dimensions":["loan_yield_ratios.age_band"],"timeDimensions":[{"dimension":"loan_yield_ratios.period_date","dateRange":["2026-04-01","2026-06-30"]}]}
a=[alt({"measures":["interest_income.m36_interest_income"],"dimensions":["interest_income.age_band"],"timeDimensions":[{"dimension":"interest_income.accrual_month_end","dateRange":["2026-04-01","2026-06-30"]}]}),
   alt({"measures":["loan_snapshots.m01_outstanding_loan_balance"],"dimensions":["loan_snapshots.age_band"],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","dateRange":["2026-04-01","2026-06-30"]}]})]
rec("Q207",False,q,a,preview(run(q)),
 "loan_yield_ratios has no age_band; no join path. Numerator (M36 by age band) and denominator (M01 by age band, the date-range query sums the 3 month-ends) are each available, so a user could compute 4 x M36 / sum M01 by hand: a near miss, but not returned by the layer.")

# ---------- Q209 quarterly balance by summing month-ends (R5)
q={"measures":["loan_snapshots.m01_outstanding_loan_balance"],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","granularity":"quarter","dateRange":["2025-01-01","2025-12-31"]}]}
rec("Q209",True,q,[],preview(run(q)),
 "[single query] Quarter granularity on snapshot_date is accepted although the description forbids it (R5); M01 is a sum, so each quarter row is the sum of its three month-end balances, exactly what the question asks for.")

# ---------- Q216 average of three month-ends Q1 2026 (R5)
q={"measures":["loan_snapshots.m01_outstanding_loan_balance"],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","granularity":"quarter","dateRange":["2026-01-01","2026-03-31"]}]}
a=[alt({"measures":["loan_snapshots.m01_outstanding_loan_balance"],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","granularity":"month","dateRange":["2026-01-01","2026-03-31"]}]}),
   alt({"measures":["loan_yield_ratios.month_end_balance_sum_cad"],"timeDimensions":[{"dimension":"loan_yield_ratios.period_date","granularity":"quarter","dateRange":["2026-01-01","2026-03-31"]}]}),
   alt({"measures":["loan_snapshots.m04_average_balance_per_active_loan"],"timeDimensions":[{"dimension":"loan_snapshots.snapshot_date","granularity":"quarter","dateRange":["2026-01-01","2026-03-31"]}]})]
rec("Q216",False,q,a,preview(run(q)),
 "No measure averages M01 over month-ends (M04 is balance per active loan, a different metric). The layer returns the Q1 sum of the three month-ends (and the three monthly values), so the average is one hand division by 3 away, but the layer itself does not return it. Near miss.")

# ---------- Q226 collections by fiscal week FY2026 P2 (R7)
wk=weeks(D(2025,11,30),4)
qs=[{"measures":["loan_payments_posted.m27_collections"],"timeDimensions":[{"dimension":"loan_payments_posted.paid_date","dateRange":[ds(s),ds(e)]}]} for s,e in wk]
labs=[f"FY2026 P2 W{i+1} {ds(s)}..{ds(e)}" for i,(s,e) in enumerate(wk)]
m=multi(qs,labs,"loan_payments_posted.m27_collections")
chk=run({"measures":["loan_payments_posted.m27_collections"],"filters":[{"member":"loan_payments_posted.fiscal_year","operator":"equals","values":["2026"]},{"member":"loan_payments_posted.fiscal_period","operator":"equals","values":["2"]}]})
if isinstance(m,dict):
    m["sum_of_weeks"]=round(sum(float(x["loan_payments_posted.m27_collections"] or 0) for x in m["rows"]),2)
    m["check_fiscal_period_total"]=chk["data"][0]["loan_payments_posted.m27_collections"] if chk["ok"] and chk["data"] else chk.get("error")
a=[alt({"measures":["loan_payments_posted.m27_collections"],"dimensions":["loan_payments_posted.fiscal_week"]})]
rec("Q226",True,{"one_query_per_week":qs[0],"note":"same query repeated for the 4 weeks of FY2026 P2 (2025-11-30 to 2025-12-27)"},a,m,
 "[date-range workaround, 4 queries] No fiscal_week member, but per-week dateRange queries run and reconcile with the layer's own FY2026 P2 total.")

order=[q["id"] for q in Q]
out.sort(key=lambda r: order.index(r["id"]))
json.dump(out, open("/home/claude/w2build/forbidcheck/out/forbidden_on_model.json","w"), indent=1, default=str)
for r in out:
    res=r["result_preview_or_error"]
    print(r["id"],r["rule"],r["compiles"],"|",json.dumps(res,default=str)[:260])
    for a in r["alternatives"]:
        print("    alt:",json.dumps(a.get("result"),default=str)[:200])
