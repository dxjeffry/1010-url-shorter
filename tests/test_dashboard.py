from httpx import AsyncClient

from tests.conftest import create_link


async def test_dashboard_summary(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    await create_link(client, auth_headers, custom_alias="dash")
    await client.get("/r/dash", follow_redirects=False)

    response = await client.get("/dashboard/summary", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_links"] == 1
    assert data["total_clicks_across_all_links"] == 1
    assert data["top_links_by_clicks"][0]["short_code"] == "dash"
    assert len(data["recent_clicks"]) == 1
