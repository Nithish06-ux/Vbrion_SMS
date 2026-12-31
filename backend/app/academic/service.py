from uuid import UUID

from fastapi import HTTPException

from app.db.base import Base

from .catalog import get
from .directory import assignment, scope, validate
from .repository import check


def available(db, slot, day, teacher=None):
    return db.scalar(
        """SELECT t.id FROM sms.teachers t JOIN sms.employees e ON e.id=t.employee_id
        WHERE e.branch_id=:b AND e.employment_status='active' AND e.deleted_at IS NULL
        AND (CAST(:teacher AS uuid) IS NULL OR t.id=:teacher) AND t.id<>:original
        AND EXISTS(SELECT 1 FROM sms.teacher_assignments a WHERE a.teacher_id=t.id AND a.subject_id=:subject
                   AND a.academic_year_id=:y AND a.is_active AND :day BETWEEN assigned_from AND coalesce(assigned_to,'infinity'))
        AND NOT EXISTS(SELECT 1 FROM sms.leave_requests l WHERE l.employee_id=e.id AND l.status='approved'
                       AND :day BETWEEN l.start_date AND l.end_date)
        AND NOT EXISTS(SELECT 1 FROM sms.timetable_slots u WHERE u.teacher_id=t.id AND u.academic_year_id=:y
          AND u.schedule_status='active' AND u.day_of_week=:dow AND u.start_time<:finish AND u.end_time>:start)
        AND NOT EXISTS(SELECT 1 FROM sms.timetable_substitutions v JOIN sms.timetable_slots u ON u.id=v.timetable_slot_id
          WHERE v.substitution_date=:day AND v.substitute_teacher_id=t.id AND v.status<>'cancelled'
          AND u.start_time<:finish AND u.end_time>:start AND v.timetable_slot_id<>:slot)
        ORDER BY (SELECT count(*) FROM sms.timetable_substitutions v WHERE v.substitute_teacher_id=t.id),t.id LIMIT 1""",
        day=day,
        teacher=teacher,
        original=slot["teacher_id"],
        subject=slot["subject_id"],
        slot=slot["id"],
        start=slot["start_time"],
        finish=slot["end_time"],
        dow=day.isoweekday(),
    )


def schedule_guard(db, key, d, old):
    db.query("SELECT pg_advisory_xact_lock(hashtext(CAST(:tid AS text)))")
    if key == "timetable_substitutions":
        slot = db.one(
            "SELECT * FROM sms.timetable_slots WHERE id=:id AND branch_id=:b AND academic_year_id=:y AND schedule_status='active'",
            id=d["timetable_slot_id"],
        )
        day = d["substitution_date"]
        check(
            day.isoweekday() == slot["day_of_week"],
            "Date does not match this timetable day",
            422,
        )
        candidate = available(db, slot, day)
        check(candidate, "No eligible teacher is available", 409)
        auto = (
            db.scalar(
                "SELECT settings#>>'{academic,auto_substitute}' FROM sms.school_settings"
            )
            == "true"
        )
        d.update(
            original_teacher_id=slot["teacher_id"],
            substitute_teacher_id=candidate,
            status="approved" if auto else "pending",
        )
        return
    period = (
        db.query(
            "SELECT * FROM sms.academic_periods WHERE branch_id=:b AND academic_year_id=:y AND period_number=:period_number",
            **d,
        )
        .mappings()
        .first()
    )
    if period:
        check(
            period["is_active"]
            and period["start_time"] == d["start_time"]
            and period["end_time"] == d["end_time"],
            "Use the configured period times",
            422,
        )
    check(
        db.scalar(
            """SELECT 1 FROM sms.teacher_assignments a JOIN sms.teachers t ON t.id=a.teacher_id
        JOIN sms.employees e ON e.id=t.employee_id WHERE a.teacher_id=:teacher_id AND a.section_id=:section_id
        AND a.subject_id=:subject_id AND a.academic_year_id=:y AND a.is_active AND e.employment_status='active'
        AND e.branch_id=:b""",
            **d,
        ),
        "Choose a teacher assigned to this section and subject",
        422,
    )
    check(
        not db.scalar(
            """SELECT 1 FROM sms.leave_requests l JOIN sms.teachers t ON t.employee_id=l.employee_id
        JOIN sms.academic_years y ON y.id=:y WHERE t.id=:teacher_id AND l.status='approved'
        AND EXISTS(SELECT 1 FROM generate_series(greatest(l.start_date,y.start_date,current_date),least(l.end_date,y.end_date),'1 day') dt
        WHERE extract(isodow from dt)=:day_of_week)""",
            **d,
        ),
        "Teacher has approved leave on this weekday",
        409,
    )
    if old:
        check(
            not db.scalar(
                "SELECT 1 FROM sms.timetable_substitutions WHERE timetable_slot_id=:id AND status<>'cancelled'",
                id=old["id"],
            ),
            "Slot already has substitutions",
            409,
        )


