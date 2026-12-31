from fastapi import APIRouter, Depends

from app.academic import attendance, configuration, directory, service, workflows
from app.academic.dashboard import dashboard
from app.academic.repository import School, school

router = APIRouter(prefix="/academic", tags=["Academic management"])
router.include_router(configuration.router)
router.include_router(workflows.router)
router.include_router(attendance.router)


@router.get("/dashboard")
def overview(db: School = Depends(school)):
    return dashboard(db)


@router.get("/records/{key}")
def records(key: str, db: School = Depends(school)):
    return directory.listing(db, key)


@router.post("/records/{key}", status_code=201)
def create(key: str, body: dict, db: School = Depends(school)):
    return service.save(db, key, body)


@router.put("/records/{key}/{record}")
def update(key: str, record: str, body: dict, db: School = Depends(school)):
    return service.save(db, key, body, record)
