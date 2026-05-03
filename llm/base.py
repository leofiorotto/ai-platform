from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncGenerator


@dataclass
class ToolCall:
    name: str
    arguments: dict
    call_id: str = ""


@dataclass
class GenerateResult:
    content: str
    tool_calls: list[ToolCall] = field(default_factory=list)


class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, messages: list[dict], model: str | None = None) -> str:
        """Send messages and return the full response string."""
        ...

    @abstractmethod
    async def stream(self, messages: list[dict], model: str | None = None) -> AsyncGenerator[str, None]:
        """Yield response chunks as they arrive."""
        ...

    @abstractmethod
    async def generate_with_tools(
        self,
        messages: list[dict],
        tools: list[dict],
        model: str | None = None,
    ) -> GenerateResult:
        """Send messages + tools. Returns text and any tool calls the model wants to make."""
        ...
