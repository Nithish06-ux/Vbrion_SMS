from datetime import date, datetime, timedelta
from itertools import pairwise

from app.academic.repository import check

from .core import insert, options, page


def register(key, title, sql, fields="", **kw):
    page("hr", key, title, sql, fields, **kw)


options.update(
    employee="select id,concat(employee_code,' · ',first_name) label from sms.employees where branch_id=:b and employment_status='active' and deleted_at is null",
    department="select id,dept_name label from sms.departments where branch_id=:b and is_active and deleted_at is null",
    designation="select id,name label from sms.designations where branch_id=:b",
    offer="select id,concat(candidate,' · ',position) label from sms.recruitment where branch_id=:b and status='offer'",
)
directory = """select e.id,e.employee_code,e.first_name,e.last_name,d.dept_name,e.designation,e.joining_date,e.employment_status from sms.employees e left join sms.departments d on e.department_id=d.id where e.branch_id=:b and e.deleted_at is null order by e.created_at desc"""
register("overview", "HR overview", directory)
register(
    "employees",
    "Employee directory",
    directory.replace(
        "e.joining_date",
        "e.department_id,e.email,e.phone,e.qualifications,e.joining_date",
    ),
    "employee_code first_name last_name email phone joining_date:date department_id:department designation:designation qualifications",
)
register(
    "profiles",
    "Employee profiles",
    directory.replace(
        "e.joining_date",
        "e.email,e.phone,e.qualifications,e.employment_type,e.joining_date",
    ),
)
register(
    "departments",
    "Departments",
    "select id,dept_code,dept_name from sms.departments where branch_id=:b and deleted_at is null order by dept_name",
    "dept_code dept_name",
)
register(
    "designations",
    "Designations",
    "select id,name from sms.designations where branch_id=:b order by name",
    "name",
)
register(
    "recruitment",
    "Recruitment",
    "select id,position,candidate,email,interview_at,status from sms.recruitment where branch_id=:b order by created_at desc",
    "position candidate email interview_at:datetime-local",
)
register(
    "onboarding",
    "Onboarding",
    """select c.id,e.employee_code,e.first_name,m.first_name manager,c.expires,c.bank_last_four,case when e.user_id is not null then 'linked' when exists(select 1 from sms.teachers t where t.employee_id=e.id) then 'unlinked' else 'staff' end status from sms.contracts c join sms.employees e on e.id=c.employee_id left join sms.employees m on m.id=c.manager_id where c.branch_id=:b order by c.created_at desc""",
    "recruitment_id:offer employee_id:employee manager_id:employee expires:date bank_last_four",
)
register(
    "documents",
    "Employee documents",
    "select d.id,e.employee_code,e.first_name,d.title,d.created_at from sms.employee_documents d join sms.employees e on e.id=d.employee_id where d.branch_id=:b order by d.created_at desc",
    "employee_id:employee title content:file",
)
register(
    "reports",
    "HR reports",
    "select designation,employment_status,count(*) staff from sms.employees where branch_id=:b and deleted_at is null group by 1,2 order by 1",
)
register(
    "separation",
    "Employee separation",
    "select s.id,e.employee_code,e.first_name,s.notice_date,s.last_day,s.settlement,s.status from sms.separations s join sms.employees e on e.id=s.employee_id where s.branch_id=:b order by s.created_at desc",
    "employee_id:employee notice_date:date last_day:date settlement:money",
)


def dashboard(db):
    return db.one(
        """select count(*) employees,count(*) filter(where employment_status='active') active,count(distinct department_id) departments,(select count(*) from sms.leave_requests l join sms.employees a on a.id=l.employee_id where a.branch_id=:b and status='pending') pending_leave from sms.employees where branch_id=:b and deleted_at is null"""
    )


