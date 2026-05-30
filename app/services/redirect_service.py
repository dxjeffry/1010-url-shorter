import json
from datetime import UTC, datetime

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import DisabledLinkError, ExpiredLinkError, NotFoundError
from app.models.click import Click
from app.repositories.click_repository import ClickRepository
from app.repositories.link_repository import LinkRepository
from app.services.rate_limit_service import RateLimitService
from app.utils.hashing import hash_ip
from app.utils.user_agent import parse_user_agent


def _as_aware_utc(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


class RedirectService:
    def __init__(self, db: AsyncSession, redis: Redis) -> None:
        self.db = db
        self.redis = redis
        self.links = LinkRepository(db)
        self.clicks = ClickRepository(db)
        self.rate_limit = RateLimitService(redis)

    async def resolve(self, short_code: str, ip: str, user_agent: str | None, referrer: str | None) -> str:
        await self.rate_limit.check_redirect(ip)
        cache_key = f"link:{short_code}"
        cached = await self.redis.get(cache_key)
        link = None
        if cached:
            data = json.loads(cached)
            link = await self.links.get(int(data["id"]))
        if link is None:
            link = await self.links.get_by_code(short_code)
            if link is None:
                raise NotFoundError("Link not found")
            await self.redis.setex(cache_key, 300, json.dumps({"id": link.id}))
        if not link.is_active:
            raise DisabledLinkError()
        if link.expiration_date and _as_aware_utc(link.expiration_date) <= datetime.now(UTC):
            raise ExpiredLinkError()
        device, browser, os = parse_user_agent(user_agent)
        click = Click(
            link_id=link.id,
            ip_hash=hash_ip(ip),
            user_agent=user_agent,
            referrer=referrer,
            country="Unknown",
            device_type=device,
            browser=browser,
            operating_system=os,
        )
        await self.clicks.create(click)
        link.total_clicks += 1
        await self.db.commit()
        return link.original_url
