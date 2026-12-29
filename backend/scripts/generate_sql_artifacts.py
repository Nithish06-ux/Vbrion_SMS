"""Generate phased PostgreSQL SQL scripts and full Markdown Data Dictionary from SQLAlchemy metadata."""
from pathlib import Path

from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex, CreateTable

import app.models  # noqa: F401
from app.db.base import Base

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent
SQL_DIR = BACKEND_DIR / "sql"
DOCS_DIR = REPO_ROOT / "docs" / "database"

PG_DIALECT = postgresql.dialect()

# 15 pre-existing Phase 1 tables in PostgreSQL `sms` schema
EXISTING_PHASE1_TABLES = {
    "schools",
    "school_settings",
    "branches",
    "academic_years",
    "roles",
    "permissions",
    "role_permissions",
    "users",
    "user_roles",
    "user_branches",
    "platform_admins",
    "modules",
    "tenant_modules",
    "refresh_sessions",
    "audit_logs",
}

PHASE_TABLE_MAP = {
    "phase1": [
        "login_attempts",
        "password_reset_tokens",
        "consent_records",
        "registered_devices",
        "data_retention_policies",
        "driver_access_profiles",
    ],
    "phase2": [
        "departments",
        "employees",
        "teachers",
        "academic_terms",
        "classrooms",
        "classes",
        "sections",
        "subjects",
        "class_curriculum",
        "teacher_assignments",
        "lesson_plans",
        "students",
        "student_enrollments",
        "student_transfers_alumni",
        "parents",
        "student_guardians",
        "admissions",
        "timetable_slots",
        "timetable_substitutions",
        "student_attendance",
        "attendance_corrections",
    ],
    "phase3": [
        "work_shifts",
        "employee_shift_assignments",
        "employee_attendance",
        "leave_types",
        "leave_balances",
        "leave_requests",
        "salary_components",
        "employee_salary_structures",
        "employee_salary_items",
        "payroll_runs",
        "payslips",
        "grading_scales",
        "exams",
        "exam_schedules",
        "exam_results",
        "exam_result_revisions",
        "report_cards",
        "fee_categories",
        "fee_structures",
        "student_fee_assignments",
        "fee_invoices",
        "fee_invoice_items",
        "fee_payments",
        "fee_refunds",
        "financial_ledger_entries",
    ],
    "phase4": [
        "library_books",
        "library_book_copies",
        "library_loans",
        "transport_vehicles",
        "transport_routes",
        "transport_stops",
        "student_transport_assignments",
        "transport_trips",
        "transport_gps_logs",
        "vehicle_maintenance_logs",
        "hostels",
        "hostel_rooms",
        "hostel_allocations",
        "hostel_attendance",
        "hostel_complaints",
        "inventory_suppliers",
        "inventory_items",
        "inventory_purchase_orders",
        "inventory_stock_movements",
    ],
    "phase5": [
        "lms_courses",
        "lms_materials",
        "lms_assignments",
        "lms_submissions",
        "lms_progress",
        "sports_activities",
        "sports_participations",
        "sports_events",
        "sports_achievements",
        "notifications",
        "conversation_threads",
        "conversation_participants",
        "conversation_messages",
        "ai_requests",
        "ai_question_papers",
        "student_early_warnings",
    ],
}

# Append-only / immutable tables: runtime role gets SELECT, INSERT only (no UPDATE/DELETE)
APPEND_ONLY_TABLES = {
    "audit_logs",
    "login_attempts",
    "attendance_corrections",
    "exam_result_revisions",
    "fee_payments",
    "fee_refunds",
    "financial_ledger_entries",
    "transport_gps_logs",
    "inventory_stock_movements",
}

# Platform / global reference tables (no tenant_id RLS, managed by platform owner)
PLATFORM_TABLES = {
    "schools",
    "platform_admins",
    "roles",
    "permissions",
    "role_permissions",
    "modules",
}


def compile_table_ddl(table_name: str) -> str:
    table = Base.metadata.tables[f"sms.{table_name}"]
    sql = str(CreateTable(table, if_not_exists=True).compile(dialect=PG_DIALECT)).rstrip() + ";"
    index_stmts = []
    for idx in sorted(table.indexes, key=lambda i: i.name or ""):
        stmt = str(CreateIndex(idx, if_not_exists=True).compile(dialect=PG_DIALECT)).rstrip() + ";"
        index_stmts.append(stmt)
    return "\n".join([sql, *index_stmts])


