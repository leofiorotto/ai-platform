import httpx
from core.config import settings


async def embed(text: str) -> list[float]:
    """Generate an embedding vector for a single text using Ollama."""
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(
            f"{settings.ollama_base_url}/api/embeddings",
            json={"model": settings.embedding_model, "prompt": text},
        )
        r.raise_for_status()
        return r.json()["embedding"]


async def embed_many(texts: list[str]) -> list[list[float]]:
    """Embed a list of texts sequentially."""
    return [await embed(t) for t in texts]
