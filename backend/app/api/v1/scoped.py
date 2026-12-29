"""Platform Super Admin and record-level scoped authorization endpoints."""
from uuid import UUID
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text

from app.api.v1.deps import (
    Principal,
    get_current_principal,
    owner_engine,
    require_platform_admin,
    tenant_conn,
)

router = APIRouter(tags=["Platform & Scoped Access"])


@router.get("/platform/schools")
def platform_list_schools(principal: Principal = Depends(require_platform_admin)) -> dict:
    """Super Admin ONLY: platform-wide school directory and counts."""
    with owner_engine.connect() as conn:
        schools = [
            dict(r)
            for r in conn.execute(
                text(
                    "SELECT id, school_code, display_name, education_board, city, state, "
                    "subscription_plan, status, created_at, "
                    "(SELECT count(*) FROM sms.users u WHERE u.tenant_id=schools.id AND u.is_active) AS active_users, "
                    "ARRAY(SELECT module_code FROM sms.tenant_modules tm WHERE tm.tenant_id=schools.id AND tm.is_enabled) AS modules "
                    "FROM sms.schools WHERE deleted_at IS NULL ORDER BY display_name"
                )
            ).mappings().all()
        ]
        modules = list(conn.execute(text("SELECT module_code FROM sms.modules ORDER BY module_code")).scalars())
        platform_admins = conn.execute(text("SELECT count(*) FROM sms.platform_admins")).scalar_one()
    return {
        "total_schools": len(schools),
        "active_schools": sum(1 for s in schools if s["status"] == "active"),
        "platform_admins": platform_admins,
        "schools": schools, "modules": modules,
    }


@router.get("/sections/{section_id}/students")
def get_section_students(
    section_id: UUID,
    principal: Principal = Depends(get_current_principal),
) -> list[dict]:
    """Record-level authorization: teachers can ONLY access sections assigned to them."""
    if principal.is_platform_admin or principal.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="School context required.")

    role_set = set(principal.roles)
    if "students.read" not in principal.permissions and role_set != {"student"}:
        raise HTTPException(403, "Student access denied")
    is_school_oversight = bool(role_set & {"admin", "principal", "office"})

    with tenant_conn(principal.tenant_id) as conn:
        section_exists = conn.execute(
            text("SELECT id FROM sms.sections WHERE id = :sid AND branch_id = ANY(:branches)"), {"sid": section_id, "branches": principal.branch_ids}
        ).scalar_one_or_none()
        if not section_exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Section not found.")

        if not is_school_oversight:
            if "teacher" not in role_set:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
            assigned = conn.execute(
                text(
                    "SELECT 1 FROM sms.teachers t "
                    "JOIN sms.employees e ON e.id = t.employee_id "
                    "LEFT JOIN sms.teacher_assignments ta ON ta.teacher_id = t.id AND ta.section_id = :sec AND ta.is_active "
                    "LEFT JOIN sms.sections s ON s.id = :sec AND s.class_teacher_id = t.id "
                    "WHERE e.user_id = :uid AND (ta.id IS NOT NULL OR s.id IS NOT NULL) LIMIT 1"
                ),
                {"sec": section_id, "uid": principal.user_id},
            ).scalar_one_or_none()
            if not assigned:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Teachers can only access assigned classes and sections.",
                )

        rows = conn.execute(
            text(
                "SELECT id, admission_number, roll_number, first_name, last_name, enrollment_status "
                "FROM sms.students WHERE current_section_id = :sec AND branch_id = ANY(:branches) AND deleted_at IS NULL ORDER BY roll_number, first_name"
            ),
            {"sec": section_id, "branches": principal.branch_ids},
        ).mappings().all()
    return [dict(r) for r in rows]


@router.get("/students/{student_id}")
def get_student_record(
    student_id: UUID,
    principal: Principal = Depends(get_current_principal),
) -> dict:
    """Record-level authorization: student self-access, parent linked-child only, teacher assigned section."""
    if principal.is_platform_admin or principal.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="School context required.")

    role_set = set(principal.roles)
    if "students.read" not in principal.permissions and role_set != {"student"}:
        raise HTTPException(403, "Student access denied")
    with tenant_conn(principal.tenant_id) as conn:
        st = conn.execute(
            text(
                "SELECT id, user_id, admission_number, roll_number, first_name, last_name, "
                "date_of_birth, gender, blood_group, current_section_id, enrollment_status "
                "FROM sms.students WHERE id = :sid AND branch_id = ANY(:branches) AND deleted_at IS NULL"
            ),
            {"sid": student_id, "branches": principal.branch_ids},
        ).mappings().first()
        if not st:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found.")

        if role_set & {"admin", "principal", "office"}:
            return dict(st)

        allowed = False
        if "student" in role_set and st["user_id"] == principal.user_id:
            allowed = True
        if not allowed and "parent" in role_set:
            linked = conn.execute(
                text(
                    "SELECT 1 FROM sms.student_guardians sg "
                    "JOIN sms.parents p ON p.id = sg.parent_id "
                    "WHERE sg.student_id = :sid AND p.user_id = :uid LIMIT 1"
                ),
                {"sid": student_id, "uid": principal.user_id},
            ).scalar_one_or_none()
            allowed = bool(linked)
        if not allowed and "teacher" in role_set and st["current_section_id"]:
            assigned = conn.execute(
                text(
                    "SELECT 1 FROM sms.teachers t "
                    "JOIN sms.employees e ON e.id = t.employee_id "
                    "LEFT JOIN sms.teacher_assignments ta ON ta.teacher_id = t.id AND ta.section_id = :sec AND ta.is_active "
                    "LEFT JOIN sms.sections s ON s.id = :sec AND s.class_teacher_id = t.id "
                    "WHERE e.user_id = :uid AND (ta.id IS NOT NULL OR s.id IS NOT NULL) LIMIT 1"
                ),
                {"sec": st["current_section_id"], "uid": principal.user_id},
            ).scalar_one_or_none()
            allowed = bool(assigned)

        if not allowed:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to view this student record.")
        return dict(st)