def create(db, key, v):
    if key == "shifts":
        check(v["start_time"] < v["end_time"], "Invalid shift", 422)
    if key == "employees":
        v["designation"] = db.scalar(
            "select name from sms.designations where branch_id=:b and id=:id",
            id=v["designation"],
        )
    if key in (
        "employees",
        "departments",
        "designations",
        "recruitment",
        "separation",
        "onboarding",
        "appraisals",
        "shifts",
    ):
        if key == "onboarding":
            check(
                v["employee_id"] != v["manager_id"]
                and len(v["bank_last_four"]) == 4
                and v["bank_last_four"].isdigit(),
                "Check manager and bank suffix",
                422,
            )
            check(
                db.scalar(
                    """update sms.recruitment r set status='onboarded' from sms.employees e where r.id=:rid and r.branch_id=:b and r.status='offer' and e.id=:eid and e.branch_id=:b and lower(e.email)=lower(r.email) and e.joining_date<=:expires returning r.id""",
                    rid=v["recruitment_id"],
                    eid=v["employee_id"],
                    expires=v["expires"],
                ),
                "Match the employee email to an open offer and verify dates",
                409,
            )
        return insert(
            db,
            {
                "separation": "separations",
                "onboarding": "contracts",
                "shifts": "work_shifts",
            }.get(key, key),
            branch_id=db.branch,
            **v,
        )
    return workforce(db, key, v)


stages = ["vacancy", "application", "screening", "interview", "selection", "offer"]


def actions(db, key, w):
    if key in ("leave", "corrections"):
        return (
            ["pending:approve", "pending:reject"]
            if db.role("principal") or db.allows("hr.manage")
            else []
        ) + (["pending:cancel"] if key == "leave" and w else [])
    if key == "documents" and w:
        return ["download"]
    if key == "recruitment" and w:
        return [a + ":" + b for a, b in pairwise(stages)] + ["pdf"]
    if key == "onboarding" and w:
        return ["pdf"] + (
            ["unlinked:create_teacher_login"]
            if db.role("admin")
            and db.allows("users.manage")
            and db.allows("roles.assign")
            else []
        )
    if key == "separation" and w:
        return ["notice:clear"] + (
            ["clear:finalize"] if db.role("admin") and db.allows("users.manage") else []
        )
    return []


def transition(db, key, id, action):
    if key == "onboarding":
        return provision(db, id)
    if key == "recruitment":
        prev = stages[stages.index(action) - 1]
        check(
            db.scalar(
                "update sms.recruitment set status=:action where branch_id=:b and id=:id and status=:prev returning id",
                action=action,
                id=id,
                prev=prev,
            ),
            "Stage changed",
            409,
        )
    elif key == "separation":
        row = db.one(
            "select * from sms.separations where branch_id=:b and id=:id for update",
            id=id,
        )
        check(
            row["status"] == ("notice" if action == "clear" else "clear"),
            "Check separation stage",
            409,
        )
        if action == "finalize":
            check(
                row["last_day"] <= date.today(), "Last working day has not passed", 409
            )
            e = db.one(
                "update sms.employees set employment_status='resigned' where id=:eid and branch_id=:b returning user_id",
                eid=row["employee_id"],
            )
            if e["user_id"]:
                check(
                    e["user_id"] != db.user.user_id
                    and not db.scalar(
                        "select 1 from sms.user_branches where user_id=:u and branch_id!=:b",
                        u=e["user_id"],
                    )
                )
                db.query(
                    "update sms.users set is_active=false,account_status='deactivated' where id=:u",
                    u=e["user_id"],
                )
        db.query(
            "update sms.separations set status=:action where id=:id",
            id=id,
            action=action,
        )
    else:
        review(db, key, id, action)


