from calendar import monthrange
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from psycopg.types.json import Jsonb

from app.academic.repository import check

from .core import insert, options, page
from .finance import journal, number


def register(key, title, sql, fields="", **kw):
    page("payroll", key, title, sql, fields, **kw)


options.update(
    component="select id,concat(component_name,' · ',calculation_type) label from sms.salary_components where is_active",
    salary="select s.id,concat(e.employee_code,' · ',e.first_name,' / ',effective_from) label from sms.employee_salary_structures s join sms.employees e on e.id=s.employee_id where e.branch_id=:b and s.is_active",
    approved="select id,payroll_month label from sms.payroll_runs where branch_id=:b and status='approved'",
)
runs = "select id,payroll_month,status,total_gross,total_deductions,total_net,approved_at from sms.payroll_runs where branch_id=:b"
register("overview", "Payroll overview", runs + " order by payroll_month desc")
register(
    "components",
    "Salary components",
    "select id,component_code,component_name,component_type,calculation_type from sms.salary_components order by component_name",
    "component_code component_name component_type:earning|deduction calculation_type:fixed|percent_of_basic",
)
register(
    "structures",
    "Salary structures",
    "select s.id,e.employee_code,e.first_name,s.basic_salary,s.effective_from,s.effective_to from sms.employee_salary_structures s join sms.employees e on e.id=s.employee_id where e.branch_id=:b order by s.effective_from desc",
    "employee_id:employee effective_from:date basic_salary:money",
)
items = """select i.id,e.employee_code,e.first_name,s.effective_from,c.component_name,c.component_type,c.calculation_type,i.amount,i.percentage from sms.employee_salary_items i join sms.employee_salary_structures s on s.id=i.salary_structure_id join sms.employees e on e.id=s.employee_id join sms.salary_components c on c.id=i.salary_component_id where e.branch_id=:b"""
register(
    "salaries",
    "Employee salaries",
    items + " order by i.created_at desc",
    "salary_structure_id:salary salary_component_id:component amount_or_percent:money",
)
register(
    "adjustments",
    "Adjustments",
    "select a.id,e.employee_code,a.payroll_month,a.kind,a.label,a.amount from sms.payroll_adjustments a join sms.employees e on e.id=a.employee_id where a.branch_id=:b order by a.payroll_month desc",
    "employee_id:employee payroll_month:date kind:earning|deduction label amount:money",
)
register(
    "processing",
    "Payroll processing",
    runs + " order by payroll_month desc",
    "payroll_month:date",
)
register(
    "approvals",
    "Payroll approvals",
    runs + " and status='processing' order by payroll_month desc",
)
register(
    "disbursement",
    "Salary disbursement",
    runs + " and status in ('approved','paid') order by payroll_month desc",
    "run_id:approved payment_reference",
)
slips = """select p.id,p.payslip_number,r.payroll_month,e.employee_code,e.first_name,e.last_name,p.working_days,p.paid_days,p.gross_earnings,p.total_deductions,p.net_salary,p.breakdown::text details,p.payment_status,p.payment_reference from sms.payslips p join sms.payroll_runs r on r.id=p.payroll_run_id join sms.employees e on e.id=p.employee_id where e.branch_id=:b and r.branch_id=:b and {employee}"""
register(
    "payslips",
    "Payslips",
    slips + " and r.status='paid' order by r.payroll_month desc",
    personal=True,
)
register(
    "preview",
    "Payroll preview",
    slips
    + " and r.status in ('draft','processing','approved') order by r.payroll_month desc",
)
register(
    "deductions",
    "Deductions",
    items + " and c.component_type='deduction' order by i.created_at desc",
)
register(
    "reports",
    "Payroll reports",
    runs + " and status='paid' order by payroll_month desc",
)
register(
    "settings",
    "Payroll rules",
    "select r.id,c.component_name,c.component_type,r.effective_from,r.rate from sms.payroll_rules r join sms.salary_components c on c.id=r.component_id where r.branch_id=:b order by effective_from desc",
    "component_id:component effective_from:date rate:money",
)


def dashboard(db):
    return db.one(
        """select count(*) runs,coalesce(sum(total_net) filter(where status='paid'),0) paid,coalesce(sum(total_net) filter(where status='approved'),0) awaiting_disbursement,count(*) filter(where status='processing') pending_approval from sms.payroll_runs where branch_id=:b"""
    )


