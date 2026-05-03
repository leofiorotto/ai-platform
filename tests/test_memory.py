"""Tests for memory/session.py"""
import importlib
import sys
import pytest
from pathlib import Path


@pytest.fixture(autouse=True)
def reset_session_module(tmp_path, monkeypatch):
    """
    Patch settings BEFORE importing memory.session so that _sessions_dir
    is resolved to a temp path. Then reload the module to apply the patch,
    and clean up afterwards.
    """
    import core.config as cfg

    sessions_dir = tmp_path / "sessions"
    sessions_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(cfg.settings, "sessions_dir", str(sessions_dir))

    # Force a fresh module so _sessions_dir and _store are re-initialised
    if "memory.session" in sys.modules:
        del sys.modules["memory.session"]

    import memory.session  # noqa: F401  — imported for side-effects (mkdir)

    yield

    # Tear down: remove from sys.modules so next test gets a fresh slate
    if "memory.session" in sys.modules:
        del sys.modules["memory.session"]


# ---------------------------------------------------------------------------
# Helper to always get the freshly-loaded module
# ---------------------------------------------------------------------------

def _session():
    import memory.session as m
    return m


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_get_or_create_new_session():
    """Calling get_or_create with None should generate a UUID."""
    import uuid
    sid = _session().get_or_create(None)
    # Should be a valid UUID (not raise)
    uuid.UUID(sid)


def test_get_or_create_existing_session():
    """Calling get_or_create with an existing session_id returns the same id."""
    m = _session()
    sid = m.get_or_create(None)
    sid2 = m.get_or_create(sid)
    assert sid == sid2


def test_append_and_get_messages():
    """append_message stores messages; get_messages returns them in order."""
    m = _session()
    sid = m.get_or_create(None)
    m.append_message(sid, "user", "hello")
    m.append_message(sid, "assistant", "hi there")
    msgs = m.get_messages(sid)
    assert len(msgs) == 2
    assert msgs[0] == {"role": "user", "content": "hello"}
    assert msgs[1] == {"role": "assistant", "content": "hi there"}


def test_clear_empties_messages():
    """clear() should leave the message list empty."""
    m = _session()
    sid = m.get_or_create(None)
    m.append_message(sid, "user", "something")
    m.clear(sid)
    assert m.get_messages(sid) == []


def test_persistence(tmp_path, monkeypatch):
    """
    Messages written via append_message must survive a full module reload,
    simulating a fresh process reading from disk.
    """
    import core.config as cfg

    sessions_dir = tmp_path / "persist_sessions"
    sessions_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(cfg.settings, "sessions_dir", str(sessions_dir))

    # Fresh module — write some messages
    if "memory.session" in sys.modules:
        del sys.modules["memory.session"]
    import memory.session as m1
    sid = m1.get_or_create(None)
    m1.append_message(sid, "user", "persistent message")

    # Simulate a fresh import (new process) — evict from sys.modules
    del sys.modules["memory.session"]
    import memory.session as m2  # noqa: F811

    # The in-memory cache is gone, but get_messages loads from disk
    msgs = m2.get_messages(sid)
    # get_messages only reads _store (in-memory cache), so we need to
    # trigger a load from disk via get_or_create first
    m2.get_or_create(sid)
    msgs = m2.get_messages(sid)
    assert len(msgs) == 1
    assert msgs[0]["content"] == "persistent message"
