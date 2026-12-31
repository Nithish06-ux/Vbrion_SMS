from uuid import UUID

from fastapi import APIRouter, Depends, Response, UploadFile
from pydantic import BaseModel, Field

from .catalog import get
from .directory import references, scope
from .repository import School, check, school
from .service import available, enroll

router = APIRouter()


class Step(BaseModel):
    action: str
    section_id: UUID | None = None
    admission_number: str | None = Field(None, min_length=1, max_length=40)


@router.post("/admissions/{record}/advance")
def advance(record: UUID, body: Step, db: School = Depends(school)):
    get(db, "admissions")
    check(db.allows("admissions.manage"))
    a = db.one(
        "SELECT * FROM sms.admissions x WHERE id=:id AND "
        + scope(db, "admissions")
        + " FOR UPDATE",
        id=record,
    )
    stage = a["application_status"]
    action = body.action
    if action == "approve":
        check(db.role("principal"))
        check(
            stage == "under_review" and a["verification_status"] == "verified",
            "Verify documents first",
            409,
        )
        db.query(
            "UPDATE sms.admissions SET application_status='approved',approved_by_user_id=:uid,approved_at=now() WHERE id=:id",
            id=record,
        )
    elif action == "reject":
        check(db.role("principal") and stage == "under_review")
        db.query(
            "UPDATE sms.admissions SET application_status='rejected' WHERE id=:id",
            id=record,
        )
    else:
        check(db.role("admin", "office"))
        if action == "submit" and stage == "draft":
            db.query(
                "UPDATE sms.admissions SET application_status='submitted' WHERE id=:id",
                id=record,
            )
        elif action == "verify" and stage == "submitted":
            check(
                db.scalar(
                    "SELECT 1 FROM sms.academic_files WHERE admission_id=:id", id=record
                ),
                "Upload supporting documents first",
                409,
            )
            db.query(
                "UPDATE sms.admissions SET application_status='under_review',verification_status='verified' WHERE id=:id",
                id=record,
            )
        elif action == "paid" and stage == "approved" and not a["admission_fee_paid"]:
            check(db.allows("fees.manage", "fees"))
            db.query(
                "UPDATE sms.admissions SET admission_fee_paid=true WHERE id=:id",
                id=record,
            )
        elif action == "enroll" and stage == "approved" and a["admission_fee_paid"]:
            check(db.allows("students.manage") and db.allows("parents.manage"))
            check(
                body.admission_number and body.section_id,
                "Select a section and admission number",
                422,
            )
            check(
                db.scalar(
                    """SELECT 1 FROM sms.sections WHERE id=:id AND branch_id=:b AND academic_year_id=:y
                 AND class_id=:cls AND is_active""",
                    id=body.section_id,
                    cls=a["applied_class_id"],
                ),
                "Section does not match application",
                422,
            )
            sid = db.scalar(
                """INSERT INTO sms.students(tenant_id,branch_id,current_academic_year_id,current_section_id,admission_number,
              first_name,last_name,date_of_birth,gender,previous_school_name,admission_date)
              SELECT :tid,:b,:y,:section,:num,applicant_first_name,applicant_last_name,date_of_birth,gender,previous_school_name,current_date
              FROM sms.admissions WHERE id=:id RETURNING id""",
                section=body.section_id,
                num=body.admission_number,
                id=record,
            )
            enroll(db, sid, body.section_id, None)
            parent = db.scalar(
                """INSERT INTO sms.parents(tenant_id,full_name,phone,email)
              VALUES(:tid,:name,:phone,:email) RETURNING id""",
                name=a["parent_name"],
                phone=a["parent_phone"],
                email=a["parent_email"],
            )
            db.query(
                """INSERT INTO sms.student_guardians(tenant_id,student_id,parent_id,relationship,is_primary_contact)
               VALUES(:tid,:sid,:parent,'guardian',true)""",
                sid=sid,
                parent=parent,
            )
            db.query(
                "UPDATE sms.admissions SET application_status='enrolled',converted_student_id=:sid WHERE id=:id",
                sid=sid,
                id=record,
            )
            from app.operations.finance import enroll_fees
            enroll_fees(db,sid,a["applied_class_id"])
            db.log("academic.enrolled", "students", sid)
        else:
            check(False, "Application stage has changed", 409)
    db.log("admissions." + action, "admissions", record)
    return {"saved": True}


def access_files(db, key, record, write=False):
    check(key in ("students", "admissions") and db.role("admin", "office", "principal"))
    get(db, key, write)
    obj = db.one(
        f"SELECT * FROM sms.{key} x WHERE id=:id AND " + scope(db, key), id=record
    )
    if key == "admissions" and write:
        check(
            obj["application_status"] in ("draft", "submitted"),
            "Application locked",
            409,
        )
    return "student_id" if key == "students" else "admission_id"


