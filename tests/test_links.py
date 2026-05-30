from httpx import AsyncClient

from tests.conftest import create_link


async def test_create_duplicate_alias_list_update_delete(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    link = await create_link(client, auth_headers, custom_alias="docs")
    assert link["short_code"] == "docs"

    duplicate = await client.post(
        "/links", headers=auth_headers, json={"original_url": "https://example.com/x", "custom_alias": "docs"}
    )
    assert duplicate.status_code == 409

    listing = await client.get("/links?search=Example&sort=created_at", headers=auth_headers)
    assert listing.status_code == 200
    assert listing.json()["total"] == 1

    updated = await client.patch(
        f"/links/{link['id']}", headers=auth_headers, json={"title": "Updated", "is_active": False}
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated"
    assert updated.json()["is_active"] is False

    disabled = await client.get("/links?status=disabled", headers=auth_headers)
    assert disabled.json()["total"] == 1

    deleted = await client.delete(f"/links/{link['id']}", headers=auth_headers)
    assert deleted.status_code == 204
