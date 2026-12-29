"""Phase 3: HR, shifts, leave, payroll, exams, results, fees, and immutable financial ledger.

Revision ID: 0003_phase3_exams_fees_hr
Revises: 0002_phase2_people_academics
Create Date: 2026-12-29
"""
from pathlib import Path
from typing import Sequence, Union

from alembic import op

revision: str = "0003_phase3_exams_fees_hr"
down_revision: Union[str, None] = "0002_phase2_people_academics"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def upgrade() -> None:
    op.execute((SQL_DIR / "03_phase3_exams_fees_hr.sql").read_text(encoding="utf-8"))


def downgrade() -> None:
    op.execute(
        "ALTER TABLE sms.attendance_corrections "
        "DROP CONSTRAINT IF EXISTS attendance_corrections_emp_att_fkey;"
    )
    for table in (
        "financial_ledger_entries",
        "fee_refunds",
        "fee_payments",
        "fee_invoice_items",
        "fee_invoices",
        "student_fee_assignments",
        "fee_structures",
        "fee_categories",
        "report_cards",
        "exam_result_revisions",
        "exam_results",
        "exam_schedules",
        "exams",
        "grading_scales",
        "payslips",
        "payroll_runs",
        "employee_salary_items",
        "employee_salary_structures",
        "salary_components",
        "leave_requests",
        "leave_balances",
        "leave_types",
        "employee_attendance",
        "employee_shift_assignments",
        "work_shifts",
    ):
        op.execute(f"DROP TABLE IF EXISTS sms.{table} CASCADE;")
