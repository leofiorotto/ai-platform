from llm.base import LLMProvider

_instances: dict[str, LLMProvider] = {}

_provider_classes = {
    "ollama": "llm.providers.ollama_provider.OllamaProvider",
    "anthropic": "llm.providers.anthropic_provider.AnthropicProvider",
    "openai": "llm.providers.openai_provider.OpenAIProvider",
}


def get_provider(name: str) -> LLMProvider:
    if name not in _provider_classes:
        raise ValueError(f"Unknown provider '{name}'. Available: {list(_provider_classes)}")

    if name not in _instances:
        module_path, class_name = _provider_classes[name].rsplit(".", 1)
        import importlib
        module = importlib.import_module(module_path)
        _instances[name] = getattr(module, class_name)()

    return _instances[name]
