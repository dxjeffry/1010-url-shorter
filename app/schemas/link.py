from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, field_serializer


class LinkCreate(BaseModel):
    original_url: HttpUrl
    custom_alias: str | None = Field(default=None, min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    title: str | None = Field(default=None, max_length=255)
    expiration_date: datetime | None = None

    @field_serializer("original_url")
    def serialize_url(self, value: HttpUrl) -> str:
        return str(value)


class LinkUpdate(BaseModel):
    original_url: HttpUrl | None = None
    title: str | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    expiration_date: datetime | None = None

    @field_serializer("original_url")
    def serialize_url(self, value: HttpUrl | None) -> str | None:
        return str(value) if value else None


class LinkRead(BaseModel):
    id: int
    user_id: int
    original_url: str
    short_code: str
    custom_alias: str | None
    title: str | None
    is_active: bool
    expiration_date: datetime | None
    total_clicks: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LinkList(BaseModel):
    items: list[LinkRead]
    total: int
    page: int
    per_page: int
