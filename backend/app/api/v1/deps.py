"""FastAPI authentication, CSRF protection, tenant RLS session, and RBAC permission dependencies."""
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Callable
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection

from app.core.config import get_settings
from app.core.security import (
    ACCESS_COOKIE_NAME,
    CSRF_COOKIE_NAME,
    CSRF_HEADER_NAME,
    decode_access_token,
)

settings = get_settings()

# Owner engine is used ONLY for platform_admins / initial login school lookup / DDL.
owner_engine = create_engine(
    settings.sqlalchemy_migration_url,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
    pool_pre_ping=True,
    future=True,
    connect_args={"options": f"-csearch_path={settings.db_schema}"},
)

# Runtime engine connects via RUNTIME_DATABASE_URL when configured, otherwise drops to
# sms_backend_runtime via SET LOCAL ROLE inside every tenant_conn() transaction!
runtime_engine = (
    create_engine(
        settings.sqlalchemy_runtime_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_pre_ping=True,
        future=True,
        connect_args={"options": f"-csearch_path={settings.db_schema}"},
    )
    if settings.runtime_database_url
    else owner_engine
)


@contextmanager
def tenant_conn(tenant_id: UUID | str) -> Generator[Connection, None, None]:
    """Open a transaction scoped strictly to `tenant_id` under non-privileged `sms_backend_runtime`."""
    validated_tid = str(UUID(str(tenant_id)))
    with runtime_engine.begin() as conn:
        if not settings.runtime_database_url:
            conn.execute(text("SET LOCAL ROLE sms_backend_runtime"))
        conn.execute(text("SELECT set_config('sms.tenant_id', :tid, true)"), {"tid": validated_tid})
        if conn.execute(text("SELECT rolsuper OR rolbypassrls OR has_table_privilege(current_user, 'sms.platform_admins', 'SELECT') FROM pg_roles WHERE rolname=current_user")).scalar_one():
            raise RuntimeError("Unsafe tenant runtime privileges")
        yield conn


@dataclass
class Principal:
    user_id: UUID
    tenant_id: UUID | None
    full_name: str
    email: str | None
    is_platform_admin: bool
    roles: list[str] = field(default_factory=list)
    permissions: set[str] = field(default_factory=set)
    branch_ids: list[UUID] = field(default_factory=list)
    enabled_modules: list[str] = field(default_factory=list)
    auth_via_cookie: bool = False


def _extract_token(request: Request) -> tuple[str | None, bool]:
    auth_header = request.headers.get("authorization")
    if auth_header and auth_header.lower().startswith("bearer "):
        return auth_header[7:].strip(), False
    cookie_token = request.cookies.get(ACCESS_COOKIE_NAME)
    if cookie_token:
        return cookie_token, True
    return None, False


def _verify_csrf_if_needed(request: Request, auth_via_cookie: bool) -> None:
    if not auth_via_cookie:
        return
    if request.method.upper() in ("GET", "HEAD", "OPTIONS"):
        return
    csrf_cookie = request.cookies.get(CSRF_COOKIE_NAME)
    csrf_header = request.headers.get(CSRF_HEADER_NAME)
    if not csrf_cookie or not csrf_header or csrf_cookie != csrf_header:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF validation failed.",
        )


