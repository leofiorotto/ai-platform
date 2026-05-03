from __future__ import annotations

import chromadb
from core.config import settings

_client = None


def _get_collection():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
    return _client.get_or_create_collection(settings.rag_collection)


def add_chunks(
    chunks: list[str],
    embeddings: list[list[float]],
    source: str,
) -> int:
    collection = _get_collection()
    existing = collection.count()
    ids = [f"{source}__chunk_{existing + i}" for i in range(len(chunks))]
    metadatas = [{"source": source, "chunk_index": existing + i} for i in range(len(chunks))]
    collection.add(documents=chunks, embeddings=embeddings, ids=ids, metadatas=metadatas)
    return len(chunks)


def search(query_embedding: list[float], top_k: int | None = None) -> list[dict]:
    """Returns list of {text, source, distance}."""
    k = top_k or settings.rag_top_k
    collection = _get_collection()
    if collection.count() == 0:
        return []
    results = collection.query(query_embeddings=[query_embedding], n_results=min(k, collection.count()))
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]
    return [
        {"text": doc, "source": meta["source"], "distance": dist}
        for doc, meta, dist in zip(docs, metas, distances)
    ]


def collection_info() -> dict:
    collection = _get_collection()
    return {"collection": settings.rag_collection, "total_chunks": collection.count()}
