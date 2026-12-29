"""Phase 5 SQLAlchemy models: LMS, sports & activities, communication/notifications, AI & analytics."""
import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, SoftDeleteMixin, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin


# ---------------- Learning Management System ----------------

class LmsCourse(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "lms_courses"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="lms_courses_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "academic_year_id", "course_code", name="lms_courses_code_key"),
        CheckConstraint("status IN ('draft','published','archived')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="lms_courses_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="lms_courses_section_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "subject_id"],
            ["sms.subjects.tenant_id", "sms.subjects.id"],
            name="lms_courses_subject_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "teacher_id"],
            ["sms.teachers.tenant_id", "sms.teachers.id"],
            name="lms_courses_teacher_fkey",
        ),
        {"schema": "sms"},
    )

    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    subject_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    course_code: Mapped[str] = mapped_column(String(40), nullable=False)
    course_title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")


class LmsMaterial(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "lms_materials"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="lms_materials_tenant_id_id_key"),
        CheckConstraint("material_type IN ('document','video','link','slide','audio','note')", name="material_type"),
        ForeignKeyConstraint(
            ["tenant_id", "course_id"],
            ["sms.lms_courses.tenant_id", "sms.lms_courses.id"],
            ondelete="CASCADE",
            name="lms_materials_course_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "lesson_plan_id"],
            ["sms.lesson_plans.tenant_id", "sms.lesson_plans.id"],
            name="lms_materials_lesson_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "created_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="lms_materials_creator_fkey",
        ),
        {"schema": "sms"},
    )

    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    lesson_plan_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    material_type: Mapped[str] = mapped_column(String(20), nullable=False)
    content_url: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    scheduled_publish_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    sequence_order: Mapped[int] = mapped_column(Integer, nullable=False, server_default="1")
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class LmsAssignment(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "lms_assignments"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="lms_assignments_tenant_id_id_key"),
        CheckConstraint("assessment_type IN ('assignment','quiz','project','homework')", name="assessment_type"),
        CheckConstraint("status IN ('draft','published','closed')", name="status"),
        CheckConstraint("max_marks >= 0", name="max_marks_nonneg"),
        ForeignKeyConstraint(
            ["tenant_id", "course_id"],
            ["sms.lms_courses.tenant_id", "sms.lms_courses.id"],
            ondelete="CASCADE",
            name="lms_assignments_course_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "created_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="lms_assignments_creator_fkey",
        ),
        {"schema": "sms"},
    )

    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    assessment_type: Mapped[str] = mapped_column(String(20), nullable=False, server_default="assignment")
    instructions: Mapped[str | None] = mapped_column(Text)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    max_marks: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False, server_default="100")
    attachment_url: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="draft")
    created_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class LmsSubmission(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "lms_submissions"
    __table_args__ = (
        UniqueConstraint("tenant_id", "assignment_id", "student_id", name="lms_submissions_unique_key"),
        CheckConstraint(
            "status IN ('pending','submitted','late','graded','resubmit_requested')",
            name="status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "assignment_id"],
            ["sms.lms_assignments.tenant_id", "sms.lms_assignments.id"],
            ondelete="CASCADE",
            name="lms_submissions_assign_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="lms_submissions_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "graded_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="lms_submissions_grader_fkey",
        ),
        {"schema": "sms"},
    )

    assignment_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    submission_url: Mapped[str | None] = mapped_column(Text)
    submission_text: Mapped[str | None] = mapped_column(Text)
    marks_awarded: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    feedback: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(25), nullable=False, server_default="submitted")
    graded_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    graded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class LmsProgress(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "lms_progress"
    __table_args__ = (
        CheckConstraint("progress_pct BETWEEN 0 AND 100", name="pct_range"),
        ForeignKeyConstraint(
            ["tenant_id", "course_id"],
            ["sms.lms_courses.tenant_id", "sms.lms_courses.id"],
            ondelete="CASCADE",
            name="lms_progress_course_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            ondelete="CASCADE",
            name="lms_progress_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "material_id"],
            ["sms.lms_materials.tenant_id", "sms.lms_materials.id"],
            ondelete="CASCADE",
            name="lms_progress_material_fkey",
        ),
        Index(
            "lms_progress_unique_idx",
            "tenant_id", "course_id", "student_id", text("COALESCE(material_id, '00000000-0000-0000-0000-000000000000'::uuid)"),
            unique=True,
        ),
        {"schema": "sms"},
    )

    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    material_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    progress_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, server_default="0")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_accessed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


# ---------------- Sports & Activities ----------------

