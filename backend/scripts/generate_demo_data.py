"""Idempotent synthetic demo data generator seeding two isolated schools (CBSE & IB)."""
from datetime import date, datetime, time, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import text

from app.core.database import engine, set_tenant_context
from app.core.security import hash_password

DEMO_PASSWORD_HASH = hash_password("DemoPass#2026")

TENANTS = [
    {
        "school_code": "greenvalley-cbse",
        "display_name": "Green Valley Public School",
        "education_board": "CBSE",
        "city": "Bengaluru",
        "state": "Karnataka",
        "branch_code": "MAIN",
        "branch_name": "Indiranagar Campus",
        "year_name": "2026-27",
        "class_code": "G10",
        "class_name": "Grade 10",
        "grade_level": 10,
        "section_name": "A",
        "currency_code": "INR",
        "prefix": "GV",
    },
    {
        "school_code": "meridian-ib",
        "display_name": "Meridian International Academy",
        "education_board": "IB",
        "city": "Hyderabad",
        "state": "Telangana",
        "branch_code": "MAIN",
        "branch_name": "Gachibowli Campus",
        "year_name": "2026-27",
        "class_code": "MYP5",
        "class_name": "MYP Year 5",
        "grade_level": 10,
        "section_name": "A",
        "currency_code": "INR",
        "prefix": "MI",
    },
]


def _get_or_create_user(conn, tenant_id: UUID, branch_id: UUID, email: str, full_name: str, phone: str, role_code: str) -> UUID:
    row = conn.execute(
        text(
            "SELECT id FROM sms.users WHERE tenant_id = :tid AND lower(btrim(email)) = lower(btrim(:email))"
        ),
        {"tid": tenant_id, "email": email},
    ).scalar_one_or_none()
    if row is None:
        row = conn.execute(
            text(
                "INSERT INTO sms.users (tenant_id, primary_branch_id, full_name, email, phone, password_hash) "
                "VALUES (:tid, :bid, :name, :email, :phone, :pw) RETURNING id"
            ),
            {"tid": tenant_id, "bid": branch_id, "name": full_name, "email": email, "phone": phone, "pw": DEMO_PASSWORD_HASH},
        ).scalar_one()
    conn.execute(
        text(
            "INSERT INTO sms.user_roles (tenant_id, user_id, role_code) VALUES (:tid, :uid, :rc) ON CONFLICT DO NOTHING"
        ),
        {"tid": tenant_id, "uid": row, "rc": role_code},
    )
    conn.execute(
        text(
            "INSERT INTO sms.user_branches (tenant_id, user_id, branch_id) VALUES (:tid, :uid, :bid) ON CONFLICT DO NOTHING"
        ),
        {"tid": tenant_id, "uid": row, "bid": branch_id},
    )
    return row


