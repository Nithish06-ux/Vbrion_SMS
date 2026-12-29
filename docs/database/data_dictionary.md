# Vbrion SMS — PostgreSQL Data Dictionary (`sms` schema)

Total tables: **102** (15 extended Phase 1 tables + 87 new normalized tables across Phases 1–5).

## Standards Applied
- UUID primary keys (`gen_random_uuid()`)
- `tenant_id` on every school-owned table with composite `(tenant_id, id)` foreign keys
- PostgreSQL Row-Level Security (`ENABLE` + `FORCE`) using `sms.current_tenant_id()`
- Monetary columns use `NUMERIC(10,2)` / `NUMERIC(12,2)` / `NUMERIC(14,2)`
- Operational timestamps use `TIMESTAMPTZ`
- Soft delete (`deleted_at`) on master/operational records; immutable history for audit logs and financial records

## Phase 1 — Existing Core (Extended)

### `sms.academic_years`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `year_name` | `VARCHAR(40)` | NO | `` |  |
| `start_date` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `` |  |
| `end_date` | `TIMESTAMP WITHOUT TIME ZONE` | NO | `` |  |
| `is_current` | `BOOLEAN` | NO | `false` |  |
| `status` | `VARCHAR(20)` | NO | `active` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id` |

**CHECK constraints:** `end_date >= start_date`; `status IN ('planned','active','closed','archived')`

### `sms.audit_logs`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `actor_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `action` | `VARCHAR(100)` | NO | `` |  |
| `entity_type` | `VARCHAR(80)` | NO | `` |  |
| `entity_id` | `UUID` | YES | `` |  |
| `metadata` | `JSONB` | NO | `'{}'::jsonb` |  |
| `ip_address` | `INET` | YES | `` |  |
| `user_agent` | `TEXT` | YES | `` |  |
| `request_id` | `VARCHAR(100)` | YES | `` |  |
| `before_summary` | `JSONB` | YES | `` |  |
| `after_summary` | `JSONB` | YES | `` |  |
| `occurred_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.users.tenant_id` |

**CHECK constraints:** `jsonb_typeof(metadata) = 'object'`

### `sms.branches`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_code` | `VARCHAR(40)` | NO | `` |  |
| `branch_name` | `VARCHAR(150)` | NO | `` |  |
| `address` | `TEXT` | YES | `` |  |
| `phone` | `VARCHAR(25)` | YES | `` |  |
| `email` | `TEXT` | YES | `` |  |
| `city` | `VARCHAR(100)` | YES | `` |  |
| `district` | `VARCHAR(100)` | YES | `` |  |
| `state` | `VARCHAR(100)` | YES | `` |  |
| `country` | `VARCHAR(100)` | YES | `` |  |
| `postal_code` | `VARCHAR(20)` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id` |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

### `sms.modules`
- **RLS**: NO (global/platform)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `module_code` | `VARCHAR(40)` | NO | `` | PK |
| `module_name` | `VARCHAR(100)` | NO | `` |  |
| `tier` | `SMALLINT` | NO | `` |  |
| `is_core` | `BOOLEAN` | YES | `` |  |

**CHECK constraints:** `tier BETWEEN 1 AND 4`

### `sms.permissions`
- **RLS**: NO (global/platform)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `permission_code` | `VARCHAR(80)` | NO | `` | PK |
| `description` | `TEXT` | NO | `` |  |

### `sms.platform_admins`
- **RLS**: NO (global/platform)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `email` | `TEXT` | NO | `` |  |
| `full_name` | `VARCHAR(160)` | NO | `` |  |
| `password_hash` | `TEXT` | NO | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `last_login_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |

**CHECK constraints:** `length(password_hash) > 0`

### `sms.refresh_sessions`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `token_digest` | `BYTEA` | NO | `` | UNIQUE |
| `device_info` | `VARCHAR(200)` | YES | `` |  |
| `ip_address` | `INET` | YES | `` |  |
| `user_agent` | `TEXT` | YES | `` |  |
| `rotated_from_id` | `UUID` | YES | `` |  |
| `issued_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `expires_at` | `TIMESTAMP WITH TIME ZONE` | NO | `` |  |
| `revoked_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.users.tenant_id` |

**CHECK constraints:** `revoked_at IS NULL OR revoked_at >= issued_at`; `expires_at > issued_at`

### `sms.role_permissions`
- **RLS**: NO (global/platform)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `role_code` | `VARCHAR(40)` | NO | `` | PK, FK → `sms.roles.role_code` |
| `permission_code` | `VARCHAR(80)` | NO | `` | PK, FK → `sms.permissions.permission_code` |

### `sms.roles`
- **RLS**: NO (global/platform)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `role_code` | `VARCHAR(40)` | NO | `` | PK |
| `role_name` | `VARCHAR(80)` | NO | `` | UNIQUE |
| `description` | `TEXT` | NO | `` |  |

### `sms.school_settings`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `tenant_id` | `UUID` | NO | `` | PK, FK → `sms.schools.id` |
| `time_zone` | `TEXT` | NO | `Asia/Kolkata` |  |
| `preferred_language` | `VARCHAR(12)` | NO | `en` |  |
| `currency_code` | `CHAR(3)` | NO | `INR` |  |
| `contact_email` | `TEXT` | YES | `` |  |
| `contact_phone` | `TEXT` | YES | `` |  |
| `address` | `TEXT` | YES | `` |  |
| `settings` | `JSONB` | NO | `'{}'::jsonb` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `jsonb_typeof(settings) = 'object'`

### `sms.schools`
- **RLS**: NO (global/platform)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `school_code` | `VARCHAR(40)` | NO | `` | UNIQUE |
| `display_name` | `VARCHAR(200)` | NO | `` |  |
| `education_board` | `VARCHAR(30)` | NO | `OTHER` |  |
| `status` | `VARCHAR(20)` | NO | `active` |  |
| `registration_number` | `VARCHAR(100)` | YES | `` |  |
| `affiliation_number` | `VARCHAR(100)` | YES | `` |  |
| `school_type` | `VARCHAR(50)` | YES | `` |  |
| `establishment_year` | `SMALLINT` | YES | `` |  |
| `website` | `TEXT` | YES | `` |  |
| `city` | `VARCHAR(100)` | YES | `` |  |
| `district` | `VARCHAR(100)` | YES | `` |  |
| `state` | `VARCHAR(100)` | YES | `` |  |
| `country` | `VARCHAR(100)` | NO | `India` |  |
| `postal_code` | `VARCHAR(20)` | YES | `` |  |
| `principal_name` | `VARCHAR(160)` | YES | `` |  |
| `principal_email` | `TEXT` | YES | `` |  |
| `principal_phone` | `VARCHAR(25)` | YES | `` |  |
| `logo_url` | `TEXT` | YES | `` |  |
| `subscription_plan` | `VARCHAR(40)` | NO | `standard` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `school_code ~ '^[a-z0-9][a-z0-9_-]*$'`; `education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')`; `establishment_year IS NULL OR (establishment_year BETWEEN 1800 AND 2100)`; `status IN ('active','suspended','inactive')`

### `sms.tenant_modules`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `tenant_id` | `UUID` | NO | `` | PK, FK → `sms.schools.id` |
| `module_code` | `VARCHAR(40)` | NO | `` | PK, FK → `sms.modules.module_code` |
| `is_enabled` | `BOOLEAN` | NO | `false` |  |
| `config` | `JSONB` | NO | `'{}'::jsonb` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `jsonb_typeof(config) = 'object'`

### `sms.user_branches`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `tenant_id` | `UUID` | NO | `` | PK, FK → `sms.users.tenant_id`, FK → `sms.branches.tenant_id` |
| `user_id` | `UUID` | NO | `` | PK, FK → `sms.users.id` |
| `branch_id` | `UUID` | NO | `` | PK, FK → `sms.branches.id` |

### `sms.user_roles`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `tenant_id` | `UUID` | NO | `` | PK, FK → `sms.users.tenant_id` |
| `user_id` | `UUID` | NO | `` | PK, FK → `sms.users.id` |
| `role_code` | `VARCHAR(40)` | NO | `` | PK, FK → `sms.roles.role_code` |
| `assigned_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

### `sms.users`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `primary_branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `full_name` | `VARCHAR(160)` | NO | `` |  |
| `email` | `TEXT` | YES | `` |  |
| `phone` | `VARCHAR(25)` | YES | `` |  |
| `password_hash` | `TEXT` | NO | `` |  |
| `profile_image_url` | `TEXT` | YES | `` |  |
| `preferred_language` | `VARCHAR(12)` | NO | `en` |  |
| `account_status` | `VARCHAR(20)` | NO | `active` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `last_login_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.branches.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `email IS NOT NULL OR phone IS NOT NULL`; `account_status IN ('active','invited','locked','suspended','deactivated')`; `phone IS NULL OR length(btrim(phone)) > 0`; `email IS NULL OR length(btrim(email)) > 0`; `length(password_hash) > 0`

## Phase 1 — Security & Compliance (New)

### `sms.login_attempts`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `identifier_masked` | `VARCHAR(160)` | NO | `` |  |
| `ip_address` | `INET` | YES | `` |  |
| `user_agent` | `TEXT` | YES | `` |  |
| `succeeded` | `BOOLEAN` | NO | `` |  |
| `failure_reason` | `VARCHAR(80)` | YES | `` |  |
| `attempted_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.users.tenant_id` |

### `sms.password_reset_tokens`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `token_digest` | `BYTEA` | NO | `` | UNIQUE |
| `expires_at` | `TIMESTAMP WITH TIME ZONE` | NO | `` |  |
| `used_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `requested_ip` | `INET` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.schools.id` |

**CHECK constraints:** `expires_at > created_at`

### `sms.consent_records`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `subject_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `subject_entity_type` | `VARCHAR(40)` | NO | `` |  |
| `subject_entity_id` | `UUID` | NO | `` |  |
| `consent_type` | `VARCHAR(30)` | NO | `` |  |
| `is_granted` | `BOOLEAN` | NO | `` |  |
| `granted_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `valid_from` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `valid_until` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `document_url` | `TEXT` | YES | `` |  |
| `notes` | `TEXT` | YES | `` |  |
| `revoked_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `consent_type IN ('medical','media','transport','sports','data_processing','ai_processing','communication')`