def exam_guard(db, key, d, old):
    if key == "exams":
        check(
            not old or old["status"] not in ("approved", "published"),
            "Exam locked",
            409,
        )
    if key == "exam_schedules":
        check(
            not old
            or not db.scalar(
                "SELECT 1 FROM sms.exam_results WHERE exam_schedule_id=:id",
                id=old["id"],
            ),
            "Schedule already has marks",
            409,
        )
        check(
            db.scalar(
                """SELECT 1 FROM sms.exams e JOIN sms.sections s ON s.id=:section_id WHERE e.id=:exam_id
            AND e.status NOT IN ('approved','published') AND :exam_date BETWEEN e.start_date AND e.end_date
            AND s.class_id=:class_id AND s.academic_year_id=:y FOR UPDATE OF e""",
                **d,
            ),
            "Invalid exam date, section or locked exam",
            422,
        )
    if key == "exam_results":
        check(
            not old or old["approval_status"] in ("submitted", "draft"),
            "Marks already approved",
            409,
        )
        if old:
            check(
                all(old[k] == d[k] for k in ("student_id", "exam_schedule_id")),
                "Cannot move marks",
                422,
            )
        row = db.one(
            """SELECT x.max_marks,x.pass_marks,e.status FROM sms.exam_schedules x JOIN sms.exams e ON e.id=x.exam_id
            JOIN sms.students s ON s.current_section_id=x.section_id WHERE x.id=:exam_schedule_id AND s.id=:student_id
            AND e.academic_year_id=:y AND e.branch_id=:b AND """
            + assignment()
            + " FOR UPDATE OF e",
            **d,
        )
        check(row["status"] not in ("approved", "published"), "Exam locked", 409)
        if old:
            db.query(
                """INSERT INTO sms.exam_result_revisions(tenant_id,exam_result_id,revision_number,old_marks,new_marks,old_grade,reason,revised_by_user_id)
                VALUES(:tid,:rid,:rev,:old,:new,:grade,'Teacher revision',:uid)""",
                rid=old["id"],
                rev=old["revision_number"] + 1,
                old=old["marks_obtained"],
                new=d["marks_obtained"],
                grade=old["grade_label"],
            )
            d["revision_number"] = old["revision_number"] + 1
        marks = d["marks_obtained"]
        check(0 <= marks <= row["max_marks"], "Marks outside exam range", 422)
        grade = db.scalar(
            """SELECT grade_label FROM sms.grading_scales WHERE :pct BETWEEN min_pct AND max_pct
            ORDER BY min_pct DESC LIMIT 1""",
            pct=100 * marks / row["max_marks"],
        )
        d.update(
            grade_label=grade,
            result_status="pass" if marks >= row["pass_marks"] else "fail",
            approval_status="submitted",
            entered_by_user_id=db.user.user_id,
        )


def enroll(db, student, section, roll):
    db.query(
        """INSERT INTO sms.student_enrollments(tenant_id,student_id,academic_year_id,class_id,section_id,roll_number)
        SELECT :tid,:student,:y,class_id,id,:roll FROM sms.sections WHERE id=:section AND branch_id=:b AND academic_year_id=:y
        ON CONFLICT(tenant_id,student_id,academic_year_id) DO UPDATE SET
        class_id=excluded.class_id,section_id=excluded.section_id,roll_number=excluded.roll_number""",
        student=student,
        section=section,
        roll=roll,
    )


