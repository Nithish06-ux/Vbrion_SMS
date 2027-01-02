from alembic import op

revision = "0016_stock"
down_revision = "0015_library"


def upgrade():
    for name, fields in {
        "purchase_requests": "request_number varchar(40) not null, item_id uuid not null,supplier_id uuid not null,order_id uuid,quantity int not null check(quantity>0),unit_price numeric(12,2) not null check(unit_price>0),received int not null default 0 check(received between 0 and quantity),status text not null default 'pending' check(status in ('pending','ordered','rejected','partial','received')),unique(tenant_id,request_number),foreign key(tenant_id,item_id) references sms.inventory_items(tenant_id,id),foreign key(tenant_id,supplier_id) references sms.inventory_suppliers(tenant_id,id),foreign key(tenant_id,order_id) references sms.inventory_purchase_orders(tenant_id,id)",
        "assets": "asset_code text not null,asset_name text not null,serial_number text not null,employee_id uuid not null,purchase_cost numeric(12,2) not null check(purchase_cost>=0),status text not null default 'allocated' check(status in ('allocated','returned')),unique(tenant_id,asset_code),unique(tenant_id,serial_number),foreign key(tenant_id,employee_id) references sms.employees(tenant_id,id)",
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
    op.execute("""create unique index stock_receipt_ref on sms.inventory_stock_movements(tenant_id,purchase_order_id,reference_note) where movement_type='receipt' and purchase_order_id is not null;
insert into sms.permissions(permission_code,description) values ('inventory.approve','Review purchase requests') on conflict do nothing;
insert into sms.role_permissions(role_code,permission_code) values ('admin','inventory.approve'),('principal','inventory.approve') on conflict do nothing;""")


def downgrade():
    raise RuntimeError("Forward only: preserve operational history")
