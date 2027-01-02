from alembic import op

revision = "0018_inbox"
down_revision = "0017_gate"


def upgrade():
    for name, fields in {
        "notification_jobs": "recipient uuid not null,reference text not null,title text not null,message text not null,send_at timestamptz not null,status text not null default 'pending' check(status in ('pending','sent','blocked','cancelled')),unique(tenant_id,branch_id,recipient,reference),foreign key(tenant_id,recipient) references sms.users(tenant_id,id)"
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
    op.execute("""create index pending_inbox on sms.notification_jobs(tenant_id,send_at) where status='pending';
insert into sms.modules(module_code,module_name,tier) values ('communication','Communication',2) on conflict do nothing;
insert into sms.permissions(permission_code,description) values ('communication.read','Read delivery status'),('communication.manage','Schedule in-app messages') on conflict do nothing;
insert into sms.role_permissions(role_code,permission_code) select r.role_code,p.permission_code from sms.roles r cross join sms.permissions p where r.role_code in ('admin','principal','office') and p.permission_code in ('communication.read','communication.manage') on conflict do nothing;""")


def downgrade():
    raise RuntimeError("Forward only: preserve operational history")
