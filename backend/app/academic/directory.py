"""Resource projection, validation and writes. SQL identifiers come from the catalog only."""

from datetime import date, time
from decimal import Decimal

from fastapi import HTTPException
from pydantic import ConfigDict, ValidationError, create_model

import app.models  # noqa: F401
from app.db.base import Base

from .catalog import get
from .repository import check

BOARDS = "CBSE ICSE STATE IB CAMBRIDGE OTHER"
ENUMS = dict(
    education_board=BOARDS,
    day_of_week="1 2 3 4 5 6 7",
    kind="holiday event",
    employment_status="active on_leave suspended resigned terminated retired",
    subject_type="core elective co_curricular language lab practical",
    room_type="classroom lab auditorium library sports computer_lab seminar",
    status="planned active closed archived",
    enrollment_status="active promoted transferred graduated withdrawn alumni suspended",
    communication_channel="email sms whatsapp push in_app",
    schedule_status="active cancelled",
    exam_type="unit_test midterm final practical internal board_mock ib_assessment cambridge_checkpoint",
)
REFS = {
    "department_id": "SELECT id,dept_name label FROM sms.departments WHERE branch_id=:b AND deleted_at IS NULL",
    "class_id": "SELECT id,class_name label FROM sms.classes WHERE branch_id=:b AND deleted_at IS NULL",
    "section_id": """SELECT x.id,concat(c.class_name,' / ',x.section_name) label,x.class_id,c.class_name FROM sms.sections x
 JOIN sms.classes c ON c.id=x.class_id WHERE x.branch_id=:b AND x.academic_year_id=:y""",
    "teacher_id": """SELECT t.id,concat_ws(' ',e.first_name,e.last_name,e.employee_code) label FROM sms.teachers t
 JOIN sms.employees e ON e.id=t.employee_id WHERE e.branch_id=:b AND e.deleted_at IS NULL""",
    "subject_id": "SELECT id,subject_name label FROM sms.subjects WHERE deleted_at IS NULL",
    "classroom_id": "SELECT id,room_name label FROM sms.classrooms WHERE branch_id=:b",
    "employee_id": "SELECT id,concat_ws(' ',first_name,last_name,employee_code) label FROM sms.employees WHERE branch_id=:b AND deleted_at IS NULL",
    "term_id": "SELECT id,term_name label FROM sms.academic_terms WHERE academic_year_id=:y",
    "exam_id": "SELECT id,exam_name label FROM sms.exams WHERE branch_id=:b AND academic_year_id=:y",
    "parent_id": """SELECT p.id,concat_ws(' ',p.full_name,p.phone) label FROM sms.parents p WHERE p.deleted_at IS NULL
 AND (EXISTS(SELECT 1 FROM sms.student_guardians g JOIN sms.students s ON s.id=g.student_id WHERE g.parent_id=p.id AND s.branch_id=:b)
 OR (NOT EXISTS(SELECT 1 FROM sms.student_guardians g WHERE g.parent_id=p.id)
 AND EXISTS(SELECT 1 FROM sms.audit_logs l WHERE l.entity_id=p.id AND l.metadata->>'branch'=CAST(:b AS text))))""",
    "timetable_slot_id": """SELECT t.id,concat_ws(' ',c.class_name,x.section_name,s.subject_name,'day',day_of_week,'period',period_number) label
 FROM sms.timetable_slots t JOIN sms.sections x ON x.id=t.section_id JOIN sms.classes c ON c.id=x.class_id JOIN sms.subjects s ON s.id=t.subject_id
 WHERE t.branch_id=:b AND t.academic_year_id=:y AND t.schedule_status='active'""",
}
for target, source in [
    ("class_teacher_id", "teacher_id"),
    ("substitute_teacher_id", "teacher_id"),
    ("current_section_id", "section_id"),
    ("applied_class_id", "class_id"),
]:
    REFS[target] = REFS[source]


def assignment(alias="x"):
    return f"""EXISTS(SELECT 1 FROM sms.teacher_assignments a JOIN sms.teachers t ON t.id=a.teacher_id
    JOIN sms.employees e ON e.id=t.employee_id WHERE e.user_id=:uid AND e.branch_id=:b AND e.employment_status='active'
    AND a.academic_year_id=:y AND a.section_id={alias}.section_id AND a.subject_id={alias}.subject_id
    AND a.is_active AND current_date BETWEEN a.assigned_from AND coalesce(a.assigned_to,'infinity'))"""


