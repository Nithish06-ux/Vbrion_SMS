from datetime import date
from psycopg.types.json import Jsonb
from .core import page, insert, options, check

options.update(
    bus="select id,registration_number label from sms.transport_vehicles where branch_id=:b and status='active' and deleted_at is null",
    route="select id,route_name label from sms.transport_routes where branch_id=:b and is_active",
    stop="select s.id,concat(r.route_code,' / ',s.stop_name) label from sms.transport_stops s join sms.transport_routes r on r.id=s.route_id where r.branch_id=:b and r.is_active",
)
page(
    "transport",
    "vehicles",
    "Vehicle directory",
    "select id,registration_number,vehicle_type,seating_capacity,insurance_expiry,fitness_expiry,permit_expiry,status from sms.transport_vehicles where branch_id=:b and deleted_at is null order by registration_number",
    "registration_number vehicle_type:bus|van|minibus|car|ev_shuttle seating_capacity:number driver_employee_id:employee licence_number licence_expiry:date registration_expiry:date insurance_expiry:date fitness_expiry:date permit_expiry:date",
)
page(
    "transport",
    "routes",
    "Routes",
    "select id,route_code,route_name,start_point,end_point,monthly_fee from sms.transport_routes where branch_id=:b order by route_code",
    "route_code route_name start_point end_point vehicle_id:bus monthly_fee:money",
)
page(
    "transport",
    "stops",
    "Route stops",
    "select s.id,r.route_name,s.stop_name,s.stop_order,s.morning_pickup_time,s.afternoon_drop_time from sms.transport_stops s join sms.transport_routes r on r.id=s.route_id where r.branch_id=:b order by r.route_code,s.stop_order",
    "route_id:route stop_name stop_order:number morning_pickup_time:time afternoon_drop_time:time",
)
page(
    "transport",
    "allocations",
    "Student allocations",
    "select a.id,s.admission_number,r.route_name,a.monthly_fee,a.effective_from,case when a.is_active then 'active' else 'ended' end status from sms.student_transport_assignments a join sms.students s on s.id=a.student_id join sms.transport_routes r on r.id=a.route_id where r.branch_id=:b and s.branch_id=:b and a.academic_year_id=:y order by a.created_at desc",
    "student_id:student route_id:route boarding_stop_id:stop drop_stop_id:stop",
)
page(
    "transport",
    "trips",
    "Daily trips",
    "select t.id,r.route_name,t.trip_date,t.trip_direction,t.status from sms.transport_trips t join sms.transport_routes r on r.id=t.route_id where r.branch_id=:b order by t.trip_date desc",
    "route_id:route trip_date:date trip_direction:pickup|drop|special",
)
page(
    "transport",
    "maintenance",
    "Vehicle maintenance",
    "select m.id,v.registration_number,m.maintenance_date,m.maintenance_type,m.cost,m.next_due_date from sms.vehicle_maintenance_logs m join sms.transport_vehicles v on v.id=m.vehicle_id where v.branch_id=:b order by m.maintenance_date desc",
    "vehicle_id:bus maintenance_date:date maintenance_type cost:money next_due_date:date",
)


def create(db, key, v):
    if key == "vehicles":
        check(
            v["seating_capacity"] > 0
            and all(x >= date.today() for k, x in v.items() if k.endswith("_expiry")),
            "Invalid capacity or expired documents",
            422,
        )
        docs = {
            k: str(v.pop(k))
            for k in ("licence_number", "licence_expiry", "registration_expiry")
        }
        return insert(
            db,
            "transport_vehicles",
            branch_id=db.branch,
            documents_json=Jsonb(docs),
            **v,
        )
    if key == "routes":
        return insert(db, "transport_routes", branch_id=db.branch, **v)
    if key == "maintenance":
        check(v["next_due_date"] >= v["maintenance_date"], "Invalid service date", 422)
        return insert(
            db, "vehicle_maintenance_logs", recorded_by_user_id=db.user.user_id, **v
        )
    if key == "stops":
        check(v["stop_order"] > 0, "Positive sequence required", 422)
        return insert(db, "transport_stops", **v)
    r = db.one(
        """select r.vehicle_id,r.monthly_fee,b.seating_capacity,b.driver_employee_id from sms.transport_routes r join sms.transport_vehicles b on b.id=r.vehicle_id join sms.employees e on e.id=b.driver_employee_id where r.id=:rid and r.branch_id=:b and b.branch_id=:b and e.branch_id=:b and e.employment_status='active' and e.deleted_at is null and b.status='active' and b.deleted_at is null and r.is_active and b.insurance_expiry>=:day and b.permit_expiry>=:day and b.fitness_expiry>=:day and cast(b.documents_json->>'licence_expiry' as date)>=:day and cast(b.documents_json->>'registration_expiry' as date)>=:day for update of b""",
        rid=v["route_id"],
        day=v.get("trip_date", date.today()),
    )
    if key == "trips":
        return insert(
            db,
            "transport_trips",
            vehicle_id=r["vehicle_id"],
            driver_employee_id=r["driver_employee_id"],
            **v,
        )
    for stop in ("boarding_stop_id", "drop_stop_id"):
        check(
            db.scalar(
                "select 1 from sms.transport_stops where id=:sid and route_id=:rid",
                sid=v[stop],
                rid=v["route_id"],
            ),
            "Stop outside route",
            422,
        )
    check(
        db.scalar(
            "select count(*) from sms.student_transport_assignments a join sms.transport_routes r on r.id=a.route_id where r.vehicle_id=:vid and a.academic_year_id=:y and a.is_active",
            vid=r["vehicle_id"],
        )
        < r["seating_capacity"],
        "Vehicle full",
        409,
    )
    return insert(
        db,
        "student_transport_assignments",
        academic_year_id=db.year,
        monthly_fee=r["monthly_fee"],
        effective_from=date.today(),
        **v,
    )


def actions(db, key, w):
    return (
        {
            "allocations": ["active:end"],
            "trips": ["scheduled:start", "in_progress:finish"],
        }.get(key, [])
        if w
        else []
    )


def transition(db, key, id, action):
    if action == "end":
        sql = "update sms.student_transport_assignments set effective_to=current_date,is_active=false where academic_year_id=:y and is_active"
    else:
        sql = {
            "start": "update sms.transport_trips set status='in_progress',started_at=now() where status='scheduled'",
            "finish": "update sms.transport_trips set status='completed',completed_at=now() where status='in_progress'",
        }[action]
    check(
        db.scalar(
            sql
            + " and id=:id and route_id in (select id from sms.transport_routes where branch_id=:b) returning id",
            id=id,
        ),
        "Invalid transition",
        409,
    )
