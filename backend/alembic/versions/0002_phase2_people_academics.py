"""Phase 2: departments, employees, teachers, academics, students, parents, admissions, timetable, attendance.

Revision ID: 0002_phase2_people_academics
Revises: 0001_phase1_extend_security
Create Date: 2026-12-29
"""
from pathlib import Path
from typing import Sequence, Union

from alembic import op

revision: str = "0002_phase2_people_academics"
down_revision: Union[str, None] = "0001_phase1_extend_security"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def upgrade() -> None:
    op.execute((SQL_DIR / "02_phase2_people_academics.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    for table in (
        "attendance_corrections",
        "student_attendance",
        "timetable_substitutions",
        "timetable_slots",
        "admissions",
        "student_guardians",
        "parents",
        "student_transfers_alumni",
        "student_enrollments",
        "students",
        "lesson_plans",
        "teacher_assignments",
        "class_curriculum",
        "subjects",
        "sections",
        "classes",
        "classrooms",
        "academic_terms",
        "teachers",
        "employees",
        "departments",
    ):
        op.execute(f"DROP TABLE IF EXISTS sms.{table} CASCADE;")
