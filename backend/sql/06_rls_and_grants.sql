-- 06_rls_and_grants.sql
-- Applies Row-Level Security (ENABLE + FORCE), tenant_isolation policy, updated_at triggers,
-- and least-privilege grants to the restricted `sms_backend_runtime` role.

ALTER TABLE sms.academic_terms ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.academic_terms FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.academic_terms;
CREATE POLICY tenant_isolation ON sms.academic_terms FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_academic_terms_updated_at ON sms.academic_terms;
CREATE TRIGGER trg_academic_terms_updated_at BEFORE UPDATE ON sms.academic_terms FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.academic_terms TO sms_backend_runtime;

ALTER TABLE sms.academic_years ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.academic_years FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.academic_years;
CREATE POLICY tenant_isolation ON sms.academic_years FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_academic_years_updated_at ON sms.academic_years;
CREATE TRIGGER trg_academic_years_updated_at BEFORE UPDATE ON sms.academic_years FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.academic_years TO sms_backend_runtime;

ALTER TABLE sms.admissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.admissions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.admissions;
CREATE POLICY tenant_isolation ON sms.admissions FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_admissions_updated_at ON sms.admissions;
CREATE TRIGGER trg_admissions_updated_at BEFORE UPDATE ON sms.admissions FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.admissions TO sms_backend_runtime;

ALTER TABLE sms.ai_question_papers ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.ai_question_papers FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.ai_question_papers;
CREATE POLICY tenant_isolation ON sms.ai_question_papers FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_ai_question_papers_updated_at ON sms.ai_question_papers;
CREATE TRIGGER trg_ai_question_papers_updated_at BEFORE UPDATE ON sms.ai_question_papers FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.ai_question_papers TO sms_backend_runtime;

ALTER TABLE sms.ai_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.ai_requests FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.ai_requests;
CREATE POLICY tenant_isolation ON sms.ai_requests FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.ai_requests TO sms_backend_runtime;

ALTER TABLE sms.attendance_corrections ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.attendance_corrections FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.attendance_corrections;
CREATE POLICY tenant_isolation ON sms.attendance_corrections FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.attendance_corrections FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.attendance_corrections TO sms_backend_runtime;

ALTER TABLE sms.audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.audit_logs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.audit_logs;
CREATE POLICY tenant_isolation ON sms.audit_logs FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.audit_logs FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.audit_logs TO sms_backend_runtime;

ALTER TABLE sms.branches ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.branches FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.branches;
CREATE POLICY tenant_isolation ON sms.branches FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_branches_updated_at ON sms.branches;
CREATE TRIGGER trg_branches_updated_at BEFORE UPDATE ON sms.branches FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.branches TO sms_backend_runtime;

ALTER TABLE sms.class_curriculum ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.class_curriculum FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.class_curriculum;
CREATE POLICY tenant_isolation ON sms.class_curriculum FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_class_curriculum_updated_at ON sms.class_curriculum;
CREATE TRIGGER trg_class_curriculum_updated_at BEFORE UPDATE ON sms.class_curriculum FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.class_curriculum TO sms_backend_runtime;

ALTER TABLE sms.classes ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.classes FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.classes;
CREATE POLICY tenant_isolation ON sms.classes FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_classes_updated_at ON sms.classes;
CREATE TRIGGER trg_classes_updated_at BEFORE UPDATE ON sms.classes FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.classes TO sms_backend_runtime;

ALTER TABLE sms.classrooms ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.classrooms FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.classrooms;
CREATE POLICY tenant_isolation ON sms.classrooms FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_classrooms_updated_at ON sms.classrooms;
CREATE TRIGGER trg_classrooms_updated_at BEFORE UPDATE ON sms.classrooms FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.classrooms TO sms_backend_runtime;

ALTER TABLE sms.consent_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.consent_records FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.consent_records;
CREATE POLICY tenant_isolation ON sms.consent_records FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_consent_records_updated_at ON sms.consent_records;
CREATE TRIGGER trg_consent_records_updated_at BEFORE UPDATE ON sms.consent_records FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.consent_records TO sms_backend_runtime;

