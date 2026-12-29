from app.core.mail import deliver_reset, require_delivery
from app.api.v1.auth import _client_ip
"""School User Management API endpoints (strictly tenant-scoped under RLS)."""
from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import text

from app.api.v1.deps import Principal, require_permissions, tenant_conn, write_audit
from app.api.v1.schemas import (
    BranchSummary,
    MessageResponse,
    UserActivityItem,
    UserCreateRequest,
    UserDetailOut,
    UserListItem,
    UserListResponse,
    UserListSummary,
    UserRolesRequest,
    UserStatusRequest,
    UserUpdateRequest,
)
from app.core.config import get_settings
from app.core.security import generate_opaque_token, hash_password

router = APIRouter(tags=["Users"])

ALLOWED_SCHOOL_ROLES = {"admin", "principal", "hr", "office", "teacher", "student", "parent", "driver"}


BRANCH_SCOPE = """(
    (u.primary_branch_id IS NULL OR u.primary_branch_id = ANY(:branches))
    AND EXISTS (SELECT 1 FROM sms.user_branches b WHERE b.user_id=u.id AND b.branch_id=ANY(:branches))
    AND NOT EXISTS (SELECT 1 FROM sms.user_branches b WHERE b.user_id=u.id AND NOT (b.branch_id=ANY(:branches)))
)"""


def _check_target(conn, principal, user_id):
    if not conn.execute(text(f"SELECT 1 FROM sms.users u WHERE u.id=:uid AND {BRANCH_SCOPE} FOR UPDATE"),
                        {"uid": user_id, "branches": principal.branch_ids}).scalar():
        raise HTTPException(404, "User not found")


def _check_branches(principal, body):
    requested = set(body.branch_ids or [])
    if body.primary_branch_id:
        requested.add(body.primary_branch_id)
    if not principal.branch_ids or not requested.issubset(principal.branch_ids):
        raise HTTPException(403, "Branch outside administrative scope")


def _validate_roles(roles: list[str]) -> list[str]:
    normalized = sorted({r.strip().lower() for r in roles})
    invalid = [r for r in normalized if r not in ALLOWED_SCHOOL_ROLES]
    if not normalized or invalid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid or forbidden school role(s): {', '.join(invalid)}",
        )
    return normalized


def _load_user_item(conn, uid: UUID) -> UserListItem:
    u = conn.execute(
        text(
            "SELECT id, tenant_id, full_name, email, phone, preferred_language, account_status, "
            "is_active, email_verified_at, last_login_at, created_at, updated_at "
            "FROM sms.users WHERE id = :uid AND deleted_at IS NULL"
        ),
        {"uid": uid},
    ).mappings().first()
    if not u:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    roles = list(
        conn.execute(
            text("SELECT role_code FROM sms.user_roles WHERE user_id = :uid ORDER BY role_code"),
            {"uid": uid},
        ).scalars().all()
    )
    branches = [
        BranchSummary(id=r["id"], branch_code=r["branch_code"], branch_name=r["branch_name"])
        for r in conn.execute(
            text(
                "SELECT b.id, b.branch_code, b.branch_name "
                "FROM sms.user_branches ub JOIN sms.branches b ON b.id = ub.branch_id "
                "WHERE ub.user_id = :uid AND b.deleted_at IS NULL ORDER BY b.branch_name"
            ),
            {"uid": uid},
        ).mappings().all()
    ]
    return UserListItem(**u, roles=roles, branches=branches)


@router.get("/branches", response_model=list[BranchSummary])
def list_branches(principal: Principal = Depends(require_permissions("branches.read"))) -> list[BranchSummary]:
    assert principal.tenant_id is not None
    with tenant_conn(principal.tenant_id) as conn:
        rows = conn.execute(
            text("SELECT id, branch_code, branch_name FROM sms.branches WHERE deleted_at IS NULL ORDER BY branch_name")
        ).mappings().all()
    return [BranchSummary(**r) for r in rows if r["id"] in principal.branch_ids]


