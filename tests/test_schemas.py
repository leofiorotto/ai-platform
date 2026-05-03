"""Tests for api/schemas/ — Pydantic validation."""
import pytest
from pydantic import ValidationError
from api.schemas.chat import ChatRequest
from api.schemas.files import UploadResponse


# ---------------------------------------------------------------------------
# ChatRequest
# ---------------------------------------------------------------------------

def test_chat_request_requires_prompt():
    """ChatRequest without a prompt field should raise ValidationError."""
    with pytest.raises(ValidationError):
        ChatRequest()


def test_chat_request_defaults():
    """ChatRequest with only a prompt should have provider='ollama' and stream=False."""
    req = ChatRequest(prompt="Hello")
    assert req.provider == "ollama"
    assert req.stream is False
    assert req.tools_enabled is False
    assert req.rag_enabled is False


def test_chat_request_empty_prompt():
    """ChatRequest with an empty string prompt should raise ValidationError (min_length=1)."""
    with pytest.raises(ValidationError):
        ChatRequest(prompt="")


# ---------------------------------------------------------------------------
# UploadResponse
# ---------------------------------------------------------------------------

def test_upload_response_valid():
    """UploadResponse should build correctly with all required fields."""
    resp = UploadResponse(filename="doc.txt", source="doc.txt", chunks_added=5, size_bytes=1024)
    assert resp.filename == "doc.txt"
    assert resp.chunks_added == 5
    assert resp.size_bytes == 1024


def test_upload_response_missing_field():
    """UploadResponse should raise ValidationError if a required field is missing."""
    with pytest.raises(ValidationError):
        UploadResponse(filename="doc.txt", source="doc.txt", chunks_added=5)