ALTER TABLE sms.conversation_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.conversation_messages FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.conversation_messages;
CREATE POLICY tenant_isolation ON sms.conversation_messages FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.conversation_messages TO sms_backend_runtime;

ALTER TABLE sms.conversation_participants ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.conversation_participants FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.conversation_participants;
CREATE POLICY tenant_isolation ON sms.conversation_participants FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE, DELETE ON sms.conversation_participants TO sms_backend_runtime;

ALTER TABLE sms.conversation_threads ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.conversation_threads FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.conversation_threads;
CREATE POLICY tenant_isolation ON sms.conversation_threads FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.conversation_threads TO sms_backend_runtime;

ALTER TABLE sms.data_retention_policies ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.data_retention_policies FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.data_retention_policies;
CREATE POLICY tenant_isolation ON sms.data_retention_policies FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_data_retention_policies_updated_at ON sms.data_retention_policies;
CREATE TRIGGER trg_data_retention_policies_updated_at BEFORE UPDATE ON sms.data_retention_policies FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.data_retention_policies TO sms_backend_runtime;

ALTER TABLE sms.departments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.departments FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.departments;
CREATE POLICY tenant_isolation ON sms.departments FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_departments_updated_at ON sms.departments;
CREATE TRIGGER trg_departments_updated_at BEFORE UPDATE ON sms.departments FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.departments TO sms_backend_runtime;

ALTER TABLE sms.driver_access_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.driver_access_profiles FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.driver_access_profiles;
CREATE POLICY tenant_isolation ON sms.driver_access_profiles FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_driver_access_profiles_updated_at ON sms.driver_access_profiles;
CREATE TRIGGER trg_driver_access_profiles_updated_at BEFORE UPDATE ON sms.driver_access_profiles FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.driver_access_profiles TO sms_backend_runtime;

ALTER TABLE sms.employee_attendance ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.employee_attendance FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.employee_attendance;
CREATE POLICY tenant_isolation ON sms.employee_attendance FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_employee_attendance_updated_at ON sms.employee_attendance;
CREATE TRIGGER trg_employee_attendance_updated_at BEFORE UPDATE ON sms.employee_attendance FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.employee_attendance TO sms_backend_runtime;

ALTER TABLE sms.employee_salary_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.employee_salary_items FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.employee_salary_items;
CREATE POLICY tenant_isolation ON sms.employee_salary_items FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.employee_salary_items TO sms_backend_runtime;

ALTER TABLE sms.employee_salary_structures ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.employee_salary_structures FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.employee_salary_structures;
CREATE POLICY tenant_isolation ON sms.employee_salary_structures FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_employee_salary_structures_updated_at ON sms.employee_salary_structures;
CREATE TRIGGER trg_employee_salary_structures_updated_at BEFORE UPDATE ON sms.employee_salary_structures FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.employee_salary_structures TO sms_backend_runtime;

ALTER TABLE sms.employee_shift_assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.employee_shift_assignments FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.employee_shift_assignments;
CREATE POLICY tenant_isolation ON sms.employee_shift_assignments FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.employee_shift_assignments TO sms_backend_runtime;

ALTER TABLE sms.employees ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.employees FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.employees;
CREATE POLICY tenant_isolation ON sms.employees FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_employees_updated_at ON sms.employees;
CREATE TRIGGER trg_employees_updated_at BEFORE UPDATE ON sms.employees FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.employees TO sms_backend_runtime;

ALTER TABLE sms.exam_result_revisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.exam_result_revisions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.exam_result_revisions;
CREATE POLICY tenant_isolation ON sms.exam_result_revisions FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.exam_result_revisions FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.exam_result_revisions TO sms_backend_runtime;

ALTER TABLE sms.exam_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.exam_results FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.exam_results;
CREATE POLICY tenant_isolation ON sms.exam_results FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_exam_results_updated_at ON sms.exam_results;
CREATE TRIGGER trg_exam_results_updated_at BEFORE UPDATE ON sms.exam_results FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.exam_results TO sms_backend_runtime;