@router.get("/users", response_model=UserListResponse)
def list_users(
    search: str | None = Query(default=None, max_length=120),
    role: str | None = Query(default=None, max_length=40),
    branch_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    principal: Principal = Depends(require_permissions("users.read")),
) -> UserListResponse:
    assert principal.tenant_id is not None
    filters = ["u.deleted_at IS NULL", BRANCH_SCOPE]
    params: dict = {"branches": principal.branch_ids}

    if search:
        filters.append("(u.full_name ILIKE :q OR COALESCE(u.email,'') ILIKE :q OR COALESCE(u.phone,'') ILIKE :q)")
        params["q"] = f"%{search.strip()}%"
    if role:
        filters.append("EXISTS (SELECT 1 FROM sms.user_roles ur WHERE ur.user_id = u.id AND ur.role_code = :role)")
        params["role"] = role.strip().lower()
    if branch_id:
        filters.append("EXISTS (SELECT 1 FROM sms.user_branches ub WHERE ub.user_id = u.id AND ub.branch_id = :bid)")
        params["bid"] = branch_id
    if is_active is not None:
        filters.append("u.is_active = :active")
        params["active"] = is_active

    where_sql = " AND ".join(filters)
    offset = (page - 1) * page_size

    with tenant_conn(principal.tenant_id) as conn:
        summary_row = conn.execute(
            text(
                "SELECT count(*) AS total, "
                "count(*) FILTER (WHERE is_active) AS active, "
                "count(*) FILTER (WHERE NOT is_active) AS inactive "
                f"FROM sms.users u WHERE deleted_at IS NULL AND {BRANCH_SCOPE}"
            ), {"branches": principal.branch_ids}
        ).mappings().one()

        total_filtered = conn.execute(
            text(f"SELECT count(*) FROM sms.users u WHERE {where_sql}"),
            params,
        ).scalar_one()

        uids = list(
            conn.execute(
                text(
                    f"SELECT u.id FROM sms.users u WHERE {where_sql} "
                    "ORDER BY u.created_at DESC LIMIT :lim OFFSET :off"
                ),
                {**params, "lim": page_size, "off": offset},
            ).scalars().all()
        )
        items = [_load_user_item(conn, uid) for uid in uids]

    return UserListResponse(
        items=items,
        total=total_filtered,
        page=page,
        page_size=page_size,
        summary=UserListSummary(**summary_row),
    )


@router.post("/users", response_model=UserListItem, status_code=status.HTTP_201_CREATED)
def create_user(
    body: UserCreateRequest,
    request: Request,
    principal: Principal = Depends(require_permissions("users.manage", "roles.assign")),
) -> UserListItem:
    assert principal.tenant_id is not None
    roles = _validate_roles(body.roles)
    pw_hash = hash_password(body.password)

    with tenant_conn(principal.tenant_id) as conn:
        _check_branches(principal, body)
        dup = conn.execute(
            text("SELECT id FROM sms.users WHERE lower(btrim(email)) = :email"),
            {"email": body.email},
        ).scalar_one_or_none()
        if dup:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A user with this email already exists.")

        uid = conn.execute(
            text(
                "INSERT INTO sms.users "
                "(tenant_id, primary_branch_id, full_name, email, phone, password_hash, preferred_language, account_status, is_active) "
                "VALUES (:tid, :pbid, :name, :email, :phone, :pw, :lang, 'active', true) RETURNING id"
            ),
            {
                "tid": principal.tenant_id,
                "pbid": body.primary_branch_id,
                "name": body.full_name.strip(),
                "email": body.email,
                "phone": body.phone,
                "pw": pw_hash,
                "lang": body.preferred_language,
            },
        ).scalar_one()

        for rc in roles:
            conn.execute(
                text("INSERT INTO sms.user_roles (tenant_id, user_id, role_code) VALUES (:tid, :uid, :rc)"),
                {"tid": principal.tenant_id, "uid": uid, "rc": rc},
            )
        branch_set = set(body.branch_ids)
        if body.primary_branch_id:
            branch_set.add(body.primary_branch_id)
        if not branch_set:
            branch_set.add(principal.branch_ids[0])
        for bid in branch_set:
            conn.execute(
                text("INSERT INTO sms.user_branches (tenant_id, user_id, branch_id) VALUES (:tid, :uid, :bid) ON CONFLICT DO NOTHING"),
                {"tid": principal.tenant_id, "uid": uid, "bid": bid},
            )

        write_audit(
            conn, principal.tenant_id, principal.user_id,
            "users.create", "users", uid, {"roles": roles},
            request.client.host if request.client else None,
            request.headers.get("user-agent"),
        )
        return _load_user_item(conn, uid)


