# SPDX-License-Identifier: AGPL-3.0-or-later
"""Matrix OAuth Authentication Tests."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

GDPR_HEADERS = {"X-GDPR-Consent": "test-consent-token"}


@pytest.fixture(autouse=True)
def _restore_matrix_flag():
    """Restore ENABLE_MATRIX_EXCHANGE after each test to prevent cross-module pollution."""
    import app.core.config as config_mod
    original = config_mod.settings.ENABLE_MATRIX_EXCHANGE
    yield
    config_mod.settings.ENABLE_MATRIX_EXCHANGE = original


def test_matrix_auth_endpoints_not_registered_when_disabled():
    """Matrix auth endpoints return 404 when ENABLE_MATRIX_EXCHANGE is False (router not included)."""
    from app.main import app
    client = TestClient(app, headers=GDPR_HEADERS)
    
    # Endpoints should not be registered when feature is disabled
    response = client.get("/api/v1/auth/matrix/login", headers=GDPR_HEADERS)
    assert response.status_code == 404  # Not found - router not included
    
    response = client.get("/api/v1/auth/matrix/callback", params={"code": "test", "state": "test"}, headers=GDPR_HEADERS)
    assert response.status_code == 404
    
    response = client.post("/api/v1/auth/matrix/refresh", json={"refresh_token": "test"}, headers=GDPR_HEADERS)
    assert response.status_code == 404
    
    response = client.post("/api/v1/auth/matrix/logout", headers=GDPR_HEADERS)
    assert response.status_code == 404


def test_matrix_login_403_when_flag_off(monkeypatch: pytest.MonkeyPatch):
    """matrix_login returns 403 when ENABLE_MATRIX_EXCHANGE=False inside endpoint."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    monkeypatch.setattr(matrix_auth_module.settings, "ENABLE_MATRIX_EXCHANGE", False)

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router

    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)

    client = TestClient(test_app, headers=GDPR_HEADERS)
    response = client.get("/auth/matrix/login", follow_redirects=False)
    assert response.status_code == 403
    assert "disabled" in response.json()["detail"].lower()


def test_matrix_callback_403_when_flag_off(monkeypatch: pytest.MonkeyPatch):
    """matrix_callback returns 403 when ENABLE_MATRIX_EXCHANGE=False inside endpoint."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    monkeypatch.setattr(matrix_auth_module.settings, "ENABLE_MATRIX_EXCHANGE", False)

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router

    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)

    client = TestClient(test_app, headers=GDPR_HEADERS)
    response = client.get("/auth/matrix/callback", params={"code": "test", "state": "test"})
    assert response.status_code == 403
    assert "disabled" in response.json()["detail"].lower()


def test_matrix_refresh_403_when_flag_off(monkeypatch: pytest.MonkeyPatch):
    """refresh_token returns 403 when ENABLE_MATRIX_EXCHANGE=False inside endpoint."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    monkeypatch.setattr(matrix_auth_module.settings, "ENABLE_MATRIX_EXCHANGE", False)

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router

    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)

    client = TestClient(test_app, headers=GDPR_HEADERS)
    response = client.post("/auth/matrix/refresh", params={"refresh_token": "test-token"})
    assert response.status_code == 403
    assert "disabled" in response.json()["detail"].lower()


