"""
Search Endpoint — Multilingual Document Search (Sprint 1)

Responsibilities:
- Accept natural-language queries in any supported EU language
- Stream results back to the frontend via Server-Sent Events (SSE)
- Delegate retrieval to the RAG service (ChromaDB local / Cloudflare Vectorize prod)
- Return grounded answers with source citations from EU public documents
"""

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.rag_service import RAGService
from app.core.config import settings

router = APIRouter()


class SearchRequest(BaseModel):
    query: str
    language: str = "en"                   # ISO 639-1 code: en, de, fr
    document_types: list[str] = []         # e.g. ["regulation", "form", "guideline"]
    max_results: int = 10


class SearchResult(BaseModel):
    answer: str
    sources: list[dict[str, str]]          # [{title, url, excerpt, language}]
    query_language: str
    result_languages: list[str]


@router.post("/", response_model=SearchResult)
async def search_documents(request: SearchRequest) -> SearchResult:
    """
    Non-streaming document search. Returns answer + citations.
    """
    # TODO: Sprint 1 — wire to RAGService.search()
    raise NotImplementedError("Sprint 1 — RAG search endpoint")


@router.get("/stream")
async def search_documents_stream(
    query: str = Query(..., description="Natural language search query"),
    language: str = Query("en", description="Query language (ISO 639-1)"),
) -> StreamingResponse:
    """
    SSE streaming search — yields partial answer tokens as they arrive from the LLM.
    Frontend subscribes with EventSource API.
    """
    # TODO: Sprint 1 (basic) / Sprint 2 (SSE frontend integration)
    raise NotImplementedError("Sprint 2 — SSE streaming search endpoint")