@router.get("/users/{user_id}", response_model=UserDetailOut)
def get_user(
    user_id: UUID,
    principal: Principal = Depends(require_permissions("users.read")),
) -> UserDetailOut:
    assert principal.tenant_id is not None
    with tenant_conn(principal.tenant_id) as conn:
        _check_target(conn, principal, user_id)
        item = _load_user_item(conn, user_id)
        activity = [
            UserActivityItem(
                id=r["id"],
                action=r["action"],
                entity_type=r["entity_type"],
                entity_id=r["entity_id"],
                metadata=r["metadata"] or {},
                occurred_at=r["occurred_at"],
            )
            for r in conn.execute(
                text(
                    "SELECT id, action, entity_type, entity_id, metadata, occurred_at "
                    "FROM sms.audit_logs WHERE entity_id = :uid OR actor_user_id = :uid "
                    "ORDER BY occurred_at DESC LIMIT 25"
                ),
                {"uid": user_id},
            ).mappings().all()
        ]
    return UserDetailOut(**item.model_dump(), activity=activity)


@router.patch("/users/{user_id}", response_model=UserListItem)
def update_user(
    user_id: UUID,
    body: UserUpdateRequest,
    request: Request,
    principal: Principal = Depends(require_permissions("users.manage")),
) -> UserListItem:
    assert principal.tenant_id is not None
    updates = []
    params: dict = {"uid": user_id}
    if body.full_name is not None:
        updates.append("full_name = :name")
        params["name"] = body.full_name.strip()
    if body.phone is not None:
        updates.append("phone = :phone")
        params["phone"] = body.phone
    if body.profile_image_url is not None:
        updates.append("profile_image_url = :img")
        params["img"] = body.profile_image_url
    if body.preferred_language is not None:
        updates.append("preferred_language = :lang")
        params["lang"] = body.preferred_language
    if body.primary_branch_id is not None:
        updates.append("primary_branch_id = :pbid")
        params["pbid"] = body.primary_branch_id

    with tenant_conn(principal.tenant_id) as conn:
        _check_target(conn, principal, user_id)
        _check_branches(principal, body)
        if body.branch_ids is not None or body.primary_branch_id:
            if user_id == principal.user_id:
                raise HTTPException(403, "Cannot change your own branch assignments")
            if body.branch_ids == []:
                raise HTTPException(400, "Choose at least one branch")
        if updates:
            res = conn.execute(
                text(f"UPDATE sms.users SET {', '.join(updates)} WHERE id = :uid AND deleted_at IS NULL"),
                params,
            )
            if res.rowcount == 0:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        if body.branch_ids is not None:
            conn.execute(text("DELETE FROM sms.user_branches WHERE user_id = :uid"), {"uid": user_id})
            for bid in set(body.branch_ids):
                conn.execute(
                    text("INSERT INTO sms.user_branches (tenant_id, user_id, branch_id) VALUES (:tid, :uid, :bid)"),
                    {"tid": principal.tenant_id, "uid": user_id, "bid": bid},
                )
        write_audit(
            conn, principal.tenant_id, principal.user_id,
            "users.update", "users", user_id, {"fields": list(params.keys())},
            request.client.host if request.client else None,
            request.headers.get("user-agent"),
        )
        return _load_user_item(conn, user_id)


