from app.core.mail import deliver_reset, require_delivery
import jwt
from app.core.security import issue_refresh, session_id
from app.api.v1.deps import _verify_csrf_if_needed
"""Authentication API routes: login, logout, refresh rotation, password reset/change, /me, demo hints."""
from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import text

from app.api.v1.deps import (
    Principal,
    get_current_principal,
    owner_engine,
    tenant_conn,
    write_audit,
)
from app.api.v1.schemas import (
    AuthenticatedUserOut,
    BranchSummary,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    ProfileEdit,
    MessageResponse,
    PublicSchoolOption,
    RefreshRequest,
    ResetPasswordRequest,
    SchoolSummary,
    TokenResponse,
)
from app.core.config import get_settings
from app.core.rate_limit import check_rate_limit
from app.core.security import (
    REFRESH_COOKIE_NAME,
    clear_auth_cookies,
    create_access_token,
    digest_token,
    generate_opaque_token,
    hash_password,
    mask_identifier,
    role_dashboard_path,
    set_auth_cookies,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _client_ip(request: Request) -> str | None:
    import ipaddress

    host = request.client.host if request.client else None
    if not host:
        return None
    try:
        return str(ipaddress.ip_address(host))
    except ValueError:
        return None


def _build_user_profile(principal: Principal) -> AuthenticatedUserOut:
    if principal.is_platform_admin:
        with owner_engine.connect() as conn:
            row = conn.execute(
                text(
                    "SELECT id, full_name, email, profile_image_url, is_active, last_login_at "
                    "FROM sms.platform_admins WHERE id = :id"
                ),
                {"id": principal.user_id},
            ).mappings().one()
        return AuthenticatedUserOut(
            id=row["id"],
            tenant_id=None,
            full_name=row["full_name"],
            email=row["email"],
            profile_image_url=row["profile_image_url"],
            preferred_language="en",
            is_active=row["is_active"],
            is_platform_admin=True,
            last_login_at=row["last_login_at"],
            roles=["super_admin"],
            permissions=["platform.*"],
            branches=[],
            enabled_modules=[],
            school=None,
            dashboard_path=role_dashboard_path([], is_platform_admin=True),
        )

    assert principal.tenant_id is not None
    with owner_engine.connect() as conn:
        school_row = conn.execute(
            text(
                "SELECT id, school_code, display_name, education_board, logo_url, status "
                "FROM sms.schools WHERE id = :tid"
            ),
            {"tid": principal.tenant_id},
        ).mappings().one()

    with tenant_conn(principal.tenant_id) as conn:
        u = conn.execute(
            text(
                "SELECT id, tenant_id, full_name, email, phone, profile_image_url, "
                "preferred_language, is_active, email_verified_at, last_login_at "
                "FROM sms.users WHERE id = :uid"
            ),
            {"uid": principal.user_id},
        ).mappings().one()
        branches = [
            BranchSummary(id=r["id"], branch_code=r["branch_code"], branch_name=r["branch_name"])
            for r in conn.execute(
                text(
                    "SELECT b.id, b.branch_code, b.branch_name "
                    "FROM sms.user_branches ub JOIN sms.branches b ON b.id = ub.branch_id "
                    "WHERE ub.user_id = :uid AND b.is_active AND b.deleted_at IS NULL ORDER BY b.branch_name"
                ),
                {"uid": principal.user_id},
            ).mappings().all()
        ]

    return AuthenticatedUserOut(
        id=u["id"],
        tenant_id=u["tenant_id"],
        full_name=u["full_name"],
        email=u["email"],
        phone=u["phone"],
        profile_image_url=u["profile_image_url"],
        preferred_language=u["preferred_language"],
        is_active=u["is_active"],
        is_platform_admin=False,
        email_verified_at=u["email_verified_at"],
        last_login_at=u["last_login_at"],
        roles=principal.roles,
        permissions=sorted(principal.permissions),
        branches=branches,
        enabled_modules=principal.enabled_modules,
        school=SchoolSummary(**school_row),
        dashboard_path=role_dashboard_path(principal.roles, is_platform_admin=False),
    )


@router.get("/schools", response_model=list[PublicSchoolOption])
def list_public_schools() -> list[PublicSchoolOption]:
    """Trusted active schools list for login selection (non-sensitive fields only)."""
    with owner_engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT school_code, display_name, education_board, logo_url "
                "FROM sms.schools WHERE status = 'active' AND deleted_at IS NULL ORDER BY display_name"
            )
        ).mappings().all()
    return [PublicSchoolOption(**r) for r in rows]


