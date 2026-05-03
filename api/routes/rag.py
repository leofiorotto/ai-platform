from fastapi import APIRouter, Depends, HTTPException
from api.schemas.rag import IngestRequest, IngestResponse, SearchRequest, SearchResponse, SearchResult
from core.auth import verify_api_key
from rag import store
import rag.pipeline as pipeline

router = APIRouter(prefix="/rag", dependencies=[Depends(verify_api_key)])


@router.post("/ingest", response_model=IngestResponse)
async def ingest(request: IngestRequest):
    if not request.text and not request.file_path:
        raise HTTPException(status_code=400, detail="Provide 'text' or 'file_path'")

    try:
        if request.file_path:
            source = request.source or request.file_path.split("/")[-1]
            chunks_added = await pipeline.ingest_file(request.file_path)
        else:
            source = request.source or "manual"
            chunks_added = await pipeline.ingest_text(request.text, source)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Ingest error: {e}")

    return IngestResponse(source=source, chunks_added=chunks_added)


@router.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    try:
        results = await pipeline.retrieve(request.query, request.top_k)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Search error: {e}")

    return SearchResponse(
        results=[SearchResult(**r) for r in results],
        collection_info=store.collection_info(),
    )


@router.get("/info")
async def info():
    return store.collection_info()