ALTER TABLE sms.exam_schedules ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.exam_schedules FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.exam_schedules;
CREATE POLICY tenant_isolation ON sms.exam_schedules FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_exam_schedules_updated_at ON sms.exam_schedules;
CREATE TRIGGER trg_exam_schedules_updated_at BEFORE UPDATE ON sms.exam_schedules FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.exam_schedules TO sms_backend_runtime;

ALTER TABLE sms.exams ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.exams FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.exams;
CREATE POLICY tenant_isolation ON sms.exams FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_exams_updated_at ON sms.exams;
CREATE TRIGGER trg_exams_updated_at BEFORE UPDATE ON sms.exams FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.exams TO sms_backend_runtime;

ALTER TABLE sms.fee_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.fee_categories FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.fee_categories;
CREATE POLICY tenant_isolation ON sms.fee_categories FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.fee_categories TO sms_backend_runtime;

ALTER TABLE sms.fee_invoice_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.fee_invoice_items FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.fee_invoice_items;
CREATE POLICY tenant_isolation ON sms.fee_invoice_items FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.fee_invoice_items TO sms_backend_runtime;

ALTER TABLE sms.fee_invoices ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.fee_invoices FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.fee_invoices;
CREATE POLICY tenant_isolation ON sms.fee_invoices FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_fee_invoices_updated_at ON sms.fee_invoices;
CREATE TRIGGER trg_fee_invoices_updated_at BEFORE UPDATE ON sms.fee_invoices FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.fee_invoices TO sms_backend_runtime;

ALTER TABLE sms.fee_payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.fee_payments FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.fee_payments;
CREATE POLICY tenant_isolation ON sms.fee_payments FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.fee_payments FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.fee_payments TO sms_backend_runtime;

ALTER TABLE sms.fee_refunds ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.fee_refunds FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.fee_refunds;
CREATE POLICY tenant_isolation ON sms.fee_refunds FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.fee_refunds FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.fee_refunds TO sms_backend_runtime;

ALTER TABLE sms.fee_structures ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.fee_structures FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.fee_structures;
CREATE POLICY tenant_isolation ON sms.fee_structures FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_fee_structures_updated_at ON sms.fee_structures;
CREATE TRIGGER trg_fee_structures_updated_at BEFORE UPDATE ON sms.fee_structures FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.fee_structures TO sms_backend_runtime;

ALTER TABLE sms.financial_ledger_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.financial_ledger_entries FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.financial_ledger_entries;
CREATE POLICY tenant_isolation ON sms.financial_ledger_entries FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.financial_ledger_entries FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.financial_ledger_entries TO sms_backend_runtime;

ALTER TABLE sms.grading_scales ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.grading_scales FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.grading_scales;
CREATE POLICY tenant_isolation ON sms.grading_scales FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.grading_scales TO sms_backend_runtime;

ALTER TABLE sms.hostel_allocations ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.hostel_allocations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.hostel_allocations;
CREATE POLICY tenant_isolation ON sms.hostel_allocations FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_hostel_allocations_updated_at ON sms.hostel_allocations;
CREATE TRIGGER trg_hostel_allocations_updated_at BEFORE UPDATE ON sms.hostel_allocations FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.hostel_allocations TO sms_backend_runtime;

ALTER TABLE sms.hostel_attendance ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.hostel_attendance FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.hostel_attendance;
CREATE POLICY tenant_isolation ON sms.hostel_attendance FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.hostel_attendance TO sms_backend_runtime;

ALTER TABLE sms.hostel_complaints ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.hostel_complaints FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.hostel_complaints;
CREATE POLICY tenant_isolation ON sms.hostel_complaints FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_hostel_complaints_updated_at ON sms.hostel_complaints;
CREATE TRIGGER trg_hostel_complaints_updated_at BEFORE UPDATE ON sms.hostel_complaints FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.hostel_complaints TO sms_backend_runtime;

