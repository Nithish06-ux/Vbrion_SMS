# Vbrion SMS | Phase 3 implementation and handover

31 December 2026 · Integration build · Local development and QA

## Release decision

Suitable for a controlled demonstration with fictional records. Keep production collections, payroll sign-off, external delivery and bank activity disabled pending the remaining checks below. This build does not transfer funds.

[Phase 2 recovery record](phase3_recovery.md) documents the pre-development gate. The integration branch is `integration/phase3-erp`, based on `ff390fd`. The recovered source and new work remain uncommitted. Stashes `8848351` and `376c834` are intact. No merge, push, downgrade or database recreation occurred.

## Architecture and files

The existing Next.js application uses the academic React Router shell. `frontend/src/academic/Operations.tsx` renders the authorized resource list, tools, forms, charts and transactions, using the same branch, year, theme and session as the academic pages. Shell.tsx, shared.tsx and Directory.tsx integrate the pages. The previous fees and combined HR demo links redirect to live screens. `frontend/tests/academic.test.jsx` includes responsive component checks.

The FastAPI entry point in `backend/app/main.py` includes `operations/api.py`. The router shares the academic School repository and Phase 1 identity, branch checks, tenant transaction and audit writer. Registry metadata in operations/core.py selects server-defined fields and SQL. Values are parameterized. Operations use SQLAlchemy Core against existing PostgreSQL tables. No second identity store or duplicate ORM schema was created. Services live in finance.py, hr.py and payroll.py. gateway.py handles test payments, notices.py supplies delivery and reports.py renders private exports. Other integration files include academic/configuration.py, academic/workflows.py, academic/jobs.py, core/config.py, requirements.txt, scripts/seed_operations.py, tests/test_operations.py and tests/test_db_integrity_and_rls.py.

## Database release

Both local development and sms_auth_test reached Alembic head `0014_operations_policy`. The migration count excludes the version table. Application tables increased from 108 to 126 and forced-RLS tables from 101 to 119. Before and after development migration there were 6 students, 5 employees, 2 fee invoices, 23 school users and no payroll runs. The seed ran only on the test database.

| Revision in backend/alembic/versions | Additions |
| --- | --- |
| 0010_operations | vendors, expenses, refund_reviews, bank_matches, accounts, financial_periods, collection key and indexes |
| 0011_workforce | designations, recruitment, contracts, appraisals, employee_documents, separations, correction_requests, leave maker and year |
| 0012_payroll | payroll_adjustments, payroll_rules and update guards for approved runs and payslips |
| 0013_delivery | gateway_orders, operation_notices |
| 0014_operations_policy | operations_policy for opt-in admission fees and office payroll access |

The new tables enforce tenant policy and branch foreign keys. Existing fee, invoice, payment, refund, ledger, student, employee, teacher, shift, leave, attendance, salary, payroll, payslip and notification tables remain the authoritative records. A payment applies to one invoice. The payment's receipt number identifies the receipt. Ledger postings share a journal number. Approvals write review state separately from append-only financial history. Migrations are forward-only. Use a verified backup and a maintenance window before applying to another installation.

## Access and operating instructions

| Role | Access |
| --- | --- |
| Platform administrator | Existing platform administration only. No implicit school finance access. |
| School admin | School setup and transactions within permitted branches. Can grant office payroll processing under Finance → Integration settings. |
| Principal | Management views, expense and refund review, leave decisions and payroll approval. |
| HR | Personnel workflows and existing payroll permissions. Teacher account creation requires school admin and user/role grants. |
| Office / accountant | Fees, receipts, journals, vendor and expense handling. Processing and disbursement require the separate branch setting. |
| Teacher | Own attendance, corrections, leave, balances and paid payslips. |
| Student | Own invoices, transactions and receipts. |
| Parent | Invoices, transactions and receipts of linked children. |

School module flags and permissions are evaluated at request time. Tenant context uses the restricted runtime role. School-level categories, components and leave types are shared across branches. Do not grant global setup rights to staff who should only administer one site. Search, downloads and PDF endpoints retain resource scope.

### Finance

