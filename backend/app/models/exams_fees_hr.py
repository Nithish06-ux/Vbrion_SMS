"""Phase 3 SQLAlchemy models: HR/payroll, examinations/results, fees, and immutable financial ledger."""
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
from sqlalchemy.dialects.postgresql import ARRAY, CHAR, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin


# ---------------- HR, Shifts, Attendance, Leave & Payroll ----------------

class WorkShift(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "work_shifts"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="work_shifts_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "shift_code", name="work_shifts_tenant_code_key"),
        CheckConstraint("grace_minutes >= 0", name="grace_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="work_shifts_branch_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    shift_code: Mapped[str] = mapped_column(String(30), nullable=False)
    shift_name: Mapped[str] = mapped_column(String(100), nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    grace_minutes: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="15")
    working_days: Mapped[list[int]] = mapped_column(
        ARRAY(SmallInteger), nullable=False, server_default=text("ARRAY[1,2,3,4,5,6]::smallint[]")
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class EmployeeShiftAssignment(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "employee_shift_assignments"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            ondelete="CASCADE",
            name="emp_shift_employee_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "shift_id"],
            ["sms.work_shifts.tenant_id", "sms.work_shifts.id"],
            name="emp_shift_shift_fkey",
        ),
        {"schema": "sms"},
    )

    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    shift_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class EmployeeAttendance(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "employee_attendance"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="employee_attendance_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "employee_id", "attendance_date", name="emp_att_unique_day_key"),
        CheckConstraint(
            "status IN ('present','absent','late','half_day','on_leave','holiday','weekend')",
            name="status",
        ),
        CheckConstraint("source IN ('manual','qr','rfid','biometric')", name="source"),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="emp_att_employee_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "shift_id"],
            ["sms.work_shifts.tenant_id", "sms.work_shifts.id"],
            name="emp_att_shift_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "recorded_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="emp_att_recorder_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "corrected_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="emp_att_corrector_fkey",
        ),
        {"schema": "sms"},
    )

    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    attendance_date: Mapped[date] = mapped_column(Date, nullable=False)
    shift_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    check_in_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    check_out_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source: Mapped[str] = mapped_column(String(20), nullable=False, server_default="manual")
    absence_reason: Mapped[str | None] = mapped_column(Text)
    recorded_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    correction_reason: Mapped[str | None] = mapped_column(Text)
    corrected_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    corrected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class LeaveType(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "leave_types"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="leave_types_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "leave_code", name="leave_types_tenant_code_key"),
        CheckConstraint("annual_quota >= 0", name="quota_nonneg"),
        {"schema": "sms"},
    )

    leave_code: Mapped[str] = mapped_column(String(30), nullable=False)
    leave_name: Mapped[str] = mapped_column(String(100), nullable=False)
    annual_quota: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    is_paid: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    carry_forward_allowed: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class LeaveBalance(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "leave_balances"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "employee_id", "academic_year_id", "leave_type_id",
            name="leave_balances_unique_key",
        ),
        CheckConstraint("allocated_days >= 0 AND used_days >= 0 AND pending_days >= 0", name="days_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            ondelete="CASCADE",
            name="leave_balances_employee_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="leave_balances_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "leave_type_id"],
            ["sms.leave_types.tenant_id", "sms.leave_types.id"],
            name="leave_balances_type_fkey",
        ),
        {"schema": "sms"},
    )

    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    leave_type_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    allocated_days: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    used_days: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    pending_days: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class LeaveRequest(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "leave_requests"
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="date_range"),
        CheckConstraint("total_days > 0", name="days_pos"),
        CheckConstraint("status IN ('pending','approved','rejected','cancelled')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="leave_requests_employee_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "leave_type_id"],
            ["sms.leave_types.tenant_id", "sms.leave_types.id"],
            name="leave_requests_type_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "reviewed_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="leave_requests_reviewer_fkey",
        ),
        {"schema": "sms"},
    )

    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    leave_type_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    total_days: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending")
    reviewed_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_notes: Mapped[str | None] = mapped_column(Text)


