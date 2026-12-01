"""Auth flow tests: register, login, /me, and authorization guards."""

import pytest

from app.security import create_access_token
from tests.conftest import make_user


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_register_returns_token(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "Alice@Example.com", "password": "secret123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["user"]["email"] == "alice@example.com"
    assert data["user"]["is_admin"] is False
    assert data["access_token"]


@pytest.mark.asyncio
async def test_register_duplicate_conflict(client):
    payload = {"email": "dup@example.com", "password": "secret123"}
    assert (await client.post("/api/v1/auth/register", json=payload)).status_code == 201
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_login_ok_and_wrong_password(client):
    await client.post(
        "/api/v1/auth/register",
        json={"email": "login@example.com", "password": "secret123"},
    )
    ok = await client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "secret123"},
    )
    assert ok.status_code == 200
    assert ok.json()["access_token"]

    bad = await client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "wrong"},
    )
    assert bad.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_valid_token(client):
    missing = await client.get("/api/v1/auth/me")
    assert missing.status_code == 401

    invalid = await client.get(
        "/api/v1/auth/me", headers={"Authorization": "Bearer garbage"}
    )
    assert invalid.status_code == 401

    registered = await client.post(
        "/api/v1/auth/register",
        json={"email": "me@example.com", "password": "secret123"},
    )
    token = registered.json()["access_token"]
    me = await client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert me.status_code == 200
    assert me.json()["email"] == "me@example.com"


@pytest.mark.asyncio
async def test_admin_endpoint_requires_admin(client, db_session):
    user_id = await make_user(db_session, "plain@example.com", "secret123")
    token = create_access_token(user_id)
    headers = {"Authorization": f"Bearer {token}"}

    denied = await client.get("/api/v1/admin/stats", headers=headers)
    assert denied.status_code == 403

    admin_id = await make_user(db_session, "boss@example.com", "secret123", is_admin=True)
    admin_token = create_access_token(admin_id)
    allowed = await client.get(
        "/api/v1/admin/stats",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert allowed.status_code == 200
