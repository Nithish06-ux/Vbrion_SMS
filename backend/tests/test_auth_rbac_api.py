"""End-to-end live FastAPI + PostgreSQL 19 Auth, RBAC, and Isolation tests."""
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api.v1.deps import owner_engine
from app.core.rate_limit import reset_rate_limiter
from app.core.security import create_access_token
from app.main import app

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env.demo", override=False)

client = TestClient(app)


@pytest.fixture(autouse=True)
def _reset_rl():
    reset_rate_limiter()
    yield


def _demo_pw(key: str) -> str:
    val = os.getenv(key)
    assert val, f"Missing {key} in backend/.env.demo"
    return val


def _login(school_code: str, email: str, password: str):
    return client.post(
        "/api/v1/auth/login",
        json={"school_code": school_code, "email": email, "password": password},
    )


DEMO_ACCOUNTS = [
    ("platform", "superadmin@school.test", "DEMO_PW_SUPER_ADMIN", "/super-admin/dashboard", "super_admin"),
    ("greenfield", "admin@school.test", "DEMO_PW_ADMIN", "/admin/dashboard", "admin"),
    ("greenfield", "principal@school.test", "DEMO_PW_PRINCIPAL", "/principal/dashboard", "principal"),
    ("greenfield", "hr@school.test", "DEMO_PW_HR", "/hr/dashboard", "hr"),
    ("greenfield", "office@school.test", "DEMO_PW_OFFICE", "/office/dashboard", "office"),
    ("greenfield", "teacher@school.test", "DEMO_PW_TEACHER", "/teacher/dashboard", "teacher"),
    ("greenfield", "student@school.test", "DEMO_PW_STUDENT", "/student/dashboard", "student"),
    ("greenfield", "parent@school.test", "DEMO_PW_PARENT", "/parent/dashboard", "parent"),
]


