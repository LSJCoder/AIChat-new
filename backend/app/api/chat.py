"""Chat streaming endpoint using Server-Sent Events."""

import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import User
from ..schemas import ChatIn
from ..services.chat_service import ChatService
from .deps import current_user

router = APIRouter()


@router.post("/{conversation_id}/messages")
async def chat(
    conversation_id: str,
    payload: ChatIn,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ChatService(db)

    async def event_stream():
        try:
            async for delta in service.stream_reply(
                conversation_id, user.id, payload.content
            ):
                yield "data: " + json.dumps({"delta": delta}, ensure_ascii=False) + "\n\n"
            yield "data: " + json.dumps({"done": True}) + "\n\n"
        except ValueError as exc:
            yield "data: " + json.dumps({"error": str(exc)}, ensure_ascii=False) + "\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
