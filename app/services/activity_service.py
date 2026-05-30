from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import ActivityLog
from app.repositories.activity_repository import ActivityRepository


class ActivityService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = ActivityRepository(db)

    async def log(self, user_id: int, action: str, message: str, link_id: int | None = None) -> None:
        await self.repo.add(user_id=user_id, action=action, message=message, link_id=link_id)

    async def list(self, user_id: int) -> list[ActivityLog]:
        return await self.repo.list_for_user(user_id)
