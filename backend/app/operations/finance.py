from datetime import date
from decimal import Decimal
from uuid import uuid4

from app.academic.repository import check

from .core import insert, options, page


def register(key, title, sql, fields="", **kw):
    page("finance", key, title, sql, fields, **kw)


invoices = """select i.id,i.invoice_number,s.admission_number,concat_ws(' ',s.first_name,s.last_name) student,c.class_name,i.issue_date,i.due_date,i.total_amount,i.paid_amount,i.balance_amount,i.status
 from sms.fee_invoices i join sms.students s on s.id=i.student_id
 left join sms.sections sec on sec.id=s.current_section_id left join sms.classes c on c.id=sec.class_id
 where i.branch_id=:b and i.academic_year_id=:y and ({scope})
 and (cast(:cls as uuid) is null or c.id=:cls) and (cast(:sec as uuid) is null or sec.id=:sec)
 and (cast(:start as date) is null or i.issue_date>=:start) and (cast(:end as date) is null or i.issue_date<=:end)
 and (:status='' or i.status=:status)"""
register("overview", "Finance overview", invoices + " order by i.due_date")
register(
    "categories",
    "Fee categories",
    "select id,category_code,category_name,is_active from sms.fee_categories order by category_name",
    "category_code category_name",
)
register(
    "structures",
    "Fee structures",
    """select f.id,f.class_id,f.fee_category_id,structure_name,class_name,category_name,amount,frequency,due_day from sms.fee_structures f join sms.classes c on c.id=f.class_id join sms.fee_categories g on g.id=f.fee_category_id where f.branch_id=:b and f.academic_year_id=:y order by structure_name""",
    "structure_name class_id:class fee_category_id:category amount:money frequency:monthly|quarterly|term|annual|one_time due_day:number",
)


def create(db, key, v):
    if key == "policy":
        return db.scalar(
            "insert into sms.operations_policy(tenant_id,branch_id,auto_assign,office_payroll) values(:tid,:b,:auto,:office) on conflict(tenant_id,branch_id) do update set auto_assign=excluded.auto_assign,office_payroll=excluded.office_payroll returning id",
            auto=v["auto_assign"] == "yes",
            office=v["office_payroll"] == "yes",
        )
    if key == "categories":
        return insert(db, "fee_categories", **v)
    if key == "structures":
        check(
            1 <= v["due_day"] <= 28 and v["amount"] > 0,
            "Use a positive amount and day 1–28",
            422,
        )
        return insert(
            db, "fee_structures", branch_id=db.branch, academic_year_id=db.year, **v
        )

    return transact(db, key, v)


def summary(db, sql, args):
    return db.one(
        """select coalesce(sum(total_amount),0) invoiced,coalesce(sum(paid_amount),0) collected,coalesce(sum(balance_amount),0) outstanding,
 coalesce(sum(balance_amount) filter(where due_date<current_date),0) overdue,coalesce(round(100*sum(paid_amount)/nullif(sum(total_amount),0),2),0) collection_percent from ("""
        + sql
        + ") t where status not in ('draft','void')",
        **args,
    )