def references(db, key, field):
    sql = REFS.get(field)
    if field == "user_id":
        role = {"employees": "teacher", "students": "student", "parents": "parent"}[key]
        return db.rows(
            """SELECT u.id,concat_ws(' ',u.full_name,u.email) label FROM sms.users u
            JOIN sms.user_roles r ON r.user_id=u.id JOIN sms.user_branches b ON b.user_id=u.id
            WHERE r.role_code=:role AND b.branch_id=:b AND u.deleted_at IS NULL ORDER BY label""",
            role=role,
        )
    if field == "student_id":
        sql = (
            "SELECT s.id,concat_ws(' ',s.first_name,s.last_name,s.admission_number) label,s.current_section_id section_id FROM sms.students s WHERE "
            + db.student_scope()
        )
    if field == "exam_schedule_id":
        sql = """SELECT x.id,concat_ws(' ',e.exam_name,c.class_name,z.section_name,u.subject_name) label,x.section_id
           FROM sms.exam_schedules x JOIN sms.exams e ON e.id=x.exam_id JOIN sms.classes c ON c.id=x.class_id
           JOIN sms.subjects u ON u.id=x.subject_id JOIN sms.sections z ON z.id=x.section_id
           WHERE e.branch_id=:b AND e.academic_year_id=:y"""
        if db.role("teacher"):
            sql += " AND " + assignment()
        elif db.role("student", "parent"):
            sql += (
                " AND e.status='published' AND EXISTS(SELECT 1 FROM sms.students s WHERE s.current_section_id=x.section_id AND "
                + db.student_scope()
                + ")"
            )
    if (
        sql
        and field in ("section_id", "current_section_id")
        and key in ("timetable_slots", "students")
        and not db.role("admin", "principal", "office")
    ):
        sql += (
            " AND x.id IN (SELECT s.current_section_id FROM sms.students s WHERE "
            + db.student_scope()
            + ")"
        )
    if (
        sql
        and key == "timetable_slots"
        and db.role("student", "parent", "teacher")
        and field in ("teacher_id", "subject_id", "classroom_id")
    ):
        sql = (
            f"SELECT * FROM ({sql}) z WHERE z.id IN (SELECT x.{field} FROM sms.timetable_slots x WHERE "
            + scope(db, key)
            + ")"
        )
    if sql:
        return db.rows(sql + " ORDER BY label")
    return None


def scope(db, key):
    table = Base.metadata.tables["sms." + key]
    parts = ["x.tenant_id=:tid"]
    for field, param in [("branch_id", "b"), ("academic_year_id", "y")]:
        if field in table.c:
            parts.append(f"x.{field}=:{param}")
    if "deleted_at" in table.c:
        parts.append("x.deleted_at IS NULL")
    if key == "branches":
        parts.append(
            "x.id IN (SELECT branch_id FROM sms.user_branches WHERE user_id=:uid)"
        )
    if key == "teachers":
        parts.append(
            "x.employee_id IN (SELECT id FROM sms.employees WHERE branch_id=:b AND deleted_at IS NULL)"
        )
    if key == "parents":
        parts.append(
            "x.id IN (SELECT id FROM (" + REFS["parent_id"] + ") parent_scope)"
        )
    if key == "students":
        parts.append(
            "x.id IN (SELECT s.id FROM sms.students s WHERE " + db.student_scope() + ")"
        )
    if key == "class_curriculum":
        parts.append("x.class_id IN (SELECT id FROM sms.classes WHERE branch_id=:b)")
    if key in ("student_guardians", "exam_results"):
        parts.append(
            "x.student_id IN (SELECT s.id FROM sms.students s WHERE "
            + db.student_scope()
            + ")"
        )
    if key == "teacher_assignments":
        parts.append("x.section_id IN (SELECT id FROM sms.sections WHERE branch_id=:b)")
    if key == "timetable_substitutions":
        parts.append(
            "x.timetable_slot_id IN (SELECT id FROM sms.timetable_slots WHERE academic_year_id=:y AND branch_id=:b)"
        )
    if key == "timetable_slots" and not db.role("admin", "principal", "office"):
        parts.append("x.schedule_status='active'")
        if db.role("teacher"):
            parts.append(
                "x.teacher_id IN (SELECT t.id FROM sms.teachers t JOIN sms.employees e ON e.id=t.employee_id WHERE e.user_id=:uid)"
            )
        else:
            parts.append(
                "x.section_id IN (SELECT s.current_section_id FROM sms.students s WHERE "
                + db.student_scope()
                + ")"
            )
    if key == "exam_schedules":
        parts.append(
            "x.exam_id IN (SELECT id FROM sms.exams WHERE academic_year_id=:y AND branch_id=:b)"
        )
    if key == "exam_results":
        exam = "SELECT z.id FROM sms.exam_schedules z JOIN sms.exams e ON e.id=z.exam_id WHERE e.branch_id=:b AND e.academic_year_id=:y"
        if db.role("teacher"):
            exam += " AND " + assignment("z")
        elif db.role("student", "parent"):
            exam += " AND e.status='published' AND x.approval_status='published'"
        parts.append("x.exam_schedule_id IN (" + exam + ")")
    return " AND ".join(parts)