@pytest.mark.parametrize("school_code,email,pw_env,expected_dash,expected_role", DEMO_ACCOUNTS)
def test_all_eight_demo_accounts_login_and_route(school_code, email, pw_env, expected_dash, expected_role):
    res = _login(school_code, email, _demo_pw(pw_env))
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["user"]["dashboard_path"] == expected_dash
    assert expected_role in data["user"]["roles"]
    raw_text = res.text.lower()
    assert "password_hash" not in raw_text
    assert "token_digest" not in raw_text

    # /me works with Bearer token
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {data['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == email


def test_passwords_stored_as_argon2id_hashes():
    with owner_engine.connect() as conn:
        sa_hash = conn.execute(
            text("SELECT password_hash FROM sms.platform_admins WHERE email = 'superadmin@school.test'")
        ).scalar_one()
        user_hashes = conn.execute(
            text(
                "SELECT password_hash FROM sms.users WHERE email IN ("
                "'admin@school.test','principal@school.test','hr@school.test','office@school.test',"
                "'teacher@school.test','student@school.test','parent@school.test')"
            )
        ).scalars().all()
    assert sa_hash.startswith("$argon2id$")
    assert len(user_hashes) == 7
    assert all(h.startswith("$argon2id$") for h in user_hashes)


def test_incorrect_password_rejected_and_logged():
    res = _login("greenfield", "admin@school.test", "TotallyWrongPassword!123")
    assert res.status_code == 401
    with owner_engine.connect() as conn:
        bad_count = conn.execute(
            text(
                "SELECT count(*) FROM sms.login_attempts "
                "WHERE succeeded = false AND failure_reason = 'bad_password'"
            )
        ).scalar_one()
    assert bad_count >= 1


def test_expired_access_token_rejected():
    expired = create_access_token(
        uuid4(),
        uuid4(),
        ["admin"],
        expires_delta=timedelta(seconds=-5),
    )
    res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert res.status_code == 401
    assert "expired" in res.json()["detail"].lower()


def test_refresh_rotation_and_logout_revocation():
    login_res = _login("greenfield", "principal@school.test", _demo_pw("DEMO_PW_PRINCIPAL"))
    assert login_res.status_code == 200
    old_refresh = login_res.cookies.get("sms_refresh_token")
    assert old_refresh

    # Rotate refresh token
    ref_res = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert ref_res.status_code == 200
    new_refresh = ref_res.cookies.get("sms_refresh_token")
    assert new_refresh and new_refresh != old_refresh

    # Old rotated token must be rejected
    reuse_res = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert reuse_res.status_code == 401

    # Logout revokes current refresh token
    out_res = client.post("/api/v1/auth/logout", json={"refresh_token": new_refresh})
    assert out_res.status_code == 200
    after_logout = client.post("/api/v1/auth/refresh", json={"refresh_token": new_refresh})
    assert after_logout.status_code == 401


def test_inactive_account_cannot_authenticate_and_lifecycle():
    admin_tok = _login("greenfield", "admin@school.test", _demo_pw("DEMO_PW_ADMIN")).json()["access_token"]
    hdrs = {"Authorization": f"Bearer {admin_tok}"}
    email = f"temp-{uuid4().hex[:8]}@school.test"
    temp_pw = "TempUser#2026!"

    # Create temporary user
    create = client.post(
        "/api/v1/users",
        headers=hdrs,
        json={"full_name": "Temp Teacher", "email": email, "password": temp_pw, "roles": ["teacher"]},
    )
    assert create.status_code == 201, create.text
    uid = create.json()["id"]

    try:
        # Deactivate user
        deact = client.patch(f"/api/v1/users/{uid}/status", headers=hdrs, json={"is_active": False})
        assert deact.status_code == 200
        assert deact.json()["is_active"] is False

        # Login must fail with 403
        blocked = _login("greenfield", email, temp_pw)
        assert blocked.status_code == 403

        # Admin cannot modify own roles or assign super_admin
        self_id = client.get("/api/v1/auth/me", headers=hdrs).json()["id"]
        assert client.post(f"/api/v1/users/{self_id}/roles", headers=hdrs, json={"roles": ["teacher"]}).status_code == 403
        assert client.post(f"/api/v1/users/{uid}/roles", headers=hdrs, json={"roles": ["super_admin"]}).status_code == 400
    finally:
        with owner_engine.begin() as conn:
            conn.execute(text("DELETE FROM sms.audit_logs WHERE entity_id = :uid"), {"uid": uid})
            conn.execute(text("DELETE FROM sms.login_attempts WHERE user_id = :uid"), {"uid": uid})
            conn.execute(text("DELETE FROM sms.users WHERE id = :uid"), {"uid": uid})


def test_role_based_and_record_level_isolation():
    with owner_engine.connect() as conn:
        tid = conn.execute(text("SELECT id FROM sms.schools WHERE school_code = 'greenfield'")).scalar_one()
        sec_a = conn.execute(
            text("SELECT id FROM sms.sections WHERE tenant_id = :tid AND section_name = 'A' LIMIT 1"), {"tid": tid}
        ).scalar_one()
        sec_b = conn.execute(
            text("SELECT id FROM sms.sections WHERE tenant_id = :tid AND section_name = 'B' LIMIT 1"), {"tid": tid}
        ).scalar_one()
        aditya_id = conn.execute(
            text("SELECT id FROM sms.students WHERE tenant_id = :tid AND admission_number = 'GF-2026-0001'"), {"tid": tid}
        ).scalar_one()
        riya_id = conn.execute(
            text("SELECT id FROM sms.students WHERE tenant_id = :tid AND admission_number = 'GF-2026-0002'"), {"tid": tid}
        ).scalar_one()

    teacher_tok = _login("greenfield", "teacher@school.test", _demo_pw("DEMO_PW_TEACHER")).json()["access_token"]
    student_tok = _login("greenfield", "student@school.test", _demo_pw("DEMO_PW_STUDENT")).json()["access_token"]
    parent_tok = _login("greenfield", "parent@school.test", _demo_pw("DEMO_PW_PARENT")).json()["access_token"]
    admin_tok = _login("greenfield", "admin@school.test", _demo_pw("DEMO_PW_ADMIN")).json()["access_token"]
    super_tok = _login("platform", "superadmin@school.test", _demo_pw("DEMO_PW_SUPER_ADMIN")).json()["access_token"]

    # Teacher: assigned section A allowed, unassigned section B denied
    assert client.get(f"/api/v1/sections/{sec_a}/students", headers={"Authorization": f"Bearer {teacher_tok}"}).status_code == 200
    assert client.get(f"/api/v1/sections/{sec_b}/students", headers={"Authorization": f"Bearer {teacher_tok}"}).status_code == 403

    # Student: own record allowed, other student denied
    assert client.get(f"/api/v1/students/{aditya_id}", headers={"Authorization": f"Bearer {student_tok}"}).status_code == 200
    assert client.get(f"/api/v1/students/{riya_id}", headers={"Authorization": f"Bearer {student_tok}"}).status_code == 403

    # Parent: linked child allowed, unrelated child denied
    assert client.get(f"/api/v1/students/{aditya_id}", headers={"Authorization": f"Bearer {parent_tok}"}).status_code == 200
    assert client.get(f"/api/v1/students/{riya_id}", headers={"Authorization": f"Bearer {parent_tok}"}).status_code == 403

    # Unauthorized roles denied on /api/v1/users & /api/v1/platform/schools
    assert client.get("/api/v1/users", headers={"Authorization": f"Bearer {student_tok}"}).status_code == 403
    assert client.get("/api/v1/users", headers={"Authorization": f"Bearer {teacher_tok}"}).status_code == 403
    assert client.get("/api/v1/platform/schools", headers={"Authorization": f"Bearer {admin_tok}"}).status_code == 403
    assert client.get("/api/v1/platform/schools", headers={"Authorization": f"Bearer {super_tok}"}).status_code == 200


def test_cross_tenant_user_list_isolation():
    admin_tok = _login("greenfield", "admin@school.test", _demo_pw("DEMO_PW_ADMIN")).json()["access_token"]
    users_res = client.get("/api/v1/users?page_size=100", headers={"Authorization": f"Bearer {admin_tok}"})
    assert users_res.status_code == 200
    emails = [u["email"] for u in users_res.json()["items"]]
    assert "admin@school.test" in emails
    assert all("meridian-ib" not in (e or "") and "greenvalley-cbse" not in (e or "") for e in emails)


def test_seed_idempotency_no_duplicate_demo_users():
    with owner_engine.connect() as conn:
        sa_cnt = conn.execute(text("SELECT count(*) FROM sms.platform_admins WHERE email = 'superadmin@school.test'")).scalar_one()
        school_cnt = conn.execute(text("SELECT count(*) FROM sms.schools WHERE school_code = 'greenfield'")).scalar_one()
        user_cnt = conn.execute(
            text(
                "SELECT count(*) FROM sms.users "
                "WHERE tenant_id = (SELECT id FROM sms.schools WHERE school_code = 'greenfield') "
                "AND email LIKE '%@school.test'"
            )
        ).scalar_one()
    assert sa_cnt == 1
    assert school_cnt == 1
    assert user_cnt == 7


def test_cookie_csrf_and_immediate_access_revocation():
    login = _login("greenfield", "teacher@school.test", _demo_pw("DEMO_PW_TEACHER")).json()
    for action in ("refresh", "logout"):
        assert client.post("/api/v1/auth/" + action, json={}).status_code == 403
    rotated = client.post("/api/v1/auth/refresh", json={}, headers={"X-CSRF-Token": login["csrf_token"]})
    assert rotated.status_code == 200
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + login["access_token"]}).status_code == 401
    assert client.post("/api/v1/auth/logout", json={}, headers={"X-CSRF-Token": rotated.json()["csrf_token"]}).status_code == 200
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + rotated.json()["access_token"]}).status_code == 401