def generate_extensions_sql() -> str:
    return """-- 00_extensions_and_helpers.sql
-- Safe, idempotent setup for extensions, schema, tenant helper, and updated_at trigger.
CREATE SCHEMA IF NOT EXISTS sms;

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA sms;
CREATE EXTENSION IF NOT EXISTS btree_gist WITH SCHEMA sms;

CREATE OR REPLACE FUNCTION sms.current_tenant_id()
RETURNS uuid
LANGUAGE sql
STABLE
SET search_path TO 'pg_catalog'
AS $$
    SELECT NULLIF(current_setting('sms.tenant_id', true), '')::uuid;
$$;

CREATE OR REPLACE FUNCTION sms.set_updated_at()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END;
$$;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'sms_backend_runtime') THEN
        CREATE ROLE sms_backend_runtime NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
    END IF;
END $$;

GRANT USAGE ON SCHEMA sms TO sms_backend_runtime;
"""


def generate_phase1_extend_sql() -> str:
    lines = [
        "-- 01_phase1_extend.sql",
        "-- Non-destructively extends existing Phase 1 `sms` tables and adds 6 security/compliance tables.",
        "",
        "ALTER TABLE sms.schools",
        "    ADD COLUMN IF NOT EXISTS registration_number varchar(100),",
        "    ADD COLUMN IF NOT EXISTS affiliation_number varchar(100),",
        "    ADD COLUMN IF NOT EXISTS school_type varchar(50),",
        "    ADD COLUMN IF NOT EXISTS establishment_year smallint,",
        "    ADD COLUMN IF NOT EXISTS website text,",
        "    ADD COLUMN IF NOT EXISTS city varchar(100),",
        "    ADD COLUMN IF NOT EXISTS district varchar(100),",
        "    ADD COLUMN IF NOT EXISTS state varchar(100),",
        "    ADD COLUMN IF NOT EXISTS country varchar(100) NOT NULL DEFAULT 'India',",
        "    ADD COLUMN IF NOT EXISTS postal_code varchar(20),",
        "    ADD COLUMN IF NOT EXISTS principal_name varchar(160),",
        "    ADD COLUMN IF NOT EXISTS principal_email text,",
        "    ADD COLUMN IF NOT EXISTS principal_phone varchar(25),",
        "    ADD COLUMN IF NOT EXISTS logo_url text,",
        "    ADD COLUMN IF NOT EXISTS subscription_plan varchar(40) NOT NULL DEFAULT 'standard',",
        "    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now(),",
        "    ADD COLUMN IF NOT EXISTS deleted_at timestamptz;",
        "",
        "DO $$ BEGIN",
        "    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'schools_establishment_year_check' AND connamespace = 'sms'::regnamespace) THEN",
        "        ALTER TABLE sms.schools ADD CONSTRAINT schools_establishment_year_check",
        "            CHECK (establishment_year IS NULL OR (establishment_year BETWEEN 1800 AND 2100));",
        "    END IF;",
        "END $$;",
        "",
        "ALTER TABLE sms.branches",
        "    ADD COLUMN IF NOT EXISTS phone varchar(25),",
        "    ADD COLUMN IF NOT EXISTS email text,",
        "    ADD COLUMN IF NOT EXISTS city varchar(100),",
        "    ADD COLUMN IF NOT EXISTS district varchar(100),",
        "    ADD COLUMN IF NOT EXISTS state varchar(100),",
        "    ADD COLUMN IF NOT EXISTS country varchar(100),",
        "    ADD COLUMN IF NOT EXISTS postal_code varchar(20),",
        "    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now(),",
        "    ADD COLUMN IF NOT EXISTS deleted_at timestamptz;",
        "",
        "ALTER TABLE sms.academic_years",
        "    ADD COLUMN IF NOT EXISTS status varchar(20) NOT NULL DEFAULT 'active',",
        "    ADD COLUMN IF NOT EXISTS created_at timestamptz NOT NULL DEFAULT now(),",
        "    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now();",
        "",
        "DO $$ BEGIN",
        "    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'academic_years_status_check' AND connamespace = 'sms'::regnamespace) THEN",
        "        ALTER TABLE sms.academic_years ADD CONSTRAINT academic_years_status_check",
        "            CHECK (status IN ('planned','active','closed','archived'));",
        "    END IF;",
        "END $$;",
        "",
        "ALTER TABLE sms.users",
        "    ADD COLUMN IF NOT EXISTS primary_branch_id uuid,",
        "    ADD COLUMN IF NOT EXISTS profile_image_url text,",
        "    ADD COLUMN IF NOT EXISTS account_status varchar(20) NOT NULL DEFAULT 'active',",
        "    ADD COLUMN IF NOT EXISTS deleted_at timestamptz;",
        "",
        "DO $$ BEGIN",
        "    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'users_account_status_check' AND connamespace = 'sms'::regnamespace) THEN",
        "        ALTER TABLE sms.users ADD CONSTRAINT users_account_status_check",
        "            CHECK (account_status IN ('active','invited','locked','suspended','deactivated'));",
        "    END IF;",
        "    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'users_primary_branch_fkey' AND connamespace = 'sms'::regnamespace) THEN",
        "        ALTER TABLE sms.users ADD CONSTRAINT users_primary_branch_fkey",
        "            FOREIGN KEY (tenant_id, primary_branch_id) REFERENCES sms.branches(tenant_id, id);",
        "    END IF;",
        "END $$;",
        "",
        "ALTER TABLE sms.platform_admins",
        "    ADD COLUMN IF NOT EXISTS last_login_at timestamptz,",
        "    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now();",
        "",
        "ALTER TABLE sms.tenant_modules",
        "    ADD COLUMN IF NOT EXISTS config jsonb NOT NULL DEFAULT '{}'::jsonb;",
        "",
        "DO $$ BEGIN",
        "    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'tenant_modules_config_is_object_check' AND connamespace = 'sms'::regnamespace) THEN",
        "        ALTER TABLE sms.tenant_modules ADD CONSTRAINT tenant_modules_config_is_object_check",
        "            CHECK (jsonb_typeof(config) = 'object');",
        "    END IF;",
        "END $$;",
        "",
        "ALTER TABLE sms.refresh_sessions",
        "    ADD COLUMN IF NOT EXISTS device_info varchar(200),",
        "    ADD COLUMN IF NOT EXISTS ip_address inet,",
        "    ADD COLUMN IF NOT EXISTS user_agent text,",
        "    ADD COLUMN IF NOT EXISTS rotated_from_id uuid;",
        "",
        "ALTER TABLE sms.audit_logs",
        "    ADD COLUMN IF NOT EXISTS ip_address inet,",
        "    ADD COLUMN IF NOT EXISTS user_agent text,",
        "    ADD COLUMN IF NOT EXISTS request_id varchar(100),",
        "    ADD COLUMN IF NOT EXISTS before_summary jsonb,",
        "    ADD COLUMN IF NOT EXISTS after_summary jsonb;",
        "",
        "-- New Phase 1 security & compliance tables",
        "",
    ]
    for tname in PHASE_TABLE_MAP["phase1"]:
        lines.append(compile_table_ddl(tname))
        lines.append("")
    return "\n".join(lines)