ALTER TABLE sms.hostel_rooms ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.hostel_rooms FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.hostel_rooms;
CREATE POLICY tenant_isolation ON sms.hostel_rooms FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_hostel_rooms_updated_at ON sms.hostel_rooms;
CREATE TRIGGER trg_hostel_rooms_updated_at BEFORE UPDATE ON sms.hostel_rooms FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.hostel_rooms TO sms_backend_runtime;

ALTER TABLE sms.hostels ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.hostels FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.hostels;
CREATE POLICY tenant_isolation ON sms.hostels FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_hostels_updated_at ON sms.hostels;
CREATE TRIGGER trg_hostels_updated_at BEFORE UPDATE ON sms.hostels FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.hostels TO sms_backend_runtime;

ALTER TABLE sms.inventory_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.inventory_items FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.inventory_items;
CREATE POLICY tenant_isolation ON sms.inventory_items FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_inventory_items_updated_at ON sms.inventory_items;
CREATE TRIGGER trg_inventory_items_updated_at BEFORE UPDATE ON sms.inventory_items FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.inventory_items TO sms_backend_runtime;

ALTER TABLE sms.inventory_purchase_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.inventory_purchase_orders FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.inventory_purchase_orders;
CREATE POLICY tenant_isolation ON sms.inventory_purchase_orders FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_inventory_purchase_orders_updated_at ON sms.inventory_purchase_orders;
CREATE TRIGGER trg_inventory_purchase_orders_updated_at BEFORE UPDATE ON sms.inventory_purchase_orders FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.inventory_purchase_orders TO sms_backend_runtime;

ALTER TABLE sms.inventory_stock_movements ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.inventory_stock_movements FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.inventory_stock_movements;
CREATE POLICY tenant_isolation ON sms.inventory_stock_movements FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.inventory_stock_movements FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.inventory_stock_movements TO sms_backend_runtime;

ALTER TABLE sms.inventory_suppliers ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.inventory_suppliers FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.inventory_suppliers;
CREATE POLICY tenant_isolation ON sms.inventory_suppliers FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_inventory_suppliers_updated_at ON sms.inventory_suppliers;
CREATE TRIGGER trg_inventory_suppliers_updated_at BEFORE UPDATE ON sms.inventory_suppliers FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.inventory_suppliers TO sms_backend_runtime;

ALTER TABLE sms.leave_balances ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.leave_balances FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.leave_balances;
CREATE POLICY tenant_isolation ON sms.leave_balances FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_leave_balances_updated_at ON sms.leave_balances;
CREATE TRIGGER trg_leave_balances_updated_at BEFORE UPDATE ON sms.leave_balances FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.leave_balances TO sms_backend_runtime;

ALTER TABLE sms.leave_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.leave_requests FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.leave_requests;
CREATE POLICY tenant_isolation ON sms.leave_requests FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_leave_requests_updated_at ON sms.leave_requests;
CREATE TRIGGER trg_leave_requests_updated_at BEFORE UPDATE ON sms.leave_requests FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.leave_requests TO sms_backend_runtime;

ALTER TABLE sms.leave_types ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.leave_types FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.leave_types;
CREATE POLICY tenant_isolation ON sms.leave_types FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.leave_types TO sms_backend_runtime;

ALTER TABLE sms.lesson_plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.lesson_plans FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.lesson_plans;
CREATE POLICY tenant_isolation ON sms.lesson_plans FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_lesson_plans_updated_at ON sms.lesson_plans;
CREATE TRIGGER trg_lesson_plans_updated_at BEFORE UPDATE ON sms.lesson_plans FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.lesson_plans TO sms_backend_runtime;

ALTER TABLE sms.library_book_copies ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.library_book_copies FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.library_book_copies;
CREATE POLICY tenant_isolation ON sms.library_book_copies FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_library_book_copies_updated_at ON sms.library_book_copies;
CREATE TRIGGER trg_library_book_copies_updated_at BEFORE UPDATE ON sms.library_book_copies FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.library_book_copies TO sms_backend_runtime;

ALTER TABLE sms.library_books ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.library_books FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.library_books;
CREATE POLICY tenant_isolation ON sms.library_books FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_library_books_updated_at ON sms.library_books;
CREATE TRIGGER trg_library_books_updated_at BEFORE UPDATE ON sms.library_books FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.library_books TO sms_backend_runtime;

