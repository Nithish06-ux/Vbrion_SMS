"""Idempotent development demo seed script for Greenfield International School & 8 Argon2id accounts.

SAFETY:
- Refuses to execute unless DEMO_MODE=true AND ALLOW_DEMO_SEED=true AND NODE_ENV != production.
- Loads demo passwords exclusively from gitignored backend/.env.demo (or process env).
- Never stores plaintext passwords; hashes exclusively with Argon2id.
- Safe to run repeatedly with zero duplicate records.
"""
import os
import sys
from datetime import date, datetime, time, timezone
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")
demo_env = BACKEND_DIR / ".env.demo"
if demo_env.exists():
    load_dotenv(demo_env, override=False)

from app.core.config import get_settings  # noqa: E402
from app.core.security import hash_password  # noqa: E402


def _require_bool_env(name: str) -> bool:
    return os.getenv(name, "").strip().lower() in ("1", "true", "yes")


def _require_password(env_name: str) -> str:
    val = os.getenv(env_name, "").strip()
    if not val or "replace-with" in val:
        raise RuntimeError(f"Missing demo password in environment variable {env_name} (check backend/.env.demo).")
    return val


def seed() -> None:
    node_env = os.getenv("NODE_ENV", "development").strip().lower()
    if node_env in ("production", "prod"):
        print("ABORTED: Refusing to seed demo accounts in production environment.", file=sys.stderr)
        sys.exit(2)
    if not (_require_bool_env("DEMO_MODE") and _require_bool_env("ALLOW_DEMO_SEED")):
        print("ABORTED: Both DEMO_MODE=true and ALLOW_DEMO_SEED=true are required.", file=sys.stderr)
        sys.exit(2)

    settings = get_settings()
    if not settings.demo_enabled:
        raise RuntimeError("A local development database is required")
    school_code = os.getenv("DEMO_SCHOOL_CODE", "greenfield").strip().lower()
    school_name = os.getenv("DEMO_SCHOOL_NAME", "Greenfield International School").strip()

    pw_super = _require_password("DEMO_PW_SUPER_ADMIN")
    pw_admin = _require_password("DEMO_PW_ADMIN")
    pw_principal = _require_password("DEMO_PW_PRINCIPAL")
    pw_hr = _require_password("DEMO_PW_HR")
    pw_office = _require_password("DEMO_PW_OFFICE")
    pw_teacher = _require_password("DEMO_PW_TEACHER")
    pw_student = _require_password("DEMO_PW_STUDENT")
    pw_parent = _require_password("DEMO_PW_PARENT")

    # Ensure owner connection for platform tables + initial tenant setup
    engine = create_engine(settings.sqlalchemy_migration_url, future=True)
    now = datetime.now(timezone.utc)

    with engine.begin() as conn:
        from scripts.seed_roles_permissions import ensure_catalog
        ensure_catalog(conn)
        # 1. Separate Platform Super Admin (sms.platform_admins)
        sa_id = conn.execute(
            text("SELECT id FROM sms.platform_admins WHERE lower(btrim(email)) = lower(btrim(:email))"),
            {"email": "superadmin@school.test"},
        ).scalar_one_or_none()
        sa_hash = hash_password(pw_super)
        if sa_id is None:
            sa_id = conn.execute(
                text(
                    "INSERT INTO sms.platform_admins (email, full_name, password_hash, is_active) "
                    "VALUES (:email, :name, :pw, true) RETURNING id"
                ),
                {"email": "superadmin@school.test", "name": "Arjun Mehta", "pw": sa_hash},
            ).scalar_one()
        else:
            conn.execute(
                text(
                    "UPDATE sms.platform_admins SET full_name = :name, password_hash = :pw, is_active = true "
                    "WHERE id = :id"
                ),
                {"id": sa_id, "name": "Arjun Mehta", "pw": sa_hash},
            )

        # 2. Demo school: Greenfield International School
        tid = conn.execute(
            text("SELECT id FROM sms.schools WHERE school_code = :code"),
            {"code": school_code},
        ).scalar_one_or_none()
        if tid is None:
            tid = conn.execute(
                text(
                    "INSERT INTO sms.schools ("
                    "school_code, display_name, education_board, school_type, establishment_year, "
                    "city, district, state, country, postal_code, principal_name, principal_email, "
                    "subscription_plan, status"
                    ") VALUES ("
                    ":code, :name, 'CBSE', 'co_ed', 2008, "
                    "'Bengaluru', 'Bengaluru Urban', 'Karnataka', 'India', '560038', "
                    "'Dr. Lakshmi Narayanan', 'principal@school.test', 'enterprise', 'active'"
                    ") RETURNING id"
                ),
                {"code": school_code, "name": school_name},
            ).scalar_one()
        else:
            conn.execute(
                text("UPDATE sms.schools SET display_name = :name, status = 'active' WHERE id = :tid"),
                {"tid": tid, "name": school_name},
            )

        # Set tenant RLS context
        conn.execute(text("SELECT set_config('sms.tenant_id', :tid, true)"), {"tid": str(tid)})

        # School settings & all 23 modules enabled
        conn.execute(
            text(
                "INSERT INTO sms.school_settings (tenant_id, time_zone, preferred_language, currency_code, contact_email, contact_phone, address) "
                "VALUES (:tid, 'Asia/Kolkata', 'en', 'INR', 'info@school.test', '+91-80-4000-1000', '100 Feet Road, Indiranagar, Bengaluru') "
                "ON CONFLICT (tenant_id) DO NOTHING"
            ),
            {"tid": tid},
        )
        conn.execute(
            text(
                "INSERT INTO sms.tenant_modules (tenant_id, module_code, is_enabled) "
                "SELECT :tid, module_code, true FROM sms.modules "
                "ON CONFLICT (tenant_id, module_code) DO UPDATE SET is_enabled = true"
            ),
            {"tid": tid},
        )

        # 3. Main Campus branch
        branch_id = conn.execute(
            text(
                "INSERT INTO sms.branches (tenant_id, branch_code, branch_name, address, city, district, state, country, postal_code, is_active) "
                "VALUES (:tid, 'MAIN', 'Main Campus', '100 Feet Road, Indiranagar', 'Bengaluru', 'Bengaluru Urban', 'Karnataka', 'India', '560038', true) "
                "ON CONFLICT (tenant_id, branch_code) DO UPDATE SET branch_name = EXCLUDED.branch_name, is_active = true "
                "RETURNING id"
            ),
            {"tid": tid},
        ).scalar_one()

        # 4. Academic Year 2026-27
        year_id = conn.execute(
            text(
                "INSERT INTO sms.academic_years (tenant_id, year_name, start_date, end_date, is_current, status) "
                "VALUES (:tid, '2026-27', :sd, :ed, true, 'active') "
                "ON CONFLICT (tenant_id, year_name) DO UPDATE SET is_current = true, status = 'active' "
                "RETURNING id"
            ),
            {"tid": tid, "sd": date(2026, 4, 1), "ed": date(2027, 3, 31)},
        ).scalar_one()

        # 5. Seven School User Accounts (Argon2id password hashes, no duplicate role column on users)
        school_accounts = [
            ("admin@school.test", "Karthik Raman", "+919845000001", "admin", pw_admin),
            ("principal@school.test", "Dr. Lakshmi Narayanan", "+919845000002", "principal", pw_principal),
            ("hr@school.test", "Priya Krishnan", "+919845000003", "hr", pw_hr),
            ("office@school.test", "Vignesh Raj", "+919845000004", "office", pw_office),
            ("teacher@school.test", "Divya Suresh", "+919845000005", "teacher", pw_teacher),
            ("student@school.test", "Aditya Kumar", "+919845000006", "student", pw_student),
            ("parent@school.test", "Suresh Kumar", "+919845000007", "parent", pw_parent),
        ]

        user_ids: dict[str, object] = {}
        for email, full_name, phone, role_code, raw_pw in school_accounts:
            pw_hash = hash_password(raw_pw)
            uid = conn.execute(
                text(
                    "SELECT id FROM sms.users WHERE tenant_id = :tid AND lower(btrim(email)) = lower(btrim(:email))"
                ),
                {"tid": tid, "email": email},
            ).scalar_one_or_none()
            if uid is None:
                uid = conn.execute(
                    text(
                        "INSERT INTO sms.users ("
                        "tenant_id, primary_branch_id, full_name, email, phone, password_hash, "
                        "preferred_language, account_status, is_active, email_verified_at"
                        ") VALUES ("
                        ":tid, :bid, :name, :email, :phone, :pw, 'en', 'active', true, :ev"
                        ") RETURNING id"
                    ),
                    {"tid": tid, "bid": branch_id, "name": full_name, "email": email, "phone": phone, "pw": pw_hash, "ev": now},
                ).scalar_one()
            else:
                conn.execute(
                    text(
                        "UPDATE sms.users SET full_name = :name, phone = :phone, password_hash = :pw, "
                        "primary_branch_id = :bid, is_active = true, account_status = 'active', "
                        "email_verified_at = COALESCE(email_verified_at, :ev), deleted_at = NULL "
                        "WHERE id = :uid"
                    ),
                    {"uid": uid, "bid": branch_id, "name": full_name, "phone": phone, "pw": pw_hash, "ev": now},
                )
            user_ids[role_code] = uid

            conn.execute(
                text(
                    "INSERT INTO sms.user_roles (tenant_id, user_id, role_code) "
                    "VALUES (:tid, :uid, :rc) ON CONFLICT DO NOTHING"
                ),
                {"tid": tid, "uid": uid, "rc": role_code},
            )
            conn.execute(
                text(
                    "INSERT INTO sms.user_branches (tenant_id, user_id, branch_id) "
                    "VALUES (:tid, :uid, :bid) ON CONFLICT DO NOTHING"
                ),
                {"tid": tid, "uid": uid, "bid": branch_id},
            )

        # 6. Realistic domain profiles & parent-student guardian link
        dept_id = conn.execute(
            text(
                "INSERT INTO sms.departments (tenant_id, branch_id, dept_code, dept_name) "
                "VALUES (:tid, :bid, 'ACAD', 'Academics & Sciences') "
                "ON CONFLICT (tenant_id, dept_code) DO UPDATE SET dept_name = EXCLUDED.dept_name RETURNING id"
            ),
            {"tid": tid, "bid": branch_id},
        ).scalar_one()

        teacher_emp_id = conn.execute(
            text(
                "INSERT INTO sms.employees (tenant_id, branch_id, user_id, department_id, employee_code, designation, first_name, last_name, email, phone, joining_date) "
                "VALUES (:tid, :bid, :uid, :did, 'GF-TCH-001', 'Class Teacher & Senior Faculty', 'Divya', 'Suresh', 'teacher@school.test', '+919845000005', :jd) "
                "ON CONFLICT (tenant_id, employee_code) DO UPDATE SET user_id = EXCLUDED.user_id RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "uid": user_ids["teacher"], "did": dept_id, "jd": date(2021, 6, 1)},
        ).scalar_one()

        teacher_id = conn.execute(
            text(
                "INSERT INTO sms.teachers (tenant_id, employee_id, specialization, experience_years) "
                "VALUES (:tid, :eid, 'Mathematics & Physics', 7.5) "
                "ON CONFLICT (tenant_id, employee_id) DO UPDATE SET specialization = EXCLUDED.specialization RETURNING id"
            ),
            {"tid": tid, "eid": teacher_emp_id},
        ).scalar_one()

        classroom_id = conn.execute(
            text(
                "INSERT INTO sms.classrooms (tenant_id, branch_id, room_code, room_name, capacity) "
                "VALUES (:tid, :bid, 'A-101', 'Room A-101', 40) "
                "ON CONFLICT (tenant_id, branch_id, room_code) DO UPDATE SET room_name = EXCLUDED.room_name RETURNING id"
            ),
            {"tid": tid, "bid": branch_id},
        ).scalar_one()

        class_id = conn.execute(
            text(
                "INSERT INTO sms.classes (tenant_id, branch_id, class_code, class_name, grade_level, education_board, capacity) "
                "VALUES (:tid, :bid, 'G10', 'Grade 10', 10, 'CBSE', 40) "
                "ON CONFLICT (tenant_id, class_code) DO UPDATE SET class_name = EXCLUDED.class_name RETURNING id"
            ),
            {"tid": tid, "bid": branch_id},
        ).scalar_one()

        section_a_id = conn.execute(
            text(
                "INSERT INTO sms.sections (tenant_id, branch_id, class_id, academic_year_id, section_name, classroom_id, class_teacher_id) "
                "VALUES (:tid, :bid, :cid, :yid, 'A', :crid, :trid) "
                "ON CONFLICT (tenant_id, class_id, academic_year_id, section_name) DO UPDATE SET class_teacher_id = EXCLUDED.class_teacher_id RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "cid": class_id, "yid": year_id, "crid": classroom_id, "trid": teacher_id},
        ).scalar_one()

        # Unassigned second section (used to verify teacher cannot access unassigned class!)
        section_b_id = conn.execute(
            text(
                "INSERT INTO sms.sections (tenant_id, branch_id, class_id, academic_year_id, section_name) "
                "VALUES (:tid, :bid, :cid, :yid, 'B') "
                "ON CONFLICT (tenant_id, class_id, academic_year_id, section_name) DO UPDATE SET is_active = true RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "cid": class_id, "yid": year_id},
        ).scalar_one()

        subject_id = conn.execute(
            text(
                "INSERT INTO sms.subjects (tenant_id, department_id, subject_code, subject_name, education_board, credits) "
                "VALUES (:tid, :did, 'MATH', 'Mathematics', 'CBSE', 4.0) "
                "ON CONFLICT (tenant_id, subject_code) DO UPDATE SET subject_name = EXCLUDED.subject_name RETURNING id"
            ),
            {"tid": tid, "did": dept_id},
        ).scalar_one()

        conn.execute(
            text(
                "INSERT INTO sms.teacher_assignments (tenant_id, academic_year_id, teacher_id, section_id, subject_id, is_class_advisor) "
                "VALUES (:tid, :yid, :trid, :secid, :subid, true) "
                "ON CONFLICT (tenant_id, academic_year_id, teacher_id, section_id, subject_id) DO UPDATE SET is_class_advisor = true"
            ),
            {"tid": tid, "yid": year_id, "trid": teacher_id, "secid": section_a_id, "subid": subject_id},
        )

        # Student: Aditya Kumar (Grade 10-A)
        student_id = conn.execute(
            text(
                "INSERT INTO sms.students (tenant_id, branch_id, user_id, admission_number, roll_number, first_name, last_name, date_of_birth, gender, blood_group, email, phone, current_academic_year_id, current_section_id) "
                "VALUES (:tid, :bid, :uid, 'GF-2026-0001', '01', 'Aditya', 'Kumar', :dob, 'male', 'B+', 'student@school.test', '+919845000006', :yid, :sec) "
                "ON CONFLICT (tenant_id, admission_number) DO UPDATE SET user_id = EXCLUDED.user_id, current_section_id = EXCLUDED.current_section_id RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "uid": user_ids["student"], "dob": date(2011, 3, 18), "yid": year_id, "sec": section_a_id},
        ).scalar_one()

        # Second student in Grade 10-B (unassigned to Divya & unrelated to Suresh Kumar!)
        conn.execute(
            text(
                "INSERT INTO sms.students (tenant_id, branch_id, admission_number, roll_number, first_name, last_name, date_of_birth, gender, current_academic_year_id, current_section_id) "
                "VALUES (:tid, :bid, 'GF-2026-0002', '01', 'Riya', 'Menon', :dob, 'female', :yid, :sec) "
                "ON CONFLICT (tenant_id, admission_number) DO NOTHING"
            ),
            {"tid": tid, "bid": branch_id, "dob": date(2011, 7, 11), "yid": year_id, "sec": section_b_id},
        )

        conn.execute(
            text(
                "INSERT INTO sms.student_enrollments (tenant_id, student_id, academic_year_id, class_id, section_id, roll_number) "
                "VALUES (:tid, :sid, :yid, :cid, :sec, '01') "
                "ON CONFLICT (tenant_id, student_id, academic_year_id) DO NOTHING"
            ),
            {"tid": tid, "sid": student_id, "yid": year_id, "cid": class_id, "sec": section_a_id},
        )

        # Parent: Suresh Kumar linked to Aditya Kumar
        parent_id = conn.execute(
            text("SELECT id FROM sms.parents WHERE tenant_id = :tid AND user_id = :uid"),
            {"tid": tid, "uid": user_ids["parent"]},
        ).scalar_one_or_none()
        if parent_id is None:
            parent_id = conn.execute(
                text(
                    "INSERT INTO sms.parents (tenant_id, user_id, full_name, relationship_default, phone, email, occupation) "
                    "VALUES (:tid, :uid, 'Suresh Kumar', 'father', '+919845000007', 'parent@school.test', 'Software Architect') RETURNING id"
                ),
                {"tid": tid, "uid": user_ids["parent"]},
            ).scalar_one()

        conn.execute(
            text(
                "INSERT INTO sms.student_guardians (tenant_id, student_id, parent_id, relationship, is_primary_contact, is_emergency_contact, is_fee_payer, is_pickup_authorized) "
                "VALUES (:tid, :sid, :pid, 'father', true, true, true, true) "
                "ON CONFLICT (tenant_id, student_id, parent_id) DO NOTHING"
            ),
            {"tid": tid, "sid": student_id, "pid": parent_id},
        )

        # Timetable slot for teacher
        conn.execute(
            text(
                "INSERT INTO sms.timetable_slots (tenant_id, branch_id, academic_year_id, section_id, subject_id, teacher_id, classroom_id, day_of_week, period_number, start_time, end_time) "
                "VALUES (:tid, :bid, :yid, :sec, :sub, :tr, :cr, 1, 1, :st, :et) ON CONFLICT DO NOTHING"
            ),
            {"tid": tid, "bid": branch_id, "yid": year_id, "sec": section_a_id, "sub": subject_id, "tr": teacher_id, "cr": classroom_id, "st": time(9, 0), "et": time(9, 45)},
        )

        # Audit seed record (idempotent)
        existing_audit = conn.execute(
            text("SELECT count(*) FROM sms.audit_logs WHERE tenant_id = :tid AND action = 'auth.demo_seed'"),
            {"tid": tid},
        ).scalar_one()
        if existing_audit == 0:
            conn.execute(
                text(
                    "INSERT INTO sms.audit_logs (tenant_id, actor_user_id, action, entity_type, entity_id, metadata) "
                    "VALUES (:tid, :uid, 'auth.demo_seed', 'schools', :tid, CAST(:meta AS jsonb))"
                ),
                {"tid": tid, "uid": user_ids["admin"], "meta": '{"school_code":"greenfield","accounts":7}'},
            )

    engine.dispose()
    print(f"Seeded Greenfield International School (school_code={school_code}, tenant_id={tid}) and 8 Argon2id demo accounts.")


if __name__ == "__main__":
    seed()
