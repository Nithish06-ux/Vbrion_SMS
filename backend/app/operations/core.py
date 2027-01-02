from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation
from uuid import UUID

from fastapi import HTTPException

from app.academic.repository import check

registry = {}
campus = {
    "transport": "Transport",
    "hostel": "Hostel",
    "library": "Library",
    "inventory": "Inventory",
    "gatepass": "Gate pass",
    "communication": "Communication",
}


def permitted(db, area):
    return (
        db.role("admin", "office", "principal")
        and area in db.user.enabled_modules
        and db.allows(area + ".read")
    )


def page(
    area, key, title, sql, fields="", *, personal=False, approve=False, ledger=False
):
    registry[area, key] = {
        "key": key,
        "name": title,
        "sql": sql,
        "fields": fields,
        "personal": personal,
        "approve": approve,
        "ledger": ledger,
    }


def access(db, area, p):
    if area == "operations":
        return any(permitted(db, a) for a in campus), False
    if area in campus:
        read = permitted(db, area)
        return read, read and db.allows(area + ".manage")
    module = "fees" if area == "finance" else area
    own = p["personal"] and area != "finance" and db.role("teacher")
    read = module in db.user.enabled_modules and (own or db.allows(module + ".read"))
    if p["key"] == "policy":
        read = read and db.role("admin") and db.allows("payroll.manage", "payroll")
    if (
        area == "payroll"
        and db.role("office")
        and db.allows("ledger.post")
        and module in db.user.enabled_modules
    ):
        if not hasattr(db, "office_payroll"):
            db.office_payroll = bool(
                db.scalar(
                    "select office_payroll from sms.operations_policy where branch_id=:b"
                )
            )
        if db.office_payroll and p["key"] in (
            "overview",
            "processing",
            "disbursement",
            "preview",
            "reports",
        ):
            return True, True
    if area == "finance":
        read = read and (p["personal"] or db.role("admin", "office", "principal"))
    if area == "hr" and p["key"] in (
        "profiles",
        "documents",
        "onboarding",
        "recruitment",
        "separation",
    ):
        read = read and db.allows("hr.manage")
    if p["ledger"]:
        read = read and db.allows("ledger.read")
    write = (
        read
        and db.allows(module + ".manage")
        and (not p["ledger"] or db.allows("ledger.post"))
    )
    return read, write or bool(
        read and own and area == "hr" and p["key"] in ("leave", "corrections")
    )


def links(db):
    return [
        {
            "key": a + "_" + k,
            "area": a,
            "route": k,
            "name": p["name"],
            "group": {
                **campus,
                "operations": "School operations",
                "finance": "Finance",
                "hr": "Human resources",
                "payroll": "Payroll",
            }[a],
            "write": w,
        }
        for (a, k), p in registry.items()
        for r, w in [access(db, a, p)]
        if r
    ]


options = {
    "class": "select id,class_name label from sms.classes where branch_id=:b and is_active and deleted_at is null",
    "section": "select id,section_name label from sms.sections where branch_id=:b and academic_year_id=:y and is_active",
    "category": "select id,category_name label from sms.fee_categories where is_active",
}


def schema(db, spec, data=None):
    fields = []
    for item in spec.split():
        k, _, t = item.partition(":")
        t = t or "text"
        opts = None
        if t in options:
            opts = db.rows(
                options[t]
                + (
                    " and user_id=:uid"
                    if t == "employee" and db.role("teacher")
                    else ""
                )
                + " order by 2"
            )
        elif "|" in t:
            opts = [{"id": x, "label": x.replace("_", " ")} for x in t.split("|")]
        fields.append(
            {"key": k, "type": "select" if opts != None else t, "options": opts}
        )
    if data is None:
        return fields
    check(set(data) == {f["key"] for f in fields}, "Check required fields", 422)
    for f in fields:
        k, t = f["key"], f["type"]
        v = str(data[k]).strip()
        check(v and len(v) <= 200, "Invalid " + k, 422)
        try:
            if t == "select":
                check(any(str(o["id"]) == v for o in f["options"]), "Invalid " + k, 422)
                if item_type(spec, k) in options:
                    v = UUID(v)
            elif t == "money":
                v = Decimal(v)
                check(
                    v.is_finite() and 0 <= v < 10**10 and v.as_tuple().exponent >= -2,
                    "Invalid amount",
                    422,
                )
            elif t == "number":
                v = int(v)
            elif t == "date":
                v = date.fromisoformat(v)
            elif t == "time":
                v = time.fromisoformat(v)
            elif t == "datetime-local":
                v = datetime.fromisoformat(v)
        except (ValueError, InvalidOperation):
            raise HTTPException(422, "Invalid " + k)
        data[k] = v
    return data


def item_type(spec, k):
    return next(x.partition(":")[2] for x in spec.split() if x.partition(":")[0] == k)


def insert(db, table, **values):
    keys = ",".join(values)
    binds = ",".join(":" + k for k in values)
    return db.scalar(
        f"insert into sms.{table}(tenant_id,{keys}) values(:tid,{binds}) returning id",
        **values,
    )