class SalaryComponent(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "salary_components"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="salary_components_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "component_code", name="salary_components_code_key"),
        CheckConstraint("component_type IN ('earning','deduction')", name="component_type"),
        CheckConstraint("calculation_type IN ('fixed','percent_of_basic')", name="calculation_type"),
        {"schema": "sms"},
    )

    component_code: Mapped[str] = mapped_column(String(30), nullable=False)
    component_name: Mapped[str] = mapped_column(String(120), nullable=False)
    component_type: Mapped[str] = mapped_column(String(20), nullable=False)
    calculation_type: Mapped[str] = mapped_column(String(25), nullable=False, server_default="fixed")
    is_taxable: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class EmployeeSalaryStructure(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "employee_salary_structures"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="emp_salary_struct_tenant_id_id_key"),
        CheckConstraint("basic_salary >= 0", name="basic_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="emp_salary_struct_employee_fkey",
        ),
        {"schema": "sms"},
    )

    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date)
    basic_salary: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency_code: Mapped[str] = mapped_column(CHAR(3), nullable=False, server_default="INR")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class EmployeeSalaryItem(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "employee_salary_items"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "salary_structure_id", "salary_component_id",
            name="emp_salary_items_unique_key",
        ),
        CheckConstraint("amount >= 0", name="amount_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "salary_structure_id"],
            ["sms.employee_salary_structures.tenant_id", "sms.employee_salary_structures.id"],
            ondelete="CASCADE",
            name="emp_salary_items_struct_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "salary_component_id"],
            ["sms.salary_components.tenant_id", "sms.salary_components.id"],
            name="emp_salary_items_comp_fkey",
        ),
        {"schema": "sms"},
    )

    salary_structure_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    salary_component_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    percentage: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class PayrollRun(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "payroll_runs"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="payroll_runs_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "branch_id", "payroll_month", name="payroll_runs_month_key"),
        CheckConstraint("status IN ('draft','processing','approved','paid','cancelled')", name="status"),
        CheckConstraint("total_gross >= 0 AND total_deductions >= 0 AND total_net >= 0", name="totals_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="payroll_runs_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "processed_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="payroll_runs_processor_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "approved_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="payroll_runs_approver_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    payroll_month: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")
    total_gross: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default="0")
    total_deductions: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default="0")
    total_net: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, server_default="0")
    processed_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Payslip(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "payslips"
    __table_args__ = (
        UniqueConstraint("tenant_id", "payslip_number", name="payslips_number_key"),
        UniqueConstraint("tenant_id", "payroll_run_id", "employee_id", name="payslips_run_emp_key"),
        CheckConstraint("payment_status IN ('pending','paid','hold')", name="payment_status"),
        CheckConstraint("gross_earnings >= 0 AND total_deductions >= 0 AND net_salary >= 0", name="amounts_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "payroll_run_id"],
            ["sms.payroll_runs.tenant_id", "sms.payroll_runs.id"],
            name="payslips_run_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="payslips_employee_fkey",
        ),
        {"schema": "sms"},
    )

    payroll_run_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    payslip_number: Mapped[str] = mapped_column(String(60), nullable=False)
    working_days: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    paid_days: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    gross_earnings: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_deductions: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    net_salary: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    breakdown: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    payment_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending")
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    payment_reference: Mapped[str | None] = mapped_column(String(120))
    document_url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


# ---------------- Examinations & Results ----------------

class GradingScale(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "grading_scales"
    __table_args__ = (
        CheckConstraint("max_pct >= min_pct AND min_pct >= 0 AND max_pct <= 100", name="pct_range"),
        CheckConstraint(
            "education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')",
            name="education_board",
        ),
        {"schema": "sms"},
    )

    education_board: Mapped[str] = mapped_column(String(30), nullable=False, server_default="OTHER")
    scale_name: Mapped[str] = mapped_column(String(80), nullable=False)
    min_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    max_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    grade_label: Mapped[str] = mapped_column(String(16), nullable=False)
    grade_point: Mapped[Decimal | None] = mapped_column(Numeric(4, 2))
    is_pass: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Exam(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "exams"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="exams_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "academic_year_id", "exam_code", name="exams_year_code_key"),
        CheckConstraint(
            "exam_type IN ('unit_test','midterm','final','practical','internal','board_mock','ib_assessment','cambridge_checkpoint')",
            name="exam_type",
        ),
        CheckConstraint(
            "status IN ('draft','scheduled','ongoing','evaluation','approved','published')",
            name="status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="exams_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="exams_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "term_id"],
            ["sms.academic_terms.tenant_id", "sms.academic_terms.id"],
            name="exams_term_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "approved_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="exams_approver_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    term_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    exam_code: Mapped[str] = mapped_column(String(40), nullable=False)
    exam_name: Mapped[str] = mapped_column(String(120), nullable=False)
    exam_type: Mapped[str] = mapped_column(String(30), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ExamSchedule(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "exam_schedules"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="exam_schedules_tenant_id_id_key"),
        CheckConstraint("max_marks > 0 AND pass_marks >= 0 AND pass_marks <= max_marks", name="marks_valid"),
        ForeignKeyConstraint(
            ["tenant_id", "exam_id"],
            ["sms.exams.tenant_id", "sms.exams.id"],
            ondelete="CASCADE",
            name="exam_schedules_exam_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "class_id"],
            ["sms.classes.tenant_id", "sms.classes.id"],
            name="exam_schedules_class_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="exam_schedules_section_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "subject_id"],
            ["sms.subjects.tenant_id", "sms.subjects.id"],
            name="exam_schedules_subject_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "classroom_id"],
            ["sms.classrooms.tenant_id", "sms.classrooms.id"],
            name="exam_schedules_classroom_fkey",
        ),
        {"schema": "sms"},
    )

    exam_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    class_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    subject_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    classroom_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    exam_date: Mapped[date] = mapped_column(Date, nullable=False)
    start_time: Mapped[time | None] = mapped_column(Time)
    end_time: Mapped[time | None] = mapped_column(Time)
    max_marks: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    pass_marks: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    weightage_pct: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))


class ExamResult(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "exam_results"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="exam_results_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "exam_schedule_id", "student_id", name="exam_results_unique_key"),
        CheckConstraint("marks_obtained IS NULL OR marks_obtained >= 0", name="marks_nonneg"),
        CheckConstraint("result_status IN ('pass','fail','absent','withheld','pending')", name="result_status"),
        CheckConstraint("approval_status IN ('draft','submitted','approved','published')", name="approval_status"),
        ForeignKeyConstraint(
            ["tenant_id", "exam_schedule_id"],
            ["sms.exam_schedules.tenant_id", "sms.exam_schedules.id"],
            name="exam_results_schedule_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="exam_results_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "entered_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="exam_results_entered_by_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "approved_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="exam_results_approved_by_fkey",
        ),
        {"schema": "sms"},
    )

    exam_schedule_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    marks_obtained: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    is_absent: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    grade_label: Mapped[str | None] = mapped_column(String(16))
    grade_point: Mapped[Decimal | None] = mapped_column(Numeric(4, 2))
    result_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending")
    teacher_remarks: Mapped[str | None] = mapped_column(Text)
    approval_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")
    entered_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revision_number: Mapped[int] = mapped_column(Integer, nullable=False, server_default="1")


class ExamResultRevision(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "exam_result_revisions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "exam_result_id"],
            ["sms.exam_results.tenant_id", "sms.exam_results.id"],
            name="exam_result_rev_result_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "revised_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="exam_result_rev_user_fkey",
        ),
        {"schema": "sms"},
    )

    exam_result_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    revision_number: Mapped[int] = mapped_column(Integer, nullable=False)
    old_marks: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    new_marks: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    old_grade: Mapped[str | None] = mapped_column(String(16))
    new_grade: Mapped[str | None] = mapped_column(String(16))
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    revised_by_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    revised_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class ReportCard(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "report_cards"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "exam_id", "student_id", "revision_number",
            name="report_cards_exam_student_rev_key",
        ),
        CheckConstraint("status IN ('draft','approved','published','superseded')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "exam_id"],
            ["sms.exams.tenant_id", "sms.exams.id"],
            name="report_cards_exam_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="report_cards_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="report_cards_section_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "published_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="report_cards_publisher_fkey",
        ),
        {"schema": "sms"},
    )

    exam_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    total_marks: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False, server_default="0")
    max_total_marks: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False, server_default="0")
    percentage: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    overall_grade: Mapped[str | None] = mapped_column(String(16))
    rank_in_section: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    published_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    document_url: Mapped[str | None] = mapped_column(Text)
    revision_number: Mapped[int] = mapped_column(Integer, nullable=False, server_default="1")


