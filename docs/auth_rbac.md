# Authentication, User Management & RBAC Guide

Implemented inside the existing repository structure:
- **Backend**: Python + FastAPI + SQLAlchemy 2.x + Alembic + PostgreSQL 19 (`sms` schema) + Argon2id + JWT + HttpOnly refresh cookies + CSRF double-submit + RLS
- **Frontend**: Next.js Pages Router with a TypeScript entry point, Tailwind CSS and a shadcn-style Button. The existing JSX dashboards and React Router run client-side. Vite remains available via npm.cmd run dev:vite.

## 1. Environment Configuration (Local Dev)

- `backend/.env`: PostgreSQL `DATABASE_URL`, `JWT_SECRET` (use a 32+ byte random value in production!), `REDIS_URL`, `RUNTIME_DATABASE_URL` (required in production)
- `backend/.env.demo` (**gitignored**, copied from `backend/.env.demo.example`):
  - `DEMO_MODE=true`
  - `ALLOW_DEMO_SEED=true`
  - `DEMO_SCHOOL_CODE=greenfield`
  - `DEMO_PW_SUPER_ADMIN`, `DEMO_PW_ADMIN`, `DEMO_PW_PRINCIPAL`, `DEMO_PW_HR`, `DEMO_PW_OFFICE`, `DEMO_PW_TEACHER`, `DEMO_PW_STUDENT`, `DEMO_PW_PARENT`
- **Production Safety**: `seed_demo_accounts.py` aborts when `NODE_ENV=production` or when `DEMO_MODE` / `ALLOW_DEMO_SEED` are not `true`. `/api/v1/auth/demo-accounts` returns `404` when `DEMO_MODE=false` or in production. Frontend quick-fill cards are hidden when Next.js builds for production.

## 2. Demo School & Accounts

School: **Greenfield International School** (`school_code: greenfield`, `Main Campus`, Academic Year `2026-27`, all 23 modules enabled)

| Role | Name | Email | School Code | Dashboard Route |
| :--- | :--- | :--- | :--- | :--- |
| Super Admin (`platform_admins`) | Arjun Mehta | `superadmin@school.test` | `platform` | `/super-admin/dashboard` |
| School Admin | Karthik Raman | `admin@school.test` | `greenfield` | `/admin/dashboard` |
| Principal | Dr. Lakshmi Narayanan | `principal@school.test` | `greenfield` | `/principal/dashboard` |
| HR Manager | Priya Krishnan | `hr@school.test` | `greenfield` | `/hr/dashboard` |
| Office / Accountant | Vignesh Raj | `office@school.test` | `greenfield` | `/office/dashboard` |
| Teacher (Class Advisor G10-A) | Divya Suresh | `teacher@school.test` | `greenfield` | `/teacher/dashboard` |
| Student (G10-A) | Aditya Kumar | `student@school.test` | `greenfield` | `/student/dashboard` |
| Parent (linked to Aditya Kumar) | Suresh Kumar | `parent@school.test` | `greenfield` | `/parent/dashboard` |

Passwords are stored ONLY in the gitignored `backend/.env.demo` and as **Argon2id** hashes in PostgreSQL.

## 3. API Endpoints (`/api/v1`)

Interactive OpenAPI docs: `http://localhost:8000/docs`

### Authentication
- `GET /api/v1/auth/schools` — Trusted active school selector list
- `GET /api/v1/auth/demo-accounts` — Dev-only role cards (no passwords; 404 outside `DEMO_MODE`)
- `POST /api/v1/auth/login` — Email/password login, school/platform resolution, rate limiting, `login_attempts`, Argon2id verify, JWT access + rotating HttpOnly refresh cookie + CSRF cookie
- `POST /api/v1/auth/refresh` — Atomic refresh-token rotation; rejects reused/revoked/expired digests
- `POST /api/v1/auth/logout` — Revokes refresh session, clears auth/CSRF cookies, writes audit log
- `POST /api/v1/auth/forgot-password` — Enumeration-safe reset token creation (SHA-256 digest stored)
- `POST /api/v1/auth/reset-password` — Validates token, updates Argon2id hash, revokes sessions
- `POST /api/v1/auth/change-password` — Requires current password, revokes active sessions
- `GET /api/v1/auth/me` — Current profile, roles, permissions, branches, school, enabled modules, dashboard route

### Users & Branches
- `GET /api/v1/branches` — Tenant-scoped branch list
- `GET /api/v1/users` — Paginated list with search, role, branch, active filters & summary counts
- `POST /api/v1/users` — Create school user (Argon2id password, roles, branches; blocks `super_admin`)
- `GET /api/v1/users/{id}` — User details + recent `audit_logs` activity
- `PATCH /api/v1/users/{id}` — Edit profile / branch assignments
- `PATCH /api/v1/users/{id}/status` — Activate/deactivate (revokes sessions on deactivation; cannot deactivate self)
- `POST /api/v1/users/{id}/roles` — Replace school roles (cannot modify own roles or assign `super_admin`)
- `POST /api/v1/users/{id}/reset-password` — Admin-triggered password reset token

