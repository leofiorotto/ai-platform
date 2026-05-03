from __future__ import annotations

import json
from typing import AsyncGenerator

try:
    from openai import AsyncOpenAI
except ImportError as e:
    raise ImportError(
        "El paquete 'openai' no está instalado. Instalalo con: pip install openai"
    ) from e

from llm.base import GenerateResult, LLMProvider, ToolCall
from core.config import settings


class OpenAIProvider(LLMProvider):
    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not set in .env")
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.default_model = settings.openai_default_model
        self.max_tokens = settings.openai_max_tokens

    async def generate(self, messages: list[dict], model: str | None = None) -> str:
        response = await self.client.chat.completions.create(
            model=model or self.default_model,
            messages=messages,
            max_tokens=self.max_tokens,
            stream=False,
        )
        return response.choices[0].message.content

    async def stream(self, messages: list[dict], model: str | None = None) -> AsyncGenerator[str, None]:
        response = await self.client.chat.completions.create(
            model=model or self.default_model,
            messages=messages,
            max_tokens=self.max_tokens,
            stream=True,
        )
        async for chunk in response:
            yield chunk.choices[0].delta.content or ""

    async def generate_with_tools(
        self,
        messages: list[dict],
        tools: list[dict],
        model: str | None = None,
    ) -> GenerateResult:
        response = await self.client.chat.completions.create(
            model=model or self.default_model,
            messages=messages,
            max_tokens=self.max_tokens,
            tools=tools,
            tool_choice="auto",
            stream=False,
        )
        msg = response.choices[0].message
        tool_calls: list[ToolCall] = []
        if response.choices[0].finish_reason == "tool_calls" and msg.tool_calls:
            tool_calls = [
                ToolCall(
                    name=tc.function.name,
                    arguments=json.loads(tc.function.arguments),
                    call_id=tc.id,
                )
                for tc in msg.tool_calls
            ]
        return GenerateResult(content=msg.content or "", tool_calls=tool_calls)
