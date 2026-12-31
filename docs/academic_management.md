# Phase 2 academic management

## Run locally in VS Code

Use two PowerShell terminals at the repository root. PostgreSQL must have the original SMS core schema. See [Phase 1 setup](auth_rbac.md) for the existing local credentials, environment variables and separate test database. Migrations 0008 and 0009 extend the database at 0007. They do not load demonstration data.

Backend

```powershell
Set-Location backend
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8010 --reload
```

Frontend

```powershell
Set-Location frontend
npm.cmd ci
$env:FASTAPI_ORIGIN = "http://127.0.0.1:8010"
$env:NEXT_DIST_DIR = ".next-academic"
.\node_modules\.bin\next.cmd dev --hostname 127.0.0.1 --port 5174
```

Open [login](http://127.0.0.1:5174/login) and [OpenAPI](http://127.0.0.1:8010/docs). The alternative ports allow the old services on 5173 and 8000 to stay up. Stop any preview already bound to the selected ports before restarting it. The default npm development script still uses 5173 and proxies to 8000.

To run a production compilation, stop the development server using the same output directory, set the same two environment variables and run `npm.cmd run build` followed by `.\node_modules\.bin\next.cmd start -H 127.0.0.1 -p 5174`. Production builds hide demo cards. Never enable demo credentials on an exposed deployment.

## Workflows

The shell in frontend/src/academic/Shell.tsx uses the authenticated user's branches, school, year, permissions and modules. Admin and principal land on the academic overview. Other school roles have authorized shortcuts and notifications. Previous illustrative dashboard pages are reachable as development-only demo overviews. The platform administration shell remains separate.

- School configuration covers branding through an HTTPS logo URL, school contacts, board, working days, timings, branches, events, holidays, substitution policy and school-level opt-outs for entitled modules. A platform-disabled module cannot be enabled by a school. The existing four module tiers come from sms.modules. Sign in again after changing branch membership.
- Start with academic years, terms, classes, classrooms, departments and subjects. Sections link the class, year, classroom and advisor. Create an employee first, then select the employee when creating a teacher. Teacher allocation links an active section and subject.
- Office or school admin creates an enquiry, submits it, attaches supporting documents and verifies them. The principal approves or rejects. Confirm receipt of the fee separately before converting to a student, enrollment and guardian. The confirmation records an existing payment. It does not capture funds. Documents are private database attachments with a 5 MiB limit and file signature checks. Production uploads still need malware scanning and retention policy review.
- The student directory includes export, section and class filters and role-dependent tabs. A guardian link is identified by student and parent. Multiple links are supported. Marking a guardian as a fee payer does not itself grant application permissions.
- Attendance uses the loaded register. Leave the period blank for daily attendance. Blank status means no stored mark and does not erase a submitted mark. Offline changes are queued in IndexedDB after confirmation, bound to the current user, school, branch and year. Reopen the same register context to retry a pending submission. A conflict requires review before the queue is discarded. Offline cold start and background synchronization after closing the page are not supported.
- Period definitions constrain configured slot times. The weekly grid uses a Monday-to-Sunday order. The server enforces assignment checks and the existing PostgreSQL exclusions. A substitution request selects an available teacher for the subject. It remains pending until principal approval unless the school opts into automatic approval.
- Principals configure exam types from the existing enum, schedules and grade bands. Teachers submit marks for assigned section and subject combinations. Approval requires submitted marks and locks the results. Publication releases the results to linked accounts. The Report view groups visible results and totals. It is a preview, not a signed PDF.

## API

All paths below are relative to /api/v1/academic. Send branch and year UUIDs as query parameters. The authenticated principal supplies the tenant and must have the requested branch. The context endpoint only needs branch. Keep the Phase 1 CSRF header for cookie-authenticated mutations.

| Method and path | Purpose |
| --- | --- |
| GET /context | Allowed pages, write access, years, branding and notifications |
| GET /dashboard | Branch and year aggregates for admin and principal |
| GET /search?q=... | Scoped search across available resources |
| GET, PUT /settings | Configuration and school module opt-outs |
| GET, POST /records/{key} | Directory, field definitions and creation |
| PUT /records/{key}/{id} | Validated edit, including status where supported |
| GET /profiles/{key}/{id} | Role-specific profile tabs |
| POST /admissions/{id}/advance | submit, verify, approve, reject, paid or enroll |
| POST /files/{key}/{id} | Upload a PDF, JPEG or PNG in multipart field file |
| GET /files/{key}/{id}/{file_id} | Authorized download |
| GET /attendance?day=YYYY-MM-DD | Register, with optional period |
| GET /attendance/history?student=... | Individual history |
| POST /attendance | Bulk submission with actor_id, request_id, section_id, date_marked, optional period, marks and versions |
| POST /substitutions/{id}/approve | Recheck availability and approve |
| POST /exams/{id}/approve | Approve submitted results and generate report cards |
| POST /exams/{id}/publish | Publish approved results and cards |

The catalog in backend/app/academic/catalog.py is the resource allowlist. Resource keys match the table names for branches, academic_events, academic_years, academic_terms, classes, sections, subjects, classrooms, class_curriculum, teacher_assignments, departments, employees, teachers, admissions, students, parents, student_guardians, academic_periods, timetable_slots, timetable_substitutions, exams, exam_schedules, grading_scales and exam_results. Responses are scoped on the server before browser sorting, search, filtering, pagination and export.

## Background delivery

Configure REDIS_URL in backend/.env. With Docker Desktop running, start only Redis from the project root using `docker.exe compose up -d redis`. Start these commands from backend in separate terminals for local development. Use a dedicated Redis broker per environment. The periodic job checks pending absences once a minute and inserts in-app notices for active linked accounts.

```powershell
.\.venv\Scripts\python.exe -m celery -A app.academic.jobs:app worker --pool=solo --loglevel=INFO
.\.venv\Scripts\python.exe -m celery -A app.academic.jobs:app beat --loglevel=INFO
```

## Verification

Run this only in a separate terminal configured for the isolated fixture database. The tests write synthetic records and need the Greenfield, Green Valley and Meridian fixtures described in Phase 1. Never run the workflow tests on production or the normal local database.

```powershell
Set-Location backend
$py = ".\.venv\Scripts\python.exe"
$env:PYTHONPATH = "."
$testUrl = & $py -c "from app.api.v1.deps import owner_engine as e; print(e.url.set(database='sms_auth_test').render_as_string(hide_password=False))"
if (!$testUrl) { throw "Missing isolated test database" }
$env:DATABASE_URL = $testUrl
$env:NODE_ENV = "test"
& $py -m alembic upgrade head
& $py -m pytest tests -q -p no:cacheprovider
Set-Location ../frontend
npm.cmd run test:academic
```

The component tests use jsdom and fake IndexedDB. They do not replace browser testing at desktop, tablet and phone sizes. The service assumes a local browser profile is private to the signed-in staff member. Review offline device policies before allowing shared machines.
