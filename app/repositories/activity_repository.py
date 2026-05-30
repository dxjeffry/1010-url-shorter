from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import ActivityLog


class ActivityRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add(self, user_id: int, action: str, message: str, link_id: int | None = None) -> ActivityLog:
        log = ActivityLog(user_id=user_id, link_id=link_id, action=action, message=message)
        self.db.add(log)
        await self.db.flush()
        return log

    async def list_for_user(self, user_id: int, limit: int = 50) -> list[ActivityLog]:
        result = await self.db.scalars(
            select(ActivityLog)
            .where(ActivityLog.user_id == user_id)
            .order_by(ActivityLog.created_at.desc())
            .limit(limit)
        )
        return list(result)
