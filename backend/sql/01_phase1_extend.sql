-- 01_phase1_extend.sql
-- Non-destructively extends existing Phase 1 `sms` tables and adds 6 security/compliance tables.

ALTER TABLE sms.schools
    ADD COLUMN IF NOT EXISTS registration_number varchar(100),
    ADD COLUMN IF NOT EXISTS affiliation_number varchar(100),
    ADD COLUMN IF NOT EXISTS school_type varchar(50),
    ADD COLUMN IF NOT EXISTS establishment_year smallint,
    ADD COLUMN IF NOT EXISTS website text,
    ADD COLUMN IF NOT EXISTS city varchar(100),
    ADD COLUMN IF NOT EXISTS district varchar(100),
    ADD COLUMN IF NOT EXISTS state varchar(100),
    ADD COLUMN IF NOT EXISTS country varchar(100) NOT NULL DEFAULT 'India',
    ADD COLUMN IF NOT EXISTS postal_code varchar(20),
    ADD COLUMN IF NOT EXISTS principal_name varchar(160),
    ADD COLUMN IF NOT EXISTS principal_email text,
    ADD COLUMN IF NOT EXISTS principal_phone varchar(25),
    ADD COLUMN IF NOT EXISTS logo_url text,
    ADD COLUMN IF NOT EXISTS subscription_plan varchar(40) NOT NULL DEFAULT 'standard',
    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now(),
    ADD COLUMN IF NOT EXISTS deleted_at timestamptz;

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'schools_establishment_year_check' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.schools ADD CONSTRAINT schools_establishment_year_check
            CHECK (establishment_year IS NULL OR (establishment_year BETWEEN 1800 AND 2100));
    END IF;
END $$;

ALTER TABLE sms.branches
    ADD COLUMN IF NOT EXISTS phone varchar(25),
    ADD COLUMN IF NOT EXISTS email text,
    ADD COLUMN IF NOT EXISTS city varchar(100),
    ADD COLUMN IF NOT EXISTS district varchar(100),
    ADD COLUMN IF NOT EXISTS state varchar(100),
    ADD COLUMN IF NOT EXISTS country varchar(100),
    ADD COLUMN IF NOT EXISTS postal_code varchar(20),
    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now(),
    ADD COLUMN IF NOT EXISTS deleted_at timestamptz;

ALTER TABLE sms.academic_years
    ADD COLUMN IF NOT EXISTS status varchar(20) NOT NULL DEFAULT 'active',
    ADD COLUMN IF NOT EXISTS created_at timestamptz NOT NULL DEFAULT now(),
    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now();

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'academic_years_status_check' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.academic_years ADD CONSTRAINT academic_years_status_check
            CHECK (status IN ('planned','active','closed','archived'));
    END IF;
END $$;

ALTER TABLE sms.users
    ADD COLUMN IF NOT EXISTS primary_branch_id uuid,
    ADD COLUMN IF NOT EXISTS profile_image_url text,
    ADD COLUMN IF NOT EXISTS account_status varchar(20) NOT NULL DEFAULT 'active',
    ADD COLUMN IF NOT EXISTS deleted_at timestamptz;

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'users_account_status_check' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.users ADD CONSTRAINT users_account_status_check
            CHECK (account_status IN ('active','invited','locked','suspended','deactivated'));
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'users_primary_branch_fkey' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.users ADD CONSTRAINT users_primary_branch_fkey
            FOREIGN KEY (tenant_id, primary_branch_id) REFERENCES sms.branches(tenant_id, id);
    END IF;
END $$;

ALTER TABLE sms.platform_admins
    ADD COLUMN IF NOT EXISTS last_login_at timestamptz,
    ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now();

ALTER TABLE sms.tenant_modules
    ADD COLUMN IF NOT EXISTS config jsonb NOT NULL DEFAULT '{}'::jsonb;

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'tenant_modules_config_is_object_check' AND connamespace = 'sms'::regnamespace) THEN
        ALTER TABLE sms.tenant_modules ADD CONSTRAINT tenant_modules_config_is_object_check
            CHECK (jsonb_typeof(config) = 'object');
    END IF;
END $$;

ALTER TABLE sms.refresh_sessions
    ADD COLUMN IF NOT EXISTS device_info varchar(200),
    ADD COLUMN IF NOT EXISTS ip_address inet,
    ADD COLUMN IF NOT EXISTS user_agent text,
    ADD COLUMN IF NOT EXISTS rotated_from_id uuid;

ALTER TABLE sms.audit_logs
    ADD COLUMN IF NOT EXISTS ip_address inet,
    ADD COLUMN IF NOT EXISTS user_agent text,
    ADD COLUMN IF NOT EXISTS request_id varchar(100),
    ADD COLUMN IF NOT EXISTS before_summary jsonb,
    ADD COLUMN IF NOT EXISTS after_summary jsonb;

-- New Phase 1 security & compliance tables


