"""
core/helpers/redis_client.py

Thin singleton wrapper around the Redis connection.
Reads connection parameters from core.config.settings (REDIS_HOST,
REDIS_PORT, REDIS_DB, REDIS_PASSWORD).

Usage:
    from core.helpers.redis_client import get_redis

    r = get_redis()
    r.set("key", "value", ex=60)

The client is created once on first call and reused for the lifetime of
the process. If Redis is unreachable, callers are responsible for handling
the resulting redis.RedisError — nothing here raises silently.
"""

import logging
from typing import Optional

import redis

from core.config import settings

logger = logging.getLogger(__name__)

_redis_client: Optional[redis.Redis] = None


def get_redis() -> redis.Redis:
    """
    Return the shared Redis client, creating it on first call.

    Connection parameters come from settings:
        REDIS_HOST      (default: localhost)
        REDIS_PORT      (default: 6379)
        REDIS_DB        (default: 0)
        REDIS_PASSWORD  (default: None)

    socket_connect_timeout and socket_timeout are both set to 2 seconds
    so a Redis outage fails fast and the caller can fall back gracefully.
    """
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD or None,
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
        logger.debug(
            "Redis client initialised: %s:%s db=%s",
            settings.REDIS_HOST, settings.REDIS_PORT, settings.REDIS_DB,
        )
    return _redis_client
