from fastapi import APIRouter, Depends, HTTPException, UploadFile
from api.schemas.files import UploadResponse
from core.auth import verify_api_key
import rag.pipeline as rag_pipeline

ALLOWED_EXTENSIONS = {".txt", ".md"}
MAX_SIZE_BYTES = 10_000_000

router = APIRouter(dependencies=[Depends(verify_api_key)])


@router.post("/files/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile, source: str = None):
    # Validate extension
    filename = file.filename or ""
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Extension '{suffix}' not allowed. Accepted: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    # Read content to validate size
    content = await file.read()
    size_bytes = len(content)

    if size_bytes > MAX_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size_bytes} bytes). Maximum allowed: {MAX_SIZE_BYTES} bytes.",
        )

    # Decode as UTF-8
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as e:
        raise HTTPException(status_code=400, detail=f"File is not valid UTF-8: {e}")

    effective_source = source or filename

    try:
        chunks_added = await rag_pipeline.ingest_text(text, effective_source)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Ingest error: {e}")

    return UploadResponse(
        filename=filename,
        source=effective_source,
        chunks_added=chunks_added,
        size_bytes=size_bytes,
    )
