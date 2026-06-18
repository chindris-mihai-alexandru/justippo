"""
SentryMiddleware — captures unhandled 500 errors and ships to Sentry.

This middleware wraps the entire request cycle. If any downstream middleware
or endpoint raises an unhandled exception, we ship the error to Sentry via
the custom Envelope forwarder (app/integrations/sentry.py) and then re-raise
the exception so FastAPI/Starlette can generate the standard 500 response.

Design:
    - Catches only unhandled exceptions (5xx range)
    - HTTPException (4xx range) is NOT captured — those are client errors
    - Fire-and-forget: the Sentry POST happens via asyncio.create_task and
      never blocks the error response
    - Graceful degradation: if Sentry is not configured (no DSN), the
      middleware is a transparent passthrough

Pyodide constraint:
    This middleware uses Starlette's BaseHTTPMiddleware, which is pure Python
    and works correctly in both Docker (uvicorn) and Cloudflare Workers (Pyodide).
"""

import logging

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)


class SentryMiddleware(BaseHTTPMiddleware):
    """Ship unhandled 500 errors to Sentry, fire-and-forget."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            # Only ship unhandled server errors (5xx range)
            # HTTPException (4xx) passes through without Sentry capture
            from app.integrations.sentry import ship_to_sentry

            request_ctx = {
                "method": request.method,
                "url": str(request.url),
                "headers": dict(request.headers),
                "query_string": str(request.query_params),
            }
            await ship_to_sentry(exc, request_ctx)
            # Re-raise — let Starlette/FastAPI generate the 500 response
            raise
