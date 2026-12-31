"""Explicit allowlists drive both forms and server authorization."""

from dataclasses import dataclass

from .repository import check


@dataclass(frozen=True)
class Resource:
    key: str
    name: str
    group: str
    permission: str
    module: str | None
    readers: str
    writers: str
    fields: str
    extra: str
    write_permission: str

    def allowed(self, db, write=False):
        if write and not self.allowed(db):
            return False
        return db.role(
            *(self.writers if write else self.readers).split()
        ) and db.allows(
            self.write_permission if write else self.permission, self.module
        )

    @property
    def editable(self):
        return [k.strip("*") for k in self.fields.split()]


catalog = {}


def add(
    key,
    name,
    group,
    permission,
    readers,
    writers="",
    fields="",
    extra="",
    module=None,
    write=None,
):
    catalog[key] = Resource(
        key,
        name,
        group,
        permission + ".read",
        module,
        readers,
        writers,
        fields,
        extra,
        write or permission + ".manage",
    )


A = "admin"
P = "principal"
AP = "admin principal"
AO = "admin office"
STAFF = "admin principal office"
ALL = "admin principal office teacher student parent"
CONFIG = "School configuration"
MASTER = "Academic master"
add("settings", "School settings", CONFIG, "school", AP, A, module="school_settings")
add(
    "branches",
    "Branches",
    CONFIG,
    "branches",
    A,
    A,
    "branch_name* branch_code* city address phone email is_active",
    module="school_settings",
)
add(
    "academic_events",
    "Holidays & events",
    CONFIG,
    "school",
    AP,
    A,
    "label* event_date* kind*",
    module="school_settings",
)
add(
    "academic_years",
    "Academic years",
    MASTER,
    "academic_years",
    AP,
    A,
    "year_name* start_date* end_date* status* is_current",
)
for key, name, fields in [
    (
        "academic_terms",
        "Terms & semesters",
        "term_name* term_code* term_order start_date* end_date* is_current",
    ),
    (
        "classes",
        "Classes",
        "class_name* class_code* grade_level* capacity education_board description is_active",
    ),
    (
        "sections",
        "Sections",
        "section_name* class_id* classroom_id class_teacher_id max_capacity is_active",
    ),
    (
        "subjects",
        "Subjects",
        "subject_name* subject_code* department_id subject_type credits education_board is_active",
    ),
    (
        "classrooms",
        "Classrooms",
        "room_name* room_code* capacity building floor room_type is_active",
    ),
    (
        "class_curriculum",
        "Curriculum",
        "class_id* subject_id* periods_per_week syllabus_code max_marks pass_marks is_mandatory",
    ),
    (
        "teacher_assignments",
        "Teacher allocation",
        "teacher_id* section_id* subject_id* assigned_from assigned_to is_class_advisor is_active",
    ),
]:
    add(key, name, MASTER, "academics", AP, AP, fields)
add(
    "departments",
    "Departments",
    "Teachers",
    "teachers",
    "admin principal hr",
    "admin hr",
    "dept_name* dept_code* description is_active",
)
add(
    "employees",
    "Employees",
    "Teachers",
    "teachers",
    "admin hr",
    "admin hr",
    "first_name* last_name employee_code* designation* department_id qualifications joining_date* employment_status email phone user_id",
)
add(
    "teachers",
    "Teacher directory",
    "Teachers",
    "teachers",
    "admin principal hr",
    "admin hr",
    "employee_id* specialization experience_years max_weekly_periods is_class_advisor_eligible",
)
add(
    "admissions",
    "Applications",
    "Admissions",
    "admissions",
    STAFF,
    AO,
    "application_number* applicant_first_name* applicant_last_name applied_class_id* date_of_birth* gender parent_name* parent_phone* parent_email previous_school_name admission_fee_amount",
    "application_status verification_status admission_fee_paid converted_student_id",
    "admissions",
)
add(
    "students",
    "Student directory",
    "Students",
    "students",
    ALL,
    AO,
    "first_name* last_name admission_number* current_section_id* roll_number admission_date enrollment_status photo_url date_of_birth* gender user_id emergency_contact_name emergency_contact_phone previous_school_name medical_summary allergies",
)
add(
    "parents",
    "Parent directory",
    "Parents",
    "parents",
    STAFF,
    AO,
    "full_name* phone* relationship_default email emergency_contact_phone communication_channel preferred_language occupation user_id is_active",
)
add(
    "student_guardians",
    "Guardian links",
    "Parents",
    "parents",
    STAFF,
    AO,
    "student_id* parent_id* relationship* is_primary_contact is_emergency_contact is_fee_payer is_pickup_authorized",
)
add(
    "attendance",
    "Register & reports",
    "Attendance",
    "attendance",
    ALL,
    "admin teacher",
    module="attendance",
    write="attendance.mark",
)
add(
    "academic_periods",
    "Period configuration",
    "Timetable",
    "timetable",
    AP,
    A,
    "period_number* label* start_time* end_time* is_active",
    module="timetable",
)
add(
    "timetable_slots",
    "Weekly timetable",
    "Timetable",
    "timetable",
    ALL,
    A,
    "section_id* subject_id* teacher_id* classroom_id day_of_week* period_number* start_time* end_time* schedule_status",
    module="timetable",
)
add(
    "timetable_substitutions",
    "Substitutions",
    "Timetable",
    "timetable",
    AP,
    A,
    "timetable_slot_id* substitution_date* reason",
    "substitute_teacher_id status",
    "timetable",
)
add(
    "exams",
    "Exams",
    "Examinations",
    "exams",
    AP,
    P,
    "exam_name* exam_code* exam_type* term_id start_date* end_date*",
    "status",
    "exams",
)
add(
    "exam_schedules",
    "Exam schedules",
    "Examinations",
    "exams",
    AP,
    P,
    "exam_id* class_id* section_id* subject_id* classroom_id exam_date* start_time* end_time* max_marks* pass_marks*",
    module="exams",
)
add(
    "grading_scales",
    "Grade scales",
    "Examinations",
    "exams",
    AP,
    P,
    "scale_name* grade_label* min_pct* max_pct* grade_point is_pass education_board",
    module="exams",
)
add(
    "exam_results",
    "Marks & report cards",
    "Examinations",
    "exams",
    ALL,
    "teacher",
    "exam_schedule_id* student_id* marks_obtained* teacher_remarks",
    "grade_label result_status approval_status",
    "exams",
)


def get(db, key, write=False):
    check(key in catalog, "Unknown page", 404)
    r = catalog[key]
    if (
        key == "students"
        and not write
        and db.role("student")
        and db.allows("profile.read_self")
    ):
        return r
    check(r.allowed(db, write))
    return r


def pages(db):
    return [
        dict(key=k, group=r.group, name=r.name, write=r.allowed(db, True))
        for k, r in catalog.items()
        if r.allowed(db)
        or (k == "students" and db.role("student") and db.allows("profile.read_self"))
    ]
