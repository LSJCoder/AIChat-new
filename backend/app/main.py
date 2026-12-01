from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from .api import admin, auth, chat, conversations
from .config import get_settings
from .database import AsyncSessionLocal, Base, engine
from .models import User
from .security import hash_password

settings = get_settings()


async def _ensure_admin() -> None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.email == settings.admin_email.lower()))
        if result.scalar_one_or_none() is None:
            db.add(
                User(
                    email=settings.admin_email.lower(),
                    hashed_password=hash_password(settings.admin_password),
                    is_admin=True,
                )
            )
            await db.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await _ensure_admin()
    yield
    await engine.dispose()


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api/v1"
app.include_router(auth.router, prefix=f"{api_prefix}/auth", tags=["认证"])
app.include_router(
    conversations.router, prefix=f"{api_prefix}/conversations", tags=["对话"]
)
app.include_router(chat.router, prefix=f"{api_prefix}/chat", tags=["聊天"])
app.include_router(admin.router, prefix=f"{api_prefix}/admin", tags=["管理"])


@app.get("/health", tags=["系统"])
async def health():
    return {"status": "ok"}
