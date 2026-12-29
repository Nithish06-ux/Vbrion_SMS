"""Phase 2 SQLAlchemy models: HR core/teachers, academics, students, parents, admissions, timetable, attendance."""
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


class Department(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "departments"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="departments_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "dept_code", name="departments_tenant_code_key"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="departments_branch_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    dept_code: Mapped[str] = mapped_column(String(30), nullable=False)
    dept_name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class Employee(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "employees"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="employees_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "employee_code", name="employees_tenant_code_key"),
        CheckConstraint(
            "employment_type IN ('full_time','part_time','contract','visiting','probation')",
            name="employment_type",
        ),
        CheckConstraint(
            "employment_status IN ('active','on_leave','suspended','resigned','terminated','retired')",
            name="employment_status",
        ),
        CheckConstraint("jsonb_typeof(document_refs) = 'array'", name="document_refs_is_array"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="employees_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="employees_user_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "department_id"],
            ["sms.departments.tenant_id", "sms.departments.id"],
            name="employees_department_fkey",
        ),
        Index(
            "employees_tenant_user_uq",
            "tenant_id",
            "user_id",
            unique=True,
            postgresql_where=text("user_id IS NOT NULL"),
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    department_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    employee_code: Mapped[str] = mapped_column(String(40), nullable=False)
    designation: Mapped[str] = mapped_column(String(100), nullable=False)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str | None] = mapped_column(String(80))
    date_of_birth: Mapped[date | None] = mapped_column(Date)
    gender: Mapped[str | None] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(String(25))
    address: Mapped[str | None] = mapped_column(Text)
    qualifications: Mapped[str | None] = mapped_column(Text)
    joining_date: Mapped[date] = mapped_column(Date, nullable=False)
    employment_type: Mapped[str] = mapped_column(String(20), nullable=False, server_default="full_time")
    employment_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")
    photo_url: Mapped[str | None] = mapped_column(Text)
    emergency_contact_name: Mapped[str | None] = mapped_column(String(120))
    emergency_contact_phone: Mapped[str | None] = mapped_column(String(25))
    document_refs: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))


class Teacher(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "teachers"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="teachers_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "employee_id", name="teachers_tenant_employee_key"),
        CheckConstraint("experience_years >= 0", name="experience_nonneg"),
        CheckConstraint("max_weekly_periods > 0", name="max_periods_pos"),
        ForeignKeyConstraint(
            ["tenant_id", "employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            ondelete="CASCADE",
            name="teachers_employee_fkey",
        ),
        {"schema": "sms"},
    )

    employee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    specialization: Mapped[str | None] = mapped_column(String(160))
    experience_years: Mapped[Decimal] = mapped_column(Numeric(4, 1), nullable=False, server_default="0")
    max_weekly_periods: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="30")
    is_class_advisor_eligible: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class AcademicTerm(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "academic_terms"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="academic_terms_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "academic_year_id", "term_code", name="academic_terms_year_code_key"),
        CheckConstraint("end_date >= start_date", name="date_range"),
        CheckConstraint("term_order > 0", name="term_order_pos"),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            ondelete="CASCADE",
            name="academic_terms_year_fkey",
        ),
        {"schema": "sms"},
    )

    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    term_code: Mapped[str] = mapped_column(String(30), nullable=False)
    term_name: Mapped[str] = mapped_column(String(80), nullable=False)
    term_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="1")
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))


