"""AI provider abstraction: offline mock or OpenAI-compatible streaming API."""

import json
from abc import ABC, abstractmethod
from typing import AsyncIterator

import httpx

from ..config import get_settings

settings = get_settings()


class AIProvider(ABC):
    @abstractmethod
    async def stream(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        """Yield response text deltas for the given chat messages."""
        raise NotImplementedError


class MockProvider(AIProvider):
    """Deterministic offline provider so the app runs without any API key."""

    async def stream(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        user_text = next(
            (m["content"] for m in reversed(messages) if m["role"] == "user"), ""
        )
        reply = (
            "这是一个离线演示回复。你刚才说的是："
            + user_text
            + "\n\n在后端 .env 中设置 AI_PROVIDER=openai-compatible、"
            "AI_API_KEY 和 AI_BASE_URL 即可接入 DeepSeek / OpenAI 等真实模型。"
        )
        for char in reply:
            yield char


class OpenAICompatibleProvider(AIProvider):
    """Streams from any OpenAI-compatible /chat/completions endpoint."""

    async def stream(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        if not settings.ai_api_key:
            yield "未配置 AI_API_KEY，请在后端 .env 中设置后再调用真实模型。"
            return

        url = f"{settings.ai_base_url.rstrip('/')}/chat/completions"
        payload = {
            "model": settings.ai_model,
            "messages": messages,
            "stream": True,
        }
        headers = {
            "Authorization": f"Bearer {settings.ai_api_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream("POST", url, json=payload, headers=headers) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if not data or data == "[DONE]":
                        break
                    try:
                        event = json.loads(data)
                        delta = event["choices"][0].get("delta", {})
                        content = delta.get("content")
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError, IndexError, TypeError):
                        continue


def get_provider() -> AIProvider:
    if settings.ai_provider.lower() in {"openai", "openai-compatible", "deepseek"}:
        return OpenAICompatibleProvider()
    return MockProvider()
