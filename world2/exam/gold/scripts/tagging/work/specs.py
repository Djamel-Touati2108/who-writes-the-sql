"""Per-question specs. static: rules decided from the question text and the manual.
chk: data checks (source, period, filter, dims, numerator, population). money: R2 candidate.
r25: metric eligible for a 0-vs-no-row / R15-population check. dom: domain size of the
breakdown for own-record metrics (M32, M33, M34, M45, M46)."""


def P(a, b):
    return f"r.d between date '{a}' and date '{b}'"


def D(*ds):
    return "r.d in (" + ",".join(f"date '{x}'" for x in ds) + ")"


ME2024 = ["2024-01-31", "2024-02-29", "2024-03-31", "2024-04-30", "2024-05-31", "2024-06-30",
          "2024-07-31", "2024-08-31", "2024-09-30", "2024-10-31", "2024-11-30", "2024-12-31"]
ME2025 = ["2025-01-31", "2025-02-28", "2025-03-31", "2025-04-30", "2025-05-31", "2025-06-30",
          "2025-07-31", "2025-08-31", "2025-09-30", "2025-10-31", "2025-11-30", "2025-12-31"]
MON = "to_char(d,'YYYY-MM')"
QTR = "to_char(d,'YYYY-\"Q\"Q')"
FP = "(select fiscal_period from fiscal_calendar fx where fx.calendar_date=d)"
FQ = "(select fiscal_quarter from fiscal_calendar fx where fx.calendar_date=d)"

# common reasons
W = {
    "R4x": "period crosses 2023-11-01: incomplete, report covered dates",
    "R4y": "period crosses 2026-09-30: incomplete, report covered dates",
    "R4o": "origination/opening/new-customer count over a period crossing 2023-11-01: carried-over rows with earlier dates must be left out",
    "R5": "snapshot metric: one month-end state, never added across dates",
    "R5m": "snapshot metric per month-end: one row per snapshot date, not summed",
    "R7": "fiscal grain: dates from fiscal_calendar",
    "R8": "region = province of current address",
    "R9s": "segment taken on the metric's date",
    "R9a": "age band taken on the metric's date",
    "R9sa": "segment and age band taken on the metric's date",
    "R9h": "household membership taken on the snapshot date",
    "R10l": "loan branch = officer's branch on orig_date, not booking_branch_id",
    "R10a": "account branch = deposit_accounts.branch_id",
    "R10c": "call branch = handling branch",
    "R10f": "branch of fees/interest: loan branch via officer on orig_date, account branch for account fees",
    "R11p": "records classified by the primary customer's attributes",
    "R11c": "distinct customers in any role (co-borrowers/joint holders)",
    "R11cp": "customers in any role; a customer counts under each loan product held",
    "R12b": "rate in a breakdown: ratio of group totals",
    "R12f": "rate over a product family (AUTO+PERS): ratio of totals, not average of product rates",
    "R13": "annualized, average month-end M01 over snapshots in the data",
    "R14": "judged installments only (due on or before 2026-08-31), missed = no posted payment by due+30",
    "R19": "only contacts with valid consent on the contact date",
    "R19b": "breaches = contacts without valid consent on the contact date",
    "R22s": "segment history row valid on the date (valid_to exclusive)",
    "R22b": "officer_branch_history valid on orig_date",
    "R22h": "household membership row valid on the date",
    "R22c": "consent row valid on the contact date",
    "R23": "median averages the two middle values",
    "R24": "call date = date part of call_ts (Toronto time)",
}

S = []


def add(id, metrics, static, chk=None, money=False, r25=False, dom=None, cust=None, extra=None):
    S.append(dict(id=id, metrics=metrics, static=static, chk=chk, money=money, r25=r25, dom=dom, cust=cust, extra=extra))


def C(src, period, where="true", dims=None, num=None, pop=None):
    return dict(src=src, where_pre=period, where=where, dims=dims or [], num=num, pop=pop)


ACT = "active"
ACTL = "r.d is not null"  # placeholder

add("Q002", ["M22"], {"R7": W["R7"], "R8": W["R8"], "R12": W["R12b"]},
    C("app_dec", P("2026-02-01", "2026-05-02"), "decision in ('approved','declined')", ["region"], num="decision='approved'"), r25=True)
