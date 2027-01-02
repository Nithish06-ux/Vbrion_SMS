"""Tenant scoped daily delivery. Event keys make retries safe."""

from typing import Protocol

from sqlalchemy import text

from app.api.v1.deps import owner_engine, tenant_conn

EVENTS = """
with targets as (
 select s.id,s.user_id,'student' audience from sms.students s where s.deleted_at is null
 union select g.student_id,p.user_id,'parent' from sms.student_guardians g join sms.parents p on p.id=g.parent_id where p.is_active and p.deleted_at is null
), events as (
 select 'fees' module,i.branch_id,t.user_id,t.audience,'due:'||i.id||':'||current_date event_key,
 case when i.due_date<current_date then 'Overdue fees' else 'Fee reminder' end title,
 'Please review invoice '||i.invoice_number||' in Finance.' message
 from sms.fee_invoices i join targets t on t.id=i.student_id
 where i.balance_amount>0 and i.status not in ('draft','void') and i.due_date<=current_date+3
 union all
 select 'fees',p.branch_id,t.user_id,t.audience,'receipt:'||p.id,'Receipt available','View your new receipt in Finance.'
 from sms.fee_payments p join targets t on t.id=p.student_id where p.payment_status='completed' and p.payment_date>=current_date-7
 union all
 select 'hr',e.branch_id,e.user_id,'teacher','leave:'||l.id,'Leave request reviewed','Your leave request was '||l.status
 from sms.leave_requests l join sms.employees e on e.id=l.employee_id where l.status in ('approved','rejected') and l.reviewed_at>=current_date-7
 union all
 select 'payroll',r.branch_id,e.user_id,'teacher','slip:'||p.id,'Payslip available','Sign in to view your payslip.'
 from sms.payslips p join sms.payroll_runs r on r.id=p.payroll_run_id join sms.employees e on e.id=p.employee_id and e.branch_id=r.branch_id where r.status='paid' and p.paid_at>=current_date-7
 union all
 select 'hr',e.branch_id,e.user_id,'teacher','absence:'||a.id,'Attendance alert','Review your attendance and request corrections if necessary.'
 from sms.employee_attendance a join sms.employees e on e.id=a.employee_id where a.attendance_date=current_date and a.status='absent'
 union all
 select 'hr',c.branch_id,u.user_id,u.role_code,'contract:'||c.id,'Contract reminder','Review contracts expiring this month in Onboarding.'
 from sms.contracts c join sms.user_roles u on u.role_code in ('admin','hr') where c.expires between current_date and current_date+30
 union all
 select 'payroll',p.branch_id,u.user_id,u.role_code,'review:'||p.id,'Payroll approval','Review pending payroll in Payroll approvals.'
 from sms.payroll_runs p join sms.user_roles u on u.role_code in ('principal','admin') where p.status='processing' and p.processed_by_user_id!=u.user_id
)
select distinct e.*,u.email from events e join sms.users u on u.id=e.user_id and u.is_active and u.deleted_at is null
 join sms.user_roles ur on ur.user_id=u.id and ur.role_code=e.audience
 join sms.user_branches b on b.branch_id=e.branch_id and b.user_id=u.id
 join sms.tenant_modules m on m.module_code=e.module and m.is_enabled and coalesce(m.config->>'school_disabled','false')='false'
 where not exists(select 1 from sms.operation_notices n where n.recipient=e.user_id and n.event_key=e.event_key)
 limit 200"""


def deliver(tid):
    with tenant_conn(tid) as c:
        events = c.execute(text(EVENTS)).mappings().all()
        delivered = 0
        for event in events:
            values = dict(event, tid=tid)
            if c.execute(
                text("""insert into sms.operation_notices(tenant_id,branch_id,event_key,recipient)
     values(:tid,:branch_id,:event_key,:user_id) on conflict do nothing returning id"""),
                values,
            ).scalar():
                c.execute(
                    text("""insert into sms.notifications(tenant_id,recipient_user_id,title,message_body,delivery_channel,delivery_status,sent_at)
      values(:tid,:user_id,:title,:message,'in_app','sent',now())"""),
                    values,
                )
                delivered += 1
                from app.core.config import get_settings

                cfg = get_settings()
                if (
                    cfg.operations_email
                    and not cfg.demo_enabled
                    and cfg.smtp_host
                    and cfg.smtp_from
                    and event["email"]
                ):
                    c.execute(
                        text("""insert into sms.notifications(tenant_id,recipient_user_id,title,message_body,delivery_channel,delivery_status,metadata)
      values(:tid,:user_id,:title,:message,'email','queued',jsonb_build_object('source','operations'))"""),
                        values,
                    )
        return delivered


def tenants():
    with owner_engine.connect() as c:
        return list(
            c.execute(
                text(
                    "select id from sms.schools where status='active' and deleted_at is null"
                )
            ).scalars()
        )


class Channel(Protocol):
    """Adapter contract for opt-in SMS or WhatsApp providers."""

    def send(
        self, recipient: str, title: str, message: str, event_key: str
    ) -> None: ...


def send_email(tid):
    import smtplib
    import ssl
    from email.message import EmailMessage

    from app.core.config import get_settings

    cfg = get_settings()
    if cfg.demo_enabled or not (
        cfg.smtp_host and cfg.smtp_from and cfg.operations_email
    ):
        return
    with tenant_conn(tid) as c:
        records = (
            c.execute(
                text(
                    """select n.id,n.title,n.message_body,u.email from sms.notifications n join sms.users u on u.id=n.recipient_user_id where n.delivery_status='queued' and n.delivery_channel='email' and n.metadata->>'source'='operations' and u.is_active and u.deleted_at is null limit 20 for update of n skip locked"""
                )
            )
            .mappings()
            .all()
        )
        if not records:
            return
        with smtplib.SMTP(cfg.smtp_host, cfg.smtp_port, timeout=10) as smtp:
            smtp.starttls(context=ssl.create_default_context())
            if cfg.smtp_user:
                smtp.login(cfg.smtp_user, cfg.smtp_password)
            for row in records:
                msg = EmailMessage()
                msg["From"] = cfg.smtp_from
                msg["To"] = row["email"]
                msg["Subject"] = row["title"]
                msg["Message-ID"] = f"<{row['id']}@vbrion.local>"
                msg.set_content(row["message_body"])
                smtp.send_message(msg)
                c.execute(
                    text(
                        "update sms.notifications set delivery_status='sent',sent_at=now() where id=:id"
                    ),
                    {"id": row["id"]},
                )
