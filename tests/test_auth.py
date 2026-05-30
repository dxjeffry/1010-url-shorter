from httpx import AsyncClient


async def test_registration_login_and_current_user(client: AsyncClient) -> None:
    response = await client.post("/auth/register", json={"email": "a@example.com", "password": "password123"})
    assert response.status_code == 201
    assert response.json()["email"] == "a@example.com"

    login = await client.post("/auth/login", json={"email": "a@example.com", "password": "password123"})
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = await client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "a@example.com"


async def test_duplicate_registration_rejected(client: AsyncClient) -> None:
    payload = {"email": "a@example.com", "password": "password123"}
    await client.post("/auth/register", json=payload)
    response = await client.post("/auth/register", json=payload)
    assert response.status_code == 409
    assert response.json()["code"] == "EMAIL_ALREADY_REGISTERED"
