from test_operations import create, act
from uuid import uuid4
from test_academic import login
from test_operations import read


def test_overview():
    client, _ = login("admin")
    assert "riders" in read(client, "operations/overview")["metrics"]
    assert login("student")[0].get("/api/v1/operations/overview").status_code == 403


def pick(c, path, key):
    return next(
        f["options"][0]["id"] for f in read(c, path)["fields"] if f["key"] == key
    )


def test_transport():
    c, _ = login("admin")
    ref = uuid4().hex[:8]
    day = "2040-01-01"
    bus = create(
        c,
        "transport/vehicles",
        registration_number=ref,
        vehicle_type="bus",
        seating_capacity=1,
        driver_employee_id=pick(c, "transport/vehicles", "driver_employee_id"),
        licence_number=ref,
        licence_expiry=day,
        registration_expiry=day,
        insurance_expiry=day,
        fitness_expiry=day,
        permit_expiry=day,
    )
    route = create(
        c,
        "transport/routes",
        route_code=ref,
        route_name=ref,
        start_point="Park",
        end_point="School",
        vehicle_id=bus,
        monthly_fee=100,
    )
    stop = create(
        c,
        "transport/stops",
        route_id=route,
        stop_name="Park",
        stop_order=1,
        morning_pickup_time="08:00",
        afternoon_drop_time="16:00",
    )
    trip = create(
        c,
        "transport/trips",
        route_id=route,
        trip_date="2030-01-01",
        trip_direction="pickup",
    )
    act(c, "transport/trips", trip, "start")
    act(c, "transport/trips", trip, "finish")
    assert stop


def test_hostel():
    c, _ = login("admin")
    ref = uuid4().hex[:8]
    h = create(
        c,
        "hostel/buildings",
        hostel_code=ref,
        hostel_name=ref,
        hostel_type="co_ed",
        address="QA",
        total_capacity=2,
        warden_employee_id=pick(c, "hostel/buildings", "warden_employee_id"),
    )
    room = create(
        c,
        "hostel/rooms",
        hostel_id=h,
        room_number="1",
        floor=1,
        room_type="double",
        capacity=2,
        monthly_fee=200,
    )
    assert read(c, "hostel/beds", q=ref)["total"] == 2
    data = dict(
        room_id=room,
        student_id=pick(c, "hostel/allocations", "student_id"),
        bed_number="1",
    )
    a = create(c, "hostel/allocations", **data)
    assert c.post("/api/v1/hostel/allocations", json=data).status_code == 409
    act(c, "hostel/allocations", a, "depart")


def test_library():
    c, _ = login("admin")
    ref = uuid4().hex[:10]
    book = create(
        c,
        "library/books",
        isbn=ref,
        title=ref,
        author="QA",
        publisher="QA",
        category="History",
        shelf_location="H",
    )
    copy = create(
        c,
        "library/copies",
        book_id=book,
        accession_number=ref,
        barcode=ref,
        purchase_price=100,
        acquired_date="2026-01-01",
    )
    members = read(c, "library/members")["rows"]
    member = (
        members[0]["id"]
        if members
        else create(
            c,
            "library/members",
            student_id=pick(c, "library/members", "student_id"),
            membership_number=ref,
            issue_limit=2,
            loan_days=14,
            daily_fine=1,
        )
    )
    loan = create(c, "library/loans", member_id=member, copy_id=copy)
    assert (
        c.post(
            "/api/v1/library/loans", json=dict(member_id=member, copy_id=copy)
        ).status_code
        == 422
    )
    act(c, "library/loans", loan, "renew")
    act(c, "library/loans", loan, "return")
    act(c, "library/loans", loan, "return", 404)