@router.patch("/users/{user_id}/status", response_model=UserListItem)
def update_user_status(
    user_id: UUID,
    body: UserStatusRequest,
    request: Request,
    principal: Principal = Depends(require_permissions("users.manage")),
) -> UserListItem:
    assert principal.tenant_id is not None
    if user_id == principal.user_id and not body.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot deactivate your own account.")

    new_status = "active" if body.is_active else "deactivated"
    with tenant_conn(principal.tenant_id) as conn:
        _check_target(conn, principal, user_id)
        res = conn.execute(
            text("UPDATE sms.users SET is_active = :active, account_status = :st WHERE id = :uid AND deleted_at IS NULL"),
            {"active": body.is_active, "st": new_status, "uid": user_id},
        )
        if res.rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        if not body.is_active:
            conn.execute(
                text("UPDATE sms.refresh_sessions SET revoked_at = now() WHERE user_id = :uid AND revoked_at IS NULL"),
                {"uid": user_id},
            )
        write_audit(
            conn, principal.tenant_id, principal.user_id,
            "users.status_change", "users", user_id, {"is_active": body.is_active},
            request.client.host if request.client else None,
            request.headers.get("user-agent"),
        )
        return _load_user_item(conn, user_id)


@router.post("/users/{user_id}/roles", response_model=UserListItem)
def assign_user_roles(
    user_id: UUID,
    body: UserRolesRequest,
    request: Request,
    principal: Principal = Depends(require_permissions("roles.assign")),
) -> UserListItem:
    assert principal.tenant_id is not None
    if user_id == principal.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Users cannot modify their own roles or privileges.",
        )
    roles = _validate_roles(body.roles)

    with tenant_conn(principal.tenant_id) as conn:
        _check_target(conn, principal, user_id)
        exists = conn.execute(
            text("SELECT id FROM sms.users WHERE id = :uid AND deleted_at IS NULL"),
            {"uid": user_id},
        ).scalar_one_or_none()
        if not exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        conn.execute(text("DELETE FROM sms.user_roles WHERE user_id = :uid"), {"uid": user_id})
        for rc in roles:
            conn.execute(
                text("INSERT INTO sms.user_roles (tenant_id, user_id, role_code) VALUES (:tid, :uid, :rc)"),
                {"tid": principal.tenant_id, "uid": user_id, "rc": rc},
            )
        write_audit(
            conn, principal.tenant_id, principal.user_id,
            "users.roles_assigned", "users", user_id, {"roles": roles},
            request.client.host if request.client else None,
            request.headers.get("user-agent"),
        )
        return _load_user_item(conn, user_id)


@router.post("/users/{user_id}/reset-password", response_model=MessageResponse)
def admin_send_password_reset(
    user_id: UUID,
    request: Request,
    principal: Principal = Depends(require_permissions("users.manage")),
) -> MessageResponse:
    assert principal.tenant_id is not None
    settings = get_settings()
    require_delivery()
    raw, digest = generate_opaque_token(32)
    exp = datetime.now(timezone.utc) + timedelta(minutes=30)
    with tenant_conn(principal.tenant_id) as conn:
        _check_target(conn, principal, user_id)
        exists = conn.execute(
            text("SELECT email FROM sms.users WHERE id = :uid AND deleted_at IS NULL"),
            {"uid": user_id},
        ).scalar_one_or_none()
        if not exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        conn.execute(
            text(
                "INSERT INTO sms.password_reset_tokens (tenant_id, user_id, token_digest, expires_at, requested_ip) "
                "VALUES (:tid, :uid, :digest, :exp, CAST(:ip AS inet))"
            ),
            {"tid": principal.tenant_id, "uid": user_id, "digest": digest, "exp": exp, "ip": _client_ip(request)},
        )
        deliver_reset(exists, raw)
        write_audit(
            conn, principal.tenant_id, principal.user_id,
            "users.password_reset_sent", "users", user_id, {},
            request.client.host if request.client else None,
            request.headers.get("user-agent"),
        )
    return MessageResponse(
        message="Password reset code issued.",
        reset_token_preview=raw if settings.demo_enabled else None,
    )
