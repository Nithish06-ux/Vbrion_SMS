from alembic import op

revision = "0010_operations"
down_revision = "0009_academic_periods"


def upgrade():
    tables = {
        "vendors": "name text not null, contact text not null, unique(tenant_id,branch_id,name),unique(tenant_id,id)",
        "expenses": "vendor_id uuid not null,foreign key(tenant_id,vendor_id) references sms.vendors(tenant_id,id),category text not null, amount numeric(12,2) not null check(amount>0), expense_date date not null, reference text not null, unique(tenant_id,branch_id,reference),maker uuid not null,status text not null default 'pending',reviewer uuid",
        "refund_reviews": "payment_id uuid not null,foreign key(tenant_id,payment_id) references sms.fee_payments(tenant_id,id), amount numeric(12,2) not null check(amount>0),reason text not null,maker uuid not null,status text not null default 'pending',reviewer uuid",
        "bank_matches": "payment_id uuid not null unique,foreign key(tenant_id,payment_id) references sms.fee_payments(tenant_id,id), bank_reference text not null,unique(tenant_id,bank_reference)",
        "accounts": "code varchar(24) not null,name varchar(80) not null,kind text not null,unique(tenant_id,branch_id,code)",
        "financial_periods": "starts date not null, ends date not null,check(ends>=starts),exclude using gist(tenant_id with =,branch_id with =,daterange(starts,ends,'[]') with &&)",
    }
    for table, columns in tables.items():
        rights = (
            "SELECT,INSERT,UPDATE"
            if table in ("refund_reviews", "expenses")
            else "SELECT,INSERT"
        )
        op.execute(f"""create table sms.{table}(id uuid primary key default gen_random_uuid(),tenant_id uuid not null references sms.schools(id),branch_id uuid not null,foreign key(tenant_id,branch_id) references sms.branches(tenant_id,id),created_at timestamptz not null default now(),{columns});
  create index on sms.{table}(tenant_id,branch_id);
  alter table sms.{table} enable row level security;
  alter table sms.{table} force row level security;
  create policy tenant_isolation on sms.{table} using(tenant_id=sms.current_tenant_id()) with check(tenant_id=sms.current_tenant_id());
  grant {rights} on sms.{table} to sms_backend_runtime;""")
    op.execute("""alter table sms.fee_payments add column collection_key text;
 create unique index payment_once on sms.fee_payments(tenant_id,collection_key) where collection_key is not null;
 create index on sms.fee_invoices(tenant_id,branch_id,academic_year_id,due_date);""")


def downgrade():
    raise RuntimeError("Forward only. Preserve transaction history.")
