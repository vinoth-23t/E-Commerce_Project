import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


# ── Auth ──────────────────────────────────────────────────────────────

async def register_user(client: AsyncClient, email="test@example.com", password="pass1234"):
    return await client.post("/api/v1/auth/register", json={
        "email": email, "password": password, "full_name": "Test User",
    })


async def login_user(client: AsyncClient, email="test@example.com", password="pass1234"):
    resp = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return resp.json()["access_token"]


async def auth_header(client: AsyncClient, email="test@example.com", password="pass1234"):
    await register_user(client, email, password)
    token = await login_user(client, email, password)
    return {"Authorization": f"Bearer {token}"}


class TestAuth:
    async def test_register(self, client: AsyncClient):
        resp = await register_user(client)
        assert resp.status_code == 201
        assert resp.json()["email"] == "test@example.com"

    async def test_register_duplicate(self, client: AsyncClient):
        await register_user(client)
        resp = await register_user(client)
        assert resp.status_code == 409

    async def test_login_success(self, client: AsyncClient):
        await register_user(client)
        resp = await client.post("/api/v1/auth/login", json={
            "email": "test@example.com", "password": "pass1234",
        })
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    async def test_login_bad_password(self, client: AsyncClient):
        await register_user(client)
        resp = await client.post("/api/v1/auth/login", json={
            "email": "test@example.com", "password": "wrong",
        })
        assert resp.status_code == 401


# ── Products (public listing) ────────────────────────────────────────

class TestProducts:
    async def test_list_empty(self, client: AsyncClient):
        resp = await client.get("/api/v1/products")
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    async def test_create_requires_auth(self, client: AsyncClient):
        resp = await client.post("/api/v1/products", json={
            "name": "Widget", "price": 9.99,
        })
        assert resp.status_code == 401


# ── Cart ──────────────────────────────────────────────────────────────

class TestCart:
    async def test_view_empty_cart(self, client: AsyncClient):
        headers = await auth_header(client, "cart@example.com", "pass1234")
        resp = await client.get("/api/v1/cart", headers=headers)
        assert resp.status_code == 200
        assert resp.json()["items"] == []


# ── Orders ────────────────────────────────────────────────────────────

class TestOrders:
    async def test_place_order_empty_cart(self, client: AsyncClient):
        headers = await auth_header(client, "order@example.com", "pass1234")
        resp = await client.post("/api/v1/orders", headers=headers)
        assert resp.status_code == 400


# ── Health ────────────────────────────────────────────────────────────

class TestHealth:
    async def test_health(self, client: AsyncClient):
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}
