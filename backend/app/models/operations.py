"""Phase 4 SQLAlchemy models: Library, transport (with GPS & trips), hostel, and inventory."""
import uuid
from datetime import date, datetime, time
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKeyConstraint,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, SoftDeleteMixin, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin


# ---------------- Library ----------------

class LibraryBook(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "library_books"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="library_books_tenant_id_id_key"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="library_books_branch_fkey",
        ),
        Index("library_books_isbn_idx", "tenant_id", "isbn"),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    isbn: Mapped[str | None] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    author: Mapped[str] = mapped_column(String(200), nullable=False)
    publisher: Mapped[str | None] = mapped_column(String(160))
    category: Mapped[str | None] = mapped_column(String(100))
    edition: Mapped[str | None] = mapped_column(String(50))
    publication_year: Mapped[int | None] = mapped_column(SmallInteger)
    language: Mapped[str] = mapped_column(String(30), nullable=False, server_default="en")
    shelf_location: Mapped[str | None] = mapped_column(String(80))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class LibraryBookCopy(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "library_book_copies"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="library_book_copies_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "accession_number", name="library_copies_accession_key"),
        CheckConstraint(
            "status IN ('available','issued','reserved','damaged','lost','maintenance')",
            name="status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "book_id"],
            ["sms.library_books.tenant_id", "sms.library_books.id"],
            ondelete="CASCADE",
            name="library_copies_book_fkey",
        ),
        {"schema": "sms"},
    )

    book_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    accession_number: Mapped[str] = mapped_column(String(60), nullable=False)
    barcode: Mapped[str | None] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="available")
    purchase_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    acquired_date: Mapped[date | None] = mapped_column(Date)


class LibraryLoan(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "library_loans"
    __table_args__ = (
        CheckConstraint("fine_amount >= 0", name="fine_nonneg"),
        CheckConstraint("status IN ('issued','returned','overdue','lost')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "copy_id"],
            ["sms.library_book_copies.tenant_id", "sms.library_book_copies.id"],
            name="library_loans_copy_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "borrower_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="library_loans_borrower_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="library_loans_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="library_loans_employee_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "issued_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="library_loans_issuer_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "received_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="library_loans_receiver_fkey",
        ),
        {"schema": "sms"},
    )

    copy_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    borrower_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    employee_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    returned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    fine_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0")
    fine_paid: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="issued")
    issued_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    received_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


# ---------------- Transport ----------------

