"""Live PostgreSQL validation suite: schema integrity, numeric money, RLS isolation, and constraints."""
from datetime import date, time
from uuid import uuid4

import psycopg
import pytest
from sqlalchemy import create_engine, text

from app.core.config import get_settings

PLATFORM_TABLES = {
    "schools",
    "platform_admins",
    "platform_refresh_sessions",
    "roles",
    "permissions",
    "role_permissions",
    "modules",
    "alembic_version",
}

APPEND_ONLY_TABLES = [
    "audit_logs",
    "login_attempts",
    "attendance_corrections",
    "exam_result_revisions",
    "fee_payments",
    "fee_refunds",
    "financial_ledger_entries",
    "transport_gps_logs",
    "inventory_stock_movements",
]


@pytest.fixture(scope="module")
def owner_engine():
    settings = get_settings()
    eng = create_engine(settings.sqlalchemy_migration_url, future=True)
    yield eng
    eng.dispose()


def test_total_tables_and_alembic_head(owner_engine):
    with owner_engine.connect() as conn:
        count = conn.execute(
            text(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema = 'sms' AND table_type = 'BASE TABLE' AND table_name <> 'alembic_version'"
            )
        ).scalar_one()
        rev = conn.execute(text("SELECT version_num FROM sms.alembic_version")).scalar_one()
    assert count == 104
    assert rev == "0007_tenant_permissions"


def test_all_tenant_tables_have_forced_rls_and_policy(owner_engine):
    with owner_engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity,
                       EXISTS (
                           SELECT 1 FROM pg_policies p
                           WHERE p.schemaname = 'sms' AND p.tablename = c.relname AND p.policyname = 'tenant_isolation'
                       ) AS has_policy
                FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = 'sms' AND c.relkind = 'r'
                """
            )
        ).all()
    for relname, rls_on, rls_force, has_policy in rows:
        if relname in PLATFORM_TABLES:
            continue
        assert rls_on, f"RLS disabled on sms.{relname}"
        assert rls_force, f"FORCE RLS missing on sms.{relname}"
        assert has_policy, f"tenant_isolation policy missing on sms.{relname}"


def test_runtime_role_is_restricted(owner_engine):
    with owner_engine.connect() as conn:
        rolsuper, rolbypassrls = conn.execute(
            text("SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = 'sms_backend_runtime'")
        ).one()
    assert rolsuper is False
    assert rolbypassrls is False


def test_no_floating_point_monetary_columns(owner_engine):
    with owner_engine.connect() as conn:
        bad = conn.execute(
            text(
                """
                SELECT table_name, column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'sms'
                  AND data_type IN ('real', 'double precision')
                  AND (column_name ~* '(amount|fee|salary|price|cost|discount|tax|fine|balance|total|gross|net)')
                """
            )
        ).all()
    assert bad == [], f"Floating-point monetary columns found: {bad}"


def test_cross_tenant_rls_isolation_under_runtime_role(owner_engine):
    with owner_engine.connect() as conn:
        t_ids = conn.execute(
            text("SELECT id, school_code FROM sms.schools WHERE school_code IN ('greenvalley-cbse','meridian-ib') ORDER BY school_code")
        ).all()
    assert len(t_ids) == 2
    gv_id = next(r[0] for r in t_ids if r[1] == "greenvalley-cbse")
    mi_id = next(r[0] for r in t_ids if r[1] == "meridian-ib")

    with owner_engine.begin() as conn:
        conn.execute(text("SET LOCAL ROLE sms_backend_runtime"))
        # Without tenant context -> 0 rows visible
        zero = conn.execute(text("SELECT count(*) FROM sms.students")).scalar_one()
        assert zero == 0

        # Under Green Valley context -> only Green Valley rows
        conn.execute(text("SELECT set_config('sms.tenant_id', :tid, true)"), {"tid": str(gv_id)})
        gv_tenants = conn.execute(text("SELECT DISTINCT tenant_id FROM sms.students")).scalars().all()
        assert gv_tenants == [gv_id]

        # Attempt to INSERT a row belonging to Meridian while scoped to Green Valley -> blocked by WITH CHECK
        with pytest.raises(Exception) as exc_info:
            conn.execute(
                text(
                    "INSERT INTO sms.departments (tenant_id, dept_code, dept_name) "
                    "VALUES (:tid, 'ILLEGAL', 'Cross Tenant Dept')"
                ),
                {"tid": str(mi_id)},
            )
        assert "row-level security" in str(exc_info.value).lower()


def test_append_only_tables_deny_runtime_update_delete(owner_engine):
    with owner_engine.connect() as conn:
        for tbl in APPEND_ONLY_TABLES:
            can_upd = conn.execute(
                text("SELECT has_table_privilege('sms_backend_runtime', :tbl, 'UPDATE')"),
                {"tbl": f"sms.{tbl}"},
            ).scalar_one()
            can_del = conn.execute(
                text("SELECT has_table_privilege('sms_backend_runtime', :tbl, 'DELETE')"),
                {"tbl": f"sms.{tbl}"},
            ).scalar_one()
            assert can_upd is False, f"sms_backend_runtime should NOT have UPDATE on sms.{tbl}"
            assert can_del is False, f"sms_backend_runtime should NOT have DELETE on sms.{tbl}"


def test_cross_tenant_composite_fk_rejected(owner_engine):
    with owner_engine.connect() as conn:
        gv_id = conn.execute(text("SELECT id FROM sms.schools WHERE school_code = 'greenvalley-cbse'")).scalar_one()
        mi_section_id = conn.execute(
            text("SELECT id FROM sms.sections WHERE tenant_id = (SELECT id FROM sms.schools WHERE school_code = 'meridian-ib') LIMIT 1")
        ).scalar_one()
    with pytest.raises(Exception) as exc_info:
        with owner_engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO sms.students (tenant_id, admission_number, first_name, date_of_birth, current_section_id) "
                    "VALUES (:tid, :adm, 'BadRef', :dob, :sec)"
                ),
                {"tid": str(gv_id), "adm": f"BAD-{uuid4().hex[:8]}", "dob": date(2012, 1, 1), "sec": str(mi_section_id)},
            )
    assert "foreign key" in str(exc_info.value).lower()


def test_timetable_overlap_constraint_blocks_conflict(owner_engine):
    with owner_engine.connect() as conn:
        slot = conn.execute(
            text(
                "SELECT tenant_id, academic_year_id, section_id, subject_id, teacher_id, classroom_id "
                "FROM sms.timetable_slots WHERE day_of_week = 1 AND period_number = 1 LIMIT 1"
            )
        ).one()
    # Overlapping time window 09:15 - 10:00 vs existing 09:00 - 09:45 on Monday!
    with pytest.raises(Exception) as exc_info:
        with owner_engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO sms.timetable_slots "
                    "(tenant_id, academic_year_id, section_id, subject_id, teacher_id, classroom_id, day_of_week, period_number, start_time, end_time) "
                    "VALUES (:tid, :yid, :sec, :sub, :tr, :cr, 1, 2, :st, :et)"
                ),
                {
                    "tid": slot[0], "yid": slot[1], "sec": slot[2], "sub": slot[3],
                    "tr": slot[4], "cr": slot[5], "st": time(9, 15), "et": time(10, 0),
                },
            )
    msg = str(exc_info.value).lower()
    assert "exclusion" in msg or "overlap" in msg or "conflicts with existing key" in msg
