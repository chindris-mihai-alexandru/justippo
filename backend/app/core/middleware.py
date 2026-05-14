"""
Custom Middleware

Responsibilities:
- GDPRConsentMiddleware: block requests lacking a valid GDPR consent token
- AuditLogMiddleware: write structured audit entries for all document operations
- Both are placeholders — activated progressively across sprints
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class GDPRConsentMiddleware(BaseHTTPMiddleware):
    """
    Verifies that the requesting user has provided valid GDPR consent
    before allowing access to document processing endpoints.

    Consent token is expected in the X-GDPR-Consent header.
    """

    async def dispatch(self, request: Request, call_next: object) -> Response:
        # TODO: Sprint 1 — implement consent token verification
        # Skip consent check for health and docs endpoints
        # Return 451 Unavailable For Legal Reasons if consent missing
        raise NotImplementedError("Sprint 1 — GDPR consent verification")


class AuditLogMiddleware(BaseHTTPMiddleware):
    """
    Writes a structured audit log entry for every request touching
    document data. Required for GDPR Article 30 (records of processing).
    """

    async def dispatch(self, request: Request, call_next: object) -> Response:
        # TODO: Sprint 2 — implement structured audit logging to D1/SQLite
        raise NotImplementedError("Sprint 2 — audit log middleware")