def get_current_principal(request: Request) -> Principal:
    token, via_cookie = _extract_token(request)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")

    _verify_csrf_if_needed(request, via_cookie)

    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Access token expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token.")

    try:
        uid = UUID(payload["sub"])
    except (KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject.")

    sid = payload.get("sid")
    if not sid:
        raise HTTPException(401, "Session required")
    is_platform_admin = bool(payload.get("is_platform_admin"))

    if is_platform_admin:
        with owner_engine.connect() as conn:
            row = conn.execute(
                text("SELECT id, full_name, email, is_active FROM sms.platform_admins WHERE id = :id AND EXISTS (SELECT 1 FROM sms.platform_refresh_sessions WHERE id=:sid AND platform_admin_id=:id AND revoked_at IS NULL AND expires_at>now())"),
                {"id": uid, "sid": sid},
            ).mappings().first()
        if not row or not row["is_active"]:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account inactive or not found.")
        if row["email"].lower().endswith("@school.test") and not settings.demo_enabled:
            raise HTTPException(401, "Demo account unavailable")
        return Principal(
            user_id=row["id"],
            tenant_id=None,
            full_name=row["full_name"],
            email=row["email"],
            is_platform_admin=True,
            roles=["super_admin"],
            permissions={"platform.*"},
            auth_via_cookie=via_cookie,
        )

    tid_raw = payload.get("tid")
    if not tid_raw:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Tenant context missing.")
    try:
        tid = UUID(tid_raw)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid tenant context.")

    # Verify school is active via owner lookup (schools is a platform table)
    with owner_engine.connect() as conn:
        school_status = conn.execute(
            text("SELECT status FROM sms.schools WHERE id = :tid AND deleted_at IS NULL"),
            {"tid": tid},
        ).scalar_one_or_none()
    if school_status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="School account is inactive or suspended.")

    # Load user, roles, permissions, branches, and enabled modules strictly under RLS
    with tenant_conn(tid) as conn:
        user_row = conn.execute(
            text(
                "SELECT id, tenant_id, full_name, email, is_active, account_status, deleted_at "
                "FROM sms.users WHERE id = :uid AND account_status='active' AND EXISTS (SELECT 1 FROM sms.refresh_sessions WHERE id=:sid AND user_id=:uid AND revoked_at IS NULL AND expires_at>now())"
            ),
            {"uid": uid, "sid": sid},
        ).mappings().first()
        if not user_row or not user_row["is_active"] or user_row["deleted_at"] is not None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account inactive or deactivated.")

        if (user_row["email"] or "").lower().endswith("@school.test") and not settings.demo_enabled:
            raise HTTPException(401, "Demo account unavailable")
        roles = list(
            conn.execute(
                text("SELECT role_code FROM sms.user_roles WHERE user_id = :uid ORDER BY role_code"),
                {"uid": uid},
            ).scalars().all()
        )
        perms = set(
            conn.execute(
                text(
                    "SELECT DISTINCT rp.permission_code FROM sms.user_roles ur "
                    "JOIN sms.effective_permissions rp ON rp.role_code = ur.role_code "
                    "WHERE ur.user_id = :uid"
                ),
                {"uid": uid},
            ).scalars().all()
        )
        branch_ids = list(
            conn.execute(
                text("SELECT branch_id FROM sms.user_branches WHERE user_id = :uid"),
                {"uid": uid},
            ).scalars().all()
        )
        enabled_modules = list(
            conn.execute(
                text("SELECT module_code FROM sms.tenant_modules WHERE is_enabled = true AND coalesce(config->>'school_disabled','false') <> 'true' ORDER BY module_code")
            ).scalars().all()
        )

    return Principal(
        user_id=user_row["id"],
        tenant_id=user_row["tenant_id"],
        full_name=user_row["full_name"],
        email=user_row["email"],
        is_platform_admin=False,
        roles=roles,
        permissions=perms,
        branch_ids=branch_ids,
        enabled_modules=enabled_modules,
        auth_via_cookie=via_cookie,
    )


def require_platform_admin(principal: Principal = Depends(get_current_principal)) -> Principal:
    if not principal.is_platform_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Platform Super Admin access required.",
        )
    return principal


def require_school_user(principal: Principal = Depends(get_current_principal)) -> Principal:
    if principal.is_platform_admin or principal.tenant_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="School tenant user context required.",
        )
    return principal


def require_permissions(*required: str) -> Callable[..., Principal]:
    def _dependency(principal: Principal = Depends(get_current_principal)) -> Principal:
        if principal.is_platform_admin:
            raise HTTPException(403, "School membership required")
        if "admin" not in principal.roles:
            raise HTTPException(403, "School administrator required")
        missing = [p for p in required if p not in principal.permissions]
        if missing:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission(s): {', '.join(missing)}",
            )
        return principal

    return _dependency


def write_audit(
    conn: Connection,
    tenant_id: UUID,
    actor_user_id: UUID | None,
    action: str,
    entity_type: str,
    entity_id: UUID | None = None,
    metadata: dict | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> None:
    import ipaddress
    import json

    safe_ip: str | None = None
    if ip_address:
        try:
            safe_ip = str(ipaddress.ip_address(ip_address))
        except ValueError:
            safe_ip = None

    conn.execute(
        text(
            "INSERT INTO sms.audit_logs "
            "(tenant_id, actor_user_id, action, entity_type, entity_id, metadata, ip_address, user_agent) "
            "VALUES (:tid, :actor, :action, :etype, :eid, CAST(:meta AS jsonb), CAST(:ip AS inet), :ua)"
        ),
        {
            "tid": tenant_id,
            "actor": actor_user_id,
            "action": action,
            "etype": entity_type,
            "eid": entity_id,
            "meta": json.dumps(metadata or {}),
            "ip": safe_ip,
            "ua": user_agent,
        },
    )