@router.post("/files/{key}/{record}")
def upload(key: str, record: UUID, file: UploadFile, db: School = Depends(school)):
    field = access_files(db, key, record, True)
    content = file.file.read(5242881)
    check(
        len(content) <= 5242880
        and content.startswith((b"%PDF-", b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")),
        "Use a PDF, JPEG or PNG up to 5 MB",
        422,
    )
    db.query(
        f"INSERT INTO sms.academic_files(tenant_id,{field},filename,content) VALUES(:tid,:record,:filename,:content)",
        record=record,
        filename=(file.filename or "document")[:160],
        content=content,
    )
    db.log("document.upload", key, record)
    return {"saved": True}


@router.get("/files/{key}/{record}/{file_id}")
def download(key: str, record: UUID, file_id: UUID, db: School = Depends(school)):
    field = access_files(db, key, record)
    doc = db.one(
        f"SELECT content FROM sms.academic_files WHERE {field}=:id AND id=:file",
        id=record,
        file=file_id,
    )
    db.log("document.read", key, record)
    return Response(
        bytes(doc["content"]),
        media_type="application/octet-stream",
        headers={"Content-Disposition": "attachment"},
    )


@router.get("/profiles/{key}/{record}")
def profile(key: str, record: UUID, db: School = Depends(school)):
    check(key in ("teachers", "students", "parents", "admissions"))
    get(db, key)
    obj = db.one(
        f"SELECT * FROM sms.{key} x WHERE x.id=:id AND " + scope(db, key), id=record
    )
    tabs = {}
    if key in ("students", "admissions") and db.role("admin", "office", "principal"):
        field = access_files(db, key, record)
        tabs["Documents"] = db.rows(
            f"SELECT id,filename FROM sms.academic_files WHERE {field}=:id", id=record
        )
    if key == "admissions" and db.role("admin", "office"):
        tabs["Available sections"] = [
            o
            for o in references(db, key, "section_id")
            if o["class_id"] == obj["applied_class_id"]
        ]
    if key == "teachers":
        tabs["Assignments"] = db.rows(
            """SELECT c.class_name,x.section_name,u.subject_name,a.is_class_advisor FROM sms.teacher_assignments a
            JOIN sms.sections x ON x.id=a.section_id JOIN sms.classes c ON c.id=x.class_id JOIN sms.subjects u ON u.id=a.subject_id
            WHERE x.branch_id=:b AND a.teacher_id=:id AND a.academic_year_id=:y AND a.is_active""",
            id=record,
        )
        if db.allows("timetable.read", "timetable"):
            tabs["Teaching schedule"] = db.rows(
                """SELECT t.day_of_week,t.start_time,t.end_time,x.section_name,u.subject_name FROM sms.timetable_slots t
            JOIN sms.sections x ON x.id=t.section_id JOIN sms.subjects u ON u.id=t.subject_id WHERE t.branch_id=:b AND t.teacher_id=:id
            AND t.academic_year_id=:y AND t.schedule_status='active' ORDER BY day_of_week,start_time""",
                id=record,
            )
    if key == "parents" and db.allows("students.read"):
        tabs["Linked children"] = db.rows(
            """SELECT s.first_name,s.last_name,s.admission_number,g.relationship FROM sms.student_guardians g
            JOIN sms.students s ON s.id=g.student_id WHERE g.parent_id=:id AND """
            + db.student_scope(),
            id=record,
        )
    if key == "students":
        if db.role("admin", "office", "principal", "student"):
            tabs["Personal information"] = [
                {
                    k: obj[k]
                    for k in (
                        "date_of_birth",
                        "gender",
                        "emergency_contact_name",
                        "emergency_contact_phone",
                    )
                }
            ]
        if db.role("admin", "office"):
            tabs["Medical information"] = [
                {k: obj[k] for k in ("medical_summary", "allergies", "blood_group")}
            ]
        tabs["Academic information"] = db.rows(
            """SELECT c.class_name,x.section_name,e.roll_number,e.outcome FROM sms.student_enrollments e
            JOIN sms.classes c ON c.id=e.class_id JOIN sms.sections x ON x.id=e.section_id WHERE e.student_id=:id AND c.branch_id=:b AND e.academic_year_id=:y""",
            id=record,
        )
        if db.allows("parents.read") and db.role("admin", "principal", "office"):
            tabs["Parents and guardians"] = db.rows(
                """SELECT p.full_name,p.phone,g.relationship,g.is_emergency_contact FROM sms.student_guardians g
              JOIN sms.parents p ON p.id=g.parent_id WHERE g.student_id=:id AND p.is_active""",
                id=record,
            )
        if db.allows("attendance.read", "attendance") and not db.role("teacher"):
            tabs["Attendance"] = db.rows(
                "SELECT attendance_date,period_number,status FROM sms.student_attendance WHERE student_id=:id AND academic_year_id=:y ORDER BY attendance_date DESC",
                id=record,
            )
        if db.allows("exams.read", "exams") and not db.role("teacher"):
            tabs["Examinations"] = db.rows(
                """SELECT e.exam_name,u.subject_name,r.marks_obtained,x.max_marks,r.grade_label FROM sms.exam_results r
                JOIN sms.exam_schedules x ON x.id=r.exam_schedule_id JOIN sms.exams e ON e.id=x.exam_id JOIN sms.subjects u ON u.id=x.subject_id
                WHERE r.student_id=:id AND e.branch_id=:b AND e.academic_year_id=:y AND e.status='published' AND r.approval_status='published'""",
                id=record,
            )
        if db.allows("fees.read", "fees") and db.role(
            "admin", "principal", "office", "parent"
        ):
            tabs["Fees"] = db.rows(
                "SELECT invoice_number,total_amount,balance_amount,status FROM sms.fee_invoices WHERE student_id=:id AND academic_year_id=:y AND branch_id=:b",
                id=record,
            )
        if db.allows("audit.read"):
            tabs["Activity history"] = db.rows(
                "SELECT action,occurred_at FROM sms.audit_logs WHERE entity_id=:id ORDER BY occurred_at DESC LIMIT 50",
                id=record,
            )
    return tabs


@router.post("/substitutions/{record}/approve")
def substitute(record: UUID, db: School = Depends(school)):
    get(db, "timetable_substitutions")
    check(db.role("principal") and db.allows("timetable.manage"))
    db.query("SELECT pg_advisory_xact_lock(hashtext(CAST(:tid AS text)))")
    slot = db.one(
        """SELECT t.*,v.substitution_date,v.substitute_teacher_id FROM sms.timetable_slots t
      JOIN sms.timetable_substitutions v ON v.timetable_slot_id=t.id WHERE v.id=:id AND v.status='pending'
      AND t.branch_id=:b AND t.academic_year_id=:y FOR UPDATE""",
        id=record,
    )
    check(
        available(db, slot, slot["substitution_date"], slot["substitute_teacher_id"]),
        "Teacher no longer available",
        409,
    )
    db.query(
        "UPDATE sms.timetable_substitutions SET status='approved',approved_by_user_id=:uid WHERE id=:id",
        id=record,
    )
    db.log("substitution.approved", "timetable_substitutions", record)
    return {"saved": True}


@router.post("/exams/{record}/{action}")
def publish(record: UUID, action: str, db: School = Depends(school)):
    get(db, "exams", True)
    exam = db.one(
        "SELECT status FROM sms.exams WHERE id=:id AND branch_id=:b AND academic_year_id=:y FOR UPDATE",
        id=record,
    )
    if action == "approve":
        check(
            not db.scalar(
                """SELECT 1 FROM sms.exam_results r JOIN sms.exam_schedules x ON x.id=r.exam_schedule_id
            WHERE x.exam_id=:id AND r.entered_by_user_id=:uid""",
                id=record,
            ),
            "Cannot approve your own marks",
        )
        check(
            exam["status"] not in ("approved", "published"), "Exam already locked", 409
        )
        check(
            not db.scalar(
                """SELECT 1 FROM sms.exam_schedules x JOIN sms.students s ON s.current_section_id=x.section_id
            LEFT JOIN sms.exam_results r ON r.exam_schedule_id=x.id AND r.student_id=s.id
            WHERE x.exam_id=:id AND s.enrollment_status='active' AND s.deleted_at IS NULL AND (r.id IS NULL OR r.approval_status<>'submitted')""",
                id=record,
            ),
            "Complete all marks before approval",
            409,
        )
        check(
            db.query(
                """UPDATE sms.exam_results SET approval_status='approved',approved_at=now(),approved_by_user_id=:uid
          WHERE exam_schedule_id IN (SELECT id FROM sms.exam_schedules WHERE exam_id=:id) AND approval_status='submitted'""",
                id=record,
            ).rowcount,
            "No submitted marks",
            409,
        )
        db.query(
            """INSERT INTO sms.report_cards(tenant_id,exam_id,student_id,section_id,total_marks,max_total_marks,percentage,status)
            SELECT :tid,:id,r.student_id,x.section_id,sum(r.marks_obtained),sum(x.max_marks),
            round(sum(r.marks_obtained)*100/sum(x.max_marks),2),'approved' FROM sms.exam_results r
            JOIN sms.exam_schedules x ON x.id=r.exam_schedule_id WHERE x.exam_id=:id AND r.approval_status='approved'
            GROUP BY r.student_id,x.section_id""",
            id=record,
        )
        db.query(
            "UPDATE sms.exams SET status='approved',approved_at=now(),approved_by_user_id=:uid WHERE id=:id",
            id=record,
        )
    else:
        check(
            action == "publish" and exam["status"] == "approved",
            "Principal approval required",
            409,
        )
        db.query(
            "UPDATE sms.exams SET status='published',published_at=now() WHERE id=:id",
            id=record,
        )
        db.query(
            "UPDATE sms.report_cards SET status='published',published_at=now(),published_by_user_id=:uid WHERE exam_id=:id AND status='approved'",
            id=record,
        )
        db.query(
            """UPDATE sms.exam_results SET approval_status='published' WHERE approval_status='approved'
          AND exam_schedule_id IN (SELECT id FROM sms.exam_schedules WHERE exam_id=:id)""",
            id=record,
        )
    db.log("exam." + action, "exams", record)
    return {"saved": True}
