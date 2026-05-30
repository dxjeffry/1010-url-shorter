from datetime import date, datetime

from pydantic import BaseModel


class MetricItem(BaseModel):
    key: str
    count: int


class ClickRead(BaseModel):
    id: int
    link_id: int
    clicked_at: datetime
    ip_hash: str
    user_agent: str | None
    referrer: str | None
    country: str | None
    device_type: str | None
    browser: str | None
    operating_system: str | None

    model_config = {"from_attributes": True}


class AnalyticsSummary(BaseModel):
    total_clicks: int
    unique_clicks: int
    clicks_today: int
    clicks_last_7_days: int
    clicks_last_30_days: int
    top_referrers: list[MetricItem]
    top_countries: list[MetricItem]
    top_devices: list[MetricItem]
    top_browsers: list[MetricItem]


class TimeseriesPoint(BaseModel):
    day: date
    clicks: int


class DashboardSummary(BaseModel):
    total_links: int
    active_links: int
    expired_links: int
    disabled_links: int
    total_clicks_across_all_links: int
    top_links_by_clicks: list[dict[str, int | str]]
    recent_clicks: list[ClickRead]