# ---------------- Fees & Accounts (immutable ledger, NUMERIC money) ----------------

class FeeCategory(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "fee_categories"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="fee_categories_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "category_code", name="fee_categories_code_key"),
        CheckConstraint("tax_rate_pct BETWEEN 0 AND 100", name="tax_rate_range"),
        {"schema": "sms"},
    )

    category_code: Mapped[str] = mapped_column(String(30), nullable=False)
    category_name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    is_taxable: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    tax_rate_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class FeeStructure(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "fee_structures"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="fee_structures_tenant_id_id_key"),
        CheckConstraint("amount >= 0", name="amount_nonneg"),
        CheckConstraint("frequency IN ('one_time','monthly','quarterly','term','annual')", name="frequency"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="fee_structures_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="fee_structures_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "class_id"],
            ["sms.classes.tenant_id", "sms.classes.id"],
            name="fee_structures_class_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "fee_category_id"],
            ["sms.fee_categories.tenant_id", "sms.fee_categories.id"],
            name="fee_structures_cat_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    class_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    fee_category_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    structure_name: Mapped[str] = mapped_column(String(140), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    frequency: Mapped[str] = mapped_column(String(20), nullable=False, server_default="term")
    due_day: Mapped[int | None] = mapped_column(SmallInteger)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class StudentFeeAssignment(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "student_fee_assignments"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="student_fee_assign_tenant_id_id_key"),
        CheckConstraint("base_amount >= 0 AND discount_amount >= 0 AND net_amount >= 0", name="amounts_nonneg"),
        CheckConstraint("status IN ('active','waived','cancelled')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="student_fee_assign_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="student_fee_assign_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "fee_structure_id"],
            ["sms.fee_structures.tenant_id", "sms.fee_structures.id"],
            name="student_fee_assign_struct_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "assigned_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="student_fee_assign_user_fkey",
        ),
        {"schema": "sms"},
    )

    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    fee_structure_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    base_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    concession_reason: Mapped[str | None] = mapped_column(Text)
    net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")
    assigned_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class FeeInvoice(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "fee_invoices"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="fee_invoices_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "invoice_number", name="fee_invoices_number_key"),
        CheckConstraint(
            "subtotal_amount >= 0 AND discount_amount >= 0 AND fine_amount >= 0 AND tax_amount >= 0 AND total_amount >= 0 AND paid_amount >= 0 AND balance_amount >= 0",
            name="amounts_nonneg",
        ),
        CheckConstraint(
            "status IN ('draft','issued','partially_paid','paid','overdue','void')",
            name="status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="fee_invoices_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="fee_invoices_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="fee_invoices_year_fkey",
        ),
        Index("fee_invoices_student_status_idx", "tenant_id", "student_id", "status"),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    invoice_number: Mapped[str] = mapped_column(String(60), nullable=False)
    issue_date: Mapped[date] = mapped_column(Date, nullable=False, server_default=func.current_date())
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    subtotal_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    fine_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    balance_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="issued")
    notes: Mapped[str | None] = mapped_column(Text)


