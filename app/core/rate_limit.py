from redis.asyncio import Redis

from app.core.config import settings
from app.core.exceptions import RateLimitError


async def enforce_rate_limit(redis: Redis, key: str) -> None:
    current = await redis.incr(key)
    if current == 1:
        await redis.expire(key, settings.rate_limit_window_seconds)
    if current > settings.rate_limit_requests:
        raise RateLimitError()