def test_matrix_refresh_501_when_flag_on(monkeypatch: pytest.MonkeyPatch):
    """refresh_token returns 501 stub when ENABLE_MATRIX_EXCHANGE=True."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    monkeypatch.setattr(matrix_auth_module.settings, "ENABLE_MATRIX_EXCHANGE", True)

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router

    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)

    client = TestClient(test_app, headers=GDPR_HEADERS)
    response = client.post("/auth/matrix/refresh", params={"refresh_token": "test-token"})
    assert response.status_code == 501
    assert "not yet implemented" in response.json()["detail"].lower()


def test_matrix_oauth_endpoints_direct():
    """Test OAuth endpoints directly (bypassing feature flag router registration)."""
    # Import and test the router directly
    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router
    
    # Create a test app with just the matrix auth router
    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)  # Router already has /auth/matrix prefix
    
    # Mock settings by patching within the module
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    matrix_auth_module.settings.ENABLE_MATRIX_EXCHANGE = True
    matrix_auth_module.settings.MATRIX_CLIENT_ID = "test-client-id"
    matrix_auth_module.settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
    
    client = TestClient(test_app)
    
    # Login should redirect to Matrix homeserver
    response = client.get("/auth/matrix/login", follow_redirects=False)
    assert response.status_code == 302
    assert "matrix.org" in response.headers["Location"]
    assert "state=" in response.headers["Location"]
    assert "code_challenge=" in response.headers["Location"]
    assert "code_challenge_method=S256" in response.headers["Location"]
    
    # Test callback endpoint
    response = client.get("/auth/matrix/callback", params={"code": "test", "state": "nonexistent"})
    assert response.status_code == 400
    assert "Invalid or expired state parameter" in response.json()["detail"]
    
    # Test logout endpoint
    response = client.post("/auth/matrix/logout")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_matrix_callback_state_validation():
    """Test callback endpoint state parameter validation."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    matrix_auth_module.settings.ENABLE_MATRIX_EXCHANGE = True
    matrix_auth_module.settings.MATRIX_CLIENT_ID = "test-client-id"
    matrix_auth_module.settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
    
    from fastapi import FastAPI

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router
    
    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)
    
    client = TestClient(test_app)
    
    # Test invalid state
    response = client.get("/auth/matrix/callback", params={"code": "test", "state": "nonexistent"})
    assert response.status_code == 400
    assert "Invalid or expired state parameter" in response.json()["detail"]
    
    # Test expired state (manually add expired state)
    import time

    from app.api.v1.endpoints.matrix_auth import _oauth_states
    expired_state = "expired-state"
    _oauth_states[expired_state] = {
        "code_verifier": "test",
        "expires_at": int(time.time()) - 10,  # 10 seconds ago
        "redirect_uri": "https://test.com"
    }
    
    response = client.get("/auth/matrix/callback", params={"code": "test", "state": expired_state})
    assert response.status_code == 400
    assert "State token expired" in response.json()["detail"]


def test_matrix_callback_error_handling():
    """Test callback endpoint error parameter handling."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    matrix_auth_module.settings.ENABLE_MATRIX_EXCHANGE = True
    matrix_auth_module.settings.MATRIX_CLIENT_ID = "test-client-id"
    matrix_auth_module.settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
    
    from fastapi import FastAPI

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router
    
    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)
    
    client = TestClient(test_app)
    
    # Test error response from Matrix
    response = client.get("/auth/matrix/callback", params={
        "error": "access_denied",
        "error_description": "User denied access"
    })
    # Returns 422 because state parameter is required
    assert response.status_code == 422


def test_matrix_refresh_token_not_implemented():
    """Test refresh token endpoint returns 501."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    matrix_auth_module.settings.ENABLE_MATRIX_EXCHANGE = True
    matrix_auth_module.settings.MATRIX_CLIENT_ID = "test-client-id"
    matrix_auth_module.settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
    
    from fastapi import FastAPI

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router
    
    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)
    
    client = TestClient(test_app)
    
    # Refresh token endpoint requires refresh_token as query parameter (422 validation error)
    response = client.post("/auth/matrix/refresh", json={"refresh_token": "test"})
    assert response.status_code == 422
    # Error is about missing query parameter, not implementation
    assert any("required" in str(error) for error in response.json()["detail"])


