-- 03_phase3_exams_fees_hr.sql
-- Phase 3: HR, shifts, leave, payroll, exams, results, fees, and immutable financial ledger.


CREATE TABLE IF NOT EXISTS sms.work_shifts (
	branch_id UUID, 
	shift_code VARCHAR(30) NOT NULL, 
	shift_name VARCHAR(100) NOT NULL, 
	start_time TIME WITHOUT TIME ZONE NOT NULL, 
	end_time TIME WITHOUT TIME ZONE NOT NULL, 
	grace_minutes SMALLINT DEFAULT '15' NOT NULL, 
	working_days SMALLINT[] DEFAULT ARRAY[1,2,3,4,5,6]::smallint[] NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT work_shifts_pkey PRIMARY KEY (id), 
	CONSTRAINT work_shifts_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT work_shifts_tenant_code_key UNIQUE (tenant_id, shift_code), 
	CONSTRAINT work_shifts_grace_nonneg_check CHECK (grace_minutes >= 0), 
	CONSTRAINT work_shifts_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT work_shifts_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.employee_shift_assignments (
	employee_id UUID NOT NULL, 
	shift_id UUID NOT NULL, 
	effective_from DATE NOT NULL, 
	effective_to DATE, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT employee_shift_assignments_pkey PRIMARY KEY (id), 
	CONSTRAINT emp_shift_employee_fkey FOREIGN KEY(tenant_id, employee_id) REFERENCES sms.employees (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT emp_shift_shift_fkey FOREIGN KEY(tenant_id, shift_id) REFERENCES sms.work_shifts (tenant_id, id), 
	CONSTRAINT employee_shift_assignments_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.employee_attendance (
	employee_id UUID NOT NULL, 
	attendance_date DATE NOT NULL, 
	shift_id UUID, 
	status VARCHAR(20) NOT NULL, 
	check_in_at TIMESTAMP WITH TIME ZONE, 
	check_out_at TIMESTAMP WITH TIME ZONE, 
	source VARCHAR(20) DEFAULT 'manual' NOT NULL, 
	absence_reason TEXT, 
	recorded_by_user_id UUID, 
	correction_reason TEXT, 
	corrected_by_user_id UUID, 
	corrected_at TIMESTAMP WITH TIME ZONE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT employee_attendance_pkey PRIMARY KEY (id), 
	CONSTRAINT employee_attendance_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT emp_att_unique_day_key UNIQUE (tenant_id, employee_id, attendance_date), 
	CONSTRAINT employee_attendance_status_check CHECK (status IN ('present','absent','late','half_day','on_leave','holiday','weekend')), 
	CONSTRAINT employee_attendance_source_check CHECK (source IN ('manual','qr','rfid','biometric')), 
	CONSTRAINT emp_att_employee_fkey FOREIGN KEY(tenant_id, employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT emp_att_shift_fkey FOREIGN KEY(tenant_id, shift_id) REFERENCES sms.work_shifts (tenant_id, id), 
	CONSTRAINT emp_att_recorder_fkey FOREIGN KEY(tenant_id, recorded_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT emp_att_corrector_fkey FOREIGN KEY(tenant_id, corrected_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT employee_attendance_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.leave_types (
	leave_code VARCHAR(30) NOT NULL, 
	leave_name VARCHAR(100) NOT NULL, 
	annual_quota NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	is_paid BOOLEAN DEFAULT true NOT NULL, 
	carry_forward_allowed BOOLEAN DEFAULT false NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT leave_types_pkey PRIMARY KEY (id), 
	CONSTRAINT leave_types_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT leave_types_tenant_code_key UNIQUE (tenant_id, leave_code), 
	CONSTRAINT leave_types_quota_nonneg_check CHECK (annual_quota >= 0), 
	CONSTRAINT leave_types_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.leave_balances (
	employee_id UUID NOT NULL, 
	academic_year_id UUID NOT NULL, 
	leave_type_id UUID NOT NULL, 
	allocated_days NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	used_days NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	pending_days NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT leave_balances_pkey PRIMARY KEY (id), 
	CONSTRAINT leave_balances_unique_key UNIQUE (tenant_id, employee_id, academic_year_id, leave_type_id), 
	CONSTRAINT leave_balances_days_nonneg_check CHECK (allocated_days >= 0 AND used_days >= 0 AND pending_days >= 0), 
	CONSTRAINT leave_balances_employee_fkey FOREIGN KEY(tenant_id, employee_id) REFERENCES sms.employees (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT leave_balances_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT leave_balances_type_fkey FOREIGN KEY(tenant_id, leave_type_id) REFERENCES sms.leave_types (tenant_id, id), 
	CONSTRAINT leave_balances_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.leave_requests (
	employee_id UUID NOT NULL, 
	leave_type_id UUID NOT NULL, 
	start_date DATE NOT NULL, 
	end_date DATE NOT NULL, 
	total_days NUMERIC(5, 2) NOT NULL, 
	reason TEXT, 
	status VARCHAR(20) DEFAULT 'pending' NOT NULL, 
	reviewed_by_user_id UUID, 
	reviewed_at TIMESTAMP WITH TIME ZONE, 
	review_notes TEXT, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT leave_requests_pkey PRIMARY KEY (id), 
	CONSTRAINT leave_requests_date_range_check CHECK (end_date >= start_date), 
	CONSTRAINT leave_requests_days_pos_check CHECK (total_days > 0), 
	CONSTRAINT leave_requests_status_check CHECK (status IN ('pending','approved','rejected','cancelled')), 
	CONSTRAINT leave_requests_employee_fkey FOREIGN KEY(tenant_id, employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT leave_requests_type_fkey FOREIGN KEY(tenant_id, leave_type_id) REFERENCES sms.leave_types (tenant_id, id), 
	CONSTRAINT leave_requests_reviewer_fkey FOREIGN KEY(tenant_id, reviewed_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT leave_requests_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.salary_components (
	component_code VARCHAR(30) NOT NULL, 
	component_name VARCHAR(120) NOT NULL, 
	component_type VARCHAR(20) NOT NULL, 
	calculation_type VARCHAR(25) DEFAULT 'fixed' NOT NULL, 
	is_taxable BOOLEAN DEFAULT true NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT salary_components_pkey PRIMARY KEY (id), 
	CONSTRAINT salary_components_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT salary_components_code_key UNIQUE (tenant_id, component_code), 
	CONSTRAINT salary_components_component_type_check CHECK (component_type IN ('earning','deduction')), 
	CONSTRAINT salary_components_calculation_type_check CHECK (calculation_type IN ('fixed','percent_of_basic')), 
	CONSTRAINT salary_components_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.employee_salary_structures (
	employee_id UUID NOT NULL, 
	effective_from DATE NOT NULL, 
	effective_to DATE, 
	basic_salary NUMERIC(12, 2) NOT NULL, 
	currency_code CHAR(3) DEFAULT 'INR' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT employee_salary_structures_pkey PRIMARY KEY (id), 
	CONSTRAINT emp_salary_struct_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT employee_salary_structures_basic_nonneg_check CHECK (basic_salary >= 0), 
	CONSTRAINT emp_salary_struct_employee_fkey FOREIGN KEY(tenant_id, employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT employee_salary_structures_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.employee_salary_items (
	salary_structure_id UUID NOT NULL, 
	salary_component_id UUID NOT NULL, 
	amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	percentage NUMERIC(6, 2), 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT employee_salary_items_pkey PRIMARY KEY (id), 
	CONSTRAINT emp_salary_items_unique_key UNIQUE (tenant_id, salary_structure_id, salary_component_id), 
	CONSTRAINT employee_salary_items_amount_nonneg_check CHECK (amount >= 0), 
	CONSTRAINT emp_salary_items_struct_fkey FOREIGN KEY(tenant_id, salary_structure_id) REFERENCES sms.employee_salary_structures (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT emp_salary_items_comp_fkey FOREIGN KEY(tenant_id, salary_component_id) REFERENCES sms.salary_components (tenant_id, id), 
	CONSTRAINT employee_salary_items_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.payroll_runs (
	branch_id UUID, 
	payroll_month DATE NOT NULL, 
	status VARCHAR(20) DEFAULT 'draft' NOT NULL, 
	total_gross NUMERIC(14, 2) DEFAULT '0' NOT NULL, 
	total_deductions NUMERIC(14, 2) DEFAULT '0' NOT NULL, 
	total_net NUMERIC(14, 2) DEFAULT '0' NOT NULL, 
	processed_by_user_id UUID, 
	approved_by_user_id UUID, 
	approved_at TIMESTAMP WITH TIME ZONE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT payroll_runs_pkey PRIMARY KEY (id), 
	CONSTRAINT payroll_runs_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT payroll_runs_month_key UNIQUE (tenant_id, branch_id, payroll_month), 
	CONSTRAINT payroll_runs_status_check CHECK (status IN ('draft','processing','approved','paid','cancelled')), 
	CONSTRAINT payroll_runs_totals_nonneg_check CHECK (total_gross >= 0 AND total_deductions >= 0 AND total_net >= 0), 
	CONSTRAINT payroll_runs_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT payroll_runs_processor_fkey FOREIGN KEY(tenant_id, processed_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT payroll_runs_approver_fkey FOREIGN KEY(tenant_id, approved_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT payroll_runs_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.payslips (
	payroll_run_id UUID NOT NULL, 
	employee_id UUID NOT NULL, 
	payslip_number VARCHAR(60) NOT NULL, 
	working_days NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	paid_days NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	gross_earnings NUMERIC(12, 2) NOT NULL, 
	total_deductions NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	net_salary NUMERIC(12, 2) NOT NULL, 
	breakdown JSONB DEFAULT '{}'::jsonb NOT NULL, 
	payment_status VARCHAR(20) DEFAULT 'pending' NOT NULL, 
	paid_at TIMESTAMP WITH TIME ZONE, 
	payment_reference VARCHAR(120), 
	document_url TEXT, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT payslips_pkey PRIMARY KEY (id), 
	CONSTRAINT payslips_number_key UNIQUE (tenant_id, payslip_number), 
	CONSTRAINT payslips_run_emp_key UNIQUE (tenant_id, payroll_run_id, employee_id), 
	CONSTRAINT payslips_payment_status_check CHECK (payment_status IN ('pending','paid','hold')), 
	CONSTRAINT payslips_amounts_nonneg_check CHECK (gross_earnings >= 0 AND total_deductions >= 0 AND net_salary >= 0), 
	CONSTRAINT payslips_run_fkey FOREIGN KEY(tenant_id, payroll_run_id) REFERENCES sms.payroll_runs (tenant_id, id), 
	CONSTRAINT payslips_employee_fkey FOREIGN KEY(tenant_id, employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT payslips_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.grading_scales (
	education_board VARCHAR(30) DEFAULT 'OTHER' NOT NULL, 
	scale_name VARCHAR(80) NOT NULL, 
	min_pct NUMERIC(5, 2) NOT NULL, 
	max_pct NUMERIC(5, 2) NOT NULL, 
	grade_label VARCHAR(16) NOT NULL, 
	grade_point NUMERIC(4, 2), 
	is_pass BOOLEAN DEFAULT true NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT grading_scales_pkey PRIMARY KEY (id), 
	CONSTRAINT grading_scales_pct_range_check CHECK (max_pct >= min_pct AND min_pct >= 0 AND max_pct <= 100), 
	CONSTRAINT grading_scales_education_board_check CHECK (education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')), 
	CONSTRAINT grading_scales_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.exams (
	branch_id UUID, 
	academic_year_id UUID NOT NULL, 
	term_id UUID, 
	exam_code VARCHAR(40) NOT NULL, 
	exam_name VARCHAR(120) NOT NULL, 
	exam_type VARCHAR(30) NOT NULL, 
	start_date DATE, 
	end_date DATE, 
	status VARCHAR(20) DEFAULT 'draft' NOT NULL, 
	approved_by_user_id UUID, 
	approved_at TIMESTAMP WITH TIME ZONE, 
	published_at TIMESTAMP WITH TIME ZONE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT exams_pkey PRIMARY KEY (id), 
	CONSTRAINT exams_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT exams_year_code_key UNIQUE (tenant_id, academic_year_id, exam_code), 
	CONSTRAINT exams_exam_type_check CHECK (exam_type IN ('unit_test','midterm','final','practical','internal','board_mock','ib_assessment','cambridge_checkpoint')), 
	CONSTRAINT exams_status_check CHECK (status IN ('draft','scheduled','ongoing','evaluation','approved','published')), 
	CONSTRAINT exams_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT exams_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT exams_term_fkey FOREIGN KEY(tenant_id, term_id) REFERENCES sms.academic_terms (tenant_id, id), 
	CONSTRAINT exams_approver_fkey FOREIGN KEY(tenant_id, approved_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT exams_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.exam_schedules (
	exam_id UUID NOT NULL, 
	class_id UUID NOT NULL, 
	section_id UUID, 
	subject_id UUID NOT NULL, 
	classroom_id UUID, 
	exam_date DATE NOT NULL, 
	start_time TIME WITHOUT TIME ZONE, 
	end_time TIME WITHOUT TIME ZONE, 
	max_marks NUMERIC(6, 2) NOT NULL, 
	pass_marks NUMERIC(6, 2) NOT NULL, 
	weightage_pct NUMERIC(5, 2), 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT exam_schedules_pkey PRIMARY KEY (id), 
	CONSTRAINT exam_schedules_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT exam_schedules_marks_valid_check CHECK (max_marks > 0 AND pass_marks >= 0 AND pass_marks <= max_marks), 
	CONSTRAINT exam_schedules_exam_fkey FOREIGN KEY(tenant_id, exam_id) REFERENCES sms.exams (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT exam_schedules_class_fkey FOREIGN KEY(tenant_id, class_id) REFERENCES sms.classes (tenant_id, id), 
	CONSTRAINT exam_schedules_section_fkey FOREIGN KEY(tenant_id, section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT exam_schedules_subject_fkey FOREIGN KEY(tenant_id, subject_id) REFERENCES sms.subjects (tenant_id, id), 
	CONSTRAINT exam_schedules_classroom_fkey FOREIGN KEY(tenant_id, classroom_id) REFERENCES sms.classrooms (tenant_id, id), 
	CONSTRAINT exam_schedules_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.exam_results (
	exam_schedule_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	marks_obtained NUMERIC(6, 2), 
	is_absent BOOLEAN DEFAULT false NOT NULL, 
	grade_label VARCHAR(16), 
	grade_point NUMERIC(4, 2), 
	result_status VARCHAR(20) DEFAULT 'pending' NOT NULL, 
	teacher_remarks TEXT, 
	approval_status VARCHAR(20) DEFAULT 'draft' NOT NULL, 
	entered_by_user_id UUID, 
	approved_by_user_id UUID, 
	approved_at TIMESTAMP WITH TIME ZONE, 
	revision_number INTEGER DEFAULT '1' NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT exam_results_pkey PRIMARY KEY (id), 
	CONSTRAINT exam_results_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT exam_results_unique_key UNIQUE (tenant_id, exam_schedule_id, student_id), 
	CONSTRAINT exam_results_marks_nonneg_check CHECK (marks_obtained IS NULL OR marks_obtained >= 0), 
	CONSTRAINT exam_results_result_status_check CHECK (result_status IN ('pass','fail','absent','withheld','pending')), 
	CONSTRAINT exam_results_approval_status_check CHECK (approval_status IN ('draft','submitted','approved','published')), 
	CONSTRAINT exam_results_schedule_fkey FOREIGN KEY(tenant_id, exam_schedule_id) REFERENCES sms.exam_schedules (tenant_id, id), 
	CONSTRAINT exam_results_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT exam_results_entered_by_fkey FOREIGN KEY(tenant_id, entered_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT exam_results_approved_by_fkey FOREIGN KEY(tenant_id, approved_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT exam_results_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.exam_result_revisions (
	exam_result_id UUID NOT NULL, 
	revision_number INTEGER NOT NULL, 
	old_marks NUMERIC(6, 2), 
	new_marks NUMERIC(6, 2), 
	old_grade VARCHAR(16), 
	new_grade VARCHAR(16), 
	reason TEXT NOT NULL, 
	revised_by_user_id UUID NOT NULL, 
	revised_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT exam_result_revisions_pkey PRIMARY KEY (id), 
	CONSTRAINT exam_result_rev_result_fkey FOREIGN KEY(tenant_id, exam_result_id) REFERENCES sms.exam_results (tenant_id, id), 
	CONSTRAINT exam_result_rev_user_fkey FOREIGN KEY(tenant_id, revised_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT exam_result_revisions_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.report_cards (
	exam_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	section_id UUID NOT NULL, 
	total_marks NUMERIC(8, 2) DEFAULT '0' NOT NULL, 
	max_total_marks NUMERIC(8, 2) DEFAULT '0' NOT NULL, 
	percentage NUMERIC(5, 2), 
	overall_grade VARCHAR(16), 
	rank_in_section INTEGER, 
	status VARCHAR(20) DEFAULT 'draft' NOT NULL, 
	published_at TIMESTAMP WITH TIME ZONE, 
	published_by_user_id UUID, 
	document_url TEXT, 
	revision_number INTEGER DEFAULT '1' NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT report_cards_pkey PRIMARY KEY (id), 
	CONSTRAINT report_cards_exam_student_rev_key UNIQUE (tenant_id, exam_id, student_id, revision_number), 
	CONSTRAINT report_cards_status_check CHECK (status IN ('draft','approved','published','superseded')), 
	CONSTRAINT report_cards_exam_fkey FOREIGN KEY(tenant_id, exam_id) REFERENCES sms.exams (tenant_id, id), 
	CONSTRAINT report_cards_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT report_cards_section_fkey FOREIGN KEY(tenant_id, section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT report_cards_publisher_fkey FOREIGN KEY(tenant_id, published_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT report_cards_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.fee_categories (
	category_code VARCHAR(30) NOT NULL, 
	category_name VARCHAR(120) NOT NULL, 
	description TEXT, 
	is_taxable BOOLEAN DEFAULT false NOT NULL, 
	tax_rate_pct NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT fee_categories_pkey PRIMARY KEY (id), 
	CONSTRAINT fee_categories_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT fee_categories_code_key UNIQUE (tenant_id, category_code), 
	CONSTRAINT fee_categories_tax_rate_range_check CHECK (tax_rate_pct BETWEEN 0 AND 100), 
	CONSTRAINT fee_categories_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.fee_structures (
	branch_id UUID, 
	academic_year_id UUID NOT NULL, 
	class_id UUID, 
	fee_category_id UUID NOT NULL, 
	structure_name VARCHAR(140) NOT NULL, 
	amount NUMERIC(12, 2) NOT NULL, 
	frequency VARCHAR(20) DEFAULT 'term' NOT NULL, 
	due_day SMALLINT, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT fee_structures_pkey PRIMARY KEY (id), 
	CONSTRAINT fee_structures_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT fee_structures_amount_nonneg_check CHECK (amount >= 0), 
	CONSTRAINT fee_structures_frequency_check CHECK (frequency IN ('one_time','monthly','quarterly','term','annual')), 
	CONSTRAINT fee_structures_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT fee_structures_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT fee_structures_class_fkey FOREIGN KEY(tenant_id, class_id) REFERENCES sms.classes (tenant_id, id), 
	CONSTRAINT fee_structures_cat_fkey FOREIGN KEY(tenant_id, fee_category_id) REFERENCES sms.fee_categories (tenant_id, id), 
	CONSTRAINT fee_structures_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.student_fee_assignments (
	student_id UUID NOT NULL, 
	academic_year_id UUID NOT NULL, 
	fee_structure_id UUID NOT NULL, 
	base_amount NUMERIC(12, 2) NOT NULL, 
	discount_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	concession_reason TEXT, 
	net_amount NUMERIC(12, 2) NOT NULL, 
	status VARCHAR(20) DEFAULT 'active' NOT NULL, 
	assigned_by_user_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT student_fee_assignments_pkey PRIMARY KEY (id), 
	CONSTRAINT student_fee_assign_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT student_fee_assignments_amounts_nonneg_check CHECK (base_amount >= 0 AND discount_amount >= 0 AND net_amount >= 0), 
	CONSTRAINT student_fee_assignments_status_check CHECK (status IN ('active','waived','cancelled')), 
	CONSTRAINT student_fee_assign_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT student_fee_assign_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT student_fee_assign_struct_fkey FOREIGN KEY(tenant_id, fee_structure_id) REFERENCES sms.fee_structures (tenant_id, id), 
	CONSTRAINT student_fee_assign_user_fkey FOREIGN KEY(tenant_id, assigned_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT student_fee_assignments_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.fee_invoices (
	branch_id UUID, 
	student_id UUID NOT NULL, 
	academic_year_id UUID NOT NULL, 
	invoice_number VARCHAR(60) NOT NULL, 
	issue_date DATE DEFAULT CURRENT_DATE NOT NULL, 
	due_date DATE NOT NULL, 
	subtotal_amount NUMERIC(12, 2) NOT NULL, 
	discount_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	fine_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	tax_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	total_amount NUMERIC(12, 2) NOT NULL, 
	paid_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	balance_amount NUMERIC(12, 2) NOT NULL, 
	status VARCHAR(20) DEFAULT 'issued' NOT NULL, 
	notes TEXT, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT fee_invoices_pkey PRIMARY KEY (id), 
	CONSTRAINT fee_invoices_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT fee_invoices_number_key UNIQUE (tenant_id, invoice_number), 
	CONSTRAINT fee_invoices_amounts_nonneg_check CHECK (subtotal_amount >= 0 AND discount_amount >= 0 AND fine_amount >= 0 AND tax_amount >= 0 AND total_amount >= 0 AND paid_amount >= 0 AND balance_amount >= 0), 
	CONSTRAINT fee_invoices_status_check CHECK (status IN ('draft','issued','partially_paid','paid','overdue','void')), 
	CONSTRAINT fee_invoices_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT fee_invoices_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT fee_invoices_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT fee_invoices_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS fee_invoices_student_status_idx ON sms.fee_invoices (tenant_id, student_id, status);


CREATE TABLE IF NOT EXISTS sms.fee_invoice_items (
	invoice_id UUID NOT NULL, 
	fee_category_id UUID NOT NULL, 
	student_fee_assignment_id UUID, 
	description VARCHAR(200) NOT NULL, 
	amount NUMERIC(12, 2) NOT NULL, 
	discount_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	tax_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	fine_amount NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	line_total NUMERIC(12, 2) NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT fee_invoice_items_pkey PRIMARY KEY (id), 
	CONSTRAINT fee_invoice_items_amounts_nonneg_check CHECK (amount >= 0 AND line_total >= 0), 
	CONSTRAINT fee_invoice_items_invoice_fkey FOREIGN KEY(tenant_id, invoice_id) REFERENCES sms.fee_invoices (tenant_id, id), 
	CONSTRAINT fee_invoice_items_cat_fkey FOREIGN KEY(tenant_id, fee_category_id) REFERENCES sms.fee_categories (tenant_id, id), 
	CONSTRAINT fee_invoice_items_assign_fkey FOREIGN KEY(tenant_id, student_fee_assignment_id) REFERENCES sms.student_fee_assignments (tenant_id, id), 
	CONSTRAINT fee_invoice_items_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.fee_payments (
	branch_id UUID, 
	student_id UUID NOT NULL, 
	invoice_id UUID NOT NULL, 
	payment_date TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	amount NUMERIC(12, 2) NOT NULL, 
	payment_method VARCHAR(25) NOT NULL, 
	transaction_reference VARCHAR(120), 
	receipt_number VARCHAR(60) NOT NULL, 
	payment_status VARCHAR(20) DEFAULT 'completed' NOT NULL, 
	collected_by_user_id UUID, 
	reconciled_at TIMESTAMP WITH TIME ZONE, 
	reconciliation_ref VARCHAR(120), 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT fee_payments_pkey PRIMARY KEY (id), 
	CONSTRAINT fee_payments_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT fee_payments_receipt_key UNIQUE (tenant_id, receipt_number), 
	CONSTRAINT fee_payments_amount_pos_check CHECK (amount > 0), 
	CONSTRAINT fee_payments_payment_method_check CHECK (payment_method IN ('cash','card','upi','bank_transfer','cheque','online_gateway')), 
	CONSTRAINT fee_payments_payment_status_check CHECK (payment_status IN ('pending','completed','failed','reversed')), 
	CONSTRAINT fee_payments_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT fee_payments_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT fee_payments_invoice_fkey FOREIGN KEY(tenant_id, invoice_id) REFERENCES sms.fee_invoices (tenant_id, id), 
	CONSTRAINT fee_payments_collector_fkey FOREIGN KEY(tenant_id, collected_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT fee_payments_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS fee_payments_invoice_idx ON sms.fee_payments (tenant_id, invoice_id);


CREATE TABLE IF NOT EXISTS sms.fee_refunds (
	payment_id UUID NOT NULL, 
	invoice_id UUID NOT NULL, 
	refund_number VARCHAR(60) NOT NULL, 
	refund_amount NUMERIC(12, 2) NOT NULL, 
	reason TEXT NOT NULL, 
	refund_status VARCHAR(20) DEFAULT 'requested' NOT NULL, 
	approved_by_user_id UUID, 
	processed_at TIMESTAMP WITH TIME ZONE, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT fee_refunds_pkey PRIMARY KEY (id), 
	CONSTRAINT fee_refunds_number_key UNIQUE (tenant_id, refund_number), 
	CONSTRAINT fee_refunds_amount_pos_check CHECK (refund_amount > 0), 
	CONSTRAINT fee_refunds_refund_status_check CHECK (refund_status IN ('requested','approved','processed','rejected')), 
	CONSTRAINT fee_refunds_payment_fkey FOREIGN KEY(tenant_id, payment_id) REFERENCES sms.fee_payments (tenant_id, id), 
	CONSTRAINT fee_refunds_invoice_fkey FOREIGN KEY(tenant_id, invoice_id) REFERENCES sms.fee_invoices (tenant_id, id), 
	CONSTRAINT fee_refunds_approver_fkey FOREIGN KEY(tenant_id, approved_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT fee_refunds_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.financial_ledger_entries (
	branch_id UUID, 
	entry_date TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	entry_number VARCHAR(60) NOT NULL, 
	account_code VARCHAR(30) NOT NULL, 
	account_name VARCHAR(120) NOT NULL, 
	entry_type VARCHAR(10) NOT NULL, 
	amount NUMERIC(14, 2) NOT NULL, 
	currency_code CHAR(3) DEFAULT 'INR' NOT NULL, 
	reference_type VARCHAR(20) NOT NULL, 
	reference_id UUID NOT NULL, 
	narration TEXT, 
	posted_by_user_id UUID, 
	reconciled BOOLEAN DEFAULT false NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT financial_ledger_entries_pkey PRIMARY KEY (id), 
	CONSTRAINT ledger_entry_type_key UNIQUE (tenant_id, entry_number, entry_type), 
	CONSTRAINT financial_ledger_entries_entry_type_check CHECK (entry_type IN ('debit','credit')), 
	CONSTRAINT financial_ledger_entries_amount_pos_check CHECK (amount > 0), 
	CONSTRAINT financial_ledger_entries_reference_type_check CHECK (reference_type IN ('invoice','payment','refund','payroll','fine','adjustment')), 
	CONSTRAINT ledger_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT ledger_poster_fkey FOREIGN KEY(tenant_id, posted_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT financial_ledger_entries_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS ledger_tenant_date_idx ON sms.financial_ledger_entries (tenant_id, entry_date DESC);

-- Cross-phase composite FK linking attendance_corrections.employee_attendance_id -> employee_attendance.
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'attendance_corrections_emp_att_fkey' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.attendance_corrections ADD CONSTRAINT attendance_corrections_emp_att_fkey
            FOREIGN KEY (tenant_id, employee_attendance_id)
            REFERENCES sms.employee_attendance(tenant_id, id);
    END IF;
END $$;
