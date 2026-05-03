import httpx
from fastapi import APIRouter
from core.config import settings

router = APIRouter()

_ANTHROPIC_MODELS = [
    "claude-opus-4-7",
    "claude-sonnet-4-6",
    "claude-haiku-4-5-20251001",
]


@router.get("/models")
async def list_models():
    ollama_models = await _fetch_ollama_models()
    return {
        "providers": {
            "ollama": {
                "available": len(ollama_models) > 0,
                "models": ollama_models,
            },
            "anthropic": {
                "available": bool(settings.anthropic_api_key),
                "models": _ANTHROPIC_MODELS if settings.anthropic_api_key else [],
            },
        }
    }


async def _fetch_ollama_models() -> list[str]:
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{settings.ollama_base_url}/api/tags")
            r.raise_for_status()
            return [m["name"] for m in r.json().get("models", [])]
    except Exception:
        return []
