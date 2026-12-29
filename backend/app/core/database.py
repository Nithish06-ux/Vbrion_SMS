"""SQLAlchemy 2.x engine, session management, and tenant RLS context helper."""
from collections.abc import Generator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.sqlalchemy_runtime_url,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
    pool_pre_ping=True,
    future=True,
    connect_args={"options": f"-csearch_path={settings.db_schema}"},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def set_tenant_context(session: Session, tenant_id: UUID | str) -> None:
    """Set transaction-local PostgreSQL GUC sms.tenant_id used by Row-Level Security policies."""
    validated = str(UUID(str(tenant_id)))
    session.execute(text("SELECT set_config('sms.tenant_id', :tid, true)"), {"tid": validated})


@contextmanager
def tenant_session(tenant_id: UUID | str) -> Generator[Session, None, None]:
    """Transactional DB session scoped to a single tenant via RLS."""
    session = SessionLocal()
    try:
        set_tenant_context(session, tenant_id)
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
