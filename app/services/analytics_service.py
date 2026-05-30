from datetime import UTC, datetime

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.click import Click
from app.models.link import Link
from app.repositories.click_repository import ClickRepository
from app.repositories.link_repository import LinkRepository
from app.schemas.analytics import AnalyticsSummary, DashboardSummary, MetricItem, TimeseriesPoint


class AnalyticsService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.links = LinkRepository(db)
        self.clicks = ClickRepository(db)

    async def _owned_link(self, user_id: int, link_id: int) -> Link:
        link = await self.links.get(link_id)
        if link is None:
            raise NotFoundError("Link not found")
        if link.user_id != user_id:
            raise ForbiddenError("You cannot access this link")
        return link

    async def summary(self, user_id: int, link_id: int) -> AnalyticsSummary:
        await self._owned_link(user_id, link_id)
        stats = await self.clicks.summary(link_id)
        return AnalyticsSummary(
            total_clicks=stats["total"],
            unique_clicks=stats["unique"],
            clicks_today=stats["today"],
            clicks_last_7_days=stats["last_7"],
            clicks_last_30_days=stats["last_30"],
            top_referrers=[
                MetricItem(key=k, count=v) for k, v in await self.clicks.top_values(link_id, Click.referrer)
            ],
            top_countries=[MetricItem(key=k, count=v) for k, v in await self.clicks.top_values(link_id, Click.country)],
            top_devices=[
                MetricItem(key=k, count=v) for k, v in await self.clicks.top_values(link_id, Click.device_type)
            ],
            top_browsers=[MetricItem(key=k, count=v) for k, v in await self.clicks.top_values(link_id, Click.browser)],
        )

    async def clicks_for_link(self, user_id: int, link_id: int, page: int, per_page: int) -> tuple[list[Click], int]:
        await self._owned_link(user_id, link_id)
        return await self.clicks.list_for_link(link_id, page, per_page)

    async def timeseries(self, user_id: int, link_id: int) -> list[TimeseriesPoint]:
        await self._owned_link(user_id, link_id)
        return [TimeseriesPoint(day=day, clicks=count) for day, count in await self.clicks.timeseries(link_id)]

    async def dashboard(self, user_id: int) -> DashboardSummary:
        now = datetime.now(UTC)
        total_links = int(
            await self.db.scalar(select(func.count()).select_from(Link).where(Link.user_id == user_id)) or 0
        )
        active = int(
            await self.db.scalar(
                select(func.count())
                .select_from(Link)
                .where(
                    Link.user_id == user_id,
                    Link.is_active.is_(True),
                    or_(Link.expiration_date.is_(None), Link.expiration_date > now),
                )
            )
            or 0
        )
        expired = int(
            await self.db.scalar(
                select(func.count())
                .select_from(Link)
                .where(Link.user_id == user_id, Link.expiration_date.is_not(None), Link.expiration_date <= now)
            )
            or 0
        )
        disabled = int(
            await self.db.scalar(
                select(func.count()).select_from(Link).where(Link.user_id == user_id, Link.is_active.is_(False))
            )
            or 0
        )
        total_clicks = int(
            await self.db.scalar(select(func.coalesce(func.sum(Link.total_clicks), 0)).where(Link.user_id == user_id))
            or 0
        )
        top_rows = await self.db.scalars(
            select(Link).where(Link.user_id == user_id).order_by(Link.total_clicks.desc()).limit(5)
        )
        top_links = [
            {"id": link.id, "short_code": link.short_code, "title": link.title or "", "total_clicks": link.total_clicks}
            for link in top_rows
        ]
        return DashboardSummary(
            total_links=total_links,
            active_links=active,
            expired_links=expired,
            disabled_links=disabled,
            total_clicks_across_all_links=total_clicks,
            top_links_by_clicks=top_links,
            recent_clicks=await self.clicks.recent_for_user(user_id),
        )
