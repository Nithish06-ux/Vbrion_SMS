"""Tenant transaction and branch/year scope shared by academic services."""

from dataclasses import dataclass
from uuid import UUID

from fastapi import Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import DataError, IntegrityError

from app.api.v1.deps import Principal, require_school_user, tenant_conn, write_audit


def check(ok, detail="Access denied", status=403):
    if not ok:
        raise HTTPException(status, detail)


@dataclass
class School:
    conn: object
    user: Principal
    branch: UUID
    year: UUID | None

    def role(self, *roles):
        return bool(set(roles).intersection(self.user.roles))

    def allows(self, permission, module=None):
        return permission in self.user.permissions and (
            not module or module in self.user.enabled_modules
        )

    def query(self, sql, **params):
        return self.conn.execute(
            text(sql),
            dict(
                tid=self.user.tenant_id,
                uid=self.user.user_id,
                b=self.branch,
                y=self.year,
                **params,
            ),
        )

    def rows(self, sql, **params):
        return [dict(row) for row in self.query(sql, **params).mappings()]

    def scalar(self, sql, **params):
        return self.query(sql, **params).scalar()

    def one(self, sql, **params):
        row = self.query(sql, **params).mappings().first()
        check(row is not None, "Record not found in this scope", 404)
        return dict(row)

    def log(self, action, table, record=None, **meta):
        write_audit(
            self.conn,
            self.user.tenant_id,
            self.user.user_id,
            action,
            table,
            record,
            dict(branch=str(self.branch), **meta),
            None,
            None,
        )

    def student_scope(self):
        base = "s.branch_id=:b AND s.current_academic_year_id=:y AND s.deleted_at IS NULL AND "
        if self.role("admin", "principal", "office"):
            return base + "true"
        if self.role("teacher"):
            return (
                base
                + """EXISTS (SELECT 1 FROM sms.teacher_assignments a JOIN sms.teachers t ON t.id=a.teacher_id
             JOIN sms.employees e ON e.id=t.employee_id WHERE a.section_id=s.current_section_id AND e.user_id=:uid
             AND e.branch_id=:b AND a.academic_year_id=:y AND a.is_active AND e.employment_status='active'
             AND current_date BETWEEN a.assigned_from AND coalesce(a.assigned_to,'infinity'))"""
            )
        if self.role("parent"):
            return (
                base
                + """EXISTS (SELECT 1 FROM sms.student_guardians g JOIN sms.parents p ON p.id=g.parent_id
             WHERE g.student_id=s.id AND p.user_id=:uid AND p.is_active AND p.deleted_at IS NULL)"""
            )
        return base + ("s.user_id=:uid" if self.role("student") else "false")


def school(
    branch: UUID,
    year: UUID | None = None,
    user: Principal = Depends(require_school_user),
):
    check(branch in user.branch_ids, "Branch unavailable")
    try:
        with tenant_conn(user.tenant_id) as conn:
            db = School(conn, user, branch, year)
            check(
                db.scalar(
                    "SELECT 1 FROM sms.branches WHERE id=:b AND is_active AND deleted_at IS NULL"
                )
            )
            if not year:
                db.year = db.scalar(
                    "SELECT id FROM sms.academic_years ORDER BY is_current DESC,start_date DESC LIMIT 1"
                )
            if year:
                check(
                    db.scalar("SELECT 1 FROM sms.academic_years WHERE id=:y"),
                    "Unknown academic year",
                    404,
                )
            yield db
    except IntegrityError as exc:
        raise HTTPException(
            409,
            "Duplicate, overlapping schedule or invalid relationship. Check your entries.",
        ) from exc
    except DataError as exc:
        raise HTTPException(422, "Invalid field value or length") from exc