ALTER TABLE sms.library_loans ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.library_loans FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.library_loans;
CREATE POLICY tenant_isolation ON sms.library_loans FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_library_loans_updated_at ON sms.library_loans;
CREATE TRIGGER trg_library_loans_updated_at BEFORE UPDATE ON sms.library_loans FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.library_loans TO sms_backend_runtime;

ALTER TABLE sms.lms_assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.lms_assignments FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.lms_assignments;
CREATE POLICY tenant_isolation ON sms.lms_assignments FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_lms_assignments_updated_at ON sms.lms_assignments;
CREATE TRIGGER trg_lms_assignments_updated_at BEFORE UPDATE ON sms.lms_assignments FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.lms_assignments TO sms_backend_runtime;

ALTER TABLE sms.lms_courses ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.lms_courses FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.lms_courses;
CREATE POLICY tenant_isolation ON sms.lms_courses FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_lms_courses_updated_at ON sms.lms_courses;
CREATE TRIGGER trg_lms_courses_updated_at BEFORE UPDATE ON sms.lms_courses FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.lms_courses TO sms_backend_runtime;

ALTER TABLE sms.lms_materials ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.lms_materials FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.lms_materials;
CREATE POLICY tenant_isolation ON sms.lms_materials FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_lms_materials_updated_at ON sms.lms_materials;
CREATE TRIGGER trg_lms_materials_updated_at BEFORE UPDATE ON sms.lms_materials FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.lms_materials TO sms_backend_runtime;

ALTER TABLE sms.lms_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.lms_progress FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.lms_progress;
CREATE POLICY tenant_isolation ON sms.lms_progress FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.lms_progress TO sms_backend_runtime;

ALTER TABLE sms.lms_submissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.lms_submissions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.lms_submissions;
CREATE POLICY tenant_isolation ON sms.lms_submissions FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_lms_submissions_updated_at ON sms.lms_submissions;
CREATE TRIGGER trg_lms_submissions_updated_at BEFORE UPDATE ON sms.lms_submissions FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.lms_submissions TO sms_backend_runtime;

ALTER TABLE sms.login_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.login_attempts FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.login_attempts;
CREATE POLICY tenant_isolation ON sms.login_attempts FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.login_attempts FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.login_attempts TO sms_backend_runtime;

GRANT SELECT ON sms.modules TO sms_backend_runtime;

ALTER TABLE sms.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.notifications FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.notifications;
CREATE POLICY tenant_isolation ON sms.notifications FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.notifications TO sms_backend_runtime;

ALTER TABLE sms.parents ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.parents FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.parents;
CREATE POLICY tenant_isolation ON sms.parents FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_parents_updated_at ON sms.parents;
CREATE TRIGGER trg_parents_updated_at BEFORE UPDATE ON sms.parents FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.parents TO sms_backend_runtime;

ALTER TABLE sms.password_reset_tokens ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.password_reset_tokens FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.password_reset_tokens;
CREATE POLICY tenant_isolation ON sms.password_reset_tokens FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.password_reset_tokens TO sms_backend_runtime;

ALTER TABLE sms.payroll_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.payroll_runs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.payroll_runs;
CREATE POLICY tenant_isolation ON sms.payroll_runs FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_payroll_runs_updated_at ON sms.payroll_runs;
CREATE TRIGGER trg_payroll_runs_updated_at BEFORE UPDATE ON sms.payroll_runs FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.payroll_runs TO sms_backend_runtime;

ALTER TABLE sms.payslips ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.payslips FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.payslips;
CREATE POLICY tenant_isolation ON sms.payslips FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.payslips TO sms_backend_runtime;

GRANT SELECT ON sms.permissions TO sms_backend_runtime;

DROP TRIGGER IF EXISTS trg_platform_admins_updated_at ON sms.platform_admins;
CREATE TRIGGER trg_platform_admins_updated_at BEFORE UPDATE ON sms.platform_admins FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
REVOKE ALL ON sms.platform_admins FROM sms_backend_runtime;

