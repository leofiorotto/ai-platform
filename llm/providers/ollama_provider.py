import json
import httpx
from typing import AsyncGenerator
from llm.base import LLMProvider, GenerateResult, ToolCall
from core.config import settings


class OllamaProvider(LLMProvider):
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.default_model = settings.default_model

    async def generate(self, messages: list[dict], model: str | None = None) -> str:
        payload = {"model": model or self.default_model, "messages": messages, "stream": False}
        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(f"{self.base_url}/api/chat", json=payload)
            r.raise_for_status()
            return r.json()["message"]["content"]

    async def stream(self, messages: list[dict], model: str | None = None) -> AsyncGenerator[str, None]:
        payload = {"model": model or self.default_model, "messages": messages, "stream": True}
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", f"{self.base_url}/api/chat", json=payload) as r:
                r.raise_for_status()
                async for line in r.aiter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line)
                    if not chunk.get("done"):
                        yield chunk["message"]["content"]

    async def generate_with_tools(
        self,
        messages: list[dict],
        tools: list[dict],
        model: str | None = None,
    ) -> GenerateResult:
        payload = {
            "model": model or self.default_model,
            "messages": messages,
            "tools": tools,
            "stream": False,
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(f"{self.base_url}/api/chat", json=payload)
            r.raise_for_status()
            msg = r.json()["message"]

        tool_calls = [
            ToolCall(
                name=tc["function"]["name"],
                arguments=tc["function"].get("arguments", {}),
            )
            for tc in msg.get("tool_calls", [])
        ]
        return GenerateResult(content=msg.get("content", ""), tool_calls=tool_calls)
