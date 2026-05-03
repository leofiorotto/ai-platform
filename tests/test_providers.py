"""Tests for llm/registry.py and provider config validation."""
import pytest


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

def test_registry_has_all_providers():
    """All three providers must be registered in _provider_classes."""
    from llm.registry import _provider_classes
    assert "ollama" in _provider_classes
    assert "anthropic" in _provider_classes
    assert "openai" in _provider_classes


def test_registry_unknown_provider_raises():
    """Requesting an unknown provider should raise ValueError."""
    from llm.registry import get_provider
    with pytest.raises(ValueError, match="Unknown provider"):
        get_provider("unknown_provider")


# ---------------------------------------------------------------------------
# OpenAI provider — config validation
# ---------------------------------------------------------------------------

def test_openai_provider_raises_without_api_key(monkeypatch):
    """OpenAIProvider.__init__ must raise RuntimeError when openai_api_key is empty."""
    import core.config as cfg
    monkeypatch.setattr(cfg.settings, "openai_api_key", "")

    from llm.providers.openai_provider import OpenAIProvider
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        OpenAIProvider()


def test_openai_provider_reads_from_settings(monkeypatch):
    """OpenAIProvider must read its config from settings, not os.environ."""
    import core.config as cfg
    monkeypatch.setattr(cfg.settings, "openai_api_key", "test-key-123")
    monkeypatch.setattr(cfg.settings, "openai_default_model", "gpt-test")
    monkeypatch.setattr(cfg.settings, "openai_max_tokens", 512)

    from llm.providers.openai_provider import OpenAIProvider
    provider = OpenAIProvider()
    assert provider.default_model == "gpt-test"
    assert provider.max_tokens == 512


# ---------------------------------------------------------------------------
# Anthropic provider — config validation (regression)
# ---------------------------------------------------------------------------

def test_anthropic_provider_raises_without_api_key(monkeypatch):
    """AnthropicProvider.__init__ must raise RuntimeError when anthropic_api_key is empty."""
    import core.config as cfg
    monkeypatch.setattr(cfg.settings, "anthropic_api_key", "")

    from llm.providers.anthropic_provider import AnthropicProvider
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        AnthropicProvider()