### `sms.registered_devices`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `device_identifier` | `VARCHAR(160)` | NO | `` |  |
| `device_name` | `VARCHAR(120)` | YES | `` |  |
| `platform` | `VARCHAR(30)` | NO | `` |  |
| `push_token_ref` | `TEXT` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `last_seen_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `platform IN ('ios','android','web','desktop','rfid_reader','biometric_terminal')`

### `sms.data_retention_policies`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `entity_type` | `VARCHAR(80)` | NO | `` |  |
| `retention_days` | `INTEGER` | NO | `` |  |
| `action` | `VARCHAR(20)` | NO | `archive` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `updated_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.users.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `action IN ('archive','anonymize','delete')`; `retention_days > 0`

### `sms.driver_access_profiles`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `license_class` | `VARCHAR(30)` | YES | `` |  |
| `license_expiry` | `TIMESTAMP WITHOUT TIME ZONE` | YES | `` |  |
| `license_last4` | `VARCHAR(8)` | YES | `` |  |
| `can_update_gps` | `BOOLEAN` | NO | `true` |  |
| `can_mark_boarding` | `BOOLEAN` | NO | `true` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.users.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

## Phase 2 — People, Academics, Timetable & Attendance

### `sms.departments`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `dept_code` | `VARCHAR(30)` | NO | `` |  |
| `dept_name` | `VARCHAR(120)` | NO | `` |  |
| `description` | `TEXT` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

### `sms.employees`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `department_id` | `UUID` | YES | `` | FK → `sms.departments.id` |
| `employee_code` | `VARCHAR(40)` | NO | `` |  |
| `designation` | `VARCHAR(100)` | NO | `` |  |
| `first_name` | `VARCHAR(80)` | NO | `` |  |
| `last_name` | `VARCHAR(80)` | YES | `` |  |
| `date_of_birth` | `DATE` | YES | `` |  |
| `gender` | `VARCHAR(20)` | YES | `` |  |
| `email` | `TEXT` | YES | `` |  |
| `phone` | `VARCHAR(25)` | YES | `` |  |
| `address` | `TEXT` | YES | `` |  |
| `qualifications` | `TEXT` | YES | `` |  |
| `joining_date` | `DATE` | NO | `` |  |
| `employment_type` | `VARCHAR(20)` | NO | `full_time` |  |
| `employment_status` | `VARCHAR(20)` | NO | `active` |  |
| `photo_url` | `TEXT` | YES | `` |  |
| `emergency_contact_name` | `VARCHAR(120)` | YES | `` |  |
| `emergency_contact_phone` | `VARCHAR(25)` | YES | `` |  |
| `document_refs` | `JSONB` | NO | `'[]'::jsonb` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.departments.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `employment_type IN ('full_time','part_time','contract','visiting','probation')`; `jsonb_typeof(document_refs) = 'array'`; `employment_status IN ('active','on_leave','suspended','resigned','terminated','retired')`

### `sms.teachers`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `employee_id` | `UUID` | NO | `` | FK → `sms.employees.id` |
| `specialization` | `VARCHAR(160)` | YES | `` |  |
| `experience_years` | `NUMERIC(4, 1)` | NO | `0` |  |
| `max_weekly_periods` | `SMALLINT` | NO | `30` |  |
| `is_class_advisor_eligible` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.employees.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `experience_years >= 0`; `max_weekly_periods > 0`

### `sms.academic_terms`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `term_code` | `VARCHAR(30)` | NO | `` |  |
| `term_name` | `VARCHAR(80)` | NO | `` |  |
| `term_order` | `SMALLINT` | NO | `1` |  |
| `start_date` | `DATE` | NO | `` |  |
| `end_date` | `DATE` | NO | `` |  |
| `is_current` | `BOOLEAN` | NO | `false` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.academic_years.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `term_order > 0`; `end_date >= start_date`

### `sms.classrooms`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | NO | `` | FK → `sms.branches.id` |
| `room_code` | `VARCHAR(30)` | NO | `` |  |
| `room_name` | `VARCHAR(100)` | NO | `` |  |
| `building` | `VARCHAR(80)` | YES | `` |  |
| `floor` | `VARCHAR(20)` | YES | `` |  |
| `capacity` | `INTEGER` | NO | `40` |  |
| `room_type` | `VARCHAR(30)` | NO | `classroom` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `room_type IN ('classroom','lab','auditorium','library','sports','computer_lab','seminar')`; `capacity > 0`

### `sms.classes`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `class_code` | `VARCHAR(30)` | NO | `` |  |
| `class_name` | `VARCHAR(80)` | NO | `` |  |
| `grade_level` | `SMALLINT` | NO | `` |  |
| `education_board` | `VARCHAR(30)` | NO | `OTHER` |  |
| `capacity` | `INTEGER` | YES | `` |  |
| `description` | `TEXT` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')`; `capacity IS NULL OR capacity > 0`

### `sms.sections`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `class_id` | `UUID` | NO | `` | FK → `sms.classes.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `section_name` | `VARCHAR(20)` | NO | `` |  |
| `classroom_id` | `UUID` | YES | `` | FK → `sms.classrooms.id` |
| `class_teacher_id` | `UUID` | YES | `` | FK → `sms.teachers.id` |
| `max_capacity` | `INTEGER` | NO | `40` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.classrooms.tenant_id`, FK → `sms.schools.id`, FK → `sms.teachers.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.classes.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `max_capacity > 0`

### `sms.subjects`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `department_id` | `UUID` | YES | `` | FK → `sms.departments.id` |
| `subject_code` | `VARCHAR(30)` | NO | `` |  |
| `subject_name` | `VARCHAR(120)` | NO | `` |  |
| `education_board` | `VARCHAR(30)` | NO | `OTHER` |  |
| `subject_type` | `VARCHAR(30)` | NO | `core` |  |
| `credits` | `NUMERIC(4, 2)` | NO | `0` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.departments.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `credits >= 0`; `subject_type IN ('core','elective','co_curricular','language','lab','practical')`; `education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')`

### `sms.class_curriculum`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `class_id` | `UUID` | NO | `` | FK → `sms.classes.id` |
| `subject_id` | `UUID` | NO | `` | FK → `sms.subjects.id` |
| `education_board` | `VARCHAR(30)` | NO | `OTHER` |  |
| `syllabus_code` | `VARCHAR(60)` | YES | `` |  |
| `periods_per_week` | `SMALLINT` | NO | `5` |  |
| `max_marks` | `NUMERIC(6, 2)` | NO | `100` |  |
| `pass_marks` | `NUMERIC(6, 2)` | NO | `35` |  |
| `is_mandatory` | `BOOLEAN` | NO | `true` |  |
| `metadata` | `JSONB` | NO | `'{}'::jsonb` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.academic_years.tenant_id`, FK → `sms.subjects.tenant_id`, FK → `sms.schools.id`, FK → `sms.classes.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `max_marks >= pass_marks AND pass_marks >= 0`

### `sms.teacher_assignments`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `teacher_id` | `UUID` | NO | `` | FK → `sms.teachers.id` |
| `section_id` | `UUID` | NO | `` | FK → `sms.sections.id` |
| `subject_id` | `UUID` | NO | `` | FK → `sms.subjects.id` |
| `is_class_advisor` | `BOOLEAN` | NO | `false` |  |
| `assigned_from` | `DATE` | NO | `CURRENT_DATE` |  |
| `assigned_to` | `DATE` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.sections.tenant_id`, FK → `sms.teachers.tenant_id`, FK → `sms.subjects.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

### `sms.lesson_plans`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `term_id` | `UUID` | YES | `` | FK → `sms.academic_terms.id` |
| `section_id` | `UUID` | NO | `` | FK → `sms.sections.id` |
| `subject_id` | `UUID` | NO | `` | FK → `sms.subjects.id` |
| `teacher_id` | `UUID` | NO | `` | FK → `sms.teachers.id` |
| `unit_title` | `VARCHAR(160)` | NO | `` |  |
| `topic_title` | `VARCHAR(200)` | NO | `` |  |
| `learning_objectives` | `TEXT` | YES | `` |  |
| `planned_date` | `DATE` | YES | `` |  |
| `completed_date` | `DATE` | YES | `` |  |
| `completion_pct` | `NUMERIC(5, 2)` | NO | `0` |  |
| `status` | `VARCHAR(20)` | NO | `planned` |  |
| `resource_refs` | `JSONB` | NO | `'[]'::jsonb` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.teachers.tenant_id`, FK → `sms.sections.tenant_id`, FK → `sms.academic_terms.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.subjects.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `completion_pct BETWEEN 0 AND 100`; `status IN ('planned','in_progress','completed','deferred')`

