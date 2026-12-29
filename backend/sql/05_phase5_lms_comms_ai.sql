-- 05_phase5_lms_comms_ai.sql
-- Phase 5: LMS, sports & activities, communication/notifications, AI & analytics.


CREATE TABLE IF NOT EXISTS sms.lms_courses (
	academic_year_id UUID NOT NULL, 
	section_id UUID NOT NULL, 
	subject_id UUID NOT NULL, 
	teacher_id UUID NOT NULL, 
	course_code VARCHAR(40) NOT NULL, 
	course_title VARCHAR(200) NOT NULL, 
	description TEXT, 
	status VARCHAR(20) DEFAULT 'draft' NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT lms_courses_pkey PRIMARY KEY (id), 
	CONSTRAINT lms_courses_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT lms_courses_code_key UNIQUE (tenant_id, academic_year_id, course_code), 
	CONSTRAINT lms_courses_status_check CHECK (status IN ('draft','published','archived')), 
	CONSTRAINT lms_courses_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT lms_courses_section_fkey FOREIGN KEY(tenant_id, section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT lms_courses_subject_fkey FOREIGN KEY(tenant_id, subject_id) REFERENCES sms.subjects (tenant_id, id), 
	CONSTRAINT lms_courses_teacher_fkey FOREIGN KEY(tenant_id, teacher_id) REFERENCES sms.teachers (tenant_id, id), 
	CONSTRAINT lms_courses_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.lms_materials (
	course_id UUID NOT NULL, 
	lesson_plan_id UUID, 
	title VARCHAR(200) NOT NULL, 
	material_type VARCHAR(20) NOT NULL, 
	content_url TEXT NOT NULL, 
	description TEXT, 
	scheduled_publish_at TIMESTAMP WITH TIME ZONE, 
	sequence_order INTEGER DEFAULT '1' NOT NULL, 
	is_published BOOLEAN DEFAULT false NOT NULL, 
	created_by_user_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT lms_materials_pkey PRIMARY KEY (id), 
	CONSTRAINT lms_materials_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT lms_materials_material_type_check CHECK (material_type IN ('document','video','link','slide','audio','note')), 
	CONSTRAINT lms_materials_course_fkey FOREIGN KEY(tenant_id, course_id) REFERENCES sms.lms_courses (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT lms_materials_lesson_fkey FOREIGN KEY(tenant_id, lesson_plan_id) REFERENCES sms.lesson_plans (tenant_id, id), 
	CONSTRAINT lms_materials_creator_fkey FOREIGN KEY(tenant_id, created_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT lms_materials_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.lms_assignments (
	course_id UUID NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	assessment_type VARCHAR(20) DEFAULT 'assignment' NOT NULL, 
	instructions TEXT, 
	due_at TIMESTAMP WITH TIME ZONE, 
	max_marks NUMERIC(6, 2) DEFAULT '100' NOT NULL, 
	attachment_url TEXT, 
	status VARCHAR(20) DEFAULT 'draft' NOT NULL, 
	created_by_user_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT lms_assignments_pkey PRIMARY KEY (id), 
	CONSTRAINT lms_assignments_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT lms_assignments_assessment_type_check CHECK (assessment_type IN ('assignment','quiz','project','homework')), 
	CONSTRAINT lms_assignments_status_check CHECK (status IN ('draft','published','closed')), 
	CONSTRAINT lms_assignments_max_marks_nonneg_check CHECK (max_marks >= 0), 
	CONSTRAINT lms_assignments_course_fkey FOREIGN KEY(tenant_id, course_id) REFERENCES sms.lms_courses (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT lms_assignments_creator_fkey FOREIGN KEY(tenant_id, created_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT lms_assignments_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.lms_submissions (
	assignment_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	submitted_at TIMESTAMP WITH TIME ZONE, 
	submission_url TEXT, 
	submission_text TEXT, 
	marks_awarded NUMERIC(6, 2), 
	feedback TEXT, 
	status VARCHAR(25) DEFAULT 'submitted' NOT NULL, 
	graded_by_user_id UUID, 
	graded_at TIMESTAMP WITH TIME ZONE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT lms_submissions_pkey PRIMARY KEY (id), 
	CONSTRAINT lms_submissions_unique_key UNIQUE (tenant_id, assignment_id, student_id), 
	CONSTRAINT lms_submissions_status_check CHECK (status IN ('pending','submitted','late','graded','resubmit_requested')), 
	CONSTRAINT lms_submissions_assign_fkey FOREIGN KEY(tenant_id, assignment_id) REFERENCES sms.lms_assignments (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT lms_submissions_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT lms_submissions_grader_fkey FOREIGN KEY(tenant_id, graded_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT lms_submissions_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.lms_progress (
	course_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	material_id UUID, 
	progress_pct NUMERIC(5, 2) DEFAULT '0' NOT NULL, 
	completed_at TIMESTAMP WITH TIME ZONE, 
	last_accessed_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT lms_progress_pkey PRIMARY KEY (id), 
	CONSTRAINT lms_progress_pct_range_check CHECK (progress_pct BETWEEN 0 AND 100), 
	CONSTRAINT lms_progress_course_fkey FOREIGN KEY(tenant_id, course_id) REFERENCES sms.lms_courses (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT lms_progress_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT lms_progress_material_fkey FOREIGN KEY(tenant_id, material_id) REFERENCES sms.lms_materials (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT lms_progress_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE UNIQUE INDEX IF NOT EXISTS lms_progress_unique_idx ON sms.lms_progress (tenant_id, course_id, student_id, COALESCE(material_id, '00000000-0000-0000-0000-000000000000'::uuid));


CREATE TABLE IF NOT EXISTS sms.sports_activities (
	branch_id UUID, 
	activity_code VARCHAR(30) NOT NULL, 
	activity_name VARCHAR(120) NOT NULL, 
	activity_type VARCHAR(20) DEFAULT 'sport' NOT NULL, 
	coach_employee_id UUID, 
	training_schedule JSONB DEFAULT '{}'::jsonb NOT NULL, 
	venue VARCHAR(120), 
	max_participants INTEGER, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT sports_activities_pkey PRIMARY KEY (id), 
	CONSTRAINT sports_activities_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT sports_activities_code_key UNIQUE (tenant_id, activity_code), 
	CONSTRAINT sports_activities_activity_type_check CHECK (activity_type IN ('sport','club','cultural','coaching','leadership')), 
	CONSTRAINT sports_activities_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT sports_activities_coach_fkey FOREIGN KEY(tenant_id, coach_employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT sports_activities_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.sports_participations (
	activity_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	academic_year_id UUID NOT NULL, 
	role_in_team VARCHAR(60), 
	joined_date DATE DEFAULT CURRENT_DATE NOT NULL, 
	consent_record_id UUID, 
	status VARCHAR(20) DEFAULT 'active' NOT NULL, 
	fitness_notes TEXT, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT sports_participations_pkey PRIMARY KEY (id), 
	CONSTRAINT sports_participations_unique_key UNIQUE (tenant_id, activity_id, student_id, academic_year_id), 
	CONSTRAINT sports_participations_status_check CHECK (status IN ('active','inactive','completed')), 
	CONSTRAINT sports_part_activity_fkey FOREIGN KEY(tenant_id, activity_id) REFERENCES sms.sports_activities (tenant_id, id), 
	CONSTRAINT sports_part_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT sports_part_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT sports_part_consent_fkey FOREIGN KEY(tenant_id, consent_record_id) REFERENCES sms.consent_records (tenant_id, id), 
	CONSTRAINT sports_participations_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.sports_events (
	activity_id UUID, 
	event_name VARCHAR(160) NOT NULL, 
	event_date DATE NOT NULL, 
	location VARCHAR(160), 
	event_type VARCHAR(25) DEFAULT 'match' NOT NULL, 
	description TEXT, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT sports_events_pkey PRIMARY KEY (id), 
	CONSTRAINT sports_events_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT sports_events_event_type_check CHECK (event_type IN ('training','match','tournament','annual_day','coaching_camp')), 
	CONSTRAINT sports_events_activity_fkey FOREIGN KEY(tenant_id, activity_id) REFERENCES sms.sports_activities (tenant_id, id), 
	CONSTRAINT sports_events_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.sports_achievements (
	student_id UUID NOT NULL, 
	activity_id UUID, 
	event_id UUID, 
	achievement_title VARCHAR(200) NOT NULL, 
	position_rank VARCHAR(40), 
	level VARCHAR(25) DEFAULT 'school' NOT NULL, 
	achieved_date DATE NOT NULL, 
	certificate_url TEXT, 
	remarks TEXT, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT sports_achievements_pkey PRIMARY KEY (id), 
	CONSTRAINT sports_achievements_level_check CHECK (level IN ('school','inter_school','district','state','national','international')), 
	CONSTRAINT sports_ach_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT sports_ach_activity_fkey FOREIGN KEY(tenant_id, activity_id) REFERENCES sms.sports_activities (tenant_id, id), 
	CONSTRAINT sports_ach_event_fkey FOREIGN KEY(tenant_id, event_id) REFERENCES sms.sports_events (tenant_id, id), 
	CONSTRAINT sports_achievements_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.notifications (
	sender_user_id UUID, 
	recipient_user_id UUID, 
	target_role_code VARCHAR(40), 
	target_section_id UUID, 
	title VARCHAR(200) NOT NULL, 
	message_body TEXT NOT NULL, 
	notification_type VARCHAR(25) DEFAULT 'info' NOT NULL, 
	delivery_channel VARCHAR(20) DEFAULT 'in_app' NOT NULL, 
	delivery_status VARCHAR(20) DEFAULT 'queued' NOT NULL, 
	scheduled_at TIMESTAMP WITH TIME ZONE, 
	sent_at TIMESTAMP WITH TIME ZONE, 
	delivered_at TIMESTAMP WITH TIME ZONE, 
	read_at TIMESTAMP WITH TIME ZONE, 
	metadata JSONB DEFAULT '{}'::jsonb NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT notifications_pkey PRIMARY KEY (id), 
	CONSTRAINT notifications_notification_type_check CHECK (notification_type IN ('info','announcement','emergency','attendance','fee','exam','leave','transport','system')), 
	CONSTRAINT notifications_delivery_channel_check CHECK (delivery_channel IN ('in_app','email','sms','whatsapp','push')), 
	CONSTRAINT notifications_delivery_status_check CHECK (delivery_status IN ('queued','sent','delivered','read','failed')), 
	CONSTRAINT notifications_sender_fkey FOREIGN KEY(tenant_id, sender_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT notifications_recipient_fkey FOREIGN KEY(tenant_id, recipient_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT notifications_section_fkey FOREIGN KEY(tenant_id, target_section_id) REFERENCES sms.sections (tenant_id, id), 
	CONSTRAINT notifications_target_role_code_fkey FOREIGN KEY(target_role_code) REFERENCES sms.roles (role_code), 
	CONSTRAINT notifications_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS notifications_recipient_idx ON sms.notifications (tenant_id, recipient_user_id, created_at DESC);


CREATE TABLE IF NOT EXISTS sms.conversation_threads (
	subject VARCHAR(200) NOT NULL, 
	thread_type VARCHAR(25) DEFAULT 'parent_teacher' NOT NULL, 
	student_id UUID, 
	created_by_user_id UUID NOT NULL, 
	is_closed BOOLEAN DEFAULT false NOT NULL, 
	last_message_at TIMESTAMP WITH TIME ZONE, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT conversation_threads_pkey PRIMARY KEY (id), 
	CONSTRAINT conv_threads_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT conversation_threads_thread_type_check CHECK (thread_type IN ('parent_teacher','support','announcement_reply','general')), 
	CONSTRAINT conv_threads_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT conv_threads_creator_fkey FOREIGN KEY(tenant_id, created_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT conversation_threads_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.conversation_participants (
	tenant_id UUID NOT NULL, 
	thread_id UUID NOT NULL, 
	user_id UUID NOT NULL, 
	joined_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	last_read_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT conversation_participants_pkey PRIMARY KEY (tenant_id, thread_id, user_id), 
	CONSTRAINT conv_part_thread_fkey FOREIGN KEY(tenant_id, thread_id) REFERENCES sms.conversation_threads (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT conv_part_user_fkey FOREIGN KEY(tenant_id, user_id) REFERENCES sms.users (tenant_id, id) ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS sms.conversation_messages (
	thread_id UUID NOT NULL, 
	sender_user_id UUID NOT NULL, 
	message_text TEXT, 
	voice_note_ref TEXT, 
	voice_duration_sec INTEGER, 
	language_code VARCHAR(12) DEFAULT 'en' NOT NULL, 
	translated_metadata JSONB DEFAULT '{}'::jsonb NOT NULL, 
	is_deleted BOOLEAN DEFAULT false NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT conversation_messages_pkey PRIMARY KEY (id), 
	CONSTRAINT conv_msg_thread_fkey FOREIGN KEY(tenant_id, thread_id) REFERENCES sms.conversation_threads (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT conv_msg_sender_fkey FOREIGN KEY(tenant_id, sender_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT conversation_messages_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS conv_msg_thread_time_idx ON sms.conversation_messages (tenant_id, thread_id, created_at);


CREATE TABLE IF NOT EXISTS sms.ai_requests (
	requested_by_user_id UUID NOT NULL, 
	module_code VARCHAR(40) NOT NULL, 
	provider VARCHAR(40) NOT NULL, 
	model_name VARCHAR(80) NOT NULL, 
	execution_status VARCHAR(20) DEFAULT 'queued' NOT NULL, 
	prompt_tokens INTEGER DEFAULT '0' NOT NULL, 
	completion_tokens INTEGER DEFAULT '0' NOT NULL, 
	latency_ms INTEGER, 
	human_review_status VARCHAR(20) DEFAULT 'not_required' NOT NULL, 
	reviewed_by_user_id UUID, 
	reviewed_at TIMESTAMP WITH TIME ZONE, 
	sanitized_metadata JSONB DEFAULT '{}'::jsonb NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT ai_requests_pkey PRIMARY KEY (id), 
	CONSTRAINT ai_requests_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT ai_requests_execution_status_check CHECK (execution_status IN ('queued','running','succeeded','failed','blocked')), 
	CONSTRAINT ai_requests_human_review_status_check CHECK (human_review_status IN ('not_required','pending_review','approved','rejected')), 
	CONSTRAINT ai_requests_user_fkey FOREIGN KEY(tenant_id, requested_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT ai_requests_reviewer_fkey FOREIGN KEY(tenant_id, reviewed_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT ai_requests_module_code_fkey FOREIGN KEY(module_code) REFERENCES sms.modules (module_code), 
	CONSTRAINT ai_requests_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS ai_requests_tenant_time_idx ON sms.ai_requests (tenant_id, created_at DESC);


CREATE TABLE IF NOT EXISTS sms.ai_question_papers (
	ai_request_id UUID, 
	subject_id UUID NOT NULL, 
	class_id UUID NOT NULL, 
	exam_id UUID, 
	title VARCHAR(200) NOT NULL, 
	education_board VARCHAR(30) DEFAULT 'OTHER' NOT NULL, 
	difficulty_profile JSONB DEFAULT '{}'::jsonb NOT NULL, 
	document_url TEXT, 
	review_status VARCHAR(20) DEFAULT 'pending_review' NOT NULL, 
	reviewed_by_user_id UUID, 
	reviewed_at TIMESTAMP WITH TIME ZONE, 
	created_by_user_id UUID NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT ai_question_papers_pkey PRIMARY KEY (id), 
	CONSTRAINT ai_question_papers_review_status_check CHECK (review_status IN ('draft','pending_review','approved','rejected','published')), 
	CONSTRAINT ai_question_papers_education_board_check CHECK (education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')), 
	CONSTRAINT ai_qp_request_fkey FOREIGN KEY(tenant_id, ai_request_id) REFERENCES sms.ai_requests (tenant_id, id), 
	CONSTRAINT ai_qp_subject_fkey FOREIGN KEY(tenant_id, subject_id) REFERENCES sms.subjects (tenant_id, id), 
	CONSTRAINT ai_qp_class_fkey FOREIGN KEY(tenant_id, class_id) REFERENCES sms.classes (tenant_id, id), 
	CONSTRAINT ai_qp_exam_fkey FOREIGN KEY(tenant_id, exam_id) REFERENCES sms.exams (tenant_id, id), 
	CONSTRAINT ai_qp_reviewer_fkey FOREIGN KEY(tenant_id, reviewed_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT ai_qp_creator_fkey FOREIGN KEY(tenant_id, created_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT ai_question_papers_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.student_early_warnings (
	student_id UUID NOT NULL, 
	academic_year_id UUID NOT NULL, 
	ai_request_id UUID, 
	risk_category VARCHAR(25) NOT NULL, 
	risk_score NUMERIC(5, 2) NOT NULL, 
	risk_level VARCHAR(15) NOT NULL, 
	indicator_summary JSONB DEFAULT '{}'::jsonb NOT NULL, 
	human_review_status VARCHAR(20) DEFAULT 'pending_review' NOT NULL, 
	reviewed_by_user_id UUID, 
	reviewed_at TIMESTAMP WITH TIME ZONE, 
	action_taken TEXT, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT student_early_warnings_pkey PRIMARY KEY (id), 
	CONSTRAINT student_early_warnings_risk_category_check CHECK (risk_category IN ('attendance','academic','behavioral','fee_stress','combined')), 
	CONSTRAINT student_early_warnings_risk_score_range_check CHECK (risk_score BETWEEN 0 AND 100), 
	CONSTRAINT student_early_warnings_risk_level_check CHECK (risk_level IN ('low','moderate','high','critical')), 
	CONSTRAINT student_early_warnings_human_review_status_check CHECK (human_review_status IN ('pending_review','acknowledged','intervened','dismissed')), 
	CONSTRAINT early_warn_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT early_warn_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT early_warn_ai_req_fkey FOREIGN KEY(tenant_id, ai_request_id) REFERENCES sms.ai_requests (tenant_id, id), 
	CONSTRAINT early_warn_reviewer_fkey FOREIGN KEY(tenant_id, reviewed_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT student_early_warnings_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS early_warn_student_level_idx ON sms.student_early_warnings (tenant_id, student_id, risk_level);
