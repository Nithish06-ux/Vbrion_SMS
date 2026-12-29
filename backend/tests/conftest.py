"""Never run integration fixtures against a development or production database."""
import pytest
from sqlalchemy.engine import make_url
from app.core.config import get_settings


def pytest_sessionstart(session):
    settings = get_settings()
    target = make_url(settings.sqlalchemy_migration_url)
    runtime = make_url(settings.sqlalchemy_runtime_url)
    if not (settings.demo_enabled and target.database.endswith("_test")
            and (runtime.host, runtime.port, runtime.database, runtime.query) ==
                (target.host, target.port, target.database, target.query)):
        raise pytest.UsageError("Select a local *_test database for both connections and enable DEMO_MODE")