### `sms.students`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `admission_number` | `VARCHAR(50)` | NO | `` |  |
| `roll_number` | `VARCHAR(30)` | YES | `` |  |
| `first_name` | `VARCHAR(80)` | NO | `` |  |
| `last_name` | `VARCHAR(80)` | YES | `` |  |
| `date_of_birth` | `DATE` | NO | `` |  |
| `gender` | `VARCHAR(20)` | YES | `` |  |
| `blood_group` | `VARCHAR(10)` | YES | `` |  |
| `nationality` | `VARCHAR(80)` | YES | `` |  |
| `photo_url` | `TEXT` | YES | `` |  |
| `email` | `TEXT` | YES | `` |  |
| `phone` | `VARCHAR(25)` | YES | `` |  |
| `address` | `TEXT` | YES | `` |  |
| `city` | `VARCHAR(100)` | YES | `` |  |
| `state` | `VARCHAR(100)` | YES | `` |  |
| `postal_code` | `VARCHAR(20)` | YES | `` |  |
| `admission_date` | `DATE` | NO | `CURRENT_DATE` |  |
| `current_academic_year_id` | `UUID` | YES | `` | FK → `sms.academic_years.id` |
| `current_section_id` | `UUID` | YES | `` | FK → `sms.sections.id` |
| `previous_school_name` | `VARCHAR(200)` | YES | `` |  |
| `previous_school_board` | `VARCHAR(30)` | YES | `` |  |
| `previous_school_tc_ref` | `TEXT` | YES | `` |  |
| `emergency_contact_name` | `VARCHAR(120)` | YES | `` |  |
| `emergency_contact_phone` | `VARCHAR(25)` | YES | `` |  |
| `emergency_contact_relation` | `VARCHAR(40)` | YES | `` |  |
| `medical_summary` | `TEXT` | YES | `` |  |
| `allergies` | `TEXT` | YES | `` |  |
| `enrollment_status` | `VARCHAR(20)` | NO | `active` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.sections.tenant_id`, FK → `sms.branches.tenant_id`, FK → `sms.schools.id`, FK → `sms.academic_years.tenant_id`, FK → `sms.users.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `enrollment_status IN ('active','promoted','transferred','graduated','withdrawn','alumni','suspended')`

### `sms.student_enrollments`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `class_id` | `UUID` | NO | `` | FK → `sms.classes.id` |
| `section_id` | `UUID` | NO | `` | FK → `sms.sections.id` |
| `roll_number` | `VARCHAR(30)` | YES | `` |  |
| `enrollment_date` | `DATE` | NO | `CURRENT_DATE` |  |
| `exit_date` | `DATE` | YES | `` |  |
| `outcome` | `VARCHAR(20)` | NO | `enrolled` |  |
| `remarks` | `TEXT` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.classes.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.sections.tenant_id`, FK → `sms.students.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `outcome IN ('enrolled','promoted','retained','transferred','graduated','withdrawn')`

### `sms.student_transfers_alumni`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `record_type` | `VARCHAR(20)` | NO | `` |  |
| `effective_date` | `DATE` | NO | `` |  |
| `destination_school` | `VARCHAR(200)` | YES | `` |  |
| `tc_number` | `VARCHAR(60)` | YES | `` |  |
| `reason` | `TEXT` | YES | `` |  |
| `alumni_email` | `TEXT` | YES | `` |  |
| `alumni_phone` | `VARCHAR(25)` | YES | `` |  |
| `current_institution` | `VARCHAR(200)` | YES | `` |  |
| `approved_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `document_url` | `TEXT` | YES | `` |  |
| `remarks` | `TEXT` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.students.tenant_id`, FK → `sms.users.tenant_id` |

**CHECK constraints:** `record_type IN ('transfer_out','graduation','alumni','withdrawal')`

### `sms.parents`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `full_name` | `VARCHAR(160)` | NO | `` |  |
| `relationship_default` | `VARCHAR(40)` | NO | `guardian` |  |
| `phone` | `VARCHAR(25)` | NO | `` |  |
| `email` | `TEXT` | YES | `` |  |
| `occupation` | `VARCHAR(100)` | YES | `` |  |
| `address` | `TEXT` | YES | `` |  |
| `emergency_contact_phone` | `VARCHAR(25)` | YES | `` |  |
| `communication_channel` | `VARCHAR(20)` | NO | `in_app` |  |
| `preferred_language` | `VARCHAR(12)` | NO | `en` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `communication_channel IN ('email','sms','whatsapp','push','in_app')`

### `sms.student_guardians`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `tenant_id` | `UUID` | NO | `` | PK, FK → `sms.parents.tenant_id`, FK → `sms.students.tenant_id` |
| `student_id` | `UUID` | NO | `` | PK, FK → `sms.students.id` |
| `parent_id` | `UUID` | NO | `` | PK, FK → `sms.parents.id` |
| `relationship` | `VARCHAR(40)` | NO | `` |  |
| `is_primary_contact` | `BOOLEAN` | NO | `false` |  |
| `is_emergency_contact` | `BOOLEAN` | NO | `true` |  |
| `is_fee_payer` | `BOOLEAN` | NO | `false` |  |
| `is_pickup_authorized` | `BOOLEAN` | NO | `true` |  |
| `pickup_notes` | `TEXT` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

### `sms.admissions`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `application_number` | `VARCHAR(50)` | NO | `` |  |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `applied_class_id` | `UUID` | NO | `` | FK → `sms.classes.id` |
| `applicant_first_name` | `VARCHAR(80)` | NO | `` |  |
| `applicant_last_name` | `VARCHAR(80)` | YES | `` |  |
| `date_of_birth` | `DATE` | NO | `` |  |
| `gender` | `VARCHAR(20)` | YES | `` |  |
| `parent_name` | `VARCHAR(160)` | NO | `` |  |
| `parent_phone` | `VARCHAR(25)` | NO | `` |  |
| `parent_email` | `TEXT` | YES | `` |  |
| `previous_school_name` | `VARCHAR(200)` | YES | `` |  |
| `previous_academic_records` | `JSONB` | NO | `'{}'::jsonb` |  |
| `required_documents` | `JSONB` | NO | `'[]'::jsonb` |  |
| `application_status` | `VARCHAR(30)` | NO | `submitted` |  |
| `verification_status` | `VARCHAR(20)` | NO | `pending` |  |
| `admission_fee_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `admission_fee_paid` | `BOOLEAN` | NO | `false` |  |
| `interview_scheduled_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `interview_notes` | `TEXT` | YES | `` |  |
| `approved_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `approved_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `converted_student_id` | `UUID` | YES | `` | FK → `sms.students.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.students.tenant_id`, FK → `sms.branches.tenant_id`, FK → `sms.classes.tenant_id`, FK → `sms.schools.id`, FK → `sms.academic_years.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `application_status IN ('draft','submitted','under_review','interview_scheduled','waitlisted','approved','rejected','enrolled','withdrawn')`; `admission_fee_amount >= 0`; `verification_status IN ('pending','partial','verified','rejected')`

### `sms.timetable_slots`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `section_id` | `UUID` | NO | `` | FK → `sms.sections.id` |
| `subject_id` | `UUID` | NO | `` | FK → `sms.subjects.id` |
| `teacher_id` | `UUID` | NO | `` | FK → `sms.teachers.id` |
| `classroom_id` | `UUID` | YES | `` | FK → `sms.classrooms.id` |
| `day_of_week` | `SMALLINT` | NO | `` |  |
| `period_number` | `SMALLINT` | NO | `` |  |
| `start_time` | `TIME WITHOUT TIME ZONE` | NO | `` |  |
| `end_time` | `TIME WITHOUT TIME ZONE` | NO | `` |  |
| `schedule_status` | `VARCHAR(20)` | NO | `active` |  |
| `effective_from` | `DATE` | YES | `` |  |
| `effective_to` | `DATE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.subjects.tenant_id`, FK → `sms.teachers.tenant_id`, FK → `sms.sections.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.schools.id`, FK → `sms.classrooms.tenant_id`, FK → `sms.branches.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `day_of_week BETWEEN 1 AND 7`; `end_time > start_time`; `period_number > 0`; `schedule_status IN ('active','substituted','cancelled')`