def seed_tenant(spec: dict) -> UUID:
    code = spec["school_code"]
    pfx = spec["prefix"]
    with engine.begin() as conn:
        tid = conn.execute(
            text("SELECT id FROM sms.schools WHERE school_code = :code"), {"code": code}
        ).scalar_one_or_none()
        if tid is None:
            tid = conn.execute(
                text(
                    "INSERT INTO sms.schools (school_code, display_name, education_board, school_type, city, state, country, subscription_plan) "
                    "VALUES (:code, :name, :board, 'co_ed', :city, :state, 'India', 'enterprise') RETURNING id"
                ),
                {"code": code, "name": spec["display_name"], "board": spec["education_board"], "city": spec["city"], "state": spec["state"]},
            ).scalar_one()

        set_tenant_context(conn, tid)

        conn.execute(
            text(
                "INSERT INTO sms.school_settings (tenant_id, currency_code, contact_email) "
                "VALUES (:tid, :cur, :email) ON CONFLICT (tenant_id) DO NOTHING"
            ),
            {"tid": tid, "cur": spec["currency_code"], "email": f"info@{code}.edu.in"},
        )
        conn.execute(
            text(
                "INSERT INTO sms.tenant_modules (tenant_id, module_code, is_enabled) "
                "SELECT :tid, module_code, true FROM sms.modules ON CONFLICT DO NOTHING"
            ),
            {"tid": tid},
        )

        branch_id = conn.execute(
            text(
                "INSERT INTO sms.branches (tenant_id, branch_code, branch_name, city, state, country) "
                "VALUES (:tid, :bc, :bn, :city, :state, 'India') "
                "ON CONFLICT (tenant_id, branch_code) DO UPDATE SET branch_name = EXCLUDED.branch_name RETURNING id"
            ),
            {"tid": tid, "bc": spec["branch_code"], "bn": spec["branch_name"], "city": spec["city"], "state": spec["state"]},
        ).scalar_one()

        year_id = conn.execute(
            text(
                "INSERT INTO sms.academic_years (tenant_id, year_name, start_date, end_date, is_current, status) "
                "VALUES (:tid, :yn, :sd, :ed, true, 'active') "
                "ON CONFLICT (tenant_id, year_name) DO UPDATE SET is_current = true RETURNING id"
            ),
            {"tid": tid, "yn": spec["year_name"], "sd": date(2026, 4, 1), "ed": date(2027, 3, 31)},
        ).scalar_one()

        # Users covering all 7 school roles + restricted driver
        admin_id = _get_or_create_user(conn, tid, branch_id, f"admin@{code}.edu.in", f"{pfx} School Admin", f"+9190000{pfx == 'GV' and '1' or '2'}0001", "admin")
        _get_or_create_user(conn, tid, branch_id, f"principal@{code}.edu.in", f"{pfx} Principal", f"+9190000{pfx == 'GV' and '1' or '2'}0002", "principal")
        _get_or_create_user(conn, tid, branch_id, f"hr@{code}.edu.in", f"{pfx} HR Manager", f"+9190000{pfx == 'GV' and '1' or '2'}0003", "hr")
        _get_or_create_user(conn, tid, branch_id, f"office@{code}.edu.in", f"{pfx} Accountant", f"+9190000{pfx == 'GV' and '1' or '2'}0004", "office")
        teacher_uid = _get_or_create_user(conn, tid, branch_id, f"teacher1@{code}.edu.in", f"{pfx} Meera Nair", f"+9190000{pfx == 'GV' and '1' or '2'}0005", "teacher")
        parent_uid = _get_or_create_user(conn, tid, branch_id, f"parent1@{code}.edu.in", f"{pfx} Rajesh Rao", f"+9190000{pfx == 'GV' and '1' or '2'}0006", "parent")
        student1_uid = _get_or_create_user(conn, tid, branch_id, f"student1@{code}.edu.in", f"{pfx} Aarav Rao", f"+9190000{pfx == 'GV' and '1' or '2'}0007", "student")
        driver_uid = _get_or_create_user(conn, tid, branch_id, f"driver1@{code}.edu.in", f"{pfx} Suresh Kumar", f"+9190000{pfx == 'GV' and '1' or '2'}0008", "driver")

        conn.execute(
            text(
                "INSERT INTO sms.driver_access_profiles (tenant_id, user_id, license_class, license_last4) "
                "VALUES (:tid, :uid, 'HMV', '4821') ON CONFLICT (tenant_id, user_id) DO NOTHING"
            ),
            {"tid": tid, "uid": driver_uid},
        )

        dept_id = conn.execute(
            text(
                "INSERT INTO sms.departments (tenant_id, branch_id, dept_code, dept_name) "
                "VALUES (:tid, :bid, 'SCI', 'Science & Mathematics') "
                "ON CONFLICT (tenant_id, dept_code) DO UPDATE SET dept_name = EXCLUDED.dept_name RETURNING id"
            ),
            {"tid": tid, "bid": branch_id},
        ).scalar_one()

        teacher_emp_id = conn.execute(
            text(
                "INSERT INTO sms.employees (tenant_id, branch_id, user_id, department_id, employee_code, designation, first_name, last_name, joining_date) "
                "VALUES (:tid, :bid, :uid, :did, :ec, 'Senior Teacher', 'Meera', 'Nair', :jd) "
                "ON CONFLICT (tenant_id, employee_code) DO UPDATE SET designation = EXCLUDED.designation RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "uid": teacher_uid, "did": dept_id, "ec": f"{pfx}-EMP-001", "jd": date(2022, 6, 1)},
        ).scalar_one()

        driver_emp_id = conn.execute(
            text(
                "INSERT INTO sms.employees (tenant_id, branch_id, user_id, employee_code, designation, first_name, last_name, joining_date) "
                "VALUES (:tid, :bid, :uid, :ec, 'Bus Driver', 'Suresh', 'Kumar', :jd) "
                "ON CONFLICT (tenant_id, employee_code) DO UPDATE SET designation = EXCLUDED.designation RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "uid": driver_uid, "ec": f"{pfx}-EMP-002", "jd": date(2021, 4, 15)},
        ).scalar_one()

        teacher_id = conn.execute(
            text(
                "INSERT INTO sms.teachers (tenant_id, employee_id, specialization, experience_years) "
                "VALUES (:tid, :eid, 'Mathematics', 8.5) "
                "ON CONFLICT (tenant_id, employee_id) DO UPDATE SET specialization = EXCLUDED.specialization RETURNING id"
            ),
            {"tid": tid, "eid": teacher_emp_id},
        ).scalar_one()

        term_id = conn.execute(
            text(
                "INSERT INTO sms.academic_terms (tenant_id, academic_year_id, term_code, term_name, term_order, start_date, end_date, is_current) "
                "VALUES (:tid, :yid, 'T1', 'Term 1', 1, :sd, :ed, true) "
                "ON CONFLICT (tenant_id, academic_year_id, term_code) DO UPDATE SET is_current = true RETURNING id"
            ),
            {"tid": tid, "yid": year_id, "sd": date(2026, 4, 1), "ed": date(2026, 9, 30)},
        ).scalar_one()

        classroom_id = conn.execute(
            text(
                "INSERT INTO sms.classrooms (tenant_id, branch_id, room_code, room_name, capacity) "
                "VALUES (:tid, :bid, 'R101', 'Room 101', 40) "
                "ON CONFLICT (tenant_id, branch_id, room_code) DO UPDATE SET room_name = EXCLUDED.room_name RETURNING id"
            ),
            {"tid": tid, "bid": branch_id},
        ).scalar_one()

        class_id = conn.execute(
            text(
                "INSERT INTO sms.classes (tenant_id, branch_id, class_code, class_name, grade_level, education_board, capacity) "
                "VALUES (:tid, :bid, :cc, :cn, :gl, :board, 40) "
                "ON CONFLICT (tenant_id, class_code) DO UPDATE SET class_name = EXCLUDED.class_name RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "cc": spec["class_code"], "cn": spec["class_name"], "gl": spec["grade_level"], "board": spec["education_board"]},
        ).scalar_one()

        section_id = conn.execute(
            text(
                "INSERT INTO sms.sections (tenant_id, branch_id, class_id, academic_year_id, section_name, classroom_id, class_teacher_id) "
                "VALUES (:tid, :bid, :cid, :yid, :sn, :crid, :trid) "
                "ON CONFLICT (tenant_id, class_id, academic_year_id, section_name) DO UPDATE SET classroom_id = EXCLUDED.classroom_id RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "cid": class_id, "yid": year_id, "sn": spec["section_name"], "crid": classroom_id, "trid": teacher_id},
        ).scalar_one()

        subject_id = conn.execute(
            text(
                "INSERT INTO sms.subjects (tenant_id, department_id, subject_code, subject_name, education_board, credits) "
                "VALUES (:tid, :did, 'MATH', 'Mathematics', :board, 4.0) "
                "ON CONFLICT (tenant_id, subject_code) DO UPDATE SET subject_name = EXCLUDED.subject_name RETURNING id"
            ),
            {"tid": tid, "did": dept_id, "board": spec["education_board"]},
        ).scalar_one()

        # Two students linked to one parent (demonstrates multi-child parent)
        student1_id = conn.execute(
            text(
                "INSERT INTO sms.students (tenant_id, branch_id, user_id, admission_number, roll_number, first_name, last_name, date_of_birth, gender, blood_group, current_academic_year_id, current_section_id) "
                "VALUES (:tid, :bid, :uid, :adm, '01', 'Aarav', 'Rao', :dob, 'male', 'O+', :yid, :sid) "
                "ON CONFLICT (tenant_id, admission_number) DO UPDATE SET current_section_id = EXCLUDED.current_section_id RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "uid": student1_uid, "adm": f"{pfx}-ADM-2026-001", "dob": date(2011, 5, 14), "yid": year_id, "sid": section_id},
        ).scalar_one()

        student2_id = conn.execute(
            text(
                "INSERT INTO sms.students (tenant_id, branch_id, admission_number, roll_number, first_name, last_name, date_of_birth, gender, blood_group, current_academic_year_id, current_section_id) "
                "VALUES (:tid, :bid, :adm, '02', 'Ananya', 'Rao', :dob, 'female', 'A+', :yid, :sid) "
                "ON CONFLICT (tenant_id, admission_number) DO UPDATE SET current_section_id = EXCLUDED.current_section_id RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "adm": f"{pfx}-ADM-2026-002", "dob": date(2013, 8, 22), "yid": year_id, "sid": section_id},
        ).scalar_one()

        parent_id = conn.execute(
            text("SELECT id FROM sms.parents WHERE tenant_id = :tid AND user_id = :uid"),
            {"tid": tid, "uid": parent_uid},
        ).scalar_one_or_none()
        if parent_id is None:
            parent_id = conn.execute(
                text(
                    "INSERT INTO sms.parents (tenant_id, user_id, full_name, relationship_default, phone, email, occupation) "
                    "VALUES (:tid, :uid, 'Rajesh Rao', 'father', :ph, :em, 'Engineer') RETURNING id"
                ),
                {"tid": tid, "uid": parent_uid, "ph": f"+9190000{pfx == 'GV' and '1' or '2'}0006", "em": f"parent1@{code}.edu.in"},
            ).scalar_one()

        for sid in (student1_id, student2_id):
            conn.execute(
                text(
                    "INSERT INTO sms.student_guardians (tenant_id, student_id, parent_id, relationship, is_primary_contact, is_fee_payer, is_pickup_authorized) "
                    "VALUES (:tid, :sid, :pid, 'father', true, true, true) ON CONFLICT DO NOTHING"
                ),
                {"tid": tid, "sid": sid, "pid": parent_id},
            )
            conn.execute(
                text(
                    "INSERT INTO sms.student_enrollments (tenant_id, student_id, academic_year_id, class_id, section_id, roll_number) "
                    "VALUES (:tid, :sid, :yid, :cid, :secid, '01') ON CONFLICT (tenant_id, student_id, academic_year_id) DO NOTHING"
                ),
                {"tid": tid, "sid": sid, "yid": year_id, "cid": class_id, "secid": section_id},
            )

        # Timetable slot (Monday period 1)
        conn.execute(
            text(
                "INSERT INTO sms.timetable_slots (tenant_id, branch_id, academic_year_id, section_id, subject_id, teacher_id, classroom_id, day_of_week, period_number, start_time, end_time) "
                "VALUES (:tid, :bid, :yid, :sec, :sub, :tr, :cr, 1, 1, :st, :et) "
                "ON CONFLICT DO NOTHING"
            ),
            {"tid": tid, "bid": branch_id, "yid": year_id, "sec": section_id, "sub": subject_id, "tr": teacher_id, "cr": classroom_id, "st": time(9, 0), "et": time(9, 45)},
        )

        # Exam + Schedule + Result
        exam_id = conn.execute(
            text(
                "INSERT INTO sms.exams (tenant_id, branch_id, academic_year_id, term_id, exam_code, exam_name, exam_type, status) "
                "VALUES (:tid, :bid, :yid, :term, 'MID1', 'Midterm Examination', 'midterm', 'published') "
                "ON CONFLICT (tenant_id, academic_year_id, exam_code) DO UPDATE SET status = 'published' RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "yid": year_id, "term": term_id},
        ).scalar_one()

        sched_id = conn.execute(
            text("SELECT id FROM sms.exam_schedules WHERE tenant_id = :tid AND exam_id = :eid AND subject_id = :sub"),
            {"tid": tid, "eid": exam_id, "sub": subject_id},
        ).scalar_one_or_none()
        if sched_id is None:
            sched_id = conn.execute(
                text(
                    "INSERT INTO sms.exam_schedules (tenant_id, exam_id, class_id, section_id, subject_id, classroom_id, exam_date, max_marks, pass_marks) "
                    "VALUES (:tid, :eid, :cid, :sec, :sub, :cr, :ed, 100.00, 35.00) RETURNING id"
                ),
                {"tid": tid, "eid": exam_id, "cid": class_id, "sec": section_id, "sub": subject_id, "cr": classroom_id, "ed": date(2026, 9, 15)},
            ).scalar_one()

        conn.execute(
            text(
                "INSERT INTO sms.exam_results (tenant_id, exam_schedule_id, student_id, marks_obtained, grade_label, grade_point, result_status, approval_status, entered_by_user_id) "
                "VALUES (:tid, :sc, :st, 92.50, 'A1', 10.0, 'pass', 'published', :uid) "
                "ON CONFLICT (tenant_id, exam_schedule_id, student_id) DO NOTHING"
            ),
            {"tid": tid, "sc": sched_id, "st": student1_id, "uid": teacher_uid},
        )

        # Fee invoice + payment + double-entry ledger
        cat_id = conn.execute(
            text(
                "INSERT INTO sms.fee_categories (tenant_id, category_code, category_name) "
                "VALUES (:tid, 'TUITION', 'Tuition Fee') "
                "ON CONFLICT (tenant_id, category_code) DO UPDATE SET category_name = EXCLUDED.category_name RETURNING id"
            ),
            {"tid": tid},
        ).scalar_one()

        inv_id = conn.execute(
            text(
                "INSERT INTO sms.fee_invoices (tenant_id, branch_id, student_id, academic_year_id, invoice_number, due_date, subtotal_amount, total_amount, paid_amount, balance_amount, status) "
                "VALUES (:tid, :bid, :st, :yid, :inv, :dd, 25000.00, 25000.00, 25000.00, 0.00, 'paid') "
                "ON CONFLICT (tenant_id, invoice_number) DO UPDATE SET status = 'paid' RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "st": student1_id, "yid": year_id, "inv": f"{pfx}-INV-2026-0001", "dd": date(2026, 5, 10)},
        ).scalar_one()

        pay_id = conn.execute(
            text(
                "INSERT INTO sms.fee_payments (tenant_id, branch_id, student_id, invoice_id, amount, payment_method, receipt_number, payment_status, collected_by_user_id) "
                "VALUES (:tid, :bid, :st, :inv, 25000.00, 'upi', :rcpt, 'completed', :uid) "
                "ON CONFLICT (tenant_id, receipt_number) DO UPDATE SET payment_status = 'completed' RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "st": student1_id, "inv": inv_id, "rcpt": f"{pfx}-RCPT-2026-0001", "uid": admin_id},
        ).scalar_one()

        for entry_type, acc_code, acc_name in (("debit", "1010", "Bank / UPI Clearing"), ("credit", "4010", "Tuition Fee Income")):
            conn.execute(
                text(
                    "INSERT INTO sms.financial_ledger_entries (tenant_id, branch_id, entry_number, account_code, account_name, entry_type, amount, reference_type, reference_id, posted_by_user_id) "
                    "VALUES (:tid, :bid, :en, :ac, :an, :et, 25000.00, 'payment', :rid, :uid) ON CONFLICT DO NOTHING"
                ),
                {"tid": tid, "bid": branch_id, "en": f"{pfx}-JRN-2026-0001", "ac": acc_code, "an": acc_name, "et": entry_type, "rid": pay_id, "uid": admin_id},
            )

        # Transport vehicle + route + stop
        veh_id = conn.execute(
            text(
                "INSERT INTO sms.transport_vehicles (tenant_id, branch_id, registration_number, seating_capacity, driver_employee_id) "
                "VALUES (:tid, :bid, :reg, 40, :drv) "
                "ON CONFLICT (tenant_id, registration_number) DO UPDATE SET driver_employee_id = EXCLUDED.driver_employee_id RETURNING id"
            ),
            {"tid": tid, "bid": branch_id, "reg": f"KA01{pfx}1001", "drv": driver_emp_id},
        ).scalar_one()

        conn.execute(
            text(
                "INSERT INTO sms.transport_routes (tenant_id, branch_id, route_code, route_name, vehicle_id, monthly_fee) "
                "VALUES (:tid, :bid, 'R1', 'City Express Route 1', :vid, 2200.00) ON CONFLICT DO NOTHING"
            ),
            {"tid": tid, "bid": branch_id, "vid": veh_id},
        )

        # Audit log entry
        existing_audit = conn.execute(
            text("SELECT count(*) FROM sms.audit_logs WHERE tenant_id = :tid AND action = 'demo.seed'"),
            {"tid": tid},
        ).scalar_one()
        if existing_audit == 0:
            conn.execute(
                text(
                    "INSERT INTO sms.audit_logs (tenant_id, actor_user_id, action, entity_type, entity_id, metadata) "
                    "VALUES (:tid, :uid, 'demo.seed', 'schools', :tid, '{\"synthetic\": true}'::jsonb)"
                ),
                {"tid": tid, "uid": admin_id},
            )

    return tid


def main() -> None:
    created = []
    for spec in TENANTS:
        tid = seed_tenant(spec)
        created.append((spec["school_code"], str(tid)))
    print("Synthetic demo tenants seeded:", created)


if __name__ == "__main__":
    main()