ALTER TABLE sms.refresh_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.refresh_sessions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.refresh_sessions;
CREATE POLICY tenant_isolation ON sms.refresh_sessions FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE, DELETE ON sms.refresh_sessions TO sms_backend_runtime;

ALTER TABLE sms.registered_devices ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.registered_devices FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.registered_devices;
CREATE POLICY tenant_isolation ON sms.registered_devices FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_registered_devices_updated_at ON sms.registered_devices;
CREATE TRIGGER trg_registered_devices_updated_at BEFORE UPDATE ON sms.registered_devices FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.registered_devices TO sms_backend_runtime;

ALTER TABLE sms.report_cards ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.report_cards FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.report_cards;
CREATE POLICY tenant_isolation ON sms.report_cards FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_report_cards_updated_at ON sms.report_cards;
CREATE TRIGGER trg_report_cards_updated_at BEFORE UPDATE ON sms.report_cards FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.report_cards TO sms_backend_runtime;

GRANT SELECT ON sms.role_permissions TO sms_backend_runtime;

GRANT SELECT ON sms.roles TO sms_backend_runtime;

ALTER TABLE sms.salary_components ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.salary_components FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.salary_components;
CREATE POLICY tenant_isolation ON sms.salary_components FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.salary_components TO sms_backend_runtime;

ALTER TABLE sms.school_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.school_settings FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.school_settings;
CREATE POLICY tenant_isolation ON sms.school_settings FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_school_settings_updated_at ON sms.school_settings;
CREATE TRIGGER trg_school_settings_updated_at BEFORE UPDATE ON sms.school_settings FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.school_settings TO sms_backend_runtime;

DROP TRIGGER IF EXISTS trg_schools_updated_at ON sms.schools;
CREATE TRIGGER trg_schools_updated_at BEFORE UPDATE ON sms.schools FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
REVOKE ALL ON sms.schools FROM sms_backend_runtime;

ALTER TABLE sms.sections ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.sections FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.sections;
CREATE POLICY tenant_isolation ON sms.sections FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_sections_updated_at ON sms.sections;
CREATE TRIGGER trg_sections_updated_at BEFORE UPDATE ON sms.sections FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.sections TO sms_backend_runtime;

ALTER TABLE sms.sports_achievements ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.sports_achievements FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.sports_achievements;
CREATE POLICY tenant_isolation ON sms.sports_achievements FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.sports_achievements TO sms_backend_runtime;

ALTER TABLE sms.sports_activities ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.sports_activities FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.sports_activities;
CREATE POLICY tenant_isolation ON sms.sports_activities FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_sports_activities_updated_at ON sms.sports_activities;
CREATE TRIGGER trg_sports_activities_updated_at BEFORE UPDATE ON sms.sports_activities FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.sports_activities TO sms_backend_runtime;

ALTER TABLE sms.sports_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.sports_events FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.sports_events;
CREATE POLICY tenant_isolation ON sms.sports_events FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_sports_events_updated_at ON sms.sports_events;
CREATE TRIGGER trg_sports_events_updated_at BEFORE UPDATE ON sms.sports_events FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.sports_events TO sms_backend_runtime;

ALTER TABLE sms.sports_participations ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.sports_participations FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.sports_participations;
CREATE POLICY tenant_isolation ON sms.sports_participations FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_sports_participations_updated_at ON sms.sports_participations;
CREATE TRIGGER trg_sports_participations_updated_at BEFORE UPDATE ON sms.sports_participations FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.sports_participations TO sms_backend_runtime;

ALTER TABLE sms.student_attendance ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.student_attendance FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.student_attendance;
CREATE POLICY tenant_isolation ON sms.student_attendance FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_student_attendance_updated_at ON sms.student_attendance;
CREATE TRIGGER trg_student_attendance_updated_at BEFORE UPDATE ON sms.student_attendance FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.student_attendance TO sms_backend_runtime;

