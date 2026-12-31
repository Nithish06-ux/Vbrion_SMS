from .repository import check


def dashboard(db):
    check(db.role("admin", "principal"))
    stats, charts, lists = {}, {}, {}
    if db.allows("students.read"):
        stats["Students"] = (
            db.scalar("""SELECT count(*) FROM sms.students WHERE branch_id=:b AND current_academic_year_id=:y
            AND enrollment_status='active' AND deleted_at IS NULL""")
        )
        charts["Students by class"] = (
            db.rows("""SELECT c.class_name name,count(*) value FROM sms.students s
            JOIN sms.sections x ON x.id=s.current_section_id JOIN sms.classes c ON c.id=x.class_id
            WHERE s.branch_id=:b AND s.current_academic_year_id=:y AND s.enrollment_status='active'
            AND s.deleted_at IS NULL GROUP BY c.id,c.class_name ORDER BY c.grade_level""")
        )
    if db.allows("teachers.read"):
        stats["Teachers"] = (
            db.scalar("""SELECT count(*) FROM sms.teachers t JOIN sms.employees e ON e.id=t.employee_id
            WHERE e.branch_id=:b AND e.employment_status='active' AND e.deleted_at IS NULL""")
        )
    if db.allows("academics.read"):
        stats["Classes"] = db.scalar(
            "SELECT count(*) FROM sms.classes WHERE branch_id=:b AND is_active AND deleted_at IS NULL"
        )
    if db.allows("attendance.read", "attendance"):
        trend = db.rows("""SELECT to_char(a.attendance_date,'Dy DD') name,
          round(100*avg((a.status IN ('present','late'))::int),1) value, a.attendance_date=current_date today
          FROM sms.student_attendance a JOIN sms.sections x ON x.id=a.section_id WHERE x.branch_id=:b
          AND a.academic_year_id=:y AND a.attendance_date BETWEEN current_date-6 AND current_date
          AND a.period_number IS NULL GROUP BY a.attendance_date ORDER BY a.attendance_date""")
        charts["Weekly attendance (%)"] = trend
        stats["Attendance today"] = next(
            (str(r["value"]) + "%" for r in trend if r["today"]), None
        )
    if db.allows("admissions.read", "admissions"):
        where = " FROM sms.admissions WHERE branch_id=:b AND academic_year_id=:y AND deleted_at IS NULL "
        stats["Pending admissions"] = db.scalar(
            "SELECT count(*)"
            + where
            + "AND application_status NOT IN ('enrolled','rejected','withdrawn')"
        )
        lists["Recent admissions"] = db.rows(
            "SELECT concat_ws(' ',applicant_first_name,applicant_last_name) name,application_status detail"
            + where
            + "ORDER BY created_at DESC LIMIT 5"
        )
        lists["Pending approvals"] = db.rows(
            "SELECT application_number name,parent_name detail"
            + where
            + "AND application_status='under_review' AND verification_status='verified' LIMIT 5"
        )
        charts["Applications by month"] = db.rows(
            "SELECT to_char(created_at,'Mon YY') name,count(*) value"
            + where
            + "GROUP BY 1 ORDER BY min(created_at)"
        )
    if db.allows("exams.read", "exams"):
        where = " FROM sms.exams WHERE academic_year_id=:y AND branch_id=:b AND start_date>=current_date"
        stats["Upcoming exams"] = db.scalar("SELECT count(*)" + where)
        lists["Upcoming examinations"] = db.rows(
            "SELECT exam_name name,start_date detail"
            + where
            + " ORDER BY start_date LIMIT 5"
        )
        charts["Published marks (%)"] = (
            db.rows("""SELECT sub.subject_name name,round(avg(r.marks_obtained*100/x.max_marks),1) value
            FROM sms.exam_results r JOIN sms.exam_schedules x ON x.id=r.exam_schedule_id JOIN sms.exams e ON e.id=x.exam_id
            JOIN sms.subjects sub ON sub.id=x.subject_id WHERE e.branch_id=:b AND e.academic_year_id=:y
            AND e.status='published' AND r.approval_status='published' AND r.marks_obtained IS NOT NULL GROUP BY sub.subject_name""")
        )
    lists["School events"] = (
        db.rows("""SELECT label name,event_date detail FROM sms.academic_events
        WHERE branch_id=:b AND academic_year_id=:y AND event_date>=current_date ORDER BY event_date LIMIT 5""")
    )
    return dict(stats=stats, charts=charts, lists=lists)