1. Select branch and academic year. Create a category, then a class fee structure. Enter the total for the year and a due day between 1 and 28. Term schedules use configured term starts. Monthly and quarterly schedules split the net price in paise over the school year. Annual and one-time schedules produce one invoice.
2. Assign a student in that class with a discount amount and reason. Use zero and a standard fee reason when no discount applies. The same assignment cannot be issued twice. Optional admission assignment runs at conversion for staff with fee management rights. Check the active class structures before enabling it.
3. Collect partial or full payments with a unique transaction reference, including for cash. An invoice lock and tenant-wide collection key guard the balance and prevent duplicate submissions. To refund, submit a request against a receipt. A different authorized reviewer must approve it. Approval reopens the amount due and posts a reversing journal. No external refund is initiated.
4. Create vendors and submit expenses for independent review. Record a bank match using the noncash payment, exact amount and bank reference. Add custom accounts before entering a manual debit/credit journal. Trial balance groups ledger entries by account. Exports support PDF, CSV and XLSX up to 5,000 rows.
5. The dashboard uses invoice issue dates and the current student section, with class, section and invoice status filters. The search box filters the directory. Branch-wide expenses are not allocated by class. Collection charts show gross receipts. The monthly cash figure subtracts recorded refunds and approved expenses from receipts. It is a fee operations summary, not an audited cash flow statement.

### HR

Create departments and designations before employees. Teacher profiles reuse existing employee IDs in Academic → Teachers. Recruitment progresses from vacancy to application, screening, interview, selection and offer. Each row includes an applicant and interview date. Onboard an existing employee matching the offered email and record the reporting manager, end date and last four bank digits only. An authorized administrator can create a teacher login for a linked teacher profile, then use the existing password recovery flow. Other employee accounts use existing user administration.

Record same-day shifts and time pairs. Attendance calculates late arrival and overtime. Teachers can request corrections. Leave uses the selected academic year, quota, inclusive calendar dates and pending reservation. Approval inserts attendance and feeds the existing teacher availability check. Existing attendance on those dates causes a conflict instead of overwriting history. The requester may cancel pending leave. Reviewers cannot approve their own requests. Separation records notice dates, clearance and a settlement amount. Finalization on or after the last day preserves the employee record and deactivates eligible single-branch accounts. Multi-branch accounts require separate review.

Employee PDF uploads are stored in tenant-scoped PostgreSQL bytea and delivered as attachments after an access check. Validation includes MIME, PDF markers and a 5 MB limit. Only the bank suffix is stored with the contract.

### Payroll

Define earning and deduction components, then create an employee salary structure with basic salary and an effective date. Add fixed or percentage components against that structure. A later salary structure closes the previous open interval. Assign its components separately. Percentage rules override the component rate at the start of each salary segment. Use adjustments for manual overtime, incentives, advances, arrears or other one-off amounts.

Select a date in the payroll month. Processing creates one draft per branch and month with employee slips. Review Payroll preview before submitting. Gross is basic plus earnings. Net is gross less deductions. The calculation uses Decimal and NUMERIC, calendar-day proration, joining and exit dates, salary revisions, absences, unpaid leave and half days. A different admin or principal approves. Approval books the expense, salary payable and deductions. A processor other than the approver records the disbursement reference. This clears the net payable and makes paid slips available. Never enter a bank credential.

## Test results

- Recovery baseline passed 48 backend and 4 frontend tests. Final run passed 62 backend tests including 14 new operations tests. One Starlette test-client deprecation warning remained. Ruff passed on the operations package, new migrations, seed, jobs and operations tests.
- Coverage includes invoice generation, partial collection, duplicate references, refund and expense maker-checker, journal balance, private PDFs, teacher provisioning, shift corrections, leave, payroll arithmetic and approval, duplicate runs, own-slip restrictions, export permissions, role catalogs, simulated signed sandbox capture and replay. Existing tests exercise restricted runtime, forced tenant policies, cross-tenant reads and foreign keys, append-only grants and branch denial.
- Vitest passed 7 tests, including 3 jsdom cases at 375, 768 and 1440 pixels. React Router future-flag warnings remain. TypeScript and the Next.js production build passed.
- Login, dashboard and HTTP checks through the local production frontend passed for all eight roles. School routes checked for admin, principal, HR, office, teacher, student and parent were respectively 48, 42, 30, 17, 5, 3 and 3 operations pages, plus their available academic routes. HTTP checks verify routes and API responses, not complete visual rendering.
- The isolated fixture added 1,000 students, 100 teaching and 50 non-teaching employees, 1,000 assignments and invoices, 740 payment records, 3 approved expenses, 150 staff attendance rows, 10 leave requests and 150 paid slips. The second invocation made no changes. Calling the notification service twice after tests delivered 20 then 0 new events. No SMTP mail, live gateway transaction or bank transfer was sent.

## Local setup and handover

