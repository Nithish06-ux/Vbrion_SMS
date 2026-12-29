"""Pydantic v2 request and response schemas for Auth, Users, and RBAC (never exposing hashes or digests)."""
from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _validate_email(value: str) -> str:
    cleaned = value.strip().lower()
    if any(c.isspace() for c in cleaned) or cleaned.count("@") != 1 or not cleaned.split("@")[0] or "@" not in cleaned or "." not in cleaned.split("@", 1)[-1]:
        raise ValueError("Invalid email address")
    return cleaned


class LoginRequest(BaseModel):
    school_code: str | None = Field(default=None, max_length=40)
    email: str = Field(..., min_length=3, max_length=254)
    password: str = Field(..., min_length=1, max_length=256)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _validate_email(v)


class RefreshRequest(BaseModel):
    refresh_token: str | None = None


class ForgotPasswordRequest(BaseModel):
    school_code: str = Field(..., min_length=1, max_length=40)
    email: str = Field(..., min_length=3, max_length=254)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _validate_email(v)


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=16, max_length=512)
    new_password: str = Field(..., min_length=8, max_length=256)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=256)
    new_password: str = Field(..., min_length=8, max_length=256)


class BranchSummary(BaseModel):
    id: UUID
    branch_code: str
    branch_name: str


class SchoolSummary(BaseModel):
    id: UUID
    school_code: str
    display_name: str
    education_board: str
    logo_url: str | None = None
    status: str


class PublicSchoolOption(BaseModel):
    school_code: str
    display_name: str
    education_board: str
    logo_url: str | None = None


class AuthenticatedUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID | None = None
    full_name: str
    email: str | None = None
    phone: str | None = None
    profile_image_url: str | None = None
    preferred_language: str = "en"
    is_active: bool = True
    is_platform_admin: bool = False
    email_verified_at: datetime | None = None
    last_login_at: datetime | None = None
    roles: list[str] = Field(default_factory=list)
    permissions: list[str] = Field(default_factory=list)
    branches: list[BranchSummary] = Field(default_factory=list)
    enabled_modules: list[str] = Field(default_factory=list)
    school: SchoolSummary | None = None
    dashboard_path: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    csrf_token: str
    user: AuthenticatedUserOut


class UserCreateRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=160)
    email: str = Field(..., min_length=3, max_length=254)
    phone: str | None = Field(default=None, max_length=25)
    password: str = Field(..., min_length=8, max_length=256)
    primary_branch_id: UUID | None = None
    preferred_language: str = Field(default="en", max_length=12)
    roles: list[str] = Field(..., min_length=1)
    branch_ids: list[UUID] = Field(default_factory=list)

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return _validate_email(v)


class UserUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)
    phone: str | None = Field(default=None, max_length=25)
    profile_image_url: str | None = None
    preferred_language: str | None = Field(default=None, max_length=12)
    primary_branch_id: UUID | None = None
    branch_ids: list[UUID] | None = None


class UserStatusRequest(BaseModel):
    is_active: bool


class UserRolesRequest(BaseModel):
    roles: list[str] = Field(..., min_length=1)


class UserActivityItem(BaseModel):
    id: UUID
    action: str
    entity_type: str
    entity_id: UUID | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    occurred_at: datetime


class UserListItem(BaseModel):
    id: UUID
    tenant_id: UUID
    full_name: str
    email: str | None = None
    phone: str | None = None
    preferred_language: str
    account_status: str
    is_active: bool
    email_verified_at: datetime | None = None
    last_login_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    roles: list[str] = Field(default_factory=list)
    branches: list[BranchSummary] = Field(default_factory=list)


class UserDetailOut(UserListItem):
    activity: list[UserActivityItem] = Field(default_factory=list)


class UserListSummary(BaseModel):
    total: int
    active: int
    inactive: int


class UserListResponse(BaseModel):
    items: list[UserListItem]
    total: int
    page: int
    page_size: int
    summary: UserListSummary


class RoleOut(BaseModel):
    role_code: str
    role_name: str
    description: str
    permission_count: int = 0


class PermissionOut(BaseModel):
    permission_code: str
    description: str


class RolePermissionsUpdateRequest(BaseModel):
    permissions: list[str] = Field(default_factory=list)


class MessageResponse(BaseModel):
    message: str
    reset_token_preview: str | None = None  # Returned ONLY when DEMO_MODE=true in dev


class ProfileEdit(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    full_name: str = Field(min_length=2, max_length=160)
    preferred_language: str | None = Field(default=None, min_length=2, max_length=12)
