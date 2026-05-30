from redis.asyncio import Redis

from app.core.rate_limit import enforce_rate_limit


class RateLimitService:
    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    async def check_redirect(self, ip: str) -> None:
        await enforce_rate_limit(self.redis, f"redirect:{ip}")