class SportsActivity(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "sports_activities"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="sports_activities_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "activity_code", name="sports_activities_code_key"),
        CheckConstraint(
            "activity_type IN ('sport','club','cultural','coaching','leadership')",
            name="activity_type",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="sports_activities_branch_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "coach_employee_id"],
            ["sms.employees.tenant_id", "sms.employees.id"],
            name="sports_activities_coach_fkey",
        ),
        {"schema": "sms"},
    )

    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    activity_code: Mapped[str] = mapped_column(String(30), nullable=False)
    activity_name: Mapped[str] = mapped_column(String(120), nullable=False)
    activity_type: Mapped[str] = mapped_column(String(20), nullable=False, server_default="sport")
    coach_employee_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    training_schedule: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    venue: Mapped[str | None] = mapped_column(String(120))
    max_participants: Mapped[int | None] = mapped_column(Integer)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class SportsParticipation(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "sports_participations"
    __table_args__ = (
        UniqueConstraint(
            "tenant_id", "activity_id", "student_id", "academic_year_id",
            name="sports_participations_unique_key",
        ),
        CheckConstraint("status IN ('active','inactive','completed')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "activity_id"],
            ["sms.sports_activities.tenant_id", "sms.sports_activities.id"],
            name="sports_part_activity_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="sports_part_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="sports_part_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "consent_record_id"],
            ["sms.consent_records.tenant_id", "sms.consent_records.id"],
            name="sports_part_consent_fkey",
        ),
        {"schema": "sms"},
    )

    activity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    role_in_team: Mapped[str | None] = mapped_column(String(60))
    joined_date: Mapped[date] = mapped_column(Date, nullable=False, server_default=func.current_date())
    consent_record_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")
    fitness_notes: Mapped[str | None] = mapped_column(Text)


class SportsEvent(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "sports_events"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="sports_events_tenant_id_id_key"),
        CheckConstraint(
            "event_type IN ('training','match','tournament','annual_day','coaching_camp')",
            name="event_type",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "activity_id"],
            ["sms.sports_activities.tenant_id", "sms.sports_activities.id"],
            name="sports_events_activity_fkey",
        ),
        {"schema": "sms"},
    )

    activity_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    event_name: Mapped[str] = mapped_column(String(160), nullable=False)
    event_date: Mapped[date] = mapped_column(Date, nullable=False)
    location: Mapped[str | None] = mapped_column(String(160))
    event_type: Mapped[str] = mapped_column(String(25), nullable=False, server_default="match")
    description: Mapped[str | None] = mapped_column(Text)


class SportsAchievement(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "sports_achievements"
    __table_args__ = (
        CheckConstraint(
            "level IN ('school','inter_school','district','state','national','international')",
            name="level",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="sports_ach_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "activity_id"],
            ["sms.sports_activities.tenant_id", "sms.sports_activities.id"],
            name="sports_ach_activity_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "event_id"],
            ["sms.sports_events.tenant_id", "sms.sports_events.id"],
            name="sports_ach_event_fkey",
        ),
        {"schema": "sms"},
    )

    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    activity_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    event_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    achievement_title: Mapped[str] = mapped_column(String(200), nullable=False)
    position_rank: Mapped[str | None] = mapped_column(String(40))
    level: Mapped[str] = mapped_column(String(25), nullable=False, server_default="school")
    achieved_date: Mapped[date] = mapped_column(Date, nullable=False)
    certificate_url: Mapped[str | None] = mapped_column(Text)
    remarks: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


# ---------------- Communication & Notifications ----------------

class Notification(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "notifications"
    __table_args__ = (
        CheckConstraint(
            "notification_type IN ('info','announcement','emergency','attendance','fee','exam','leave','transport','system')",
            name="notification_type",
        ),
        CheckConstraint(
            "delivery_channel IN ('in_app','email','sms','whatsapp','push')",
            name="delivery_channel",
        ),
        CheckConstraint(
            "delivery_status IN ('queued','sent','delivered','read','failed')",
            name="delivery_status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "sender_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="notifications_sender_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "recipient_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="notifications_recipient_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "target_section_id"],
            ["sms.sections.tenant_id", "sms.sections.id"],
            name="notifications_section_fkey",
        ),
        Index("notifications_recipient_idx", "tenant_id", "recipient_user_id", text("created_at DESC")),
        {"schema": "sms"},
    )

    sender_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    recipient_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    target_role_code: Mapped[str | None] = mapped_column(
        String(40), ForeignKey("sms.roles.role_code")
    )
    target_section_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message_body: Mapped[str] = mapped_column(Text, nullable=False)
    notification_type: Mapped[str] = mapped_column(String(25), nullable=False, server_default="info")
    delivery_channel: Mapped[str] = mapped_column(String(20), nullable=False, server_default="in_app")
    delivery_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="queued")
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    metadata_: Mapped[dict] = mapped_column(
        "metadata", JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class ConversationThread(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "conversation_threads"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="conv_threads_tenant_id_id_key"),
        CheckConstraint(
            "thread_type IN ('parent_teacher','support','announcement_reply','general')",
            name="thread_type",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="conv_threads_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "created_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="conv_threads_creator_fkey",
        ),
        {"schema": "sms"},
    )

    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    thread_type: Mapped[str] = mapped_column(String(25), nullable=False, server_default="parent_teacher")
    student_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    created_by_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    is_closed: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    last_message_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class ConversationParticipant(TenantMixin, Base):
    __tablename__ = "conversation_participants"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "thread_id"],
            ["sms.conversation_threads.tenant_id", "sms.conversation_threads.id"],
            ondelete="CASCADE",
            name="conv_part_thread_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            ondelete="CASCADE",
            name="conv_part_user_fkey",
        ),
        {"schema": "sms"},
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    thread_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    last_read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ConversationMessage(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "conversation_messages"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "thread_id"],
            ["sms.conversation_threads.tenant_id", "sms.conversation_threads.id"],
            ondelete="CASCADE",
            name="conv_msg_thread_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "sender_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="conv_msg_sender_fkey",
        ),
        Index("conv_msg_thread_time_idx", "tenant_id", "thread_id", "created_at"),
        {"schema": "sms"},
    )

    thread_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    sender_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    message_text: Mapped[str | None] = mapped_column(Text)
    voice_note_ref: Mapped[str | None] = mapped_column(Text)
    voice_duration_sec: Mapped[int | None] = mapped_column(Integer)
    language_code: Mapped[str] = mapped_column(String(12), nullable=False, server_default="en")
    translated_metadata: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