base = invoices[invoices.index(" from sms.fee_invoices") :]
payments = (
    """select p.id,p.receipt_number,i.invoice_number,s.admission_number,p.payment_date,p.payment_method,p.transaction_reference,p.amount,p.payment_status """
    + base.replace(
        " where i.branch_id",
        " join sms.fee_payments p on p.invoice_id=i.id where i.branch_id",
    )
    + " order by p.payment_date desc"
)
options.update(
    student="select id,concat(admission_number,' · ',first_name) label from sms.students where branch_id=:b and current_academic_year_id=:y and deleted_at is null",
    structure="select id,concat(structure_name,' • ',amount) label from sms.fee_structures where branch_id=:b and academic_year_id=:y and is_active",
    invoice="select id,concat(invoice_number,' • ',balance_amount) label from sms.fee_invoices where branch_id=:b and academic_year_id=:y and balance_amount>0 and status not in ('draft','void')",
    payment="select p.id,concat(receipt_number,' • ',amount) label from sms.fee_payments p join sms.fee_invoices i on i.id=p.invoice_id where p.branch_id=:b and i.academic_year_id=:y and payment_status='completed'",
    vendor="select id,name label from sms.vendors where branch_id=:b",
    account="select id,concat(code,' ',name) label from sms.accounts where branch_id=:b",
)
register(
    "assignments",
    "Assignments & concessions",
    """select a.id,s.admission_number,s.first_name,f.structure_name,a.base_amount,a.discount_amount,a.net_amount,a.concession_reason from sms.student_fee_assignments a join sms.students s on s.id=a.student_id join sms.fee_structures f on f.id=a.fee_structure_id where s.branch_id=:b and a.academic_year_id=:y order by a.created_at desc""",
    "student_id:student fee_structure_id:structure discount_amount:money concession_reason",
)
register(
    "invoices",
    "Student invoices",
    invoices + " order by i.created_at desc",
    personal=True,
)
register(
    "outstanding",
    "Outstanding fees",
    invoices
    + " and balance_amount>0 and i.status not in ('draft','void') order by due_date",
)
register(
    "collection",
    "Fee collection",
    payments,
    "invoice_id:invoice amount:money payment_method:cash|upi|card|bank_transfer|cheque transaction_reference",
    ledger=True,
)
register("transactions", "Payment transactions", payments, personal=True)
register("receipts", "Receipts", payments, personal=True)
register(
    "refunds",
    "Refunds",
    """select r.id,p.receipt_number,r.amount,r.reason,r.status from sms.refund_reviews r join sms.fee_payments p on p.id=r.payment_id where r.branch_id=:b order by r.created_at desc""",
    "payment_id:payment amount:money reason",
    approve=True,
    ledger=True,
)
register(
    "vendors",
    "Vendors",
    "select id,name,contact from sms.vendors where branch_id=:b order by name",
    "name contact",
    ledger=True,
)
register(
    "expenses",
    "Expenses",
    "select x.id,v.name,x.reference,x.category,x.expense_date,x.amount,x.status from sms.expenses x join sms.vendors v on v.id=x.vendor_id where x.branch_id=:b order by x.created_at desc",
    "vendor_id:vendor reference category expense_date:date amount:money",
    approve=True,
    ledger=True,
)
register(
    "accounts",
    "Chart of accounts",
    "select id,code,name,kind from sms.accounts where branch_id=:b order by code",
    "code name kind:asset|liability|equity|income|expense",
    ledger=True,
)
register(
    "reconciliation",
    "Bank reconciliation",
    "select m.id,p.receipt_number,p.amount,m.bank_reference from sms.bank_matches m join sms.fee_payments p on p.id=m.payment_id where m.branch_id=:b order by m.created_at desc",
    "payment_id:payment bank_reference amount:money",
    ledger=True,
)
register(
    "ledger",
    "General ledger",
    "select id,entry_date,entry_number,account_code,account_name,entry_type,amount,reference_type,narration from sms.financial_ledger_entries where branch_id=:b order by created_at desc,entry_number",
    "debit:account credit:account amount:money narration",
    ledger=True,
)
register(
    "reports",
    "Trial balance",
    """select account_code,account_name,sum(case when entry_type='debit' then amount else 0 end) debit,sum(case when entry_type='credit' then amount else 0 end) credit from sms.financial_ledger_entries where branch_id=:b and entry_date between coalesce(cast(:start as date),'-infinity') and coalesce(cast(:end as date),'infinity') group by 1,2 order by 1""",
    ledger=True,
)
register(
    "settings",
    "Financial periods",
    "select id,starts,ends from sms.financial_periods where branch_id=:b order by starts desc",
    "starts:date ends:date",
    ledger=True,
)


def number(prefix):
    return prefix + "-" + uuid4().hex[:16].upper()


