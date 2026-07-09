# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Laminar Integration - Custom OTLP HTTP JSON Forwarder (No lmnr SDK)

The Python lmnr SDK depends on grpcio (C extension, socket, threading),
opentelemetry-sdk (BatchSpanProcessor uses threading.Thread),
opentelemetry-instrumentation-threading (monkey-patches the threading
module), and blake3 (C extension) - all non-functional in Pyodide/WASM
(Cloudflare Python Workers). This module implements a minimal OTLP over
HTTP JSON trace forwarder that works in both Docker (uvicorn) and
Cloudflare Workers (Pyodide) using only httpx (already a dependency)
via the shared http_forwarder module.

Architecture:
    app/main.py lifespan calls laminar.configure(api_key, endpoint, ...)
    LaminarMiddleware creates a root SERVER span per request
    The @observe decorator wraps service functions and creates child spans
    Both funnel into _build_span() then _strip_pii() then _send_spans()
    _send_spans() calls fire_and_forget() which does the httpx POST to
    POST https://api.lmnr.ai:443/v1/traces with an OTLP/HTTP/json body.

Confirmed protocol details (see docs/adal/laminar-instrumentation-research.md
section 3):
    - traceId is 32 hex chars, spanId is 16 hex chars (secrets.token_hex)
    - Keys are lowerCamelCase; enum values are integers; timestamps are
      decimal-string nanoseconds (time.time_ns())
    - kind: 1=INTERNAL, 2=SERVER, 3=CLIENT

No-op contract:
    If LMNR_ENABLED is False OR LMNR_PROJECT_API_KEY is empty, all public
    functions (configure, observe, LaminarMiddleware) return immediately
    without raising. Same graceful-degradation pattern as Sentry, Datadog,
    and D1Client.

GDPR contract:
    _strip_pii() runs on every attribute dict before it reaches
    _send_spans(). When LMNR_SEND_PROMPT_CONTENT is False (default), any
    key that could carry document, translation, or query content is
    dropped - only metadata (model, token counts, latency, language
    codes, status codes, route paths) survives.
