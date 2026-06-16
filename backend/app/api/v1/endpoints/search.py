"""
Search Endpoint — Multilingual Document Search (Sprint 2)

Responsibilities:
- Accept natural-language queries via GET /api/v1/search?q=...&top_k=5
- Stream results back to the frontend via Server-Sent Events (SSE)
- Delegate retrieval to HindsightRAGService.query()
- Yield typed SSE events: result | error | done (sentinel)
- Detect client disconnects between yields and stop the generator cleanly
- Propagate upstream RAG errors as SSE error events — never as HTTP 500
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
from collections.abc import AsyncGenerator
from typing import Any

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.core.config import settings
from app.services.rag_service import HindsightRAGService

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Pydantic models ────────────────────────────────────────────────────────────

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


# ── SSE frame helpers ──────────────────────────────────────────────────────────

def _sse_frame(event: str, data: Any) -> str:
    """
    Encode a single SSE frame per the W3C EventSource spec:

        event: <type>\\n
        data: <json>\\n
        \\n

    Args:
        event: SSE event type — one of "result", "error", "done".
        data:  Payload — serialised to JSON.  Strings are passed as-is.
    """
    serialised = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {serialised}\n\n"


# ── Core SSE generator ─────────────────────────────────────────────────────────

async def _sse_generator(
    q: str,
    top_k: int,
    rag: HindsightRAGService,
    request: Request,
) -> AsyncGenerator[str, None]:
    """
    Async generator that streams typed SSE events for a single search request.

    Event sequence (happy path):
        result  × N   — one per RAG chunk returned by HindsightRAGService.query()
        done          — sentinel signalling end-of-stream

    Event sequence (upstream failure):
        error   × 1   — message from the exception
        done          — sentinel so the client can close cleanly

    Client disconnect:
        If ``await request.is_disconnected()`` returns True between yields the
        generator breaks immediately without raising or emitting further events.
    """
    disconnected = False

    try:
        try:
            results: list[dict[str, Any]] = await asyncio.wait_for(rag.query(q=q, top_k=top_k), timeout=15.0)
        except asyncio.TimeoutError as exc:
            logger.error("RAG query timed out after 15 seconds")
            raise RuntimeError("RAG search timed out. The backend service may be starting up or unresponsive.") from exc

        for result in results:
            # Check for disconnect before each yield to avoid pointless work.
            if await request.is_disconnected():
                logger.debug(
                    "SSE client disconnected during stream (q=%r) — stopping generator", q
                )
                disconnected = True
                break

            yield _sse_frame("result", result)

            # Optional backpressure — disabled by default (SSE_CHUNK_DELAY_MS=0).
            if settings.SSE_CHUNK_DELAY_MS > 0:
                await asyncio.sleep(settings.SSE_CHUNK_DELAY_MS / 1000)

    except Exception as exc:  # noqa: BLE001
        # GDPR: never log raw query — hash for correlation only (REM-6)
        q_hash = hashlib.sha256(q.encode()).hexdigest()[:8]
        logger.exception("Upstream RAG error for q_hash=%s: %s", q_hash, exc)
        yield _sse_frame("error", {"message": str(exc)})

    # Always close with a done sentinel unless the client already left.
    if not disconnected:
        yield _sse_frame("done", "[DONE]")


# ── SSE response factory ───────────────────────────────────────────────────────

def _sse_response(generator: AsyncGenerator[str, None]) -> StreamingResponse:
    """
    Wrap a generator in a StreamingResponse with all required SSE headers.

    Headers set:
      Content-Type: text/event-stream; charset=utf-8
        — MIME type required by the W3C EventSource spec.
      Cache-Control: no-cache
        — Prevents proxy/browser caching of the live event stream.
      X-Accel-Buffering: no
        — Disables nginx proxy buffering so events reach the client immediately.
      Connection: keep-alive
        — Instructs HTTP/1.1 intermediaries to keep the connection open.
    """
    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Content-Type": "text/event-stream; charset=utf-8",
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.get("/")
async def search_stream(
    request: Request,
    q: str = Query(..., description="Natural-language query in any supported EU language"),
    top_k: int = Query(5, ge=1, le=50, description="Maximum number of results to return"),
) -> StreamingResponse:
    """
    SSE streaming search — yields typed events as results arrive from HindsightRAGService.

    Sprint 1: HindsightRAGService raises ImportError (hindsight-client absent) →
              falls back to a stub stream with a single informational event.
    Sprint 2: Wire to a running Hindsight instance via HINDSIGHT_API_URL.

    Event types:
      result  — one RAG chunk: {"id", "text", "type", "chunk_id", "entities", "rank"}
      error   — upstream failure: {"message": "<str>"}
      done    — end-of-stream sentinel: "[DONE]"
    """
    try:
        rag: HindsightRAGService = HindsightRAGService()
        generator = _sse_generator(q=q, top_k=top_k, rag=rag, request=request)
    except ImportError:
        # hindsight-client not installed (Sprint 1) — return informational stub stream.
        logger.warning("HindsightRAGService unavailable — returning Sprint 1 stub SSE stream")

        async def _stub() -> AsyncGenerator[str, None]:
            yield _sse_frame("result", {"sprint": 1, "message": "RAG not yet wired — Sprint 2"})
            yield _sse_frame("done", "[DONE]")

        generator = _stub()

    return _sse_response(generator)


@router.post("/", response_model=SearchResult)
async def search_documents(request: SearchRequest) -> SearchResult:
    """
    Non-streaming document search. Returns answer + citations.
    """
    # TODO: Sprint 2 — wire to RAGService.search()
    raise NotImplementedError("Sprint 2 — non-streaming RAG search endpoint")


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
