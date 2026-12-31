"""Test-mode orders only. Browser callbacks never post money."""

import hmac
import json
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request

from app.academic.repository import School, check, school
from app.api.v1.deps import Principal, tenant_conn
from app.core.config import get_settings

from .core import insert
from .finance import transact

school_scope = Depends(school)
router = APIRouter(prefix="/finance/razorpay")


def enabled():
    cfg = get_settings()
    return bool(
        cfg.razorpay_key_id.startswith("rzp_test_")
        and cfg.razorpay_key_secret
        and cfg.razorpay_webhook_secret
        and cfg.environment in ("development", "test")
    )


@router.post("/orders/{invoice}")
def order(invoice: UUID, db: School = school_scope) -> dict:
    check(enabled() and db.allows("fees.read", "fees") and db.role("student", "parent"))
    inv = db.one(
        """select i.* from sms.fee_invoices i join sms.students s on s.id=i.student_id where i.id=:id and i.branch_id=:b and i.academic_year_id=:y and """
        + db.student_scope(),
        id=invoice,
    )
    check(
        inv["balance_amount"] > 0 and inv["status"] not in ("void", "draft"),
        "Invoice unavailable",
        409,
    )
    cfg = get_settings()
    amount = int(inv["balance_amount"] * 100)
    try:
        response = httpx.post(
            "https://api.razorpay.com/v1/orders",
            json={"amount": amount, "currency": "INR", "receipt": str(invoice)},
            auth=(cfg.razorpay_key_id, cfg.razorpay_key_secret),
            timeout=10,
        )
        response.raise_for_status()
        code = response.json()["id"]
    except (httpx.HTTPError, KeyError, ValueError):
        raise HTTPException(502, "Sandbox order unavailable") from None
    id = insert(
        db,
        "gateway_orders",
        branch_id=db.branch,
        order_code=code,
        invoice_id=invoice,
        amount=inv["balance_amount"],
        requested_by=db.user.user_id,
    )
    db.log("order", "gateway_orders", id)
    return {
        "order_id": code,
        "key": cfg.razorpay_key_id,
        "amount": amount,
        "currency": "INR",
    }


@router.post("/hook/{tenant}")
async def webhook(tenant: UUID, request: Request) -> dict:
    check(enabled())
    body = await request.body()
    check(len(body) <= 1000000, "Payload too large", 413)
    expected = hmac.new(
        get_settings().razorpay_webhook_secret.encode(), body, "sha256"
    ).hexdigest()
    check(
        hmac.compare_digest(
            expected.encode(), request.headers.get("x-razorpay-signature", "").encode()
        )
    )
    try:
        event = json.loads(body)
        if event["event"] != "payment.captured":
            return {"ignored": True}
        payment = event["payload"]["payment"]["entity"]
        code = payment["order_id"]
        ref = payment["id"]
        check(
            isinstance(code, str)
            and isinstance(ref, str)
            and ref.startswith("pay_")
            and payment["currency"] == "INR"
            and payment["status"] == "captured"
        )
    except (KeyError, TypeError, ValueError):
        raise HTTPException(422, "Invalid event")
    with tenant_conn(tenant) as conn:
        actor = Principal(UUID(int=0), tenant, "Razorpay sandbox", None, False)
        db = School(conn, actor, None, None)
        row = db.one(
            """select o.*,i.academic_year_id from sms.gateway_orders o join sms.fee_invoices i on i.id=o.invoice_id and i.branch_id=o.branch_id join sms.tenant_modules m on m.tenant_id=o.tenant_id where o.order_code=:code and m.module_code='fees' and m.is_enabled and coalesce(m.config->>'school_disabled','false')='false' for update of i""",
            code=code,
        )
        check(
            payment.get("amount") == row["amount"] * 100, "Order amount mismatch", 409
        )
        actor.user_id = row["requested_by"]
        db.branch = row["branch_id"]
        db.year = row["academic_year_id"]
        if db.scalar(
            "select 1 from sms.fee_payments where collection_key=:ref",
            ref="gateway:" + ref,
        ):
            return {"duplicate": True}
        record = transact(
            db,
            "collection",
            {
                "invoice_id": row["invoice_id"],
                "payment_method": "online_gateway",
                "transaction_reference": ref,
                "amount": row["amount"],
            },
        )
        db.log("gateway_capture", "fee_payments", record)
        return {"recorded": True}