class TransportVehicle(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "transport_vehicles"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="transport_vehicles_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "registration_number", name="transport_vehicles_reg_key"),
        CheckConstraint("seating_capacity > 0", name="capacity_pos"),
        CheckConstraint("vehicle_type IN ('bus','van','minibus','car','ev_shuttle')", name="vehicle_type"),
        CheckConstraint("status IN ('active','maintenance','inactive','retired')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="transport_vehicles_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "driver_employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="transport_vehicles_driver_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "attendant_employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="transport_vehicles_attendant_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    registration_number: Mapped[str] = mapped_column(String(40), nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(20), nullable=False, server_default="bus")
    seating_capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    driver_employee_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    attendant_employee_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    insurance_expiry: Mapped[date | None] = mapped_column(Date)
    fitness_expiry: Mapped[date | None] = mapped_column(Date)
    permit_expiry: Mapped[date | None] = mapped_column(Date)
    documents_json: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")


class TransportRoute(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "transport_routes"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="transport_routes_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "route_code", name="transport_routes_code_key"),
        CheckConstraint("monthly_fee >= 0", name="fee_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="transport_routes_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "vehicle_id"],
            ["sms.transport_vehicles.tenant_id", "sms.transport_vehicles.id"],
            name="transport_routes_vehicle_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    route_code: Mapped[str] = mapped_column(String(30), nullable=False)
    route_name: Mapped[str] = mapped_column(String(120), nullable=False)
    vehicle_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    start_point: Mapped[str | None] = mapped_column(String(160))
    end_point: Mapped[str | None] = mapped_column(String(160))
    distance_km: Mapped[Decimal | None] = mapped_column(Numeric(7, 2))
    monthly_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class TransportStop(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "transport_stops"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="transport_stops_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "route_id", "stop_order", name="transport_stops_order_key"),
        ForeignKeyConstraint(
            ["tenant_id", "route_id"],
            ["sms.transport_routes.tenant_id", "sms.transport_routes.id"],
            ondelete="CASCADE",
            name="transport_stops_route_fkey",
        ),
        {"schema": "sms"},
    )

    route_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    stop_name: Mapped[str] = mapped_column(String(160), nullable=False)
    stop_order: Mapped[int] = mapped_column(Integer, nullable=False)
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    morning_pickup_time: Mapped[time | None] = mapped_column(Time)
    afternoon_drop_time: Mapped[time | None] = mapped_column(Time)
    stop_fee_override: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class StudentTransportAssignment(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "student_transport_assignments"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "academic_year_id", "student_id",
            name="student_transport_student_year_key",
        ),
        CheckConstraint("monthly_fee >= 0", name="fee_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="student_transport_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="student_transport_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "route_id"],
            ["sms.transport_routes.tenant_id", "sms.transport_routes.id"],
            name="student_transport_route_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "boarding_stop_id"],
            ["sms.transport_stops.tenant_id", "sms.transport_stops.id"],
            name="student_transport_boarding_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "drop_stop_id"],
            ["sms.transport_stops.tenant_id", "sms.transport_stops.id"],
            name="student_transport_drop_fkey",
        ),
        {"schema": "sms"},
    )

    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    route_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    boarding_stop_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    drop_stop_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    monthly_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0")
    effective_from: Mapped[date] = mapped_column(Date, nullable=False, server_default=func.current_date())
    effective_to: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class TransportTrip(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "transport_trips"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="transport_trips_tenant_id_id_key"),
        CheckConstraint("trip_direction IN ('pickup','drop','special')", name="trip_direction"),
        CheckConstraint("status IN ('scheduled','in_progress','completed','cancelled')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "route_id"],
            ["sms.transport_routes.tenant_id", "sms.transport_routes.id"],
            name="transport_trips_route_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "vehicle_id"],
            ["sms.transport_vehicles.tenant_id", "sms.transport_vehicles.id"],
            name="transport_trips_vehicle_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "driver_employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="transport_trips_driver_fkey",
        ),
        {"schema": "sms"},
    )

    route_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    vehicle_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    driver_employee_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    trip_date: Mapped[date] = mapped_column(Date, nullable=False)
    trip_direction: Mapped[str] = mapped_column(String(20), nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="scheduled")
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class TransportGpsLog(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "transport_gps_logs"
    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180", name="lat_lng_range"),
        ForeignKeyConstraint(
            ["tenant_id", "vehicle_id"],
            ["sms.transport_vehicles.tenant_id", "sms.transport_vehicles.id"],
            name="transport_gps_vehicle_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "trip_id"],
            ["sms.transport_trips.tenant_id", "sms.transport_trips.id"],
            name="transport_gps_trip_fkey",
        ),
        Index("transport_gps_vehicle_time_idx", "tenant_id", "vehicle_id", text("recorded_at DESC")),
        {"schema": "sms"},
    )

    vehicle_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    trip_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    latitude: Mapped[Decimal] = mapped_column(Numeric(9, 6), nullable=False)
    longitude: Mapped[Decimal] = mapped_column(Numeric(9, 6), nullable=False)
    speed_kmh: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    heading: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))


