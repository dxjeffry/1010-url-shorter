from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas.activity import ActivityRead
from app.services.activity_service import ActivityService

router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("", response_model=list[ActivityRead])
async def activity(user: CurrentUser, db: DbSession) -> list[ActivityRead]:
    return [ActivityRead.model_validate(item) for item in await ActivityService(db).list(user.id)]