def money(v):
    return Decimal(v).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


def create(db, key, v):
    if "payroll_month" in v:
        v["payroll_month"] = v["payroll_month"].replace(day=1)
    if key == "components":
        return insert(db, "salary_components", **v)
    if key == "structures":
        db.one(
            "select id from sms.employees where branch_id=:b and id=:eid for update",
            eid=v["employee_id"],
        )
        check(
            v["basic_salary"] > 0
            and not db.scalar(
                "select 1 from sms.employee_salary_structures where employee_id=:eid and effective_from>=:d and is_active",
                eid=v["employee_id"],
                d=v["effective_from"],
            ),
            "Use a later revision and positive salary",
            409,
        )
        db.query(
            "update sms.employee_salary_structures set effective_to=:d where employee_id=:eid and effective_to is null and is_active",
            eid=v["employee_id"],
            d=v["effective_from"] - timedelta(days=1),
        )
        return insert(db, "employee_salary_structures", **v)
    if key == "salaries":
        value = v.pop("amount_or_percent")
        pct = (
            db.scalar(
                "select calculation_type from sms.salary_components where id=:cid",
                cid=v["salary_component_id"],
            )
            == "percent_of_basic"
        )
        check(not pct or value <= 100, "Check percentage", 422)
        v["percentage" if pct else "amount"] = value
        return insert(db, "employee_salary_items", **v)
    if key == "settings":
        return insert(db, "payroll_rules", branch_id=db.branch, **v)
    if key == "adjustments":
        check(
            not db.scalar(
                "select 1 from sms.payroll_runs where branch_id=:b and payroll_month=:d",
                d=v["payroll_month"],
            ),
            "Period already processed",
            409,
        )
        return insert(db, "payroll_adjustments", branch_id=db.branch, **v)
    if key == "processing":
        return process(db, v["payroll_month"])
    if key == "disbursement":
        r = db.one(
            "select * from sms.payroll_runs where id=:id and branch_id=:b and status='approved' for update",
            id=v["run_id"],
        )
        check(
            db.user.user_id != r["approved_by_user_id"],
            "Approver cannot record payment",
        )
        db.query(
            "update sms.payslips set payment_status='paid',paid_at=now(),payment_reference=:ref where payroll_run_id=:id",
            id=r["id"],
            ref=v["payment_reference"],
        )
        db.query("update sms.payroll_runs set status='paid' where id=:id", id=r["id"])
        if r["total_net"]:
            journal(db, "payroll", r["id"], r["total_net"], "salary_payable", "bank")
        return r["id"]


def process(db, start):
    days = monthrange(start.year, start.month)[1]
    end = start + timedelta(days=days - 1)
    rid = insert(
        db,
        "payroll_runs",
        branch_id=db.branch,
        payroll_month=start,
        processed_by_user_id=db.user.user_id,
    )
    staff = db.rows(
        """select e.id,e.joining_date,x.last_day,(select bank_last_four from sms.contracts c where c.employee_id=e.id and c.branch_id=:b order by expires desc limit 1) bank
 from sms.employees e left join sms.separations x on x.employee_id=e.id and x.branch_id=:b
 where e.branch_id=:b and e.joining_date<=:z and e.deleted_at is null and (e.employment_status in ('active','on_leave') or (e.employment_status='resigned' and x.last_day>=:a)) and coalesce(x.last_day,:z)>=:a
 and exists(select 1 from sms.employee_salary_structures s where s.employee_id=e.id and s.is_active and s.effective_from<=:z and coalesce(s.effective_to,:z)>=:a) order by e.id for update of e""",
        a=start,
        z=end,
    )
    check(staff, "No active salary assignments for this month", 422)
    gross = deductions = Decimal(0)
    for employee in staff:
        g, d = calculate(db, rid, employee, start, end, days)
        gross += g
        deductions += d
    db.query(
        "update sms.payroll_runs set total_gross=:g,total_deductions=:d,total_net=:net where id=:id",
        g=g,
        d=deductions,
        net=gross - deductions,
        id=rid,
    )
    return rid


