from datetime import date
from os import environ
from uuid import uuid4

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api.v1.deps import owner_engine
from app.core.rate_limit import reset_rate_limiter
from app.main import app

load_dotenv(".env.demo")
base = "/api/v1/academic/"


def login(role):
    reset_rate_limiter()
    client = TestClient(app)
    res = client.post(
        "/api/v1/auth/login",
        json={
            "school_code": "greenfield",
            "email": role + "@school.test",
            "password": environ["DEMO_PW_" + role.upper()],
        },
    )
    assert res.status_code == 200
    client.headers["Authorization"] = "Bearer " + res.json()["access_token"]
    branch = res.json()["user"]["branches"][0]["id"]
    context = client.get(base + "context", params={"branch": branch})
    assert context.status_code == 200, context.text
    client.params = {"branch": branch, "year": context.json()["years"][0]["id"]}
    return client, context.json()


@pytest.mark.parametrize(
    "role", ["admin", "principal", "hr", "office", "teacher", "student", "parent"]
)
def test_pages(role):
    c, ctx = login(role)
    for p in ctx["pages"]:
        key = p["key"]
        if key == "attendance":
            continue
        path = key if key == "settings" else "records/" + key
        r = c.get(base + path)
        assert r.status_code == 200, (path, r.text)
        if key in ("students", "teachers", "admissions", "parents"):
            for row in r.json()["rows"][:2]:
                profile = c.get(base + "profiles/" + key + "/" + row["id"])
                assert profile.status_code == 200, profile.text
        if key == "students" and role in ("teacher", "student", "parent"):
            assert [s["first_name"] for s in r.json()["rows"]] == ["Aditya"]
            assert "medical_summary" not in r.text
    assert c.get(base + "dashboard").status_code == (
        200 if role in ("admin", "principal") else 403
    )
    assert (
        c.get(base + "records/classes", params={"branch": str(uuid4())}).status_code
        == 403
    )
    if role != "admin":
        assert (
            c.put(base + "records/academic_years/" + str(uuid4()), json={}).status_code
            == 403
        )


def rows(client, key):
    response = client.get(base + "records/" + key)
    assert response.status_code == 200, response.text
    return response.json()["rows"]


def create(client, key, **data):
    response = client.post(base + "records/" + key, json=data)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_attendance_idempotency_and_delivery():
    from app.academic.jobs import deliver

    c, _ = login("teacher")
    day = date.today().isoformat()
    students = c.get(base + "attendance", params={"day": day}).json()
    assert [s["name"] for s in students] == ["Aditya Kumar"]
    s = students[0]

    def body(status, id):
        return dict(
            actor_id=c.get("/api/v1/auth/me").json()["id"],
            request_id=str(uuid4()),
            date_marked=day,
            section_id=s["section_id"],
            marks={id: status},
            versions={id: s["updated_at"]} if s["updated_at"] else {},
        )

    assert (
        c.post(base + "attendance", json=body("absent", str(uuid4()))).status_code
        == 403
    )
    payload = body("absent", s["id"])
    result = c.post(base + "attendance", json=payload)
    assert result.status_code == 200, result.text
    assert c.post(base + "attendance", json=payload).json()["duplicate"]
    deliver(c.get("/api/v1/auth/me").json()["tenant_id"])
    s = c.get(base + "attendance", params={"day": day}).json()[0]
    assert s["notification_status"] == "sent"
    assert c.post(base + "attendance", json=body("present", s["id"])).status_code == 200
    parent, _ = login("parent")
    assert parent.post(base + "attendance", json=payload).status_code == 403


def test_class_and_conflict():
    c, _ = login("admin")
    code = uuid4().hex[:7]
    data = dict(
        class_name="Test " + code, class_code=code, grade_level=8, is_active=True
    )
    id = create(c, "classes", **data)
    assert c.post(base + "records/classes", json=data).status_code == 409
    assert (
        c.put(
            base + "records/classes/" + id, json={**data, "is_active": False}
        ).status_code
        == 200
    )
    slot = rows(c, "timetable_slots")[0]
    slot.pop("id")
    assert c.post(base + "records/timetable_slots", json=slot).status_code == 409


