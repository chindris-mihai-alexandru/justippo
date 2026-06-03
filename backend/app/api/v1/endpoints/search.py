"""
Search Endpoint — Multilingual Document Search (Sprint 1)

Responsibilities:
- Accept natural-language queries via GET /api/v1/search?q=...&top_k=5
- Stream results back to the frontend via Server-Sent Events (SSE)
- Delegate retrieval to HindsightRAGService.query()
- Yield SSE-formatted chunks; terminate stream with a [DONE] sentinel
"""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator
from typing import Any

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.rag_service import HindsightRAGService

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


async def _sse_generator(
    q: str,
    top_k: int,
    rag: HindsightRAGService,
) -> AsyncGenerator[str, None]:
    """
    Async generator that calls HindsightRAGService.query() and yields SSE-formatted
    data frames for each result, followed by a [DONE] sentinel.

    SSE frame format:
        data: <json payload>\n\n

    Sentinel frame:
        data: [DONE]\n\n
    """
    results: list[dict[str, Any]] = await rag.query(q=q, top_k=top_k)
    for result in results:
        payload: str = json.dumps(result, ensure_ascii=False)
        yield f"data: {payload}\n\n"
    yield "data: [DONE]\n\n"


@router.get("/")
async def search_stream(
    q: str = Query(..., description="Natural-language query in any supported EU language"),
    top_k: int = Query(5, ge=1, le=50, description="Maximum number of results to return"),
) -> StreamingResponse:
    """
    SSE streaming search — yields result chunks as they arrive from HindsightRAGService.

    Sprint 1: Returns an empty SSE stream when hindsight-client is not yet installed.
    Sprint 2: Wire to a running Hindsight instance via HINDSIGHT_API_URL.

    Headers set:
      Cache-Control: no-cache   — prevents proxy/browser caching of the event stream
      X-Accel-Buffering: no     — disables nginx proxy buffering for live SSE delivery
    """
    try:
        rag: HindsightRAGService = HindsightRAGService()
        generator = _sse_generator(q=q, top_k=top_k, rag=rag)
    except (ImportError, Exception):
        # hindsight-client not installed (Sprint 1) — return empty stream
        async def _stub() -> AsyncGenerator[str, None]:
            yield 'data: {"sprint": 1, "message": "RAG not yet wired — Sprint 2"}\n\n'
            yield "data: [DONE]\n\n"
        generator = _stub()

    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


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
    Legacy SSE streaming search endpoint — kept for backward compatibility.
    Prefer GET / with q= param for new clients.
    """
    # TODO: Sprint 2 — SSE frontend integration
    raise NotImplementedError("Sprint 2 — SSE streaming search endpoint")
