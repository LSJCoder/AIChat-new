from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import User
from ..schemas import (
    ConversationCreate,
    ConversationDetail,
    ConversationOut,
)
from ..services.chat_service import ChatService
from .deps import current_user

router = APIRouter()


@router.get("", response_model=list[ConversationOut])
async def list_conversations(
    user: User = Depends(current_user), db: AsyncSession = Depends(get_db)
):
    return await ChatService(db).list_conversations(user.id)


@router.post(
    "", response_model=ConversationOut, status_code=status.HTTP_201_CREATED
)
async def create_conversation(
    payload: ConversationCreate,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    conversation = await ChatService(db).create_conversation(user.id, payload.title)
    return ConversationOut(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=0,
    )


@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(
    conversation_id: str,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    conversation = await ChatService(db).get_detail(conversation_id, user.id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="对话不存在")
    return conversation


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: str,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_db),
):
    if not await ChatService(db).delete_conversation(conversation_id, user.id):
        raise HTTPException(status_code=404, detail="对话不存在")
