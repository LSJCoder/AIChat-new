"""Chat business logic: persistence plus provider streaming."""

from typing import AsyncIterator

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..ai.provider import get_provider
from ..models import Conversation, Message


class ChatService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_conversations(self, user_id: str) -> list[dict]:
        result = await self.db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        )
        conversations = result.scalars().all()
        if not conversations:
            return []

        # One grouped query avoids an N+1 lookup for message counts.
        count_result = await self.db.execute(
            select(Message.conversation_id, func.count(Message.id))
            .where(Message.conversation_id.in_([c.id for c in conversations]))
            .group_by(Message.conversation_id)
        )
        counts = dict(count_result.all())
        return [
            {
                "id": c.id,
                "title": c.title,
                "created_at": c.created_at,
                "updated_at": c.updated_at,
                "message_count": counts.get(c.id, 0),
            }
            for c in conversations
        ]

    async def get_detail(self, conversation_id: str, user_id: str) -> Conversation | None:
        result = await self.db.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(Conversation.id == conversation_id, Conversation.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_conversation(self, user_id: str, title: str) -> Conversation:
        conversation = Conversation(user_id=user_id, title=title or "新对话")
        self.db.add(conversation)
        await self.db.flush()
        return conversation

    async def delete_conversation(self, conversation_id: str, user_id: str) -> bool:
        result = await self.db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id, Conversation.user_id == user_id
            )
        )
        conversation = result.scalar_one_or_none()
        if conversation is None:
            return False
        await self.db.delete(conversation)
        return True

    async def stream_reply(
        self, conversation_id: str, user_id: str, content: str
    ) -> AsyncIterator[str]:
        conversation = await self.get_detail(conversation_id, user_id)
        if conversation is None:
            raise ValueError("CONVERSATION_NOT_FOUND")

        history = [
            {"role": message.role, "content": message.content}
            for message in conversation.messages
        ]
        history.append({"role": "user", "content": content})

        self.db.add(
            Message(conversation_id=conversation.id, role="user", content=content)
        )
        assistant_message = Message(
            conversation_id=conversation.id, role="assistant", content=""
        )
        self.db.add(assistant_message)
        await self.db.flush()

        collected: list[str] = []
        async for delta in get_provider().stream(history):
            collected.append(delta)
            yield delta

        assistant_message.content = "".join(collected)
        if conversation.title == "新对话" and content.strip():
            conversation.title = content.strip()[:30]
        await self.db.flush()
