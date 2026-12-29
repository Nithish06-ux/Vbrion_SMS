"""Argon2id password hashing, SHA-256 token digests, JWT access tokens, and CSRF helpers."""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID, uuid4

import bcrypt
import jwt
from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from fastapi import Response

from app.core.config import get_settings

_ARGON2_HASHER = PasswordHasher(
    time_cost=3,
    memory_cost=65536,  # 64 MiB
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)

REFRESH_COOKIE_NAME = "sms_refresh_token"
ACCESS_COOKIE_NAME = "sms_access_token"
CSRF_COOKIE_NAME = "sms_csrf_token"
CSRF_HEADER_NAME = "x-csrf-token"


def hash_password(plain_password: str) -> str:
    """Hash a password using Argon2id."""
    return _ARGON2_HASHER.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify Argon2id password hash (with fallback for legacy bcrypt hashes)."""
    if password_hash.startswith("$argon2"):
        try:
            return _ARGON2_HASHER.verify(password_hash, plain_password)
        except (VerifyMismatchError, InvalidHashError):
            return False
    if password_hash.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
        except ValueError:
            return False
    return False


def generate_opaque_token(nbytes: int = 32) -> tuple[str, bytes]:
    """Return (raw_token, sha256_digest_bytes). Only the digest is persisted in PostgreSQL."""
    raw = secrets.token_urlsafe(nbytes)
    return raw, digest_token(raw)


def digest_token(raw_token: str) -> bytes:
    return hashlib.sha256(raw_token.encode("utf-8")).digest()


def create_access_token(
    subject_user_id: UUID | str,
    tenant_id: UUID | str | None,
    roles: list[str],
    is_platform_admin: bool = False,
    expires_delta: timedelta | None = None,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    exp = now + (expires_delta if expires_delta is not None else timedelta(minutes=settings.access_token_minutes))
    payload: dict[str, Any] = {
        "sub": str(subject_user_id),
        "tid": str(tenant_id) if tenant_id else None,
        "roles": roles,
        "is_platform_admin": is_platform_admin,
        "typ": "access",
        "jti": str(uuid4()),
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    if payload.get("typ") != "access":
        raise jwt.InvalidTokenError("Invalid token type")
    return payload


def set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> str:
    """Set HttpOnly auth cookies and a readable double-submit CSRF cookie."""
    settings = get_settings()
    csrf_token = secrets.token_urlsafe(24)
    cookie_common = {
        "secure": settings.cookie_secure or settings.is_production,
        "samesite": "lax",
        "path": "/",
    }
    response.set_cookie(
        ACCESS_COOKIE_NAME,
        access_token,
        httponly=True,
        max_age=settings.access_token_minutes * 60,
        **cookie_common,
    )
    response.set_cookie(
        REFRESH_COOKIE_NAME,
        refresh_token,
        httponly=True,
        max_age=settings.refresh_token_days * 86400,
        **cookie_common,
    )
    response.set_cookie(
        CSRF_COOKIE_NAME,
        csrf_token,
        httponly=False,
        max_age=settings.refresh_token_days * 86400,
        **cookie_common,
    )
    return csrf_token


def clear_auth_cookies(response: Response) -> None:
    for name in (ACCESS_COOKIE_NAME, REFRESH_COOKIE_NAME, CSRF_COOKIE_NAME):
        response.delete_cookie(name, path="/")


def role_dashboard_path(roles: list[str], is_platform_admin: bool = False) -> str:
    if is_platform_admin:
        return "/super-admin/dashboard"
    priority = [
        ("admin", "/admin/dashboard"),
        ("principal", "/principal/dashboard"),
        ("hr", "/hr/dashboard"),
        ("office", "/office/dashboard"),
        ("teacher", "/teacher/dashboard"),
        ("student", "/student/dashboard"),
        ("parent", "/parent/dashboard"),
        ("driver", "/transport/driver"),
    ]
    role_set = {r.lower() for r in roles}
    for role_code, path in priority:
        if role_code in role_set:
            return path
    return "/login"


def mask_identifier(identifier: str) -> str:
    """Mask email/phone before storing in login_attempts to avoid PII leakage."""
    s = identifier.strip()
    if "@" in s:
        local, domain = s.split("@", 1)
        head = local[:2] if len(local) > 2 else local[:1]
        return f"{head}***@{domain}"
    if len(s) > 4:
        return f"***{s[-4:]}"
    return "***"


def issue_refresh() -> tuple[str, bytes]:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    token = jwt.encode({"typ": "refresh", "jti": str(uuid4()), "iat": now,
                        "exp": now + timedelta(days=settings.refresh_token_days)},
                       settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, digest_token(token)


def session_id(token: str) -> UUID:
    settings = get_settings()
    claims = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm],
                        options={"require": ["exp", "jti"]})
    if claims.get("typ") != "refresh":
        raise jwt.InvalidTokenError("Refresh token required")
    return UUID(claims["jti"])
