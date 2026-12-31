"""FastAPI application entrypoint wiring CORS, security headers, health, auth, users, and RBAC APIs."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.v1 import auth, rbac, scoped, users, academic
from app.core.config import get_settings
from app.core.database import engine
from app.operations.api import router as operations_router

settings = get_settings()

app = FastAPI(
    title="Vbrion SMS API (Auth, RBAC & Multi-Tenant PostgreSQL)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "vbrion-sms-fastapi", "demo_mode": settings.demo_enabled}


@app.get("/db-health")
def db_health() -> dict:
    with engine.connect() as conn:
        table_count = conn.execute(
            text(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema = 'sms' AND table_type = 'BASE TABLE'"
            )
        ).scalar_one()
    return {"status": "ok", "schema": "sms", "tables": table_count}


app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(rbac.router, prefix="/api/v1")
app.include_router(scoped.router, prefix="/api/v1")

app.include_router(academic.router, prefix="/api/v1")

app.include_router(operations_router,prefix="/api/v1")
