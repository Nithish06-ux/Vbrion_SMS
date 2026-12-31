from alembic import op

revision = "0013_delivery"
down_revision = "0012_payroll"


def upgrade():
    tables = {
        "gateway_orders": "order_code text unique not null,invoice_id uuid not null,foreign key(tenant_id,invoice_id) references sms.fee_invoices(tenant_id,id),amount numeric(12,2) not null check(amount>0),requested_by uuid not null",
        "operation_notices": "event_key text not null, recipient uuid not null,foreign key(tenant_id,recipient) references sms.users(tenant_id,id), unique(tenant_id,event_key,recipient)",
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
    op.execute("""create index on sms.gateway_orders(tenant_id,invoice_id);""")


def downgrade():
    raise RuntimeError("Forward only")
