"""Idempotent seed script extending Phase 1 roles (adds restricted `driver`), permissions, and mappings."""
from sqlalchemy import text

from app.core.database import engine

EXTRA_ROLES = [
    ("driver", "Transport Driver", "Restricted transport access for assigned trips, GPS updates, and boarding status"),
]

EXTRA_PERMISSIONS = [
    ("students.read", "Read student profiles and enrollments"),
    ("students.manage", "Create, update, promote, and transfer students"),
    ("parents.read", "Read parent/guardian records"),
    ("parents.manage", "Create and manage parent/guardian links"),
    ("admissions.read", "Read admission applications"),
    ("admissions.manage", "Verify, approve, and convert admissions"),
    ("teachers.read", "Read teacher records and assignments"),
    ("teachers.manage", "Manage teacher profiles and assignments"),
    ("hr.read", "Read employee HR records"),
    ("hr.manage", "Manage employees, shifts, and leaves"),
    ("payroll.read", "Read payroll runs and payslips"),
    ("payroll.manage", "Process and approve payroll"),
    ("academics.read", "Read classes, sections, subjects, and curriculum"),
    ("academics.manage", "Manage classes, sections, subjects, and lesson plans"),
    ("attendance.read", "Read attendance logs"),
    ("attendance.mark", "Record and correct attendance"),
    ("timetable.read", "View timetable and substitutions"),
    ("timetable.manage", "Manage timetable slots and substitutions"),
    ("exams.read", "Read exam schedules and results"),
    ("exams.manage", "Create exams, enter marks, approve and publish results"),
    ("fees.read", "Read fee invoices, payments, and receipts"),
    ("fees.manage", "Manage fee structures, invoices, collections, and refunds"),
    ("ledger.read", "Read immutable financial ledger entries"),
    ("ledger.post", "Post journal entries to financial ledger"),
    ("library.read", "Search library catalog and loans"),
    ("library.manage", "Manage books, copies, issues, returns, and fines"),
    ("transport.read", "Read transport routes, stops, and live vehicle locations"),
    ("transport.manage", "Manage vehicles, routes, maintenance, and assignments"),
    ("transport.driver_ops", "Update assigned trip status, GPS coordinates, and boarding logs"),
    ("hostel.read", "Read hostel rooms, allocations, and attendance"),
    ("hostel.manage", "Manage hostels, room allocations, and complaints"),
    ("inventory.read", "Read inventory stock and purchase orders"),
    ("inventory.manage", "Manage suppliers, items, POs, and stock movements"),
    ("lms.read", "Access LMS courses and materials"),
    ("lms.manage", "Create LMS courses, materials, assignments, and grades"),
    ("sports.read", "Read sports activities, events, and achievements"),
    ("sports.manage", "Manage sports enrollments, events, and achievements"),
    ("notifications.read", "Read own notifications and conversations"),
    ("notifications.send", "Send announcements and notifications"),
    ("ai.use", "Invoke permitted AI modules"),
    ("ai.review", "Approve or reject AI-generated papers and early warnings"),
    ("security.manage", "Manage consent records, devices, and retention policies"),
]

ROLE_GRANTS = {
    "admin": [p[0] for p in EXTRA_PERMISSIONS if p[0] != "transport.driver_ops"],
    "principal": [
        "students.read", "parents.read", "admissions.read", "admissions.manage",
        "teachers.read", "hr.read", "payroll.read", "academics.read", "academics.manage",
        "attendance.read", "timetable.read", "timetable.manage", "exams.read", "exams.manage",
        "fees.read", "ledger.read", "library.read", "transport.read", "hostel.read",
        "inventory.read", "lms.read", "sports.read", "notifications.read", "notifications.send",
        "ai.use", "ai.review",
    ],
    "hr": [
        "teachers.read", "teachers.manage", "hr.read", "hr.manage",
        "payroll.read", "payroll.manage", "attendance.read", "attendance.mark",
        "notifications.read", "notifications.send",
    ],
    "office": [
        "students.read", "students.manage", "parents.read", "parents.manage",
        "admissions.read", "admissions.manage", "fees.read", "fees.manage",
        "ledger.read", "ledger.post", "library.read", "library.manage",
        "transport.read", "transport.manage", "hostel.read", "hostel.manage",
        "inventory.read", "inventory.manage", "notifications.read", "notifications.send",
    ],
    "teacher": [
        "students.read", "parents.read", "academics.read", "academics.manage",
        "attendance.read", "attendance.mark", "timetable.read", "exams.read", "exams.manage",
        "library.read", "lms.read", "lms.manage", "sports.read", "notifications.read",
        "notifications.send", "ai.use", "ai.review",
    ],
    "student": [
        "academics.read", "attendance.read", "timetable.read", "exams.read",
        "fees.read", "library.read", "transport.read", "hostel.read",
        "lms.read", "sports.read", "notifications.read",
    ],
    "parent": [
        "students.read", "academics.read", "attendance.read", "timetable.read",
        "exams.read", "fees.read", "transport.read", "hostel.read",
        "lms.read", "sports.read", "notifications.read",
    ],
    "driver": [
        "profile.read_self", "profile.update_self", "modules.read",
        "transport.read", "transport.driver_ops", "notifications.read",
    ],
}