def journal(db, kind, ref, amount, debit, credit, note=None):
    check(amount > 0 and debit != credit, "Invalid journal", 422)
    num = number("JV")
    for direction, account in [("debit", debit), ("credit", credit)]:
        code, name = (
            account
            if isinstance(account, tuple)
            else (account, account.replace("_", " ").title())
        )
        insert(
            db,
            "financial_ledger_entries",
            branch_id=db.branch,
            entry_number=num,
            account_code=code,
            account_name=name,
            entry_type=direction,
            amount=amount,
            reference_type=kind,
            reference_id=ref,
            narration=note,
            posted_by_user_id=db.user.user_id,
        )


def assign(db, v):
    sid = v["student_id"]
    db.one(
        "select id from sms.students where id=:sid and branch_id=:b and current_academic_year_id=:y and deleted_at is null for update",
        sid=sid,
    )
    f = db.one(
        """select f.*,y.start_date,y.end_date from sms.fee_structures f join sms.academic_years y on y.id=f.academic_year_id
 join sms.sections sec on sec.class_id=f.class_id join sms.students s on s.current_section_id=sec.id
 where s.id=:sid and f.id=:fid and f.branch_id=:b and f.academic_year_id=:y and f.is_active""",
        sid=sid,
        fid=v["fee_structure_id"],
    )
    check(
        not db.scalar(
            "select 1 from sms.student_fee_assignments where student_id=:sid and fee_structure_id=:fid and academic_year_id=:y",
            sid=sid,
            fid=f["id"],
        ),
        "Already assigned",
        409,
    )
    net = f["amount"] - v["discount_amount"]
    check(net >= 0, "Discount exceeds fee", 422)
    aid = insert(
        db,
        "student_fee_assignments",
        **v,
        academic_year_id=db.year,
        base_amount=f["amount"],
        net_amount=net,
        assigned_by_user_id=db.user.user_id,
    )
    start, end = f["start_date"], f["end_date"]
    if f["frequency"] == "term":
        dates = [
            r["start_date"]
            for r in db.rows(
                "select start_date from sms.academic_terms where academic_year_id=:y order by start_date"
            )
        ]
    elif f["frequency"] in ("monthly", "quarterly"):
        dates = []
        for n in range(
            0,
            12 * (end.year - start.year) + end.month - start.month + 1,
            1 if f["frequency"] == "monthly" else 3,
        ):
            year, month = divmod(start.month + n - 1, 12)
            due = max(start, date(start.year + year, month + 1, f["due_day"]))
            if due <= end:
                dates.append(due)
    else:
        dates = [min(end, max(start, start.replace(day=f["due_day"])))]
    check(dates, "Configure terms or due dates first", 422)

    def split(amount, i):
        share, rem = divmod(int(amount * 100), len(dates))
        return Decimal(share + (i < rem)) / 100

    for i, d in enumerate(dates):
        total = split(net, i)
        discount = split(v["discount_amount"], i)
        iid = insert(
            db,
            "fee_invoices",
            branch_id=db.branch,
            student_id=sid,
            academic_year_id=db.year,
            invoice_number=number("INV"),
            due_date=d,
            subtotal_amount=total + discount,
            discount_amount=discount,
            total_amount=total,
            balance_amount=total,
            status="issued" if total else "paid",
        )
        insert(
            db,
            "fee_invoice_items",
            invoice_id=iid,
            fee_category_id=f["fee_category_id"],
            student_fee_assignment_id=aid,
            description=f["structure_name"],
            amount=total + discount,
            discount_amount=discount,
            line_total=total,
        )
        if total:
            journal(db, "invoice", iid, total, "receivable", "tuition")
    return aid


def balance(db, iid, amount):
    db.query(
        """update sms.fee_invoices set paid_amount=paid_amount+:amt,balance_amount=balance_amount-:amt,
 status=case when balance_amount=:amt then 'paid' when paid_amount+:amt=0 then 'issued' else 'partially_paid' end where id=:iid and branch_id=:b""",
        amt=amount,
        iid=iid,
    )