def test_approval_and_publication():
    p, _ = login("principal")
    c, _ = login("teacher")
    student, _ = login("student")
    parent, _ = login("parent")
    a = next(
        a
        for a in rows(p, "teacher_assignments")
        if a["section_id"] == rows(student, "students")[0]["current_section_id"]
    )
    sec = next(s for s in rows(p, "sections") if s["id"] == a["section_id"])
    exam = create(
        p,
        "exams",
        exam_name="Term assessment",
        exam_code=uuid4().hex[:7],
        exam_type="midterm",
        start_date="2026-11-01",
        end_date="2026-11-10",
    )
    schedule = create(
        p,
        "exam_schedules",
        exam_id=exam,
        class_id=sec["class_id"],
        section_id=sec["id"],
        subject_id=a["subject_id"],
        exam_date="2026-11-04",
        start_time="08:15",
        end_time="09:00",
        max_marks=100,
        pass_marks=35,
    )
    data = dict(
        exam_schedule_id=schedule,
        student_id=rows(student, "students")[0]["id"],
        marks_obtained=89,
    )
    assert (
        c.post(
            base + "records/exam_results",
            json={**data, "exam_schedule_id": str(uuid4())},
        ).status_code
        == 422
    )
    result = create(c, "exam_results", **data)
    assert (
        c.put(
            base + "records/exam_results/" + result, json={**data, "marks_obtained": 88}
        ).status_code
        == 200
    )
    path = base + "exams/" + exam
    assert c.post(path + "/approve").status_code == 403
    assert p.post(path + "/publish").status_code == 409
    assert p.post(path + "/approve").status_code == 200
    assert c.put(base + "records/exam_results/" + result, json=data).status_code == 409
    assert result not in [r["id"] for r in rows(student, "exam_results")]
    assert p.post(path + "/publish").status_code == 200
    for viewer in (student, parent):
        assert result in [r["id"] for r in rows(viewer, "exam_results")]


def test_enquiry_to_enrollment():
    c, _ = login("office")
    p, _ = login("principal")
    sec = next(s for s in rows(p, "sections") if s["section_name"] == "B")
    number = uuid4().hex[:10]
    uid = create(
        c,
        "admissions",
        application_number=number,
        applicant_first_name="Synthetic",
        date_of_birth="2011-03-01",
        parent_name="Test Guardian",
        parent_phone="0000000000",
        applied_class_id=sec["class_id"],
        admission_fee_amount=100,
    )
    path = base + "admissions/" + uid + "/advance"
    assert c.post(path, json={"action": "approve"}).status_code == 403
    assert c.post(path, json={"action": "submit"}).status_code == 200
    assert c.post(path, json={"action": "verify"}).status_code == 409
    assert (
        c.post(
            base + "files/admissions/" + uid, files={"file": ("test.pdf", b"%PDF-test")}
        ).status_code
        == 200
    )
    for actor, step in [(c, "verify"), (p, "approve"), (c, "paid"), (c, "enroll")]:
        r = actor.post(
            path,
            json={"action": step, "admission_number": number, "section_id": sec["id"]},
        )
        assert r.status_code == 200, r.text
    assert c.post(path, json={"action": "enroll"}).status_code == 409
    assert len([s for s in rows(c, "students") if s["admission_number"] == number]) == 1


def test_settings_and_parent_mapping():
    c, _ = login("admin")
    cfg = c.get(base + "settings").json()
    cfg.pop("modules")
    cfg.update(
        days=[1, 2, 3, 4, 5], opens="08:00", closes="17:00", disabled=["attendance"]
    )
    try:
        response = c.put(base + "settings", json=cfg)
        assert response.status_code == 200, response.text
        assert (
            c.get(
                base + "attendance", params={"day": date.today().isoformat()}
            ).status_code
            == 403
        )
    finally:
        cfg["disabled"] = []
        assert c.put(base + "settings", json=cfg).status_code == 200
    parent = create(c, "parents", full_name="Guardian", phone="0000000001")
    assert parent in [r["id"] for r in rows(c, "parents")]
    student = next(r["id"] for r in rows(c, "students") if r["first_name"] == "Riya")
    create(
        c,
        "student_guardians",
        student_id=student,
        parent_id=parent,
        relationship="aunt",
        is_emergency_contact=True,
    )
    assert (
        c.get(base + "profiles/parents/" + parent).json()["Linked children"][0][
            "first_name"
        ]
        == "Riya"
    )