add("Q004", ["M57"], {"R9": W["R9s"], "R22": W["R22s"], "R12": W["R12b"]},
    C("cmp_res", P("2026-07-01", "2026-09-30"), "true", [MON, "segment"], num="within15"), r25=True)
add("Q005", ["M30"], {"R4": W["R4y"], "R7": W["R7"], "R10": W["R10l"], "R22": W["R22b"], "R12": W["R12b"],
                       "R14": "installments due after 2026-08-31 (September) not judged; left out"},
    C("inst", P("2026-08-02", "2026-10-31"), "true", ["branch"], num="ontime", pop="judged"), r25=True)
add("Q006", ["M54"], {"R7": W["R7"], "R10": W["R10c"], "R24": W["R24"]},
    C("call", P("2024-11-03", "2025-02-01"), "true", ["branch", "reason_code"]))
add("Q007", ["M35", "M34", "M01"], {"R13": W["R13"]},
    C("co", P("2025-04-01", "2025-06-30")), money=True, extra=[C("rec", P("2025-04-01", "2025-06-30"))])
add("Q010", ["M46"], {"R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("txn", P("2026-04-01", "2026-06-30"), "direction='debit'", ["segment", "product_code"]), money=True, dom=12)
add("Q011", ["M40"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11p"]},
    C("dsnap", D("2026-09-30"), "true", ["region"]), money=True)
add("Q013", ["M01"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11p"]},
    C("lsnap", D("2025-03-31"), "true", ["product_family", "region"]), money=True)
add("Q014", ["M36"], {"R4": W["R4y"], "R10": W["R10l"], "R22": W["R22b"]},
    C("accr", P("2026-01-01", "2026-12-31"), "true", ["branch"]), money=True)
add("Q015", ["M12"], {"R7": W["R7"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("orig", P("2024-11-03", "2024-11-30"), "true", ["segment"]))
add("Q019", ["M35", "M34", "M01"], {"R4": W["R4x"], "R8": W["R8"], "R11": W["R11p"], "R12": W["R12b"], "R13": W["R13"] + " (2 month-ends: Nov, Dec 2023)"},
    C("lsnap", D("2023-11-30", "2023-12-31"), "true", ["region"],
      num="exists(select 1 from charge_offs c where c.loan_id=e.owner_id and c.charge_off_date between '2023-10-01' and '2023-12-31') or exists(select 1 from recoveries c where c.loan_id=e.owner_id and c.recovery_date between '2023-10-01' and '2023-12-31')"),
    money=True, r25=True, extra=[C("co", P("2023-10-01", "2023-12-31")), C("rec", P("2023-10-01", "2023-12-31"))])
add("Q020", ["M02"], {"R5": W["R5m"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("lsnap", D(*ME2025), "segment='premier' and active", [MON]))
add("Q022", ["M40"], {"R5": W["R5"], "R8": W["R8"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("dsnap", D("2026-06-30"), "true", ["region", "segment"]), money=True)
add("Q023", ["M27"], {"R4": W["R4x"], "R8": W["R8"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("pay", P("2023-10-01", "2023-12-31"), "true", ["segment", "region"]), money=True)
add("Q024", ["M06"], {"R5": W["R5"], "R12": W["R12f"]},
    C("lsnap", D("2025-12-31"), "product_family='consumer lending'", [], num="dpd>=90", pop="active"))
add("Q025", ["M33"], {"R4": W["R4y"], "R7": W["R7"], "R10": W["R10l"], "R22": W["R22b"]},
    C("rec", P("2025-11-02", "2026-10-31"), "true", ["branch"]), money=True, dom=14)
add("Q026", ["M28"], {"R7": W["R7"], "R8": W["R8"], "R9": W["R9a"], "R11": W["R11p"]},
    C("pay", P("2026-05-03", "2026-08-01"), "true", ["ageband", "region"]), money=True)
add("Q029", ["M15"], {"R9": W["R9s"], "R11": W["R11p"], "R12": W["R12b"] + " (weighted average)", "R22": W["R22s"]},
    C("orig", P("2025-07-01", "2025-12-31"), "true", ["product_code", "segment"]), money=True)
add("Q031", ["M16"], {},
    C("orig", P("2025-01-01", "2025-06-30")), money=True)
add("Q032", ["M06"], {"R5": W["R5m"], "R9": W["R9a"], "R11": W["R11p"], "R12": W["R12b"] + " (per month)"},
    C("lsnap", D(*ME2024), "ageband='u30'", [MON], num="dpd>=90", pop="active"), r25=True)
add("Q033", ["M11"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11p"], "R12": W["R12b"]},
    C("lsnap", D("2025-12-31"), "true", ["product_code", "region"], num="secured and active"), money=True, r25=True)
add("Q034", ["M27"], {"R8": W["R8"], "R11": W["R11p"]},
    C("pay", P("2025-12-01", "2025-12-31"), "true", ["region"]), money=True)
add("Q036", ["M03"], {"R5": W["R5"], "R11": W["R11c"]}, cust=dict(D="2025-09-30", dims=[], deps=False))
add("Q040", ["M44"], {"R8": W["R8"], "R11": W["R11p"]},
    C("dopen", P("2026-03-01", "2026-03-31"), "true", ["product_code", "region"]))
add("Q041", ["M13"], {"R4": W["R4y"] + " (period 12 runs to 2026-10-31)", "R7": W["R7"]},
    C("orig", P("2025-11-02", "2026-10-31"), "true", [FP]), money=True)
add("Q044", ["M27"], {"R4": W["R4x"], "R10": W["R10l"], "R22": W["R22b"]},
    C("pay", P("2023-10-01", "2023-12-31"), "true", ["branch", "product_code"]), money=True)
add("Q048", ["M42"], {"R5": W["R5"], "R11": W["R11c"]}, cust=dict(D="2026-06-30", dims=[], loans=False))
add("Q049", ["M20"], {"R7": W["R7"]},
    C("app_dec", P("2025-09-28", "2025-11-01"), "decision in ('approved','declined')", ["product_code"]))
add("Q050", ["M21"], {"R7": W["R7"]},
    C("app_dec", P("2024-11-03", "2025-11-01"), "decision='approved'", ["a_channel"]))
add("Q051", ["M51"], {"R5": W["R5"], "R9": W["R9s"], "R11": W["R11c"] + "; products held in any role", "R22": W["R22s"]},
    cust=dict(D="2025-12-31", dims=["segment"], multi=True))
add("Q053", ["M55", "M54", "M49"], {"R11": "denominator M49 counts customers in any role", "R24": W["R24"]},
    cust=dict(D="2026-03-31", dims=[]))
add("Q056", ["M18"], {},
    C("orig", P("2025-01-01", "2025-12-31")), money=True)
add("Q059", ["M12"], {"R8": W["R8"], "R9": W["R9a"], "R11": W["R11p"]},
    C("orig", P("2026-09-01", "2026-09-30"), "true", ["region", "ageband"]))
add("Q061", ["M06"], {"R5": W["R5"], "R9": W["R9a"], "R11": W["R11p"], "R12": W["R12b"]},
    C("lsnap", D("2025-09-30"), "true", ["ageband"], num="dpd>=90", pop="active"), r25=True)
add("Q063", ["M45"], {"R7": W["R7"], "R10": W["R10a"]},
    C("txn", P("2025-02-02", "2025-03-01"), "direction='credit'", ["branch"]), money=True, dom=14)
add("Q066", ["M35", "M34", "M01"], {"R12": W["R12b"], "R13": W["R13"]},
    C("lsnap", D(*ME2024), "true", ["product_code"],
      num="exists(select 1 from charge_offs c where c.loan_id=e.owner_id and c.charge_off_date between '2024-01-01' and '2024-12-31') or exists(select 1 from recoveries c where c.loan_id=e.owner_id and c.recovery_date between '2024-01-01' and '2024-12-31')"),
    money=True, r25=True, extra=[C("co", P("2024-01-01", "2024-12-31"), "true", ["product_code"]), C("rec", P("2024-01-01", "2024-12-31"), "true", ["product_code"])])
add("Q067", ["M02"], {"R5": W["R5m"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("lsnap", D(*ME2024), "active", [MON, "segment"]))
add("Q070", ["M22"], {"R4": W["R4x"] + " (FY2024 P1 starts 2023-10-29)", "R7": W["R7"], "R8": W["R8"], "R9": W["R9s"], "R12": W["R12b"], "R22": W["R22s"]},
    C("app_dec", P("2023-10-29", "2023-11-25"), "decision in ('approved','declined')", ["region", "segment"], num="decision='approved'"), r25=True)
add("Q071", ["M06"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11p"], "R12": W["R12b"]},
    C("lsnap", D("2025-12-31"), "true", ["region"], num="dpd>=90", pop="active"), r25=True)
add("Q072", ["M38", "M36", "M37"], {"R10": W["R10f"], "R22": W["R22b"]},
    C("accr", P("2025-01-01", "2025-12-31"), "true", ["branch", QTR]), money=True,
    extra=[C("fee", P("2025-01-01", "2025-12-31"), "true", ["branch", QTR])])
add("Q074", ["M36"], {"R4": W["R4x"]},
    C("accr", P("2023-01-01", "2023-12-31"), "true", ["currency_code"]), money=True)
add("Q075", ["M32"], {"R4": W["R4x"], "R10": W["R10l"], "R22": W["R22b"]},
    C("co", P("2023-10-01", "2023-12-31"), "true", ["branch"]), money=True, dom=14)
add("Q076", ["M59", "M58"], {"R8": W["R8"], "R9": W["R9s"], "R12": W["R12b"], "R19": W["R19"], "R22": W["R22s"] + "; " + W["R22c"]},
    C("cc", P("2025-01-01", "2025-12-31"), "consent", ["region", "segment"], num="responded"), r25=True)
add("Q077", ["M47", "M45", "M46"], {},
    C("txn", P("2025-01-01", "2025-03-31")), money=True)
add("Q078", ["M23"], {"R7": W["R7"], "R8": W["R8"], "R12": W["R12b"]},
    C("app_dec", P("2025-11-02", "2026-01-31"), "decision in ('approved','declined')", ["region"], num="decision='declined'"), r25=True)
add("Q082", ["M30"], {"R14": "September 2026 installments not yet judged; left out"},
    C("inst", P("2026-07-01", "2026-09-30"), "true", [], num="ontime", pop="judged"))
add("Q083", ["M17"], {"R4": W["R4o"] + "; Jan-Oct 2023 have no data", "R11": W["R11c"]}, cust="M17_2023")
add("Q085", ["M13"], {"R4": W["R4o"]},
    C("orig", P("2023-10-01", "2023-12-31"), "true", ["officer_id"]), money=True)
add("Q086", ["M01"], {"R5": W["R5"], "R9": W["R9a"], "R10": W["R10l"], "R11": W["R11p"], "R22": W["R22b"]},
    C("lsnap", D("2026-03-31"), "true", ["branch", "ageband"]), money=True)
add("Q087", ["M40"], {"R5": W["R5m"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("dsnap", D("2025-01-31", "2025-02-28", "2025-03-31"), "true", [MON, "segment"]), money=True)
add("Q088", ["M40"], {"R5": W["R5"], "R9": W["R9a"], "R11": W["R11p"]},
    C("dsnap", D("2025-12-31"), "true", ["ageband", "currency_code"]), money=True)
add("Q089", ["M27"], {"R4": W["R4x"] + " (FY2024 Q1 starts 2023-10-29)", "R7": W["R7"]},
    C("pay", P("2023-10-29", "2024-01-27")), money=True)
add("Q090", ["M06"], {"R5": W["R5"], "R9": W["R9s"], "R10": W["R10l"], "R11": W["R11p"], "R12": W["R12b"], "R22": W["R22s"] + "; " + W["R22b"]},
    C("lsnap", D("2024-12-31"), "true", ["branch", "segment"], num="dpd>=90", pop="active"), r25=True)
add("Q094", ["M52", "M49"], {"R5": W["R5"], "R11": W["R11c"] + "; products held in any role"}, cust=dict(D="2026-09-30", dims=[]))
add("Q097", ["M36"], {"R4": W["R4x"], "R9": W["R9a"], "R11": W["R11p"]},
    C("accr", P("2023-10-01", "2023-12-31"), "true", ["ageband"]), money=True)
add("Q101", ["M37"], {"R7": W["R7"]},
    C("fee", P("2025-02-02", "2025-05-03"), "true", ["fee_type"]), money=True)
add("Q102", ["M55", "M54", "M49"], {"R9": W["R9s"] + " (calls on call date, M49 on month-end)", "R11": "M49 counts customers in any role, each by own segment",
                                     "R12": W["R12b"], "R22": W["R22s"], "R24": W["R24"]},
    cust=dict(D="2025-04-30", dims=["segment"]), extra=[C("call", P("2025-04-01", "2025-06-30"), "true", [MON, "segment"])])
add("Q104", ["M59", "M58"], {"R12": W["R12b"], "R19": W["R19"], "R22": W["R22c"]},
    C("cc", P("2024-01-01", "2024-12-31"), "consent", ["campaign_id"], num="responded"), r25=True)
add("Q105", ["M58"], {"R4": W["R4y"], "R7": W["R7"], "R19": W["R19"], "R22": W["R22c"]},
    C("cc", P("2025-11-02", "2026-10-31"), "consent", ["cp_channel"]))
add("Q108", ["M12"], {"R4": W["R4y"] + " (P12 runs 2026-09-27 to 2026-10-31)", "R7": W["R7"], "R8": W["R8"], "R11": W["R11p"]},
    C("orig", P("2026-09-27", "2026-10-31"), "true", ["region"]))
add("Q109", ["M15"], {"R12": W["R12f"] + " (weighted average)"},
    C("orig", P("2025-01-01", "2025-12-31"), "product_family='consumer lending'"), money=True)
add("Q110", ["M01"], {"R5": W["R5"]}, C("lsnap", D("2025-09-30")), money=True)
add("Q114", ["M39", "M36", "M01"], {"R4": W["R4x"], "R12": W["R12b"], "R13": W["R13"] + " (2 month-ends: Nov, Dec 2023)"},
    C("lsnap", D("2023-11-30", "2023-12-31"), "true", ["product_code"]), money=True,
    extra=[C("accr", P("2023-10-01", "2023-12-31"), "true", ["product_code"])])
add("Q115", ["M30"], {"R12": W["R12b"] + " (per month)", "R14": "September 2026 installments not yet judged: no rate for that month"},
    C("inst", P("2026-07-01", "2026-09-30"), "true", [MON], num="ontime", pop="judged"))
add("Q116", ["M31"], {"R14": "all September 2026 installments are unjudged: no missed count"},
    C("inst", P("2026-09-01", "2026-09-30"), "true", [], num="missed", pop="judged"))
add("Q118", ["M04"], {"R5": W["R5"], "R12": W["R12b"] + " (average = ratio of totals)"},
    C("lsnap", D("2025-06-30"), "active", ["product_code", "currency_code"]), money=True)
add("Q120", ["M43"], {"R5": W["R5"], "R9": W["R9s"], "R11": W["R11p"], "R12": W["R12b"] + " (average = ratio of totals)", "R22": W["R22s"]},
    C("dsnap", D("2026-03-31"), "active", ["product_code", "segment"]), money=True)
add("Q123", ["M41"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11p"]},
    C("dsnap", D("2026-06-30"), "active", ["region"]))
add("Q125", ["M19"], {"R7": W["R7"]}, C("app_recv", P("2026-02-01", "2026-05-02")))
add("Q126", ["M12"], {"R7": W["R7"], "R9": W["R9a"], "R11": W["R11p"]},
    C("orig", P("2025-02-02", "2025-05-03"), "true", ["ageband"]))
add("Q128", ["M17"], {"R11": W["R11c"]}, cust="M17_Q2_2025")
add("Q132", ["M13"], {"R4": W["R4o"]}, C("orig", P("2023-01-01", "2023-12-31")), money=True)
add("Q133", ["M31"], {"R14": "missed = no posted payment by due+30; all Q1 2025 installments judged"},
    C("inst", P("2025-01-01", "2025-03-31"), "true", ["officer_id"], num="missed", pop="judged"), r25=True)
add("Q135", ["M24"], {"R8": W["R8"]},
    C("app_dec", P("2026-01-01", "2026-03-31"), "decision='withdrawn'", ["region"]))
add("Q136", ["M12"], {"R4": W["R4o"] + " (FY2024 starts 2023-10-29)", "R7": W["R7"], "R10": W["R10l"], "R22": W["R22b"]},
    C("orig", P("2023-10-29", "2024-11-02"), "true", ["branch"]))
add("Q137", ["M12"], {}, C("orig", P("2026-08-01", "2026-08-31"), "true", ["officer_id"]))
add("Q139", ["M10"], {"R5": W["R5"]},
    C("lsnap", D("2026-09-30"), "true", ["officer_id"], num="modified", pop="active"), r25=True)
add("Q142", ["M54"], {"R24": W["R24"]}, C("call", P("2026-03-01", "2026-03-31")))
add("Q143", ["M13"], {"R4": W["R4y"], "R7": W["R7"]},
    C("orig", P("2026-08-02", "2026-10-31"), "true", ["product_code"]), money=True)
add("Q144", ["M36"], {"R4": W["R4x"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("accr", P("2023-10-01", "2023-12-31"), "true", ["segment"]), money=True)
add("Q145", ["M53"], {"R5": W["R5"], "R9": W["R9h"], "R11": "members on an active loan in any role", "R22": W["R22h"]}, cust="M53")
add("Q147", ["M22"], {"R7": W["R7"], "R12": W["R12f"]},
    C("app_dec", P("2024-11-03", "2025-11-01"), "decision in ('approved','declined') and product_family='consumer lending'", [], num="decision='approved'"))
add("Q148", ["M56"], {"R4": W["R4x"] + " (FY2024 Q1 starts 2023-10-29)", "R7": W["R7"], "R9": W["R9a"]},
    C("cmp", P("2023-10-29", "2024-11-02"), "true", [FQ, "ageband"]))
add("Q150", ["M34", "M32", "M33"], {"R4": W["R4y"]},
    C("co", P("2026-01-01", "2026-12-31"), "true", ["product_code"]), money=True, dom=4,
    extra=[C("rec", P("2026-01-01", "2026-12-31"), "true", ["product_code"])])
add("Q152", ["M60"], {"R19": W["R19b"], "R22": W["R22c"]},
    C("cc", P("2025-01-01", "2025-12-31"), "not consent"))
add("Q153", ["M02"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11p"]},
    C("lsnap", D("2025-06-30"), "active and currency_code='USD'", ["region"]))
add("Q154", ["M35", "M34", "M01"], {"R12": W["R12b"] + " (per quarter)", "R13": W["R13"]},
    C("co", P("2025-01-01", "2025-12-31"), "true", [QTR]), money=True, extra=[C("rec", P("2025-01-01", "2025-12-31"), "true", [QTR])])
add("Q155", ["M03"], {"R5": W["R5"], "R11": W["R11cp"]}, cust=dict(D="2024-12-31", dims=["product_code"], deps=False))
add("Q156", ["M22"], {"R4": W["R4x"] + " (FY2024 Q1 starts 2023-10-29)", "R7": W["R7"], "R9": W["R9s"], "R12": W["R12b"], "R22": W["R22s"]},
    C("app_dec", P("2023-10-29", "2024-01-27"), "decision in ('approved','declined')", ["segment"], num="decision='approved'"), r25=True)
add("Q158", ["M14"], {"R4": W["R4o"] + " (FY2024 starts 2023-10-29)", "R7": W["R7"], "R12": W["R12b"] + " (M13/M12)"},
    C("orig", P("2023-10-29", "2024-11-02"), "true", ["product_code"]), money=True)
add("Q159", ["M27"], {"R7": W["R7"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("pay", P("2025-11-30", "2025-12-27"), "true", ["segment"]), money=True)
add("Q160", ["M13"], {"R4": W["R4o"] + " (FY2024 Q1 starts 2023-10-29)", "R7": W["R7"], "R8": W["R8"], "R11": W["R11p"]},
    C("orig", P("2023-10-29", "2024-01-27"), "true", ["region"]), money=True)
add("Q161", ["M11"], {"R5": W["R5"]}, C("lsnap", D("2025-03-31"), "true", [], num="secured and active"), money=True)
add("Q162", ["M59", "M58"], {"R19": W["R19"], "R22": W["R22c"]},
    C("cc", P("2026-04-01", "2026-06-30"), "consent", [], num="responded"))
add("Q163", ["M12"], {"R4": W["R4o"]}, C("orig", P("2023-10-01", "2023-12-31")))
add("Q165", ["M07"], {"R5": W["R5"]},
    C("lsnap", D("2026-06-30"), "true", ["officer_id"], num="dpd>=30", pop="active"), money=True, r25=True)
add("Q166", ["M49"], {"R5": W["R5"], "R9": W["R9a"], "R11": W["R11c"] + ", each by own age band"}, cust=dict(D="2024-12-31", dims=["ageband"]))
add("Q168", ["M12", "M13"], {"R7": W["R7"], "R8": W["R8"], "R11": W["R11p"]},
    C("orig", P("2025-12-28", "2026-01-31"), "true", ["region"]), money=True)
add("Q169", ["M02"], {"R5": W["R5"], "R10": W["R10l"], "R22": W["R22b"]},
    C("lsnap", D("2024-12-31"), "active", ["branch"]))
add("Q170", ["M18"], {"R10": W["R10l"], "R12": W["R12b"], "R22": W["R22b"]},
    C("orig", P("2026-07-01", "2026-09-30"), "true", ["branch"], num="currency_code='USD'"), money=True, r25=True)
add("Q173", ["M36"], {"R8": W["R8"], "R11": W["R11p"]},
    C("accr", P("2025-01-01", "2025-12-31"), "true", ["region"]), money=True)
add("Q174", ["M48", "M01", "M40"], {"R5": W["R5"], "R8": W["R8"], "R11": "loans and deposits each classified by own primary customer", "R12": W["R12b"]},
    C("dsnap", D("2025-06-30"), "true", ["region"]), money=True, r25=True, extra=[C("lsnap", D("2025-06-30"), "true", ["region"])])
add("Q176", ["M58"], {"R19": W["R19"], "R22": W["R22c"]}, C("cc", P("2025-01-01", "2025-12-31"), "consent"))
add("Q177", ["M07"], {"R5": W["R5"]}, C("lsnap", D("2025-12-31"), "true", [], num="dpd>=30", pop="active"), money=True)
add("Q178", ["M01"], {"R5": W["R5"], "R10": W["R10l"], "R22": W["R22b"]},
    C("lsnap", D("2025-12-31"), "true", ["branch"]), money=True)
add("Q179", ["M13"], {"R9": W["R9a"], "R11": W["R11p"]},
    C("orig", P("2025-01-01", "2025-03-31"), "true", ["ageband", "product_code"]), money=True)
add("Q184", ["M02"], {"R5": W["R5"], "R8": W["R8"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("lsnap", D("2025-09-30"), "active", ["region", "segment"]))
add("Q185", ["M26"], {"R8": W["R8"], "R12": W["R12b"]},
    C("app_dec", P("2025-01-01", "2025-12-31"), "decision='approved'", ["region"], num="pulled"), r25=True)
add("Q187", ["M01"], {"R5": W["R5"], "R9": W["R9a"], "R11": W["R11p"]},
    C("lsnap", D("2024-06-30"), "true", ["ageband"]), money=True)
add("Q189", ["M31"], {"R4": W["R4y"] + " (Oct-Dec 2026 have no data)", "R14": "missed = no posted payment by due+30; installments due after 2026-08-31 (September) unjudged: no count"},
    C("inst", P("2026-01-01", "2026-12-31"), "true", [MON, "product_code"], num="missed", pop="judged"), r25=True)
add("Q190", ["M13"], {"R7": W["R7"]},
    C("orig", P("2025-05-04", "2025-08-02"), "true", ["o_channel", "product_code"]), money=True)
add("Q191", ["M49"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11c"] + ", each by own region"}, cust=dict(D="2026-09-30", dims=["region"]))
add("Q192", ["M09"], {"R5": W["R5"], "R10": W["R10l"], "R12": W["R12b"], "R22": W["R22b"]},
    C("lsnap", D("2025-03-31"), "true", ["branch"], num="dpd>=90 and active"), money=True, r25=True)
add("Q193", ["M60"], {"R4": W["R4y"], "R7": W["R7"], "R19": W["R19b"], "R22": W["R22c"]},
    C("cc", P("2025-11-02", "2026-10-31"), "not consent", ["campaign_id"]))
add("Q198", ["M14"], {}, C("orig", P("2026-01-01", "2026-03-31")), money=True)
add("Q199", ["M08"], {"R5": W["R5"]}, C("lsnap", D("2026-06-30"), "true", [], num="dpd>=90", pop="active"), money=True)
add("Q202", ["M36"], {"R9": W["R9a"], "R11": W["R11p"]},
    C("accr", P("2025-01-01", "2025-12-31"), "ageband='60+'", [MON]), money=True)
add("Q203", ["M02", "M01"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11p"]},
    C("lsnap", D("2025-06-30"), "true", ["region", "product_code"]), money=True)
add("Q204", ["M25"], {"R8": W["R8"], "R23": W["R23"]},
    C("app_dec", P("2025-07-01", "2025-09-30"), "decision in ('approved','declined')", ["region"]))
add("Q205", ["M49"], {"R5": W["R5m"], "R8": W["R8"], "R11": W["R11c"] + ", each by own region"}, cust=dict(D="2025-10-31", dims=["region"]))
add("Q210", ["M13"], {"R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("orig", P("2025-01-01", "2025-06-30"), "true", [MON, "segment"]), money=True)
add("Q211", ["M05"], {"R5": W["R5"], "R9": W["R9s"], "R11": W["R11p"], "R12": W["R12b"], "R22": W["R22s"]},
    C("lsnap", D("2025-12-31"), "true", ["segment"], num="dpd>=30", pop="active"), r25=True)
add("Q212", ["M01"], {"R5": W["R5"], "R8": W["R8"], "R11": W["R11p"]},
    C("lsnap", D("2025-12-31"), "true", ["region"]), money=True)
add("Q213", ["M04"], {"R5": W["R5"]}, C("lsnap", D("2026-09-30"), "active"), money=True)
add("Q214", ["M12", "M13"], {"R4": W["R4o"], "R8": W["R8"], "R11": W["R11p"]},
    C("orig", P("2023-10-01", "2023-12-31"), "true", ["region"]), money=True)
add("Q217", ["M44"], {"R4": W["R4o"]}, C("dopen", P("2023-10-01", "2023-12-31")))
add("Q218", ["M29"], {"R4": W["R4x"] + " (October 2023 has no data)"},
    C("inst", P("2023-10-01", "2023-12-31"), "true", [MON, "product_code"]))
add("Q219", ["M49"], {"R5": W["R5"], "R9": W["R9sa"], "R11": W["R11c"] + ", each by own segment and age band", "R22": W["R22s"]},
    cust=dict(D="2025-03-31", dims=["segment", "ageband"]))
add("Q220", ["M02", "M01"], {"R5": W["R5"]}, cust="Q220", money=True)
add("Q221", ["M13"], {"R4": W["R4o"] + " (FY2024 Q1 starts 2023-10-29)", "R7": W["R7"], "R9": W["R9s"], "R11": W["R11p"], "R22": W["R22s"]},
    C("orig", P("2023-10-29", "2024-01-27"), "true", ["segment"]), money=True)
add("Q225", ["M27"], {"R7": W["R7"], "R8": W["R8"], "R11": W["R11p"]},
    C("pay", P("2024-11-03", "2024-11-30"), "true", ["region"]), money=True)
add("Q228", ["M22"], {"R4": W["R4y"], "R7": W["R7"], "R12": W["R12b"]},
    C("app_dec", P("2026-08-02", "2026-10-31"), "decision in ('approved','declined')", ["product_code"], num="decision='approved'"), r25=True)
add("Q230", ["M30"], {"R12": W["R12f"]},
    C("inst", P("2026-01-01", "2026-03-31"), "product_family='consumer lending'", [], num="ontime", pop="judged"))
add("Q232", ["M39", "M36", "M01"], {"R12": W["R12b"] + " (per month)", "R13": W["R13"]},
    C("accr", P("2026-01-01", "2026-03-31"), "true", [MON]), money=True)
add("Q233", ["M50"], {"R4": W["R4o"] + "; only Nov-Dec 2023 covered"}, cust="M50")
add("Q234", ["M39", "M36", "M01"], {"R13": W["R13"]}, C("accr", P("2025-01-01", "2025-12-31")), money=True)
