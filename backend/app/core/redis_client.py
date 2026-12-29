"""Redis client helper for caching permissions, tenant feature flags, and rate limiting."""
from redis import Redis

from app.core.config import get_settings

_redis_client: Redis | None = None


def get_redis() -> Redis:
    global _redis_client
    if _redis_client is None:
        settings = get_settings()
        _redis_client = Redis.from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=2)
    return _redis_client


def tenant_cache_key(tenant_id: str, namespace: str, identifier: str) -> str:
    """Tenant-prefixed Redis key preventing cross-tenant cache bleed."""
    return f"sms:{tenant_id}:{namespace}:{identifier}"
