"""
Custom Middleware

Responsibilities:
- GDPRConsentMiddleware: block requests lacking a valid GDPR consent token
- AuditLogMiddleware: write structured audit entries for all document operations
"""

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

# Paths that must always be reachable without a consent token.
# Health probes must work for Cloudflare to detect liveness; API docs are
# unauthenticated by design.
_CONSENT_EXEMPT_PREFIXES: tuple[str, ...] = (
    "/health",            # root liveness probe (GET /health)
    "/api/v1/health",     # v1 liveness + readiness probes
    "/api/docs",          # Swagger UI
    "/api/redoc",         # ReDoc UI
    "/api/openapi.json",  # OpenAPI schema download
)


class GDPRConsentMiddleware(BaseHTTPMiddleware):
    """
    Verifies that the requesting user has provided valid GDPR consent
    before allowing access to document processing endpoints (GDPR Article 7).

    Expected header: ``X-GDPR-Consent: <token>``

    Returns HTTP 451 Unavailable For Legal Reasons when the header is
    absent and ``GDPR_CONSENT_REQUIRED=true`` in settings.

    Exempt paths (always pass through without a consent header):
        /health, /api/v1/health/*, /api/docs, /api/redoc, /api/openapi.json

    Sprint 2+: validate token signature / expiry in addition to presence.
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        from app.core.config import settings  # local import — avoids circular deps at module load

        # Consent checking can be disabled globally (e.g., local dev, unit tests).
        if not settings.GDPR_CONSENT_REQUIRED:
            return await call_next(request)

        # Health probes and API documentation are always exempt.
        path: str = request.url.path
        if any(path.startswith(prefix) for prefix in _CONSENT_EXEMPT_PREFIXES):
            return await call_next(request)

        # All other endpoints require the consent header.
        if not request.headers.get("X-GDPR-Consent"):
            return Response(
                content='{"detail": "GDPR consent required. Provide X-GDPR-Consent header."}',
                status_code=451,
                media_type="application/json",
            )

        # Token is present — pass through.
        # Sprint 2: add signature / expiry validation here before call_next.
        return await call_next(request)


class AuditLogMiddleware(BaseHTTPMiddleware):
    """
    Writes a structured audit log entry for every request touching
    document data. Required for GDPR Article 30 (records of processing).

    Log schema (metadata only — never document content):
        {timestamp, route, method, mime_type, target_lang, request_id_hash, status_code}
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # TODO: Sprint 2 — implement structured audit logging to D1/SQLite
        raise NotImplementedError("Sprint 2 — audit log middleware")
