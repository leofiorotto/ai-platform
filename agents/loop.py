import tools.registry as registry
import tools.builtin  # registers all builtin tools on import
from llm.base import LLMProvider

MAX_ITERATIONS = 10


async def run(
    provider: LLMProvider,
    messages: list[dict],
    model: str | None = None,
) -> str:
    """
    Agentic loop: calls the LLM, executes any tool calls, and repeats
    until the model returns a plain text response (no more tool calls).
    """
    tool_schemas = registry.to_openai_schemas()
    working_messages = list(messages)

    for _ in range(MAX_ITERATIONS):
        result = await provider.generate_with_tools(working_messages, tool_schemas, model)

        if not result.tool_calls:
            return result.content

        # Add the assistant's message (may include partial text + tool call intent)
        working_messages.append({
            "role": "assistant",
            "content": result.content or "",
        })

        # Execute each tool and feed results back
        for tc in result.tool_calls:
            tool_result = registry.execute(tc.name, **tc.arguments)
            working_messages.append({
                "role": "tool",
                "content": tool_result,
                "name": tc.name,
            })

    return result.content or "(max iterations reached)"