### `sms.timetable_substitutions`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `timetable_slot_id` | `UUID` | NO | `` | FK → `sms.timetable_slots.id` |
| `substitution_date` | `DATE` | NO | `` |  |
| `original_teacher_id` | `UUID` | NO | `` | FK → `sms.teachers.id` |
| `substitute_teacher_id` | `UUID` | NO | `` | FK → `sms.teachers.id` |
| `reason` | `TEXT` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `pending` |  |
| `approved_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.teachers.tenant_id`, FK → `sms.teachers.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.timetable_slots.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `substitute_teacher_id <> original_teacher_id`; `status IN ('pending','approved','completed','cancelled')`

### `sms.student_attendance`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `section_id` | `UUID` | NO | `` | FK → `sms.sections.id` |
| `timetable_slot_id` | `UUID` | YES | `` | FK → `sms.timetable_slots.id` |
| `attendance_date` | `DATE` | NO | `` |  |
| `period_number` | `SMALLINT` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `` |  |
| `check_in_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `check_out_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `absence_reason` | `TEXT` | YES | `` |  |
| `recorded_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `source` | `VARCHAR(20)` | NO | `manual` |  |
| `notification_status` | `VARCHAR(20)` | NO | `not_required` |  |
| `correction_reason` | `TEXT` | YES | `` |  |
| `corrected_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `corrected_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.timetable_slots.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.schools.id`, FK → `sms.users.tenant_id`, FK → `sms.sections.tenant_id`, FK → `sms.students.tenant_id`, FK → `sms.users.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `source IN ('manual','qr','rfid','biometric')`; `status IN ('present','absent','late','half_day','excused')`; `notification_status IN ('pending','sent','failed','not_required')`

### `sms.attendance_corrections`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `subject_type` | `VARCHAR(20)` | NO | `` |  |
| `student_attendance_id` | `UUID` | YES | `` | FK → `sms.student_attendance.id` |
| `employee_attendance_id` | `UUID` | YES | `` |  |
| `old_status` | `VARCHAR(20)` | NO | `` |  |
| `new_status` | `VARCHAR(20)` | NO | `` |  |
| `reason` | `TEXT` | NO | `` |  |
| `corrected_by_user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `corrected_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.student_attendance.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id` |

**CHECK constraints:** `subject_type IN ('student','employee')`

## Phase 3 — HR, Payroll, Exams & Fees/Ledger

### `sms.work_shifts`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `shift_code` | `VARCHAR(30)` | NO | `` |  |
| `shift_name` | `VARCHAR(100)` | NO | `` |  |
| `start_time` | `TIME WITHOUT TIME ZONE` | NO | `` |  |
| `end_time` | `TIME WITHOUT TIME ZONE` | NO | `` |  |
| `grace_minutes` | `SMALLINT` | NO | `15` |  |
| `working_days` | `SMALLINT[]` | NO | `ARRAY[1,2,3,4,5,6]::smallint[]` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.branches.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `grace_minutes >= 0`

### `sms.employee_shift_assignments`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `employee_id` | `UUID` | NO | `` | FK → `sms.employees.id` |
| `shift_id` | `UUID` | NO | `` | FK → `sms.work_shifts.id` |
| `effective_from` | `DATE` | NO | `` |  |
| `effective_to` | `DATE` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.employees.tenant_id`, FK → `sms.schools.id`, FK → `sms.work_shifts.tenant_id` |

### `sms.employee_attendance`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `employee_id` | `UUID` | NO | `` | FK → `sms.employees.id` |
| `attendance_date` | `DATE` | NO | `` |  |
| `shift_id` | `UUID` | YES | `` | FK → `sms.work_shifts.id` |
| `status` | `VARCHAR(20)` | NO | `` |  |
| `check_in_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `check_out_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `source` | `VARCHAR(20)` | NO | `manual` |  |
| `absence_reason` | `TEXT` | YES | `` |  |
| `recorded_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `correction_reason` | `TEXT` | YES | `` |  |
| `corrected_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `corrected_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.employees.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.work_shifts.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `source IN ('manual','qr','rfid','biometric')`; `status IN ('present','absent','late','half_day','on_leave','holiday','weekend')`

### `sms.leave_types`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `leave_code` | `VARCHAR(30)` | NO | `` |  |
| `leave_name` | `VARCHAR(100)` | NO | `` |  |
| `annual_quota` | `NUMERIC(5, 2)` | NO | `0` |  |
| `is_paid` | `BOOLEAN` | NO | `true` |  |
| `carry_forward_allowed` | `BOOLEAN` | NO | `false` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id` |

**CHECK constraints:** `annual_quota >= 0`

### `sms.leave_balances`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `employee_id` | `UUID` | NO | `` | FK → `sms.employees.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `leave_type_id` | `UUID` | NO | `` | FK → `sms.leave_types.id` |
| `allocated_days` | `NUMERIC(5, 2)` | NO | `0` |  |
| `used_days` | `NUMERIC(5, 2)` | NO | `0` |  |
| `pending_days` | `NUMERIC(5, 2)` | NO | `0` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.leave_types.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.schools.id`, FK → `sms.employees.tenant_id` |

**CHECK constraints:** `allocated_days >= 0 AND used_days >= 0 AND pending_days >= 0`

### `sms.leave_requests`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `employee_id` | `UUID` | NO | `` | FK → `sms.employees.id` |
| `leave_type_id` | `UUID` | NO | `` | FK → `sms.leave_types.id` |
| `start_date` | `DATE` | NO | `` |  |
| `end_date` | `DATE` | NO | `` |  |
| `total_days` | `NUMERIC(5, 2)` | NO | `` |  |
| `reason` | `TEXT` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `pending` |  |
| `reviewed_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `reviewed_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `review_notes` | `TEXT` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.leave_types.tenant_id`, FK → `sms.employees.tenant_id`, FK → `sms.users.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `total_days > 0`; `end_date >= start_date`; `status IN ('pending','approved','rejected','cancelled')`

### `sms.salary_components`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `component_code` | `VARCHAR(30)` | NO | `` |  |
| `component_name` | `VARCHAR(120)` | NO | `` |  |
| `component_type` | `VARCHAR(20)` | NO | `` |  |
| `calculation_type` | `VARCHAR(25)` | NO | `fixed` |  |
| `is_taxable` | `BOOLEAN` | NO | `true` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id` |

**CHECK constraints:** `component_type IN ('earning','deduction')`; `calculation_type IN ('fixed','percent_of_basic')`

### `sms.employee_salary_structures`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `employee_id` | `UUID` | NO | `` | FK → `sms.employees.id` |
| `effective_from` | `DATE` | NO | `` |  |
| `effective_to` | `DATE` | YES | `` |  |
| `basic_salary` | `NUMERIC(12, 2)` | NO | `` |  |
| `currency_code` | `CHAR(3)` | NO | `INR` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.employees.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `basic_salary >= 0`

### `sms.employee_salary_items`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `salary_structure_id` | `UUID` | NO | `` | FK → `sms.employee_salary_structures.id` |
| `salary_component_id` | `UUID` | NO | `` | FK → `sms.salary_components.id` |
| `amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `percentage` | `NUMERIC(6, 2)` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.employee_salary_structures.tenant_id`, FK → `sms.salary_components.tenant_id`, FK → `sms.schools.id` |

**CHECK constraints:** `amount >= 0`

### `sms.payroll_runs`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `payroll_month` | `DATE` | NO | `` |  |
| `status` | `VARCHAR(20)` | NO | `draft` |  |
| `total_gross` | `NUMERIC(14, 2)` | NO | `0` |  |
| `total_deductions` | `NUMERIC(14, 2)` | NO | `0` |  |
| `total_net` | `NUMERIC(14, 2)` | NO | `0` |  |
| `processed_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `approved_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `approved_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.users.tenant_id`, FK → `sms.branches.tenant_id`, FK → `sms.users.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `total_gross >= 0 AND total_deductions >= 0 AND total_net >= 0`; `status IN ('draft','processing','approved','paid','cancelled')`

### `sms.payslips`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `payroll_run_id` | `UUID` | NO | `` | FK → `sms.payroll_runs.id` |
| `employee_id` | `UUID` | NO | `` | FK → `sms.employees.id` |
| `payslip_number` | `VARCHAR(60)` | NO | `` |  |
| `working_days` | `NUMERIC(5, 2)` | NO | `0` |  |
| `paid_days` | `NUMERIC(5, 2)` | NO | `0` |  |
| `gross_earnings` | `NUMERIC(12, 2)` | NO | `` |  |
| `total_deductions` | `NUMERIC(12, 2)` | NO | `0` |  |
| `net_salary` | `NUMERIC(12, 2)` | NO | `` |  |
| `breakdown` | `JSONB` | NO | `'{}'::jsonb` |  |
| `payment_status` | `VARCHAR(20)` | NO | `pending` |  |
| `paid_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `payment_reference` | `VARCHAR(120)` | YES | `` |  |
| `document_url` | `TEXT` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.employees.tenant_id`, FK → `sms.payroll_runs.tenant_id`, FK → `sms.schools.id` |

**CHECK constraints:** `gross_earnings >= 0 AND total_deductions >= 0 AND net_salary >= 0`; `payment_status IN ('pending','paid','hold')`

### `sms.grading_scales`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `education_board` | `VARCHAR(30)` | NO | `OTHER` |  |
| `scale_name` | `VARCHAR(80)` | NO | `` |  |
| `min_pct` | `NUMERIC(5, 2)` | NO | `` |  |
| `max_pct` | `NUMERIC(5, 2)` | NO | `` |  |
| `grade_label` | `VARCHAR(16)` | NO | `` |  |
| `grade_point` | `NUMERIC(4, 2)` | YES | `` |  |
| `is_pass` | `BOOLEAN` | NO | `true` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id` |

**CHECK constraints:** `max_pct >= min_pct AND min_pct >= 0 AND max_pct <= 100`; `education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')`

