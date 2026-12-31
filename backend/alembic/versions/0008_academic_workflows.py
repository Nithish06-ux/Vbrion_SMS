"""Scoped calendar, private attachments and offline attendance receipts."""

from alembic import op

revision = "0008_academic_workflows"
down_revision = "0007_tenant_permissions"

tables = ("academic_events", "academic_files", "attendance_receipts")


def upgrade():
    op.execute("""
    CREATE UNIQUE INDEX academic_admission_identity ON sms.admissions(tenant_id,id);
    CREATE TABLE sms.academic_events(
      id uuid PRIMARY KEY DEFAULT gen_random_uuid(),tenant_id uuid NOT NULL REFERENCES sms.schools(id),
      branch_id uuid NOT NULL,academic_year_id uuid NOT NULL,event_date date NOT NULL,label varchar(160) NOT NULL,
      kind text NOT NULL CHECK(kind IN ('holiday','event')),
      FOREIGN KEY(tenant_id,branch_id) REFERENCES sms.branches(tenant_id,id),
      FOREIGN KEY(tenant_id,academic_year_id) REFERENCES sms.academic_years(tenant_id,id),
      UNIQUE(tenant_id,branch_id,event_date,label));
    CREATE TABLE sms.academic_files(
      id uuid PRIMARY KEY DEFAULT gen_random_uuid(),tenant_id uuid NOT NULL REFERENCES sms.schools(id),
      student_id uuid, admission_id uuid, filename varchar(160) NOT NULL, content bytea NOT NULL,
      CHECK(num_nonnulls(student_id,admission_id)=1 AND octet_length(content)<=5242880),
      FOREIGN KEY(tenant_id,student_id) REFERENCES sms.students(tenant_id,id),
      FOREIGN KEY(tenant_id,admission_id) REFERENCES sms.admissions(tenant_id,id));
    CREATE TABLE sms.attendance_receipts(
      tenant_id uuid NOT NULL, user_id uuid NOT NULL, id uuid NOT NULL, created_at timestamptz NOT NULL DEFAULT now(),
      PRIMARY KEY(tenant_id,user_id,id), FOREIGN KEY(tenant_id,user_id) REFERENCES sms.users(tenant_id,id));
    CREATE UNIQUE INDEX IF NOT EXISTS academic_class_label ON sms.classes(tenant_id,branch_id,lower(btrim(class_name))) WHERE deleted_at IS NULL;
    CREATE UNIQUE INDEX IF NOT EXISTS academic_section_label ON sms.sections(tenant_id,academic_year_id,class_id,lower(btrim(section_name)));
    CREATE UNIQUE INDEX IF NOT EXISTS academic_sub_day ON sms.timetable_substitutions(tenant_id,timetable_slot_id,substitution_date) WHERE status <> 'cancelled';
    """)
    for t in tables:
        op.execute(f"""ALTER TABLE sms.{t} ENABLE ROW LEVEL SECURITY;
        ALTER TABLE sms.{t} FORCE ROW LEVEL SECURITY;
        CREATE POLICY tenant_isolation ON sms.{t} USING(tenant_id=sms.current_tenant_id()) WITH CHECK(tenant_id=sms.current_tenant_id());
        GRANT SELECT,INSERT ON sms.{t} TO sms_backend_runtime;""")
    op.execute("GRANT UPDATE ON sms.academic_events TO sms_backend_runtime")


def downgrade():
    op.execute(
        "DROP INDEX sms.academic_class_label,sms.academic_section_label,sms.academic_sub_day"
    )
    for t in reversed(tables):
        op.execute(f"DROP TABLE sms.{t}")
    op.execute("DROP INDEX sms.academic_admission_identity")
