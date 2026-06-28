# SPDX-License-Identifier: AGPL-3.0-or-later
"""Matrix OAuth Authentication Tests."""

from fastapi import FastAPI
from fastapi.testclient import TestClient


def test_matrix_auth_endpoints_not_registered_when_disabled():
    """Matrix auth endpoints return 404 when ENABLE_MATRIX_EXCHANGE is False (router not included)."""
    from app.main import app
    client = TestClient(app)
    
    # Endpoints should not be registered when feature is disabled
    headers = {"X-GDPR-Consent": "true"}
    
    response = client.get("/api/v1/auth/matrix/login", headers=headers)
    assert response.status_code == 404  # Not found - router not included
    
    response = client.get("/api/v1/auth/matrix/callback", params={"code": "test", "state": "test"}, headers=headers)
    assert response.status_code == 404
    
    response = client.post("/api/v1/auth/matrix/refresh", json={"refresh_token": "test"}, headers=headers)
    assert response.status_code == 404
    
    response = client.post("/api/v1/auth/matrix/logout", headers=headers)
    assert response.status_code == 404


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
