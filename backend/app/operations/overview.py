from .core import page, permitted

page(
    "operations",
    "overview",
    "Operations overview",
    "select b.branch_name,y.year_name from sms.branches b cross join sms.academic_years y where b.id=:b and y.id=:y",
)


def actions(db, key, w):
    return []


def metrics(db):
    queries = {
        "transport": {
            "active_vehicles": "transport_vehicles where branch_id=:b and status='active' and deleted_at is null",
            "riders": "student_transport_assignments a join sms.transport_routes r on r.id=a.route_id where r.branch_id=:b and a.academic_year_id=:y and a.is_active",
        },
        "hostel": {
            "residents": "hostel_allocations a join sms.hostels h on h.id=a.hostel_id where h.branch_id=:b and a.academic_year_id=:y and a.status='active'"
        },
        "library": {
            "issued": "library_loans l join sms.library_book_copies c on c.id=l.copy_id join sms.library_books b on b.id=c.book_id where b.branch_id=:b and l.returned_at is null and l.status in ('issued','overdue')"
        },
        "inventory": {
            "low_stock": "inventory_items where branch_id=:b and is_active and deleted_at is null and quantity_on_hand<=reorder_level"
        },
    }
    queries["library"]["overdue"] = (
        queries["library"]["issued"] + " and l.due_date<current_date"
    )
    return {
        label: db.scalar("select count(*) from sms." + sql)
        for area, items in queries.items()
        if permitted(db, area)
        for label, sql in items.items()
    }
