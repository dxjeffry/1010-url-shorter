from datetime import datetime

from pydantic import BaseModel


class ActivityRead(BaseModel):
    id: int
    user_id: int
    link_id: int | None
    action: str
    message: str
    created_at: datetime

    model_config = {"from_attributes": True}
