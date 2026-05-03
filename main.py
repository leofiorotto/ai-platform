import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from core.logging_config import setup as setup_logging
from api.routes.chat import router as chat_router
from api.routes.sessions import router as sessions_router
from api.routes.rag import router as rag_router
from api.routes.models import router as models_router
from api.routes.files import router as files_router

setup_logging(settings.app_env)
logger = logging.getLogger("api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("AI Platform starting — env=%s", settings.app_env)
    yield
    logger.info("AI Platform shutting down")


app = FastAPI(title="AI Platform", version="0.1.0", lifespan=lifespan)

origins = [o.strip() for o in settings.cors_origins.split(",")] if settings.cors_origins != "*" else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api/v1")
app.include_router(sessions_router, prefix="/api/v1")
app.include_router(rag_router, prefix="/api/v1")
app.include_router(models_router, prefix="/api/v1")
app.include_router(files_router, prefix="/api/v1")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.monotonic()
    response = await call_next(request)
    duration = (time.monotonic() - start) * 1000
    logger.info("%s %s → %d (%.0fms)", request.method, request.url.path, response.status_code, duration)
    return response


@app.get("/health")
async def health():
    return {"status": "ok", "env": settings.app_env}
