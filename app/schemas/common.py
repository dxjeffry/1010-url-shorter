from pydantic import BaseModel


class ErrorResponse(BaseModel):
    detail: str
    code: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
