# Vbrion School Management System

**Project handover · Phases 1 and 2 · 29 December 2026**

The school portal supports sign-in, school and user administration, and academic workflows from application intake through result publication. The current implementation runs locally against PostgreSQL. The release still needs real-browser testing, live queue verification and operational hardening before production use.

| Snapshot | Verified scope |
| --- | --- |
| Identities | Seven school roles and a separate platform Super Admin |
| Academic workspace | 26 catalog pages, plus the academic dashboard |
| FastAPI | 48 HTTP operations across 40 paths, including health checks |
| PostgreSQL | 108 base tables in the `sms` schema excluding Alembic history. 101 have row-level security enabled and forced |
| Migration head | `0009_academic_periods` on the local development and isolated test databases |
| Latest recorded test runs | 48 backend tests and 4 frontend component tests passed. Next.js production build passed |

**Find your section** · [Run locally](#run-locally) · [Roles](#accounts-and-access) · [Phase 1](#phase-1-identity-and-administration) · [Phase 2](#phase-2-academic-management) · [Architecture](#architecture-and-source-map) · [Database](#database-changes) · [API](#api-reference) · [Verification](#verification-record) · [Open work](#open-work)

## Run locally

Use Windows PowerShell in the repository root. The examples assume the existing PostgreSQL installation, configured backend environment and installed dependencies. For a new checkout, follow the [environment and installation guide](auth_rbac.md). The first migration extends an existing SMS core schema. An empty PostgreSQL database needs the original baseline before running Alembic.

| Service | Default | Alternate Phase 2 preview |
| --- | --- | --- |
| Login | [localhost:5173/login](http://localhost:5173/login) | [127.0.0.1:5174/login](http://127.0.0.1:5174/login) |
| FastAPI documentation | [127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | [127.0.0.1:8010/docs](http://127.0.0.1:8010/docs) |

Use one matching frontend and API pair. The alternate ports were used while earlier processes occupied the defaults. See the [alternate startup commands](academic_management.md#run-locally-in-vs-code) to run that pair.

**Terminal 1 — FastAPI**

```powershell
Set-Location backend
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload --reload-dir app
```

**Terminal 2 — Next.js**

```powershell
Set-Location frontend
$env:FASTAPI_ORIGIN = "http://127.0.0.1:8000"
npm.cmd run dev
```

Open the login page and select your school. For the local demo, start with the school administrator to explore setup and the principal to review approval workflows. Run `npm.cmd run build` with the development server stopped if both use the same Next.js output directory.

### If the academic header shows “Not Found”

This occurred when the frontend on port 5173 reached an outdated FastAPI process on port 8000. The running process answered health checks but lacked the academic router. Restarting the project API with the current code resolved the error.

```powershell
$api = "http://127.0.0.1:8000"
Invoke-RestMethod "$api/health"
Invoke-RestMethod "$api/db-health"
(Invoke-RestMethod "$api/openapi.json").paths.PSObject.Properties.Name |
    Select-String "/api/v1/academic/context"
```

If the route is missing, check which project owns the port and restart the intended API. If it exists, confirm the frontend's `FASTAPI_ORIGIN` and restart the frontend after changing it. Sign in again if keys have changed. An unauthenticated context request with a valid branch UUID should return 401. A signed-in user with an assigned branch should receive the available years and pages.

## Accounts and access

The development school is **Greenfield International School**, Main Campus, academic year **2026–27**. Select `greenfield` for school accounts and `platform` for the Super Admin. Suresh Kumar is linked to Aditya Kumar through the guardian mapping.

| Role and fictional profile | Local email | Dashboard | Main access |
| --- | --- | --- | --- |
| Super Admin · Arjun Mehta | superadmin@school.test | `/super-admin/dashboard` | School directory, subscriptions, suspension and module entitlements |
| School Admin · Karthik Raman | admin@school.test | `/admin/dashboard` | School setup, users, role grants, academic records and timetable |
| Principal · Dr. Lakshmi Narayanan | principal@school.test | `/principal/dashboard` | Academic overview, approvals, exam configuration and publication |
| HR Manager · Priya Krishnan | hr@school.test | `/hr/dashboard` | Departments, employee records and teacher profiles |
| Office · Vignesh Raj | office@school.test | `/office/dashboard` | Applications, enrollment, students and guardian records |
| Teacher · Divya Suresh | teacher@school.test | `/teacher/dashboard` | Assigned students, attendance, timetable and marks |
| Student · Aditya Kumar | student@school.test | `/student/dashboard` | Personal record, attendance, timetable and published results |
| Parent · Suresh Kumar | parent@school.test | `/parent/dashboard` | Linked children, attendance, timetable and published results |

This table describes default responsibilities. Access also depends on active membership, branch, permissions, module availability and record ownership. The [academic catalog](../backend/app/academic/catalog.py) defines page-level eligibility. The server checks authorization on every request.

### Demo and signing configuration

- Local passwords belong in the ignored `backend/.env.demo`. The [example](../backend/.env.demo.example) lists the required variables. The development cards prefill school and email. Enter the password separately.
- Seeding requires a local development or test database and explicit `DEMO_MODE=true` and `ALLOW_DEMO_SEED=true`. Repeating the seed restores the catalog and updates demo credentials and account status. Run it only when that reset is intended.
- The existing eight development accounts were verified. Repeated seeding was tested separately on `sms_auth_test`. PostgreSQL stores Argon2id hashes.
- Two independent signing secrets were generated in the ignored `backend/.env`. FastAPI uses `AUTH_SIGNING_KEY` when configured and otherwise uses `JWT_SECRET`. The retained Node.js implementation reads `JWT_SECRET`. Neither key has an automatic expiry. Replacing a key and restarting its service invalidates tokens signed with the previous value.
- The default access JWT lasts 30 minutes. Each refresh JWT lasts seven days. Rotation replaces the refresh session and invalidates the previous access token. Logout revokes the session. These time limits are independent of the key lifetime.

## Phase 1. Identity and administration

| Delivered area | Behavior |
| --- | --- |
| Sign-in | School selector, email and password validation, visibility toggle, loading and error states, role-based routing and session restoration |
| Account security | HttpOnly cookies, double-submit CSRF checks for cookie mutations, JWT rotation, revocation, login attempts, per-process rate limiting and password changes |
| Recovery | One-time school reset codes stored as digests, local preview in demo mode, SMTP delivery path outside demo mode and administrator-initiated resets |
| User management | `/admin/users` shows counts, search, status, role and branch filters, pagination, creation, editing, role assignment, activation, deactivation, reset and activity history |
| Authorization | Role mappings, permission dependencies, school-specific overrides, self-privilege restrictions, platform separation and audit events |
| Platform console | Create and update schools, set subscription plans, inspect active-user counts, enable entitled modules and suspend schools |
| Tenant boundaries | Validated school membership, transaction-local tenant context, restricted runtime role, branch checks and PostgreSQL row-level security |

The [Phase 1 guide](auth_rbac.md) covers session headers, credentials, environment settings, setup and testing.

## Phase 2. Academic management

### Interface and navigation

The Next.js Pages Router mounts the existing React Router application. New academic pages use TypeScript, Tailwind CSS, Inter, Lucide icons, Recharts, React Hook Form, Zod and a shared shadcn-style button. Existing JSX screens remain in the repository.

The shared shell provides an indigo sidebar, collapsible groups, mobile drawer, school and branch identity, year selection, scoped search, notifications, theme switching, profile and logout. Shared forms and directories handle validation, loading, empty and error states, status badges, sorting, filtering, pagination, confirmations and save feedback. The previous illustrative dashboard views are development-only.

### Pages and workflows

| Area | What a user can do |
| --- | --- |
| Academic dashboard | Admins and principals can inspect student, teacher and class counts, today's attendance, pending applications and upcoming exams. Charts show attendance, class distribution, applications and published marks. Lists show events, notices, approvals and recent applications. Missing attendance displays as unavailable. |
| School configuration | Edit contact information, HTTPS logo URL, education board, branches, holidays, events, working days, timings, substitution policy and school-level module opt-outs. Platform-disabled modules remain unavailable. |
| Academic master | Maintain years, terms, classes, sections, classrooms, subjects, curriculum and teacher allocations. Database rules reject duplicate identities and overlapping schedules. |
| Teachers | Create departments and employees, link a teacher profile to an employee, view cards or a table, allocate subjects, assign class advisors and inspect teaching schedules. |
| Admissions | Track enquiries in a table or Kanban view, collect applicant and guardian information, upload supporting documents, verify, approve or reject, confirm receipt of payment and convert to enrollment. |
| Students | Register and edit students, search by name or admission number, filter by class and section, export CSV and open a profile. Authorized tabs include academic details, guardians, attendance, published results, invoices, documents, medical information and activity. |
| Parents | Maintain contacts and communication preferences, link multiple guardians and children, and designate primary, emergency, pickup and fee responsibilities. |
| Attendance | Select a date and section, mark a day or period, apply bulk changes, confirm submission, inspect history and review absence-notification status. Approved leave uses the database value `excused`. An unmarked row has no saved status. |
| Timetable | Configure periods and weekly slots, filter by section, teacher or classroom, detect conflicts and request an eligible substitute. School policy determines automatic or principal approval. |
| Exams | Configure exam types, schedules, subject allocations and grade bands. Assigned teachers enter and revise marks. Principals approve complete submissions and publish results. Report previews show subject marks and totals. |

### Three end-to-end workflows

1. **Enrollment.** An administrator or office user creates an enquiry, submits it and uploads supporting documents. Verification moves it to principal review. After approval, staff confirm receipt of the admission fee, choose a matching section and supply an admission number. Conversion creates the student, enrollment and guardian link. A second conversion is rejected.
2. **Attendance.** Open a register while connected. Choose a section and optionally a period, mark students and confirm. The browser stores pending submissions in IndexedDB with an author, school, branch, year and request ID. The server records receipts to prevent duplicate writes and checks row versions for conflicts. Retry from the original account and context. Review unsynced work before discarding it.
3. **Results.** A principal sets up the exam and its schedules. Teachers submit marks for assigned subjects and sections. Approval checks completeness, locks the marks and creates report cards. Publication releases results to the student and authorized guardians. Approval alone does not make results visible to families.

## Architecture and source map

The browser calls the same-origin `/api` proxy. Next.js forwards requests to FastAPI. Authentication resolves the principal and school before academic services query PostgreSQL through SQLAlchemy. Platform administration and school transactions use separate access paths. Celery uses Redis for periodic in-app absence notifications when those services are running.

| Location | Responsibility |
| --- | --- |
| [FastAPI entry point](../backend/app/main.py) and [API routers](../backend/app/api/v1/) | Health, authentication, users, roles, platform operations, scoped access and academic routes |
| [Core services](../backend/app/core/) | Settings, security, database access, rate limiting and SMTP |
| [Academic backend](../backend/app/academic/) | Catalog, scope repository, validation, directory queries, dashboard, configuration, workflow transitions, attendance and jobs |
| [SQLAlchemy models](../backend/app/models/) and [academic additions](../backend/app/academic/models.py) | Existing school and business entities plus calendar, attachments, attendance receipts and period definitions |
| [Alembic revisions](../backend/alembic/versions/) and [SQL](../backend/sql/) | Schema changes, RLS policies, constraints, grants and indexes |
| [Seed scripts](../backend/scripts/) | Role and permission catalog, local demo accounts and synthetic fixtures |
| [Next.js pages](../frontend/pages/), [routing](../frontend/src/App.jsx) and [proxy](../frontend/next.config.mjs) | Browser entry, application routes and backend forwarding |
| [Authentication context](../frontend/src/context/AuthContext.jsx) and [HTTP client](../frontend/src/api/axiosClient.js) | Session restoration, role mapping, CSRF headers and refresh retries |
| [Academic UI](../frontend/src/academic/) | Shell, theme, dashboard, role home, directory, forms, details, attendance and shared components |
| [Administration](../frontend/src/pages/admin/) and [login](../frontend/src/pages/auth/Login.jsx) | User directory, school editor and sign-in |
| [API and database tests](../backend/tests/) and [UI tests](../frontend/tests/academic.test.jsx) | Regression, authorization, database, workflow and component checks |

## Database changes

Migration numbers describe database history. Several business areas have schema support without a complete application workflow.

| Revision | Change |
| --- | --- |
| 0001 | Extended the existing school, account and security schema |
| 0002 | Added people, academics, admissions, enrollment, guardians, timetable and attendance structures |
| 0003 | Added examination, fee and HR structures |
| 0004 | Added operations structures |
| 0005 | Added LMS, communication and AI structures and supporting database policies |
| 0006 | Extended authentication and user management, including platform refresh sessions |
| 0007 | Added `tenant_role_permissions` and the `effective_permissions` view for school-specific grants |
| 0008 | Added `academic_events`, `academic_files` and `attendance_receipts`, tenant-aware attachment references, class and section uniqueness, and substitution constraints |
| 0009 | Added `academic_periods` with branch/year uniqueness, time checks and overlap exclusion |

See the [database design notes](database/README.md) and [data dictionary](database/data_dictionary.md) for the earlier schema. The Alembic revisions describe subsequent changes.

## API reference

Health endpoints are `GET /health` and `GET /db-health`. The remaining groups use `/api/v1`. The running server exposes schemas at `/openapi.json` and an interactive reference at `/docs`.

| Prefix or resource | Main operations |
| --- | --- |
| `/auth` | School selection, demo hints, login, refresh, logout, profile read/update, forgot/reset/change password |
| `/users`, `/branches` | Directory, creation, detail, editing, status, role replacement, reset issuance and branch list |
| `/roles`, `/permissions` | Read roles and permission catalog, inspect and replace school-specific grants |
| `/platform/schools` | List, create and update schools |
| `/sections`, `/students`, `/parents/me/children` | Assigned rosters and subjects, restricted student records and linked children |
| `/academic` | Context, dashboard, settings, search, resource directories, profiles, files, admission transitions, attendance, substitute approval and exam approval/publication |

For exact methods and parameters, see the [identity endpoint list](auth_rbac.md) and [academic API table](academic_management.md#api). Branch and academic-year selections narrow access within the authenticated tenant. The client does not choose the tenant by supplying an arbitrary tenant ID.

## Verification record

The following results describe the implementation session. They are not a continuous health monitor.

| Check | Result and evidence |
| --- | --- |
| Backend regression suite | **48 passed** on the isolated `sms_auth_test` database. This total includes the earlier 32 authentication and database tests. One Starlette test-client deprecation warning remained. |
| Identity | All eight demo logins returned their expected dashboard paths. Tests covered wrong passwords, deactivated accounts, token expiry, rotation, CSRF, logout, password recovery and restricted privilege changes. |
| Data isolation | Tests covered forced RLS, restricted runtime privileges, cross-tenant and branch denial, scoped search, teacher assignments, student self-access, guardian links, protected documents and unpublished results. |
| Workflow tests | Covered repeated seeding, school settings, class conflicts, period overlaps, attendance retries and delivery function, enrollment, substitutions, marks revision, approval and publication. |
| UI component suite | **4 passed** using Vitest, jsdom and fake IndexedDB. Covered numeric editing, keyboard validation/submission, search and theme controls, and stable offline retry IDs. React Router future-flag warnings remained. |
| Build and HTTP | Next.js production compilation passed. The preview proxy returned 200 for login and authorized academic endpoints for all seven school roles. Unauthenticated context access returned 401. |
| Port 5173 repair | Teacher login, context loading for 2026–27 and logout each returned 200 using localhost, IPv4 and IPv6 loopback after the API restart. |
| Accessibility | Selected palette pairs were checked numerically. Primary button text measured 6.29:1 and light body text 17.06:1. Component tests exercised keyboard entry. Full visual and assistive-technology review remains open. |

To reproduce the test runs, follow the [isolated test commands](academic_management.md#verification). The test suite writes fixtures. Keep both database connections scoped to the separate test database.

## Open work

| Area | Remaining verification or implementation |
| --- | --- |
| Browser and accessibility | Check real desktop, tablet and mobile layouts, focus order, screen readers, dark mode and the complete browser sign-in flow. No browser was available during implementation. |
| Background services | Exercise Redis, Celery worker and Beat together. Docker Desktop was unavailable. Only the database delivery function was tested. [Worker instructions](academic_management.md#background-delivery) |
| Offline attendance | The loaded register supports offline submission and retry. Cold starts without connectivity and synchronization after closing the page are unsupported. Review shared-device storage policy. |
| Scheduling and reports | Scheduling uses forms. Drag-and-drop and signed printable report cards remain open. Directory filtering and pagination currently operate on authorized results in the browser. |
| External services | Validate SMTP delivery, add document malware scanning and retention controls, and integrate a payment provider if funds must be collected. The admission workflow currently records payment confirmation. |
| Deployment | Disable demos, use HTTPS, configure independent secrets and restricted runtime credentials, review privileged database access and deploy a shared rate limit for multiple workers. |
| Broader modules | Existing operational, finance, LMS and AI schema or demo screens do not establish production readiness. Review those modules separately before rollout. |