### `sms.exams`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `term_id` | `UUID` | YES | `` | FK → `sms.academic_terms.id` |
| `exam_code` | `VARCHAR(40)` | NO | `` |  |
| `exam_name` | `VARCHAR(120)` | NO | `` |  |
| `exam_type` | `VARCHAR(30)` | NO | `` |  |
| `start_date` | `DATE` | YES | `` |  |
| `end_date` | `DATE` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `draft` |  |
| `approved_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `approved_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `published_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.academic_terms.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.schools.id`, FK → `sms.users.tenant_id`, FK → `sms.branches.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `exam_type IN ('unit_test','midterm','final','practical','internal','board_mock','ib_assessment','cambridge_checkpoint')`; `status IN ('draft','scheduled','ongoing','evaluation','approved','published')`

### `sms.exam_schedules`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `exam_id` | `UUID` | NO | `` | FK → `sms.exams.id` |
| `class_id` | `UUID` | NO | `` | FK → `sms.classes.id` |
| `section_id` | `UUID` | YES | `` | FK → `sms.sections.id` |
| `subject_id` | `UUID` | NO | `` | FK → `sms.subjects.id` |
| `classroom_id` | `UUID` | YES | `` | FK → `sms.classrooms.id` |
| `exam_date` | `DATE` | NO | `` |  |
| `start_time` | `TIME WITHOUT TIME ZONE` | YES | `` |  |
| `end_time` | `TIME WITHOUT TIME ZONE` | YES | `` |  |
| `max_marks` | `NUMERIC(6, 2)` | NO | `` |  |
| `pass_marks` | `NUMERIC(6, 2)` | NO | `` |  |
| `weightage_pct` | `NUMERIC(5, 2)` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.classrooms.tenant_id`, FK → `sms.sections.tenant_id`, FK → `sms.classes.tenant_id`, FK → `sms.subjects.tenant_id`, FK → `sms.exams.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `max_marks > 0 AND pass_marks >= 0 AND pass_marks <= max_marks`

### `sms.exam_results`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `exam_schedule_id` | `UUID` | NO | `` | FK → `sms.exam_schedules.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `marks_obtained` | `NUMERIC(6, 2)` | YES | `` |  |
| `is_absent` | `BOOLEAN` | NO | `false` |  |
| `grade_label` | `VARCHAR(16)` | YES | `` |  |
| `grade_point` | `NUMERIC(4, 2)` | YES | `` |  |
| `result_status` | `VARCHAR(20)` | NO | `pending` |  |
| `teacher_remarks` | `TEXT` | YES | `` |  |
| `approval_status` | `VARCHAR(20)` | NO | `draft` |  |
| `entered_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `approved_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `approved_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `revision_number` | `INTEGER` | NO | `1` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.exam_schedules.tenant_id`, FK → `sms.students.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `result_status IN ('pass','fail','absent','withheld','pending')`; `marks_obtained IS NULL OR marks_obtained >= 0`; `approval_status IN ('draft','submitted','approved','published')`

### `sms.exam_result_revisions`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `exam_result_id` | `UUID` | NO | `` | FK → `sms.exam_results.id` |
| `revision_number` | `INTEGER` | NO | `` |  |
| `old_marks` | `NUMERIC(6, 2)` | YES | `` |  |
| `new_marks` | `NUMERIC(6, 2)` | YES | `` |  |
| `old_grade` | `VARCHAR(16)` | YES | `` |  |
| `new_grade` | `VARCHAR(16)` | YES | `` |  |
| `reason` | `TEXT` | NO | `` |  |
| `revised_by_user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `revised_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.users.tenant_id`, FK → `sms.exam_results.tenant_id` |

### `sms.report_cards`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `exam_id` | `UUID` | NO | `` | FK → `sms.exams.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `section_id` | `UUID` | NO | `` | FK → `sms.sections.id` |
| `total_marks` | `NUMERIC(8, 2)` | NO | `0` |  |
| `max_total_marks` | `NUMERIC(8, 2)` | NO | `0` |  |
| `percentage` | `NUMERIC(5, 2)` | YES | `` |  |
| `overall_grade` | `VARCHAR(16)` | YES | `` |  |
| `rank_in_section` | `INTEGER` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `draft` |  |
| `published_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `published_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `document_url` | `TEXT` | YES | `` |  |
| `revision_number` | `INTEGER` | NO | `1` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.sections.tenant_id`, FK → `sms.students.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.exams.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `status IN ('draft','approved','published','superseded')`

### `sms.fee_categories`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `category_code` | `VARCHAR(30)` | NO | `` |  |
| `category_name` | `VARCHAR(120)` | NO | `` |  |
| `description` | `TEXT` | YES | `` |  |
| `is_taxable` | `BOOLEAN` | NO | `false` |  |
| `tax_rate_pct` | `NUMERIC(5, 2)` | NO | `0` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id` |

**CHECK constraints:** `tax_rate_pct BETWEEN 0 AND 100`

### `sms.fee_structures`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `class_id` | `UUID` | YES | `` | FK → `sms.classes.id` |
| `fee_category_id` | `UUID` | NO | `` | FK → `sms.fee_categories.id` |
| `structure_name` | `VARCHAR(140)` | NO | `` |  |
| `amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `frequency` | `VARCHAR(20)` | NO | `term` |  |
| `due_day` | `SMALLINT` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.classes.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.schools.id`, FK → `sms.fee_categories.tenant_id`, FK → `sms.branches.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `amount >= 0`; `frequency IN ('one_time','monthly','quarterly','term','annual')`

### `sms.student_fee_assignments`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `fee_structure_id` | `UUID` | NO | `` | FK → `sms.fee_structures.id` |
| `base_amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `discount_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `concession_reason` | `TEXT` | YES | `` |  |
| `net_amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `status` | `VARCHAR(20)` | NO | `active` |  |
| `assigned_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.students.tenant_id`, FK → `sms.fee_structures.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.users.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `base_amount >= 0 AND discount_amount >= 0 AND net_amount >= 0`; `status IN ('active','waived','cancelled')`

### `sms.fee_invoices`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `invoice_number` | `VARCHAR(60)` | NO | `` |  |
| `issue_date` | `DATE` | NO | `CURRENT_DATE` |  |
| `due_date` | `DATE` | NO | `` |  |
| `subtotal_amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `discount_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `fine_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `tax_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `total_amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `paid_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `balance_amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `status` | `VARCHAR(20)` | NO | `issued` |  |
| `notes` | `TEXT` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.academic_years.tenant_id`, FK → `sms.schools.id`, FK → `sms.students.tenant_id`, FK → `sms.branches.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `subtotal_amount >= 0 AND discount_amount >= 0 AND fine_amount >= 0 AND tax_amount >= 0 AND total_amount >= 0 AND paid_amount >= 0 AND balance_amount >= 0`; `status IN ('draft','issued','partially_paid','paid','overdue','void')`

### `sms.fee_invoice_items`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `invoice_id` | `UUID` | NO | `` | FK → `sms.fee_invoices.id` |
| `fee_category_id` | `UUID` | NO | `` | FK → `sms.fee_categories.id` |
| `student_fee_assignment_id` | `UUID` | YES | `` | FK → `sms.student_fee_assignments.id` |
| `description` | `VARCHAR(200)` | NO | `` |  |
| `amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `discount_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `tax_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `fine_amount` | `NUMERIC(12, 2)` | NO | `0` |  |
| `line_total` | `NUMERIC(12, 2)` | NO | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.student_fee_assignments.tenant_id`, FK → `sms.fee_invoices.tenant_id`, FK → `sms.schools.id`, FK → `sms.fee_categories.tenant_id` |

**CHECK constraints:** `amount >= 0 AND line_total >= 0`

### `sms.fee_payments`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `invoice_id` | `UUID` | NO | `` | FK → `sms.fee_invoices.id` |
| `payment_date` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `payment_method` | `VARCHAR(25)` | NO | `` |  |
| `transaction_reference` | `VARCHAR(120)` | YES | `` |  |
| `receipt_number` | `VARCHAR(60)` | NO | `` |  |
| `payment_status` | `VARCHAR(20)` | NO | `completed` |  |
| `collected_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `reconciled_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `reconciliation_ref` | `VARCHAR(120)` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.schools.id`, FK → `sms.fee_invoices.tenant_id`, FK → `sms.students.tenant_id`, FK → `sms.users.tenant_id` |

**CHECK constraints:** `payment_status IN ('pending','completed','failed','reversed')`; `payment_method IN ('cash','card','upi','bank_transfer','cheque','online_gateway')`; `amount > 0`

