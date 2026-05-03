from pathlib import Path
from rag.chunker import chunk_text
from rag.embedder import embed, embed_many
from rag import store


async def ingest_text(text: str, source: str) -> int:
    """Chunk, embed, and store raw text. Returns number of chunks added."""
    chunks = chunk_text(text)
    embeddings = await embed_many(chunks)
    return store.add_chunks(chunks, embeddings, source)


async def ingest_file(file_path: str) -> int:
    """Read a file, ingest its contents. Returns number of chunks added."""
    path = Path(file_path)
    text = path.read_text(encoding="utf-8", errors="replace")
    return await ingest_text(text, source=path.name)


async def retrieve(query: str, top_k: int | None = None) -> list[dict]:
    """Embed the query and return the most relevant chunks."""
    query_embedding = await embed(query)
    return store.search(query_embedding, top_k)


async def build_context(query: str, top_k: int | None = None) -> str:
    """Return a formatted context string to inject into the system prompt."""
    results = await retrieve(query, top_k)
    if not results:
        return ""
    parts = [f"[{r['source']}]\n{r['text']}" for r in results]
    return "Relevant context:\n\n" + "\n\n---\n\n".join(parts)