def describe(db, r):
    table = Base.metadata.tables["sms." + r.key]
    result = []
    for token in r.fields.split():
        k = token.rstrip("*")
        typ = table.c[k].type.python_type
        options = references(db, r.key, k)
        if k in ENUMS:
            options = [dict(id=v, label=v) for v in ENUMS[k].split()]
        result.append(
            dict(
                key=k,
                required=token.endswith("*"),
                options=options,
                type={
                    date: "date",
                    time: "time",
                    int: "number",
                    float: "number",
                    Decimal: "number",
                    bool: "checkbox",
                }.get(typ, "email" if k.endswith("email") else "text"),
            )
        )
    return result


def listing(db, key):
    r = get(db, key)
    check(r.fields, "Use the dedicated page", 404)
    fields = describe(db, r) if r.allowed(db, True) else []
    names = r.editable + r.extra.split()
    if key == "students" and not db.role("admin", "office"):
        names = "first_name last_name admission_number current_section_id roll_number admission_date enrollment_status photo_url".split()
    if not fields:
        fields = [
            dict(key=k, options=references(db, key, k) if k != "user_id" else None)
            for k in names
            if k in r.editable
        ]
    if key == "timetable_substitutions":
        fields.append(
            dict(
                key="substitute_teacher_id",
                options=references(db, key, "substitute_teacher_id"),
                readonly=True,
            )
        )
    select = ",".join("x." + k for k in names)
    extra = ""
    if key == "exam_results":
        extra = " JOIN sms.exam_schedules z ON z.id=x.exam_schedule_id JOIN sms.exams e ON z.exam_id=e.id JOIN sms.subjects subj ON subj.id=z.subject_id"
        select += ", e.exam_name,z.max_marks,subj.subject_name"
    if key == "teachers":
        extra = " JOIN sms.employees e ON x.employee_id=e.id"
        select += ",e.employee_code,e.qualifications,e.employment_status,(SELECT string_agg(DISTINCT u.subject_name,', ') FROM sms.teacher_assignments a JOIN sms.subjects u ON u.id=a.subject_id WHERE a.teacher_id=x.id AND a.academic_year_id=:y AND a.is_active) subjects"
    if key == "students":
        select += ", (SELECT concat(c.class_name,' / ',z.section_name) FROM sms.sections z JOIN sms.classes c ON c.id=z.class_id WHERE z.id=x.current_section_id) class_section"
        if db.role("admin", "office", "principal") and db.allows("parents.read"):
            select += ", (SELECT string_agg(concat_ws(' ',p.full_name,p.phone),', ') FROM sms.student_guardians g JOIN sms.parents p ON p.id=g.parent_id WHERE g.student_id=x.id AND p.is_active) parent_contact"
    identifier = (
        "concat(x.student_id,':',x.parent_id)" if key == "student_guardians" else "x.id"
    )
    rows = db.rows(
        f"SELECT {identifier} id,{select} FROM sms.{key} x {extra} WHERE {scope(db, key)} ORDER BY 1"
    )
    return dict(rows=rows, fields=fields)


def validate(db, r, payload):
    table = Base.metadata.tables["sms." + r.key]
    schema = {}
    for f in describe(db, r):
        k = f["key"]
        typ = table.c[k].type.python_type
        schema[k] = (typ, ... if f["required"] else None)
        if k in payload and f["options"] is not None:
            check(
                str(payload[k]) in {str(o["id"]) for o in f["options"]},
                "Invalid or unavailable " + k,
                422,
            )
    try:
        model = create_model(
            "Record",
            __config__=ConfigDict(extra="forbid", str_strip_whitespace=True),
            **schema,
        )
        data = model.model_validate(payload).model_dump(exclude_unset=True)
    except ValidationError as exc:
        raise HTTPException(
            422, "Invalid or missing field: " + str(exc.errors()[0]["loc"][0])
        )
    for k, v in data.items():
        if isinstance(v, str):
            check(
                v and len(v) <= 2000 and (not k.endswith("email") or "@" in v),
                "Invalid " + k,
                422,
            )
        if k == "photo_url":
            check(v.startswith("https://"), "Use an HTTPS photo URL", 422)
        if k == "date_of_birth":
            check(v < date.today(), "Invalid birth date", 422)
    for a, b in [
        ("start_date", "end_date"),
        ("start_time", "end_time"),
        ("assigned_from", "assigned_to"),
        ("pass_marks", "max_marks"),
        ("min_pct", "max_pct"),
    ]:
        if a in data and b in data:
            check(
                data[a] <= data[b] and (a != "start_time" or data[a] != data[b]),
                "Invalid range",
                422,
            )
    return data
