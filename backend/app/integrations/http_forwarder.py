# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Shared HTTP Fire-and-Forget Forwarder

Used by BOTH SentryMiddleware and DatadogMetricsMiddleware to POST payloads
asynchronously without blocking the request path. Handles the Pyodide edge
case where no running event loop exists at call time.

DRY principle: this module is the single place where httpx async POST +
asyncio.create_task + no-loop fallback logic lives. Both sentry.py and
datadog.py import from here — zero duplication.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

logger = logging.getLogger(__name__)


async def fire_and_forget(
    url: str,
    headers: dict[str, str],
    content: bytes | str | dict[str, Any],
    *,
    timeout: float = 5.0,
) -> None:
    """POST a payload asynchronously, never blocking or raising.

    Creates an asyncio task to detach from the caller's flow. If no running
    loop exists (Pyodide startup edge case), falls back to awaiting the POST
    directly. Any error is logged at DEBUG level — monitoring is best-effort.

    Args:
        url:     Target URL for the POST request.
        headers: HTTP headers (must include auth + content-type).
        content: Request body — bytes, str, or dict (auto-serialized to JSON).
        timeout: Max seconds to wait for the POST (default 5s).
    """
    try:
        import httpx
    except ImportError:
        logger.warning("httpx not available — cannot ship to %s", url)
        return

    if isinstance(content, dict):
        import json

        content = json.dumps(content, separators=(",", ":"))

    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_post(url, headers, content, timeout, httpx))
    except RuntimeError:
        # No running loop (e.g. unusual startup/test context).
        # Fall back to awaiting rather than dropping the event.
        await _post(url, headers, content, timeout, httpx)
    except Exception:  # noqa: BLE001 — best-effort, never raise
        logger.debug("Failed to schedule fire-and-forget POST to %s", url, exc_info=True)


async def _post(
    url: str,
    headers: dict[str, str],
    content: bytes | str,
    timeout: float,
    httpx_module: Any,
) -> None:
    """Perform the actual httpx POST with a short timeout."""
    try:
        async with httpx_module.AsyncClient(timeout=timeout) as client:
            await client.post(url, content=content, headers=headers)
    except Exception:
        logger.debug("Fire-and-forget POST to %s failed (best-effort)", url, exc_info=True)
