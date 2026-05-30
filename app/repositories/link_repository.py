from datetime import UTC, datetime
from typing import cast

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.link import Link


class LinkRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, link_id: int) -> Link | None:
        return cast(Link | None, await self.db.get(Link, link_id))

    async def get_by_code(self, short_code: str) -> Link | None:
        return cast(Link | None, await self.db.scalar(select(Link).where(Link.short_code == short_code)))

    async def alias_exists(self, alias: str) -> bool:
        return await self.db.scalar(select(Link.id).where(Link.short_code == alias)) is not None

    async def create(self, link: Link) -> Link:
        self.db.add(link)
        await self.db.flush()
        return link

    async def list_for_user(
        self,
        user_id: int,
        page: int,
        per_page: int,
        search: str | None,
        status: str | None,
        sort: str,
    ) -> tuple[list[Link], int]:
        stmt: Select[tuple[Link]] = select(Link).where(Link.user_id == user_id)
        now = datetime.now(UTC)
        if search:
            needle = f"%{search}%"
            stmt = stmt.where(or_(Link.title.ilike(needle), Link.original_url.ilike(needle)))
        if status == "active":
            stmt = stmt.where(Link.is_active.is_(True), or_(Link.expiration_date.is_(None), Link.expiration_date > now))
        elif status == "expired":
            stmt = stmt.where(Link.expiration_date.is_not(None), Link.expiration_date <= now)
        elif status == "disabled":
            stmt = stmt.where(Link.is_active.is_(False))
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = int(await self.db.scalar(count_stmt) or 0)
        order_column = Link.total_clicks if sort == "total_clicks" else Link.created_at
        result = await self.db.scalars(stmt.order_by(order_column.desc()).offset((page - 1) * per_page).limit(per_page))
        return list(result), total

    async def delete(self, link: Link) -> None:
        await self.db.delete(link)