options.update(
    shift="select id,shift_name label from sms.work_shifts where branch_id=:b and is_active",
    leave="select id,leave_name label from sms.leave_types where is_active",
)
register(
    "shifts",
    "Shift management",
    "select id,shift_code,shift_name,start_time,end_time,grace_minutes from sms.work_shifts where branch_id=:b order by shift_name",
    "shift_code shift_name start_time:time end_time:time grace_minutes:number",
)
register(
    "attendance",
    "Staff attendance",
    """select a.id,e.employee_code,e.first_name,a.attendance_date,a.status,a.check_in_at,a.check_out_at,
 round(extract(epoch from (a.check_out_at-a.check_in_at))/3600,2) hours,
 round(greatest(0,extract(epoch from ((a.check_out_at-a.check_in_at)-(s.end_time-s.start_time)))/3600),2) overtime
 from sms.employee_attendance a join sms.employees e on e.id=a.employee_id left join sms.work_shifts s on s.id=a.shift_id where e.branch_id=:b and {employee} order by attendance_date desc""",
    "employee_id:employee shift_id:shift attendance_date:date status:present|absent|half_day|holiday|weekend check_in_at:time check_out_at:time",
    personal=True,
)
register(
    "corrections",
    "Correction requests",
    "select a.id,e.employee_code,a.attendance_date,a.reason,a.requested_status,a.status from sms.correction_requests a join sms.employees e on e.id=a.employee_id where e.branch_id=:b and {employee} order by a.created_at desc",
    "employee_id:employee attendance_date:date requested_status:present|late|absent|half_day reason",
    personal=True,
)
register(
    "settings",
    "Leave types",
    "select id,leave_code,leave_name,annual_quota,is_paid from sms.leave_types order by leave_name",
    "leave_code leave_name annual_quota:number is_paid:yes|no",
)
register(
    "leave",
    "Leave management",
    "select l.id,e.employee_code,e.first_name,t.leave_name,l.start_date,l.end_date,l.total_days,l.reason,l.status from sms.leave_requests l join sms.employees e on e.id=l.employee_id join sms.leave_types t on t.id=l.leave_type_id where e.branch_id=:b and {employee} and l.academic_year_id=:y order by l.created_at desc",
    "employee_id:employee leave_type_id:leave start_date:date end_date:date reason",
    personal=True,
)
register(
    "balances",
    "Leave balances",
    "select b.id,e.employee_code,t.leave_name,b.allocated_days,b.pending_days,b.used_days,b.allocated_days-b.pending_days-b.used_days remaining from sms.leave_balances b join sms.employees e on e.id=b.employee_id join sms.leave_types t on t.id=b.leave_type_id where e.branch_id=:b and {employee} and b.academic_year_id=:y order by e.employee_code",
    personal=True,
)
register(
    "appraisals",
    "Performance appraisal",
    "select a.id,e.employee_code,a.review_date,a.score,a.feedback from sms.appraisals a join sms.employees e on e.id=a.employee_id where a.branch_id=:b order by review_date desc",
    "employee_id:employee review_date:date score:number feedback",
)


def workforce(db, key, v):
    if key == "settings":
        return insert(db, "leave_types", **{**v, "is_paid": v["is_paid"] == "yes"})
    eid = v["employee_id"]
    db.one(
        "select id from sms.employees where id=:eid and branch_id=:b and deleted_at is null for update",
        eid=eid,
    )
    if key == "attendance":
        shift = db.one(
            "select * from sms.work_shifts where id=:sid and branch_id=:b",
            sid=v["shift_id"],
        )
        if v["status"] in ("present", "half_day"):
            for name in ("check_in_at", "check_out_at"):
                v[name] = datetime.combine(v["attendance_date"], v[name])
            check(v["check_in_at"] < v["check_out_at"], "Check shift times", 422)
            if v["status"] == "present" and v["check_in_at"] > datetime.combine(
                v["attendance_date"], shift["start_time"]
            ) + timedelta(minutes=shift["grace_minutes"]):
                v["status"] = "late"
        else:
            v["check_in_at"] = v["check_out_at"] = None
        return insert(
            db, "employee_attendance", **v, recorded_by_user_id=db.user.user_id
        )
    if key == "corrections":
        db.one(
            "select id from sms.employee_attendance where employee_id=:eid and attendance_date=:day and status!='on_leave'",
            eid=eid,
            day=v["attendance_date"],
        )
        return insert(
            db, "correction_requests", **v, branch_id=db.branch, maker=db.user.user_id
        )
    if key == "leave":
        start, end = v["start_date"], v["end_date"]
        days = (end - start).days + 1
        check(
            0 < days <= 366
            and db.scalar(
                "select 1 from sms.academic_years where id=:y and start_date<=:a and end_date>=:z",
                a=start,
                z=end,
            ),
            "Check year and dates",
            422,
        )
        check(
            not db.scalar(
                "select 1 from sms.leave_requests where employee_id=:eid and status in ('pending','approved') and start_date<=:z and end_date>=:a",
                eid=eid,
                a=start,
                z=end,
            ),
            "Overlapping leave",
            409,
        )
        args = {"eid": eid, "lid": v["leave_type_id"], "days": days}
        db.query(
            "insert into sms.leave_balances(tenant_id,employee_id,academic_year_id,leave_type_id,allocated_days) select :tid,:eid,:y,id,annual_quota from sms.leave_types where id=:lid on conflict do nothing",
            **args,
        )
        check(
            db.scalar(
                "update sms.leave_balances set pending_days=pending_days+:days where employee_id=:eid and academic_year_id=:y and leave_type_id=:lid and allocated_days>=pending_days+used_days+:days returning id",
                **args,
            ),
            "Insufficient balance",
            409,
        )
        return insert(
            db,
            "leave_requests",
            **v,
            maker=db.user.user_id,
            total_days=days,
            academic_year_id=db.year,
        )


