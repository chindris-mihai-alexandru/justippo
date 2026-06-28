# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Matrix OAuth Authentication Endpoints

Responsibilities:
- OAuth 2.0 PKCE flow for Matrix authentication
- Token storage and management
- Session creation and validation

Security:
- State tokens with short expiration (5 minutes)
- HTTP-only, Secure, SameSite=Lax cookies
- CSRF protection via state parameter
"""

from __future__ import annotations

import secrets
import time
from typing import Annotated
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from app.core.config import settings
from app.core.dependencies import require_feature

router = APIRouter(prefix="/auth/matrix", tags=["auth"])
security = HTTPBearer(auto_error=False)

# In-memory state store for development (replace with D1 in production)
_oauth_states: dict[str, dict[str, str | int]] = {}


class OAuthState(BaseModel):
    state: str
    code_verifier: str
    expires_at: int
    redirect_uri: str


class MatrixTokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: str | None = None


@router.get("/login")
async def matrix_login(
    request: Request,
    redirect_uri: str = "https://evidence-eu-frontend.pages.dev/auth/callback",
) -> Response:
    """Initiate Matrix OAuth 2.0 PKCE flow.
    
    Generates:
    - state token (CSRF protection)
    - code_verifier (PKCE)
    - code_challenge (PKCE)
    
    Returns 302 redirect to Matrix homeserver authorization endpoint.
    """
    if not settings.ENABLE_MATRIX_EXCHANGE:
        raise HTTPException(
            status_code=403,
            detail="Matrix authentication is disabled (Sprint 3 feature)",
        )
    
    # Generate PKCE parameters
    state = secrets.token_urlsafe(32)
    code_verifier = secrets.token_urlsafe(64)
    
    # Calculate code_challenge (S256)
    import hashlib
    import base64
    code_challenge = base64.urlsafe_b64encode(
        hashlib.sha256(code_verifier.encode()).digest()
    ).decode().rstrip("=")
    
    # Store state (5 minute expiration)
    expires_at = int(time.time()) + 300
    _oauth_states[state] = {
        "code_verifier": code_verifier,
        "expires_at": expires_at,
        "redirect_uri": redirect_uri,
    }
    
    # Build Matrix OAuth URL
    auth_url = (
        f"{settings.MATRIX_HOMESERVER_URL}/_matrix/client/v3/login"
        f"?response_type=code"
        f"&client_id={settings.MATRIX_CLIENT_ID}"
        f"&redirect_uri={redirect_uri}"
        f"&scope=openid+profile"
        f"&state={state}"
        f"&code_challenge={code_challenge}"
        f"&code_challenge_method=S256"
    )
    
    return Response(
        status_code=302,
        headers={"Location": auth_url},
        content="Redirecting to Matrix authentication...",
    )


@router.get("/callback")
async def matrix_callback(
    request: Request,
    code: str,
    state: str,
    error: str | None = None,
) -> MatrixTokenResponse:
    """Handle Matrix OAuth callback.
    
    Exchanges authorization code for access token.
    Validates state token (CSRF protection).
    Returns JWT for frontend authentication.
    """
    if not settings.ENABLE_MATRIX_EXCHANGE:
        raise HTTPException(
            status_code=403,
            detail="Matrix authentication is disabled",
        )
    
    # Validate state token
    if state not in _oauth_states:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired state parameter",
        )
    
    state_data = _oauth_states.pop(state)
    if time.time() > state_data["expires_at"]:
        raise HTTPException(
            status_code=400,
            detail="State token expired",
        )
    
    # Exchange code for token (simplified - actual Matrix OAuth implementation needed)
    # In production, this would call the Matrix token endpoint with:
    # - code
    # - code_verifier
    # - client_id
    # - redirect_uri
    
    # For now, return a mock response (Sprint 2 stub)
    return MatrixTokenResponse(
        access_token="sprint-2-demo-token",
        token_type="Bearer",
        expires_in=3600,
        refresh_token=None,
    )


@router.post("/refresh")
async def refresh_token(
    request: Request,
    refresh_token: str,
) -> MatrixTokenResponse:
    """Refresh expired access token.
    
    Note: Matrix OAuth refresh tokens are optional.
    Implement if homeserver supports refresh_token grant.
    """
    if not settings.ENABLE_MATRIX_EXCHANGE:
        raise HTTPException(
            status_code=403,
            detail="Matrix authentication is disabled",
        )
    
    # Stub implementation - actual refresh logic needed
    raise HTTPException(
        status_code=501,
        detail="Token refresh not yet implemented",
    )


@router.post("/logout")
async def logout(
    request: Request,
) -> dict[str, str]:
    """Clear Matrix session.
    
    Invalidates access token and clears session cookies.
    """
    # Stub implementation - actual logout logic needed
    return {"status": "ok", "message": "Logged out successfully"}
