from alembic import op

revision = "0011_workforce"
down_revision = "0010_operations"


def upgrade():
    tables = {
        "designations": "name text not null,unique(tenant_id,branch_id,name)",
        "recruitment": "position text not null,candidate text not null,email text not null,interview_at timestamp not null,status text not null default 'vacancy',unique(tenant_id,branch_id,position,email),unique(tenant_id,id)",
        "contracts": "employee_id uuid not null, foreign key(tenant_id,employee_id) references sms.employees(tenant_id,id),recruitment_id uuid unique, foreign key(tenant_id,recruitment_id) references sms.recruitment(tenant_id,id),expires date not null,manager_id uuid,foreign key(tenant_id,manager_id) references sms.employees(tenant_id,id),bank_last_four varchar(4),unique(tenant_id,employee_id,expires)",
        "appraisals": "employee_id uuid not null, foreign key(tenant_id,employee_id) references sms.employees(tenant_id,id),review_date date not null,score int not null check(score between 1 and 5),feedback text not null",
        "employee_documents": "employee_id uuid not null, foreign key(tenant_id,employee_id) references sms.employees(tenant_id,id),title text not null,content bytea not null check(octet_length(content)<=5000000)",
        "separations": "employee_id uuid not null, foreign key(tenant_id,employee_id) references sms.employees(tenant_id,id),notice_date date not null,last_day date not null,check(last_day>=notice_date),settlement numeric(12,2) not null,status text not null default 'notice',unique(tenant_id,employee_id)",
        "correction_requests": "employee_id uuid not null, foreign key(tenant_id,employee_id) references sms.employees(tenant_id,id),attendance_date date not null,reason text not null,requested_status text not null,status text not null default 'pending',maker uuid not null",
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
    op.execute(
        """alter table sms.leave_requests add column maker uuid, add column academic_year_id uuid,add foreign key(tenant_id,academic_year_id) references sms.academic_years(tenant_id,id);"""
    )


def downgrade():
    raise RuntimeError("Forward only")
