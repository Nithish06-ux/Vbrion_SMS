from alembic import op

revision = "0017_gate"
down_revision = "0016_stock"


def upgrade():
    for name, fields in {
        "visitors": "visitor_name text not null,organization text not null,purpose text not null,host_id uuid not null,checked_out timestamptz,status text not null default 'inside' check(status in ('inside','left')),foreign key(tenant_id,host_id) references sms.employees(tenant_id,id)",
        "gate_passes": "student_id uuid not null,academic_year_id uuid not null,reason text not null,approved_by uuid check(approved_by<>created_by),approved_at timestamptz,expires_at timestamptz,token_hash text unique,departed_at timestamptz,returned_at timestamptz,status text not null default 'pending' check(status in ('pending','approved','rejected','outside','returned')),foreign key(tenant_id,student_id) references sms.students(tenant_id,id),foreign key(tenant_id,academic_year_id) references sms.academic_years(tenant_id,id),foreign key(tenant_id,approved_by) references sms.users(tenant_id,id)",
        "gate_entry_logs": "pass_id uuid,accepted boolean not null,foreign key(tenant_id,pass_id) references sms.gate_passes(tenant_id,id)",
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
    op.execute("""revoke update on sms.gate_entry_logs from sms_backend_runtime;
insert into sms.permissions(permission_code,description) values ('gatepass.read','Review gate activity'),('gatepass.manage','Register visitors and passes'),('gatepass.verify','Verify a pass'),('gatepass.approve','Review pass requests') on conflict do nothing;
insert into sms.role_permissions(role_code,permission_code) select r.role_code,p.permission_code from sms.roles r cross join sms.permissions p where r.role_code in ('admin','principal','office') and (p.permission_code='gatepass.read' or p.permission_code in ('gatepass.verify','gatepass.manage') and r.role_code<>'principal' or p.permission_code='gatepass.approve' and r.role_code<>'office') on conflict do nothing;""")


def downgrade():
    raise RuntimeError("Forward only: preserve operational history")
