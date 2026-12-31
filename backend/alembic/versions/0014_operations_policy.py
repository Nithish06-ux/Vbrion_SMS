from alembic import op

revision = "0014_operations_policy"
down_revision = "0013_delivery"


def upgrade():
    tables = {
        "operations_policy": "auto_assign boolean not null,office_payroll boolean not null,unique(tenant_id,branch_id)"
    }
    for table, columns in tables.items():
        rights = (
            "SELECT,INSERT,UPDATE"
            if table in ("recruitment", "separations", "correction_requests")
            else "SELECT,INSERT"
        )
        op.execute(f"""create table sms.{table}(id uuid primary key default gen_random_uuid(),tenant_id uuid not null references sms.schools(id),branch_id uuid not null,foreign key(tenant_id,branch_id) references sms.branches(tenant_id,id),created_at timestamptz not null default now(),{columns});
  create index on sms.{table}(tenant_id,branch_id);
  alter table sms.{table} enable row level security;
  alter table sms.{table} force row level security;
  create policy tenant_isolation on sms.{table} using(tenant_id=sms.current_tenant_id()) with check(tenant_id=sms.current_tenant_id());
  grant {rights} on sms.{table} to sms_backend_runtime;""")
    op.execute("""grant update on sms.operations_policy to sms_backend_runtime;""")


def downgrade():
    raise RuntimeError("Forward only")