class FeeInvoiceItem(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "fee_invoice_items"
    __table_args__ = (
        CheckConstraint("amount >= 0 AND line_total >= 0", name="amounts_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "invoice_id"],
            ["sms.fee_invoices.tenant_id", "sms.fee_invoices.id"],
            name="fee_invoice_items_invoice_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "fee_category_id"],
            ["sms.fee_categories.tenant_id", "sms.fee_categories.id"],
            name="fee_invoice_items_cat_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_fee_assignment_id"],
            ["sms.student_fee_assignments.tenant_id", "sms.student_fee_assignments.id"],
            name="fee_invoice_items_assign_fkey",
        ),
        {"schema": "sms"},
    )

    invoice_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    fee_category_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_fee_assignment_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    description: Mapped[str] = mapped_column(String(200), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    fine_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)


class FeePayment(UUIDPrimaryKeyMixin, TenantMixin, Base):
    """Immutable financial payment record (no soft delete, no UPDATE/DELETE by runtime)."""

    __tablename__ = "fee_payments"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="fee_payments_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "receipt_number", name="fee_payments_receipt_key"),
        CheckConstraint("amount > 0", name="amount_pos"),
        CheckConstraint(
            "payment_method IN ('cash','card','upi','bank_transfer','cheque','online_gateway')",
            name="payment_method",
        ),
        CheckConstraint(
            "payment_status IN ('pending','completed','failed','reversed')",
            name="payment_status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="fee_payments_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="fee_payments_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "invoice_id"],
            ["sms.fee_invoices.tenant_id", "sms.fee_invoices.id"],
            name="fee_payments_invoice_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "collected_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="fee_payments_collector_fkey",
        ),
        Index("fee_payments_invoice_idx", "tenant_id", "invoice_id"),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    invoice_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    payment_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payment_method: Mapped[str] = mapped_column(String(25), nullable=False)
    transaction_reference: Mapped[str | None] = mapped_column(String(120))
    receipt_number: Mapped[str] = mapped_column(String(60), nullable=False)
    payment_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="completed")
    collected_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    reconciled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reconciliation_ref: Mapped[str | None] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class FeeRefund(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "fee_refunds"
    __table_args__ = (
        UniqueConstraint("tenant_id", "refund_number", name="fee_refunds_number_key"),
        CheckConstraint("refund_amount > 0", name="amount_pos"),
        CheckConstraint("refund_status IN ('requested','approved','processed','rejected')", name="refund_status"),
        ForeignKeyConstraint(
            ["tenant_id", "payment_id"],
            ["sms.fee_payments.tenant_id", "sms.fee_payments.id"],
            name="fee_refunds_payment_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "invoice_id"],
            ["sms.fee_invoices.tenant_id", "sms.fee_invoices.id"],
            name="fee_refunds_invoice_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "approved_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="fee_refunds_approver_fkey",
        ),
        {"schema": "sms"},
    )

    payment_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    invoice_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    refund_number: Mapped[str] = mapped_column(String(60), nullable=False)
    refund_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    refund_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="requested")
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class FinancialLedgerEntry(UUIDPrimaryKeyMixin, TenantMixin, Base):
    """Append-only double-entry financial ledger preserving complete audit history."""

    __tablename__ = "financial_ledger_entries"
    __table_args__ = (
        UniqueConstraint("tenant_id", "entry_number", "entry_type", name="ledger_entry_type_key"),
        CheckConstraint("entry_type IN ('debit','credit')", name="entry_type"),
        CheckConstraint("amount > 0", name="amount_pos"),
        CheckConstraint(
            "reference_type IN ('invoice','payment','refund','payroll','fine','adjustment')",
            name="reference_type",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="ledger_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "posted_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="ledger_poster_fkey",
        ),
        Index("ledger_tenant_date_idx", "tenant_id", text("entry_date DESC")),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    entry_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    entry_number: Mapped[str] = mapped_column(String(60), nullable=False)
    account_code: Mapped[str] = mapped_column(String(30), nullable=False)
    account_name: Mapped[str] = mapped_column(String(120), nullable=False)
    entry_type: Mapped[str] = mapped_column(String(10), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency_code: Mapped[str] = mapped_column(CHAR(3), nullable=False, server_default="INR")
    reference_type: Mapped[str] = mapped_column(String(20), nullable=False)
    reference_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    narration: Mapped[str | None] = mapped_column(Text)
    posted_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    reconciled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