def test_real_tenant_and_branch_rejections():
    c, ctx = login("admin")
    with owner_engine.connect() as conn:
        other = conn.execute(
            text("""SELECT s.id,s.branch_id,s.current_academic_year_id FROM sms.students s
           JOIN sms.schools h ON h.id=s.tenant_id WHERE h.school_code='meridian-ib' LIMIT 1""")
        ).one()
    assert c.get(base + "profiles/students/" + str(other.id)).status_code == 404
    assert (
        c.get(base + "context", params={"branch": str(other.branch_id)}).status_code
        == 403
    )
    assert (
        c.get(
            base + "records/classes",
            params={"year": str(other.current_academic_year_id)},
        ).status_code
        == 404
    )
    assert (
        c.post(
            base + "records/classes",
            json=dict(
                tenant_id=str(uuid4()), class_code="X", class_name="X", grade_level=1
            ),
        ).status_code
        == 422
    )


def test_teacher_master_and_substitution():
    c, _ = login("admin")
    code = uuid4().hex[:7]
    employee = create(
        c,
        "employees",
        employee_code=code,
        designation="Teacher",
        first_name="Substitute",
        joining_date="2026-05-01",
        employment_status="active",
    )
    teacher = create(
        c, "teachers", employee_id=employee, specialization="Math", experience_years=4
    )
    assert (
        c.post(base + "records/teachers", json={"employee_id": employee}).status_code
        == 409
    )
    slot = rows(c, "timetable_slots")[0]
    sec = next(s for s in rows(c, "sections") if s["section_name"] == "B")
    create(
        c,
        "teacher_assignments",
        teacher_id=teacher,
        section_id=sec["id"],
        subject_id=slot["subject_id"],
        assigned_from="2026-04-01",
    )
    from datetime import timedelta

    day = date(2027, 1, 4)
    used = {r["substitution_date"] for r in rows(c, "timetable_substitutions")}
    while day.isoformat() in used:
        day += timedelta(days=7)
    sid = create(
        c,
        "timetable_substitutions",
        timetable_slot_id=slot["id"],
        substitution_date=day.isoformat(),
        reason="Cover",
    )
    p, _ = login("principal")
    assert c.post(base + "substitutions/" + sid + "/approve").status_code == 403
    assert p.post(base + "substitutions/" + sid + "/approve").status_code == 200


def test_search_scope_and_period_constraints():
    teacher, _ = login("teacher")
    assert teacher.get(base + "search", params={"q": "Riya"}).json() == []
    assert (
        teacher.get(base + "search", params={"q": "Aditya"}).json()[0]["page"]
        == "students"
    )
    c, _ = login("admin")
    periods = rows(c, "academic_periods")
    data = dict(
        period_number=30,
        label="Afternoon",
        start_time="14:10",
        end_time="14:50",
        is_active=True,
    )
    if not any(p["period_number"] == 30 for p in periods):
        create(c, "academic_periods", **data)
    assert (
        c.post(
            base + "records/academic_periods", json={**data, "period_number": 31}
        ).status_code
        == 409
    )
    assert c.get(base + "search", params={"q": "Riya"}).status_code == 200


def test_restricted_student_data():
    student, _ = login("student")
    record = rows(student, "students")[0]["id"]
    r = student.get(base + "profiles/students/" + record)
    assert "Medical information" not in r.json()
    assert "Documents" not in r.json()
    assert (
        student.post(
            base + "files/students/" + record, files={"file": ("a.pdf", b"%PDF-A")}
        ).status_code
        == 403
    )
    assert student.get(base + "records/employees").status_code == 403
    assert student.get(base + "records/admissions").status_code == 403
    assert student.get(base + "records/student_guardians").status_code == 403
    c, _ = login("admin")
    assert (
        c.post(
            base + "files/students/" + record, files={"file": ("a.pdf", b"plain text")}
        ).status_code
        == 422
    )