### `sms.fee_refunds`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `payment_id` | `UUID` | NO | `` | FK → `sms.fee_payments.id` |
| `invoice_id` | `UUID` | NO | `` | FK → `sms.fee_invoices.id` |
| `refund_number` | `VARCHAR(60)` | NO | `` |  |
| `refund_amount` | `NUMERIC(12, 2)` | NO | `` |  |
| `reason` | `TEXT` | NO | `` |  |
| `refund_status` | `VARCHAR(20)` | NO | `requested` |  |
| `approved_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `processed_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.fee_invoices.tenant_id`, FK → `sms.fee_payments.tenant_id`, FK → `sms.users.tenant_id` |

**CHECK constraints:** `refund_amount > 0`; `refund_status IN ('requested','approved','processed','rejected')`

### `sms.financial_ledger_entries`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `entry_date` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `entry_number` | `VARCHAR(60)` | NO | `` |  |
| `account_code` | `VARCHAR(30)` | NO | `` |  |
| `account_name` | `VARCHAR(120)` | NO | `` |  |
| `entry_type` | `VARCHAR(10)` | NO | `` |  |
| `amount` | `NUMERIC(14, 2)` | NO | `` |  |
| `currency_code` | `CHAR(3)` | NO | `INR` |  |
| `reference_type` | `VARCHAR(20)` | NO | `` |  |
| `reference_id` | `UUID` | NO | `` |  |
| `narration` | `TEXT` | YES | `` |  |
| `posted_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `reconciled` | `BOOLEAN` | NO | `false` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id` |

**CHECK constraints:** `entry_type IN ('debit','credit')`; `amount > 0`; `reference_type IN ('invoice','payment','refund','payroll','fine','adjustment')`

## Phase 4 — Library, Transport, Hostel & Inventory

### `sms.library_books`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `isbn` | `VARCHAR(20)` | YES | `` |  |
| `title` | `VARCHAR(240)` | NO | `` |  |
| `author` | `VARCHAR(200)` | NO | `` |  |
| `publisher` | `VARCHAR(160)` | YES | `` |  |
| `category` | `VARCHAR(100)` | YES | `` |  |
| `edition` | `VARCHAR(50)` | YES | `` |  |
| `publication_year` | `SMALLINT` | YES | `` |  |
| `language` | `VARCHAR(30)` | NO | `en` |  |
| `shelf_location` | `VARCHAR(80)` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

### `sms.library_book_copies`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `book_id` | `UUID` | NO | `` | FK → `sms.library_books.id` |
| `accession_number` | `VARCHAR(60)` | NO | `` |  |
| `barcode` | `VARCHAR(80)` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `available` |  |
| `purchase_price` | `NUMERIC(10, 2)` | YES | `` |  |
| `acquired_date` | `DATE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.library_books.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `status IN ('available','issued','reserved','damaged','lost','maintenance')`

### `sms.library_loans`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `copy_id` | `UUID` | NO | `` | FK → `sms.library_book_copies.id` |
| `borrower_user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `student_id` | `UUID` | YES | `` | FK → `sms.students.id` |
| `employee_id` | `UUID` | YES | `` | FK → `sms.employees.id` |
| `issued_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `due_date` | `DATE` | NO | `` |  |
| `returned_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `fine_amount` | `NUMERIC(10, 2)` | NO | `0` |  |
| `fine_paid` | `BOOLEAN` | NO | `false` |  |
| `status` | `VARCHAR(20)` | NO | `issued` |  |
| `issued_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `received_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.employees.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.library_book_copies.tenant_id`, FK → `sms.students.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `status IN ('issued','returned','overdue','lost')`; `fine_amount >= 0`

### `sms.transport_vehicles`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `registration_number` | `VARCHAR(40)` | NO | `` |  |
| `vehicle_type` | `VARCHAR(20)` | NO | `bus` |  |
| `seating_capacity` | `INTEGER` | NO | `` |  |
| `driver_employee_id` | `UUID` | YES | `` | FK → `sms.employees.id` |
| `attendant_employee_id` | `UUID` | YES | `` | FK → `sms.employees.id` |
| `insurance_expiry` | `DATE` | YES | `` |  |
| `fitness_expiry` | `DATE` | YES | `` |  |
| `permit_expiry` | `DATE` | YES | `` |  |
| `documents_json` | `JSONB` | NO | `'[]'::jsonb` |  |
| `status` | `VARCHAR(20)` | NO | `active` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.schools.id`, FK → `sms.employees.tenant_id`, FK → `sms.employees.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `seating_capacity > 0`; `status IN ('active','maintenance','inactive','retired')`; `vehicle_type IN ('bus','van','minibus','car','ev_shuttle')`

### `sms.transport_routes`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `route_code` | `VARCHAR(30)` | NO | `` |  |
| `route_name` | `VARCHAR(120)` | NO | `` |  |
| `vehicle_id` | `UUID` | YES | `` | FK → `sms.transport_vehicles.id` |
| `start_point` | `VARCHAR(160)` | YES | `` |  |
| `end_point` | `VARCHAR(160)` | YES | `` |  |
| `distance_km` | `NUMERIC(7, 2)` | YES | `` |  |
| `monthly_fee` | `NUMERIC(10, 2)` | NO | `0` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.transport_vehicles.tenant_id`, FK → `sms.schools.id`, FK → `sms.branches.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `monthly_fee >= 0`

### `sms.transport_stops`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `route_id` | `UUID` | NO | `` | FK → `sms.transport_routes.id` |
| `stop_name` | `VARCHAR(160)` | NO | `` |  |
| `stop_order` | `INTEGER` | NO | `` |  |
| `latitude` | `NUMERIC(9, 6)` | YES | `` |  |
| `longitude` | `NUMERIC(9, 6)` | YES | `` |  |
| `morning_pickup_time` | `TIME WITHOUT TIME ZONE` | YES | `` |  |
| `afternoon_drop_time` | `TIME WITHOUT TIME ZONE` | YES | `` |  |
| `stop_fee_override` | `NUMERIC(10, 2)` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.transport_routes.tenant_id`, FK → `sms.schools.id` |

### `sms.student_transport_assignments`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `route_id` | `UUID` | NO | `` | FK → `sms.transport_routes.id` |
| `boarding_stop_id` | `UUID` | NO | `` | FK → `sms.transport_stops.id` |
| `drop_stop_id` | `UUID` | YES | `` | FK → `sms.transport_stops.id` |
| `monthly_fee` | `NUMERIC(10, 2)` | NO | `0` |  |
| `effective_from` | `DATE` | NO | `CURRENT_DATE` |  |
| `effective_to` | `DATE` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.transport_stops.tenant_id`, FK → `sms.schools.id`, FK → `sms.transport_stops.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.transport_routes.tenant_id`, FK → `sms.students.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `monthly_fee >= 0`

### `sms.transport_trips`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `route_id` | `UUID` | NO | `` | FK → `sms.transport_routes.id` |
| `vehicle_id` | `UUID` | NO | `` | FK → `sms.transport_vehicles.id` |
| `driver_employee_id` | `UUID` | YES | `` | FK → `sms.employees.id` |
| `trip_date` | `DATE` | NO | `` |  |
| `trip_direction` | `VARCHAR(20)` | NO | `` |  |
| `started_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `completed_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `scheduled` |  |
| `notes` | `TEXT` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.transport_routes.tenant_id`, FK → `sms.schools.id`, FK → `sms.employees.tenant_id`, FK → `sms.transport_vehicles.tenant_id` |

**CHECK constraints:** `trip_direction IN ('pickup','drop','special')`; `status IN ('scheduled','in_progress','completed','cancelled')`

### `sms.transport_gps_logs`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `vehicle_id` | `UUID` | NO | `` | FK → `sms.transport_vehicles.id` |
| `trip_id` | `UUID` | YES | `` | FK → `sms.transport_trips.id` |
| `recorded_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `latitude` | `NUMERIC(9, 6)` | NO | `` |  |
| `longitude` | `NUMERIC(9, 6)` | NO | `` |  |
| `speed_kmh` | `NUMERIC(6, 2)` | YES | `` |  |
| `heading` | `NUMERIC(5, 2)` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.transport_trips.tenant_id`, FK → `sms.schools.id`, FK → `sms.transport_vehicles.tenant_id` |

**CHECK constraints:** `latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180`

### `sms.vehicle_maintenance_logs`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `vehicle_id` | `UUID` | NO | `` | FK → `sms.transport_vehicles.id` |
| `maintenance_date` | `DATE` | NO | `` |  |
| `maintenance_type` | `VARCHAR(80)` | NO | `` |  |
| `vendor_name` | `VARCHAR(160)` | YES | `` |  |
| `cost` | `NUMERIC(12, 2)` | NO | `0` |  |
| `odometer_km` | `INTEGER` | YES | `` |  |
| `next_due_date` | `DATE` | YES | `` |  |
| `notes` | `TEXT` | YES | `` |  |
| `document_url` | `TEXT` | YES | `` |  |
| `recorded_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.transport_vehicles.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id` |

**CHECK constraints:** `cost >= 0`

### `sms.hostels`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `hostel_code` | `VARCHAR(30)` | NO | `` |  |
| `hostel_name` | `VARCHAR(140)` | NO | `` |  |
| `hostel_type` | `VARCHAR(20)` | NO | `` |  |
| `warden_employee_id` | `UUID` | YES | `` | FK → `sms.employees.id` |
| `address` | `TEXT` | YES | `` |  |
| `total_capacity` | `INTEGER` | NO | `0` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.employees.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `hostel_type IN ('boys','girls','co_ed','staff')`

### `sms.hostel_rooms`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `hostel_id` | `UUID` | NO | `` | FK → `sms.hostels.id` |
| `room_number` | `VARCHAR(30)` | NO | `` |  |
| `floor` | `VARCHAR(20)` | YES | `` |  |
| `room_type` | `VARCHAR(20)` | NO | `double` |  |
| `capacity` | `INTEGER` | NO | `` |  |
| `monthly_fee` | `NUMERIC(10, 2)` | NO | `0` |  |
| `status` | `VARCHAR(20)` | NO | `available` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.hostels.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `monthly_fee >= 0`; `status IN ('available','full','maintenance','inactive')`; `capacity > 0`; `room_type IN ('single','double','triple','dormitory')`

### `sms.hostel_allocations`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `hostel_id` | `UUID` | NO | `` | FK → `sms.hostels.id` |
| `room_id` | `UUID` | NO | `` | FK → `sms.hostel_rooms.id` |
| `bed_number` | `VARCHAR(20)` | NO | `` |  |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `check_in_date` | `DATE` | NO | `` |  |
| `check_out_date` | `DATE` | YES | `` |  |
| `monthly_fee` | `NUMERIC(10, 2)` | NO | `0` |  |
| `status` | `VARCHAR(20)` | NO | `active` |  |
| `allocated_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.academic_years.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.hostels.tenant_id`, FK → `sms.students.tenant_id`, FK → `sms.hostel_rooms.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `status IN ('active','checked_out','transferred','suspended')`; `monthly_fee >= 0`

