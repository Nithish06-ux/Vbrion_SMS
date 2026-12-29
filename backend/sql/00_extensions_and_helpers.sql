-- 00_extensions_and_helpers.sql
-- Safe, idempotent setup for extensions, schema, tenant helper, and updated_at trigger.
CREATE SCHEMA IF NOT EXISTS sms;

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA sms;
CREATE EXTENSION IF NOT EXISTS btree_gist WITH SCHEMA sms;

CREATE OR REPLACE FUNCTION sms.current_tenant_id()
RETURNS uuid
LANGUAGE sql
STABLE
SET search_path TO 'pg_catalog'
AS $$
    SELECT NULLIF(current_setting('sms.tenant_id', true), '')::uuid;
$$;

CREATE OR REPLACE FUNCTION sms.set_updated_at()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END;
$$;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'sms_backend_runtime') THEN
        CREATE ROLE sms_backend_runtime NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
    END IF;
END $$;

GRANT USAGE ON SCHEMA sms TO sms_backend_runtime;
