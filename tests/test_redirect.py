from datetime import UTC, datetime, timedelta

from httpx import AsyncClient

from tests.conftest import create_link


async def test_redirect_tracks_click(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    link = await create_link(client, auth_headers, custom_alias="goo")
    response = await client.get("/r/goo", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == link["original_url"]

    fetched = await client.get(f"/links/{link['id']}", headers=auth_headers)
    assert fetched.json()["total_clicks"] == 1


async def test_expired_link_returns_410(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    expired = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    await create_link(client, auth_headers, custom_alias="old", expiration_date=expired)
    response = await client.get("/r/old", follow_redirects=False)
    assert response.status_code == 410
    assert response.json()["code"] == "EXPIRED_LINK"


async def test_disabled_link_returns_403(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    link = await create_link(client, auth_headers, custom_alias="off")
    await client.patch(f"/links/{link['id']}", headers=auth_headers, json={"is_active": False})
    response = await client.get("/r/off", follow_redirects=False)
    assert response.status_code == 403
    assert response.json()["code"] == "DISABLED_LINK"
