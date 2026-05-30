from fastapi import APIRouter, Query, Response

from app.api.deps import CurrentUser, DbSession
from app.schemas.link import LinkCreate, LinkList, LinkRead, LinkUpdate
from app.services.link_service import LinkService

router = APIRouter(prefix="/links", tags=["links"])


@router.post("", response_model=LinkRead, status_code=201)
async def create_link(payload: LinkCreate, user: CurrentUser, db: DbSession) -> LinkRead:
    return LinkRead.model_validate(await LinkService(db).create(user.id, payload))


@router.get("", response_model=LinkList)
async def list_links(
    user: CurrentUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    status: str | None = Query(default=None, pattern="^(active|expired|disabled)$"),
    sort: str = Query(default="created_at", pattern="^(created_at|total_clicks)$"),
) -> LinkList:
    items, total = await LinkService(db).list(user.id, page, per_page, search, status, sort)
    return LinkList(items=items, total=total, page=page, per_page=per_page)


@router.get("/{link_id}", response_model=LinkRead)
async def get_link(link_id: int, user: CurrentUser, db: DbSession) -> LinkRead:
    return LinkRead.model_validate(await LinkService(db).get_owned(user.id, link_id))


@router.patch("/{link_id}", response_model=LinkRead)
async def update_link(link_id: int, payload: LinkUpdate, user: CurrentUser, db: DbSession) -> LinkRead:
    return LinkRead.model_validate(await LinkService(db).update(user.id, link_id, payload))


@router.delete("/{link_id}", status_code=204)
async def delete_link(link_id: int, user: CurrentUser, db: DbSession) -> Response:
    await LinkService(db).delete(user.id, link_id)
    return Response(status_code=204)
