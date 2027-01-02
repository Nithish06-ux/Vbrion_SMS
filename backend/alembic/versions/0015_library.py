from alembic import op

revision = "0015_library"
down_revision = "0014_operations_policy"


def upgrade():
    for name, fields in {
        "library_members": "student_id uuid not null, membership_number varchar(64) not null, active boolean not null default true, issue_limit int not null check(issue_limit between 1 and 100), loan_days int not null check(loan_days between 1 and 365), daily_fine numeric(12,2) not null check(daily_fine>=0), unique(tenant_id,student_id),unique(tenant_id,membership_number),foreign key(tenant_id,student_id) references sms.students(tenant_id,id)"
    }.items():
        op.execute(f"""create table sms.{name}(
  id uuid primary key default gen_random_uuid(), tenant_id uuid not null references sms.schools(id),
  branch_id uuid not null, created_at timestamptz not null default now(), updated_at timestamptz not null default now(),
  created_by uuid not null,unique(tenant_id,id),
  foreign key(tenant_id,created_by) references sms.users(tenant_id,id),
  foreign key(tenant_id,branch_id) references sms.branches(tenant_id,id),{fields});
  create index on sms.{name}(tenant_id,branch_id,created_at);
  alter table sms.{name} enable row level security;
  alter table sms.{name} force row level security;
  create policy tenant_isolation on sms.{name} using(tenant_id=sms.current_tenant_id()) with check(tenant_id=sms.current_tenant_id());
  grant select,insert,update on sms.{name} to sms_backend_runtime;""")
    pass


def downgrade():
    raise RuntimeError("Forward only: preserve operational history")
