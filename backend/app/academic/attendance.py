from datetime import date, datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from .catalog import get
from .directory import assignment
from .repository import School, check, school

router = APIRouter()


class Register(BaseModel):
    actor_id: UUID
    request_id: UUID
    date_marked: date
    section_id: UUID
    period: int | None = Field(None, ge=1, le=40)
    marks: dict[UUID, Literal["present", "absent", "late", "excused"]] = Field(
        min_length=1, max_length=500
    )
    versions: dict[UUID, datetime] = Field(default_factory=dict)


def roster(db, day, section, period):
    sql = """SELECT s.id,concat_ws(' ',s.first_name,s.last_name) name,s.roll_number,s.current_section_id section_id,
        concat(c.class_name,' ? ',z.section_name) section,a.status,a.notification_status,a.updated_at
        FROM sms.students s JOIN sms.sections z ON z.id=s.current_section_id JOIN sms.classes c ON c.id=z.class_id
        LEFT JOIN sms.student_attendance a ON a.student_id=s.id AND a.attendance_date=:day
        AND a.period_number IS NOT DISTINCT FROM CAST(:period AS smallint)
        WHERE s.enrollment_status='active' AND z.branch_id=:b AND z.academic_year_id=:y AND """
    sql += db.student_scope()
    if section:
        sql += " AND z.id=:section"
    if period and db.role("teacher"):
        sql += (
            " AND EXISTS(SELECT 1 FROM sms.timetable_slots x WHERE x.section_id=z.id AND x.period_number=:period AND x.day_of_week=:dow AND x.schedule_status='active' AND "
            + assignment()
            + ")"
        )
    return db.rows(
        sql + " ORDER BY section,s.roll_number,name",
        day=day,
        section=section,
        period=period,
        dow=day.isoweekday(),
    )


@router.get("/attendance")
def attendance(
    day: date,
    period: int | None = Query(None, ge=1, le=40),
    db: School = Depends(school),
):
    get(db, "attendance")
    return roster(db, day, None, period)


@router.get("/attendance/history")
def history(student: UUID, db: School = Depends(school)):
    get(db, "attendance")
    check(
        db.scalar(
            "SELECT 1 FROM sms.students s WHERE s.id=:id AND " + db.student_scope(),
            id=student,
        )
    )
    return db.rows(
        """SELECT a.attendance_date,a.period_number,a.status,a.notification_status
        FROM sms.student_attendance a JOIN sms.students s ON s.id=a.student_id AND s.current_section_id=a.section_id
        WHERE a.student_id=:id AND a.academic_year_id=:y ORDER BY a.attendance_date DESC,a.period_number""",
        id=student,
    )


@router.post("/attendance")
def mark(body: Register, db: School = Depends(school)):
    get(db, "attendance", True)
    check(
        body.actor_id == db.user.user_id,
        "Sign in as the original author to sync this submission",
    )
    if not db.scalar(
        """INSERT INTO sms.attendance_receipts(tenant_id,user_id,id)
            VALUES(:tid,:uid,:id) ON CONFLICT DO NOTHING RETURNING id""",
        id=body.request_id,
    ):
        return {"duplicate": True}
    day = body.date_marked
    check(
        day <= date.today()
        and db.scalar(
            "SELECT 1 FROM sms.academic_years WHERE id=:y AND :day BETWEEN start_date AND end_date AND status='active'",
            day=day,
        ),
        "Date outside the active academic year",
        422,
    )
    db.query(
        "SELECT pg_advisory_xact_lock(hashtext(:key))",
        key=f"{body.section_id}:{day}:{body.period}",
    )
    rows = {r["id"]: r for r in roster(db, day, body.section_id, body.period)}
    check(body.marks.keys() <= rows.keys(), "Students outside authorized register")
    for sid, status in body.marks.items():
        previous = rows[sid]
        if previous["status"] == status:
            continue
        check(
            body.versions.get(sid) == previous["updated_at"],
            "Attendance changed on another device. Review the register before submitting again.",
            409,
        )
        params = dict(
            student=sid,
            day=day,
            section=body.section_id,
            period=body.period,
            status=status,
            notification="pending" if status == "absent" else "not_required",
        )
        if previous["status"]:
            row = db.one(
                """UPDATE sms.student_attendance SET status=:status,notification_status=:notification,
                corrected_by_user_id=:uid,corrected_at=now(),correction_reason='Register correction',updated_at=now()
                WHERE student_id=:student AND section_id=:section AND attendance_date=:day
                AND period_number IS NOT DISTINCT FROM CAST(:period AS smallint) RETURNING id""",
                **params,
            )
            db.query(
                """INSERT INTO sms.attendance_corrections(tenant_id,subject_type,student_attendance_id,old_status,new_status,reason,corrected_by_user_id)
                VALUES(:tid,'student',:id,:old,:status,'Register correction',:uid)""",
                id=row["id"],
                old=previous["status"],
                status=status,
            )
        else:
            db.query(
                """INSERT INTO sms.student_attendance(tenant_id,academic_year_id,student_id,section_id,attendance_date,period_number,status,recorded_by_user_id,notification_status)
                VALUES(:tid,:y,:student,:section,:day,:period,:status,:uid,:notification)""",
                **params,
            )
    db.log(
        "attendance.submit",
        "sections",
        body.section_id,
        count=len(body.marks),
        day=str(day),
        period=body.period,
    )
    return {"duplicate": False, "count": len(body.marks)}
