from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from reportlab.graphics.barcode.qrencoder import QRCode
from app.academic.repository import School, school
from .core import page, check, insert, permitted

router = APIRouter()
page(
    "gatepass",
    "visitors",
    "Visitor check-in",
    "select id,visitor_name,organization,purpose,created_at,checked_out,status from sms.visitors where branch_id=:b order by created_at desc",
    "visitor_name organization purpose host_id:employee",
)
page(
    "gatepass",
    "passes",
    "Student gate passes",
    "select p.id,s.admission_number,p.reason,p.created_at,p.expires_at,p.departed_at,p.returned_at,p.status from sms.gate_passes p join sms.students s on s.id=p.student_id where p.branch_id=:b and s.branch_id=:b and p.academic_year_id=:y order by p.created_at desc",
    "student_id:student reason",
)
page(
    "gatepass",
    "logs",
    "Verification history",
    "select id,created_at,accepted from sms.gate_entry_logs where branch_id=:b order by created_at desc",
)


def create(db, key, v):
    if key == "visitors":
        return insert(
            db, "visitors", branch_id=db.branch, created_by=db.user.user_id, **v
        )
    return insert(
        db,
        "gate_passes",
        branch_id=db.branch,
        created_by=db.user.user_id,
        academic_year_id=db.year,
        **v,
    )


def actions(db, key, w):
    if key == "visitors" and w:
        return ["inside:leave"]
    if key != "passes":
        return []
    return (
        ["pending:approve", "pending:reject"] if db.allows("gatepass.approve") else []
    ) + (
        ["approved:qr", "outside:return"] if w and db.allows("gatepass.verify") else []
    )


def transition(db, key, id, action):
    if action == "leave":
        sql = "update sms.visitors set status='left',checked_out=now() where status='inside'"
    elif action == "return":
        sql = "update sms.gate_passes set status='returned',returned_at=now() where status='outside' and academic_year_id=:y"
    else:
        check(action in ("approve", "reject"))
        check(
            db.scalar(
                "select 1 from sms.gate_passes where id=:id and branch_id=:b and created_by<>:uid",
                id=id,
            )
        )
        sql = "update sms.gate_passes set status=:result,approved_by=:uid,approved_at=now(),expires_at=now()+interval '30 minutes' where status='pending' and academic_year_id=:y"
    check(
        db.scalar(
            sql + " and id=:id and branch_id=:b returning id",
            id=id,
            result="approved" if action == "approve" else "rejected",
        ),
        "Invalid transition",
        409,
    )


class Scan(BaseModel):
    token: str = Field(min_length=1, max_length=128)


scope = Depends(school)


def authorize(db):
    check(
        permitted(db, "gatepass")
        and db.allows("gatepass.verify")
        and db.allows("gatepass.manage")
    )


@router.post("/gatepass/token/{id}")
def issue(id: UUID, db: School = scope) -> dict:
    authorize(db)
    token = token_urlsafe(32)
    check(
        db.scalar(
            """update sms.gate_passes set token_hash=:digest where id=:id and status='approved' and branch_id=:b and academic_year_id=:y and expires_at>now() returning id""",
            id=id,
            digest=sha256(token.encode()).hexdigest(),
        ),
        "Pass unavailable",
        409,
    )
    db.log("issue", "gate_passes", id)
    qr = QRCode(4, 1)
    qr.addData(token)
    qr.make()
    return {"token": token, "matrix": qr.modules}


@router.post("/gatepass/scan/verify")
def verify(scan: Scan, db: School = scope) -> dict[str, bool]:
    authorize(db)
    pid = db.scalar(
        """update sms.gate_passes set status='outside',token_hash=null,departed_at=now() where branch_id=:b and academic_year_id=:y and status='approved' and expires_at>now() and token_hash=:digest returning id""",
        digest=sha256(scan.token.encode()).hexdigest(),
    )
    insert(
        db,
        "gate_entry_logs",
        branch_id=db.branch,
        created_by=db.user.user_id,
        pass_id=pid,
        accepted=bool(pid),
    )
    return {"accepted": bool(pid)}
