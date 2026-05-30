from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from app.api.deps import DbSession, RedisDep
from app.services.redirect_service import RedirectService

router = APIRouter(tags=["redirect"])


@router.get("/r/{short_code}", status_code=307)
async def redirect(short_code: str, request: Request, db: DbSession, redis: RedisDep) -> RedirectResponse:
    ip = request.client.host if request.client else "unknown"
    destination = await RedirectService(db, redis).resolve(
        short_code=short_code,
        ip=ip,
        user_agent=request.headers.get("user-agent"),
        referrer=request.headers.get("referer"),
    )
    return RedirectResponse(destination, status_code=307)
