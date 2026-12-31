"""Class period definitions with non-overlap per branch and year."""

from alembic import op

revision = "0009_academic_periods"
down_revision = "0008_academic_workflows"


def upgrade():
    op.execute("""
    CREATE TABLE sms.academic_periods (
      id uuid PRIMARY KEY DEFAULT gen_random_uuid(),tenant_id uuid NOT NULL REFERENCES sms.schools(id),
      branch_id uuid NOT NULL, academic_year_id uuid NOT NULL,
      period_number smallint NOT NULL CHECK(period_number BETWEEN 1 AND 40),
      label varchar(80) NOT NULL,start_time time NOT NULL,end_time time NOT NULL,
      CHECK(end_time>start_time),is_active boolean NOT NULL DEFAULT true,
      FOREIGN KEY(tenant_id,branch_id) REFERENCES sms.branches(tenant_id,id),
      FOREIGN KEY(tenant_id,academic_year_id) REFERENCES sms.academic_years(tenant_id,id),
      UNIQUE(tenant_id,branch_id,academic_year_id,period_number),
      EXCLUDE USING gist(tenant_id WITH =,branch_id WITH =,academic_year_id WITH =,
        numrange(extract(epoch from start_time),extract(epoch from end_time),'[)') WITH &&) WHERE(is_active)
    );
    ALTER TABLE sms.academic_periods ENABLE ROW LEVEL SECURITY;
    ALTER TABLE sms.academic_periods FORCE ROW LEVEL SECURITY;
    CREATE POLICY tenant_isolation ON sms.academic_periods USING (tenant_id=sms.current_tenant_id())
      WITH CHECK (tenant_id=sms.current_tenant_id());
    GRANT SELECT,INSERT,UPDATE ON sms.academic_periods TO sms_backend_runtime;
    """)


def downgrade():
    op.execute("DROP TABLE sms.academic_periods")