@router.get("/demo-accounts")
def list_demo_accounts() -> dict:
    """Dev-only quick-login role hints (NO passwords!). Disabled completely outside DEMO_MODE."""
    settings = get_settings()
    if not settings.demo_enabled:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")
    return {
        "school_code": settings.demo_school_code,
        "accounts": [
            {"role": "super_admin", "label": "Super Admin", "name": "Arjun Mehta", "email": "superadmin@school.test", "school_code": "platform", "dashboard_path": "/super-admin/dashboard"},
            {"role": "admin", "label": "School Admin", "name": "Karthik Raman", "email": "admin@school.test", "school_code": settings.demo_school_code, "dashboard_path": "/admin/dashboard"},
            {"role": "principal", "label": "Principal", "name": "Dr. Lakshmi Narayanan", "email": "principal@school.test", "school_code": settings.demo_school_code, "dashboard_path": "/principal/dashboard"},
            {"role": "hr", "label": "HR Manager", "name": "Priya Krishnan", "email": "hr@school.test", "school_code": settings.demo_school_code, "dashboard_path": "/hr/dashboard"},
            {"role": "office", "label": "Office / Accountant", "name": "Vignesh Raj", "email": "office@school.test", "school_code": settings.demo_school_code, "dashboard_path": "/office/dashboard"},
            {"role": "teacher", "label": "Teacher", "name": "Divya Suresh", "email": "teacher@school.test", "school_code": settings.demo_school_code, "dashboard_path": "/teacher/dashboard"},
            {"role": "student", "label": "Student", "name": "Aditya Kumar", "email": "student@school.test", "school_code": settings.demo_school_code, "dashboard_path": "/student/dashboard"},
            {"role": "parent", "label": "Parent", "name": "Suresh Kumar", "email": "parent@school.test", "school_code": settings.demo_school_code, "dashboard_path": "/parent/dashboard"},
        ],
    }


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, request: Request, response: Response) -> TokenResponse:
    settings = get_settings()
    ip = _client_ip(request)
    ua = request.headers.get("user-agent")
    check_rate_limit(f"login:{ip}:{body.email}", max_attempts=15, window_seconds=60)

    school_code = (body.school_code or "").strip().lower()
    if body.email.endswith("@school.test") and not settings.demo_enabled:
        raise HTTPException(401, "Invalid email or password.")
    is_platform_login = school_code in ("", "platform", "super-admin", "superadmin")

    if is_platform_login:
        with owner_engine.begin() as conn:
            admin = conn.execute(
                text(
                    "SELECT id, full_name, email, password_hash, is_active, profile_image_url "
                    "FROM sms.platform_admins WHERE lower(btrim(email)) = :email"
                ),
                {"email": body.email},
            ).mappings().first()
            if not admin or not verify_password(body.password, admin["password_hash"]):
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
            if not admin["is_active"]:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is inactive.")

            now = datetime.now(timezone.utc)
            raw_refresh, refresh_digest = issue_refresh()
            expires_at = now + timedelta(days=settings.refresh_token_days)

            conn.execute(
                text("UPDATE sms.platform_admins SET last_login_at = :now WHERE id = :id"),
                {"now": now, "id": admin["id"]},
            )
            conn.execute(
                text(
                    "INSERT INTO sms.platform_refresh_sessions "
                    "(platform_admin_id, id, token_digest, ip_address, user_agent, issued_at, expires_at) "
                    "VALUES (:aid, :sid, :digest, CAST(:ip AS inet), :ua, :now, :exp)"
                ),
                {"aid": admin["id"], "sid": session_id(raw_refresh), "digest": refresh_digest, "ip": ip, "ua": ua, "now": now, "exp": expires_at},
            )

        access_token = create_access_token(admin["id"], None, ["super_admin"], is_platform_admin=True, extra_claims={"sid": str(session_id(raw_refresh))})
        csrf = set_auth_cookies(response, access_token, raw_refresh)
        user_out = AuthenticatedUserOut(
            id=admin["id"],
            tenant_id=None,
            full_name=admin["full_name"],
            email=admin["email"],
            profile_image_url=admin["profile_image_url"],
            preferred_language="en",
            is_active=True,
            is_platform_admin=True,
            last_login_at=now,
            roles=["super_admin"],
            permissions=["platform.*"],
            dashboard_path="/super-admin/dashboard",
        )
        return TokenResponse(
            access_token=access_token,
            expires_in=settings.access_token_minutes * 60,
            csrf_token=csrf,
            user=user_out,
        )

    # School-scoped tenant login: resolve school by trusted school_code
    with owner_engine.connect() as conn:
        school = conn.execute(
            text(
                "SELECT id, school_code, display_name, education_board, logo_url, status "
                "FROM sms.schools WHERE school_code = :code AND deleted_at IS NULL"
            ),
            {"code": school_code},
        ).mappings().first()
    if not school or school["status"] != "active":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid school code or inactive school.")

    tid: UUID = school["id"]
    auth_error: tuple[int, str] | None = None
    with tenant_conn(tid) as conn:
        user = conn.execute(
            text(
                "SELECT id, tenant_id, full_name, email, phone, password_hash, profile_image_url, "
                "preferred_language, is_active, account_status, email_verified_at, deleted_at "
                "FROM sms.users WHERE lower(btrim(email)) = :email"
            ),
            {"email": body.email},
        ).mappings().first()

        if not user or user["deleted_at"] is not None:
            conn.execute(
                text(
                    "INSERT INTO sms.login_attempts (tenant_id, identifier_masked, ip_address, user_agent, succeeded, failure_reason) "
                    "VALUES (:tid, :ident, CAST(:ip AS inet), :ua, false, 'user_not_found')"
                ),
                {"tid": tid, "ident": mask_identifier(body.email), "ip": ip, "ua": ua},
            )
            auth_error = (status.HTTP_401_UNAUTHORIZED, "Invalid email or password.")
        elif not verify_password(body.password, user["password_hash"]):
            conn.execute(
                text(
                    "INSERT INTO sms.login_attempts (tenant_id, user_id, identifier_masked, ip_address, user_agent, succeeded, failure_reason) "
                    "VALUES (:tid, :uid, :ident, CAST(:ip AS inet), :ua, false, 'bad_password')"
                ),
                {"tid": tid, "uid": user["id"], "ident": mask_identifier(body.email), "ip": ip, "ua": ua},
            )
            auth_error = (status.HTTP_401_UNAUTHORIZED, "Invalid email or password.")
        elif not user["is_active"] or user["account_status"] != "active":
            conn.execute(
                text(
                    "INSERT INTO sms.login_attempts (tenant_id, user_id, identifier_masked, ip_address, user_agent, succeeded, failure_reason) "
                    "VALUES (:tid, :uid, :ident, CAST(:ip AS inet), :ua, false, 'account_inactive')"
                ),
                {"tid": tid, "uid": user["id"], "ident": mask_identifier(body.email), "ip": ip, "ua": ua},
            )
            auth_error = (status.HTTP_403_FORBIDDEN, "Your account is inactive. Contact your school administrator.")
        else:
            now = datetime.now(timezone.utc)
            raw_refresh, refresh_digest = issue_refresh()
            expires_at = now + timedelta(days=settings.refresh_token_days)

            conn.execute(
                text("UPDATE sms.users SET last_login_at = :now WHERE id = :uid"),
                {"now": now, "uid": user["id"]},
            )
            conn.execute(
                text(
                    "INSERT INTO sms.login_attempts (tenant_id, user_id, identifier_masked, ip_address, user_agent, succeeded) "
                    "VALUES (:tid, :uid, :ident, CAST(:ip AS inet), :ua, true)"
                ),
                {"tid": tid, "uid": user["id"], "ident": mask_identifier(body.email), "ip": ip, "ua": ua},
            )
            conn.execute(
                text(
                    "INSERT INTO sms.refresh_sessions "
                    "(tenant_id, user_id, id, token_digest, ip_address, user_agent, issued_at, expires_at) "
                    "VALUES (:tid, :uid, :sid, :digest, CAST(:ip AS inet), :ua, :now, :exp)"
                ),
                {"tid": tid, "uid": user["id"], "sid": session_id(raw_refresh), "digest": refresh_digest, "ip": ip, "ua": ua, "now": now, "exp": expires_at},
            )
            roles = list(
                conn.execute(
                    text("SELECT role_code FROM sms.user_roles WHERE user_id = :uid ORDER BY role_code"),
                    {"uid": user["id"]},
                ).scalars().all()
            )
            perms = sorted(
                set(
                    conn.execute(
                        text(
                            "SELECT DISTINCT rp.permission_code FROM sms.user_roles ur "
                            "JOIN sms.effective_permissions rp ON rp.role_code = ur.role_code WHERE ur.user_id = :uid"
                        ),
                        {"uid": user["id"]},
                    ).scalars().all()
                )
            )
            branches = [
                BranchSummary(id=r["id"], branch_code=r["branch_code"], branch_name=r["branch_name"])
                for r in conn.execute(
                    text(
                        "SELECT b.id, b.branch_code, b.branch_name "
                        "FROM sms.user_branches ub JOIN sms.branches b ON b.id = ub.branch_id "
                        "WHERE ub.user_id = :uid AND b.is_active AND b.deleted_at IS NULL ORDER BY b.branch_name"
                    ),
                    {"uid": user["id"]},
                ).mappings().all()
            ]
            enabled_modules = list(
                conn.execute(
                    text("SELECT module_code FROM sms.tenant_modules WHERE is_enabled = true AND coalesce(config->>'school_disabled','false') <> 'true' ORDER BY module_code")
                ).scalars().all()
            )
            write_audit(conn, tid, user["id"], "auth.login", "users", user["id"], {"roles": roles}, ip, ua)

    if auth_error is not None:
        raise HTTPException(status_code=auth_error[0], detail=auth_error[1])

    access_token = create_access_token(user["id"], tid, roles, is_platform_admin=False, extra_claims={"sid": str(session_id(raw_refresh))})
    csrf = set_auth_cookies(response, access_token, raw_refresh)
    user_out = AuthenticatedUserOut(
        id=user["id"],
        tenant_id=tid,
        full_name=user["full_name"],
        email=user["email"],
        phone=user["phone"],
        profile_image_url=user["profile_image_url"],
        preferred_language=user["preferred_language"],
        is_active=True,
        is_platform_admin=False,
        email_verified_at=user["email_verified_at"],
        last_login_at=now,
        roles=roles,
        permissions=perms,
        branches=branches,
        enabled_modules=enabled_modules,
        school=SchoolSummary(**school),
        dashboard_path=role_dashboard_path(roles, is_platform_admin=False),
    )
    return TokenResponse(
        access_token=access_token,
        expires_in=settings.access_token_minutes * 60,
        csrf_token=csrf,
        user=user_out,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_session(
    request: Request,
    response: Response,
    body: RefreshRequest | None = None,
) -> TokenResponse:
    settings = get_settings()
    _verify_csrf_if_needed(request, not (body and body.refresh_token))
    raw_token = (body.refresh_token if body else None) or request.cookies.get(REFRESH_COOKIE_NAME)
    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token missing.")

    try:
        session_id(raw_token)
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(401, "Invalid or expired refresh token.")
    digest = digest_token(raw_token)
    now = datetime.now(timezone.utc)
    ip = _client_ip(request)
    ua = request.headers.get("user-agent")

    # Resolve session owner (platform vs tenant) using owner connection strictly on token_digest hash
    with owner_engine.connect() as conn:
        plat = conn.execute(
            text(
                "SELECT id, platform_admin_id, expires_at, revoked_at "
                "FROM sms.platform_refresh_sessions WHERE token_digest = :d"
            ),
            {"d": digest},
        ).mappings().first()
        if plat:
            tenant_hit = None
        else:
            tenant_hit = conn.execute(
                text(
                    "SELECT id, tenant_id, user_id, expires_at, revoked_at "
                    "FROM sms.refresh_sessions WHERE token_digest = :d"
                ),
                {"d": digest},
            ).mappings().first()

    if tenant_hit:
        with owner_engine.connect() as school_conn:
            if not school_conn.execute(text("SELECT 1 FROM sms.schools WHERE id=:id AND status='active' AND deleted_at IS NULL"), {"id": tenant_hit["tenant_id"]}).scalar():
                raise HTTPException(403, "School unavailable")
    if plat:
        if plat["revoked_at"] is not None or plat["expires_at"] <= now:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired or revoked.")
        new_raw, new_digest = issue_refresh()
        new_exp = now + timedelta(days=settings.refresh_token_days)
        with owner_engine.begin() as conn:
            if conn.execute(
                text("UPDATE sms.platform_refresh_sessions SET revoked_at = :now WHERE id = :id AND revoked_at IS NULL AND expires_at > now()"),
                {"now": now, "id": plat["id"]},
            ).rowcount != 1:
                raise HTTPException(401, "Token already consumed or expired.")
            admin = conn.execute(
                text("SELECT id, full_name, email, profile_image_url, is_active, last_login_at FROM sms.platform_admins WHERE id = :aid"),
                {"aid": plat["platform_admin_id"]},
            ).mappings().first()
            if not admin or not admin["is_active"] or (admin["email"].lower().endswith("@school.test") and not settings.demo_enabled):
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account inactive.")
            conn.execute(
                text(
                    "INSERT INTO sms.platform_refresh_sessions "
                    "(platform_admin_id, id, token_digest, ip_address, user_agent, rotated_from_id, issued_at, expires_at) "
                    "VALUES (:aid, :sid, :digest, CAST(:ip AS inet), :ua, :old_id, :now, :exp)"
                ),
                {"aid": admin["id"], "sid": session_id(new_raw), "digest": new_digest, "ip": ip, "ua": ua, "old_id": plat["id"], "now": now, "exp": new_exp},
            )
        access_token = create_access_token(admin["id"], None, ["super_admin"], is_platform_admin=True, extra_claims={"sid": str(session_id(new_raw))})
        csrf = set_auth_cookies(response, access_token, new_raw)
        user_out = AuthenticatedUserOut(
            id=admin["id"],
            full_name=admin["full_name"],
            email=admin["email"],
            profile_image_url=admin["profile_image_url"],
            is_platform_admin=True,
            last_login_at=admin["last_login_at"],
            roles=["super_admin"],
            permissions=["platform.*"],
            dashboard_path="/super-admin/dashboard",
        )
        return TokenResponse(access_token=access_token, expires_in=settings.access_token_minutes * 60, csrf_token=csrf, user=user_out)

    if not tenant_hit:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")
    if tenant_hit["revoked_at"] is not None or tenant_hit["expires_at"] <= now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired or revoked.")

    tid = tenant_hit["tenant_id"]
    uid = tenant_hit["user_id"]
    new_raw, new_digest = issue_refresh()
    new_exp = now + timedelta(days=settings.refresh_token_days)

    with tenant_conn(tid) as conn:
        u = conn.execute(
            text("SELECT id, email, is_active, account_status, deleted_at FROM sms.users WHERE id = :uid"),
            {"uid": uid},
        ).mappings().first()
        if not u or ((u["email"] or "").lower().endswith("@school.test") and not settings.demo_enabled) or not u["is_active"] or u["deleted_at"] is not None or u["account_status"] != "active":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account inactive.")
        if conn.execute(
            text("UPDATE sms.refresh_sessions SET revoked_at = :now WHERE id = :id AND revoked_at IS NULL AND expires_at > now()"),
            {"now": now, "id": tenant_hit["id"]},
        ).rowcount != 1:
            raise HTTPException(401, "Token already consumed or expired.")
        conn.execute(
            text(
                "INSERT INTO sms.refresh_sessions "
                "(tenant_id, user_id, id, token_digest, ip_address, user_agent, rotated_from_id, issued_at, expires_at) "
                "VALUES (:tid, :uid, :sid, :digest, CAST(:ip AS inet), :ua, :old_id, :now, :exp)"
            ),
            {"tid": tid, "uid": uid, "sid": session_id(new_raw), "digest": new_digest, "ip": ip, "ua": ua, "old_id": tenant_hit["id"], "now": now, "exp": new_exp},
        )
        roles = list(conn.execute(text("SELECT role_code FROM sms.user_roles WHERE user_id = :uid"), {"uid": uid}).scalars().all())
        perms = set(
            conn.execute(
                text(
                    "SELECT DISTINCT rp.permission_code FROM sms.user_roles ur "
                    "JOIN sms.effective_permissions rp ON rp.role_code = ur.role_code WHERE ur.user_id = :uid"
                ),
                {"uid": uid},
            ).scalars().all()
        )
        enabled_modules = list(
            conn.execute(text("SELECT module_code FROM sms.tenant_modules WHERE is_enabled = true AND coalesce(config->>'school_disabled','false') <> 'true'")).scalars().all()
        )

    principal = Principal(
        user_id=uid, tenant_id=tid, full_name="", email=None, is_platform_admin=False,
        roles=roles, permissions=perms, enabled_modules=enabled_modules,
    )
    access_token = create_access_token(uid, tid, roles, is_platform_admin=False, extra_claims={"sid": str(session_id(new_raw))})
    csrf = set_auth_cookies(response, access_token, new_raw)
    return TokenResponse(
        access_token=access_token,
        expires_in=settings.access_token_minutes * 60,
        csrf_token=csrf,
        user=_build_user_profile(principal),
    )


@router.post("/logout", response_model=MessageResponse)
def logout(
    request: Request,
    response: Response,
    body: RefreshRequest | None = None,
) -> MessageResponse:
    _verify_csrf_if_needed(request, not (body and body.refresh_token))
    raw_token = (body.refresh_token if body else None) or request.cookies.get(REFRESH_COOKIE_NAME)
    now = datetime.now(timezone.utc)
    if raw_token:
        digest = digest_token(raw_token)
        with owner_engine.begin() as conn:
            conn.execute(
                text("UPDATE sms.platform_refresh_sessions SET revoked_at = :now WHERE token_digest = :d AND revoked_at IS NULL"),
                {"now": now, "d": digest},
            )
            hit = conn.execute(
                text("SELECT id, tenant_id, user_id FROM sms.refresh_sessions WHERE token_digest = :d"),
                {"d": digest},
            ).mappings().first()
            if hit:
                conn.execute(text("SELECT set_config('sms.tenant_id', :tid, true)"), {"tid": str(hit["tenant_id"])})
                conn.execute(
                    text("UPDATE sms.refresh_sessions SET revoked_at = :now WHERE id = :id AND revoked_at IS NULL"),
                    {"now": now, "id": hit["id"]},
                )
                write_audit(conn, hit["tenant_id"], hit["user_id"], "auth.logout", "users", hit["user_id"], {}, _client_ip(request), request.headers.get("user-agent"))
    clear_auth_cookies(response)
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=AuthenticatedUserOut)
def get_me(principal: Principal = Depends(get_current_principal)) -> AuthenticatedUserOut:
    return _build_user_profile(principal)


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(body: ForgotPasswordRequest, request: Request) -> MessageResponse:
    settings = get_settings()
    ip = _client_ip(request)
    check_rate_limit(f"forgot:{ip}:{body.email}", max_attempts=5, window_seconds=300)

    require_delivery()
    generic_msg = "If an account exists for that email, password reset instructions have been issued."
    preview_token: str | None = None

    with owner_engine.connect() as conn:
        tid = conn.execute(
            text("SELECT id FROM sms.schools WHERE school_code = :code AND status = 'active' AND deleted_at IS NULL"),
            {"code": body.school_code.strip().lower()},
        ).scalar_one_or_none()
    if tid is None:
        return MessageResponse(message=generic_msg)

    with tenant_conn(tid) as conn:
        uid = conn.execute(
            text("SELECT id FROM sms.users WHERE lower(btrim(email)) = :email AND is_active = true AND deleted_at IS NULL"),
            {"email": body.email},
        ).scalar_one_or_none()
        if uid:
            raw, digest = generate_opaque_token(32)
            exp = datetime.now(timezone.utc) + timedelta(minutes=30)
            conn.execute(
                text(
                    "INSERT INTO sms.password_reset_tokens (tenant_id, user_id, token_digest, expires_at, requested_ip) "
                    "VALUES (:tid, :uid, :digest, :exp, CAST(:ip AS inet))"
                ),
                {"tid": tid, "uid": uid, "digest": digest, "exp": exp, "ip": ip},
            )
            write_audit(conn, tid, uid, "auth.forgot_password_requested", "users", uid, {}, ip, request.headers.get("user-agent"))
            deliver_reset(body.email, raw)
            if settings.demo_enabled:
                preview_token = raw

    return MessageResponse(message=generic_msg, reset_token_preview=preview_token)


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(body: ResetPasswordRequest, request: Request) -> MessageResponse:
    check_rate_limit(f"reset:{_client_ip(request)}", max_attempts=10, window_seconds=300)
    digest = digest_token(body.token)
    now = datetime.now(timezone.utc)

    with owner_engine.connect() as conn:
        tok = conn.execute(
            text("SELECT id, tenant_id, user_id, expires_at, used_at FROM sms.password_reset_tokens WHERE token_digest = :d"),
            {"d": digest},
        ).mappings().first()

    if not tok or tok["used_at"] is not None or tok["expires_at"] <= now:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired password reset token.")

    new_hash = hash_password(body.new_password)
    with tenant_conn(tok["tenant_id"]) as conn:
        conn.execute(
            text("UPDATE sms.users SET password_hash = :pw WHERE id = :uid"),
            {"pw": new_hash, "uid": tok["user_id"]},
        )
        if conn.execute(
            text("UPDATE sms.password_reset_tokens SET used_at = :now WHERE id = :id AND used_at IS NULL AND expires_at > now()"),
            {"now": now, "id": tok["id"]},
        ).rowcount != 1:
            raise HTTPException(401, "Token already consumed or expired.")
        conn.execute(
            text("UPDATE sms.refresh_sessions SET revoked_at = :now WHERE user_id = :uid AND revoked_at IS NULL"),
            {"now": now, "uid": tok["user_id"]},
        )
        write_audit(conn, tok["tenant_id"], tok["user_id"], "auth.password_reset", "users", tok["user_id"], {}, _client_ip(request), request.headers.get("user-agent"))
    return MessageResponse(message="Password has been reset successfully. Please sign in again.")


