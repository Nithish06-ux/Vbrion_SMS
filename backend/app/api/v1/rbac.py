"""Roles and permissions RBAC API routes."""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import text

from app.api.v1.deps import Principal, require_permissions, tenant_conn, write_audit
from app.api.v1.schemas import PermissionOut, RoleOut, RolePermissionsUpdateRequest

router = APIRouter(tags=["RBAC"])


@router.get("/roles", response_model=list[RoleOut])
def list_roles(principal: Principal = Depends(require_permissions("users.read"))) -> list[RoleOut]:
    with tenant_conn(principal.tenant_id) as conn:
        rows = conn.execute(
            text(
                "SELECT r.role_code, r.role_name, r.description, "
                "count(rp.permission_code) AS permission_count "
                "FROM sms.roles r LEFT JOIN sms.effective_permissions rp ON rp.role_code = r.role_code "
                "GROUP BY r.role_code, r.role_name, r.description ORDER BY r.role_code"
            )
        ).mappings().all()
    return [RoleOut(**r) for r in rows]


@router.get("/permissions", response_model=list[PermissionOut])
def list_permissions(principal: Principal = Depends(require_permissions("users.read"))) -> list[PermissionOut]:
    with tenant_conn(principal.tenant_id) as conn:
        rows = conn.execute(
            text("SELECT permission_code, description FROM sms.permissions ORDER BY permission_code")
        ).mappings().all()
    return [PermissionOut(**r) for r in rows]


@router.get("/roles/{role_code}/permissions", response_model=list[str])
def get_role_permissions(
    role_code: str,
    principal: Principal = Depends(require_permissions("users.read")),
) -> list[str]:
    rc = role_code.strip().lower()
    with tenant_conn(principal.tenant_id) as conn:
        exists = conn.execute(text("SELECT 1 FROM sms.roles WHERE role_code = :rc"), {"rc": rc}).scalar_one_or_none()
        if not exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found.")
        return list(
            conn.execute(
                text("SELECT permission_code FROM sms.effective_permissions WHERE role_code = :rc ORDER BY permission_code"),
                {"rc": rc},
            ).scalars().all()
        )


@router.put("/roles/{role_code}/permissions", response_model=list[str])
def update_role_permissions(
    role_code: str,
    body: RolePermissionsUpdateRequest,
    request: Request,
    principal: Principal = Depends(require_permissions("roles.assign")),
) -> list[str]:
    rc = role_code.strip().lower()
    if not principal.is_platform_admin and rc in principal.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrators cannot modify permissions of a role assigned to themselves.",
        )

    desired = sorted({p.strip() for p in body.permissions if p.strip()})
    with tenant_conn(principal.tenant_id) as conn:
        exists = conn.execute(text("SELECT 1 FROM sms.roles WHERE role_code = :rc"), {"rc": rc}).scalar_one_or_none()
        if not exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found.")
        if desired:
            valid = set(
                conn.execute(
                    text("SELECT permission_code FROM sms.permissions WHERE permission_code = ANY(:perms)"),
                    {"perms": desired},
                ).scalars().all()
            )
            invalid = sorted(set(desired) - valid)
            if invalid:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unknown permission(s): {', '.join(invalid)}",
                )
        if not set(desired) <= principal.permissions or any(
            p.startswith(("users.", "roles.", "platform.")) for p in desired
        ):
            raise HTTPException(403, "Cannot delegate administrative or unheld permissions.")
        conn.execute(text("""
            INSERT INTO sms.tenant_role_permissions (tenant_id, role_code, permission_code, granted)
            SELECT :tid, :rc, permission_code, permission_code = ANY(CAST(:codes AS text[]))
            FROM sms.permissions
            ON CONFLICT (tenant_id, role_code, permission_code)
            DO UPDATE SET granted = excluded.granted
        """), {"tid": principal.tenant_id, "rc": rc, "codes": desired})
        write_audit(conn, principal.tenant_id, principal.user_id,
                    "rbac.role_permissions_updated", "roles", None,
                    {"role_code": rc, "permissions": desired},
                    request.client.host if request.client else None,
                    request.headers.get("user-agent"))
    return desired