### `sms.hostel_attendance`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `hostel_id` | `UUID` | NO | `` | FK → `sms.hostels.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `attendance_date` | `DATE` | NO | `` |  |
| `check_type` | `VARCHAR(20)` | NO | `night_roll_call` |  |
| `status` | `VARCHAR(20)` | NO | `` |  |
| `recorded_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `remarks` | `TEXT` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.students.tenant_id`, FK → `sms.hostels.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id` |

**CHECK constraints:** `check_type IN ('morning','evening','night_roll_call')`; `status IN ('present','absent','leave','late_entry')`

### `sms.hostel_complaints`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `hostel_id` | `UUID` | NO | `` | FK → `sms.hostels.id` |
| `room_id` | `UUID` | YES | `` | FK → `sms.hostel_rooms.id` |
| `student_id` | `UUID` | YES | `` | FK → `sms.students.id` |
| `category` | `VARCHAR(60)` | NO | `` |  |
| `subject` | `VARCHAR(160)` | NO | `` |  |
| `description` | `TEXT` | NO | `` |  |
| `priority` | `VARCHAR(15)` | NO | `medium` |  |
| `status` | `VARCHAR(20)` | NO | `open` |  |
| `resolved_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `resolved_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.students.tenant_id`, FK → `sms.hostel_rooms.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.hostels.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `status IN ('open','in_progress','resolved','closed')`; `priority IN ('low','medium','high','urgent')`

### `sms.inventory_suppliers`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `supplier_code` | `VARCHAR(30)` | NO | `` |  |
| `supplier_name` | `VARCHAR(160)` | NO | `` |  |
| `contact_person` | `VARCHAR(120)` | YES | `` |  |
| `phone` | `VARCHAR(25)` | YES | `` |  |
| `email` | `TEXT` | YES | `` |  |
| `address` | `TEXT` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

### `sms.inventory_items`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `supplier_id` | `UUID` | YES | `` | FK → `sms.inventory_suppliers.id` |
| `item_code` | `VARCHAR(40)` | NO | `` |  |
| `item_name` | `VARCHAR(160)` | NO | `` |  |
| `category` | `VARCHAR(80)` | NO | `` |  |
| `unit_of_measure` | `VARCHAR(30)` | NO | `unit` |  |
| `storage_location` | `VARCHAR(120)` | YES | `` |  |
| `quantity_on_hand` | `NUMERIC(12, 2)` | NO | `0` |  |
| `unit_price` | `NUMERIC(12, 2)` | NO | `0` |  |
| `reorder_level` | `NUMERIC(12, 2)` | NO | `0` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.inventory_suppliers.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `quantity_on_hand >= 0 AND unit_price >= 0 AND reorder_level >= 0`

### `sms.inventory_purchase_orders`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `supplier_id` | `UUID` | NO | `` | FK → `sms.inventory_suppliers.id` |
| `po_number` | `VARCHAR(60)` | NO | `` |  |
| `invoice_number` | `VARCHAR(60)` | YES | `` |  |
| `order_date` | `DATE` | NO | `CURRENT_DATE` |  |
| `expected_date` | `DATE` | YES | `` |  |
| `total_amount` | `NUMERIC(14, 2)` | NO | `0` |  |
| `status` | `VARCHAR(20)` | NO | `draft` |  |
| `document_url` | `TEXT` | YES | `` |  |
| `created_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.branches.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id`, FK → `sms.inventory_suppliers.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `total_amount >= 0`; `status IN ('draft','ordered','received','partial','cancelled')`

### `sms.inventory_stock_movements`
- **RLS**: YES
- **Retention/Access**: Append-only immutable table (`SELECT, INSERT` for runtime role)

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `item_id` | `UUID` | NO | `` | FK → `sms.inventory_items.id` |
| `purchase_order_id` | `UUID` | YES | `` | FK → `sms.inventory_purchase_orders.id` |
| `movement_type` | `VARCHAR(20)` | NO | `` |  |
| `quantity_delta` | `NUMERIC(12, 2)` | NO | `` |  |
| `unit_price` | `NUMERIC(12, 2)` | YES | `` |  |
| `reference_note` | `TEXT` | YES | `` |  |
| `issued_to_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `recorded_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `occurred_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.inventory_purchase_orders.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.inventory_items.tenant_id`, FK → `sms.schools.id` |

**CHECK constraints:** `movement_type IN ('receipt','issue','adjustment','return','damage')`

## Phase 5 — LMS, Sports, Communication & AI

### `sms.lms_courses`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `section_id` | `UUID` | NO | `` | FK → `sms.sections.id` |
| `subject_id` | `UUID` | NO | `` | FK → `sms.subjects.id` |
| `teacher_id` | `UUID` | NO | `` | FK → `sms.teachers.id` |
| `course_code` | `VARCHAR(40)` | NO | `` |  |
| `course_title` | `VARCHAR(200)` | NO | `` |  |
| `description` | `TEXT` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `draft` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.academic_years.tenant_id`, FK → `sms.teachers.tenant_id`, FK → `sms.subjects.tenant_id`, FK → `sms.sections.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `deleted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

**CHECK constraints:** `status IN ('draft','published','archived')`

### `sms.lms_materials`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `course_id` | `UUID` | NO | `` | FK → `sms.lms_courses.id` |
| `lesson_plan_id` | `UUID` | YES | `` | FK → `sms.lesson_plans.id` |
| `title` | `VARCHAR(200)` | NO | `` |  |
| `material_type` | `VARCHAR(20)` | NO | `` |  |
| `content_url` | `TEXT` | NO | `` |  |
| `description` | `TEXT` | YES | `` |  |
| `scheduled_publish_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `sequence_order` | `INTEGER` | NO | `1` |  |
| `is_published` | `BOOLEAN` | NO | `false` |  |
| `created_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.lms_courses.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id`, FK → `sms.lesson_plans.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `material_type IN ('document','video','link','slide','audio','note')`

### `sms.lms_assignments`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `course_id` | `UUID` | NO | `` | FK → `sms.lms_courses.id` |
| `title` | `VARCHAR(200)` | NO | `` |  |
| `assessment_type` | `VARCHAR(20)` | NO | `assignment` |  |
| `instructions` | `TEXT` | YES | `` |  |
| `due_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `max_marks` | `NUMERIC(6, 2)` | NO | `100` |  |
| `attachment_url` | `TEXT` | YES | `` |  |
| `status` | `VARCHAR(20)` | NO | `draft` |  |
| `created_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.lms_courses.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.schools.id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `assessment_type IN ('assignment','quiz','project','homework')`; `status IN ('draft','published','closed')`; `max_marks >= 0`

### `sms.lms_submissions`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `assignment_id` | `UUID` | NO | `` | FK → `sms.lms_assignments.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `submitted_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `submission_url` | `TEXT` | YES | `` |  |
| `submission_text` | `TEXT` | YES | `` |  |
| `marks_awarded` | `NUMERIC(6, 2)` | YES | `` |  |
| `feedback` | `TEXT` | YES | `` |  |
| `status` | `VARCHAR(25)` | NO | `submitted` |  |
| `graded_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `graded_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.lms_assignments.tenant_id`, FK → `sms.schools.id`, FK → `sms.users.tenant_id`, FK → `sms.students.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `status IN ('pending','submitted','late','graded','resubmit_requested')`

