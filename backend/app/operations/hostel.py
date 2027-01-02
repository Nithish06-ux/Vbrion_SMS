from .core import page, insert, options, check
from datetime import date

options.update(
    hostel="select id,hostel_name label from sms.hostels where branch_id=:b and is_active",
    room="select r.id,concat(h.hostel_name,' / ',r.room_number) label from sms.hostel_rooms r join sms.hostels h on h.id=r.hostel_id where h.branch_id=:b and h.is_active and r.status='available'",
    resident="select a.id,concat(s.admission_number,' / ',s.first_name) label from sms.hostel_allocations a join sms.hostels h on h.id=a.hostel_id join sms.students s on s.id=a.student_id where s.branch_id=:b and h.branch_id=:b and a.academic_year_id=:y and a.status='active'",
)
page(
    "hostel",
    "buildings",
    "Hostel buildings",
    "select id,hostel_code,hostel_name,hostel_type,address,total_capacity from sms.hostels where branch_id=:b order by hostel_code",
    "hostel_code hostel_name hostel_type:boys|girls|co_ed|staff address total_capacity:number warden_employee_id:employee",
)
page(
    "hostel",
    "rooms",
    "Rooms",
    "select r.id,h.hostel_name,r.floor,r.room_number,r.capacity,r.monthly_fee,r.status from sms.hostel_rooms r join sms.hostels h on h.id=r.hostel_id where h.branch_id=:b order by h.hostel_code,r.room_number",
    "hostel_id:hostel room_number floor:number room_type:single|double|triple|dormitory capacity:number monthly_fee:money",
)
page(
    "hostel",
    "beds",
    "Bed availability",
    """select h.hostel_name,r.room_number,n.bed,case when r.status in ('maintenance','inactive') then 'maintenance' when a.id is null then 'available' else 'occupied' end status from sms.hostel_rooms r join sms.hostels h on h.id=r.hostel_id cross join lateral generate_series(1,r.capacity) n(bed) left join sms.hostel_allocations a on a.room_id=r.id and a.bed_number=cast(n.bed as text) and a.status='active' where h.branch_id=:b order by h.hostel_code,r.room_number,n.bed""",
)
page(
    "hostel",
    "allocations",
    "Hostel allocations",
    "select a.id,s.admission_number,h.hostel_name,r.room_number,a.bed_number,a.check_in_date,a.check_out_date,a.monthly_fee,a.status from sms.hostel_allocations a join sms.students s on s.id=a.student_id join sms.hostels h on h.id=a.hostel_id join sms.hostel_rooms r on r.id=a.room_id where h.branch_id=:b and s.branch_id=:b and a.academic_year_id=:y order by a.created_at desc",
    "student_id:student room_id:room bed_number:number",
)
page(
    "hostel",
    "attendance",
    "Hostel attendance",
    "select a.id,s.admission_number,a.attendance_date,a.check_type,a.status from sms.hostel_attendance a join sms.hostels h on h.id=a.hostel_id join sms.students s on s.id=a.student_id join sms.academic_years y on y.id=:y where h.branch_id=:b and s.branch_id=:b and a.attendance_date between y.start_date and y.end_date order by a.attendance_date desc",
    "allocation:resident check_type:morning|evening|night_roll_call status:present|absent|leave|late_entry",
)


def create(db, key, v):
    if key == "buildings":
        check(0 < v["total_capacity"] <= 100000, "Invalid capacity", 422)
        return insert(db, "hostels", branch_id=db.branch, **v)
    if key == "rooms":
        capacity = db.one(
            "select total_capacity from sms.hostels where id=:id and branch_id=:b for update",
            id=v["hostel_id"],
        )["total_capacity"]
        used = db.scalar(
            "select coalesce(sum(capacity),0) from sms.hostel_rooms where hostel_id=:id",
            id=v["hostel_id"],
        )
        check(
            0 < v["capacity"] <= min(500, capacity - used),
            "Check remaining building capacity",
            409,
        )
        return insert(db, "hostel_rooms", **v)
    if key == "attendance":
        a = db.one(
            "select hostel_id,student_id from sms.hostel_allocations where id=:id and status='active' and academic_year_id=:y for update",
            id=v.pop("allocation"),
        )
        return insert(
            db,
            "hostel_attendance",
            **a,
            **v,
            attendance_date=date.today(),
            recorded_by_user_id=db.user.user_id,
        )
    db.one(
        "select id from sms.students where id=:sid and branch_id=:b for update",
        sid=v["student_id"],
    )
    r = db.one(
        "select hostel_id,capacity,monthly_fee from sms.hostel_rooms where id=:rid and status='available' for update",
        rid=v["room_id"],
    )
    check(1 <= v["bed_number"] <= r["capacity"], "Unknown bed", 422)
    check(
        not db.scalar(
            "select 1 from sms.hostel_allocations where student_id=:sid and status='active'",
            sid=v["student_id"],
        ),
        "Already checked in",
        409,
    )
    v["bed_number"] = str(v["bed_number"])
    return insert(
        db,
        "hostel_allocations",
        **v,
        hostel_id=r["hostel_id"],
        monthly_fee=r["monthly_fee"],
        academic_year_id=db.year,
        check_in_date=date.today(),
        allocated_by_user_id=db.user.user_id,
    )


def actions(db, key, w):
    return ["active:depart"] if w and key == "allocations" else []


def transition(db, key, id, action):
    check(
        db.scalar(
            "update sms.hostel_allocations set status='checked_out',check_out_date=current_date where id=:id and status='active' and academic_year_id=:y and hostel_id in (select id from sms.hostels where branch_id=:b) returning id",
            id=id,
        ),
        "Not active",
        409,
    )