def review(db, key, id, action):
    table = "leave_requests" if key == "leave" else "correction_requests"
    row = db.one(
        f"select r.*,e.user_id from sms.{table} r join sms.employees e on e.id=r.employee_id where r.id=:id and e.branch_id=:b for update of r,e",
        id=id,
    )
    check(row["status"] == "pending", "Request already reviewed", 409)
    check(
        row["maker"] == db.user.user_id
        if action == "cancel"
        else db.user.user_id not in (row["maker"], row["user_id"])
    )
    state = {"approve": "approved", "reject": "rejected", "cancel": "cancelled"}[action]
    eid = row["employee_id"]
    if key == "leave":
        check(row["academic_year_id"] == db.year)
        db.query(
            "update sms.leave_requests set status=:state,reviewed_by_user_id=:uid,reviewed_at=now() where id=:id",
            id=id,
            state=state,
        )
        db.query(
            "update sms.leave_balances set pending_days=pending_days-:n,used_days=used_days+:used where employee_id=:eid and leave_type_id=:lid and academic_year_id=:y",
            n=row["total_days"],
            used=row["total_days"] if action == "approve" else 0,
            eid=eid,
            lid=row["leave_type_id"],
        )
        if action == "approve":
            for i in range(int(row["total_days"])):
                insert(
                    db,
                    "employee_attendance",
                    employee_id=eid,
                    attendance_date=row["start_date"] + timedelta(days=i),
                    status="on_leave",
                    recorded_by_user_id=db.user.user_id,
                )
    else:
        db.query(
            "update sms.correction_requests set status=:state where id=:id",
            id=id,
            state=state,
        )
        if action == "approve":
            check(
                db.scalar(
                    "update sms.employee_attendance set status=:s,correction_reason=:reason,corrected_by_user_id=:uid,corrected_at=now() where employee_id=:eid and attendance_date=:d and status!='on_leave' returning id",
                    s=row["requested_status"],
                    reason=row["reason"],
                    eid=eid,
                    d=row["attendance_date"],
                ),
                "Attendance changed",
                409,
            )


def provision(db, contract):
    import re
    import secrets

    from app.core.security import hash_password

    check(db.role("admin") and db.allows("users.manage") and db.allows("roles.assign"))
    employee = db.one(
        """select e.* from sms.contracts c join sms.employees e on e.id=c.employee_id join sms.teachers t on t.employee_id=e.id
 where c.id=:id and c.branch_id=:b and e.branch_id=:b and e.deleted_at is null and e.employment_status='active' and e.user_id is null and c.expires>=current_date for update of e""",
        id=contract,
    )
    email = (employee["email"] or "").strip().lower()
    check(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email), "Valid email required", 422)
    check(
        not db.scalar(
            "select 1 from sms.users where lower(btrim(email))=:email", email=email
        ),
        "Link existing accounts in the employee master",
        409,
    )
    uid = insert(
        db,
        "users",
        primary_branch_id=db.branch,
        full_name=(
            employee["first_name"] + " " + (employee["last_name"] or "")
        ).strip(),
        email=email,
        password_hash=hash_password(secrets.token_urlsafe(48)),
        is_active=True,
        account_status="active",
    )
    db.query(
        "insert into sms.user_roles(tenant_id,user_id,role_code) values(:tid,:u,'teacher')",
        u=uid,
    )
    db.query(
        "insert into sms.user_branches(tenant_id,user_id,branch_id) values(:tid,:u,:b)",
        u=uid,
    )
    db.query("update sms.employees set user_id=:u where id=:e", u=uid, e=employee["id"])
    db.log("users.create", "users", uid, roles=["teacher"])
