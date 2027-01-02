from sqlalchemy import text
from app.api.v1.deps import owner_engine
from app.core.config import get_settings


def seed():
    if not get_settings().demo_enabled or owner_engine.url.database != "sms_auth_test":
        raise RuntimeError("Requires the local isolated demo QA database")
    with owner_engine.begin() as c:
        c.execute(
            text("""insert into sms.tenant_modules(tenant_id,module_code,is_enabled)
        select id,'communication',true from sms.schools where school_code='greenvalley-cbse'
        on conflict do nothing""")
        )


if __name__ == "__main__":
    seed()