"""

from __future__ import annotations

import functools
import logging
import random
import secrets
import time
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from typing import Any, ParamSpec, TypeVar

from app.integrations.http_forwarder import fire_and_forget

logger = logging.getLogger(__name__)

# ParamSpec + TypeVar (not a bare Any-bound TypeVar) so mypy preserves the
# wrapped function's exact signature instead of collapsing it to Any —
# fixes the "Untyped decorator makes function untyped" [untyped-decorator]
# error that was previously raised on every @observe(...) call site.
_P = ParamSpec("_P")
_R = TypeVar("_R")

# OTLP span kind constants
SPAN_KIND_INTERNAL = 1
SPAN_KIND_SERVER = 2
SPAN_KIND_CLIENT = 3

# Module-level state, mirrors the sentry.py / datadog.py pattern
_api_key: str | None = None
_endpoint: str | None = None
_service_name: str = "evidence-eu-backend"
_send_prompt_content: bool = False
_sample_rate: float = 1.0
_enabled: bool = False

# Trace context propagation. Uses contextvars, NOT threading.local, because
# Pyodide has no threading module. contextvars propagate correctly across
# asyncio tasks and are the only safe mechanism here.
_current_trace_id: ContextVar[str | None] = ContextVar("_current_trace_id", default=None)
_current_span_id: ContextVar[str | None] = ContextVar("_current_span_id", default=None)

# Keys that may carry document, query, or translation content. Always
# stripped unless LMNR_SEND_PROMPT_CONTENT is True. Mirrors the PII
# stripping rationale already documented in datadog.py normalize_route().
_CONTENT_KEYS: frozenset[str] = frozenset(
    [
        "content",
        "text",
        "document",
        "document_content",
        "prompt",
        "query",
        "source_text",
        "translated_text",
        "input_text",
        "output_text",
        "ocr_text",
        "raw_text",
        "answer",
        "chunk_text",
    ]
)

# Also strip any gen_ai.prompt.{i}.content style keys containing ".content".
_CONTENT_KEY_SUBSTRING = ".content"


def configure(
    api_key: str | None,
    endpoint: str = "https://api.lmnr.ai:443/v1/traces",
    *,
    enabled: bool = False,
    service_name: str = "evidence-eu-backend",
    send_prompt_content: bool = False,
    sample_rate: float = 1.0,
) -> None:
    """Configure the Laminar OTLP HTTP JSON forwarder.

    Must be called at app startup, in the lifespan handler, before any
    middleware runs. If enabled is False or api_key is empty, the
    forwarder becomes a no-op. Same graceful-degradation contract as
    Sentry, Datadog, and D1Client.
    """
    global _api_key, _endpoint, _service_name, _send_prompt_content
    global _sample_rate, _enabled

    if not enabled or not api_key:
        logger.debug(
            "LMNR_ENABLED=%s or LMNR_PROJECT_API_KEY unset - Laminar disabled (no-op)",
            enabled,
        )
        _api_key = None
        _endpoint = None
        _enabled = False
        return

    _api_key = api_key
    _endpoint = endpoint
    _service_name = service_name
    _send_prompt_content = send_prompt_content
    _sample_rate = sample_rate
    _enabled = True
    logger.info("Laminar configured - service=%s endpoint=%s", service_name, endpoint)


def _strip_pii(attrs: dict[str, Any]) -> dict[str, Any]:
    """Strip document, prompt, and query content from span attributes.

    When LMNR_SEND_PROMPT_CONTENT is False (default), removes any key
    that is a known content key or contains the substring ".content"
    (covers gen_ai.prompt.0.content style keys). Metadata such as model
    name, token counts, latency, language codes, status codes, and
    route paths always passes through unchanged.

    When LMNR_SEND_PROMPT_CONTENT is True, attrs pass through unchanged.
    This is an explicit opt-in for controlled local debugging only.
    """
    if _send_prompt_content:
        return attrs

    stripped: dict[str, Any] = {}
    for key, value in attrs.items():
        lowered = key.lower()
        if lowered in _CONTENT_KEYS:
            continue
        if _CONTENT_KEY_SUBSTRING in lowered:
            continue
        stripped[key] = value
    return stripped


def _encode_attribute_value(value: Any) -> dict[str, Any]:
    """Encode one Python value as an OTLP AnyValue JSON object."""
    if isinstance(value, bool):
        return {"boolValue": value}
    if isinstance(value, int):
        return {"intValue": str(value)}
    if isinstance(value, float):
        return {"doubleValue": value}
    return {"stringValue": str(value)}


def _encode_attributes(attrs: dict[str, Any]) -> list[dict[str, Any]]:
    """Encode a flat attrs dict as an OTLP attributes array."""
    encoded: list[dict[str, Any]] = []
    for key, value in attrs.items():
        encoded.append({"key": key, "value": _encode_attribute_value(value)})
    return encoded


def _new_trace_id() -> str:
    """Generate a 32 hex char OTLP traceId (16 random bytes)."""
    return secrets.token_hex(16)


def _new_span_id() -> str:
    """Generate a 16 hex char OTLP spanId (8 random bytes)."""
    return secrets.token_hex(8)


def _build_span(
    *,
    name: str,
    kind: int,
    start_ns: int,
    end_ns: int,
    attributes: dict[str, Any],
    trace_id: str,
    span_id: str,
    parent_span_id: str | None = None,
    status_code: int = 1,
) -> dict[str, Any]:
    """Build a single OTLP span dict, JSON Protobuf encoding.

    status_code follows OTLP Status.code: 1 is OK, 2 is ERROR. This is
    the single source of truth for span shape - both the @observe
    decorator and LaminarMiddleware call this function, so payload
    construction is never duplicated (DRY).
    """
    span: dict[str, Any] = {}
    span["traceId"] = trace_id
    span["spanId"] = span_id
    span["name"] = name
    span["kind"] = kind
    span["startTimeUnixNano"] = str(start_ns)
    span["endTimeUnixNano"] = str(end_ns)
    span["attributes"] = _encode_attributes(_strip_pii(attributes))
    span["status"] = {"code": status_code}
    if parent_span_id:
        span["parentSpanId"] = parent_span_id
    return span


def _build_resource_spans(spans: list[dict[str, Any]]) -> dict[str, Any]:
    """Wrap built spans in the OTLP resourceSpans/scopeSpans/spans shape.

    Matches the ExportTraceServiceRequest JSON schema confirmed in
    docs/adal/laminar-instrumentation-research.md section 3.2.
    """
    resource_attrs = [{"key": "service.name", "value": {"stringValue": _service_name}}]
    resource = {"attributes": resource_attrs}
    scope = {"name": "evidence-eu.laminar-forwarder"}
    scope_spans_entry = {"scope": scope, "spans": spans}
    resource_spans_entry = {"resource": resource, "scopeSpans": [scope_spans_entry]}
    return {"resourceSpans": [resource_spans_entry]}


async def _send_spans(spans: list[dict[str, Any]]) -> None:
    """Ship one or more built spans to Laminar via OTLP over HTTP JSON.

    This is the only function in this module that performs an HTTP
    call. Both @observe and LaminarMiddleware funnel through here, so
    there is exactly one transport code path (DRY).

    Never blocks the request path and never raises. fire_and_forget()
    already guarantees this; the try/except here is an extra safety net
    so a malformed attrs dict can never break a request in flight.
    """
    if not _enabled or not spans:
        return

    # Head-based sampling: drop spans probabilistically to stay within
    # Laminar's 1GB free tier. _sample_rate defaults to 1.0 (100%).
    if _sample_rate < 1.0 and random.random() > _sample_rate:
        return

    try:
        payload = _build_resource_spans(spans)
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {_api_key}"}
        await fire_and_forget(_endpoint or "", headers, payload, timeout=5.0)
    except Exception:  # noqa: BLE001 - best effort, never raise
        logger.debug("Failed to build or ship Laminar spans", exc_info=True)


def observe(
    name: str | None = None, span_type: str = "DEFAULT"
) -> Callable[[Callable[_P, Awaitable[_R]]], Callable[_P, Awaitable[_R]]]:
    """Decorator that wraps an async function in a Laminar span.

    Captures duration and exception status. Service functions may
    attach extra metadata (model name, token counts, language codes)
    by setting a "_lmnr_attrs" dict attribute on the returned object;
    this decorator reads that attribute if present and merges it into
    the span, always passing it through _strip_pii() first.

    No-op contract: if Laminar is disabled at decoration time, the
    decorator returns the original function unchanged - zero overhead.

    Usage:
        @observe(name="translate.llm", span_type="LLM")
        async def translate(self, ...): ...
    """

    def decorator(func: Callable[_P, Awaitable[_R]]) -> Callable[_P, Awaitable[_R]]:
        # NOTE: Do NOT check _enabled here at decoration time. _enabled is False
        # at import time (before lifespan calls configure()) and only becomes
        # True at app startup. If we returned func unchanged when _enabled is
        # False, the decorator would NEVER wrap any function — because import
        # time always precedes lifespan. Instead, always return the wrapper and
        # check _enabled at call time (one boolean check, negligible overhead).
        span_name = name or func.__qualname__

        @functools.wraps(func)
        async def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _R:
            if not _enabled:
                return await func(*args, **kwargs)

            trace_id = _current_trace_id.get() or _new_trace_id()
            parent_span_id = _current_span_id.get()
            span_id = _new_span_id()

            trace_token = _current_trace_id.set(trace_id)
            span_token = _current_span_id.set(span_id)

            start_ns = time.time_ns()
            status_code = 1
            attributes: dict[str, Any] = {"lmnr.span.type": span_type}
            try:
                result = await func(*args, **kwargs)
                extra = getattr(result, "_lmnr_attrs", None)
                if isinstance(extra, dict):
                    attributes.update(extra)
                return result
            except Exception:
                status_code = 2
                raise
            finally:
                end_ns = time.time_ns()
                span = _build_span(
                    name=span_name,
                    kind=SPAN_KIND_INTERNAL,
                    start_ns=start_ns,
                    end_ns=end_ns,
                    attributes=attributes,
                    trace_id=trace_id,
                    span_id=span_id,
                    parent_span_id=parent_span_id,
                    status_code=status_code,
                )
                await _send_spans([span])
                _current_trace_id.reset(trace_token)
                _current_span_id.reset(span_token)

        return wrapper

    return decorator


class LaminarMiddleware:
    """Pure ASGI middleware that creates a root SERVER span per request.

    Implemented as raw ASGI, not BaseHTTPMiddleware, to avoid buffering
    the response body - matches the lightweight pass-through style
    already used for fire-and-forget observability in this codebase.
    Propagates the generated traceId via a contextvar so any
    @observe-wrapped service call made during the request becomes a
    child span of this root span.

    Pyodide constraint: do NOT use the lmnr SDK auto-instrumentation.
    It monkey-patches OpenAI and Anthropic clients and relies on
    opentelemetry-instrumentation-threading, which does not exist in
    Pyodide/WASM.
    """

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if not _enabled or scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        # Skip health endpoints — they fire constantly and add noise.
        path = scope.get("path", "")
        if path.startswith("/health") or path.startswith("/api/v1/health"):
            await self.app(scope, receive, send)
            return

        trace_id = _new_trace_id()
        span_id = _new_span_id()
        trace_token = _current_trace_id.set(trace_id)
        span_token = _current_span_id.set(span_id)

        method = scope.get("method", "GET")
        start_ns = time.time_ns()
        status_holder: dict[str, int] = {"status": 200}

        async def send_wrapper(message: dict[str, Any]) -> None:
            if message.get("type") == "http.response.start":
                status_holder["status"] = message.get("status", 200)
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            end_ns = time.time_ns()
            http_status = status_holder["status"]
            span_attrs = {
                "http.method": method,
                "http.route": path,
                "http.status_code": http_status,
            }
            span_status = 1 if http_status < 500 else 2
            span = _build_span(
                name=method + " " + path,
                kind=SPAN_KIND_SERVER,
                start_ns=start_ns,
                end_ns=end_ns,
                attributes=span_attrs,
                trace_id=trace_id,
                span_id=span_id,
                status_code=span_status,
            )
            await _send_spans([span])
            _current_trace_id.reset(trace_token)
            _current_span_id.reset(span_token)