# ---------------- AI & Analytics (privacy-minimized) ----------------

class AiRequest(UUIDPrimaryKeyMixin, TenantMixin, Base):
    """Privacy-minimized AI execution log (never store unnecessary student PII here)."""

    __tablename__ = "ai_requests"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="ai_requests_tenant_id_id_key"),
        CheckConstraint(
            "execution_status IN ('queued','running','succeeded','failed','blocked')",
            name="execution_status",
        ),
        CheckConstraint(
            "human_review_status IN ('not_required','pending_review','approved','rejected')",
            name="human_review_status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "requested_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="ai_requests_user_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "reviewed_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="ai_requests_reviewer_fkey",
        ),
        Index("ai_requests_tenant_time_idx", "tenant_id", text("created_at DESC")),
        {"schema": "sms"},
    )

    requested_by_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    module_code: Mapped[str] = mapped_column(
        String(40), ForeignKey("sms.modules.module_code"), nullable=False
    )
    provider: Mapped[str] = mapped_column(String(40), nullable=False)
    model_name: Mapped[str] = mapped_column(String(80), nullable=False)
    execution_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="queued")
    prompt_tokens: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    completion_tokens: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    human_review_status: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default="not_required"
    )
    reviewed_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    sanitized_metadata: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class AiQuestionPaper(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "ai_question_papers"
    __table_args__ = (
        CheckConstraint(
            "review_status IN ('draft','pending_review','approved','rejected','published')",
            name="review_status",
        ),
        CheckConstraint(
            "education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')",
            name="education_board",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "ai_request_id"],
            ["sms.ai_requests.tenant_id", "sms.ai_requests.id"],
            name="ai_qp_request_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "subject_id"],
            ["sms.subjects.tenant_id", "sms.subjects.id"],
            name="ai_qp_subject_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "class_id"],
            ["sms.classes.tenant_id", "sms.classes.id"],
            name="ai_qp_class_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "exam_id"],
            ["sms.exams.tenant_id", "sms.exams.id"],
            name="ai_qp_exam_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "reviewed_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="ai_qp_reviewer_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "created_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="ai_qp_creator_fkey",
        ),
        {"schema": "sms"},
    )

    ai_request_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    subject_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    class_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    exam_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    education_board: Mapped[str] = mapped_column(String(30), nullable=False, server_default="OTHER")
    difficulty_profile: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    document_url: Mapped[str | None] = mapped_column(Text)
    review_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="pending_review")
    reviewed_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_by_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)


class StudentEarlyWarning(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "student_early_warnings"
    __table_args__ = (
        CheckConstraint(
            "risk_category IN ('attendance','academic','behavioral','fee_stress','combined')",
            name="risk_category",
        ),
        CheckConstraint("risk_score BETWEEN 0 AND 100", name="risk_score_range"),
        CheckConstraint("risk_level IN ('low','moderate','high','critical')", name="risk_level"),
        CheckConstraint(
            "human_review_status IN ('pending_review','acknowledged','intervened','dismissed')",
            name="human_review_status",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "student_id"],
            ["sms.students.tenant_id", "sms.students.id"],
            name="early_warn_student_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "academic_year_id"],
            ["sms.academic_years.tenant_id", "sms.academic_years.id"],
            name="early_warn_year_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "ai_request_id"],
            ["sms.ai_requests.tenant_id", "sms.ai_requests.id"],
            name="early_warn_ai_req_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "reviewed_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="early_warn_reviewer_fkey",
        ),
        Index("early_warn_student_level_idx", "tenant_id", "student_id", "risk_level"),
        {"schema": "sms"},
    )

    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    ai_request_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    risk_category: Mapped[str] = mapped_column(String(25), nullable=False)
    risk_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    risk_level: Mapped[str] = mapped_column(String(15), nullable=False)
    indicator_summary: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    human_review_status: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default="pending_review"
    )
    reviewed_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    action_taken: Mapped[str | None] = mapped_column(Text)
