"""Phase 4: library, transport (with GPS & trips), hostel, and inventory.

Revision ID: 0004_phase4_operations
Revises: 0003_phase3_exams_fees_hr
Create Date: 2026-12-29
"""
from pathlib import Path
from typing import Sequence, Union

from alembic import op

revision: str = "0004_phase4_operations"
down_revision: Union[str, None] = "0003_phase3_exams_fees_hr"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def upgrade() -> None:
    op.execute((SQL_DIR / "04_phase4_operations.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    for table in (
        "inventory_stock_movements",
        "inventory_purchase_orders",
        "inventory_items",
        "inventory_suppliers",
        "hostel_complaints",
        "hostel_attendance",
        "hostel_allocations",
        "hostel_rooms",
        "hostels",
        "vehicle_maintenance_logs",
        "transport_gps_logs",
        "transport_trips",
        "student_transport_assignments",
        "transport_stops",
        "transport_routes",
        "transport_vehicles",
        "library_loans",
        "library_book_copies",
        "library_books",
    ):
        op.execute(f"DROP TABLE IF EXISTS sms.{table} CASCADE;")
