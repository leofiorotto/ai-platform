from pydantic import BaseModel


class UploadResponse(BaseModel):
    filename: str
    source: str
    chunks_added: int
    size_bytes: int
