from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import DuplicateAliasError, ForbiddenError, NotFoundError
from app.models.link import Link
from app.repositories.link_repository import LinkRepository
from app.schemas.link import LinkCreate, LinkUpdate
from app.services.activity_service import ActivityService
from app.utils.short_code import generate_short_code


class LinkService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.links = LinkRepository(db)
        self.activity = ActivityService(db)

    async def create(self, user_id: int, payload: LinkCreate) -> Link:
        short_code = payload.custom_alias or generate_short_code()
        if await self.links.alias_exists(short_code):
            raise DuplicateAliasError()
        while payload.custom_alias is None and await self.links.alias_exists(short_code):
            short_code = generate_short_code()
        link = Link(
            user_id=user_id,
            original_url=str(payload.original_url),
            short_code=short_code,
            custom_alias=payload.custom_alias,
            title=payload.title,
            expiration_date=payload.expiration_date,
        )
        await self.links.create(link)
        await self.activity.log(user_id, "link_created", "Link created", link.id)
        if payload.custom_alias:
            await self.activity.log(user_id, "custom_alias_used", "Custom alias used", link.id)
        await self.db.commit()
        await self.db.refresh(link)
        return link

    async def list(
        self, user_id: int, page: int, per_page: int, search: str | None, status: str | None, sort: str
    ) -> tuple[list[Link], int]:
        return await self.links.list_for_user(user_id, page, per_page, search, status, sort)

    async def get_owned(self, user_id: int, link_id: int) -> Link:
        link = await self.links.get(link_id)
        if link is None:
            raise NotFoundError("Link not found")
        if link.user_id != user_id:
            raise ForbiddenError("You cannot access this link")
        return link

    async def update(self, user_id: int, link_id: int, payload: LinkUpdate) -> Link:
        link = await self.get_owned(user_id, link_id)
        before_active = link.is_active
        data = payload.model_dump(exclude_unset=True)
        if "original_url" in data and data["original_url"] is not None:
            link.original_url = str(payload.original_url)
        if "title" in data:
            link.title = payload.title
        if "is_active" in data and payload.is_active is not None:
            link.is_active = payload.is_active
        if "expiration_date" in data:
            link.expiration_date = payload.expiration_date
        link.updated_at = datetime.now(UTC)
        await self.activity.log(user_id, "link_updated", "Link updated", link.id)
        if before_active and not link.is_active:
            await self.activity.log(user_id, "link_disabled", "Link disabled", link.id)
        if not before_active and link.is_active:
            await self.activity.log(user_id, "link_enabled", "Link enabled", link.id)
        await self.db.commit()
        await self.db.refresh(link)
        return link

    async def delete(self, user_id: int, link_id: int) -> None:
        link = await self.get_owned(user_id, link_id)
        await self.activity.log(user_id, "link_deleted", "Link deleted", link.id)
        await self.links.delete(link)
        await self.db.commit()
