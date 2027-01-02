from datetime import date
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Query, Response, UploadFile
from pydantic import BaseModel
from starlette.convertors import StringConvertor, register_url_convertor

from app.academic.repository import School, check, school

from . import overview, finance, gateway, hr, payroll
from . import transport
from . import hostel
from . import library
from . import inventory
from . import gatepass
from . import communication
from .core import access, insert, options, registry, schema
from .reports import render


class Area(StringConvertor):
    regex = "finance|hr|payroll|operations|transport|hostel|library|inventory|gatepass|communication"


register_url_convertor("operations", Area())
school_scope = Depends(school)
router = APIRouter()
router.include_router(gatepass.router)
services = {
    "communication": communication,
    "gatepass": gatepass,
    "inventory": inventory,
    "library": library,
    "hostel": hostel,
    "transport": transport,
    "operations": overview,
    "finance": finance,
    "hr": hr,
    "payroll": payroll,
}


class Listing(BaseModel):
    rows: list[dict]
    fields: list[dict]
    total: int
    metrics: dict
    filters: dict
    actions: list[str]
    charts: dict
    activity: dict


def resolve(db, area, key):
    p = registry.get((area, key))
    check(p, "Unknown resource", 404)
    read, write = access(db, area, p)
    check(read)
    return p, write


@router.get("/{area:operations}/{key}", response_model=Listing)
def listing(
    area: str,
    key: str,
    db: School = school_scope,
    q: str = Query("", max_length=100),
    offset: int = Query(0, ge=0),
    limit: int = Query(25, ge=1, le=100),
    cls: UUID | None = None,
    sec: UUID | None = None,
    start: date | None = None,
    end: date | None = None,
    status: str = "",
):
    p, w = resolve(db, area, key)
    args = {"cls": cls, "sec": sec, "start": start, "end": end, "status": status}
    sql = p["sql"].format(
        scope=db.student_scope(),
        employee="e.user_id=:uid" if db.role("teacher") else "true",
    )
    source = (
        " from ("
        + sql
        + ") r where strpos(lower(cast(to_jsonb(r) as text)),lower(:search))>0"
    )
    activity = {}
    metrics, filters, charts = {}, {}, {}
    if area == "operations":
        metrics = overview.metrics(db)
    if area == "payroll" and key == "overview":
        metrics = payroll.dashboard(db)
    if area == "hr" and key == "overview":
        metrics = hr.dashboard(db)
    if area == "finance" and key == "overview":
        metrics, charts, activity = finance.dashboard(db, sql, args)
    if area == "finance" and "{scope}" in p["sql"] and not db.role("student", "parent"):
        filters = {
            k: db.rows(options[t]) for k, t in [("cls", "class"), ("sec", "section")]
        }
    args.update(search=q)
    return Listing(
        rows=db.rows(
            "select *" + source + " limit :lim offset :off",
            lim=limit,
            off=offset,
            **args,
        ),
        total=db.scalar("select count(*)" + source, **args),
        fields=schema(db, p["fields"]) if w else [],
        metrics=metrics,
        filters=filters,
        actions=services[area].actions(db, key, w)
        + (["edit"] if w and (area, key) in editable else []),
        charts=charts,
        activity=activity,
    )


@router.post("/{area:operations}/{key}")
def create(
    area: str, key: str, data: dict[str, str], db: School = school_scope
) -> dict[str, UUID]:
    p, w = resolve(db, area, key)
    check(w and p["fields"] and key != "documents")
    values = schema(db, p["fields"], data)
    record = services[area].create(db, key, values)
    check(record, "Unsupported operation", 422)
    db.log("create", area + "_" + key, record)
    return {"id": record}


@router.post("/{area:operations}/{key}/{id:uuid}/{action}")
def transition(
    area: str, key: str, id: UUID, action: str, db: School = school_scope
) -> dict[str, UUID]:
    _, w = resolve(db, area, key)
    service = services[area]
    check(any(a.endswith(":" + action) for a in service.actions(db, key, w)))
    service.transition(db, key, id, action)
    db.log(action, area + "_" + key, id)
    return {"id": id}


