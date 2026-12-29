"""Keep permission changes local to the current school."""
from alembic import op

revision = "0007_tenant_permissions"
down_revision = "0006_auth_user_mgmt"


def upgrade():
    op.execute("""
        CREATE TABLE sms.tenant_role_permissions (
            tenant_id uuid REFERENCES sms.schools(id),
            role_code varchar(40) REFERENCES sms.roles(role_code),
            permission_code varchar(80) REFERENCES sms.permissions(permission_code),
            granted boolean NOT NULL,
            PRIMARY KEY (tenant_id, role_code, permission_code)
        );
        ALTER TABLE sms.tenant_role_permissions ENABLE ROW LEVEL SECURITY;
        ALTER TABLE sms.tenant_role_permissions FORCE ROW LEVEL SECURITY;
        CREATE POLICY tenant_isolation ON sms.tenant_role_permissions
          USING (tenant_id = sms.current_tenant_id())
          WITH CHECK (tenant_id = sms.current_tenant_id());
        GRANT SELECT, INSERT, UPDATE ON sms.tenant_role_permissions TO sms_backend_runtime;
        CREATE VIEW sms.effective_permissions WITH (security_invoker=true) AS
          SELECT role_code, permission_code FROM sms.role_permissions
          FULL JOIN (SELECT * FROM sms.tenant_role_permissions
                     WHERE tenant_id = sms.current_tenant_id()) overrides
          USING (role_code, permission_code) WHERE coalesce(granted,true);
        GRANT SELECT ON sms.effective_permissions TO sms_backend_runtime;
    """)


def downgrade():
    op.execute("DROP VIEW sms.effective_permissions; DROP TABLE sms.tenant_role_permissions")