@router.get("/sections/{section_id}/subjects/{subject_id}")
def assigned_subject(section_id: UUID, subject_id: UUID,
                     principal: Principal = Depends(get_current_principal)):
    if "teacher" not in principal.roles or "academics.read" not in principal.permissions:
        raise HTTPException(403, "Teacher assignment required")
    with tenant_conn(principal.tenant_id) as conn:
        subject = conn.execute(text("""
            SELECT sub.id, sub.subject_name, sub.subject_code
            FROM sms.teacher_assignments a
            JOIN sms.teachers t ON t.id=a.teacher_id
            JOIN sms.employees e ON e.id=t.employee_id
            JOIN sms.sections s ON s.id=a.section_id
            JOIN sms.subjects sub ON sub.id=a.subject_id
            WHERE e.user_id=:uid AND a.is_active AND a.section_id=:section
              AND a.subject_id=:subject AND s.branch_id=ANY(:branches)
              AND sub.is_active AND sub.deleted_at IS NULL
        """), {"uid": principal.user_id, "section": section_id, "subject": subject_id,
               "branches": principal.branch_ids}).mappings().first()
        if not subject:
            raise HTTPException(403, "Subject outside assignment")
        return dict(subject)


class SchoolUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    display_name: str = Field(min_length=2, max_length=120)
    subscription_plan: str = Field(min_length=1, max_length=30)
    status: Literal["active", "inactive", "suspended"]
    modules: set[str]


class SchoolCreate(SchoolUpdate):
    school_code: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{1,29}$")
    education_board: Literal["CBSE", "ICSE", "STATE", "IB", "CAMBRIDGE", "OTHER"]


def _set_modules(conn, tid, body, actor):
    valid = set(conn.execute(text("SELECT module_code FROM sms.modules")).scalars())
    if body.modules - valid:
        raise HTTPException(400, "Unknown school module")
    conn.execute(text("SELECT set_config('sms.tenant_id', :id, true)"), {"id": str(tid)})
    conn.execute(text("""
        INSERT INTO sms.tenant_modules (tenant_id,module_code,is_enabled)
        SELECT :id,module_code,module_code=ANY(CAST(:enabled AS text[])) FROM sms.modules
        ON CONFLICT (tenant_id,module_code) DO UPDATE SET is_enabled=excluded.is_enabled
    """), {"id": tid, "enabled": list(body.modules)})
    from app.api.v1.deps import write_audit
    write_audit(conn, tid, None, "platform.school_updated", "schools", tid,
                {"actor": str(actor.user_id), **body.model_dump(mode="json")}, None, None)


@router.post("/platform/schools", status_code=201)
def create_school(body: SchoolCreate, principal: Principal = Depends(require_platform_admin)):
    if body.school_code in {"platform", "superadmin", "super-admin"}:
        raise HTTPException(400, "Reserved school code")
    with owner_engine.begin() as conn:
        tid = conn.execute(text("""
            INSERT INTO sms.schools(school_code,display_name,education_board,status,subscription_plan)
            VALUES (:school_code,:display_name,:education_board,:status,:subscription_plan)
            ON CONFLICT (school_code) DO NOTHING RETURNING id
        """), body.model_dump()).scalar()
        if not tid:
            raise HTTPException(409, "School code already exists")
        _set_modules(conn, tid, body, principal)
        conn.execute(text("INSERT INTO sms.school_settings(tenant_id) VALUES (:id)"), {"id": tid})
        conn.execute(text("INSERT INTO sms.branches(tenant_id,branch_code,branch_name) VALUES (:id,'MAIN','Main Campus')"), {"id": tid})
    return {"id": tid}


@router.put("/platform/schools/{school_id}")
def update_school(school_id: UUID, body: SchoolUpdate, principal: Principal = Depends(require_platform_admin)):
    with owner_engine.begin() as conn:
        if not conn.execute(text("""
            UPDATE sms.schools SET display_name=:display_name, status=:status, subscription_plan=:subscription_plan
            WHERE id=:id AND deleted_at IS NULL
        """), {"id": school_id, **body.model_dump()}).rowcount:
            raise HTTPException(404, "School not found")
        _set_modules(conn, school_id, body, principal)
        if body.status != "active":
            conn.execute(text("UPDATE sms.refresh_sessions SET revoked_at=now() WHERE tenant_id=:id AND revoked_at IS NULL"), {"id": school_id})
    return {"id": school_id}


@router.get("/parents/me/children")
def linked_children(principal: Principal = Depends(get_current_principal)):
    if "parent" not in principal.roles or "students.read" not in principal.permissions:
        raise HTTPException(403, "Guardian account required")
    with tenant_conn(principal.tenant_id) as conn:
        return [dict(row) for row in conn.execute(text("""
            SELECT DISTINCT st.id, concat_ws(' ',st.first_name,st.last_name) AS name,
                   st.roll_number AS "rollNo", concat('Section ',s.section_name) AS grade
            FROM sms.parents p
            JOIN sms.student_guardians g ON g.parent_id=p.id
            JOIN sms.students st ON st.id=g.student_id
            LEFT JOIN sms.sections s ON s.id=st.current_section_id
            WHERE p.user_id=:uid AND st.branch_id=ANY(:branches) AND st.deleted_at IS NULL
            ORDER BY name
        """), {"uid": principal.user_id, "branches": principal.branch_ids}).mappings()]