def test_subject_and_branch_authorization():
    login = _login("greenfield", "teacher@school.test", _demo_pw("DEMO_PW_TEACHER")).json()
    with owner_engine.connect() as conn:
        section, subject = conn.execute(text("""
            SELECT section_id, subject_id FROM sms.teacher_assignments a
            JOIN sms.schools s ON s.id=a.tenant_id WHERE school_code='greenfield' LIMIT 1
        """)).one()
    path = f"/api/v1/sections/{section}/subjects/"
    assert client.get(path + str(subject)).status_code == 200
    assert client.get(path + str(uuid4())).status_code == 403
    admin = _login("greenfield", "admin@school.test", _demo_pw("DEMO_PW_ADMIN")).json()
    headers = {"Authorization": "Bearer " + admin["access_token"]}
    assert client.patch("/api/v1/users/" + login["user"]["id"], headers=headers,
                        json={"branch_ids": [str(uuid4())]}).status_code == 403


def test_permission_override_is_local():
    login = _login("greenfield", "admin@school.test", _demo_pw("DEMO_PW_ADMIN")).json()
    headers = {"Authorization": "Bearer " + login["access_token"]}
    url = "/api/v1/roles/teacher/permissions"
    assert client.put(url, headers=headers, json={"permissions": ["roles.assign"]}).status_code == 403
    assert client.put(url.replace("teacher", "admin"), headers=headers, json={"permissions": []}).status_code == 403
    tid = login["user"]["tenant_id"]
    try:
        result = client.put(url, headers=headers, json={"permissions": []})
        assert result.status_code == 200, result.text
        assert client.get(url, headers=headers).json() == []
        from app.api.v1.deps import tenant_conn
        with owner_engine.connect() as conn:
            other = conn.execute(text("SELECT id FROM sms.schools WHERE school_code='meridian-ib'")).scalar_one()
        with tenant_conn(other) as conn:
            assert conn.execute(text("SELECT count(*) FROM sms.effective_permissions WHERE role_code='teacher'")).scalar() > 0
    finally:
        with owner_engine.begin() as conn:
            conn.execute(text("DELETE FROM sms.tenant_role_permissions WHERE tenant_id=:tid AND role_code='teacher'"), {"tid": tid})


