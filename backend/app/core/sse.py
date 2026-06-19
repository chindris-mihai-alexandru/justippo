"""
SSE Utilities — Keepalive + Frame Encoding (Sprint 2)

Shared primitives for Server-Sent Events across all endpoints.
Extracted to core so translation-progress SSE (Sprint 3) can reuse.

Surface:
  sse_frame()   – Encode a single typed SSE frame.
  keepalive()   – AsyncGenerator yielding periodic comment lines.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncGenerator
from typing import Any


def sse_frame(event: str, data: Any) -> str:
    """
    Encode a single SSE frame per the W3C EventSource spec.

        event: <type>\\n
        data: <json>\\n
        \\n

    Strings are passed as-is (no extra quoting).
    """
    serialised = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {serialised}\n\n"


async def keepalive(interval: float = 15.0) -> AsyncGenerator[str, None]:
    """
    Yield SSE comment lines every *interval* seconds until cancelled.

    SSE comments (lines beginning with ``:``) are ignored by the browser's
    EventSource API but keep the TCP connection alive through proxies
    (Cloudflare, nginx) during long gaps between data events.

    Cancel the generator (via ``ag.aclose()`` or task cancellation) when
    the main SSE stream ends to avoid leaking the background loop.
    """
    try:
        while True:
            await asyncio.sleep(interval)
            yield ": keepalive\n\n"
    except asyncio.CancelledError:
        pass
