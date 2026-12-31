"""Explicit local demo only. One atomic fixture, isolated to its own new branch."""

import sys
from datetime import date
from decimal import Decimal

from sqlalchemy import text

from app.academic.repository import School
from app.api.v1.deps import Principal, owner_engine, tenant_conn
from app.core.config import get_settings
from app.operations import finance, hr, payroll
from app.operations.core import insert


def seed():
    cfg = get_settings()
    if not (
        cfg.demo_enabled and cfg.allow_demo_seed and sys.argv[1:] == ["--development"]
    ):
        raise SystemExit(
            "Enable local demo mode and ALLOW_DEMO_SEED, then pass --development"
        )
    with owner_engine.connect() as c:
        tid = c.execute(
            text("select id from sms.schools where school_code='greenvalley-cbse'")
        ).scalar_one()
    with tenant_conn(tid) as conn:

        def actor(role):
            uid = conn.execute(
                text("select user_id from sms.user_roles where role_code=:role"),
                {"role": role},
            ).scalar_one()
            return Principal(uid, tid, "Demo", None, False, [role])

        admin = actor("admin")
        principal = actor("principal")
        db = School(conn, admin, None, None)
        if db.scalar("select id from sms.branches where branch_code='OPSDEMO'"):
            print("Demo branch already exists. No changes.")
            return
        db.year = db.one(
            "select id from sms.academic_years where start_date<='2026-09-01' and end_date>='2026-09-30'"
        )["id"]
        db.branch = insert(
            db,
            "branches",
            branch_code="OPSDEMO",
            branch_name="Lakeside Demonstration Campus",
        )
        for role in ("admin", "principal", "hr", "office"):
            db.query(
                "insert into sms.user_branches(tenant_id,user_id,branch_id) values(:tid,:u,:b)",
                u=actor(role).user_id,
            )

        def local(table, **kw):
            return insert(db, table, branch_id=db.branch, **kw)

        departments = []
        for idx, name in enumerate(
            ["Sciences", "Languages", "Mathematics", "Administration", "Facilities"]
        ):
            departments.append(
                local("departments", dept_code="OPS" + str(idx), dept_name=name)
            )
        for name in ["Teacher", "Coordinator", "Assistant"]:
            local("designations", name=name)
        leave = insert(
            db,
            "leave_types",
            leave_code="OPSCL",
            leave_name="Demo casual leave",
            annual_quota=12,
            is_paid=True,
        )
        for n in range(150):
            first, last = name_for(n)
            emp = local(
                "employees",
                employee_code=f"OPS{n:03}",
                designation="Teacher"
                if n < 100
                else ["Coordinator", "Assistant"][n % 2],
                department_id=departments[n % 3 if n < 100 else n % 2 + 3],
                first_name=first,
                last_name=last,
                joining_date=date(2025, 4, 1),
            )
            if n < 100:
                insert(
                    db,
                    "teachers",
                    employee_id=emp,
                    specialization=["Science", "English", "Mathematics"][n % 3],
                )
            insert(
                db,
                "employee_salary_structures",
                employee_id=emp,
                effective_from=date(2026, 4, 1),
                basic_salary=28000 + n * 175,
            )
            insert(
                db,
                "employee_attendance",
                employee_id=emp,
                attendance_date=date(2026, 9, 1),
                status="late" if n % 11 == 0 else "present",
            )
            if n % 15 == 0:
                hr.workforce(
                    db,
                    "leave",
                    {
                        "employee_id": emp,
                        "leave_type_id": leave,
                        "start_date": date(2026, 9, 8),
                        "end_date": date(2026, 9, 8),
                        "reason": "Personal appointment",
                    },
                )
        rid = payroll.process(db, date(2026, 9, 1))
        payroll.transition(db, "processing", rid, "submit")
        db.user = principal
        payroll.transition(db, "approvals", rid, "approve")
        db.user = admin
        payroll.create(
            db, "disbursement", {"run_id": rid, "payment_reference": "DEMO-202609"}
        )
        vendor = local(
            "vendors", name="Lakeside School Supplies", contact="office@example.test"
        )
        for i, category in enumerate(["Books", "Maintenance", "Electricity"]):
            expense = finance.transact(
                db,
                "expenses",
                {
                    "vendor_id": vendor,
                    "category": category,
                    "amount": Decimal(3000 + 950 * i),
                    "expense_date": date(2026, 9, 10),
                    "reference": f"OPS-{i}",
                },
            )
            db.user = principal
            finance.transition(db, "expenses", expense, "approve")
            db.user = admin
        category = insert(
            db,
            "fee_categories",
            category_code="OPSTUITION",
            category_name="Lakeside tuition",
        )
        for grade in range(1, 11):
            cls = local(
                "classes",
                class_name=f"Grade {grade}",
                class_code=f"OPSG{grade}",
                grade_level=grade,
                capacity=100,
            )
            fee = local(
                "fee_structures",
                academic_year_id=db.year,
                class_id=cls,
                fee_category_id=category,
                structure_name=f"Tuition {grade}",
                amount=15000 + grade * 1000,
                frequency="annual",
                due_day=10,
            )
            for letter in "AB":
                section = local(
                    "sections",
                    academic_year_id=db.year,
                    class_id=cls,
                    section_name=letter,
                    max_capacity=50,
                )
                for i in range(50):
                    code = f"OPS-{grade}{letter}{i:02}"
                    first, last = name_for(i + grade * 50 + ord(letter))
                    sid = local(
                        "students",
                        admission_number=code,
                        first_name=first,
                        last_name=last,
                        date_of_birth=date(2020 - grade, i % 12 + 1, i % 27 + 1),
                        current_section_id=section,
                        current_academic_year_id=db.year,
                        admission_date=date(2026, 4, 1),
                    )
                    insert(
                        db,
                        "student_enrollments",
                        student_id=sid,
                        academic_year_id=db.year,
                        class_id=cls,
                        section_id=section,
                        roll_number=str(i + 1),
                    )
                    finance.assign(
                        db,
                        {
                            "student_id": sid,
                            "fee_structure_id": fee,
                            "discount_amount": Decimal(500 if i % 10 == 0 else 0),
                            "concession_reason": "Merit" if i % 10 == 0 else "Standard",
                        },
                    )
                    if i % 4:
                        row = db.one(
                            "select id,total_amount from sms.fee_invoices where student_id=:sid",
                            sid=sid,
                        )
                        finance.transact(
                            db,
                            "collection",
                            {
                                "invoice_id": row["id"],
                                "transaction_reference": code,
                                "payment_method": ["upi", "cash", "card"][i % 3],
                                "amount": row["total_amount"]
                                if i % 2
                                else Decimal(5000),
                            },
                        )
        db.log("demo.seed", "branches", db.branch)
        print("Created demo cohort with 1000 students and 150 employees")


def name_for(i):
    first = [
        "Asha",
        "Riya",
        "Neha",
        "Meera",
        "Maya",
        "Isha",
        "Pooja",
        "Nisha",
        "Aditi",
        "Navya",
        "Anil",
        "Kiran",
        "Raj",
        "Rahul",
        "Aman",
        "Ravi",
        "Arjun",
        "Kabir",
        "Nikhil",
        "Rohan",
    ]
    last = [
        "Rao",
        "Iyer",
        "Khan",
        "Patel",
        "Singh",
        "Shah",
        "Sen",
        "Nair",
        "Roy",
        "Verma",
        "Mehta",
        "Das",
        "Bose",
        "Jain",
        "Menon",
        "Kumar",
        "Joshi",
        "Sharma",
    ]
    return first[i % len(first)], last[(i // len(first)) % len(last)]


if __name__ == "__main__":
    seed()
