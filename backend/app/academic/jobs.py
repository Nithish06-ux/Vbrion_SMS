"""Run a periodic worker to deliver pending in-app guardian notifications."""

from celery import Celery
from sqlalchemy import text

from app.api.v1.deps import owner_engine, tenant_conn
from app.core.config import get_settings

app = Celery("academics", broker=get_settings().redis_url)
app.conf.beat_schedule = {
    "absence-notices": {"task": "academic.absences", "schedule": 60.0}
}


def deliver(tid):
    with tenant_conn(tid) as c:
        rows = (
            c.execute(
                text("""SELECT a.id,a.student_id,a.attendance_date,s.first_name FROM sms.student_attendance a
          JOIN sms.students s ON s.id=a.student_id JOIN sms.tenant_modules m ON m.tenant_id=a.tenant_id
          WHERE a.status='absent' AND a.notification_status='pending' AND m.module_code='attendance' AND m.is_enabled
          AND coalesce(m.config->>'school_disabled','false')='false' LIMIT 100 FOR UPDATE OF a SKIP LOCKED""")
            )
            .mappings()
            .all()
        )
        for r in rows:
            sent = c.execute(
                text("""INSERT INTO sms.notifications(tenant_id,recipient_user_id,title,message_body,delivery_channel,delivery_status,sent_at)
              SELECT DISTINCT CAST(:tid AS uuid),p.user_id,'Attendance notice',:message,'in_app','sent',now()
              FROM sms.parents p JOIN sms.student_guardians g ON g.parent_id=p.id JOIN sms.users u ON u.id=p.user_id
              JOIN sms.students s ON s.id=g.student_id JOIN sms.user_branches ub ON ub.user_id=u.id AND ub.branch_id=s.branch_id
              WHERE g.student_id=:student AND p.is_active AND p.deleted_at IS NULL AND u.is_active AND u.deleted_at IS NULL
              AND EXISTS(SELECT 1 FROM sms.user_roles ur WHERE ur.user_id=u.id AND ur.role_code='parent')"""),
                {
                    "tid": tid,
                    "student": r["student_id"],
                    "message": f"{r['first_name']} was marked absent on {r['attendance_date']}.",
                },
            ).rowcount
            c.execute(
                text(
                    "UPDATE sms.student_attendance SET notification_status=:status WHERE id=:id"
                ),
                {"status": "sent" if sent else "failed", "id": r["id"]},
            )


@app.task(
    name="academic.absences",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=4,
)
def absences():
    with owner_engine.connect() as c:
        tenants = list(
            c.execute(
                text(
                    "SELECT id FROM sms.schools WHERE status='active' AND deleted_at IS NULL"
                )
            ).scalars()
        )
    for tid in tenants:
        deliver(tid)


app.conf.beat_schedule["operations"] = {"task": "operations.deliver", "schedule": 900.0}


@app.task(
    name="operations.deliver",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=4,
)
def operations():
    from app.operations.notices import deliver, send_email, tenants

    for tenant in tenants():
        deliver(tenant)
        send_email(tenant)


app.conf.beat_schedule["inbox"] = {"task": "operations.inbox", "schedule": 60.0}


@app.task(
    name="operations.inbox",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=4,
)
def scheduled_inbox():
    from app.operations.notices import tenants
    from app.operations.communication import deliver

    return sum(deliver(tid) for tid in tenants())
