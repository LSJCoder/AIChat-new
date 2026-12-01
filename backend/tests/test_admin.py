"""Admin API tests: stats, user management, and cross-user conversation view."""

import pytest

from app.security import create_access_token
from tests.conftest import make_user


@pytest.mark.asyncio
async def test_admin_user_management(client, db_session):
    admin_id = await make_user(db_session, "root@example.com", "secret123", is_admin=True)
    headers = {"Authorization": f"Bearer {create_access_token(admin_id)}"}

    created = await client.post(
        "/api/v1/admin/users",
        json={"email": "New@Example.com", "password": "secret123", "is_admin": False},
        headers=headers,
    )
    assert created.status_code == 201
    user = created.json()
    assert user["email"] == "new@example.com"
    assert user["is_admin"] is False

    duplicate = await client.post(
        "/api/v1/admin/users",
        json={"email": "new@example.com", "password": "secret123"},
        headers=headers,
    )
    assert duplicate.status_code == 409

    users = await client.get("/api/v1/admin/users", headers=headers)
    assert any(item["id"] == user["id"] for item in users.json())

    toggled = await client.patch(
        f"/api/v1/admin/users/{user['id']}/toggle", headers=headers
    )
    assert toggled.status_code == 200
    assert toggled.json()["is_active"] is False


@pytest.mark.asyncio
async def test_admin_stats_and_conversations(client, db_session):
    admin_id = await make_user(db_session, "admin2@example.com", "secret123", is_admin=True)
    user_id = await make_user(db_session, "member@example.com", "secret123")
    headers = {"Authorization": f"Bearer {create_access_token(admin_id)}"}
    user_headers = {"Authorization": f"Bearer {create_access_token(user_id)}"}

    await client.post(
        "/api/v1/conversations", json={"title": "成员对话"}, headers=user_headers
    )

    stats = await client.get("/api/v1/admin/stats", headers=headers)
    assert stats.status_code == 200
    assert stats.json()["users"] == 2
    assert stats.json()["conversations"] == 1

    conversations = await client.get("/api/v1/admin/conversations", headers=headers)
    assert conversations.status_code == 200
    assert conversations.json()[0]["user_email"] == "member@example.com"


@pytest.mark.asyncio
async def test_toggle_missing_user(client, db_session):
    admin_id = await make_user(db_session, "admin3@example.com", "secret123", is_admin=True)
    headers = {"Authorization": f"Bearer {create_access_token(admin_id)}"}
    response = await client.patch("/api/v1/admin/users/nope/toggle", headers=headers)
    assert response.status_code == 404
