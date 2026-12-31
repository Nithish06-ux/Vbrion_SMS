from datetime import date, time
from uuid import UUID

from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TenantMixin, UUIDPrimaryKeyMixin


class Event(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "academic_events"
    __table_args__ = {"schema": "sms"}
    branch_id: Mapped[UUID]
    academic_year_id: Mapped[UUID]
    event_date: Mapped[date]
    label: Mapped[str]
    kind: Mapped[str]


class Attachment(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "academic_files"
    __table_args__ = {"schema": "sms"}
    student_id: Mapped[UUID | None]
    admission_id: Mapped[UUID | None]
    filename: Mapped[str]
    content: Mapped[bytes]


class AttendanceReceipt(Base):
    __tablename__ = "attendance_receipts"
    __table_args__ = {"schema": "sms"}
    tenant_id: Mapped[UUID] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(primary_key=True)
    id: Mapped[UUID] = mapped_column(primary_key=True)


class Period(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "academic_periods"
    __table_args__ = {"schema": "sms"}
    branch_id: Mapped[UUID]
    academic_year_id: Mapped[UUID]
    period_number: Mapped[int]
    label: Mapped[str]
    start_time: Mapped[time]
    end_time: Mapped[time]
    is_active: Mapped[bool]
