# AI Assistant — 全栈 AI 对话应用

一个带后台、数据存储和前端的 AI 对话应用，开箱即可运行。

## 技术栈

| 层 | 技术 | 理由 |
| --- | --- | --- |
| 后端 | Python 3.11 + FastAPI | Python AI 生态最强，异步原生，SSE 流式简单 |
| ORM / 迁移 | SQLAlchemy 2.0 (async) + Alembic | 类型安全、异步支持、生产级迁移 |
| 数据校验 | Pydantic v2 | 与 FastAPI 深度集成，性能高 |
| 数据库 | SQLite（dev）/ PostgreSQL（prod） | 开发零配置，生产可平滑切换 |
| 认证 | JWT (python-jose) + bcrypt | 无状态、易扩展 |
| 前端 | Vue 3 + TypeScript + Pinia + Vue Router | Composition API + `<script setup>`，类型安全 |
| 构建/测试 | Vite 6 + Vitest | 快，HMR 好，单测/类型检查完备 |
| AI 接入 | 抽象 Provider：mock / OpenAI 兼容 | 离线可演示，一行配置切 DeepSeek/OpenAI |

## 目录结构

```
AI/
├── backend/                 # FastAPI 后台
│   ├── app/
│   │   ├── api/             # auth / conversations / chat / admin 路由
│   │   ├── ai/provider.py   # AI Provider 抽象（mock + OpenAI 兼容）
│   │   ├── services/        # 业务逻辑（ChatService）
│   │   ├── config.py        # 配置（Pydantic Settings）
│   │   ├── database.py      # 异步引擎 / 会话
│   │   ├── models.py        # User / Conversation / Message
│   │   ├── schemas.py       # 请求/响应模型
│   │   ├── security.py      # 密码哈希 + JWT
│   │   └── main.py          # 应用入口
│   ├── alembic/             # 数据库迁移
│   ├── tests/               # 后端测试（13 项通过）
│   └── requirements.txt
└── frontend/                # Vue 3 前端
    ├── src/
    │   ├── api/             # 请求封装 + SSE 流式客户端
    │   ├── components/      # 会话列表 / 消息气泡
    │   ├── composables/     # useChat（对话生命周期）
    │   ├── stores/          # Pinia 认证状态
    │   ├── views/           # 登录 / 对话 / 管理后台
    │   └── router/          # 路由与守卫
    └── tests/              # 前端测试（8 项通过）
```

## 快速启动

### 1. 后端

```bash
cd backend
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # 按需修改配置
.venv/bin/python -m uvicorn app.main:app --reload --port 8000
```

- 默认管理员：`admin@example.com` / `admin123`（首次启动自动创建，务必在 `.env` 修改）
- 健康检查：http://127.0.0.1:8000/health
- API 文档：http://127.0.0.1:8000/docs

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

- 开发地址：http://127.0.0.1:5173
- `/api` 请求自动代理到后端 `http://127.0.0.1:8000`

### 3. 接入真实 AI 模型

编辑 `backend/.env`：

```ini
AI_PROVIDER=openai-compatible
AI_API_KEY=你的密钥
AI_BASE_URL=https://api.deepseek.com
AI_MODEL=deepseek-chat
```

默认 `AI_PROVIDER=mock`，无需密钥即可离线演示逐字流式回复。支持任何 OpenAI 兼容接口（DeepSeek / OpenAI / 通义等）。

## API 一览

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| POST | `/api/v1/auth/register` | 注册 | 公开 |
| POST | `/api/v1/auth/login` | 登录（JSON 体） | 公开 |
| GET | `/api/v1/auth/me` | 当前用户 | 登录 |
| GET | `/api/v1/conversations` | 会话列表 | 登录 |
| POST | `/api/v1/conversations` | 新建会话 | 登录 |
| GET | `/api/v1/conversations/{id}` | 会话详情 | 登录（本人） |
| DELETE | `/api/v1/conversations/{id}` | 删除会话 | 登录（本人） |
| POST | `/api/v1/chat/{id}/messages` | 流式对话（SSE） | 登录（本人） |
| GET | `/api/v1/admin/stats` | 系统统计 | 管理员 |
| GET/POST | `/api/v1/admin/users` | 用户管理 | 管理员 |
| PATCH | `/api/v1/admin/users/{id}/toggle` | 启用/停用用户 | 管理员 |
| GET | `/api/v1/admin/conversations` | 全部会话 | 管理员 |

## 测试

```bash
# 后端
cd backend && .venv/bin/pytest -q          # 13 passed

# 前端
cd frontend && npm test                     # 8 passed
cd frontend && npm run build                # 类型检查 + 生产构建
```

## 生产部署提示

1. `.env` 中设置强随机 `SECRET_KEY`，修改默认管理员密码。
2. 数据库切换 PostgreSQL：安装 `asyncpg`，把 `DATABASE_URL` 改成 `postgresql+asyncpg://...`。
3. 用 `alembic revision --autogenerate -m "init"` + `alembic upgrade head` 管理表结构。
4. 前端 `npm run build` 生成 `dist/`，用 nginx 托管并将 `/api` 反代到后端。
5. `CORS_ORIGINS` 改成实际前端域名。
