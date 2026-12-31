"""Application configuration loaded from backend/.env (and optional gitignored .env.demo in dev)."""
from functools import lru_cache
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"
DEMO_ENV_FILE = BACKEND_DIR / ".env.demo"


def normalize_psycopg_url(raw_url: str) -> str:
    """Convert postgresql:// URLs to postgresql+psycopg:// and strip Prisma-only ?schema= param."""
    if not raw_url:
        return raw_url
    parts = urlsplit(raw_url)
    scheme = parts.scheme
    if scheme in ("postgres", "postgresql"):
        scheme = "postgresql+psycopg"
    query_pairs = [(k, v) for k, v in parse_qsl(parts.query) if k.lower() != "schema"]
    return urlunsplit((scheme, parts.netloc, parts.path, urlencode(query_pairs), parts.fragment))


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(str(ENV_FILE), str(DEMO_ENV_FILE)) if DEMO_ENV_FILE.exists() else str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: str = Field(default="development", alias="NODE_ENV")
    demo_mode: bool = Field(default=False, alias="DEMO_MODE")
    allow_demo_seed: bool = Field(default=False, alias="ALLOW_DEMO_SEED")
    demo_school_code: str = Field(default="greenfield", alias="DEMO_SCHOOL_CODE")
    database_url: str = Field(..., alias="DATABASE_URL")
    runtime_database_url: str | None = Field(default=None, alias="RUNTIME_DATABASE_URL")
    db_schema: str = "sms"
    db_pool_size: int = 10
    db_max_overflow: int = 20
    redis_url: str = Field(default="redis://localhost:6379", alias="REDIS_URL")
    jwt_secret: str = Field(..., alias="JWT_SECRET")
    operations_email: bool = False
    smtp_host: str | None = None
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
    auth_signing_key: str | None = None
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 30
    refresh_token_days: int = 7
    cookie_secure: bool = False  # Set true behind HTTPS in production
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def is_production(self) -> bool:
        return self.environment.strip().lower() in ("production", "prod")

    @property
    def demo_enabled(self) -> bool:
        from sqlalchemy.engine import make_url
        target = make_url(self.sqlalchemy_migration_url)
        return (self.demo_mode and self.environment.lower() in {"development", "test"}
                and target.host in {"127.0.0.1", "localhost", "::1"}
                and not target.query and not any(x in (target.database or "").lower() for x in ("prod", "live")))

    @property
    def sqlalchemy_migration_url(self) -> str:
        return normalize_psycopg_url(self.database_url)

    @property
    def sqlalchemy_runtime_url(self) -> str:
        return normalize_psycopg_url(self.runtime_database_url or self.database_url)

    @property
    def allowed_origins(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    if settings.auth_signing_key:
        settings.jwt_secret = settings.auth_signing_key
    if settings.is_production and (not settings.runtime_database_url or len(settings.jwt_secret.encode()) < 32):
        raise RuntimeError("Production requires a restricted runtime URL and a strong JWT key")
    return settings
