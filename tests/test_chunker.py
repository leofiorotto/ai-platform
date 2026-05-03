"""Tests for rag/chunker.py"""
import pytest
from rag.chunker import chunk_text


def test_short_text_single_chunk():
    """A text shorter than the chunk size should produce exactly one chunk."""
    text = "Hello, world!"
    chunks = chunk_text(text, size=100, overlap=10)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_long_text_multiple_chunks():
    """A text longer than the chunk size should produce more than one chunk."""
    # 200 chars, chunk size 50 → several chunks
    text = "a" * 200
    chunks = chunk_text(text, size=50, overlap=5)
    assert len(chunks) > 1


def test_empty_chunks_filtered():
    """Chunks that consist solely of whitespace should be filtered out."""
    # Build a text where a chunk window falls on a stretch of spaces
    # size=5, overlap=0: window advances by 5 each time
    # "hello     world" → chunk 2 is "     " (spaces only) → should be filtered
    text = "hello     world"
    chunks = chunk_text(text, size=5, overlap=0)
    for chunk in chunks:
        assert chunk.strip() != "", f"Whitespace-only chunk found: {repr(chunk)}"


def test_overlap():
    """
    With size=10 and overlap=5 the second chunk should start at position 5,
    meaning it shares characters with the first chunk.
    """
    text = "abcdefghijklmnopqrst"  # 20 chars
    chunks = chunk_text(text, size=10, overlap=5)
    # First chunk: text[0:10]  = "abcdefghij"
    # Second chunk: text[5:15] = "fghijklmno"
    assert len(chunks) >= 2
    # The second chunk must start before the first chunk ends
    first_end = text.index(chunks[0]) + len(chunks[0])
    second_start = text.index(chunks[1])
    assert second_start < first_end, (
        f"Expected overlap: second chunk starts at {second_start}, "
        f"first chunk ends at {first_end}"
    )