def transact(db, key, v):
    if key == "assignments":
        return assign(db, v)
    if key == "collection":
        inv = db.one(
            "select * from sms.fee_invoices where id=:id and branch_id=:b and academic_year_id=:y for update",
            id=v["invoice_id"],
        )
        check(
            0 < v["amount"] <= inv["balance_amount"]
            and inv["status"] not in ("void", "draft"),
            "Check the remaining balance",
            409,
        )
        pid = insert(
            db,
            "fee_payments",
            **v,
            branch_id=db.branch,
            student_id=inv["student_id"],
            receipt_number=number("REC"),
            collected_by_user_id=db.user.user_id,
            collection_key=(
                "gateway:" + v["transaction_reference"]
                if v["payment_method"] == "online_gateway"
                else "manual:" + v["transaction_reference"].casefold()
            ),
        )
        balance(db, inv["id"], v["amount"])
        journal(
            db,
            "payment",
            pid,
            v["amount"],
            "cash" if v["payment_method"] == "cash" else "bank",
            "receivable",
        )
        return pid
    if key in ("expenses", "refunds"):
        check(v["amount"] > 0, "Positive amount required", 422)
        if key == "refunds":
            # Serialize requests on the invoice because payments are append-only.
            pay = db.one(
                "select p.* from sms.fee_payments p join sms.fee_invoices i on i.id=p.invoice_id where p.id=:pid and p.branch_id=:b for update of i",
                pid=v["payment_id"],
            )
            reserved = db.scalar(
                "select coalesce(sum(amount),0) from sms.refund_reviews where payment_id=:pid and status='pending'",
                pid=pay["id"],
            )
            refunded = db.scalar(
                "select coalesce(sum(refund_amount),0) from sms.fee_refunds where payment_id=:pid and refund_status!='rejected'",
                pid=pay["id"],
            )
            check(
                v["amount"] + reserved + refunded <= pay["amount"],
                "Exceeds refundable amount",
                409,
            )
        return insert(
            db,
            "expenses" if key == "expenses" else "refund_reviews",
            **v,
            branch_id=db.branch,
            maker=db.user.user_id,
        )
    if key == "reconciliation":
        check(
            db.scalar(
                "select amount from sms.fee_payments where id=:id and branch_id=:b and payment_method!='cash'",
                id=v["payment_id"],
            )
            == v.pop("amount"),
            "Bank amount mismatch",
            422,
        )
    if key == "ledger":

        def account(k):
            return tuple(
                db.one(
                    "select code,name from sms.accounts where id=:id and branch_id=:b",
                    id=v[k],
                ).values()
            )

        ref = uuid4()
        journal(
            db,
            "adjustment",
            ref,
            v["amount"],
            account("debit"),
            account("credit"),
            v["narration"],
        )
        return ref
    if key in ("vendors", "accounts", "settings", "reconciliation"):
        return insert(
            db,
            {"settings": "financial_periods", "reconciliation": "bank_matches"}.get(
                key, key
            ),
            branch_id=db.branch,
            **v,
        )


def actions(db, key, w):
    if key == "invoices" and db.role("student", "parent"):
        from .gateway import enabled

        if enabled():
            return ["pdf", "checkout"]
    if key in ("invoices", "receipts"):
        return ["pdf"]
    if key in ("refunds", "expenses") and db.role("principal", "admin"):
        return ["pending:approve", "pending:reject"]
    return []


def transition(db, key, id, action):
    table = {"refunds": "refund_reviews", "expenses": "expenses"}[key]
    r = db.one(
        f"select * from sms.{table} where branch_id=:b and id=:id for update", id=id
    )
    check(r["maker"] != db.user.user_id, "Another authorized reviewer must decide")
    check(r["status"] == "pending", "Already reviewed", 409)
    db.query(
        f"update sms.{table} set status=:state,reviewer=:uid where id=:id",
        id=id,
        state="approved" if action == "approve" else "rejected",
    )
    if action == "reject":
        return
    if key == "expenses":
        journal(db, "adjustment", id, r["amount"], "expenses", "bank", r["category"])
    else:
        p = db.one(
            "select p.* from sms.fee_payments p join sms.fee_invoices i on i.id=p.invoice_id where p.id=:pid and p.branch_id=:b for update of i",
            pid=r["payment_id"],
        )
        rid = insert(
            db,
            "fee_refunds",
            payment_id=p["id"],
            invoice_id=p["invoice_id"],
            refund_number=number("RF"),
            refund_amount=r["amount"],
            reason=r["reason"],
            refund_status="processed",
            approved_by_user_id=db.user.user_id,
        )
        balance(db, p["invoice_id"], -r["amount"])
        journal(
            db,
            "refund",
            rid,
            r["amount"],
            "receivable",
            "cash" if p["payment_method"] == "cash" else "bank",
        )


