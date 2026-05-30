from httpx import AsyncClient

from tests.conftest import create_link


async def test_analytics_summary_clicks_and_timeseries(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    link = await create_link(client, auth_headers, custom_alias="stats")
    await client.get(
        "/r/stats", follow_redirects=False, headers={"user-agent": "Chrome on Linux", "referer": "https://ref.example"}
    )

    summary = await client.get(f"/links/{link['id']}/analytics/summary", headers=auth_headers)
    assert summary.status_code == 200
    data = summary.json()
    assert data["total_clicks"] == 1
    assert data["unique_clicks"] == 1
    assert data["top_browsers"][0]["key"] == "Chrome"

    clicks = await client.get(f"/links/{link['id']}/analytics/clicks", headers=auth_headers)
    assert clicks.status_code == 200
    assert len(clicks.json()) == 1

    timeseries = await client.get(f"/links/{link['id']}/analytics/timeseries", headers=auth_headers)
    assert timeseries.status_code == 200
    assert timeseries.json()[0]["clicks"] == 1
