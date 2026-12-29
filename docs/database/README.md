# Vbrion SMS — Complete PostgreSQL Database Architecture (`sms` schema)

Production-ready, multi-tenant PostgreSQL database architecture built with **PostgreSQL 19**, **SQLAlchemy 2.x**, **Alembic**, **FastAPI**, **JWT**, **RBAC**, and **Redis**, supporting **State Board, CBSE, ICSE, IB, and Cambridge** schools.

This implementation **non-destructively extended** the existing 15 Phase 1 tables in the `sms` schema (never dropping or overwriting existing data) to **102 normalized tables** across 5 phased Alembic migrations.

## 1. Deliverables Index

| Deliverable | Path |
| :--- | :--- |
| Complete Architecture & Setup | `docs/database/README.md` (this file) |
| Full 102-Table Data Dictionary | [data_dictionary.md](data_dictionary.md) |
| FastAPI Config, DB Engine & Security | `backend/app/core/` (`config.py`, `database.py`, `security.py`, `redis_client.py`) |
| SQLAlchemy Declarative Base & Mixins | `backend/app/db/base.py` |
| SQLAlchemy Models by Module | `backend/app/models/` (`platform_security.py`, `people_academics.py`, `exams_fees_hr.py`, `operations.py`, `lms_comms_ai.py`) |
| Phased SQL Creation Scripts | `backend/sql/00_*.sql` through `06_rls_and_grants.sql` |
| Phased Alembic Migrations | `backend/alembic/versions/0001_*.py` through `0005_*.py` |
| RBAC Seed Script (8 roles, 56 perms) | `backend/scripts/seed_roles_permissions.py` |
| Synthetic Demo Data Generator | `backend/scripts/generate_demo_data.py` |
| Validation & RLS Isolation Tests | `backend/tests/test_db_integrity_and_rls.py` |
| FastAPI Health Entrypoint | `backend/app/main.py` |

## 2. Phase Breakdown & Dependencies

1. **Phase 1 (`0001_phase1_extend_security`) — 21 tables**
   - Extended 15 existing tables: `schools`, `school_settings`, `branches`, `academic_years`, `roles`, `permissions`, `role_permissions`, `users`, `user_roles`, `user_branches`, `platform_admins`, `modules`, `tenant_modules`, `refresh_sessions`, `audit_logs`.
   - Added 6 security/compliance tables: `login_attempts`, `password_reset_tokens`, `consent_records`, `registered_devices`, `data_retention_policies`, `driver_access_profiles`.
2. **Phase 2 (`0002_phase2_people_academics`) — 21 tables** *(depends on Phase 1)*
   - `departments`, `employees`, `teachers`, `academic_terms`, `classrooms`, `classes`, `sections`, `subjects`, `class_curriculum`, `teacher_assignments`, `lesson_plans`, `students`, `student_enrollments`, `student_transfers_alumni`, `parents`, `student_guardians`, `admissions`, `timetable_slots`, `timetable_substitutions`, `student_attendance`, `attendance_corrections`.
   - Includes `btree_gist` `EXCLUDE USING gist` constraints preventing overlapping teacher, classroom, and section schedules.
3. **Phase 3 (`0003_phase3_exams_fees_hr`) — 25 tables** *(depends on Phase 1 & 2)*
   - HR/Payroll: `work_shifts`, `employee_shift_assignments`, `employee_attendance`, `leave_types`, `leave_balances`, `leave_requests`, `salary_components`, `employee_salary_structures`, `employee_salary_items`, `payroll_runs`, `payslips`.
   - Exams: `grading_scales`, `exams`, `exam_schedules`, `exam_results`, `exam_result_revisions`, `report_cards`.
   - Fees/Accounts (`NUMERIC` money, append-only ledger): `fee_categories`, `fee_structures`, `student_fee_assignments`, `fee_invoices`, `fee_invoice_items`, `fee_payments`, `fee_refunds`, `financial_ledger_entries`.
4. **Phase 4 (`0004_phase4_operations`) — 19 tables** *(depends on Phase 1 & 2)*
   - Library: `library_books`, `library_book_copies`, `library_loans`.
   - Transport: `transport_vehicles`, `transport_routes`, `transport_stops`, `student_transport_assignments`, `transport_trips`, `transport_gps_logs`, `vehicle_maintenance_logs`.
   - Hostel: `hostels`, `hostel_rooms`, `hostel_allocations`, `hostel_attendance`, `hostel_complaints`.
   - Inventory: `inventory_suppliers`, `inventory_items`, `inventory_purchase_orders`, `inventory_stock_movements`.
5. **Phase 5 (`0005_phase5_lms_comms_ai`) — 16 tables** *(depends on Phase 1, 2 & 3)*
   - LMS: `lms_courses`, `lms_materials`, `lms_assignments`, `lms_submissions`, `lms_progress`.
   - Sports: `sports_activities`, `sports_participations`, `sports_events`, `sports_achievements`.
   - Communication: `notifications`, `conversation_threads`, `conversation_participants`, `conversation_messages`.
   - AI/Analytics (privacy-minimized): `ai_requests`, `ai_question_papers`, `student_early_warnings`.

## 3. Entity Relationship Diagram (Core Architecture)

