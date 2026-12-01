"""Conversation CRUD and streaming chat tests using the offline mock provider."""

import json

import pytest

from app.security import create_access_token
from tests.conftest import make_user


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def parse_sse(body: str) -> list[dict]:
    frames = []
    for chunk in body.split("\n\n"):
        chunk = chunk.strip()
        if chunk.startswith("data:"):
            frames.append(json.loads(chunk[5:].strip()))
    return frames


@pytest.mark.asyncio
async def test_conversation_lifecycle(client, db_session):
    user_id = await make_user(db_session, "chat@example.com", "secret123")
    headers = auth_header(create_access_token(user_id))

    created = await client.post(
        "/api/v1/conversations", json={"title": "测试"}, headers=headers
    )
    assert created.status_code == 201
    conv = created.json()
    assert conv["title"] == "测试"
    assert conv["message_count"] == 0

    listed = await client.get("/api/v1/conversations", headers=headers)
    assert listed.status_code == 200
    assert any(item["id"] == conv["id"] for item in listed.json())

    detail = await client.get(f"/api/v1/conversations/{conv['id']}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["messages"] == []

    deleted = await client.delete(f"/api/v1/conversations/{conv['id']}", headers=headers)
    assert deleted.status_code == 204
    missing = await client.get(f"/api/v1/conversations/{conv['id']}", headers=headers)
    assert missing.status_code == 404


@pytest.mark.asyncio
async def test_stream_reply_persists_messages(client, db_session):
    user_id = await make_user(db_session, "stream@example.com", "secret123")
    headers = auth_header(create_access_token(user_id))

    created = await client.post("/api/v1/conversations", json={}, headers=headers)
    conv_id = created.json()["id"]

    response = await client.post(
        f"/api/v1/chat/{conv_id}/messages",
        json={"content": "你好", "stream": True},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")

    frames = parse_sse(response.text)
    deltas = [frame["delta"] for frame in frames if "delta" in frame]
    assert "".join(deltas)
    assert frames[-1] == {"done": True}

    detail = await client.get(f"/api/v1/conversations/{conv_id}", headers=headers)
    messages = detail.json()["messages"]
    assert [m["role"] for m in messages] == ["user", "assistant"]
    assert messages[0]["content"] == "你好"
    assert messages[1]["content"] == "".join(deltas)

    listed = await client.get("/api/v1/conversations", headers=headers)
    assert listed.json()[0]["message_count"] == 2
    assert listed.json()[0]["title"] == "你好"


@pytest.mark.asyncio
async def test_stream_missing_conversation_returns_error_frame(client, db_session):
    user_id = await make_user(db_session, "missing@example.com", "secret123")
    headers = auth_header(create_access_token(user_id))

    response = await client.post(
        "/api/v1/chat/does-not-exist/messages",
        json={"content": "hi"},
        headers=headers,
    )
    frames = parse_sse(response.text)
    assert frames and "error" in frames[-1]


@pytest.mark.asyncio
async def test_cannot_access_other_users_conversation(client, db_session):
    owner = await make_user(db_session, "owner@example.com", "secret123")
    intruder = await make_user(db_session, "intruder@example.com", "secret123")

    created = await client.post(
        "/api/v1/conversations",
        json={},
        headers=auth_header(create_access_token(owner)),
    )
    conv_id = created.json()["id"]

    denied = await client.get(
        f"/api/v1/conversations/{conv_id}",
        headers=auth_header(create_access_token(intruder)),
    )
    assert denied.status_code == 404
