-- 02_phase2_people_academics.sql
-- Phase 2: Departments, employees, teachers, academics, students, parents, admissions, timetable, attendance.


CREATE TABLE IF NOT EXISTS sms.departments (
	branch_id UUID, 
	dept_code VARCHAR(30) NOT NULL, 
	dept_name VARCHAR(120) NOT NULL, 
	description TEXT, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT departments_pkey PRIMARY KEY (id), 
	CONSTRAINT departments_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT departments_tenant_code_key UNIQUE (tenant_id, dept_code), 
	CONSTRAINT departments_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT departments_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.employees (
	branch_id UUID, 
	user_id UUID, 
	department_id UUID, 
	employee_code VARCHAR(40) NOT NULL, 
	designation VARCHAR(100) NOT NULL, 
	first_name VARCHAR(80) NOT NULL, 
	last_name VARCHAR(80), 
	date_of_birth DATE, 
	gender VARCHAR(20), 
	email TEXT, 
	phone VARCHAR(25), 
	address TEXT, 
	qualifications TEXT, 
	joining_date DATE NOT NULL, 
	employment_type VARCHAR(20) DEFAULT 'full_time' NOT NULL, 
	employment_status VARCHAR(20) DEFAULT 'active' NOT NULL, 
	photo_url TEXT, 
	emergency_contact_name VARCHAR(120), 
	emergency_contact_phone VARCHAR(25), 
	document_refs JSONB DEFAULT '[]'::jsonb NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT employees_pkey PRIMARY KEY (id), 
	CONSTRAINT employees_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT employees_tenant_code_key UNIQUE (tenant_id, employee_code), 
	CONSTRAINT employees_employment_type_check CHECK (employment_type IN ('full_time','part_time','contract','visiting','probation')), 
	CONSTRAINT employees_employment_status_check CHECK (employment_status IN ('active','on_leave','suspended','resigned','terminated','retired')), 
	CONSTRAINT employees_document_refs_is_array_check CHECK (jsonb_typeof(document_refs) = 'array'), 
	CONSTRAINT employees_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT employees_user_fkey FOREIGN KEY(tenant_id, user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT employees_department_fkey FOREIGN KEY(tenant_id, department_id) REFERENCES sms.departments (tenant_id, id), 
	CONSTRAINT employees_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE UNIQUE INDEX IF NOT EXISTS employees_tenant_user_uq ON sms.employees (tenant_id, user_id) WHERE user_id IS NOT NULL;


CREATE TABLE IF NOT EXISTS sms.teachers (
	employee_id UUID NOT NULL, 
	specialization VARCHAR(160), 
	experience_years NUMERIC(4, 1) DEFAULT '0' NOT NULL, 
	max_weekly_periods SMALLINT DEFAULT '30' NOT NULL, 
	is_class_advisor_eligible BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT teachers_pkey PRIMARY KEY (id), 
	CONSTRAINT teachers_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT teachers_tenant_employee_key UNIQUE (tenant_id, employee_id), 
	CONSTRAINT teachers_experience_nonneg_check CHECK (experience_years >= 0), 
	CONSTRAINT teachers_max_periods_pos_check CHECK (max_weekly_periods > 0), 
	CONSTRAINT teachers_employee_fkey FOREIGN KEY(tenant_id, employee_id) REFERENCES sms.employees (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT teachers_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.academic_terms (
	academic_year_id UUID NOT NULL, 
	term_code VARCHAR(30) NOT NULL, 
	term_name VARCHAR(80) NOT NULL, 
	term_order SMALLINT DEFAULT '1' NOT NULL, 
	start_date DATE NOT NULL, 
	end_date DATE NOT NULL, 
	is_current BOOLEAN DEFAULT false NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT academic_terms_pkey PRIMARY KEY (id), 
	CONSTRAINT academic_terms_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT academic_terms_year_code_key UNIQUE (tenant_id, academic_year_id, term_code), 
	CONSTRAINT academic_terms_date_range_check CHECK (end_date >= start_date), 
	CONSTRAINT academic_terms_term_order_pos_check CHECK (term_order > 0), 
	CONSTRAINT academic_terms_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT academic_terms_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.classrooms (
	branch_id UUID NOT NULL, 
	room_code VARCHAR(30) NOT NULL, 
	room_name VARCHAR(100) NOT NULL, 
	building VARCHAR(80), 
	floor VARCHAR(20), 
	capacity INTEGER DEFAULT '40' NOT NULL, 
	room_type VARCHAR(30) DEFAULT 'classroom' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT classrooms_pkey PRIMARY KEY (id), 
	CONSTRAINT classrooms_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT classrooms_branch_room_key UNIQUE (tenant_id, branch_id, room_code), 
	CONSTRAINT classrooms_capacity_pos_check CHECK (capacity > 0), 
	CONSTRAINT classrooms_room_type_check CHECK (room_type IN ('classroom','lab','auditorium','library','sports','computer_lab','seminar')), 
	CONSTRAINT classrooms_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT classrooms_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.classes (
	branch_id UUID, 
	class_code VARCHAR(30) NOT NULL, 
	class_name VARCHAR(80) NOT NULL, 
	grade_level SMALLINT NOT NULL, 
	education_board VARCHAR(30) DEFAULT 'OTHER' NOT NULL, 
	capacity INTEGER, 
	description TEXT, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT classes_pkey PRIMARY KEY (id), 
	CONSTRAINT classes_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT classes_tenant_code_key UNIQUE (tenant_id, class_code), 
	CONSTRAINT classes_education_board_check CHECK (education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')), 
	CONSTRAINT classes_capacity_pos_check CHECK (capacity IS NULL OR capacity > 0), 
	CONSTRAINT classes_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT classes_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.sections (
	branch_id UUID, 
	class_id UUID NOT NULL, 
	academic_year_id UUID NOT NULL, 
	section_name VARCHAR(20) NOT NULL, 
	classroom_id UUID, 
	class_teacher_id UUID, 
	max_capacity INTEGER DEFAULT '40' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT sections_pkey PRIMARY KEY (id), 
	CONSTRAINT sections_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT sections_unique_per_year_key UNIQUE (tenant_id, class_id, academic_year_id, section_name), 
	CONSTRAINT sections_max_capacity_pos_check CHECK (max_capacity > 0), 
	CONSTRAINT sections_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT sections_class_fkey FOREIGN KEY(tenant_id, class_id) REFERENCES sms.classes (tenant_id, id), 
	CONSTRAINT sections_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT sections_classroom_fkey FOREIGN KEY(tenant_id, classroom_id) REFERENCES sms.classrooms (tenant_id, id), 
	CONSTRAINT sections_class_teacher_fkey FOREIGN KEY(tenant_id, class_teacher_id) REFERENCES sms.teachers (tenant_id, id), 
	CONSTRAINT sections_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.subjects (
	department_id UUID, 
	subject_code VARCHAR(30) NOT NULL, 
	subject_name VARCHAR(120) NOT NULL, 
	education_board VARCHAR(30) DEFAULT 'OTHER' NOT NULL, 
	subject_type VARCHAR(30) DEFAULT 'core' NOT NULL, 
	credits NUMERIC(4, 2) DEFAULT '0' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT subjects_pkey PRIMARY KEY (id), 
	CONSTRAINT subjects_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT subjects_tenant_code_key UNIQUE (tenant_id, subject_code), 
	CONSTRAINT subjects_education_board_check CHECK (education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')), 
	CONSTRAINT subjects_subject_type_check CHECK (subject_type IN ('core','elective','co_curricular','language','lab','practical')), 
	CONSTRAINT subjects_credits_nonneg_check CHECK (credits >= 0), 
	CONSTRAINT subjects_department_fkey FOREIGN KEY(tenant_id, department_id) REFERENCES sms.departments (tenant_id, id), 
	CONSTRAINT subjects_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.class_curriculum (
	academic_year_id UUID NOT NULL, 
	class_id UUID NOT NULL, 
	subject_id UUID NOT NULL, 
	education_board VARCHAR(30) DEFAULT 'OTHER' NOT NULL, 
	syllabus_code VARCHAR(60), 
	periods_per_week SMALLINT DEFAULT '5' NOT NULL, 
	max_marks NUMERIC(6, 2) DEFAULT '100' NOT NULL, 
	pass_marks NUMERIC(6, 2) DEFAULT '35' NOT NULL, 
	is_mandatory BOOLEAN DEFAULT true NOT NULL, 
	metadata JSONB DEFAULT '{}'::jsonb NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT class_curriculum_pkey PRIMARY KEY (id), 
	CONSTRAINT class_curriculum_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT class_curriculum_unique_key UNIQUE (tenant_id, academic_year_id, class_id, subject_id), 
	CONSTRAINT class_curriculum_marks_range_check CHECK (max_marks >= pass_marks AND pass_marks >= 0), 
	CONSTRAINT class_curriculum_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT class_curriculum_class_fkey FOREIGN KEY(tenant_id, class_id) REFERENCES sms.classes (tenant_id, id), 
	CONSTRAINT class_curriculum_subject_fkey FOREIGN KEY(tenant_id, subject_id) REFERENCES sms.subjects (tenant_id, id), 
	CONSTRAINT class_curriculum_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.teacher_assignments (
	academic_year_id UUID NOT NULL, 
	teacher_id UUID NOT NULL, 
	section_id UUID NOT NULL, 
	subject_id UUID NOT NULL, 
	is_class_advisor BOOLEAN DEFAULT false NOT NULL, 
	assigned_from DATE DEFAULT CURRENT_DATE NOT NULL, 
	assigned_to DATE, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT teacher_assignments_pkey PRIMARY KEY (id), 
	CONSTRAINT teacher_assignments_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT teacher_assignments_unique_key UNIQUE (tenant_id, academic_year_id, teacher_id, section_id, subject_id), 
	CONSTRAINT teacher_assignments_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT teacher_assignments_teacher_fkey FOREIGN KEY(tenant_id, teacher_id) REFERENCES sms.teachers (tenant_id, id), 
	CONSTRAINT teacher_assignments_section_fkey FOREIGN KEY(tenant_id, section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT teacher_assignments_subject_fkey FOREIGN KEY(tenant_id, subject_id) REFERENCES sms.subjects (tenant_id, id), 
	CONSTRAINT teacher_assignments_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.lesson_plans (
	academic_year_id UUID NOT NULL, 
	term_id UUID, 
	section_id UUID NOT NULL, 
	subject_id UUID NOT NULL, 
	teacher_id UUID NOT NULL, 
	unit_title VARCHAR(160) NOT NULL, 
	topic_title VARCHAR(200) NOT NULL, 
	learning_objectives TEXT, 
	planned_date DATE, 
	completed_date DATE, 
	completion_pct NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	status VARCHAR(20) DEFAULT 'planned' NOT NULL, 
	resource_refs JSONB DEFAULT '[]'::jsonb NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT lesson_plans_pkey PRIMARY KEY (id), 
	CONSTRAINT lesson_plans_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT lesson_plans_completion_pct_range_check CHECK (completion_pct BETWEEN 0 AND 100), 
	CONSTRAINT lesson_plans_status_check CHECK (status IN ('planned','in_progress','completed','deferred')), 
	CONSTRAINT lesson_plans_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT lesson_plans_term_fkey FOREIGN KEY(tenant_id, term_id) REFERENCES sms.academic_terms (tenant_id, id), 
	CONSTRAINT lesson_plans_section_fkey FOREIGN KEY(tenant_id, section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT lesson_plans_subject_fkey FOREIGN KEY(tenant_id, subject_id) REFERENCES sms.subjects (tenant_id, id), 
	CONSTRAINT lesson_plans_teacher_fkey FOREIGN KEY(tenant_id, teacher_id) REFERENCES sms.teachers (tenant_id, id), 
	CONSTRAINT lesson_plans_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.students (
	branch_id UUID, 
	user_id UUID, 
	admission_number VARCHAR(50) NOT NULL, 
	roll_number VARCHAR(30), 
	first_name VARCHAR(80) NOT NULL, 
	last_name VARCHAR(80), 
	date_of_birth DATE NOT NULL, 
	gender VARCHAR(20), 
	blood_group VARCHAR(10), 
	nationality VARCHAR(80), 
	photo_url TEXT, 
	email TEXT, 
	phone VARCHAR(25), 
	address TEXT, 
	city VARCHAR(100), 
	state VARCHAR(100), 
	postal_code VARCHAR(20), 
	admission_date DATE DEFAULT CURRENT_DATE NOT NULL, 
	current_academic_year_id UUID, 
	current_section_id UUID, 
	previous_school_name VARCHAR(200), 
	previous_school_board VARCHAR(30), 
	previous_school_tc_ref TEXT, 
	emergency_contact_name VARCHAR(120), 
	emergency_contact_phone VARCHAR(25), 
	emergency_contact_relation VARCHAR(40), 
	medical_summary TEXT, 
	allergies TEXT, 
	enrollment_status VARCHAR(20) DEFAULT 'active' NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT students_pkey PRIMARY KEY (id), 
	CONSTRAINT students_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT students_tenant_adm_no_key UNIQUE (tenant_id, admission_number), 
	CONSTRAINT students_enrollment_status_check CHECK (enrollment_status IN ('active','promoted','transferred','graduated','withdrawn','alumni','suspended')), 
	CONSTRAINT students_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT students_user_fkey FOREIGN KEY(tenant_id, user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT students_year_fkey FOREIGN KEY(tenant_id, current_academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT students_section_fkey FOREIGN KEY(tenant_id, current_section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT students_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS students_tenant_section_idx ON sms.students (tenant_id, current_section_id);
CREATE UNIQUE INDEX IF NOT EXISTS students_tenant_user_uq ON sms.students (tenant_id, user_id) WHERE user_id IS NOT NULL;


CREATE TABLE IF NOT EXISTS sms.student_enrollments (
	student_id UUID NOT NULL, 
	academic_year_id UUID NOT NULL, 
	class_id UUID NOT NULL, 
	section_id UUID NOT NULL, 
	roll_number VARCHAR(30), 
	enrollment_date DATE DEFAULT CURRENT_DATE NOT NULL, 
	exit_date DATE, 
	outcome VARCHAR(20) DEFAULT 'enrolled' NOT NULL, 
	remarks TEXT, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT student_enrollments_pkey PRIMARY KEY (id), 
	CONSTRAINT student_enrollments_student_year_key UNIQUE (tenant_id, student_id, academic_year_id), 
	CONSTRAINT student_enrollments_outcome_check CHECK (outcome IN ('enrolled','promoted','retained','transferred','graduated','withdrawn')), 
	CONSTRAINT student_enrollments_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT student_enrollments_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT student_enrollments_class_fkey FOREIGN KEY(tenant_id, class_id) REFERENCES sms.classes (tenant_id, id), 
	CONSTRAINT student_enrollments_section_fkey FOREIGN KEY(tenant_id, section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT student_enrollments_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.student_transfers_alumni (
	student_id UUID NOT NULL, 
	record_type VARCHAR(20) NOT NULL, 
	effective_date DATE NOT NULL, 
	destination_school VARCHAR(200), 
	tc_number VARCHAR(60), 
	reason TEXT, 
	alumni_email TEXT, 
	alumni_phone VARCHAR(25), 
	current_institution VARCHAR(200), 
	approved_by_user_id UUID, 
	document_url TEXT, 
	remarks TEXT, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT student_transfers_alumni_pkey PRIMARY KEY (id), 
	CONSTRAINT student_transfers_alumni_record_type_check CHECK (record_type IN ('transfer_out','graduation','alumni','withdrawal')), 
	CONSTRAINT student_transfers_alumni_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT student_transfers_alumni_approver_fkey FOREIGN KEY(tenant_id, approved_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT student_transfers_alumni_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.parents (
	user_id UUID, 
	full_name VARCHAR(160) NOT NULL, 
	relationship_default VARCHAR(40) DEFAULT 'guardian' NOT NULL, 
	phone VARCHAR(25) NOT NULL, 
	email TEXT, 
	occupation VARCHAR(100), 
	address TEXT, 
	emergency_contact_phone VARCHAR(25), 
	communication_channel VARCHAR(20) DEFAULT 'in_app' NOT NULL, 
	preferred_language VARCHAR(12) DEFAULT 'en' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT parents_pkey PRIMARY KEY (id), 
	CONSTRAINT parents_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT parents_communication_channel_check CHECK (communication_channel IN ('email','sms','whatsapp','push','in_app')), 
	CONSTRAINT parents_user_fkey FOREIGN KEY(tenant_id, user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT parents_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE UNIQUE INDEX IF NOT EXISTS parents_tenant_user_uq ON sms.parents (tenant_id, user_id) WHERE user_id IS NOT NULL;


CREATE TABLE IF NOT EXISTS sms.student_guardians (
	tenant_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	parent_id UUID NOT NULL, 
	relationship VARCHAR(40) NOT NULL, 
	is_primary_contact BOOLEAN DEFAULT false NOT NULL, 
	is_emergency_contact BOOLEAN DEFAULT true NOT NULL, 
	is_fee_payer BOOLEAN DEFAULT false NOT NULL, 
	is_pickup_authorized BOOLEAN DEFAULT true NOT NULL, 
	pickup_notes TEXT, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT student_guardians_pkey PRIMARY KEY (tenant_id, student_id, parent_id), 
	CONSTRAINT student_guardians_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT student_guardians_parent_fkey FOREIGN KEY(tenant_id, parent_id) REFERENCES sms.parents (tenant_id, id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS student_guardians_parent_idx ON sms.student_guardians (tenant_id, parent_id);


CREATE TABLE IF NOT EXISTS sms.admissions (
	branch_id UUID, 
	application_number VARCHAR(50) NOT NULL, 
	academic_year_id UUID NOT NULL, 
	applied_class_id UUID NOT NULL, 
	applicant_first_name VARCHAR(80) NOT NULL, 
	applicant_last_name VARCHAR(80), 
	date_of_birth DATE NOT NULL, 
	gender VARCHAR(20), 
	parent_name VARCHAR(160) NOT NULL, 
	parent_phone VARCHAR(25) NOT NULL, 
	parent_email TEXT, 
	previous_school_name VARCHAR(200), 
	previous_academic_records JSONB DEFAULT '{}'::jsonb NOT NULL, 
	required_documents JSONB DEFAULT '[]'::jsonb NOT NULL, 
	application_status VARCHAR(30) DEFAULT 'submitted' NOT NULL, 
	verification_status VARCHAR(20) DEFAULT 'pending' NOT NULL, 
	admission_fee_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	admission_fee_paid BOOLEAN DEFAULT false NOT NULL, 
	interview_scheduled_at TIMESTAMP WITH TIME ZONE, 
	interview_notes TEXT, 
	approved_by_user_id UUID, 
	approved_at TIMESTAMP WITH TIME ZONE, 
	converted_student_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT admissions_pkey PRIMARY KEY (id), 
	CONSTRAINT admissions_tenant_app_no_key UNIQUE (tenant_id, application_number), 
	CONSTRAINT admissions_application_status_check CHECK (application_status IN ('draft','submitted','under_review','interview_scheduled','waitlisted','approved','rejected','enrolled','withdrawn')), 
	CONSTRAINT admissions_verification_status_check CHECK (verification_status IN ('pending','partial','verified','rejected')), 
	CONSTRAINT admissions_adm_fee_nonneg_check CHECK (admission_fee_amount >= 0), 
	CONSTRAINT admissions_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT admissions_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT admissions_class_fkey FOREIGN KEY(tenant_id, applied_class_id) REFERENCES sms.classes (tenant_id, id), 
	CONSTRAINT admissions_approver_fkey FOREIGN KEY(tenant_id, approved_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT admissions_student_fkey FOREIGN KEY(tenant_id, converted_student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT admissions_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.timetable_slots (
	branch_id UUID, 
	academic_year_id UUID NOT NULL, 
	section_id UUID NOT NULL, 
	subject_id UUID NOT NULL, 
	teacher_id UUID NOT NULL, 
	classroom_id UUID, 
	day_of_week SMALLINT NOT NULL, 
	period_number SMALLINT NOT NULL, 
	start_time TIME WITHOUT TIME ZONE NOT NULL, 
	end_time TIME WITHOUT TIME ZONE NOT NULL, 
	schedule_status VARCHAR(20) DEFAULT 'active' NOT NULL, 
	effective_from DATE, 
	effective_to DATE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT timetable_slots_pkey PRIMARY KEY (id), 
	CONSTRAINT timetable_slots_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT timetable_slots_day_of_week_check CHECK (day_of_week BETWEEN 1 AND 7), 
	CONSTRAINT timetable_slots_period_pos_check CHECK (period_number > 0), 
	CONSTRAINT timetable_slots_time_range_check CHECK (end_time > start_time), 
	CONSTRAINT timetable_slots_schedule_status_check CHECK (schedule_status IN ('active','substituted','cancelled')), 
	CONSTRAINT timetable_slots_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT timetable_slots_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT timetable_slots_section_fkey FOREIGN KEY(tenant_id, section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT timetable_slots_subject_fkey FOREIGN KEY(tenant_id, subject_id) REFERENCES sms.subjects (tenant_id, id), 
	CONSTRAINT timetable_slots_teacher_fkey FOREIGN KEY(tenant_id, teacher_id) REFERENCES sms.teachers (tenant_id, id), 
	CONSTRAINT timetable_slots_classroom_fkey FOREIGN KEY(tenant_id, classroom_id) REFERENCES sms.classrooms (tenant_id, id), 
	CONSTRAINT timetable_slots_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE UNIQUE INDEX IF NOT EXISTS timetable_classroom_conflict_uq ON sms.timetable_slots (tenant_id, academic_year_id, classroom_id, day_of_week, period_number) WHERE schedule_status = 'active' AND classroom_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS timetable_section_conflict_uq ON sms.timetable_slots (tenant_id, academic_year_id, section_id, day_of_week, period_number) WHERE schedule_status = 'active';
CREATE UNIQUE INDEX IF NOT EXISTS timetable_teacher_conflict_uq ON sms.timetable_slots (tenant_id, academic_year_id, teacher_id, day_of_week, period_number) WHERE schedule_status = 'active';


CREATE TABLE IF NOT EXISTS sms.timetable_substitutions (
	timetable_slot_id UUID NOT NULL, 
	substitution_date DATE NOT NULL, 
	original_teacher_id UUID NOT NULL, 
	substitute_teacher_id UUID NOT NULL, 
	reason TEXT, 
	status VARCHAR(20) DEFAULT 'pending' NOT NULL, 
	approved_by_user_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT timetable_substitutions_pkey PRIMARY KEY (id), 
	CONSTRAINT timetable_substitutions_different_teacher_check CHECK (substitute_teacher_id <> original_teacher_id), 
	CONSTRAINT timetable_substitutions_status_check CHECK (status IN ('pending','approved','completed','cancelled')), 
	CONSTRAINT timetable_substitutions_slot_fkey FOREIGN KEY(tenant_id, timetable_slot_id) REFERENCES sms.timetable_slots (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT timetable_substitutions_orig_teacher_fkey FOREIGN KEY(tenant_id, original_teacher_id) REFERENCES sms.teachers (tenant_id, id), 
	CONSTRAINT timetable_substitutions_sub_teacher_fkey FOREIGN KEY(tenant_id, substitute_teacher_id) REFERENCES sms.teachers (tenant_id, id), 
	CONSTRAINT timetable_substitutions_approver_fkey FOREIGN KEY(tenant_id, approved_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT timetable_substitutions_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.student_attendance (
	academic_year_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	section_id UUID NOT NULL, 
	timetable_slot_id UUID, 
	attendance_date DATE NOT NULL, 
	period_number SMALLINT, 
	status VARCHAR(20) NOT NULL, 
	check_in_at TIMESTAMP WITH TIME ZONE, 
	check_out_at TIMESTAMP WITH TIME ZONE, 
	absence_reason TEXT, 
	recorded_by_user_id UUID, 
	source VARCHAR(20) DEFAULT 'manual' NOT NULL, 
	notification_status VARCHAR(20) DEFAULT 'not_required' NOT NULL, 
	correction_reason TEXT, 
	corrected_by_user_id UUID, 
	corrected_at TIMESTAMP WITH TIME ZONE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT student_attendance_pkey PRIMARY KEY (id), 
	CONSTRAINT student_attendance_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT student_attendance_status_check CHECK (status IN ('present','absent','late','half_day','excused')), 
	CONSTRAINT student_attendance_source_check CHECK (source IN ('manual','qr','rfid','biometric')), 
	CONSTRAINT student_attendance_notification_status_check CHECK (notification_status IN ('pending','sent','failed','not_required')), 
	CONSTRAINT student_attendance_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT student_attendance_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT student_attendance_section_fkey FOREIGN KEY(tenant_id, section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT student_attendance_slot_fkey FOREIGN KEY(tenant_id, timetable_slot_id) REFERENCES sms.timetable_slots (tenant_id, id), 
	CONSTRAINT student_attendance_recorder_fkey FOREIGN KEY(tenant_id, recorded_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT student_attendance_corrector_fkey FOREIGN KEY(tenant_id, corrected_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT student_attendance_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE UNIQUE INDEX IF NOT EXISTS student_attendance_daily_uq ON sms.student_attendance (tenant_id, student_id, attendance_date) WHERE period_number IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS student_attendance_period_uq ON sms.student_attendance (tenant_id, student_id, attendance_date, period_number) WHERE period_number IS NOT NULL;
CREATE INDEX IF NOT EXISTS student_attendance_section_date_idx ON sms.student_attendance (tenant_id, section_id, attendance_date);


CREATE TABLE IF NOT EXISTS sms.attendance_corrections (
	subject_type VARCHAR(20) NOT NULL, 
	student_attendance_id UUID, 
	employee_attendance_id UUID, 
	old_status VARCHAR(20) NOT NULL, 
	new_status VARCHAR(20) NOT NULL, 
	reason TEXT NOT NULL, 
	corrected_by_user_id UUID NOT NULL, 
	corrected_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT attendance_corrections_pkey PRIMARY KEY (id), 
	CONSTRAINT attendance_corrections_subject_type_check CHECK (subject_type IN ('student','employee')), 
	CONSTRAINT attendance_corrections_student_att_fkey FOREIGN KEY(tenant_id, student_attendance_id) REFERENCES sms.student_attendance (tenant_id, id), 
	CONSTRAINT attendance_corrections_user_fkey FOREIGN KEY(tenant_id, corrected_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT attendance_corrections_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);

-- Prevent overlapping timetable time windows for teacher, classroom, and section (requires btree_gist).
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'timetable_teacher_no_overlap' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.timetable_slots ADD CONSTRAINT timetable_teacher_no_overlap
            EXCLUDE USING gist (
                tenant_id WITH =,
                academic_year_id WITH =,
                teacher_id WITH =,
                day_of_week WITH =,
                int4range(
                    (EXTRACT(HOUR FROM start_time)::int * 60 + EXTRACT(MINUTE FROM start_time)::int),
                    (EXTRACT(HOUR FROM end_time)::int * 60 + EXTRACT(MINUTE FROM end_time)::int)
                ) WITH &&
            ) WHERE (schedule_status = 'active');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'timetable_classroom_no_overlap' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.timetable_slots ADD CONSTRAINT timetable_classroom_no_overlap
            EXCLUDE USING gist (
                tenant_id WITH =,
                academic_year_id WITH =,
                classroom_id WITH =,
                day_of_week WITH =,
                int4range(
                    (EXTRACT(HOUR FROM start_time)::int * 60 + EXTRACT(MINUTE FROM start_time)::int),
                    (EXTRACT(HOUR FROM end_time)::int * 60 + EXTRACT(MINUTE FROM end_time)::int)
                ) WITH &&
            ) WHERE (schedule_status = 'active' AND classroom_id IS NOT NULL);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'timetable_section_no_overlap' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.timetable_slots ADD CONSTRAINT timetable_section_no_overlap
            EXCLUDE USING gist (
                tenant_id WITH =,
                academic_year_id WITH =,
                section_id WITH =,
                day_of_week WITH =,
                int4range(
                    (EXTRACT(HOUR FROM start_time)::int * 60 + EXTRACT(MINUTE FROM start_time)::int),
                    (EXTRACT(HOUR FROM end_time)::int * 60 + EXTRACT(MINUTE FROM end_time)::int)
                ) WITH &&
            ) WHERE (schedule_status = 'active');
    END IF;
END $$;