def generate_phase_sql(phase_key: str, filename: str, header_comment: str, extra_sql: str = "") -> str:
    lines = [f"-- {filename}", f"-- {header_comment}", ""]
    for tname in PHASE_TABLE_MAP[phase_key]:
        lines.append(compile_table_ddl(tname))
        lines.append("")
    if extra_sql:
        lines.append(extra_sql.rstrip())
        lines.append("")
    return "\n".join(lines)


def generate_rls_and_grants_sql() -> str:
    lines = [
        "-- 06_rls_and_grants.sql",
        "-- Applies Row-Level Security (ENABLE + FORCE), tenant_isolation policy, updated_at triggers,",
        "-- and least-privilege grants to the restricted `sms_backend_runtime` role.",
        "",
    ]
    all_tables = sorted(t.name for t in Base.metadata.tables.values())
    for tname in all_tables:
        table = Base.metadata.tables[f"sms.{tname}"]
        if tname not in PLATFORM_TABLES and "tenant_id" in table.c:
            lines.append(f"ALTER TABLE sms.{tname} ENABLE ROW LEVEL SECURITY;")
            lines.append(f"ALTER TABLE sms.{tname} FORCE ROW LEVEL SECURITY;")
            lines.append(f"DROP POLICY IF EXISTS tenant_isolation ON sms.{tname};")
            lines.append(
                f"CREATE POLICY tenant_isolation ON sms.{tname} "
                f"FOR ALL USING (tenant_id = sms.current_tenant_id()) "
                f"WITH CHECK (tenant_id = sms.current_tenant_id());"
            )

        if "updated_at" in table.c:
            lines.append(f"DROP TRIGGER IF EXISTS trg_{tname}_updated_at ON sms.{tname};")
            lines.append(
                f"CREATE TRIGGER trg_{tname}_updated_at BEFORE UPDATE ON sms.{tname} "
                f"FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();"
            )

        # Least-privilege grants for sms_backend_runtime
        if tname in PLATFORM_TABLES:
            if tname in ("roles", "permissions", "role_permissions", "modules"):
                lines.append(f"GRANT SELECT ON sms.{tname} TO sms_backend_runtime;")
            else:
                lines.append(f"REVOKE ALL ON sms.{tname} FROM sms_backend_runtime;")
        elif tname in APPEND_ONLY_TABLES:
            lines.append(f"REVOKE UPDATE, DELETE ON sms.{tname} FROM sms_backend_runtime;")
            lines.append(f"GRANT SELECT, INSERT ON sms.{tname} TO sms_backend_runtime;")
        elif tname in ("user_roles", "user_branches", "refresh_sessions", "conversation_participants", "student_guardians"):
            lines.append(f"GRANT SELECT, INSERT, UPDATE, DELETE ON sms.{tname} TO sms_backend_runtime;")
        else:
            lines.append(f"GRANT SELECT, INSERT, UPDATE ON sms.{tname} TO sms_backend_runtime;")
        lines.append("")
    return "\n".join(lines)