def test_self_profile_and_reset():
    user = _login("greenfield", "office@school.test", _demo_pw("DEMO_PW_OFFICE")).json()
    headers = {"Authorization": "Bearer " + user["access_token"]}
    profile = {"full_name": user["user"]["full_name"]}
    assert client.patch("/api/v1/auth/me", headers=headers, json=profile).status_code == 200
    assert client.patch("/api/v1/auth/me", headers=headers, json={**profile, "roles": ["admin"]}).status_code == 422
    token = client.post("/api/v1/auth/forgot-password", json={
        "school_code": "greenfield", "email": "office@school.test"
    }).json()["reset_token_preview"]
    payload = {"token": token, "new_password": _demo_pw("DEMO_PW_OFFICE")}
    assert client.post("/api/v1/auth/reset-password", json=payload).status_code == 200
    assert client.post("/api/v1/auth/reset-password", json=payload).status_code == 400
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401


def test_platform_lifecycle():
    body = {"school_code": "demo-" + uuid4().hex[:8], "display_name": "Test School",
            "education_board": "CBSE", "subscription_plan": "basic", "status": "active", "modules": ["fees"]}
    path = "/api/v1/platform/schools"
    for code, email, key, expected in [("greenfield","admin","ADMIN",403), ("platform","superadmin","SUPER_ADMIN",201)]:
        token = _login(code, email + "@school.test", _demo_pw("DEMO_PW_" + key)).json()["access_token"]
        headers = {"Authorization": "Bearer " + token}
        result = client.post(path, json=body, headers=headers)
        assert result.status_code == expected, result.text
    tid = result.json()["id"]
    changes = {"display_name": "Test School", "subscription_plan": "basic", "status": "suspended", "modules": []}
    assert client.put(path + "/" + tid, json=changes, headers=headers).status_code == 200
    school = next(s for s in client.get(path, headers=headers).json()["schools"] if s["id"] == tid)
    assert school["status"] == "suspended" and not school["modules"]


def test_linked_children_list():
    _login("greenfield", "parent@school.test", _demo_pw("DEMO_PW_PARENT"))
    children = client.get("/api/v1/parents/me/children").json()
    assert [child["name"] for child in children] == ["Aditya Kumar"]
    _login("greenfield", "student@school.test", _demo_pw("DEMO_PW_STUDENT"))
    assert client.get("/api/v1/parents/me/children").status_code == 403


def test_catalog_restores_missing_grant_without_duplicates():
    from scripts.seed_roles_permissions import ensure_catalog
    with owner_engine.connect() as conn:
        where = " WHERE role_code='admin' AND permission_code='users.read'"
        conn.execute(text("DELETE FROM sms.role_permissions" + where))
        ensure_catalog(conn)
        ensure_catalog(conn)
        assert conn.execute(text("SELECT count(*) FROM sms.role_permissions" + where)).scalar() == 1
        conn.rollback()


def test_demo_targets_fail_closed():
    from app.core.config import Settings
    for environment, url in [("production", "postgresql://localhost/sms"),
                             ("staging", "postgresql://localhost/sms"),
                             ("development", "postgresql://localhost/production"),
                             ("development", "postgresql://remote.invalid/sms")]:
        assert not Settings(NODE_ENV=environment, DATABASE_URL=url, DEMO_MODE=True).demo_enabled