def dashboard(db, sql, args):
    metrics = summary(db, sql, args)
    cte = (
        """with inv as ("""
        + sql
        + """), pay as (
 select p.*,i.class_name from sms.fee_payments p join inv i on i.id=p.invoice_id where p.payment_status='completed'),
 cost as (select * from sms.expenses where branch_id=:b and status='approved' and expense_date between coalesce(cast(:start as date),'-infinity') and coalesce(cast(:end as date),'infinity')) """
    )

    def series(s):
        return db.rows(cte + s, **args)

    metrics.update(
        series("""select (select count(*) from sms.refund_reviews r join pay p on p.id=r.payment_id where r.status='pending') pending_refunds,
 (select coalesce(sum(amount),0) from pay where date_trunc('month',payment_date)=date_trunc('month',now())) monthly_revenue,
 (select coalesce(sum(amount),0) from cost where date_trunc('month',expense_date)=date_trunc('month',now())) monthly_expenses""")[
            0
        ]
    )
    metrics["monthly_refunds"] = series(
        "select coalesce(sum(r.refund_amount),0) amount from sms.fee_refunds r join pay p on p.id=r.payment_id where r.refund_status='processed' and date_trunc('month',r.created_at)=date_trunc('month',now())"
    )[0]["amount"]
    metrics["net_cash_flow"] = (
        metrics["monthly_revenue"]
        - metrics["monthly_expenses"]
        - metrics["monthly_refunds"]
    )
    return (
        metrics,
        {
            "monthly_revenue_vs_expenses": series(
                """select label,sum(revenue) revenue,sum(expense) expense from (select to_char(payment_date,'YYYY-MM') label,amount revenue,0 expense from pay union all select to_char(expense_date,'YYYY-MM'),0,amount from cost) t group by 1 order by 1"""
            ),
            "collection_trend": series(
                "select payment_date::date label,sum(amount) collected from pay group by 1 order by 1"
            ),
            "by_class": series(
                "select class_name label,sum(amount) collected from pay group by 1"
            ),
            "payment_methods": series(
                "select payment_method label,sum(amount) collected from pay group by 1"
            ),
            "outstanding": series(
                "select class_name label,sum(balance_amount) outstanding from inv where status not in ('draft','void') group by 1"
            ),
            "expenses_by_category": series(
                "select category label,sum(amount) expenses from cost group by 1"
            ),
        },
        {
            "recent_transactions": series(
                "select receipt_number reference,payment_date::date AS day,amount from pay order by payment_date desc limit 5"
            ),
            "upcoming_deadlines": series(
                "select invoice_number reference,due_date AS day,balance_amount amount from inv where due_date>=current_date and balance_amount>0 and status not in ('draft','void') order by due_date limit 5"
            ),
        },
    )


register(
    "policy",
    "Integration settings",
    "select id,auto_assign,office_payroll from sms.operations_policy where branch_id=:b",
    "auto_assign:yes|no office_payroll:yes|no",
)


def enroll_fees(db, student, cls):
    if not db.allows("fees.manage", "fees") or not db.scalar(
        "select auto_assign from sms.operations_policy where branch_id=:b"
    ):
        return
    for row in db.rows(
        "select id from sms.fee_structures where branch_id=:b and academic_year_id=:y and class_id=:cls and is_active",
        cls=cls,
    ):
        record = assign(
            db,
            {
                "student_id": student,
                "fee_structure_id": row["id"],
                "discount_amount": Decimal(0),
                "concession_reason": "Admission",
            },
        )
        db.log("auto_assign", "student_fee_assignments", record)
