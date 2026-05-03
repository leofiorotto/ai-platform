from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    text: str | None = Field(None, description="Raw text to ingest")
    file_path: str | None = Field(None, description="Path to a local file to ingest")
    source: str | None = Field(None, description="Label for this document (defaults to 'manual' or filename)")


class IngestResponse(BaseModel):
    source: str
    chunks_added: int


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int | None = Field(None)


class SearchResult(BaseModel):
    text: str
    source: str
    distance: float


class SearchResponse(BaseModel):
    results: list[SearchResult]
    collection_info: dict
