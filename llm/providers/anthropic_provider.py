from typing import AsyncGenerator
import anthropic
from llm.base import LLMProvider, GenerateResult, ToolCall
from core.config import settings


class AnthropicProvider(LLMProvider):
    def __init__(self):
        if not settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set in .env")
        self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.default_model = settings.anthropic_default_model
        self.max_tokens = settings.anthropic_max_tokens

    def _split_messages(self, messages: list[dict]) -> tuple[str, list[dict]]:
        system = " ".join(m["content"] for m in messages if m["role"] == "system")
        conversation = [m for m in messages if m["role"] != "system"]
        return system, conversation

    async def generate(self, messages: list[dict], model: str | None = None) -> str:
        system, conversation = self._split_messages(messages)
        kwargs = dict(model=model or self.default_model, max_tokens=self.max_tokens, messages=conversation)
        if system:
            kwargs["system"] = system
        response = await self.client.messages.create(**kwargs)
        return response.content[0].text

    async def stream(self, messages: list[dict], model: str | None = None) -> AsyncGenerator[str, None]:
        system, conversation = self._split_messages(messages)
        kwargs = dict(model=model or self.default_model, max_tokens=self.max_tokens, messages=conversation)
        if system:
            kwargs["system"] = system
        async with self.client.messages.stream(**kwargs) as s:
            async for text in s.text_stream:
                yield text

    async def generate_with_tools(
        self,
        messages: list[dict],
        tools: list[dict],
        model: str | None = None,
    ) -> GenerateResult:
        system, conversation = self._split_messages(messages)
        # Convert from OpenAI schema format to Anthropic format
        anthropic_tools = [
            {"name": t["function"]["name"], "description": t["function"]["description"], "input_schema": t["function"]["parameters"]}
            for t in tools
        ]
        kwargs = dict(
            model=model or self.default_model,
            max_tokens=self.max_tokens,
            messages=conversation,
            tools=anthropic_tools,
        )
        if system:
            kwargs["system"] = system

        response = await self.client.messages.create(**kwargs)

        text_content = " ".join(b.text for b in response.content if hasattr(b, "text"))
        tool_calls = [
            ToolCall(name=b.name, arguments=dict(b.input), call_id=b.id)
            for b in response.content
            if b.type == "tool_use"
        ]
        return GenerateResult(content=text_content, tool_calls=tool_calls)