class Classroom(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "classrooms"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="classrooms_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "branch_id", "room_code", name="classrooms_branch_room_key"),
        CheckConstraint("capacity > 0", name="capacity_pos"),
        CheckConstraint(
            "room_type IN ('classroom','lab','auditorium','library','sports','computer_lab','seminar')",
            name="room_type",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="classrooms_branch_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    room_code: Mapped[str] = mapped_column(String(30), nullable=False)
    room_name: Mapped[str] = mapped_column(String(100), nullable=False)
    building: Mapped[str | None] = mapped_column(String(80))
    floor: Mapped[str | None] = mapped_column(String(20))
    capacity: Mapped[int] = mapped_column(Integer, nullable=False, server_default="40")
    room_type: Mapped[str] = mapped_column(String(30), nullable=False, server_default="classroom")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class SchoolClass(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "classes"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="classes_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "class_code", name="classes_tenant_code_key"),
        CheckConstraint(
            "education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')",
            name="education_board",
        ),
        CheckConstraint("capacity IS NULL OR capacity > 0", name="capacity_pos"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="classes_branch_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    class_code: Mapped[str] = mapped_column(String(30), nullable=False)
    class_name: Mapped[str] = mapped_column(String(80), nullable=False)
    grade_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    education_board: Mapped[str] = mapped_column(String(30), nullable=False, server_default="OTHER")
    capacity: Mapped[int | None] = mapped_column(Integer)
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class Section(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "sections"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="sections_tenant_id_id_key"),
        UniqueConstraint(
            "tenant_id", "class_id", "academic_year_id", "section_name",
            name="sections_unique_per_year_key",
        ),
        CheckConstraint("max_capacity > 0", name="max_capacity_pos"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="sections_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "class_id"],
            ["sms.classes.tenant_id", "sms.classes.id"],
            name="sections_class_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="sections_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "classroom_id"],
            ["sms.classrooms.tenant_id", "sms.classrooms.id"],
            name="sections_classroom_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "class_teacher_id"],
            ["sms.teachers.tenant_id", "sms.teachers.id"],
            name="sections_class_teacher_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    class_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section_name: Mapped[str] = mapped_column(String(20), nullable=False)
    classroom_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    class_teacher_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    max_capacity: Mapped[int] = mapped_column(Integer, nullable=False, server_default="40")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class Subject(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "subjects"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="subjects_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "subject_code", name="subjects_tenant_code_key"),
        CheckConstraint(
            "education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')",
            name="education_board",
        ),
        CheckConstraint(
            "subject_type IN ('core','elective','co_curricular','language','lab','practical')",
            name="subject_type",
        ),
        CheckConstraint("credits >= 0", name="credits_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "department_id"],
            ["sms.departments.tenant_id", "sms.departments.id"],
            name="subjects_department_fkey",
        ),
        {"schema": "sms"},
    )

    department_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    subject_code: Mapped[str] = mapped_column(String(30), nullable=False)
    subject_name: Mapped[str] = mapped_column(String(120), nullable=False)
    education_board: Mapped[str] = mapped_column(String(30), nullable=False, server_default="OTHER")
    subject_type: Mapped[str] = mapped_column(String(30), nullable=False, server_default="core")
    credits: Mapped[Decimal] = mapped_column(Numeric(4, 2), nullable=False, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class ClassCurriculum(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "class_curriculum"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="class_curriculum_tenant_id_id_key"),
        UniqueConstraint(
            "tenant_id", "academic_year_id", "class_id", "subject_id",
            name="class_curriculum_unique_key",
        ),
        CheckConstraint("max_marks >= pass_marks AND pass_marks >= 0", name="marks_range"),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="class_curriculum_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "class_id"],
            ["sms.classes.tenant_id", "sms.classes.id"],
            name="class_curriculum_class_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "subject_id"],
            ["sms.subjects.tenant_id", "sms.subjects.id"],
            name="class_curriculum_subject_fkey",
        ),
        {"schema": "sms"},
    )

    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    class_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    subject_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    education_board: Mapped[str] = mapped_column(String(30), nullable=False, server_default="OTHER")
    syllabus_code: Mapped[str | None] = mapped_column(String(60))
    periods_per_week: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default="5")
    max_marks: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False, server_default="100")
    pass_marks: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False, server_default="35")
    is_mandatory: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    metadata_: Mapped[dict] = mapped_column(
        "metadata", JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )


class TeacherAssignment(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "teacher_assignments"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="teacher_assignments_tenant_id_id_key"),
        UniqueConstraint(
            "tenant_id", "academic_year_id", "teacher_id", "section_id", "subject_id",
            name="teacher_assignments_unique_key",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="teacher_assignments_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "teacher_id"],
            ["sms.teachers.tenant_id", "sms.teachers.id"],
            name="teacher_assignments_teacher_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="teacher_assignments_section_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "subject_id"],
            ["sms.subjects.tenant_id", "sms.subjects.id"],
            name="teacher_assignments_subject_fkey",
        ),
        {"schema": "sms"},
    )

    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    subject_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    is_class_advisor: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    assigned_from: Mapped[date] = mapped_column(Date, nullable=False, server_default=func.current_date())
    assigned_to: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class LessonPlan(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "lesson_plans"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="lesson_plans_tenant_id_id_key"),
        CheckConstraint("completion_pct BETWEEN 0 AND 100", name="completion_pct_range"),
        CheckConstraint("status IN ('planned','in_progress','completed','deferred')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="lesson_plans_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "term_id"],
            ["sms.academic_terms.tenant_id", "sms.academic_terms.id"],
            name="lesson_plans_term_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="lesson_plans_section_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "subject_id"],
            ["sms.subjects.tenant_id", "sms.subjects.id"],
            name="lesson_plans_subject_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "teacher_id"],
            ["sms.teachers.tenant_id", "sms.teachers.id"],
            name="lesson_plans_teacher_fkey",
        ),
        {"schema": "sms"},
    )

    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    term_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    section_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    subject_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    unit_title: Mapped[str] = mapped_column(String(160), nullable=False)
    topic_title: Mapped[str] = mapped_column(String(200), nullable=False)
    learning_objectives: Mapped[str | None] = mapped_column(Text)
    planned_date: Mapped[date | None] = mapped_column(Date)
    completed_date: Mapped[date | None] = mapped_column(Date)
    completion_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="planned")
    resource_refs: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))