### `sms.lms_progress`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `course_id` | `UUID` | NO | `` | FK → `sms.lms_courses.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `material_id` | `UUID` | YES | `` | FK → `sms.lms_materials.id` |
| `progress_pct` | `NUMERIC(5, 2)` | NO | `0` |  |
| `completed_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `last_accessed_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.students.tenant_id`, FK → `sms.lms_courses.tenant_id`, FK → `sms.lms_materials.tenant_id` |

**CHECK constraints:** `progress_pct BETWEEN 0 AND 100`

### `sms.sports_activities`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `branch_id` | `UUID` | YES | `` | FK → `sms.branches.id` |
| `activity_code` | `VARCHAR(30)` | NO | `` |  |
| `activity_name` | `VARCHAR(120)` | NO | `` |  |
| `activity_type` | `VARCHAR(20)` | NO | `sport` |  |
| `coach_employee_id` | `UUID` | YES | `` | FK → `sms.employees.id` |
| `training_schedule` | `JSONB` | NO | `'{}'::jsonb` |  |
| `venue` | `VARCHAR(120)` | YES | `` |  |
| `max_participants` | `INTEGER` | YES | `` |  |
| `is_active` | `BOOLEAN` | NO | `true` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.employees.tenant_id`, FK → `sms.schools.id`, FK → `sms.branches.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `activity_type IN ('sport','club','cultural','coaching','leadership')`

### `sms.sports_participations`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `activity_id` | `UUID` | NO | `` | FK → `sms.sports_activities.id` |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `role_in_team` | `VARCHAR(60)` | YES | `` |  |
| `joined_date` | `DATE` | NO | `CURRENT_DATE` |  |
| `consent_record_id` | `UUID` | YES | `` | FK → `sms.consent_records.id` |
| `status` | `VARCHAR(20)` | NO | `active` |  |
| `fitness_notes` | `TEXT` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.consent_records.tenant_id`, FK → `sms.sports_activities.tenant_id`, FK → `sms.schools.id`, FK → `sms.academic_years.tenant_id`, FK → `sms.students.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `status IN ('active','inactive','completed')`

### `sms.sports_events`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `activity_id` | `UUID` | YES | `` | FK → `sms.sports_activities.id` |
| `event_name` | `VARCHAR(160)` | NO | `` |  |
| `event_date` | `DATE` | NO | `` |  |
| `location` | `VARCHAR(160)` | YES | `` |  |
| `event_type` | `VARCHAR(25)` | NO | `match` |  |
| `description` | `TEXT` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.sports_activities.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `event_type IN ('training','match','tournament','annual_day','coaching_camp')`

### `sms.sports_achievements`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `activity_id` | `UUID` | YES | `` | FK → `sms.sports_activities.id` |
| `event_id` | `UUID` | YES | `` | FK → `sms.sports_events.id` |
| `achievement_title` | `VARCHAR(200)` | NO | `` |  |
| `position_rank` | `VARCHAR(40)` | YES | `` |  |
| `level` | `VARCHAR(25)` | NO | `school` |  |
| `achieved_date` | `DATE` | NO | `` |  |
| `certificate_url` | `TEXT` | YES | `` |  |
| `remarks` | `TEXT` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.students.tenant_id`, FK → `sms.sports_events.tenant_id`, FK → `sms.schools.id`, FK → `sms.sports_activities.tenant_id` |

**CHECK constraints:** `level IN ('school','inter_school','district','state','national','international')`

### `sms.notifications`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `sender_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `recipient_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `target_role_code` | `VARCHAR(40)` | YES | `` | FK → `sms.roles.role_code` |
| `target_section_id` | `UUID` | YES | `` | FK → `sms.sections.id` |
| `title` | `VARCHAR(200)` | NO | `` |  |
| `message_body` | `TEXT` | NO | `` |  |
| `notification_type` | `VARCHAR(25)` | NO | `info` |  |
| `delivery_channel` | `VARCHAR(20)` | NO | `in_app` |  |
| `delivery_status` | `VARCHAR(20)` | NO | `queued` |  |
| `scheduled_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `sent_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `delivered_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `read_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `metadata` | `JSONB` | NO | `'{}'::jsonb` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.sections.tenant_id`, FK → `sms.schools.id`, FK → `sms.users.tenant_id`, FK → `sms.users.tenant_id` |

**CHECK constraints:** `delivery_status IN ('queued','sent','delivered','read','failed')`; `delivery_channel IN ('in_app','email','sms','whatsapp','push')`; `notification_type IN ('info','announcement','emergency','attendance','fee','exam','leave','transport','system')`

### `sms.conversation_threads`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `subject` | `VARCHAR(200)` | NO | `` |  |
| `thread_type` | `VARCHAR(25)` | NO | `parent_teacher` |  |
| `student_id` | `UUID` | YES | `` | FK → `sms.students.id` |
| `created_by_user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `is_closed` | `BOOLEAN` | NO | `false` |  |
| `last_message_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.schools.id`, FK → `sms.students.tenant_id` |

**CHECK constraints:** `thread_type IN ('parent_teacher','support','announcement_reply','general')`

### `sms.conversation_participants`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `tenant_id` | `UUID` | NO | `` | PK, FK → `sms.users.tenant_id`, FK → `sms.conversation_threads.tenant_id` |
| `thread_id` | `UUID` | NO | `` | PK, FK → `sms.conversation_threads.id` |
| `user_id` | `UUID` | NO | `` | PK, FK → `sms.users.id` |
| `joined_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `last_read_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |

### `sms.conversation_messages`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `thread_id` | `UUID` | NO | `` | FK → `sms.conversation_threads.id` |
| `sender_user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `message_text` | `TEXT` | YES | `` |  |
| `voice_note_ref` | `TEXT` | YES | `` |  |
| `voice_duration_sec` | `INTEGER` | YES | `` |  |
| `language_code` | `VARCHAR(12)` | NO | `en` |  |
| `translated_metadata` | `JSONB` | NO | `'{}'::jsonb` |  |
| `is_deleted` | `BOOLEAN` | NO | `false` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.schools.id`, FK → `sms.conversation_threads.tenant_id` |

### `sms.ai_requests`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `requested_by_user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `module_code` | `VARCHAR(40)` | NO | `` | FK → `sms.modules.module_code` |
| `provider` | `VARCHAR(40)` | NO | `` |  |
| `model_name` | `VARCHAR(80)` | NO | `` |  |
| `execution_status` | `VARCHAR(20)` | NO | `queued` |  |
| `prompt_tokens` | `INTEGER` | NO | `0` |  |
| `completion_tokens` | `INTEGER` | NO | `0` |  |
| `latency_ms` | `INTEGER` | YES | `` |  |
| `human_review_status` | `VARCHAR(20)` | NO | `not_required` |  |
| `reviewed_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `reviewed_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `sanitized_metadata` | `JSONB` | NO | `'{}'::jsonb` |  |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.users.tenant_id`, FK → `sms.users.tenant_id` |

**CHECK constraints:** `human_review_status IN ('not_required','pending_review','approved','rejected')`; `execution_status IN ('queued','running','succeeded','failed','blocked')`

### `sms.ai_question_papers`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `ai_request_id` | `UUID` | YES | `` | FK → `sms.ai_requests.id` |
| `subject_id` | `UUID` | NO | `` | FK → `sms.subjects.id` |
| `class_id` | `UUID` | NO | `` | FK → `sms.classes.id` |
| `exam_id` | `UUID` | YES | `` | FK → `sms.exams.id` |
| `title` | `VARCHAR(200)` | NO | `` |  |
| `education_board` | `VARCHAR(30)` | NO | `OTHER` |  |
| `difficulty_profile` | `JSONB` | NO | `'{}'::jsonb` |  |
| `document_url` | `TEXT` | YES | `` |  |
| `review_status` | `VARCHAR(20)` | NO | `pending_review` |  |
| `reviewed_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `reviewed_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `created_by_user_id` | `UUID` | NO | `` | FK → `sms.users.id` |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.users.tenant_id`, FK → `sms.exams.tenant_id`, FK → `sms.schools.id`, FK → `sms.subjects.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.ai_requests.tenant_id`, FK → `sms.classes.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `review_status IN ('draft','pending_review','approved','rejected','published')`; `education_board IN ('CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER')`

### `sms.student_early_warnings`
- **RLS**: YES

| Column | Type | Nullable | Default | Key / Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `student_id` | `UUID` | NO | `` | FK → `sms.students.id` |
| `academic_year_id` | `UUID` | NO | `` | FK → `sms.academic_years.id` |
| `ai_request_id` | `UUID` | YES | `` | FK → `sms.ai_requests.id` |
| `risk_category` | `VARCHAR(25)` | NO | `` |  |
| `risk_score` | `NUMERIC(5, 2)` | NO | `` |  |
| `risk_level` | `VARCHAR(15)` | NO | `` |  |
| `indicator_summary` | `JSONB` | NO | `'{}'::jsonb` |  |
| `human_review_status` | `VARCHAR(20)` | NO | `pending_review` |  |
| `reviewed_by_user_id` | `UUID` | YES | `` | FK → `sms.users.id` |
| `reviewed_at` | `TIMESTAMP WITH TIME ZONE` | YES | `` |  |
| `action_taken` | `TEXT` | YES | `` |  |
| `id` | `UUID` | NO | `gen_random_uuid()` | PK |
| `tenant_id` | `UUID` | NO | `` | FK → `sms.schools.id`, FK → `sms.ai_requests.tenant_id`, FK → `sms.academic_years.tenant_id`, FK → `sms.users.tenant_id`, FK → `sms.students.tenant_id` |
| `created_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |
| `updated_at` | `TIMESTAMP WITH TIME ZONE` | NO | `now()` |  |

**CHECK constraints:** `risk_level IN ('low','moderate','high','critical')`; `risk_category IN ('attendance','academic','behavioral','fee_stress','combined')`; `risk_score BETWEEN 0 AND 100`; `human_review_status IN ('pending_review','acknowledged','intervened','dismissed')`
