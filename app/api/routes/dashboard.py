from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas.analytics import DashboardSummary
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def dashboard(user: CurrentUser, db: DbSession) -> DashboardSummary:
    return await AnalyticsService(db).dashboard(user.id)
