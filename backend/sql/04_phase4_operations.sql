-- 04_phase4_operations.sql
-- Phase 4: Library, transport (with GPS & trips), hostel, and inventory.


CREATE TABLE IF NOT EXISTS sms.library_books (
	branch_id UUID, 
	isbn VARCHAR(20), 
	title VARCHAR(240) NOT NULL, 
	author VARCHAR(200) NOT NULL, 
	publisher VARCHAR(160), 
	category VARCHAR(100), 
	edition VARCHAR(50), 
	publication_year SMALLINT, 
	language VARCHAR(30) DEFAULT 'en' NOT NULL, 
	shelf_location VARCHAR(80), 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT library_books_pkey PRIMARY KEY (id), 
	CONSTRAINT library_books_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT library_books_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT library_books_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS library_books_isbn_idx ON sms.library_books (tenant_id, isbn);


CREATE TABLE IF NOT EXISTS sms.library_book_copies (
	book_id UUID NOT NULL, 
	accession_number VARCHAR(60) NOT NULL, 
	barcode VARCHAR(80), 
	status VARCHAR(20) DEFAULT 'available' NOT NULL, 
	purchase_price NUMERIC(10, 2), 
	acquired_date DATE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT library_book_copies_pkey PRIMARY KEY (id), 
	CONSTRAINT library_book_copies_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT library_copies_accession_key UNIQUE (tenant_id, accession_number), 
	CONSTRAINT library_book_copies_status_check CHECK (status IN ('available','issued','reserved','damaged','lost','maintenance')), 
	CONSTRAINT library_copies_book_fkey FOREIGN KEY(tenant_id, book_id) REFERENCES sms.library_books (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT library_book_copies_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.library_loans (
	copy_id UUID NOT NULL, 
	borrower_user_id UUID NOT NULL, 
	student_id UUID, 
	employee_id UUID, 
	issued_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	due_date DATE NOT NULL, 
	returned_at TIMESTAMP WITH TIME ZONE, 
	fine_amount NUMERIC(10, 2) DEFAULT '0' NOT NULL, 
	fine_paid BOOLEAN DEFAULT false NOT NULL, 
	status VARCHAR(20) DEFAULT 'issued' NOT NULL, 
	issued_by_user_id UUID, 
	received_by_user_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT library_loans_pkey PRIMARY KEY (id), 
	CONSTRAINT library_loans_fine_nonneg_check CHECK (fine_amount >= 0), 
	CONSTRAINT library_loans_status_check CHECK (status IN ('issued','returned','overdue','lost')), 
	CONSTRAINT library_loans_copy_fkey FOREIGN KEY(tenant_id, copy_id) REFERENCES sms.library_book_copies (tenant_id, id), 
	CONSTRAINT library_loans_borrower_fkey FOREIGN KEY(tenant_id, borrower_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT library_loans_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT library_loans_employee_fkey FOREIGN KEY(tenant_id, employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT library_loans_issuer_fkey FOREIGN KEY(tenant_id, issued_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT library_loans_receiver_fkey FOREIGN KEY(tenant_id, received_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT library_loans_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.transport_vehicles (
	branch_id UUID, 
	registration_number VARCHAR(40) NOT NULL, 
	vehicle_type VARCHAR(20) DEFAULT 'bus' NOT NULL, 
	seating_capacity INTEGER NOT NULL, 
	driver_employee_id UUID, 
	attendant_employee_id UUID, 
	insurance_expiry DATE, 
	fitness_expiry DATE, 
	permit_expiry DATE, 
	documents_json JSONB DEFAULT '[]'::jsonb NOT NULL, 
	status VARCHAR(20) DEFAULT 'active' NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT transport_vehicles_pkey PRIMARY KEY (id), 
	CONSTRAINT transport_vehicles_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT transport_vehicles_reg_key UNIQUE (tenant_id, registration_number), 
	CONSTRAINT transport_vehicles_capacity_pos_check CHECK (seating_capacity > 0), 
	CONSTRAINT transport_vehicles_vehicle_type_check CHECK (vehicle_type IN ('bus','van','minibus','car','ev_shuttle')), 
	CONSTRAINT transport_vehicles_status_check CHECK (status IN ('active','maintenance','inactive','retired')), 
	CONSTRAINT transport_vehicles_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT transport_vehicles_driver_fkey FOREIGN KEY(tenant_id, driver_employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT transport_vehicles_attendant_fkey FOREIGN KEY(tenant_id, attendant_employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT transport_vehicles_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.transport_routes (
	branch_id UUID, 
	route_code VARCHAR(30) NOT NULL, 
	route_name VARCHAR(120) NOT NULL, 
	vehicle_id UUID, 
	start_point VARCHAR(160), 
	end_point VARCHAR(160), 
	distance_km NUMERIC(7, 2), 
	monthly_fee NUMERIC(10, 2) DEFAULT '0' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT transport_routes_pkey PRIMARY KEY (id), 
	CONSTRAINT transport_routes_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT transport_routes_code_key UNIQUE (tenant_id, route_code), 
	CONSTRAINT transport_routes_fee_nonneg_check CHECK (monthly_fee >= 0), 
	CONSTRAINT transport_routes_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT transport_routes_vehicle_fkey FOREIGN KEY(tenant_id, vehicle_id) REFERENCES sms.transport_vehicles (tenant_id, id), 
	CONSTRAINT transport_routes_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.transport_stops (
	route_id UUID NOT NULL, 
	stop_name VARCHAR(160) NOT NULL, 
	stop_order INTEGER NOT NULL, 
	latitude NUMERIC(9, 6), 
	longitude NUMERIC(9, 6), 
	morning_pickup_time TIME WITHOUT TIME ZONE, 
	afternoon_drop_time TIME WITHOUT TIME ZONE, 
	stop_fee_override NUMERIC(10, 2), 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT transport_stops_pkey PRIMARY KEY (id), 
	CONSTRAINT transport_stops_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT transport_stops_order_key UNIQUE (tenant_id, route_id, stop_order), 
	CONSTRAINT transport_stops_route_fkey FOREIGN KEY(tenant_id, route_id) REFERENCES sms.transport_routes (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT transport_stops_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.student_transport_assignments (
	academic_year_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	route_id UUID NOT NULL, 
	boarding_stop_id UUID NOT NULL, 
	drop_stop_id UUID, 
	monthly_fee NUMERIC(10, 2) DEFAULT '0' NOT NULL, 
	effective_from DATE DEFAULT CURRENT_DATE NOT NULL, 
	effective_to DATE, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT student_transport_assignments_pkey PRIMARY KEY (id), 
	CONSTRAINT student_transport_student_year_key UNIQUE (tenant_id, academic_year_id, student_id), 
	CONSTRAINT student_transport_assignments_fee_nonneg_check CHECK (monthly_fee >= 0), 
	CONSTRAINT student_transport_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT student_transport_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT student_transport_route_fkey FOREIGN KEY(tenant_id, route_id) REFERENCES sms.transport_routes (tenant_id, id), 
	CONSTRAINT student_transport_boarding_fkey FOREIGN KEY(tenant_id, boarding_stop_id) REFERENCES sms.transport_stops (tenant_id, id), 
	CONSTRAINT student_transport_drop_fkey FOREIGN KEY(tenant_id, drop_stop_id) REFERENCES sms.transport_stops (tenant_id, id), 
	CONSTRAINT student_transport_assignments_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.transport_trips (
	route_id UUID NOT NULL, 
	vehicle_id UUID NOT NULL, 
	driver_employee_id UUID, 
	trip_date DATE NOT NULL, 
	trip_direction VARCHAR(20) NOT NULL, 
	started_at TIMESTAMP WITH TIME ZONE, 
	completed_at TIMESTAMP WITH TIME ZONE, 
	status VARCHAR(20) DEFAULT 'scheduled' NOT NULL, 
	notes TEXT, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT transport_trips_pkey PRIMARY KEY (id), 
	CONSTRAINT transport_trips_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT transport_trips_trip_direction_check CHECK (trip_direction IN ('pickup','drop','special')), 
	CONSTRAINT transport_trips_status_check CHECK (status IN ('scheduled','in_progress','completed','cancelled')), 
	CONSTRAINT transport_trips_route_fkey FOREIGN KEY(tenant_id, route_id) REFERENCES sms.transport_routes (tenant_id, id), 
	CONSTRAINT transport_trips_vehicle_fkey FOREIGN KEY(tenant_id, vehicle_id) REFERENCES sms.transport_vehicles (tenant_id, id), 
	CONSTRAINT transport_trips_driver_fkey FOREIGN KEY(tenant_id, driver_employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT transport_trips_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.transport_gps_logs (
	vehicle_id UUID NOT NULL, 
	trip_id UUID, 
	recorded_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	latitude NUMERIC(9, 6) NOT NULL, 
	longitude NUMERIC(9, 6) NOT NULL, 
	speed_kmh NUMERIC(6, 2), 
	heading NUMERIC(5, 2), 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT transport_gps_logs_pkey PRIMARY KEY (id), 
	CONSTRAINT transport_gps_logs_lat_lng_range_check CHECK (latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180), 
	CONSTRAINT transport_gps_vehicle_fkey FOREIGN KEY(tenant_id, vehicle_id) REFERENCES sms.transport_vehicles (tenant_id, id), 
	CONSTRAINT transport_gps_trip_fkey FOREIGN KEY(tenant_id, trip_id) REFERENCES sms.transport_trips (tenant_id, id), 
	CONSTRAINT transport_gps_logs_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS transport_gps_vehicle_time_idx ON sms.transport_gps_logs (tenant_id, vehicle_id, recorded_at DESC);


CREATE TABLE IF NOT EXISTS sms.vehicle_maintenance_logs (
	vehicle_id UUID NOT NULL, 
	maintenance_date DATE NOT NULL, 
	maintenance_type VARCHAR(80) NOT NULL, 
	vendor_name VARCHAR(160), 
	cost NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	odometer_km INTEGER, 
	next_due_date DATE, 
	notes TEXT, 
	document_url TEXT, 
	recorded_by_user_id UUID, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT vehicle_maintenance_logs_pkey PRIMARY KEY (id), 
	CONSTRAINT vehicle_maintenance_logs_cost_nonneg_check CHECK (cost >= 0), 
	CONSTRAINT vehicle_maint_vehicle_fkey FOREIGN KEY(tenant_id, vehicle_id) REFERENCES sms.transport_vehicles (tenant_id, id), 
	CONSTRAINT vehicle_maint_user_fkey FOREIGN KEY(tenant_id, recorded_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT vehicle_maintenance_logs_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.hostels (
	branch_id UUID, 
	hostel_code VARCHAR(30) NOT NULL, 
	hostel_name VARCHAR(140) NOT NULL, 
	hostel_type VARCHAR(20) NOT NULL, 
	warden_employee_id UUID, 
	address TEXT, 
	total_capacity INTEGER DEFAULT '0' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT hostels_pkey PRIMARY KEY (id), 
	CONSTRAINT hostels_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT hostels_code_key UNIQUE (tenant_id, hostel_code), 
	CONSTRAINT hostels_hostel_type_check CHECK (hostel_type IN ('boys','girls','co_ed','staff')), 
	CONSTRAINT hostels_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT hostels_warden_fkey FOREIGN KEY(tenant_id, warden_employee_id) REFERENCES sms.employees (tenant_id, id), 
	CONSTRAINT hostels_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.hostel_rooms (
	hostel_id UUID NOT NULL, 
	room_number VARCHAR(30) NOT NULL, 
	floor VARCHAR(20), 
	room_type VARCHAR(20) DEFAULT 'double' NOT NULL, 
	capacity INTEGER NOT NULL, 
	monthly_fee NUMERIC(10, 2) DEFAULT '0' NOT NULL, 
	status VARCHAR(20) DEFAULT 'available' NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT hostel_rooms_pkey PRIMARY KEY (id), 
	CONSTRAINT hostel_rooms_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT hostel_rooms_unique_key UNIQUE (tenant_id, hostel_id, room_number), 
	CONSTRAINT hostel_rooms_capacity_pos_check CHECK (capacity > 0), 
	CONSTRAINT hostel_rooms_fee_nonneg_check CHECK (monthly_fee >= 0), 
	CONSTRAINT hostel_rooms_room_type_check CHECK (room_type IN ('single','double','triple','dormitory')), 
	CONSTRAINT hostel_rooms_status_check CHECK (status IN ('available','full','maintenance','inactive')), 
	CONSTRAINT hostel_rooms_hostel_fkey FOREIGN KEY(tenant_id, hostel_id) REFERENCES sms.hostels (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT hostel_rooms_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.hostel_allocations (
	hostel_id UUID NOT NULL, 
	room_id UUID NOT NULL, 
	bed_number VARCHAR(20) NOT NULL, 
	student_id UUID NOT NULL, 
	academic_year_id UUID NOT NULL, 
	check_in_date DATE NOT NULL, 
	check_out_date DATE, 
	monthly_fee NUMERIC(10, 2) DEFAULT '0' NOT NULL, 
	status VARCHAR(20) DEFAULT 'active' NOT NULL, 
	allocated_by_user_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT hostel_allocations_pkey PRIMARY KEY (id), 
	CONSTRAINT hostel_allocations_fee_nonneg_check CHECK (monthly_fee >= 0), 
	CONSTRAINT hostel_allocations_status_check CHECK (status IN ('active','checked_out','transferred','suspended')), 
	CONSTRAINT hostel_alloc_hostel_fkey FOREIGN KEY(tenant_id, hostel_id) REFERENCES sms.hostels (tenant_id, id), 
	CONSTRAINT hostel_alloc_room_fkey FOREIGN KEY(tenant_id, room_id) REFERENCES sms.hostel_rooms (tenant_id, id), 
	CONSTRAINT hostel_alloc_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT hostel_alloc_year_fkey FOREIGN KEY(tenant_id, academic_year_id) REFERENCES sms.academic_years (tenant_id, id), 
	CONSTRAINT hostel_alloc_user_fkey FOREIGN KEY(tenant_id, allocated_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT hostel_allocations_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE UNIQUE INDEX IF NOT EXISTS hostel_alloc_active_bed_uq ON sms.hostel_allocations (tenant_id, room_id, bed_number) WHERE status = 'active';


CREATE TABLE IF NOT EXISTS sms.hostel_attendance (
	hostel_id UUID NOT NULL, 
	student_id UUID NOT NULL, 
	attendance_date DATE NOT NULL, 
	check_type VARCHAR(20) DEFAULT 'night_roll_call' NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	recorded_by_user_id UUID, 
	remarks TEXT, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT hostel_attendance_pkey PRIMARY KEY (id), 
	CONSTRAINT hostel_att_unique_key UNIQUE (tenant_id, student_id, attendance_date, check_type), 
	CONSTRAINT hostel_attendance_check_type_check CHECK (check_type IN ('morning','evening','night_roll_call')), 
	CONSTRAINT hostel_attendance_status_check CHECK (status IN ('present','absent','leave','late_entry')), 
	CONSTRAINT hostel_att_hostel_fkey FOREIGN KEY(tenant_id, hostel_id) REFERENCES sms.hostels (tenant_id, id), 
	CONSTRAINT hostel_att_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT hostel_att_user_fkey FOREIGN KEY(tenant_id, recorded_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT hostel_attendance_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.hostel_complaints (
	hostel_id UUID NOT NULL, 
	room_id UUID, 
	student_id UUID, 
	category VARCHAR(60) NOT NULL, 
	subject VARCHAR(160) NOT NULL, 
	description TEXT NOT NULL, 
	priority VARCHAR(15) DEFAULT 'medium' NOT NULL, 
	status VARCHAR(20) DEFAULT 'open' NOT NULL, 
	resolved_by_user_id UUID, 
	resolved_at TIMESTAMP WITH TIME ZONE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT hostel_complaints_pkey PRIMARY KEY (id), 
	CONSTRAINT hostel_complaints_priority_check CHECK (priority IN ('low','medium','high','urgent')), 
	CONSTRAINT hostel_complaints_status_check CHECK (status IN ('open','in_progress','resolved','closed')), 
	CONSTRAINT hostel_complaints_hostel_fkey FOREIGN KEY(tenant_id, hostel_id) REFERENCES sms.hostels (tenant_id, id), 
	CONSTRAINT hostel_complaints_room_fkey FOREIGN KEY(tenant_id, room_id) REFERENCES sms.hostel_rooms (tenant_id, id), 
	CONSTRAINT hostel_complaints_student_fkey FOREIGN KEY(tenant_id, student_id) REFERENCES sms.students (tenant_id, id), 
	CONSTRAINT hostel_complaints_resolver_fkey FOREIGN KEY(tenant_id, resolved_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT hostel_complaints_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.inventory_suppliers (
	supplier_code VARCHAR(30) NOT NULL, 
	supplier_name VARCHAR(160) NOT NULL, 
	contact_person VARCHAR(120), 
	phone VARCHAR(25), 
	email TEXT, 
	address TEXT, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT inventory_suppliers_pkey PRIMARY KEY (id), 
	CONSTRAINT inv_suppliers_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT inv_suppliers_code_key UNIQUE (tenant_id, supplier_code), 
	CONSTRAINT inventory_suppliers_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.inventory_items (
	branch_id UUID, 
	supplier_id UUID, 
	item_code VARCHAR(40) NOT NULL, 
	item_name VARCHAR(160) NOT NULL, 
	category VARCHAR(80) NOT NULL, 
	unit_of_measure VARCHAR(30) DEFAULT 'unit' NOT NULL, 
	storage_location VARCHAR(120), 
	quantity_on_hand NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	unit_price NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	reorder_level NUMERIC(12, 2) DEFAULT '0' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	deleted_at TIMESTAMP WITH TIME ZONE, 
	CONSTRAINT inventory_items_pkey PRIMARY KEY (id), 
	CONSTRAINT inv_items_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT inv_items_code_key UNIQUE (tenant_id, item_code), 
	CONSTRAINT inventory_items_values_nonneg_check CHECK (quantity_on_hand >= 0 AND unit_price >= 0 AND reorder_level >= 0), 
	CONSTRAINT inv_items_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT inv_items_supplier_fkey FOREIGN KEY(tenant_id, supplier_id) REFERENCES sms.inventory_suppliers (tenant_id, id), 
	CONSTRAINT inventory_items_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.inventory_purchase_orders (
	branch_id UUID, 
	supplier_id UUID NOT NULL, 
	po_number VARCHAR(60) NOT NULL, 
	invoice_number VARCHAR(60), 
	order_date DATE DEFAULT CURRENT_DATE NOT NULL, 
	expected_date DATE, 
	total_amount NUMERIC(14, 2) DEFAULT '0' NOT NULL, 
	status VARCHAR(20) DEFAULT 'draft' NOT NULL, 
	document_url TEXT, 
	created_by_user_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT inventory_purchase_orders_pkey PRIMARY KEY (id), 
	CONSTRAINT inv_po_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT inv_po_number_key UNIQUE (tenant_id, po_number), 
	CONSTRAINT inventory_purchase_orders_total_nonneg_check CHECK (total_amount >= 0), 
	CONSTRAINT inventory_purchase_orders_status_check CHECK (status IN ('draft','ordered','received','partial','cancelled')), 
	CONSTRAINT inv_po_branch_fkey FOREIGN KEY(tenant_id, branch_id) REFERENCES sms.branches (tenant_id, id), 
	CONSTRAINT inv_po_supplier_fkey FOREIGN KEY(tenant_id, supplier_id) REFERENCES sms.inventory_suppliers (tenant_id, id), 
	CONSTRAINT inv_po_user_fkey FOREIGN KEY(tenant_id, created_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT inventory_purchase_orders_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.inventory_stock_movements (
	item_id UUID NOT NULL, 
	purchase_order_id UUID, 
	movement_type VARCHAR(20) NOT NULL, 
	quantity_delta NUMERIC(12, 2) NOT NULL, 
	unit_price NUMERIC(12, 2), 
	reference_note TEXT, 
	issued_to_user_id UUID, 
	recorded_by_user_id UUID, 
	occurred_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT inventory_stock_movements_pkey PRIMARY KEY (id), 
	CONSTRAINT inventory_stock_movements_movement_type_check CHECK (movement_type IN ('receipt','issue','adjustment','return','damage')), 
	CONSTRAINT inv_move_item_fkey FOREIGN KEY(tenant_id, item_id) REFERENCES sms.inventory_items (tenant_id, id), 
	CONSTRAINT inv_move_po_fkey FOREIGN KEY(tenant_id, purchase_order_id) REFERENCES sms.inventory_purchase_orders (tenant_id, id), 
	CONSTRAINT inv_move_issued_to_fkey FOREIGN KEY(tenant_id, issued_to_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT inv_move_recorder_fkey FOREIGN KEY(tenant_id, recorded_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT inventory_stock_movements_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
