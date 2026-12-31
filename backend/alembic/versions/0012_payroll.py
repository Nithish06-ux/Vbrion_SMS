from alembic import op

revision = "0012_payroll"
down_revision = "0011_workforce"


def upgrade():
    tables = {
        "payroll_adjustments": "employee_id uuid not null,foreign key(tenant_id,employee_id) references sms.employees(tenant_id,id),payroll_month date not null,kind text not null,label text not null,amount numeric(12,2) not null check(amount>0),unique(tenant_id,employee_id,payroll_month,label)",
        "payroll_rules": "effective_from date not null,component_id uuid not null,foreign key(tenant_id,component_id) references sms.salary_components(tenant_id,id),rate numeric(6,2) not null check(rate between 0 and 100),unique(tenant_id,branch_id,effective_from,component_id)",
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
    op.execute("""create function sms.protect_payroll() returns trigger language plpgsql as $$
begin
 if tg_table_name='payroll_runs' then
  if old.status='paid' or (old.status='approved' and (new.status<>'paid' or (to_jsonb(new)-'updated_at'-'status') is distinct from (to_jsonb(old)-'updated_at'-'status'))) then
   raise exception 'Payroll locked' using errcode='23514';
  end if;
 elsif exists(select 1 from sms.payroll_runs where id=old.payroll_run_id and status in ('approved','paid')) then
  if old.payment_status='paid' or new.payment_status<>'paid' or (to_jsonb(new)-'payment_status'-'payment_reference'-'paid_at') is distinct from (to_jsonb(old)-'payment_status'-'payment_reference'-'paid_at') then raise exception 'Slip locked' using errcode='23514';end if;
 end if;
 return new;
end; $$;
create trigger lock_payroll before update on sms.payroll_runs for each row execute function sms.protect_payroll();
create trigger lock_slip before update on sms.payslips for each row execute function sms.protect_payroll();""")


def downgrade():
    raise RuntimeError("Forward only")
