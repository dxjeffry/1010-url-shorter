from datetime import UTC, date, datetime, timedelta
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.click import Click
from app.models.link import Link


class ClickRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, click: Click) -> Click:
        self.db.add(click)
        await self.db.flush()
        return click

    async def list_for_link(self, link_id: int, page: int, per_page: int) -> tuple[list[Click], int]:
        total = int(await self.db.scalar(select(func.count()).select_from(Click).where(Click.link_id == link_id)) or 0)
        result = await self.db.scalars(
            select(Click)
            .where(Click.link_id == link_id)
            .order_by(Click.clicked_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        )
        return list(result), total

    async def summary(self, link_id: int) -> dict[str, Any]:
        now = datetime.now(UTC)
        today = datetime.combine(date.today(), datetime.min.time(), tzinfo=UTC)
        total = int(await self.db.scalar(select(func.count()).select_from(Click).where(Click.link_id == link_id)) or 0)
        unique = int(
            await self.db.scalar(select(func.count(func.distinct(Click.ip_hash))).where(Click.link_id == link_id)) or 0
        )
        counts = []
        for start in (today, now - timedelta(days=7), now - timedelta(days=30)):
            counts.append(
                int(
                    await self.db.scalar(
                        select(func.count())
                        .select_from(Click)
                        .where(Click.link_id == link_id, Click.clicked_at >= start)
                    )
                    or 0
                )
            )
        return {"total": total, "unique": unique, "today": counts[0], "last_7": counts[1], "last_30": counts[2]}

    async def top_values(self, link_id: int, column: Any, limit: int = 5) -> list[tuple[str, int]]:
        rows = await self.db.execute(
            select(func.coalesce(column, "direct"), func.count())
            .where(Click.link_id == link_id)
            .group_by(column)
            .order_by(desc(func.count()))
            .limit(limit)
        )
        return [(str(key), int(count)) for key, count in rows.all()]

    async def timeseries(self, link_id: int) -> list[tuple[date, int]]:
        rows = await self.db.execute(
            select(func.date(Click.clicked_at), func.count())
            .where(Click.link_id == link_id)
            .group_by(func.date(Click.clicked_at))
            .order_by(func.date(Click.clicked_at))
        )
        result: list[tuple[date, int]] = []
        for day, count in rows.all():
            parsed_day = day if isinstance(day, date) else date.fromisoformat(str(day))
            result.append((parsed_day, int(count)))
        return result

    async def recent_for_user(self, user_id: int, limit: int = 10) -> list[Click]:
        result = await self.db.scalars(
            select(Click).join(Link).where(Link.user_id == user_id).order_by(Click.clicked_at.desc()).limit(limit)
        )
        return list(result)