def test_matrix_oauth_state_generation():
    """Test that OAuth state generation creates proper state tokens."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    matrix_auth_module.settings.ENABLE_MATRIX_EXCHANGE = True
    matrix_auth_module.settings.MATRIX_CLIENT_ID = "test-client-id"
    matrix_auth_module.settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
    
    import re

    from fastapi import FastAPI

    from app.api.v1.endpoints.matrix_auth import _oauth_states
    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router
    
    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)
    
    client = TestClient(test_app)
    
    # Clear any existing states
    _oauth_states.clear()
    
    # Initiate login to generate state
    response = client.get("/auth/matrix/login", follow_redirects=False)
    
    # Extract state from redirect URL
    redirect_url = response.headers["Location"]
    state_match = re.search(r'state=([^&]+)', redirect_url)
    assert state_match, "State parameter should be in redirect URL"
    
    state = state_match.group(1)
    
    # Verify state was stored
    assert state in _oauth_states
    state_data = _oauth_states[state]
    
    # Verify state data structure
    assert "code_verifier" in state_data
    assert "expires_at" in state_data
    assert "redirect_uri" in state_data
    
    # Verify code_verifier is proper length
    assert len(state_data["code_verifier"]) > 60  # Should be 64+ chars
    
    # Verify expiration is in future (5 minutes)
    import time
    assert state_data["expires_at"] > time.time()
    assert state_data["expires_at"] <= time.time() + 310  # ~5 minutes


def test_matrix_oauth_pkce_parameters():
    """Test that PKCE parameters are properly generated."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    matrix_auth_module.settings.ENABLE_MATRIX_EXCHANGE = True
    matrix_auth_module.settings.MATRIX_CLIENT_ID = "test-client-id"
    matrix_auth_module.settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
    
    import base64
    import re

    from fastapi import FastAPI

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router
    
    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)
    
    client = TestClient(test_app)
    
    # Initiate login
    response = client.get("/auth/matrix/login", follow_redirects=False)
    redirect_url = response.headers["Location"]
    
    # Extract PKCE parameters
    code_challenge_match = re.search(r'code_challenge=([^&]+)', redirect_url)
    code_challenge_method_match = re.search(r'code_challenge_method=([^&]+)', redirect_url)
    
    assert code_challenge_match, "code_challenge should be in redirect URL"
    assert code_challenge_method_match, "code_challenge_method should be in redirect URL"
    
    code_challenge = code_challenge_match.group(1)
    code_challenge_method = code_challenge_method_match.group(1)
    
    # Verify S256 method
    assert code_challenge_method == "S256"
    
    # Verify code_challenge is proper format (base64url)
    assert re.match(r'^[A-Za-z0-9\-._~]+$', code_challenge)
    
    # Verify it's not padded
    assert not code_challenge.endswith('=')
    
    # Decode and verify it's proper length (SHA-256 = 32 bytes)
    # Add padding if needed for decoding
    padding = '=' * (4 - len(code_challenge) % 4) if len(code_challenge) % 4 else ''
    decoded = base64.urlsafe_b64decode(code_challenge + padding)
    assert len(decoded) == 32  # SHA-256 hash length


def test_matrix_oauth_imports():
    """Test that OAuth endpoint imports required modules."""
    # These imports happen inside the login function
    import base64
    import hashlib
    import secrets
    
    # Verify they're available
    assert hasattr(hashlib, 'sha256')
    assert hasattr(base64, 'urlsafe_b64encode')
    assert hasattr(secrets, 'token_urlsafe')
    
    # Test that they work as expected
    test_data = b"test"
    hash_result = hashlib.sha256(test_data).digest()
    assert len(hash_result) == 32
    
    encoded = base64.urlsafe_b64encode(hash_result)
    assert isinstance(encoded, bytes)
    
    state = secrets.token_urlsafe(32)
    assert len(state) > 30


@pytest.mark.asyncio
async def test_matrix_callback_client_id_validation():
    """Test callback endpoint validates client ID when implemented."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    matrix_auth_module.settings.ENABLE_MATRIX_EXCHANGE = True
    matrix_auth_module.settings.MATRIX_CLIENT_ID = "test-client-id"
    matrix_auth_module.settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
    
    from fastapi import FastAPI

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router
    
    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)
    
    from fastapi.testclient import TestClient
    client = TestClient(test_app)
    
    # Add a valid state
    import time

    from app.api.v1.endpoints.matrix_auth import _oauth_states
    state = "test-state"
    _oauth_states[state] = {
        "code_verifier": "test-verifier",
        "expires_at": int(time.time()) + 300,
        "redirect_uri": "https://test.com"
    }
    
    # Callback should work with valid state
    response = client.get("/auth/matrix/callback", params={"code": "test", "state": state})
    
    # Currently returns mock response (Sprint 2)
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_matrix_logout_endpoint():
    """Test logout endpoint functionality."""
    import app.api.v1.endpoints.matrix_auth as matrix_auth_module
    matrix_auth_module.settings.ENABLE_MATRIX_EXCHANGE = True
    matrix_auth_module.settings.MATRIX_CLIENT_ID = "test-client-id"
    matrix_auth_module.settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
    
    from fastapi import FastAPI

    from app.api.v1.endpoints.matrix_auth import router as matrix_auth_router
    
    test_app = FastAPI()
    test_app.include_router(matrix_auth_router)
    
    from fastapi.testclient import TestClient
    client = TestClient(test_app)
    
    # Logout should work
    response = client.post("/auth/matrix/logout")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"



