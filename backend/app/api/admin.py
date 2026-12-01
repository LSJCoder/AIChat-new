from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..database import get_db
from ..models import Conversation, Message, User
from ..schemas import UserOut
from ..security import hash_password
from .deps import require_admin

router = APIRouter()


class CreateUserIn(BaseModel):
    email: str
    password: str
    is_admin: bool = False


@router.get("/stats")
async def stats(
    _admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    user_count = await db.scalar(select(func.count(User.id)))
    conversation_count = await db.scalar(select(func.count(Conversation.id)))
    message_count = await db.scalar(select(func.count(Message.id)))
    return {
        "users": user_count,
        "conversations": conversation_count,
        "messages": message_count,
    }


@router.get("/users", response_model=list[UserOut])
async def list_users(
    _admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    return result.scalars().all()


@router.post("/users", response_model=UserOut, status_code=201)
async def create_user(
    payload: CreateUserIn,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    email = payload.email.lower()
    existing = await db.execute(select(User).where(User.email == email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="邮箱已被注册")
    user = User(
        email=email,
        hashed_password=hash_password(payload.password),
        is_admin=payload.is_admin,
    )
    db.add(user)
    await db.flush()
    return user


@router.patch("/users/{user_id}/toggle", response_model=UserOut)
async def toggle_user(
    user_id: str,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.is_active = not user.is_active
    await db.flush()
    return user


@router.get("/conversations")
async def admin_conversations(
    _admin: User = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Conversation)
        .options(selectinload(Conversation.user))
        .order_by(Conversation.updated_at.desc())
    )
    return [
        {
            "id": c.id,
            "title": c.title,
            "user_email": c.user.email if c.user else "",
            "updated_at": c.updated_at,
        }
        for c in result.scalars().all()
    ]
