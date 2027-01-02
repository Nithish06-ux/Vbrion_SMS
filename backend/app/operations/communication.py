from datetime import timezone, timedelta
from sqlalchemy import text
from app.api.v1.deps import tenant_conn
from .core import page, options, check, insert

options.update(
    recipient="select u.id,u.full_name label from sms.users u join sms.user_branches b on b.user_id=u.id where b.branch_id=:b and u.is_active and u.deleted_at is null"
)
page(
    "communication",
    "jobs",
    "Scheduled inbox messages",
    "select j.id,u.full_name,j.reference,j.title,j.send_at,j.status from sms.notification_jobs j join sms.users u on u.id=j.recipient where j.branch_id=:b order by j.send_at desc",
    "recipient:recipient reference title message send_at_ist:datetime-local",
)
page(
    "communication",
    "history",
    "Delivery history",
    "select id,reference,title,send_at,updated_at,status from sms.notification_jobs where branch_id=:b and status<>'pending' order by updated_at desc",
)


def actions(db, key, w):
    return ["pending:cancel"] if key == "jobs" and w else []


def transition(db, key, id, action):
    check(
        db.scalar(
            "update sms.notification_jobs set status='cancelled',updated_at=now() where branch_id=:b and id=:id and status='pending' returning id",
            id=id,
        ),
        "Already processed",
        409,
    )


def create(db, key, v):
    db.one("select id from sms.users where id=:uid for update")
    check(
        db.scalar(
            "select count(*) from sms.notification_jobs where created_by=:uid and created_at>now()-interval '1 minute'"
        )
        < 60,
        "Rate limit reached",
        429,
    )
    when = v.pop("send_at_ist")
    check(when.tzinfo is None, "Use local IST", 422)
    return insert(
        db,
        "notification_jobs",
        branch_id=db.branch,
        created_by=db.user.user_id,
        send_at=when.replace(tzinfo=timezone(timedelta(hours=5, minutes=30))),
        **v,
    )


def deliver(tid):
    with tenant_conn(tid) as c:
        jobs = (
            c.execute(
                text(
                    """select j.*,exists(select 1 from sms.users u join sms.user_branches b on b.user_id=u.id where u.id=j.recipient and b.branch_id=j.branch_id and u.is_active and u.deleted_at is null) and exists(select 1 from sms.users u join sms.user_branches b on b.user_id=u.id join sms.user_roles ur on ur.user_id=u.id join sms.effective_permissions p on p.role_code=ur.role_code where u.id=j.created_by and b.branch_id=j.branch_id and u.is_active and u.deleted_at is null and p.permission_code='communication.manage') authorized from sms.notification_jobs j join sms.tenant_modules m on m.tenant_id=j.tenant_id and m.module_code='communication' and m.is_enabled and coalesce(m.config->>'school_disabled','false')='false' where j.status='pending' and j.send_at<=now() order by j.send_at limit 100 for update of j skip locked"""
                )
            )
            .mappings()
            .all()
        )
        for j in jobs:
            if j["authorized"]:
                c.execute(
                    text(
                        "insert into sms.notifications(tenant_id,recipient_user_id,title,message_body,delivery_channel,delivery_status,sent_at) values(:tenant_id,:recipient,:title,:message,'in_app','sent',now())"
                    ),
                    dict(j),
                )
            c.execute(
                text(
                    "update sms.notification_jobs set status=:status,updated_at=now() where id=:id"
                ),
                dict(id=j["id"], status="sent" if j["authorized"] else "blocked"),
            )
        return len(jobs)
