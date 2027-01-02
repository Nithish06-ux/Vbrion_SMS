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