Use the existing PostgreSQL instance, local backend environment, restricted runtime role, JWT signing configuration and Redis URL. Never commit environment files. The built preview uses separate ports from the older services. For a fresh checkout of this integration work, run the commands in separate PowerShell terminals from the repository root. Check the configured target database before migration.

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```

```powershell
Set-Location frontend
npm.cmd ci
$env:FASTAPI_ORIGIN="http://127.0.0.1:8010"
$env:NEXT_DIST_DIR=".next-academic"
npm.cmd run build
.\node_modules\.bin\next.cmd start -H 127.0.0.1 -p 5174
```

Open [local login](http://127.0.0.1:5174/login). For frontend development use a separate dist directory and the existing dev command. To rerun tests, set DATABASE_URL and any configured runtime override to the isolated, migrated and demo-provisioned test database. Run `python -m pytest tests -q -p no:cacheprovider` inside the backend virtual environment and `npm.cmd run test:academic` inside frontend. Tests persist synthetic records and require a separate database.

For optional fixtures, use only a disposable local development or test database with the existing greenvalley-cbse demo tenant, demo role accounts and 2026–27 year. Enable DEMO_MODE and ALLOW_DEMO_SEED explicitly, then run `python -m scripts.seed_operations --development` from backend. It creates the OPSDEMO branch in one transaction and skips the entire branch if present. It does not repair partial manual changes. Remove the flags after use.

### Integrations

Run Redis on the configured address. In separate backend virtual environment terminals use `python -m celery -A app.academic.jobs:app worker --pool=solo -l INFO` and `python -m celery -A app.academic.jobs:app beat -l INFO`. The 15-minute task handles fee deadlines, receipts, leave decisions, attendance alerts, contract expiry, payroll review and payslip availability. Event and recipient keys suppress repeated in-app inserts. Email is opt-in via OPERATIONS_EMAIL and the existing SMTP parameters outside demo mode. Delivery uses STARTTLS. SMS and WhatsApp have an adapter contract only.

Razorpay is disabled unless development/test mode and RAZORPAY_KEY_ID (test prefix), RAZORPAY_KEY_SECRET and RAZORPAY_WEBHOOK_SECRET are configured on the backend. Only the checkout key ID and order information reach the authenticated client. For isolated sandbox verification, configure the payment.captured webhook for the relevant school at an HTTPS endpoint ending in `/api/v1/finance/razorpay/hook/{tenant_uuid}`. Use a dedicated test configuration per school. The endpoint authenticates the raw request body and compares the stored order, tenant, amount and currency. The browser callback cannot mark an invoice paid. See [Razorpay webhook verification](https://razorpay.com/docs/webhooks/validate-test/) and [checkout integration](https://razorpay.com/docs/payments/payment-gateway/web-integration/standard/integration-steps/).

## Open work and release risks

- The gateway order API was mocked. Validate end-to-end sandbox checkout, reconciliation of failed or excess captures, lost callbacks and actual settlement. No real payment, refund or banking service is enabled. Redis was unavailable locally. Celery worker, beat, email, provider callbacks and external deliverability require environment testing. Invoices and slip calculations are synchronous, as are on-demand PDF and spreadsheet exports. Queued document and report generation remain open.
- Finance has one invoice per payment, simple bank matching and two-line journals. Add bank statement import, allocation across invoices, period closing and locked reporting, full accounting statements, legacy transaction reconciliation and richer scholarship approvals. Existing payments without new collection keys need review. Historical reporting after student movement needs year-specific enrollment joins.
- Recruitment uses a single candidate record per pipeline. Expand vacancy and interview history, shift rosters, independent contract renewal, leave cancellation after approval and final settlement posting. Staff entry uses paired clock times. Overnight shifts and self-service punches remain open. File validation is basic. Add malware scanning and retention controls. The letters are templates and signature lines are unsigned.
- Payroll includes active salary assignments and assumes unmarked days are payable. Missing assignments are excluded. Overtime is a manual adjustment. Add exception review, draft recalculation, rejected-run resubmission, full working-day calendars, within-segment rate changes, formula ceilings, statutory validation, loan schedules, authenticated signatures and approval revocation controls before operational use. No rates are hardcoded.
- Finish real-browser, accessibility and device testing, high-volume concurrency and performance tests, granular authorization review and a full security assessment. Use a dedicated QA database. Keep production release blocked until the remaining financial and payroll policies are agreed and tested.

## API and page reference

Each resource below has a frontend route `/academic/{area}_{key}` and GET API `/api/v1/{area}/{key}`. Supply branch UUID and year UUID in the query string. Optional q, offset and limit support server search and pagination. Finance invoice views accept cls, sec, start, end and status. GET returns rows, fields, total, metrics, actions, filters, charts and activity. The server controls which forms and transitions a user receives.

POST to the resource using the specified keys as string values. A suffix after a field name identifies its type, relationship or allowed values. GET fields provide scoped options. PUT on `/{id}` is available only for editable setup resources. Use POST `/{id}/{action}` for workflow transitions such as approve, reject, cancel, submit, clear or finalize. Record exports use GET `/export/{pdf|csv|xlsx}` with optional record UUID for individual documents. Employee uploads instead use POST `/api/v1/hr/documents/upload` with multipart employee_id, title and content. Download with GET `/api/v1/hr/documents/{id}/download`. Sandbox checkout uses POST `/api/v1/finance/razorpay/orders/{invoice}`. Authentication uses existing sessions and CSRF or bearer credentials. The signed webhook is the provider-only exception.

### Finance

| Key | Page | Form fields | PUT |
| --- | --- | --- | --- |
| overview | Finance overview | Read or workflow | No |
| categories | Fee categories | category_code category_name | Yes |
| structures | Fee structures | structure_name class_id:class fee_category_id:category amount:money frequency:monthly / quarterly / term / annual / one_time due_day:number | Yes |
| assignments | Assignments & concessions | student_id:student fee_structure_id:structure discount_amount:money concession_reason | No |
| invoices | Student invoices | Read or workflow | No |
| outstanding | Outstanding fees | Read or workflow | No |
| collection | Fee collection | invoice_id:invoice amount:money payment_method:cash / upi / card / bank_transfer / cheque transaction_reference | No |
| transactions | Payment transactions | Read or workflow | No |
| receipts | Receipts | Read or workflow | No |
| refunds | Refunds | payment_id:payment amount:money reason | No |
| vendors | Vendors | name contact | No |
| expenses | Expenses | vendor_id:vendor reference category expense_date:date amount:money | No |
| accounts | Chart of accounts | code name kind:asset / liability / equity / income / expense | No |
| reconciliation | Bank reconciliation | payment_id:payment bank_reference amount:money | No |
| ledger | General ledger | debit:account credit:account amount:money narration | No |
| reports | Trial balance | Read or workflow | No |
| settings | Financial periods | starts:date ends:date | No |
| policy | Integration settings | auto_assign:yes / no office_payroll:yes / no | No |

### Hr

| Key | Page | Form fields | PUT |
| --- | --- | --- | --- |
| overview | HR overview | Read or workflow | No |
| employees | Employee directory | employee_code first_name last_name email phone joining_date:date department_id:department designation:designation qualifications | Yes |
| profiles | Employee profiles | Read or workflow | No |
| departments | Departments | dept_code dept_name | Yes |
| designations | Designations | name | No |
| recruitment | Recruitment | position candidate email interview_at:datetime-local | No |
| onboarding | Onboarding | recruitment_id:offer employee_id:employee manager_id:employee expires:date bank_last_four | No |
| documents | Employee documents | employee_id:employee title content:file | No |
| reports | HR reports | Read or workflow | No |
| separation | Employee separation | employee_id:employee notice_date:date last_day:date settlement:money | No |
| shifts | Shift management | shift_code shift_name start_time:time end_time:time grace_minutes:number | Yes |
| attendance | Staff attendance | employee_id:employee shift_id:shift attendance_date:date status:present / absent / half_day / holiday / weekend check_in_at:time check_out_at:time | No |
| corrections | Correction requests | employee_id:employee attendance_date:date requested_status:present / late / absent / half_day reason | No |
| settings | Leave types | leave_code leave_name annual_quota:number is_paid:yes / no | Yes |
| leave | Leave management | employee_id:employee leave_type_id:leave start_date:date end_date:date reason | No |
| balances | Leave balances | Read or workflow | No |
| appraisals | Performance appraisal | employee_id:employee review_date:date score:number feedback | No |

### Payroll

| Key | Page | Form fields | PUT |
| --- | --- | --- | --- |
| overview | Payroll overview | Read or workflow | No |
| components | Salary components | component_code component_name component_type:earning / deduction calculation_type:fixed / percent_of_basic | Yes |
| structures | Salary structures | employee_id:employee effective_from:date basic_salary:money | No |
| salaries | Employee salaries | salary_structure_id:salary salary_component_id:component amount_or_percent:money | No |
| adjustments | Adjustments | employee_id:employee payroll_month:date kind:earning / deduction label amount:money | No |
| processing | Payroll processing | payroll_month:date | No |
| approvals | Payroll approvals | Read or workflow | No |
| disbursement | Salary disbursement | run_id:approved payment_reference | No |
| payslips | Payslips | Read or workflow | No |
| preview | Payroll preview | Read or workflow | No |
| deductions | Deductions | Read or workflow | No |
| reports | Payroll reports | Read or workflow | No |
| settings | Payroll rules | component_id:component effective_from:date rate:money | No |