@router.get("/{area:operations}/{key}/export/{ext}")
def export(
    area: str,
    key: str,
    ext: Literal["pdf", "csv", "xlsx"],
    db: School = school_scope,
    record: UUID | None = None,
    q: str = Query("", max_length=100),
    cls: UUID | None = None,
    sec: UUID | None = None,
    start: date | None = None,
    end: date | None = None,
    status: str = "",
):
    p, w = resolve(db, area, key)
    sql = p["sql"].format(
        scope=db.student_scope(),
        employee="e.user_id=:uid" if db.role("teacher") else "true",
    )
    if record:
        check("pdf" in services[area].actions(db, key, w))
    rows = db.rows(
        "select * from ("
        + sql
        + ") r where strpos(lower(cast(to_jsonb(r) as text)),lower(:search))>0"
        + (" and r.id=:record" if record else "")
        + " limit 5001",
        record=record,
        search=q,
        cls=cls,
        sec=sec,
        start=start,
        end=end,
        status=status,
    )
    if record and rows and ext == "pdf":
        from .reports import detail

        return detail(db, key, record, rows[0])
    db.log("export", area + "_" + key, record, format=ext)
    return render(db, p["name"], rows, ext)


employee_field = Form()


@router.post("/hr/documents/upload")
def upload(
    employee_id: UUID = employee_field,
    title: str = Form(min_length=1, max_length=120),
    content: UploadFile = None,
    db: School = school_scope,
) -> dict[str, UUID]:
    check(resolve(db, "hr", "documents")[1])
    db.one(
        "select id from sms.employees where branch_id=:b and id=:id and deleted_at is null",
        id=employee_id,
    )
    check(content and content.content_type == "application/pdf", "PDF required", 422)
    data = content.file.read(5000001)
    check(
        data.startswith(b"%PDF-")
        and len(data) <= 5000000
        and data.rstrip().endswith(b"%%EOF"),
        "Invalid PDF or file exceeds 5 MB",
        422,
    )
    record = insert(
        db,
        "employee_documents",
        employee_id=employee_id,
        branch_id=db.branch,
        title=title,
        content=data,
    )
    db.log("upload", "employee_documents", record)
    return {"id": record}


@router.get("/hr/documents/{record}/download")
def document(record: UUID, db: School = school_scope):
    check(resolve(db, "hr", "documents")[1])
    row = db.one(
        "select content from sms.employee_documents where branch_id=:b and id=:id",
        id=record,
    )
    db.log("download", "employee_documents", record)
    return Response(
        bytes(row["content"]),
        media_type="application/pdf",
        headers={
            "Cache-Control": "private, no-store",
            "Content-Disposition": 'attachment; filename="employee.pdf"',
            "X-Content-Type-Options": "nosniff",
        },
    )


router.include_router(gateway.router)

# Only mutable setup records can be edited. Transaction history stays append-only.
editable = {
    ("finance", "categories"): ("fee_categories", False),
    ("finance", "structures"): ("fee_structures", True),
    ("hr", "departments"): ("departments", True),
    ("hr", "employees"): ("employees", True),
    ("hr", "shifts"): ("work_shifts", True),
    ("hr", "settings"): ("leave_types", False),
    ("payroll", "components"): ("salary_components", False),
}


@router.put("/{area:operations}/{key}/{id:uuid}")
def update(
    area: str, key: str, id: UUID, data: dict[str, str], db: School = school_scope
) -> dict[str, UUID]:
    p, w = resolve(db, area, key)
    check(w and (area, key) in editable)
    table, branch = editable[area, key]
    scope = "id=:id" + (" and branch_id=:b" if branch else "")
    db.one(f"select id from sms.{table} where {scope} for update", id=id)
    v = schema(db, p["fields"], data)
    if key == "structures":
        check(
            1 <= v["due_day"] <= 28 and v["amount"] > 0, "Check amount and due day", 422
        )
        check(
            not db.scalar(
                "select 1 from sms.student_fee_assignments where fee_structure_id=:id",
                id=id,
            ),
            "Create a new structure for future assignments",
            409,
        )
        scope += " and academic_year_id=:y"
    if key == "components":
        check(
            not db.scalar(
                "select 1 from sms.employee_salary_items where salary_component_id=:id",
                id=id,
            ),
            "Create a new component for future revisions",
            409,
        )
    if key == "settings":
        v["is_paid"] = v["is_paid"] == "yes"
    if key == "shifts":
        check(v["start_time"] < v["end_time"], "Check shift times", 422)
    if key == "employees":
        v["designation"] = db.scalar(
            "select name from sms.designations where branch_id=:b and id=:d",
            d=v["designation"],
        )
        scope += " and deleted_at is null"
    assignments = ",".join(k + "=:" + k for k in v)
    check(
        db.scalar(
            f"update sms.{table} set {assignments} where {scope} returning id",
            id=id,
            **v,
        ),
        "Record unavailable",
        404,
    )
    db.log("edit", table, id)
    return {"id": id}