### RBAC & Scoped Authorization
- `GET /api/v1/roles`, `GET /api/v1/permissions`
- `GET /api/v1/roles/{role_code}/permissions`, `PUT /api/v1/roles/{role_code}/permissions`
- `GET /api/v1/platform/schools` — Platform Super Admin ONLY
- `GET /api/v1/sections/{section_id}/students` — Teacher assigned-class check + Admin/Principal/Office
- `GET /api/v1/students/{student_id}` — Student self-access, parent linked-child only, teacher assigned section

- `PATCH /api/v1/auth/me` updates the signed-in user's full name and, for school accounts, preferred language.
- `GET /api/v1/parents/me/children` lists linked students within the parent's branches.
- `GET /api/v1/sections/{section_id}/subjects/{subject_id}` requires an active teaching assignment.
- `POST /api/v1/platform/schools` and `PUT /api/v1/platform/schools/{school_id}` manage subscriptions, status and enabled modules. The PUT replaces the enabled list. Suspending a school revokes its refresh sessions.

## 4. Windows VS Code setup

Use PowerShell from the repository root. The migrations extend an existing PostgreSQL SMS installation. Revision 0001 assumes the project's original core schema is present. A blank PostgreSQL database needs that baseline first. The local development and test databases in this workspace already have it.

```powershell
Set-Location backend
# On a new checkout only
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env.demo)) { Copy-Item .env.demo.example .env.demo }
```

Configure the existing backend .env with DATABASE_URL, JWT_SECRET and NODE_ENV=development. AUTH_SIGNING_KEY overrides JWT_SECRET for the FastAPI service. Use a separate random key of at least 32 bytes. Demo accounts require a loopback PostgreSQL URL, NODE_ENV=development or test, and DEMO_MODE=true. Set ALLOW_DEMO_SEED=true and fill all eight password variables in .env.demo before seeding. Reseeding updates the demo hashes and reactivates demo accounts.

```powershell
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe scripts\seed_demo_accounts.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

From another terminal at the repository root run the following.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
# Production compilation check after stopping dev
npm.cmd run build
```

Open http://localhost:5173/login. The cards fill school and email. Enter the local password manually. Next.js proxies /api to FASTAPI_ORIGIN (default http://127.0.0.1:8000). Open http://127.0.0.1:8000/docs for request and response schemas.

## 5. Isolated tests

Use a separate PowerShell terminal. The local sms_auth_test database contains synthetic fixtures. To prepare a new test database, restore the SMS schema and reference tables into a local database ending in _test, including the matching Alembic revision. Never use a development or production database for this suite.

```powershell
Set-Location backend
$env:PYTHONPATH = "."
$py = ".\.venv\Scripts\python.exe"
$testUrl = & $py -c "from app.api.v1.deps import owner_engine as e; print(e.url.set(database='sms_auth_test').render_as_string(hide_password=False))"
if (!$testUrl) { throw "Missing test database URL" }
$env:DATABASE_URL = $testUrl
$env:NODE_ENV = "test"
# If configured, RUNTIME_DATABASE_URL must also point at sms_auth_test as its restricted role.
& $py -m alembic upgrade head
& $py scripts\generate_demo_data.py
& $py scripts\seed_demo_accounts.py
& $py scripts\seed_demo_accounts.py
& $py -m pytest tests -q -p no:cacheprovider
```

## 6. Session and deployment notes

The browser uses HttpOnly access and refresh cookies. Send the readable sms_csrf_token in X-CSRF-Token on cookie-authenticated mutations, including refresh and logout. Rotation invalidates the previous access token. Sign in again after upgrading from opaque refresh sessions. The tenant permission view falls back to global defaults until a school administrator saves an override. School role IDs are existing role codes.

For production set NODE_ENV=production, disable both demo flags, omit .env.demo and use HTTPS. Configure a restricted RUNTIME_DATABASE_URL with the sms_backend_runtime grants and no RLS bypass. The development fallback runs SET LOCAL ROLE in tenant transactions. DATABASE_URL still powers privileged platform operations and token lookups. Use dedicated service credentials and keep migration privileges separate in deployments. The in-memory rate limiter applies per process. Deploy a shared gateway limit for multiple workers.

School recovery uses SMTP with STARTTLS outside demo mode. Configure SMTP_HOST, SMTP_PORT, SMTP_FROM and optional SMTP_USER and SMTP_PASSWORD. In demo mode the recovery API returns a reset preview locally. Never expose a demo server to the network. The platform account supports authenticated password change. School recovery does not reset platform credentials.

See [Phase 2 academic management](academic_management.md) for academic workflows and the updated test suite.