```mermaid
erDiagram
    schools ||--|| school_settings : has
    schools ||--o{ branches : owns
    schools ||--o{ academic_years : defines
    schools ||--o{ tenant_modules : enables
    modules ||--o{ tenant_modules : configures
    schools ||--o{ users : scopes
    users ||--o{ user_roles : holds
    roles ||--o{ user_roles : grants
    roles ||--o{ role_permissions : maps
    permissions ||--o{ role_permissions : defines
    users ||--o{ user_branches : accesses
    branches ||--o{ user_branches : contains
    users ||--o{ refresh_sessions : authenticates
    users ||--o| driver_access_profiles : restricts

    branches ||--o{ departments : houses
    departments ||--o{ employees : groups
    employees ||--o| teachers : extends
    academic_years ||--o{ academic_terms : splits
    classes ||--o{ sections : divides
    sections ||--o{ timetable_slots : schedules
    teachers ||--o{ timetable_slots : teaches
    classrooms ||--o{ timetable_slots : hosts
    subjects ||--o{ class_curriculum : belongs

    students ||--o{ student_enrollments : tracks
    students ||--o{ student_guardians : linked
    parents ||--o{ student_guardians : links
    students ||--o{ student_attendance : records
    classes ||--o{ admissions : receives
    admissions ||--o| students : converts

    exams ||--o{ exam_schedules : contains
    exam_schedules ||--o{ exam_results : scores
    exam_results ||--o{ exam_result_revisions : audits
    exams ||--o{ report_cards : publishes

    fee_categories ||--o{ fee_structures : categorizes
    fee_structures ||--o{ student_fee_assignments : assigns
    students ||--o{ fee_invoices : billed
    fee_invoices ||--o{ fee_invoice_items : details
    fee_invoices ||--o{ fee_payments : receives
    fee_payments ||--o{ fee_refunds : reverses
    employees ||--o{ payroll_runs : pays
    payroll_runs ||--o{ payslips : issues

    library_books ||--o{ library_book_copies : stocks
    library_book_copies ||--o{ library_loans : lends
    transport_vehicles ||--o{ transport_routes : serves
    transport_routes ||--o{ transport_stops : stops
    transport_routes ||--o{ student_transport_assignments : assigns
    transport_vehicles ||--o{ transport_gps_logs : streams
    hostels ||--o{ hostel_rooms : contains
    hostel_rooms ||--o{ hostel_allocations : allocates
    inventory_items ||--o{ inventory_stock_movements : tracks

    lms_courses ||--o{ lms_materials : delivers
    lms_courses ||--o{ lms_assignments : assigns
    lms_assignments ||--o{ lms_submissions : collects
    sports_activities ||--o{ sports_participations : enrolls
    conversation_threads ||--o{ conversation_messages : contains
    ai_requests ||--o{ ai_question_papers : generates
    ai_requests ||--o{ student_early_warnings : flags
```

## 4. Security & Multi-Tenant Isolation Model

- **Row-Level Security (`FORCE ROW LEVEL SECURITY`)**: Enabled on every tenant-owned table using `sms.current_tenant_id()` (`NULLIF(current_setting('sms.tenant_id', true), '')::uuid`).
- **Composite Foreign Keys**: Every child reference uses `(tenant_id, <ref>_id) REFERENCES sms.<parent>(tenant_id, id)` so cross-tenant links are impossible even for privileged users.
- **Restricted Runtime Role (`sms_backend_runtime`)**: `NOSUPERUSER NOBYPASSRLS NOLOGIN`. To connect FastAPI in production with a dedicated login role:
  ```sql
  CREATE ROLE sms_app_login LOGIN PASSWORD '<strong-password>' IN ROLE sms_backend_runtime;
  ```
  Then set `RUNTIME_DATABASE_URL=postgresql://sms_app_login:<password>@127.0.0.1:5432/postgres` in `backend/.env` and keep `DATABASE_URL` strictly for Alembic migrations.
- **Immutable Tables** (`SELECT, INSERT` only for `sms_backend_runtime`): `audit_logs`, `login_attempts`, `attendance_corrections`, `exam_result_revisions`, `fee_payments`, `fee_refunds`, `financial_ledger_entries`, `transport_gps_logs`, `inventory_stock_movements`.
- **Separate Super Admin Identity**: `sms.platform_admins` lives completely outside tenant `sms.users` and has zero grants to `sms_backend_runtime`.
- **Restricted Driver Access**: `driver` role receives only `profile.read_self`, `profile.update_self`, `modules.read`, `transport.read`, `transport.driver_ops`, `notifications.read`, paired with `sms.driver_access_profiles`.
- **Token Security**: Only SHA-256 `BYTEA` digests are stored for refresh tokens and password-reset tokens; passwords use `bcrypt` (cost 12).
- **Schema Location**: This PostgreSQL database has no `public` schema; all objects and extensions (`pgcrypto`, `btree_gist`) live inside `sms`.

## 5. Setup & Operation Commands

Run from `backend/` using the project virtual environment:

```powershell
cd backend

# 1. Regenerate SQL scripts & data dictionary from SQLAlchemy models (optional)
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe scripts\generate_sql_artifacts.py

# 2. Apply phased Alembic migrations (idempotent, non-destructive)
.\.venv\Scripts\alembic.exe upgrade head

# 3. Seed 8 roles, 56 permissions, and 185 role-permission mappings
.\.venv\Scripts\python.exe scripts\seed_roles_permissions.py

# 4. Seed two isolated synthetic demo schools (CBSE & IB)
.\.venv\Scripts\python.exe scripts\generate_demo_data.py

# 5. Run live PostgreSQL integrity & RLS cross-tenant isolation tests
.\.venv\Scripts\pytest.exe tests\test_db_integrity_and_rls.py -v

# 6. Start FastAPI health server (optional)
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

> **Demo logins** created by `generate_demo_data.py` use password `DemoPass#2026` for schools `greenvalley-cbse` and `meridian-ib` (`admin@`, `principal@`, `hr@`, `office@`, `teacher1@`, `parent1@`, `student1@`, `driver1@<school_code>.edu.in`).
