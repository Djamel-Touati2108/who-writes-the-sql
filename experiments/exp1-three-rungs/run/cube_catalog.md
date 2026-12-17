Members you may use. Names are cube.member. Measures already apply the business rules.

### customers
One row per customer. Internal test accounts (email ending in @test.northbank.ca) are already removed. Region is the province of the current address (addresses row with valid_to null).
- customers.customer_count (measure, number): Number of non-test customers on file. This is NOT active customers. For that, use balance_snapshots.active_customers.
- customers.customer_id (dimension, number): Customer identifier.
- customers.region (dimension, string): Region: province code (ON, QC, BC, AB, NS) of the customer's current address. This is the region for every metric. A loan's region is its customer's region. Always the current address, even for past dates. Null if the customer has no current address.
- customers.segment (dimension, string): Customer segment, 'retail' or 'small_business'.
- customers.onboarding_province_code (dimension, string): Province at onboarding, kept for history. NOT the region. Do not use for regional reporting. Use customers.region instead.
- customers.current_city (dimension, string): City of the customer's current address.
- customers.created_at (dimension, time): Date the customer record was created.

### officers
Loan officers and the city of their branch.
- officers.officer_id (dimension, number): Loan officer identifier.
- officers.full_name (dimension, string): Loan officer name.
- officers.branch_city (dimension, string): City of the officer's branch. Use it to break loan metrics down by branch city.

### loans
One row per loan, test accounts removed. Holds origination metrics (filter by loans.orig_date) and charge-offs (filter by loans.closed_date). Money measures are in dollars.
- loans.new_loan_count (measure, number): New loans: number of loans. Filter the period with a timeDimension on loans.orig_date. Without a date filter, it counts all loans ever originated.
- loans.new_loan_volume (measure, number): New loan volume in dollars (sum of principal). Filter the period on loans.orig_date.
- loans.weighted_average_rate (measure, number): Principal-weighted average annual rate, as a percentage, of loans originated in the period. Filter the period on loans.orig_date.
- loans.charge_offs (measure, number): Charge-offs in dollars: sum of charged_off_amount for loans with status charged_off. Filter the period on loans.closed_date.
- loans.loan_id (dimension, number): Loan identifier.
- loans.product_code (dimension, string): Product code, one of MTG, AUTO, PERS, SBL.
- loans.product_name (dimension, string): Product name (Mortgage, Auto loan, Personal loan, Small-business loan).
- loans.status (dimension, string): Loan status: 'active', 'paid_off' or 'charged_off'. Do not use this to count active loans. Active is defined by the balance snapshot (balance_snapshots.active_loans).
- loans.term_months (dimension, number): Loan term in months.
- loans.annual_rate_percent (dimension, number): Annual rate of this loan as a percentage (annual_rate_bps / 100).
- loans.principal_dollars (dimension, number): Principal of this loan in dollars.
- loans.orig_date (dimension, time): Origination date. Use it as the period filter for new_loan_count, new_loan_volume and weighted_average_rate.
- loans.orig_fiscal_year (dimension, number): Fiscal year of origination (year starts 1 November; FY2026 = 2025-11-01 to 2026-10-31).
- loans.orig_fiscal_quarter (dimension, string): Fiscal quarter of origination, e.g. 'FY2026-Q1' (Q1 Nov-Jan, Q2 Feb-Apr, Q3 May-Jul, Q4 Aug-Oct).
- loans.closed_date (dimension, time): Date the loan closed (null if open). Use it as the period filter for charge_offs.
- loans.closed_fiscal_year (dimension, number): Fiscal year of the closed date (year starts 1 November).
- loans.closed_fiscal_quarter (dimension, string): Fiscal quarter of the closed date, e.g. 'FY2026-Q4'.

