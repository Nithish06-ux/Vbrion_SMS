"""Phase 1: extend existing sms core tables and add security/compliance tables.

Revision ID: 0001_phase1_extend_security
Revises:
Create Date: 2026-12-29
"""
from pathlib import Path
from typing import Sequence, Union

from alembic import op

revision: str = "0001_phase1_extend_security"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def upgrade() -> None:
    op.execute((SQL_DIR / "00_extensions_and_helpers.sql").read_text(encoding="utf-8"))
    op.execute((SQL_DIR / "01_phase1_extend.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    # Only drop tables added by this revision; never drop pre-existing Phase 1 tables.
    for table in (
        "driver_access_profiles",
        "data_retention_policies",
        "registered_devices",
        "consent_records",
        "password_reset_tokens",
        "login_attempts",
    ):
        op.execute(f"DROP TABLE IF EXISTS sms.{table} CASCADE;")