# Original core catalog plus the extended module permissions above.
CORE_ROLES = [('admin', 'School Admin', 'School setup, user accounts and access management'),
 ('hr', 'Human Resources', 'Staff lifecycle, attendance, leave and payroll'),
 ('office',
  'Office / Accountant',
  'Admissions, school office, collections and accounts'),
 ('parent', 'Parent', 'Linked children and parent portal'),
 ('principal', 'Principal', 'School management, oversight and approvals'),
 ('student', 'Student', 'Own student record and academic portal'),
 ('teacher', 'Teacher', 'Assigned classes, academics and attendance')]
CORE_PERMISSIONS = [('academic_years.manage', 'Create and update academic years'),
 ('academic_years.read', 'Read academic years'),
 ('audit.read', 'Read authorised audit history'),
 ('branches.manage', 'Create and update branches'),
 ('branches.read', 'Read school branches'),
 ('modules.manage', 'Manage optional module activation'),
 ('modules.read', 'Read available and enabled modules'),
 ('profile.read_self', 'View own account'),
 ('profile.update_self', 'Update permitted fields in own account'),
 ('roles.assign', 'Assign approved school roles'),
 ('school.manage', 'Manage school settings'),
 ('school.read', 'Read school settings'),
 ('users.manage', 'Manage school user accounts'),
 ('users.read', 'Read authorised user records')]
CORE_GRANTS = {'admin': ['academic_years.manage',
           'academic_years.read',
           'audit.read',
           'branches.manage',
           'branches.read',
           'modules.manage',
           'modules.read',
           'profile.read_self',
           'profile.update_self',
           'roles.assign',
           'school.manage',
           'school.read',
           'users.manage',
           'users.read'],
 'driver': [],
 'hr': ['academic_years.read',
        'branches.read',
        'modules.read',
        'profile.read_self',
        'profile.update_self'],
 'office': ['academic_years.read',
            'branches.read',
            'modules.read',
            'profile.read_self',
            'profile.update_self'],
 'parent': ['academic_years.read',
            'modules.read',
            'profile.read_self',
            'profile.update_self'],
 'principal': ['academic_years.read',
               'audit.read',
               'branches.read',
               'modules.read',
               'profile.read_self',
               'profile.update_self',
               'school.read'],
 'student': ['academic_years.read',
             'modules.read',
             'profile.read_self',
             'profile.update_self'],
 'teacher': ['academic_years.read',
             'modules.read',
             'profile.read_self',
             'profile.update_self']}
MODULES = [('admissions', 'Admissions and student lifecycle', 1),
 ('ai_question_papers', 'AI question papers', 4),
 ('attendance', 'Student attendance', 1),
 ('coaching', 'Coaching', 3),
 ('early_warning', 'Early-warning analytics', 4),
 ('exams', 'Examinations and report cards', 1),
 ('fees', 'Fees, payments and receipts', 1),
 ('gatepass', 'Gate passes', 2),
 ('hostel', 'Hostel', 2),
 ('hr', 'Staff and HR', 2),
 ('inventory', 'Stock and inventory', 2),
 ('leadership', 'Student leadership', 3),
 ('lesson_plans', 'Lesson plans', 3),
 ('library', 'Library', 2),
 ('lms', 'Learning management', 3),
 ('payroll', 'Payroll', 2),
 ('portfolios', 'Student portfolios', 3),
 ('school_settings', 'School and board configuration', 1),
 ('sports', 'Sports and fitness', 3),
 ('timetable', 'Timetable and substitution', 1),
 ('translation', 'Multilingual translation', 4),
 ('transport', 'Transport and GPS', 2),
 ('voice_assistant', 'Voice assistant', 4)]


def ensure_catalog(conn):
    for code, name, tier in MODULES:
        conn.execute(text("""
            INSERT INTO sms.modules (module_code,module_name,tier)
            VALUES (:code,:name,:tier) ON CONFLICT DO NOTHING
        """), {"code": code, "name": name, "tier": tier})
    for role_code, role_name, desc in CORE_ROLES + EXTRA_ROLES:
        conn.execute(
            text(
                "INSERT INTO sms.roles (role_code, role_name, description) "
                "VALUES (:code, :name, :desc) "
                "ON CONFLICT (role_code) DO NOTHING"
            ),
            {"code": role_code, "name": role_name, "desc": desc},
        )
    for perm_code, desc in CORE_PERMISSIONS + EXTRA_PERMISSIONS:
        conn.execute(
            text(
                "INSERT INTO sms.permissions (permission_code, description) "
                "VALUES (:code, :desc) "
                "ON CONFLICT (permission_code) DO NOTHING"
            ),
            {"code": perm_code, "desc": desc},
        )
    for role_code, perms in ROLE_GRANTS.items():
        for perm_code in CORE_GRANTS[role_code] + perms:
            conn.execute(
                text(
                    "INSERT INTO sms.role_permissions (role_code, permission_code) "
                    "VALUES (:role, :perm) ON CONFLICT DO NOTHING"
                ),
                {"role": role_code, "perm": perm_code},
            )


def seed() -> None:
    with engine.begin() as conn:
        ensure_catalog(conn)
        roles_count = conn.execute(text("SELECT count(*) FROM sms.roles")).scalar_one()
        perms_count = conn.execute(text("SELECT count(*) FROM sms.permissions")).scalar_one()
        rp_count = conn.execute(text("SELECT count(*) FROM sms.role_permissions")).scalar_one()
    print(f"Seeded RBAC cleanly: {roles_count} roles, {perms_count} permissions, {rp_count} role_permissions.")


if __name__ == "__main__":
    seed()
