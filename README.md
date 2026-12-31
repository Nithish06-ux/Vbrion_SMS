# School Management System (Multi-Tenant Modular SaaS)

## Phase 3 integration build

See the [implementation report, API catalog, setup and release limitations](docs/phase3_handover.md) and [Phase 2 recovery report](docs/phase3_recovery.md). The current integration build uses PostgreSQL, FastAPI and Next.js. Use the Phase 3 commands for ports 8010 and 5174. The historical prototype instructions below remain for reference.


## Current application

The current school portal uses Next.js, FastAPI and PostgreSQL. Start with the **[Phase 1 and 2 project handover](docs/project_handover.md)** for completed work, verification results, setup commands and open issues.

| Guide | Contents |
| --- | --- |
| [Authentication and RBAC](docs/auth_rbac.md) | Accounts, permissions, sessions and test database setup |
| [Academic management](docs/academic_management.md) | School workflows, API usage and background jobs |
| [Database reference](docs/database/README.md) | Original schema design and migration background |

## Legacy application

The sections below describe the original Node.js implementation. Use the handover above to run the current portal.

A multi-tenant, modular SaaS School Management System built with the MERN stack (MongoDB, Express.js, React + Vite + Tailwind CSS, Node.js), Redis + BullMQ, and Socket.IO.

### Original architecture

- **Multi-Tenant Isolation**: Strict `tenantId` scoping across all MongoDB models, middleware, queues, and API routes.
- **Role-Based Access Control (RBAC)**: Supports 7 roles: `ADMIN`, `PRINCIPAL`, `HR`, `OFFICE_ACCOUNTANT`, `TEACHER`, `STUDENT`, `PARENT`.
- **4 Toggleable Module Tiers** (controlled per tenant via `moduleGuard`):
  - `core`: `auth`, `tenants`, `admissions`, `attendance`, `fees`, `exams`, `timetable`, `notices`
  - `ops`: `transport`, `hostel`, `library`, `inventory`, `gatepass`, `hr-payroll`
  - `pedagogy`: `lms`, `portfolios`, `sports`, `coaching`, `leadership`
  - `ai-voice`: `voice-chat`, `translation-tts`, `leave-automation`, `early-warning`, `ai-assistant`

### Original startup instructions

1. Start MongoDB 7 and Redis 7:
   ```bash
   docker-compose up -d
   ```
2. Configure backend environment:
   ```bash
   cd backend
   cp .env.example .env
   npm install
   npm run dev
   ```
3. Start frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
