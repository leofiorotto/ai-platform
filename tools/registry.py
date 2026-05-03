from tools.base import Tool

_tools: dict[str, Tool] = {}


def register(tool: Tool) -> None:
    _tools[tool.name] = tool


def get(name: str) -> Tool:
    if name not in _tools:
        raise KeyError(f"Tool '{name}' not found. Available: {list(_tools)}")
    return _tools[name]


def list_tools() -> list[Tool]:
    return list(_tools.values())


def execute(name: str, **kwargs) -> str:
    try:
        return get(name).run(**kwargs)
    except Exception as e:
        return f"Tool error ({name}): {e}"


def to_openai_schemas() -> list[dict]:
    return [t.to_openai_schema() for t in _tools.values()]


def to_anthropic_schemas() -> list[dict]:
    return [t.to_anthropic_schema() for t in _tools.values()]
