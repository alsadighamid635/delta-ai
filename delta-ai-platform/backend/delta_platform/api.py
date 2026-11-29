"""Versioned HTTP API for the local-first Delta AI foundation."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel, Field

from . import __version__
from .settings import settings
from .store import KnowledgeStore


knowledge_store = KnowledgeStore(settings.database_path)


@asynccontextmanager
async def lifespan(_: FastAPI):
    knowledge_store.initialize()
    yield


app = FastAPI(
    title="Delta AI Local API",
    version=__version__,
    description="Local-first cybersecurity knowledge and application services.",
    lifespan=lifespan,
)


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=500)
    limit: int = Field(default=6, ge=1, le=20)


@app.get("/api/v1/health")
def health() -> dict:
    return {
        "status": "ok",
        "application": "Delta AI",
        "version": __version__,
        "mode": "local-first",
        "storage": "sqlite",
        "knowledge_search": knowledge_store.search_engine,
        "language_engine": "not-configured",
    }


@app.post("/api/v1/knowledge/search")
def search_knowledge(request: SearchRequest) -> dict:
    results = knowledge_store.search(request.query, request.limit)
    return {
        "query": request.query,
        "mode": "local-retrieval",
        "result_count": len(results),
        "results": results,
        "notice": (
            "Results are retrieved from local knowledge. "
            "No generative language model is connected in this release."
        ),
    }
