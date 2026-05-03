import pytest
import tempfile
import os


@pytest.fixture
def tmp_sessions_dir(tmp_path):
    """A temporary directory for session files so tests never touch data/."""
    sessions = tmp_path / "sessions"
    sessions.mkdir(parents=True, exist_ok=True)
    return sessions


@pytest.fixture
def patch_settings(monkeypatch, tmp_path):
    """Patch core.config.settings so sessions and tools use temp dirs."""
    import core.config as cfg

    sessions_dir = tmp_path / "sessions"
    sessions_dir.mkdir(parents=True, exist_ok=True)

    tools_base_dir = tmp_path / "tools_base"
    tools_base_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(cfg.settings, "sessions_dir", str(sessions_dir))
    monkeypatch.setattr(cfg.settings, "tools_base_dir", str(tools_base_dir))

    return cfg.settings