@router.post("/change-password", response_model=MessageResponse)
def change_password(
    body: ChangePasswordRequest,
    request: Request,
    principal: Principal = Depends(get_current_principal),
) -> MessageResponse:
    now = datetime.now(timezone.utc)
    if principal.is_platform_admin:
        with owner_engine.begin() as conn:
            row = conn.execute(
                text("SELECT password_hash FROM sms.platform_admins WHERE id = :id"),
                {"id": principal.user_id},
            ).scalar_one()
            if not verify_password(body.current_password, row):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect.")
            conn.execute(
                text("UPDATE sms.platform_admins SET password_hash = :pw WHERE id = :id"),
                {"pw": hash_password(body.new_password), "id": principal.user_id},
            )
            conn.execute(
                text("UPDATE sms.platform_refresh_sessions SET revoked_at = :now WHERE platform_admin_id = :id AND revoked_at IS NULL"),
                {"now": now, "id": principal.user_id},
            )
        return MessageResponse(message="Password changed successfully.")

    assert principal.tenant_id is not None
    with tenant_conn(principal.tenant_id) as conn:
        pw_hash = conn.execute(
            text("SELECT password_hash FROM sms.users WHERE id = :uid"),
            {"uid": principal.user_id},
        ).scalar_one()
        if not verify_password(body.current_password, pw_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect.")
        conn.execute(
            text("UPDATE sms.users SET password_hash = :pw WHERE id = :uid"),
            {"pw": hash_password(body.new_password), "uid": principal.user_id},
        )
        conn.execute(
            text("UPDATE sms.refresh_sessions SET revoked_at = :now WHERE user_id = :uid AND revoked_at IS NULL"),
            {"now": now, "uid": principal.user_id},
        )
        write_audit(conn, principal.tenant_id, principal.user_id, "auth.password_changed", "users", principal.user_id, {}, _client_ip(request), request.headers.get("user-agent"))
    return MessageResponse(message="Password changed successfully.")


@router.patch("/me", response_model=AuthenticatedUserOut)
def edit_profile(body: ProfileEdit, request: Request,
                 principal: Principal = Depends(get_current_principal)):
    if principal.is_platform_admin:
        with owner_engine.begin() as conn:
            conn.execute(text("UPDATE sms.platform_admins SET full_name=:name WHERE id=:uid"),
                         {"name": body.full_name.strip(), "uid": principal.user_id})
    else:
        if "profile.update_self" not in principal.permissions:
            raise HTTPException(403, "Profile editing disabled")
        with tenant_conn(principal.tenant_id) as conn:
            conn.execute(text("""UPDATE sms.users SET full_name=:name,
                preferred_language=coalesce(:lang, preferred_language)
                WHERE id=:uid"""), {"name": body.full_name.strip(), "lang": body.preferred_language,
                                    "uid": principal.user_id})
            write_audit(conn, principal.tenant_id, principal.user_id, "profile.updated",
                        "users", principal.user_id, {}, _client_ip(request), request.headers.get("user-agent"))
    return _build_user_profile(principal)