CREATE TABLE IF NOT EXISTS sms.login_attempts (
	user_id UUID, 
	identifier_masked VARCHAR(160) NOT NULL, 
	ip_address INET, 
	user_agent TEXT, 
	succeeded BOOLEAN NOT NULL, 
	failure_reason VARCHAR(80), 
	attempted_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT login_attempts_pkey PRIMARY KEY (id), 
	CONSTRAINT login_attempts_user_fkey FOREIGN KEY(tenant_id, user_id) REFERENCES sms.users (tenant_id, id) ON DELETE SET NULL, 
	CONSTRAINT login_attempts_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS login_attempts_tenant_time_idx ON sms.login_attempts (tenant_id, attempted_at DESC);


CREATE TABLE IF NOT EXISTS sms.password_reset_tokens (
	user_id UUID NOT NULL, 
	token_digest BYTEA NOT NULL, 
	expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	used_at TIMESTAMP WITH TIME ZONE, 
	requested_ip INET, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	CONSTRAINT password_reset_tokens_pkey PRIMARY KEY (id), 
	CONSTRAINT password_reset_tokens_expires_after_created_check CHECK (expires_at > created_at), 
	CONSTRAINT password_reset_tokens_user_fkey FOREIGN KEY(tenant_id, user_id) REFERENCES sms.users (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT password_reset_tokens_token_digest_key UNIQUE (token_digest), 
	CONSTRAINT password_reset_tokens_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.consent_records (
	subject_user_id UUID, 
	subject_entity_type VARCHAR(40) NOT NULL, 
	subject_entity_id UUID NOT NULL, 
	consent_type VARCHAR(30) NOT NULL, 
	is_granted BOOLEAN NOT NULL, 
	granted_by_user_id UUID, 
	valid_from TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	valid_until TIMESTAMP WITH TIME ZONE, 
	document_url TEXT, 
	notes TEXT, 
	revoked_at TIMESTAMP WITH TIME ZONE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT consent_records_pkey PRIMARY KEY (id), 
	CONSTRAINT consent_records_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT consent_records_consent_type_check CHECK (consent_type IN ('medical','media','transport','sports','data_processing','ai_processing','communication')), 
	CONSTRAINT consent_records_subject_user_fkey FOREIGN KEY(tenant_id, subject_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT consent_records_granted_by_fkey FOREIGN KEY(tenant_id, granted_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT consent_records_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
CREATE INDEX IF NOT EXISTS consent_records_tenant_subject_idx ON sms.consent_records (tenant_id, subject_entity_type, subject_entity_id);


CREATE TABLE IF NOT EXISTS sms.registered_devices (
	user_id UUID NOT NULL, 
	device_identifier VARCHAR(160) NOT NULL, 
	device_name VARCHAR(120), 
	platform VARCHAR(30) NOT NULL, 
	push_token_ref TEXT, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	last_seen_at TIMESTAMP WITH TIME ZONE, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT registered_devices_pkey PRIMARY KEY (id), 
	CONSTRAINT registered_devices_tenant_device_key UNIQUE (tenant_id, device_identifier), 
	CONSTRAINT registered_devices_platform_check CHECK (platform IN ('ios','android','web','desktop','rfid_reader','biometric_terminal')), 
	CONSTRAINT registered_devices_user_fkey FOREIGN KEY(tenant_id, user_id) REFERENCES sms.users (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT registered_devices_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.data_retention_policies (
	entity_type VARCHAR(80) NOT NULL, 
	retention_days INTEGER NOT NULL, 
	action VARCHAR(20) DEFAULT 'archive' NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	updated_by_user_id UUID, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT data_retention_policies_pkey PRIMARY KEY (id), 
	CONSTRAINT data_retention_policies_tenant_entity_key UNIQUE (tenant_id, entity_type), 
	CONSTRAINT data_retention_policies_retention_days_positive_check CHECK (retention_days > 0), 
	CONSTRAINT data_retention_policies_action_check CHECK (action IN ('archive','anonymize','delete')), 
	CONSTRAINT data_retention_policies_updated_by_fkey FOREIGN KEY(tenant_id, updated_by_user_id) REFERENCES sms.users (tenant_id, id), 
	CONSTRAINT data_retention_policies_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);


CREATE TABLE IF NOT EXISTS sms.driver_access_profiles (
	user_id UUID NOT NULL, 
	license_class VARCHAR(30), 
	license_expiry TIMESTAMP WITHOUT TIME ZONE, 
	license_last4 VARCHAR(8), 
	can_update_gps BOOLEAN DEFAULT true NOT NULL, 
	can_mark_boarding BOOLEAN DEFAULT true NOT NULL, 
	is_active BOOLEAN DEFAULT true NOT NULL, 
	id UUID DEFAULT gen_random_uuid() NOT NULL, 
	tenant_id UUID NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	CONSTRAINT driver_access_profiles_pkey PRIMARY KEY (id), 
	CONSTRAINT driver_access_profiles_tenant_id_id_key UNIQUE (tenant_id, id), 
	CONSTRAINT driver_access_profiles_tenant_user_key UNIQUE (tenant_id, user_id), 
	CONSTRAINT driver_access_profiles_user_fkey FOREIGN KEY(tenant_id, user_id) REFERENCES sms.users (tenant_id, id) ON DELETE CASCADE, 
	CONSTRAINT driver_access_profiles_tenant_id_fkey FOREIGN KEY(tenant_id) REFERENCES sms.schools (id)
);