def save(db, key, payload, record=None):
    r = get(db, key, True)
    check(r.fields, "Use dedicated workflow", 404)
    table = Base.metadata.tables["sms." + key]
    d = validate(db, r, payload)
    old = None
    if record:
        if key == "student_guardians":
            check(
                record == str(d["student_id"]) + ":" + str(d["parent_id"]),
                "Mapping identity cannot change",
                422,
            )
            where = (table.c.student_id == d["student_id"]) & (
                table.c.parent_id == d["parent_id"]
            )
            old = db.one(
                "SELECT * FROM sms.student_guardians x WHERE student_id=:student_id AND parent_id=:parent_id AND "
                + scope(db, key)
                + " FOR UPDATE",
                **d,
            )
        else:
            try:
                record = UUID(str(record))
            except ValueError:
                raise HTTPException(422, "Invalid identifier")
            old = db.one(
                f"SELECT * FROM sms.{key} x WHERE x.id=:record AND "
                + scope(db, key)
                + " FOR UPDATE",
                record=record,
            )
            where = table.c.id == record
    if key == "branches" and record and not d.get("is_active", True):
        check(
            db.scalar(
                "SELECT 1 FROM sms.branches WHERE is_active AND id<>:record",
                record=record,
            ),
            "At least one active branch is required",
            409,
        )
    if key == "branches" and record == db.branch:
        check(d.get("is_active", True), "Cannot deactivate your current branch", 409)
    if key == "academic_years" and d.get("is_current"):
        db.query("UPDATE sms.academic_years SET is_current=false WHERE is_current")
    if key == "admissions" and not old:
        d["application_status"] = "draft"
    if key == "admissions" and old:
        check(
            old["application_status"] in ("draft", "submitted"),
            "Application is already in review",
            409,
        )
    if key == "students":
        d["current_academic_year_id"] = db.year
    if (
        key in ("teachers", "students", "parents", "employees")
        and old
        and old.get("user_id")
    ):
        check(
            d.get("user_id", old["user_id"]) == old["user_id"],
            "Linked accounts cannot be reassigned",
            403,
        )
    if (
        key == "teacher_assignments"
        and old
        and old["is_class_advisor"]
        and (
            not d.get("is_class_advisor")
            or not d.get("is_active", True)
            or old["section_id"] != d["section_id"]
        )
    ):
        db.query(
            "UPDATE sms.sections SET class_teacher_id=NULL WHERE id=:sec AND class_teacher_id=:teacher",
            sec=old["section_id"],
            teacher=old["teacher_id"],
        )
    if key == "teachers" and old:
        check(
            d["employee_id"] == old["employee_id"],
            "Employee identity cannot change",
            422,
        )
    if key == "academic_periods":
        check(
            not db.scalar(
                """SELECT 1 FROM sms.timetable_slots WHERE branch_id=:b AND academic_year_id=:y AND schedule_status='active'
           AND period_number IN (:old,:period_number) AND (period_number<>:period_number OR start_time<>:start_time OR end_time<>:end_time OR NOT :active)""",
                old=old["period_number"] if old else d["period_number"],
                active=d.get("is_active", True),
                **d,
            ),
            "Update existing timetable slots before changing this period",
            409,
        )
    if key.startswith("timetable_"):
        check(
            key != "timetable_substitutions" or not old,
            "Substitutions use the approval workflow",
            409,
        )
        schedule_guard(db, key, d, old)
    if key.startswith("exam"):
        exam_guard(db, key, d, old)
    if not old:
        d["tenant_id"] = db.user.tenant_id
        if "branch_id" in table.c:
            d["branch_id"] = db.branch
        if "academic_year_id" in table.c:
            d["academic_year_id"] = db.year
    stmt = table.update().where(where) if old else table.insert()
    identity = table.c.student_id if key == "student_guardians" else table.c.id
    uid = db.conn.execute(stmt.values(**d).returning(identity)).scalar_one()
    if key == "branches" and not old:
        db.query(
            "INSERT INTO sms.user_branches(tenant_id,user_id,branch_id) VALUES(:tid,:uid,:id)",
            id=uid,
        )
    if key == "students":
        enroll(db, uid, d["current_section_id"], d.get("roll_number"))
    if (
        key == "teacher_assignments"
        and d.get("is_class_advisor")
        and d.get("is_active", True)
    ):
        db.query(
            "UPDATE sms.sections SET class_teacher_id=:teacher_id WHERE id=:section_id",
            **d,
        )
    db.log("academic.edit" if old else "academic.create", key, uid)
    return {"id": uid}