### balance_snapshots
Month-end loan balance snapshots, one row per loan per month-end, test accounts removed. Every measure here is "as of" a snapshot date. Pin balance_snapshots.snapshot_date to one day, or use granularity month or day. Never aggregate across several snapshot dates.
- balance_snapshots.outstanding_balance (measure, number): Outstanding balance in dollars as of the snapshot date (sum of all balances for that date).
- balance_snapshots.active_loans (measure, number): Active loans as of the snapshot date (snapshot row with balance greater than 0).
- balance_snapshots.active_customers (measure, number): Distinct customers with at least one active loan as of the snapshot date.
- balance_snapshots.delinquent_loans_90d (measure, number): Active loans with days_past_due of 90 or more as of the snapshot date. Numerator of delinquency_rate_90d.
- balance_snapshots.delinquency_rate_90d (measure, number): 90-day delinquency rate, as a percentage: share of active loans with days_past_due of 90 or more, counted by loans (not balance), as of the snapshot date.
- balance_snapshots.delinquent_balance_90d (measure, number): 90-day delinquent balance in dollars, from active loans with days_past_due of 90 or more, as of the snapshot date.
- balance_snapshots.snapshot_date (dimension, time): Month-end snapshot date. For "as of" a date, use dateRange [d, d]. The latest snapshot is 2026-09-30. Use granularity day or month only.
- balance_snapshots.loan_id (dimension, number): Loan identifier of the snapshot row.
- balance_snapshots.days_past_due (dimension, number): Days past due on the snapshot date.
- balance_snapshots.snapshot_fiscal_year (dimension, number): Fiscal year of the snapshot date. A fiscal year holds 12 snapshot dates. Never group balance measures by this alone. Combine it with a single snapshot date or with is_fiscal_quarter_end.
- balance_snapshots.snapshot_fiscal_quarter (dimension, string): Fiscal quarter of the snapshot date, e.g. 'FY2026-Q3'. A quarter holds 3 snapshot dates. For the quarter-end figure, also filter is_fiscal_quarter_end = true.
- balance_snapshots.is_fiscal_quarter_end (dimension, boolean): True if the snapshot date ends a fiscal quarter (end of Jan, Apr, Jul, Oct). October is also fiscal year end.
- balance_snapshots.is_calendar_quarter_end (dimension, boolean): True if the snapshot date ends a calendar quarter (end of Mar, Jun, Sep, Dec). December is also calendar year end.

### payments
One row per scheduled installment, test accounts removed. paid_date is null if unpaid. Status is 'posted' or 'reversed' (reversed = bounced).
- payments.collections (measure, number): Collections in dollars: posted payments with a paid_date. Reversed payments are excluded. Filter the period on payments.paid_date.
- payments.payment_id (dimension, number): Payment (installment) identifier.
- payments.status (dimension, string): Payment status, 'posted' or 'reversed'. Reversed payments bounced.
- payments.due_date (dimension, time): Date the installment was due. Not the period filter for collections.
- payments.paid_date (dimension, time): Date the installment was paid (null if unpaid). Use it as the period filter for collections.
- payments.paid_fiscal_year (dimension, number): Fiscal year of paid_date (year starts 1 November).
- payments.paid_fiscal_quarter (dimension, string): Fiscal quarter of paid_date, e.g. 'FY2026-Q2'.

### loan_collateral
Collateral items, zero or more per loan, test accounts removed. There is no join from loans to this cube, so loan measures cannot be grouped by collateral, which would repeat loans.
- loan_collateral.collateral_item_count (measure, number): Number of collateral items. Not a business metric in the manual.
- loan_collateral.appraised_value (measure, number): Sum of appraised value of collateral items in dollars. Not a business metric in the manual.
- loan_collateral.collateral_id (dimension, number): Collateral item identifier.
- loan_collateral.collateral_type (dimension, string): Type of collateral item.

### support_calls
Customer calls to the support line, test accounts removed.
- support_calls.call_count (measure, number): Number of support calls. Not a business metric defined in the manual.
- support_calls.call_id (dimension, number): Support call identifier.
- support_calls.call_ts (dimension, time): Timestamp of the call.
- support_calls.reason_code (dimension, string): Reason code of the call.
