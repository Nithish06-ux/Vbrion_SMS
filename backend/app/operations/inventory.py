from .core import page, check, insert, options
from decimal import Decimal

options.update(
    stockitem="select id,item_name label from sms.inventory_items where branch_id=:b and is_active and deleted_at is null",
    supplier="select id,supplier_name label from sms.inventory_suppliers where is_active",
    purchase="select id,request_number label from sms.purchase_requests where branch_id=:b and status in ('ordered','partial')",
)
page(
    "inventory",
    "items",
    "Stock levels",
    "select id,item_code,item_name,category,unit_of_measure,quantity_on_hand,reorder_level,unit_price,storage_location from sms.inventory_items where branch_id=:b and deleted_at is null order by item_code",
    "item_code item_name category unit_of_measure reorder_level:number unit_price:money storage_location",
)
page(
    "inventory",
    "suppliers",
    "School suppliers",
    "select id,supplier_code,supplier_name,contact_person,phone from sms.inventory_suppliers where is_active order by supplier_name",
    "supplier_code supplier_name contact_person phone",
)
page(
    "inventory",
    "requests",
    "Purchase requests",
    "select p.id,p.request_number,i.item_name,p.quantity,p.received,p.unit_price,p.status from sms.purchase_requests p join sms.inventory_items i on i.id=p.item_id where p.branch_id=:b order by p.created_at desc",
    "request_number item_id:stockitem supplier_id:supplier quantity:number unit_price:money",
)
page(
    "inventory",
    "orders",
    "Purchase orders",
    "select id,po_number,order_date,total_amount,status from sms.inventory_purchase_orders where branch_id=:b order by created_at desc",
)
page(
    "inventory",
    "receipts",
    "Goods receipts",
    "select m.id,i.item_name,m.quantity_delta,m.reference_note,m.occurred_at from sms.inventory_stock_movements m join sms.inventory_items i on i.id=m.item_id where i.branch_id=:b and m.movement_type='receipt' order by m.occurred_at desc",
    "request:purchase quantity:number reference_note",
)
page(
    "inventory",
    "movements",
    "Stock history and issue",
    "select m.id,i.item_name,m.movement_type,m.quantity_delta,m.reference_note,m.occurred_at from sms.inventory_stock_movements m join sms.inventory_items i on i.id=m.item_id where i.branch_id=:b order by m.occurred_at desc",
    "item_id:stockitem quantity:number reference_note",
)
page(
    "inventory",
    "assets",
    "Asset allocations",
    "select a.id,a.asset_code,a.asset_name,a.serial_number,e.employee_code,a.status from sms.assets a join sms.employees e on e.id=a.employee_id where a.branch_id=:b and e.branch_id=:b order by a.created_at desc",
    "asset_code asset_name serial_number employee_id:employee purchase_cost:money",
)


def create(db, key, v):
    if key == "items":
        return insert(db, "inventory_items", branch_id=db.branch, **v)
    if key == "suppliers":
        return insert(db, "inventory_suppliers", **v)
    if key == "assets":
        return insert(
            db, "assets", branch_id=db.branch, created_by=db.user.user_id, **v
        )
    check(0 < v["quantity"] <= 1000000, "Positive quantity required", 422)
    if key == "requests":
        check(v["unit_price"] > 0, "Enter a unit price", 422)
        return insert(
            db,
            "purchase_requests",
            branch_id=db.branch,
            created_by=db.user.user_id,
            **v,
        )
    receipt = key == "receipts"
    if receipt:
        r = db.one(
            "select * from sms.purchase_requests where id=:id and branch_id=:b and status in ('ordered','partial') for update",
            id=v["request"],
        )
        total = r["received"] + v["quantity"]
        check(total <= r["quantity"], "Exceeds order", 409)
        status = "received" if total == r["quantity"] else "partial"
        db.query(
            "update sms.purchase_requests set status=:status,received=:n,updated_at=now() where id=:id",
            status=status,
            n=total,
            id=r["id"],
        )
        db.query(
            "update sms.inventory_purchase_orders set status=:status where branch_id=:b and id=:id",
            status=status,
            id=r["order_id"],
        )
    item = r["item_id"] if receipt else v["item_id"]
    delta = v["quantity"] if receipt else -v["quantity"]
    check(
        db.scalar(
            "update sms.inventory_items set quantity_on_hand=quantity_on_hand+:delta,updated_at=now() where id=:id and branch_id=:b and quantity_on_hand+:delta>=0 returning id",
            delta=delta,
            id=item,
        ),
        "Insufficient stock",
        409,
    )
    return insert(
        db,
        "inventory_stock_movements",
        item_id=item,
        quantity_delta=delta,
        reference_note=v["reference_note"],
        purchase_order_id=r["order_id"] if receipt else None,
        movement_type="receipt" if receipt else "issue",
        recorded_by_user_id=db.user.user_id,
    )


def actions(db, key, w):
    if (
        key == "requests"
        and db.role("principal", "admin")
        and db.allows("inventory.approve")
    ):
        return ["pending:approve", "pending:reject"]
    return ["allocated:return"] if key == "assets" and w else []


def transition(db, key, id, action):
    if key == "assets":
        check(
            db.scalar(
                "update sms.assets set status='returned',updated_at=now() where branch_id=:b and id=:id and status='allocated' returning id",
                id=id,
            ),
            "Already returned",
            409,
        )
        return
    r = db.one(
        "select * from sms.purchase_requests where branch_id=:b and id=:id and status='pending' for update",
        id=id,
    )
    check(r["created_by"] != db.user.user_id)
    order = None
    if action == "approve":
        order = insert(
            db,
            "inventory_purchase_orders",
            branch_id=db.branch,
            supplier_id=r["supplier_id"],
            po_number=r["request_number"],
            total_amount=Decimal(r["quantity"]) * r["unit_price"],
            status="ordered",
            created_by_user_id=db.user.user_id,
        )
    db.query(
        "update sms.purchase_requests set status=:status,order_id=:oid,updated_at=now() where id=:id",
        id=id,
        oid=order,
        status="ordered" if order else "rejected",
    )