def calculate(db, rid, e, start, end, days):
    eid = e["id"]
    first = max(start, e["joining_date"])
    last = min(end, e["last_day"] or end)
    structures = db.rows(
        """select * from sms.employee_salary_structures where employee_id=:eid and effective_from<=:z and coalesce(effective_to,:z)>=:a and is_active order by effective_from""",
        eid=eid,
        a=first,
        z=last,
    )
    lines = {}

    def add(kind, label, amount):
        key = kind + " / " + label
        lines[key] = lines.get(key, Decimal(0)) + amount

    paid = Decimal(0)
    previous = None
    for s in structures:
        a = max(first, s["effective_from"])
        z = min(last, s["effective_to"] or last)
        if z < a:
            continue
        check(previous is None or a > previous, "Overlapping salary assignments", 409)
        previous = z
        lost = db.scalar(
            """select coalesce(sum(case when status='absent' then 1 when status='half_day' then 0.5 when status='on_leave' and exists(select 1 from sms.leave_requests l join sms.leave_types t on t.id=l.leave_type_id where l.employee_id=:eid and l.status='approved' and not t.is_paid and attendance_date between l.start_date and l.end_date) then 1 else 0 end),0) from sms.employee_attendance where employee_id=:eid and attendance_date between :a and :z""",
            eid=eid,
            a=a,
            z=z,
        )
        eligible = Decimal((z - a).days + 1) - lost
        paid += eligible
        factor = eligible / days
        basic = s["basic_salary"] * factor
        add("earning", "Basic", basic)
        for item in db.rows(
            """select c.component_name,c.component_type,c.calculation_type,i.amount,coalesce((select rate from sms.payroll_rules r where r.component_id=c.id and r.branch_id=:b and r.effective_from<=:a order by effective_from desc limit 1),i.percentage) pct from sms.employee_salary_items i join sms.salary_components c on c.id=i.salary_component_id where i.salary_structure_id=:sid and c.is_active""",
            sid=s["id"],
            a=a,
        ):
            value = (
                item["amount"] * factor
                if item["calculation_type"] == "fixed"
                else basic * (item["pct"] or 0) / 100
            )
            add(item["component_type"], item["component_name"], value)
    for item in db.rows(
        "select * from sms.payroll_adjustments where employee_id=:eid and branch_id=:b and payroll_month=:a",
        eid=eid,
        a=start,
    ):
        add(item["kind"], item["label"], item["amount"])
    g, d = [
        sum(
            (
                money(value)
                for key, value in lines.items()
                if key.startswith(kind + " / ")
            ),
            Decimal(0),
        )
        for kind in ("earning", "deduction")
    ]
    check(g >= d, "Deductions exceed earnings", 422)
    detail = {k: str(money(v)) for k, v in lines.items()}
    detail["bank"] = "****" + (e["bank"] or " unavailable")
    insert(
        db,
        "payslips",
        payroll_run_id=rid,
        employee_id=eid,
        payslip_number=number("PAY"),
        working_days=days,
        paid_days=paid,
        gross_earnings=g,
        total_deductions=d,
        net_salary=g - d,
        breakdown=Jsonb(detail),
    )
    return g, d


def actions(db, key, w):
    if key == "payslips":
        return ["pdf"]
    if key == "processing" and w:
        return ["draft:submit"]
    if key == "approvals" and db.role("admin", "principal"):
        return ["processing:approve"]
    return []


def transition(db, key, id, action):
    r = db.one(
        "select * from sms.payroll_runs where id=:id and branch_id=:b for update", id=id
    )
    if action == "submit":
        check(r["status"] == "draft" and r["processed_by_user_id"] == db.user.user_id)
        db.query("update sms.payroll_runs set status='processing' where id=:id", id=id)
    else:
        check(
            r["status"] == "processing" and r["processed_by_user_id"] != db.user.user_id
        )
        db.query(
            "update sms.payroll_runs set status='approved',approved_by_user_id=:uid,approved_at=now() where id=:id",
            id=id,
        )
        if r["total_gross"]:
            journal(
                db, "payroll", id, r["total_gross"], "salary_expense", "salary_payable"
            )
        if r["total_deductions"]:
            journal(
                db,
                "payroll",
                id,
                r["total_deductions"],
                "salary_payable",
                "deductions_payable",
            )
