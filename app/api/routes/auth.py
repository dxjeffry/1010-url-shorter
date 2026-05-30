from fastapi import APIRouter

from app.api.deps import DbSession
from app.schemas.auth import LoginRequest, RegisterRequest
from app.schemas.common import TokenResponse
from app.schemas.user import UserRead
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=201)
async def register(payload: RegisterRequest, db: DbSession) -> UserRead:
    return UserRead.model_validate(await AuthService(db).register(payload))


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    token = await AuthService(db).login(payload)
    return TokenResponse(access_token=token)