def generate_data_dictionary() -> str:
    lines = [
        "# Vbrion SMS — PostgreSQL Data Dictionary (`sms` schema)",
        "",
        f"Total tables: **{len(Base.metadata.tables)}** (15 extended Phase 1 tables + 87 new normalized tables across Phases 1–5).",
        "",
        "## Standards Applied",
        "- UUID primary keys (`gen_random_uuid()`)",
        "- `tenant_id` on every school-owned table with composite `(tenant_id, id)` foreign keys",
        "- PostgreSQL Row-Level Security (`ENABLE` + `FORCE`) using `sms.current_tenant_id()`",
        "- Monetary columns use `NUMERIC(10,2)` / `NUMERIC(12,2)` / `NUMERIC(14,2)`",
        "- Operational timestamps use `TIMESTAMPTZ`",
        "- Soft delete (`deleted_at`) on master/operational records; immutable history for audit logs and financial records",
        "",
    ]
    for phase_label, tnames in [
        ("Phase 1 — Existing Core (Extended)", sorted(EXISTING_PHASE1_TABLES)),
        ("Phase 1 — Security & Compliance (New)", PHASE_TABLE_MAP["phase1"]),
        ("Phase 2 — People, Academics, Timetable & Attendance", PHASE_TABLE_MAP["phase2"]),
        ("Phase 3 — HR, Payroll, Exams & Fees/Ledger", PHASE_TABLE_MAP["phase3"]),
        ("Phase 4 — Library, Transport, Hostel & Inventory", PHASE_TABLE_MAP["phase4"]),
        ("Phase 5 — LMS, Sports, Communication & AI", PHASE_TABLE_MAP["phase5"]),
    ]:
        lines.append(f"## {phase_label}")
        lines.append("")
        for tname in tnames:
            table = Base.metadata.tables[f"sms.{tname}"]
            rls = "YES" if (tname not in PLATFORM_TABLES and "tenant_id" in table.c) else "NO (global/platform)"
            lines.append(f"### `sms.{tname}`")
            lines.append(f"- **RLS**: {rls}")
            if tname in APPEND_ONLY_TABLES:
                lines.append("- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)")
            lines.append("")
            lines.append("| Column | Type | Nullable | Default | Key / Constraints |")
            lines.append("| :--- | :--- | :--- | :--- | :--- |")
            pk_cols = {c.name for c in table.primary_key.columns}
            for col in table.columns:
                col_type = col.type.compile(dialect=PG_DIALECT)
                nullable = "YES" if col.nullable else "NO"
                default = ""
                if col.server_default is not None:
                    arg = col.server_default.arg
                    default = str(arg.text if hasattr(arg, "text") else arg).replace("|", "\\|")
                notes = []
                if col.name in pk_cols:
                    notes.append("PK")
                if col.unique:
                    notes.append("UNIQUE")
                for fk in col.foreign_keys:
                    notes.append(f"FK → `{fk.target_fullname}`")
                lines.append(f"| `{col.name}` | `{col_type}` | {nullable} | `{default}` | {', '.join(notes)} |")
            checks = [
                str(c.sqltext.text if hasattr(c.sqltext, "text") else c.sqltext)
                for c in table.constraints
                if c.__class__.__name__ == "CheckConstraint"
            ]
            if checks:
                lines.append("")
                lines.append("**CHECK constraints:** " + "; ".join(f"`{chk}`" for chk in checks))
            lines.append("")
    return "\n".join(lines)


