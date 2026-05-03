import json
import uuid
from pathlib import Path

from core.config import settings

# In-memory cache: session_id -> list of {"role": ..., "content": ...}
_store: dict[str, list[dict]] = {}

# Ensure the sessions directory exists at import time
_sessions_dir = Path(settings.sessions_dir)
_sessions_dir.mkdir(parents=True, exist_ok=True)


def _session_path(session_id: str) -> Path:
    return _sessions_dir / f"{session_id}.json"


def _load_from_disk(session_id: str) -> list[dict]:
    path = _session_path(session_id)
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("messages", [])
    return []


def _save_to_disk(session_id: str) -> None:
    path = _session_path(session_id)
    with path.open("w", encoding="utf-8") as f:
        json.dump({"session_id": session_id, "messages": _store[session_id]}, f)


def get_or_create(session_id: str | None) -> str:
    sid = session_id or str(uuid.uuid4())
    if sid not in _store:
        _store[sid] = _load_from_disk(sid)
        if not _session_path(sid).exists():
            _save_to_disk(sid)
    return sid


def get_messages(session_id: str) -> list[dict]:
    return list(_store.get(session_id, []))


def append_message(session_id: str, role: str, content: str) -> None:
    if session_id not in _store:
        _store[session_id] = _load_from_disk(session_id)
    _store[session_id].append({"role": role, "content": content})
    _save_to_disk(session_id)


def clear(session_id: str) -> None:
    _store[session_id] = []
    _save_to_disk(session_id)
