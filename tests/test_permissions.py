from httpx import AsyncClient


async def _token(client: AsyncClient, email: str) -> str:
    await client.post("/auth/register", json={"email": email, "password": "password123"})
    response = await client.post("/auth/login", json={"email": email, "password": "password123"})
    return response.json()["access_token"]


async def test_users_cannot_access_other_users_links(client: AsyncClient) -> None:
    first = {"Authorization": f"Bearer {await _token(client, 'one@example.com')}"}
    second = {"Authorization": f"Bearer {await _token(client, 'two@example.com')}"}
    created = await client.post(
        "/links", headers=first, json={"original_url": "https://example.com/private", "custom_alias": "private"}
    )
    link_id = created.json()["id"]

    response = await client.get(f"/links/{link_id}", headers=second)
    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"