def main() -> None:
    SQL_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    # Verify all model tables are accounted for
    accounted = set(EXISTING_PHASE1_TABLES)
    for tlist in PHASE_TABLE_MAP.values():
        accounted.update(tlist)
    actual = {t.name for t in Base.metadata.tables.values()}
    assert accounted == actual, f"Mismatch! Missing={actual - accounted}, Extra={accounted - actual}"

    (SQL_DIR / "00_extensions_and_helpers.sql").write_text(generate_extensions_sql(), encoding="utf-8")
    (SQL_DIR / "01_phase1_extend.sql").write_text(generate_phase1_extend_sql(), encoding="utf-8")

    timetable_gist_sql = """-- Prevent overlapping timetable time windows for teacher, classroom, and section (requires btree_gist).
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'timetable_teacher_no_overlap' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.timetable_slots ADD CONSTRAINT timetable_teacher_no_overlap
            EXCLUDE USING gist (
                tenant_id WITH =,
                academic_year_id WITH =,
                teacher_id WITH =,
                day_of_week WITH =,
                int4range(
                    (EXTRACT(HOUR FROM start_time)::int * 60 + EXTRACT(MINUTE FROM start_time)::int),
                    (EXTRACT(HOUR FROM end_time)::int * 60 + EXTRACT(MINUTE FROM end_time)::int)
                ) WITH &&
            ) WHERE (schedule_status = 'active');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'timetable_classroom_no_overlap' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.timetable_slots ADD CONSTRAINT timetable_classroom_no_overlap
            EXCLUDE USING gist (
                tenant_id WITH =,
                academic_year_id WITH =,
                classroom_id WITH =,
                day_of_week WITH =,
                int4range(
                    (EXTRACT(HOUR FROM start_time)::int * 60 + EXTRACT(MINUTE FROM start_time)::int),
                    (EXTRACT(HOUR FROM end_time)::int * 60 + EXTRACT(MINUTE FROM end_time)::int)
                ) WITH &&
            ) WHERE (schedule_status = 'active' AND classroom_id IS NOT NULL);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'timetable_section_no_overlap' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.timetable_slots ADD CONSTRAINT timetable_section_no_overlap
            EXCLUDE USING gist (
                tenant_id WITH =,
                academic_year_id WITH =,
                section_id WITH =,
                day_of_week WITH =,
                int4range(
                    (EXTRACT(HOUR FROM start_time)::int * 60 + EXTRACT(MINUTE FROM start_time)::int),
                    (EXTRACT(HOUR FROM end_time)::int * 60 + EXTRACT(MINUTE FROM end_time)::int)
                ) WITH &&
            ) WHERE (schedule_status = 'active');
    END IF;
END $$;"""

    (SQL_DIR / "02_phase2_people_academics.sql").write_text(
        generate_phase_sql(
            "phase2",
            "02_phase2_people_academics.sql",
            "Phase 2: Departments, employees, teachers, academics, students, parents, admissions, timetable, attendance.",
            extra_sql=timetable_gist_sql,
        ),
        encoding="utf-8",
    )

    emp_att_fk_sql = """-- Cross-phase composite FK linking attendance_corrections.employee_attendance_id -> employee_attendance.
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'attendance_corrections_emp_att_fkey' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.attendance_corrections ADD CONSTRAINT attendance_corrections_emp_att_fkey
            FOREIGN KEY (tenant_id, employee_attendance_id)
            REFERENCES sms.employee_attendance(tenant_id, id);
    END IF;
END $$;"""

    (SQL_DIR / "03_phase3_exams_fees_hr.sql").write_text(
        generate_phase_sql(
            "phase3",
            "03_phase3_exams_fees_hr.sql",
            "Phase 3: HR, shifts, leave, payroll, exams, results, fees, and immutable financial ledger.",
            extra_sql=emp_att_fk_sql,
        ),
        encoding="utf-8",
    )
    (SQL_DIR / "04_phase4_operations.sql").write_text(
        generate_phase_sql(
            "phase4",
            "04_phase4_operations.sql",
            "Phase 4: Library, transport (with GPS & trips), hostel, and inventory.",
        ),
        encoding="utf-8",
    )
    (SQL_DIR / "05_phase5_lms_comms_ai.sql").write_text(
        generate_phase_sql(
            "phase5",
            "05_phase5_lms_comms_ai.sql",
            "Phase 5: LMS, sports & activities, communication/notifications, AI & analytics.",
        ),
        encoding="utf-8",
    )
    (SQL_DIR / "06_rls_and_grants.sql").write_text(generate_rls_and_grants_sql(), encoding="utf-8")
    (DOCS_DIR / "data_dictionary.md").write_text(generate_data_dictionary(), encoding="utf-8")

    print(f"Generated 7 SQL files in {SQL_DIR} and data_dictionary.md in {DOCS_DIR} ({len(actual)} tables).")


if __name__ == "__main__":
    main()