ALTER TABLE sms.student_early_warnings ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.student_early_warnings FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.student_early_warnings;
CREATE POLICY tenant_isolation ON sms.student_early_warnings FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_student_early_warnings_updated_at ON sms.student_early_warnings;
CREATE TRIGGER trg_student_early_warnings_updated_at BEFORE UPDATE ON sms.student_early_warnings FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.student_early_warnings TO sms_backend_runtime;

ALTER TABLE sms.student_enrollments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.student_enrollments FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.student_enrollments;
CREATE POLICY tenant_isolation ON sms.student_enrollments FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_student_enrollments_updated_at ON sms.student_enrollments;
CREATE TRIGGER trg_student_enrollments_updated_at BEFORE UPDATE ON sms.student_enrollments FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.student_enrollments TO sms_backend_runtime;

ALTER TABLE sms.student_fee_assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.student_fee_assignments FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.student_fee_assignments;
CREATE POLICY tenant_isolation ON sms.student_fee_assignments FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_student_fee_assignments_updated_at ON sms.student_fee_assignments;
CREATE TRIGGER trg_student_fee_assignments_updated_at BEFORE UPDATE ON sms.student_fee_assignments FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.student_fee_assignments TO sms_backend_runtime;

ALTER TABLE sms.student_guardians ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.student_guardians FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.student_guardians;
CREATE POLICY tenant_isolation ON sms.student_guardians FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_student_guardians_updated_at ON sms.student_guardians;
CREATE TRIGGER trg_student_guardians_updated_at BEFORE UPDATE ON sms.student_guardians FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE, DELETE ON sms.student_guardians TO sms_backend_runtime;

ALTER TABLE sms.student_transfers_alumni ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.student_transfers_alumni FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.student_transfers_alumni;
CREATE POLICY tenant_isolation ON sms.student_transfers_alumni FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.student_transfers_alumni TO sms_backend_runtime;

ALTER TABLE sms.student_transport_assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.student_transport_assignments FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.student_transport_assignments;
CREATE POLICY tenant_isolation ON sms.student_transport_assignments FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_student_transport_assignments_updated_at ON sms.student_transport_assignments;
CREATE TRIGGER trg_student_transport_assignments_updated_at BEFORE UPDATE ON sms.student_transport_assignments FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.student_transport_assignments TO sms_backend_runtime;

ALTER TABLE sms.students ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.students FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.students;
CREATE POLICY tenant_isolation ON sms.students FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_students_updated_at ON sms.students;
CREATE TRIGGER trg_students_updated_at BEFORE UPDATE ON sms.students FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.students TO sms_backend_runtime;

ALTER TABLE sms.subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.subjects FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.subjects;
CREATE POLICY tenant_isolation ON sms.subjects FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_subjects_updated_at ON sms.subjects;
CREATE TRIGGER trg_subjects_updated_at BEFORE UPDATE ON sms.subjects FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.subjects TO sms_backend_runtime;

ALTER TABLE sms.teacher_assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.teacher_assignments FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.teacher_assignments;
CREATE POLICY tenant_isolation ON sms.teacher_assignments FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_teacher_assignments_updated_at ON sms.teacher_assignments;
CREATE TRIGGER trg_teacher_assignments_updated_at BEFORE UPDATE ON sms.teacher_assignments FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.teacher_assignments TO sms_backend_runtime;

ALTER TABLE sms.teachers ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.teachers FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.teachers;
CREATE POLICY tenant_isolation ON sms.teachers FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_teachers_updated_at ON sms.teachers;
CREATE TRIGGER trg_teachers_updated_at BEFORE UPDATE ON sms.teachers FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.teachers TO sms_backend_runtime;

ALTER TABLE sms.tenant_modules ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.tenant_modules FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.tenant_modules;
CREATE POLICY tenant_isolation ON sms.tenant_modules FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_tenant_modules_updated_at ON sms.tenant_modules;
CREATE TRIGGER trg_tenant_modules_updated_at BEFORE UPDATE ON sms.tenant_modules FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.tenant_modules TO sms_backend_runtime;