class Student(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "students"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="students_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "admission_number", name="students_tenant_adm_no_key"),
        CheckConstraint(
            "enrollment_status IN ('active','promoted','transferred','graduated','withdrawn','alumni','suspended')",
            name="enrollment_status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="students_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="students_user_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "current_academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="students_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "current_section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="students_section_fkey",
        ),
        Index(
            "students_tenant_user_uq",
            "tenant_id",
            "user_id",
            unique=True,
            postgresql_where=text("user_id IS NOT NULL"),
        ),
        Index("students_tenant_section_idx", "tenant_id", "current_section_id"),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    admission_number: Mapped[str] = mapped_column(String(50), nullable=False)
    roll_number: Mapped[str | None] = mapped_column(String(30))
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str | None] = mapped_column(String(80))
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str | None] = mapped_column(String(20))
    blood_group: Mapped[str | None] = mapped_column(String(10))
    nationality: Mapped[str | None] = mapped_column(String(80))
    photo_url: Mapped[str | None] = mapped_column(Text)
    email: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(String(25))
    address: Mapped[str | None] = mapped_column(Text)
    city: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(100))
    postal_code: Mapped[str | None] = mapped_column(String(20))
    admission_date: Mapped[date] = mapped_column(Date, nullable=False, server_default=func.current_date())
    current_academic_year_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    current_section_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    previous_school_name: Mapped[str | None] = mapped_column(String(200))
    previous_school_board: Mapped[str | None] = mapped_column(String(30))
    previous_school_tc_ref: Mapped[str | None] = mapped_column(Text)
    emergency_contact_name: Mapped[str | None] = mapped_column(String(120))
    emergency_contact_phone: Mapped[str | None] = mapped_column(String(25))
    emergency_contact_relation: Mapped[str | None] = mapped_column(String(40))
    medical_summary: Mapped[str | None] = mapped_column(Text)
    allergies: Mapped[str | None] = mapped_column(Text)
    enrollment_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")


class StudentEnrollment(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "student_enrollments"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "student_id", "academic_year_id",
            name="student_enrollments_student_year_key",
        ),
        CheckConstraint(
            "outcome IN ('enrolled','promoted','retained','transferred','graduated','withdrawn')",
            name="outcome",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            ondelete="CASCADE",
            name="student_enrollments_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="student_enrollments_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "class_id"],
            ["sms.classes.tenant_id", "sms.classes.id"],
            name="student_enrollments_class_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="student_enrollments_section_fkey",
        ),
        {"schema": "sms"},
    )

    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    class_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    roll_number: Mapped[str | None] = mapped_column(String(30))
    enrollment_date: Mapped[date] = mapped_column(Date, nullable=False, server_default=func.current_date())
    exit_date: Mapped[date | None] = mapped_column(Date)
    outcome: Mapped[str] = mapped_column(String(20), nullable=False, server_default="enrolled")
    remarks: Mapped[str | None] = mapped_column(Text)


