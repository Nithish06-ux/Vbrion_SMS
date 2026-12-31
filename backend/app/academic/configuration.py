from datetime import time
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator
from sqlalchemy import text

from app.api.v1.deps import owner_engine

from app.operations.core import links
from .catalog import get, pages
from .repository import School, check, school

router = APIRouter()


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    display_name: str = Field(min_length=2, max_length=120)
    logo_url: HttpUrl | None = None
    education_board: Literal["CBSE", "ICSE", "IB", "STATE", "OTHER", "CAMBRIDGE"]
    contact_email: str | None = Field(default=None, max_length=160)
    contact_phone: str | None = Field(default=None, max_length=25)
    address: str | None = None
    days: set[int]
    opens: time
    closes: time
    auto_substitute: bool = False
    disabled: set[str] = set()

    @model_validator(mode="after")
    def valid(self):
        if (
            not self.days
            or not self.days <= set(range(1, 8))
            or self.opens >= self.closes
        ):
            raise ValueError("Choose working days and valid opening hours")
        if self.logo_url and self.logo_url.scheme != "https":
            raise ValueError("Logo must use HTTPS")
        return self


def identity(db):
    with owner_engine.connect() as c:
        return dict(
            c.execute(
                text(
                    "SELECT display_name,education_board,logo_url FROM sms.schools WHERE id=:id"
                ),
                {"id": db.user.tenant_id},
            )
            .mappings()
            .one()
        )


@router.get("/context")
def context(db: School = Depends(school)):
    school_info = identity(db)
    years = db.rows(
        "SELECT id,year_name,start_date,end_date FROM sms.academic_years ORDER BY is_current DESC,start_date DESC"
    )
    notes = (
        db.rows("""SELECT id,title,message_body FROM sms.notifications WHERE recipient_user_id=:uid
        AND delivery_status IN ('sent','delivered','read') ORDER BY created_at DESC LIMIT 10""")
        if db.allows("notifications.read")
        else []
    )
    return dict(
        years=years,
        pages=pages(db),operations=links(db),
        notifications=notes,
        name=school_info["display_name"],
        logo=school_info["logo_url"],
    )


@router.get("/settings")
def read_settings(db: School = Depends(school)):
    get(db, "settings")
    info = db.one(
        "SELECT address,contact_phone,contact_email,settings FROM sms.school_settings WHERE tenant_id=:tid"
    )
    custom = info.pop("settings") or {}
    return {
        **identity(db),
        **info,
        **custom.get("academic", {}),
        "modules": db.rows("""SELECT m.module_code,m.module_name,m.tier,
            coalesce((tm.config->>'school_disabled')::boolean,false) disabled
            FROM sms.tenant_modules tm JOIN sms.modules m USING(module_code)
            WHERE tm.is_enabled AND m.module_code<>'school_settings' ORDER BY tier,module_name"""),
    }


@router.put("/settings")
def save(body: Settings, db: School = Depends(school)):
    import json

    get(db, "settings", True)
    check(db.allows("modules.manage"))
    check(
        body.disabled
        <= set(
            db.query(
                "SELECT module_code FROM sms.tenant_modules WHERE is_enabled AND module_code<>'school_settings'"
            ).scalars()
        )
    )
    data = body.model_dump(mode="json")
    db.query(
        """UPDATE sms.school_settings SET address=:address,contact_email=:contact_email,
        contact_phone=:contact_phone,settings=jsonb_set(coalesce(settings,'{}'),'{academic}',CAST(:custom AS jsonb))
        WHERE tenant_id=:tid""",
        custom=json.dumps(
            {k: data[k] for k in ("days", "opens", "closes", "auto_substitute")}
        ),
        **data,
    )
    db.query(
        """UPDATE sms.tenant_modules SET config=jsonb_set(coalesce(config,'{}'),'{school_disabled}',
        to_jsonb(module_code=ANY(CAST(:codes AS text[])))) WHERE is_enabled AND module_code<>'school_settings'""",
        codes=list(body.disabled),
    )
    db.log("academic.settings", "school_settings")
    with owner_engine.begin() as c:
        c.execute(
            text("""UPDATE sms.schools SET display_name=:display_name,education_board=:education_board,
            logo_url=:logo_url WHERE id=:tid"""),
            {**data, "tid": db.user.tenant_id},
        )
    return {"saved": True}


@router.get("/search")
def global_search(q: str, db: School = Depends(school)):
    from .catalog import catalog
    from .directory import scope

    check(2 <= len(q.strip()) <= 80, "Use 2 to 80 characters", 422)
    matches = []
    for key, columns in {
        "classes": "class_name,class_code",
        "subjects": "subject_name,subject_code",
        "students": "first_name,last_name,admission_number",
        "parents": "full_name",
        "admissions": "applicant_first_name,applicant_last_name,application_number",
        "employees": "first_name,last_name,employee_code",
        "exams": "exam_name,exam_code",
    }.items():
        if catalog[key].allowed(db):
            label = "concat_ws(' '," + columns + ")"
            matches.extend(
                db.rows(
                    f"SELECT id,{label} label,:key page FROM sms.{key} x WHERE "
                    + scope(db, key)
                    + f" AND strpos(lower({label}),lower(:q))>0 ORDER BY label LIMIT 6",
                    q=q.strip(),
                    key=key,
                )
            )
    return matches
