"""Register all SQLAlchemy models on Base.metadata across Phases 1–5."""
from app.models import exams_fees_hr, lms_comms_ai, operations, people_academics, platform_security

__all__ = [
    "platform_security",
    "people_academics",
    "exams_fees_hr",
    "operations",
    "lms_comms_ai",
]

from app.academic.models import Event, Attachment, AttendanceReceipt