class StudentTransferAlumni(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "student_transfers_alumni"
    __table_args__ = (
        CheckConstraint(
            "record_type IN ('transfer_out','graduation','alumni','withdrawal')",
            name="record_type",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="student_transfers_alumni_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "approved_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="student_transfers_alumni_approver_fkey",
        ),
        {"schema": "sms"},
    )

    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    record_type: Mapped[str] = mapped_column(String(20), nullable=False)
    effective_date: Mapped[date] = mapped_column(Date, nullable=False)
    destination_school: Mapped[str | None] = mapped_column(String(200))
    tc_number: Mapped[str | None] = mapped_column(String(60))
    reason: Mapped[str | None] = mapped_column(Text)
    alumni_email: Mapped[str | None] = mapped_column(Text)
    alumni_phone: Mapped[str | None] = mapped_column(String(25))
    current_institution: Mapped[str | None] = mapped_column(String(200))
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    document_url: Mapped[str | None] = mapped_column(Text)
    remarks: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Parent(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "parents"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="parents_tenant_id_id_key"),
        CheckConstraint(
            "communication_channel IN ('email','sms','whatsapp','push','in_app')",
            name="communication_channel",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="parents_user_fkey",
        ),
        Index(
            "parents_tenant_user_uq",
            "tenant_id",
            "user_id",
            unique=True,
            postgresql_where=text("user_id IS NOT NULL"),
        ),
        {"schema": "sms"},
    )

    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    relationship_default: Mapped[str] = mapped_column(String(40), nullable=False, server_default="guardian")
    phone: Mapped[str] = mapped_column(String(25), nullable=False)
    email: Mapped[str | None] = mapped_column(Text)
    occupation: Mapped[str | None] = mapped_column(String(100))
    address: Mapped[str | None] = mapped_column(Text)
    emergency_contact_phone: Mapped[str | None] = mapped_column(String(25))
    communication_channel: Mapped[str] = mapped_column(String(20), nullable=False, server_default="in_app")
    preferred_language: Mapped[str] = mapped_column(String(12), nullable=False, server_default="en")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class StudentGuardian(TenantMixin, TimestampMixin, Base):
    __tablename__ = "student_guardians"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            ondelete="CASCADE",
            name="student_guardians_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "parent_id"],
            ["sms.parents.tenant_id", "sms.parents.id"],
            ondelete="CASCADE",
            name="student_guardians_parent_fkey",
        ),
        Index("student_guardians_parent_idx", "tenant_id", "parent_id"),
        {"schema": "sms"},
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    parent_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    relationship: Mapped[str] = mapped_column(String(40), nullable=False)
    is_primary_contact: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    is_emergency_contact: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    is_fee_payer: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    is_pickup_authorized: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    pickup_notes: Mapped[str | None] = mapped_column(Text)


