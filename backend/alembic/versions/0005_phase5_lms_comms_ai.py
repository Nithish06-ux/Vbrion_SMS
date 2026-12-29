"""Phase 5: LMS, sports & activities, communication/notifications, AI & analytics, RLS & runtime grants.

Revision ID: 0005_phase5_lms_comms_ai
Revises: 0004_phase4_operations
Create Date: 2026-12-29
"""
from pathlib import Path
from typing import Sequence, Union

from alembic import op

revision: str = "0005_phase5_lms_comms_ai"
down_revision: Union[str, None] = "0004_phase4_operations"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def upgrade() -> None:
    op.execute((SQL_DIR / "05_phase5_lms_comms_ai.sql").read_text(encoding="utf-8"))
    op.execute((SQL_DIR / "06_rls_and_grants.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    for table in (
        "student_early_warnings",
        "ai_question_papers",
        "ai_requests",
        "conversation_messages",
        "conversation_participants",
        "conversation_threads",
        "notifications",
        "sports_achievements",
        "sports_events",
        "sports_participations",
        "sports_activities",
        "lms_progress",
        "lms_submissions",
        "lms_assignments",
        "lms_materials",
        "lms_courses",
    ):
        op.execute(f"DROP TABLE IF EXISTS sms.{table} CASCADE;")