ALTER TABLE sms.timetable_slots ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.timetable_slots FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.timetable_slots;
CREATE POLICY tenant_isolation ON sms.timetable_slots FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_timetable_slots_updated_at ON sms.timetable_slots;
CREATE TRIGGER trg_timetable_slots_updated_at BEFORE UPDATE ON sms.timetable_slots FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.timetable_slots TO sms_backend_runtime;

ALTER TABLE sms.timetable_substitutions ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.timetable_substitutions FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.timetable_substitutions;
CREATE POLICY tenant_isolation ON sms.timetable_substitutions FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_timetable_substitutions_updated_at ON sms.timetable_substitutions;
CREATE TRIGGER trg_timetable_substitutions_updated_at BEFORE UPDATE ON sms.timetable_substitutions FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.timetable_substitutions TO sms_backend_runtime;

ALTER TABLE sms.transport_gps_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.transport_gps_logs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.transport_gps_logs;
CREATE POLICY tenant_isolation ON sms.transport_gps_logs FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
REVOKE UPDATE, DELETE ON sms.transport_gps_logs FROM sms_backend_runtime;
GRANT SELECT, INSERT ON sms.transport_gps_logs TO sms_backend_runtime;

ALTER TABLE sms.transport_routes ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.transport_routes FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.transport_routes;
CREATE POLICY tenant_isolation ON sms.transport_routes FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_transport_routes_updated_at ON sms.transport_routes;
CREATE TRIGGER trg_transport_routes_updated_at BEFORE UPDATE ON sms.transport_routes FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.transport_routes TO sms_backend_runtime;

ALTER TABLE sms.transport_stops ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.transport_stops FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.transport_stops;
CREATE POLICY tenant_isolation ON sms.transport_stops FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.transport_stops TO sms_backend_runtime;

ALTER TABLE sms.transport_trips ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.transport_trips FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.transport_trips;
CREATE POLICY tenant_isolation ON sms.transport_trips FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.transport_trips TO sms_backend_runtime;

ALTER TABLE sms.transport_vehicles ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.transport_vehicles FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.transport_vehicles;
CREATE POLICY tenant_isolation ON sms.transport_vehicles FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_transport_vehicles_updated_at ON sms.transport_vehicles;
CREATE TRIGGER trg_transport_vehicles_updated_at BEFORE UPDATE ON sms.transport_vehicles FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.transport_vehicles TO sms_backend_runtime;

ALTER TABLE sms.user_branches ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.user_branches FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.user_branches;
CREATE POLICY tenant_isolation ON sms.user_branches FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE, DELETE ON sms.user_branches TO sms_backend_runtime;

ALTER TABLE sms.user_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.user_roles FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.user_roles;
CREATE POLICY tenant_isolation ON sms.user_roles FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE, DELETE ON sms.user_roles TO sms_backend_runtime;

ALTER TABLE sms.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.users FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.users;
CREATE POLICY tenant_isolation ON sms.users FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_users_updated_at ON sms.users;
CREATE TRIGGER trg_users_updated_at BEFORE UPDATE ON sms.users FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.users TO sms_backend_runtime;

ALTER TABLE sms.vehicle_maintenance_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.vehicle_maintenance_logs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.vehicle_maintenance_logs;
CREATE POLICY tenant_isolation ON sms.vehicle_maintenance_logs FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
GRANT SELECT, INSERT, UPDATE ON sms.vehicle_maintenance_logs TO sms_backend_runtime;

ALTER TABLE sms.work_shifts ENABLE ROW LEVEL SECURITY;
ALTER TABLE sms.work_shifts FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON sms.work_shifts;
CREATE POLICY tenant_isolation ON sms.work_shifts FOR ALL USING (tenant_id = sms.current_tenant_id()) WITH CHECK (tenant_id = sms.current_tenant_id());
DROP TRIGGER IF EXISTS trg_work_shifts_updated_at ON sms.work_shifts;
CREATE TRIGGER trg_work_shifts_updated_at BEFORE UPDATE ON sms.work_shifts FOR EACH ROW EXECUTE FUNCTION sms.set_updated_at();
GRANT SELECT, INSERT, UPDATE ON sms.work_shifts TO sms_backend_runtime;