class Admission(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "admissions"
    __table_args__ = (
        UniqueConstraint("tenant_id", "application_number", name="admissions_tenant_app_no_key"),
        CheckConstraint(
            "application_status IN ('draft','submitted','under_review','interview_scheduled','waitlisted','approved','rejected','enrolled','withdrawn')",
            name="application_status",
        ),
        CheckConstraint(
            "verification_status IN ('pending','partial','verified','rejected')",
            name="verification_status",
        ),
        CheckConstraint("admission_fee_amount >= 0", name="adm_fee_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="admissions_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="admissions_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "applied_class_id"],
            ["sms.classes.tenant_id", "sms.classes.id"],
            name="admissions_class_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "approved_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="admissions_approver_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "converted_student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="admissions_student_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    application_number: Mapped[str] = mapped_column(String(50), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    applied_class_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    applicant_first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    applicant_last_name: Mapped[str | None] = mapped_column(String(80))
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str | None] = mapped_column(String(20))
    parent_name: Mapped[str] = mapped_column(String(160), nullable=False)
    parent_phone: Mapped[str] = mapped_column(String(25), nullable=False)
    parent_email: Mapped[str | None] = mapped_column(Text)
    previous_school_name: Mapped[str | None] = mapped_column(String(200))
    previous_academic_records: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    required_documents: Mapped[list] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    application_status: Mapped[str] = mapped_column(String(30), nullable=False, server_default="submitted")
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending")
    admission_fee_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default="0")
    admission_fee_paid: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    interview_scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    interview_notes: Mapped[str | None] = mapped_column(Text)
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    converted_student_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class TimetableSlot(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "timetable_slots"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="timetable_slots_tenant_id_id_key"),
        CheckConstraint("day_of_week BETWEEN 1 AND 7", name="day_of_week"),
        CheckConstraint("period_number > 0", name="period_pos"),
        CheckConstraint("end_time > start_time", name="time_range"),
        CheckConstraint("schedule_status IN ('active','substituted','cancelled')", name="schedule_status"),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="timetable_slots_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="timetable_slots_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="timetable_slots_section_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "subject_id"],
            ["sms.subjects.tenant_id", "sms.subjects.id"],
            name="timetable_slots_subject_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "teacher_id"],
            ["sms.teachers.tenant_id", "sms.teachers.id"],
            name="timetable_slots_teacher_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "classroom_id"],
            ["sms.classrooms.tenant_id", "sms.classrooms.id"],
            name="timetable_slots_classroom_fkey",
        ),
        Index(
            "timetable_teacher_conflict_uq",
            "tenant_id", "academic_year_id", "teacher_id", "day_of_week", "period_number",
            unique=True,
            postgresql_where=text("schedule_status = 'active'"),
        ),
        Index(
            "timetable_classroom_conflict_uq",
            "tenant_id", "academic_year_id", "classroom_id", "day_of_week", "period_number",
            unique=True,
            postgresql_where=text("schedule_status = 'active' AND classroom_id IS NOT NULL"),
        ),
        Index(
            "timetable_section_conflict_uq",
            "tenant_id", "academic_year_id", "section_id", "day_of_week", "period_number",
            unique=True,
            postgresql_where=text("schedule_status = 'active'"),
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    subject_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    classroom_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    day_of_week: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    period_number: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    schedule_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")
    effective_from: Mapped[date | None] = mapped_column(Date)
    effective_to: Mapped[date | None] = mapped_column(Date)


class TimetableSubstitution(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "timetable_substitutions"
    __table_args__ = (
        CheckConstraint("substitute_teacher_id <> original_teacher_id", name="different_teacher"),
        CheckConstraint("status IN ('pending','approved','completed','cancelled')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "timetable_slot_id"],
            ["sms.timetable_slots.tenant_id", "sms.timetable_slots.id"],
            ondelete="CASCADE",
            name="timetable_substitutions_slot_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "original_teacher_id"],
            ["sms.teachers.tenant_id", "sms.teachers.id"],
            name="timetable_substitutions_orig_teacher_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "substitute_teacher_id"],
            ["sms.teachers.tenant_id", "sms.teachers.id"],
            name="timetable_substitutions_sub_teacher_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "approved_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="timetable_substitutions_approver_fkey",
        ),
        {"schema": "sms"},
    )

    timetable_slot_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    substitution_date: Mapped[date] = mapped_column(Date, nullable=False)
    original_teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    substitute_teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending")
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class StudentAttendance(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "student_attendance"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="student_attendance_tenant_id_id_key"),
        CheckConstraint(
            "status IN ('present','absent','late','half_day','excused')",
            name="status",
        ),
        CheckConstraint(
            "source IN ('manual','qr','rfid','biometric')",
            name="source",
        ),
        CheckConstraint(
            "notification_status IN ('pending','sent','failed','not_required')",
            name="notification_status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="student_attendance_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="student_attendance_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="student_attendance_section_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "timetable_slot_id"],
            ["sms.timetable_slots.tenant_id", "sms.timetable_slots.id"],
            name="student_attendance_slot_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "recorded_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="student_attendance_recorder_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "corrected_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="student_attendance_corrector_fkey",
        ),
        Index(
            "student_attendance_daily_uq",
            "tenant_id", "student_id", "attendance_date",
            unique=True,
            postgresql_where=text("period_number IS NULL"),
        ),
        Index(
            "student_attendance_period_uq",
            "tenant_id", "student_id", "attendance_date", "period_number",
            unique=True,
            postgresql_where=text("period_number IS NOT NULL"),
        ),
        Index("student_attendance_section_date_idx", "tenant_id", "section_id", "attendance_date"),
        {"schema": "sms"},
    )

    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    timetable_slot_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    attendance_date: Mapped[date] = mapped_column(Date, nullable=False)
    period_number: Mapped[int | None] = mapped_column(SmallInteger)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    check_in_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    check_out_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    absence_reason: Mapped[str | None] = mapped_column(Text)
    recorded_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    source: Mapped[str] = mapped_column(String(20), nullable=False, server_default="manual")
    notification_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="not_required")
    correction_reason: Mapped[str | None] = mapped_column(Text)
    corrected_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    corrected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AttendanceCorrection(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "attendance_corrections"
    __table_args__ = (
        CheckConstraint("subject_type IN ('student','employee')", name="subject_type"),
        ForeignKeyConstraint(
            ["tenant_id", "student_attendance_id"],
            ["sms.student_attendance.tenant_id", "sms.student_attendance.id"],
            name="attendance_corrections_student_att_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "corrected_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="attendance_corrections_user_fkey",
        ),
        {"schema": "sms"},
    )

    subject_type: Mapped[str] = mapped_column(String(20), nullable=False)
    student_attendance_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    employee_attendance_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    old_status: Mapped[str] = mapped_column(String(20), nullable=False)
    new_status: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    corrected_by_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    corrected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
