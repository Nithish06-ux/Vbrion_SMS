"""Phase 1 SQLAlchemy models: Tenant management, auth, RBAC, driver access, security, and audit."""
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    LargeBinary,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import CHAR, INET, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, SoftDeleteMixin, TenantMixin, TimestampMixin, UUIDPrimaryKeyMixin


class School(UUIDPrimaryKeyMixin, SoftDeleteMixin, Base):
    __tablename__ = "schools"
    __table_args__ = (
        CheckConstraint("school_code ~ '^[a-z0-9][a-z0-9_-]*$'", name="school_code_format"),
        CheckConstraint(
            "education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')",
            name="education_board",
        ),
        CheckConstraint(
            "status IN ('active','suspended','inactive')",
            name="status",
        ),
        CheckConstraint(
            "establishment_year IS NULL OR (establishment_year BETWEEN 1800 AND 2100)",
            name="establishment_year",
        ),
        {"schema": "sms"},
    )

    school_code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    display_name: Mapped[str] = mapped_column(String(200), nullable=False)
    education_board: Mapped[str] = mapped_column(String(30), nullable=False, server_default="OTHER")
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")
    registration_number: Mapped[str | None] = mapped_column(String(100))
    affiliation_number: Mapped[str | None] = mapped_column(String(100))
    school_type: Mapped[str | None] = mapped_column(String(50))
    establishment_year: Mapped[int | None] = mapped_column(SmallInteger)
    website: Mapped[str | None] = mapped_column(Text)
    city: Mapped[str | None] = mapped_column(String(100))
    district: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(100))
    country: Mapped[str] = mapped_column(String(100), nullable=False, server_default="India")
    postal_code: Mapped[str | None] = mapped_column(String(20))
    principal_name: Mapped[str | None] = mapped_column(String(160))
    principal_email: Mapped[str | None] = mapped_column(Text)
    principal_phone: Mapped[str | None] = mapped_column(String(25))
    logo_url: Mapped[str | None] = mapped_column(Text)
    subscription_plan: Mapped[str] = mapped_column(String(40), nullable=False, server_default="standard")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class SchoolSetting(Base):
    __tablename__ = "school_settings"
    __table_args__ = (
        CheckConstraint("jsonb_typeof(settings) = 'object'", name="settings_is_object"),
        {"schema": "sms"},
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sms.schools.id"), primary_key=True
    )
    time_zone: Mapped[str] = mapped_column(Text, nullable=False, server_default="Asia/Kolkata")
    preferred_language: Mapped[str] = mapped_column(String(12), nullable=False, server_default="en")
    currency_code: Mapped[str] = mapped_column(CHAR(3), nullable=False, server_default="INR")
    contact_email: Mapped[str | None] = mapped_column(Text)
    contact_phone: Mapped[str | None] = mapped_column(Text)
    address: Mapped[str | None] = mapped_column(Text)
    settings: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class Branch(UUIDPrimaryKeyMixin, TenantMixin, SoftDeleteMixin, Base):
    __tablename__ = "branches"
    __table_args__ = (
        UniqueConstraint("tenant_id", "branch_code", name="branches_tenant_id_branch_code_key"),
        UniqueConstraint("tenant_id", "id", name="branches_tenant_id_id_key"),
        {"schema": "sms"},
    )

    branch_code: Mapped[str] = mapped_column(String(40), nullable=False)
    branch_name: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(String(25))
    email: Mapped[str | None] = mapped_column(Text)
    city: Mapped[str | None] = mapped_column(String(100))
    district: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(100))
    country: Mapped[str | None] = mapped_column(String(100))
    postal_code: Mapped[str | None] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class AcademicYear(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "academic_years"
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="date_range"),
        CheckConstraint("status IN ('planned','active','closed','archived')", name="status"),
        UniqueConstraint("tenant_id", "id", name="academic_years_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "year_name", name="academic_years_tenant_id_year_name_key"),
        Index(
            "academic_one_current_per_school",
            "tenant_id",
            unique=True,
            postgresql_where=text("is_current"),
        ),
        {"schema": "sms"},
    )

    year_name: Mapped[str] = mapped_column(String(40), nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class Role(Base):
    __tablename__ = "roles"
    __table_args__ = ({"schema": "sms"},)

    role_code: Mapped[str] = mapped_column(String(40), primary_key=True)
    role_name: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class Permission(Base):
    __tablename__ = "permissions"
    __table_args__ = ({"schema": "sms"},)

    permission_code: Mapped[str] = mapped_column(String(80), primary_key=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class RolePermission(Base):
    __tablename__ = "role_permissions"
    __table_args__ = ({"schema": "sms"},)

    role_code: Mapped[str] = mapped_column(
        String(40), ForeignKey("sms.roles.role_code"), primary_key=True
    )
    permission_code: Mapped[str] = mapped_column(
        String(80), ForeignKey("sms.permissions.permission_code"), primary_key=True
    )


class User(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email IS NOT NULL OR phone IS NOT NULL", name="contact_required"),
        CheckConstraint("email IS NULL OR length(btrim(email)) > 0", name="email_nonempty"),
        CheckConstraint("phone IS NULL OR length(btrim(phone)) > 0", name="phone_nonempty"),
        CheckConstraint("length(password_hash) > 0", name="password_hash_nonempty"),
        CheckConstraint(
            "account_status IN ('active','invited','locked','suspended','deactivated')",
            name="account_status",
        ),
        UniqueConstraint("tenant_id", "id", name="users_tenant_id_id_key"),
        ForeignKeyConstraint(
            ["tenant_id", "primary_branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            name="users_primary_branch_fkey",
        ),
        Index(
            "users_tenant_email_uq",
            "tenant_id",
            text("lower(btrim(email))"),
            unique=True,
            postgresql_where=text("email IS NOT NULL"),
        ),
        Index(
            "users_tenant_phone_uq",
            "tenant_id",
            "phone",
            unique=True,
            postgresql_where=text("phone IS NOT NULL"),
        ),
        Index("users_tenant_active_idx", "tenant_id", "is_active"),
        {"schema": "sms"},
    )

    primary_branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(String(25))
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    profile_image_url: Mapped[str | None] = mapped_column(Text)
    preferred_language: Mapped[str] = mapped_column(String(12), nullable=False, server_default="en")
    account_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class UserRole(TenantMixin, Base):
    __tablename__ = "user_roles"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            ondelete="CASCADE",
            name="user_roles_tenant_id_user_id_fkey",
        ),
        {"schema": "sms"},
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    role_code: Mapped[str] = mapped_column(
        String(40), ForeignKey("sms.roles.role_code"), primary_key=True
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class UserBranch(TenantMixin, Base):
    __tablename__ = "user_branches"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            ondelete="CASCADE",
            name="user_branches_tenant_id_user_id_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "branch_id"],
            ["sms.branches.tenant_id", "sms.branches.id"],
            ondelete="CASCADE",
            name="user_branches_tenant_id_branch_id_fkey",
        ),
        Index("user_branches_branch_idx", "tenant_id", "branch_id"),
        {"schema": "sms"},
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    branch_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)


class PlatformAdmin(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "platform_admins"
    __table_args__ = (
        CheckConstraint("length(password_hash) > 0", name="password_hash_nonempty"),
        Index("platform_admin_email_uq", text("lower(btrim(email))"), unique=True),
        {"schema": "sms"},
    )

    email: Mapped[str] = mapped_column(Text, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    profile_image_url: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class PlatformRefreshSession(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "platform_refresh_sessions"
    __table_args__ = (
        CheckConstraint("expires_at > issued_at", name="expires_after_issued"),
        CheckConstraint("revoked_at IS NULL OR revoked_at >= issued_at", name="revoked_after_issued"),
        Index("platform_refresh_sessions_admin_idx", "platform_admin_id"),
        {"schema": "sms"},
    )

    platform_admin_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sms.platform_admins.id", ondelete="CASCADE"), nullable=False
    )
    token_digest: Mapped[bytes] = mapped_column(LargeBinary, nullable=False, unique=True)
    device_info: Mapped[str | None] = mapped_column(String(200))
    ip_address: Mapped[str | None] = mapped_column(INET)
    user_agent: Mapped[str | None] = mapped_column(Text)
    rotated_from_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Module(Base):
    __tablename__ = "modules"
    __table_args__ = (
        CheckConstraint("tier BETWEEN 1 AND 4", name="tier_range"),
        {"schema": "sms"},
    )

    module_code: Mapped[str] = mapped_column(String(40), primary_key=True)
    module_name: Mapped[str] = mapped_column(String(100), nullable=False)
    tier: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    is_core: Mapped[bool | None] = mapped_column(Boolean)


class TenantModule(Base):
    __tablename__ = "tenant_modules"
    __table_args__ = (
        CheckConstraint("jsonb_typeof(config) = 'object'", name="config_is_object"),
        {"schema": "sms"},
    )

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sms.schools.id"), primary_key=True
    )
    module_code: Mapped[str] = mapped_column(
        String(40), ForeignKey("sms.modules.module_code"), primary_key=True
    )
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    config: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


class RefreshSession(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "refresh_sessions"
    __table_args__ = (
        CheckConstraint("expires_at > issued_at", name="expires_after_issued"),
        CheckConstraint("revoked_at IS NULL OR revoked_at >= issued_at", name="revoked_after_issued"),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            ondelete="CASCADE",
            name="refresh_sessions_tenant_id_user_id_fkey",
        ),
        Index("refresh_sessions_user_idx", "tenant_id", "user_id"),
        {"schema": "sms"},
    )

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    token_digest: Mapped[bytes] = mapped_column(LargeBinary, nullable=False, unique=True)
    device_info: Mapped[str | None] = mapped_column(String(200))
    ip_address: Mapped[str | None] = mapped_column(INET)
    user_agent: Mapped[str | None] = mapped_column(Text)
    rotated_from_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AuditLog(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "audit_logs"
    __table_args__ = (
        CheckConstraint("jsonb_typeof(metadata) = 'object'", name="metadata_is_object"),
        ForeignKeyConstraint(
            ["tenant_id", "actor_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="audit_logs_tenant_id_actor_user_id_fkey",
        ),
        Index("audit_logs_actor_idx", "tenant_id", "actor_user_id"),
        Index("audit_logs_tenant_time_idx", "tenant_id", text("occurred_at DESC")),
        {"schema": "sms"},
    )

    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    metadata_: Mapped[dict] = mapped_column(
        "metadata", JSONB, nullable=False, server_default=text("'{}'::jsonb")
    )
    ip_address: Mapped[str | None] = mapped_column(INET)
    user_agent: Mapped[str | None] = mapped_column(Text)
    request_id: Mapped[str | None] = mapped_column(String(100))
    before_summary: Mapped[dict | None] = mapped_column(JSONB)
    after_summary: Mapped[dict | None] = mapped_column(JSONB)
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class LoginAttempt(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "login_attempts"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            ondelete="SET NULL",
            name="login_attempts_user_fkey",
        ),
        Index("login_attempts_tenant_time_idx", "tenant_id", text("attempted_at DESC")),
        {"schema": "sms"},
    )

    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    identifier_masked: Mapped[str] = mapped_column(String(160), nullable=False)
    ip_address: Mapped[str | None] = mapped_column(INET)
    user_agent: Mapped[str | None] = mapped_column(Text)
    succeeded: Mapped[bool] = mapped_column(Boolean, nullable=False)
    failure_reason: Mapped[str | None] = mapped_column(String(80))
    attempted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class PasswordResetToken(UUIDPrimaryKeyMixin, TenantMixin, Base):
    __tablename__ = "password_reset_tokens"
    __table_args__ = (
        CheckConstraint("expires_at > created_at", name="expires_after_created"),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            ondelete="CASCADE",
            name="password_reset_tokens_user_fkey",
        ),
        {"schema": "sms"},
    )

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    token_digest: Mapped[bytes] = mapped_column(LargeBinary, nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    requested_ip: Mapped[str | None] = mapped_column(INET)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class ConsentRecord(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "consent_records"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="consent_records_tenant_id_id_key"),
        CheckConstraint(
            "consent_type IN ('medical','media','transport','sports','data_processing','ai_processing','communication')",
            name="consent_type",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "subject_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="consent_records_subject_user_fkey",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "granted_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="consent_records_granted_by_fkey",
        ),
        Index("consent_records_tenant_subject_idx", "tenant_id", "subject_entity_type", "subject_entity_id"),
        {"schema": "sms"},
    )

    subject_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    subject_entity_type: Mapped[str] = mapped_column(String(40), nullable=False)
    subject_entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    consent_type: Mapped[str] = mapped_column(String(30), nullable=False)
    is_granted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    granted_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    valid_from: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    document_url: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RegisteredDevice(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "registered_devices"
    __table_args__ = (
        UniqueConstraint("tenant_id", "device_identifier", name="registered_devices_tenant_device_key"),
        CheckConstraint(
            "platform IN ('ios','android','web','desktop','rfid_reader','biometric_terminal')",
            name="platform",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            ondelete="CASCADE",
            name="registered_devices_user_fkey",
        ),
        {"schema": "sms"},
    )

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    device_identifier: Mapped[str] = mapped_column(String(160), nullable=False)
    device_name: Mapped[str | None] = mapped_column(String(120))
    platform: Mapped[str] = mapped_column(String(30), nullable=False)
    push_token_ref: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class DataRetentionPolicy(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "data_retention_policies"
    __table_args__ = (
        UniqueConstraint("tenant_id", "entity_type", name="data_retention_policies_tenant_entity_key"),
        CheckConstraint("retention_days > 0", name="retention_days_positive"),
        CheckConstraint("action IN ('archive','anonymize','delete')", name="action"),
        ForeignKeyConstraint(
            ["tenant_id", "updated_by_user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            name="data_retention_policies_updated_by_fkey",
        ),
        {"schema": "sms"},
    )

    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    retention_days: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(String(20), nullable=False, server_default="archive")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    updated_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))


class DriverAccessProfile(UUIDPrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    """Restricted transport driver access scope keeping driver operations isolated from staff."""

    __tablename__ = "driver_access_profiles"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="driver_access_profiles_tenant_id_id_key"),
        UniqueConstraint("tenant_id", "user_id", name="driver_access_profiles_tenant_user_key"),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["sms.users.tenant_id", "sms.users.id"],
            ondelete="CASCADE",
            name="driver_access_profiles_user_fkey",
        ),
        {"schema": "sms"},
    )

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    license_class: Mapped[str | None] = mapped_column(String(30))
    license_expiry: Mapped[datetime | None] = mapped_column(DateTime(timezone=False))
    license_last4: Mapped[str | None] = mapped_column(String(8))
    can_update_gps: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    can_mark_boarding: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class TenantRolePermission(Base):
    __tablename__ = "tenant_role_permissions"
    __table_args__ = {"schema": "sms"}

    tenant_id: Mapped[UUID] = mapped_column(ForeignKey("sms.schools.id"), primary_key=True)
    role_code: Mapped[str] = mapped_column(ForeignKey("sms.roles.role_code"), primary_key=True)
    permission_code: Mapped[str] = mapped_column(ForeignKey("sms.permissions.permission_code"), primary_key=True)
    granted: Mapped[bool]