class VehicleMaintenanceLog(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "vehicle_maintenance_logs"
    __table_args__ = (
        CheckConstraint("cost >= 0", name="cost_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "vehicle_id"],
            ["sms.transport_vehicles.tenant_id", "sms.transport_vehicles.id"],
            name="vehicle_maint_vehicle_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "recorded_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="vehicle_maint_user_fkey",
        ),
        {"schema": "sms"},
    )

    vehicle_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    maintenance_date: Mapped[date] = mapped_column(Date, nullable=False)
    maintenance_type: Mapped[str] = mapped_column(String(80), nullable=False)
    vendor_name: Mapped[str | None] = mapped_column(String(160))
    cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    odometer_km: Mapped[int | None] = mapped_column(Integer)
    next_due_date: Mapped[date | None] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text)
    document_url: Mapped[str | None] = mapped_column(Text)
    recorded_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


# ---------------- Hostel ----------------

class Hostel(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "hostels"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="hostels_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "hostel_code", name="hostels_code_key"),
        CheckConstraint("hostel_type IN ('boys','girls','co_ed','staff')", name="hostel_type"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="hostels_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "warden_employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="hostels_warden_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    hostel_code: Mapped[str] = mapped_column(String(30), nullable=False)
    hostel_name: Mapped[str] = mapped_column(String(140), nullable=False)
    hostel_type: Mapped[str] = mapped_column(String(20), nullable=False)
    warden_employee_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    address: Mapped[str | None] = mapped_column(Text)
    total_capacity: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class HostelRoom(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "hostel_rooms"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="hostel_rooms_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "hostel_id", "room_number", name="hostel_rooms_unique_key"),
        CheckConstraint("capacity > 0", name="capacity_pos"),
        CheckConstraint("monthly_fee >= 0", name="fee_nonneg"),
        CheckConstraint("room_type IN ('single','double','triple','dormitory')", name="room_type"),
        CheckConstraint("status IN ('available','full','maintenance','inactive')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "hostel_id"],
            ["sms.hostels.tenant_id", "sms.hostels.id"],
            ondelete="CASCADE",
            name="hostel_rooms_hostel_fkey",
        ),
        {"schema": "sms"},
    )

    hostel_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    room_number: Mapped[str] = mapped_column(String(30), nullable=False)
    floor: Mapped[str | None] = mapped_column(String(20))
    room_type: Mapped[str] = mapped_column(String(20), nullable=False, server_default="double")
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    monthly_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0")
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="available")


class HostelAllocation(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "hostel_allocations"
    __table_args__ = (
        CheckConstraint("monthly_fee >= 0", name="fee_nonneg"),
        CheckConstraint("status IN ('active','checked_out','transferred','suspended')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "hostel_id"],
            ["sms.hostels.tenant_id", "sms.hostels.id"],
            name="hostel_alloc_hostel_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "room_id"],
            ["sms.hostel_rooms.tenant_id", "sms.hostel_rooms.id"],
            name="hostel_alloc_room_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="hostel_alloc_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="hostel_alloc_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "allocated_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="hostel_alloc_user_fkey",
        ),
        Index(
            "hostel_alloc_active_bed_uq",
            "tenant_id", "room_id", "bed_number",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
        {"schema": "sms"},
    )

    hostel_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    room_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    bed_number: Mapped[str] = mapped_column(String(20), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    check_in_date: Mapped[date] = mapped_column(Date, nullable=False)
    check_out_date: Mapped[date | None] = mapped_column(Date)
    monthly_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0")
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")
    allocated_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class HostelAttendance(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "hostel_attendance"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "student_id", "attendance_date", "check_type",
            name="hostel_att_unique_key",
        ),
        CheckConstraint("check_type IN ('morning','evening','night_roll_call')", name="check_type"),
        CheckConstraint("status IN ('present','absent','leave','late_entry')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "hostel_id"],
            ["sms.hostels.tenant_id", "sms.hostels.id"],
            name="hostel_att_hostel_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="hostel_att_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "recorded_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="hostel_att_user_fkey",
        ),
        {"schema": "sms"},
    )

    hostel_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    attendance_date: Mapped[date] = mapped_column(Date, nullable=False)
    check_type: Mapped[str] = mapped_column(String(20), nullable=False, server_default="night_roll_call")
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    recorded_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    remarks: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class HostelComplaint(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "hostel_complaints"
    __table_args__ = (
        CheckConstraint("priority IN ('low','medium','high','urgent')", name="priority"),
        CheckConstraint("status IN ('open','in_progress','resolved','closed')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "hostel_id"],
            ["sms.hostels.tenant_id", "sms.hostels.id"],
            name="hostel_complaints_hostel_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "room_id"],
            ["sms.hostel_rooms.tenant_id", "sms.hostel_rooms.id"],
            name="hostel_complaints_room_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="hostel_complaints_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "resolved_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="hostel_complaints_resolver_fkey",
        ),
        {"schema": "sms"},
    )

    hostel_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    room_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    student_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    category: Mapped[str] = mapped_column(String(60), nullable=False)
    subject: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(15), nullable=False, server_default="medium")
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="open")
    resolved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


# ---------------- Inventory ----------------

class InventorySupplier(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "inventory_suppliers"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="inv_suppliers_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "supplier_code", name="inv_suppliers_code_key"),
        {"schema": "sms"},
    )

    supplier_code: Mapped[str] = mapped_column(String(30), nullable=False)
    supplier_name: Mapped[str] = mapped_column(String(160), nullable=False)
    contact_person: Mapped[str | None] = mapped_column(String(120))
    phone: Mapped[str | None] = mapped_column(String(25))
    email: Mapped[str | None] = mapped_column(Text)
    address: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class InventoryItem(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "inventory_items"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="inv_items_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "item_code", name="inv_items_code_key"),
        CheckConstraint("quantity_on_hand >= 0 AND unit_price >= 0 AND reorder_level >= 0", name="values_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="inv_items_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "supplier_id"],
            ["sms.inventory_suppliers.tenant_id", "sms.inventory_suppliers.id"],
            name="inv_items_supplier_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    supplier_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    item_code: Mapped[str] = mapped_column(String(40), nullable=False)
    item_name: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    unit_of_measure: Mapped[str] = mapped_column(String(30), nullable=False, server_default="unit")
    storage_location: Mapped[str | None] = mapped_column(String(120))
    quantity_on_hand: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    reorder_level: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class InventoryPurchaseOrder(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "inventory_purchase_orders"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="inv_po_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "po_number", name="inv_po_number_key"),
        CheckConstraint("total_amount >= 0", name="total_nonneg"),
        CheckConstraint("status IN ('draft','ordered','received','partial','cancelled')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="inv_po_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "supplier_id"],
            ["sms.inventory_suppliers.tenant_id", "sms.inventory_suppliers.id"],
            name="inv_po_supplier_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "created_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="inv_po_user_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    supplier_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    po_number: Mapped[str] = mapped_column(String(60), nullable=False)
    invoice_number: Mapped[str | None] = mapped_column(String(60))
    order_date: Mapped[date] = mapped_column(Date, nullable=False, server_default=func.current_date())
    expected_date: Mapped[date | None] = mapped_column(Date)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default="0")
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")
    document_url: Mapped[str | None] = mapped_column(Text)
    created_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class InventoryStockMovement(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "inventory_stock_movements"
    __table_args__ = (
        CheckConstraint(
            "movement_type IN ('receipt','issue','adjustment','return','damage')",
            name="movement_type",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "item_id"],
            ["sms.inventory_items.tenant_id", "sms.inventory_items.id"],
            name="inv_move_item_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "purchase_order_id"],
            ["sms.inventory_purchase_orders.tenant_id", "sms.inventory_purchase_orders.id"],
            name="inv_move_po_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "issued_to_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="inv_move_issued_to_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "recorded_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="inv_move_recorder_fkey",
        ),
        {"schema": "sms"},
    )

    item_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    purchase_order_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    movement_type: Mapped[str] = mapped_column(String(20), nullable=False)
    quantity_delta: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    unit_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    reference_note: Mapped[str | None] = mapped_column(Text)
    issued_to_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    recorded_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
