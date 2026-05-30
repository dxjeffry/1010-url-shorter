from fastapi import APIRouter, Query

from app.api.deps import CurrentUser, DbSession
from app.schemas.analytics import AnalyticsSummary, ClickRead, TimeseriesPoint
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/links/{link_id}/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
async def summary(link_id: int, user: CurrentUser, db: DbSession) -> AnalyticsSummary:
    return await AnalyticsService(db).summary(user.id, link_id)


@router.get("/clicks", response_model=list[ClickRead])
async def clicks(
    link_id: int, user: CurrentUser, db: DbSession, page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=100)
) -> list[ClickRead]:
    items, _ = await AnalyticsService(db).clicks_for_link(user.id, link_id, page, per_page)
    return [ClickRead.model_validate(item) for item in items]


@router.get("/timeseries", response_model=list[TimeseriesPoint])
async def timeseries(link_id: int, user: CurrentUser, db: DbSession) -> list[TimeseriesPoint]:
    return await AnalyticsService(db).timeseries(user.id, link_id)
