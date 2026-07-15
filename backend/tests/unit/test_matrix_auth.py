# SPDX-License-Identifier: AGPL-3.0-or-later
"""ADR-019 Matrix OAuth 2.0 + PKCE endpoint tests."""

from __future__ import annotations

import sys
import time
from types import ModuleType
from unittest.mock import AsyncMock, MagicMock, patch
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.testclient import TestClient

from app.api.v1.endpoints import matrix_auth

METADATA = {
    "authorization_endpoint": "https://account.example/oauth2/auth",
    "token_endpoint": "https://account.example/oauth2/token",
    "revocation_endpoint": "https://account.example/oauth2/revoke",
    "registration_endpoint": "https://account.example/oauth2/register",
    "code_challenge_methods_supported": ["S256"],
}


@pytest.fixture(autouse=True)
def matrix_settings(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(matrix_auth.settings, "ENABLE_MATRIX_AUTH", True)
    monkeypatch.setattr(matrix_auth.settings, "MATRIX_CLIENT_ID", "client-123")
    monkeypatch.setattr(matrix_auth.settings, "MATRIX_HOMESERVER_URL", "https://matrix.example")
    monkeypatch.setattr(
        matrix_auth.settings,
        "MATRIX_OAUTH_CALLBACK_URL",
        "https://api.example/api/v1/auth/matrix/callback",
    )
    monkeypatch.setattr(matrix_auth.settings, "MATRIX_OAUTH_POST_LOGIN_URL", "https://app.example/")
    monkeypatch.setattr(matrix_auth.settings, "APP_ENV", "test")
    matrix_auth._oauth_states.clear()
    matrix_auth._oauth_sessions.clear()


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    app.include_router(matrix_auth.router, prefix="/auth")
    return TestClient(app)


def test_status_is_transparent_noop_when_disabled(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(matrix_auth.settings, "ENABLE_MATRIX_AUTH", False)

    response = client.get("/auth/matrix/status")

    assert response.status_code == 200
    assert response.json() == {"enabled": False, "available": False}


def test_status_returns_public_safe_discovery_reason(client: TestClient) -> None:
    error = matrix_auth.MatrixDiscoveryError(
        "incomplete_metadata", "Matrix OAuth metadata is incomplete"
    )
    with patch.object(matrix_auth, "_discover_metadata", AsyncMock(side_effect=error)):
        response = client.get("/auth/matrix/status")

    assert response.status_code == 200
    assert response.json() == {
        "enabled": True,
        "available": False,
        "reason": "incomplete_metadata",
    }
    assert "Matrix OAuth metadata is incomplete" not in response.text


@pytest.mark.asyncio
async def test_production_discovery_prefers_native_workers_fetch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(matrix_auth.settings, "APP_ENV", "production")
    native = AsyncMock(return_value=(200, METADATA))
    fallback = AsyncMock()

    with (
        patch.object(matrix_auth, "_fetch_metadata_with_workers", native),
        patch.object(matrix_auth, "_fetch_metadata_with_httpx", fallback),
    ):
        metadata = await matrix_auth._discover_metadata()

    assert metadata == METADATA
    native.assert_awaited_once()
    fallback.assert_not_awaited()


@pytest.mark.asyncio
async def test_production_discovery_falls_back_to_httpx_when_native_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(matrix_auth.settings, "APP_ENV", "production")
    native = AsyncMock(return_value=None)
    fallback = AsyncMock(return_value=(200, METADATA))

    with (
        patch.object(matrix_auth, "_fetch_metadata_with_workers", native),
        patch.object(matrix_auth, "_fetch_metadata_with_httpx", fallback),
    ):
        metadata = await matrix_auth._discover_metadata()

    assert metadata == METADATA
    fallback.assert_awaited_once()


@pytest.mark.asyncio
async def test_native_discovery_log_excludes_exception_message(
    caplog: pytest.LogCaptureFixture,
) -> None:
    workers_module = ModuleType("workers")
    workers_module.fetch = AsyncMock(  # type: ignore[attr-defined]
        side_effect=RuntimeError("sensitive-value")
    )
    with (
        patch.dict(sys.modules, {"workers": workers_module}),
        caplog.at_level("WARNING"),
    ):
        result = await matrix_auth._fetch_metadata_with_workers("https://matrix.example")

    assert result is None
    assert "RuntimeError" in caplog.text
    assert "sensitive-value" not in caplog.text


@pytest.mark.asyncio
async def test_native_discovery_converts_javascript_metadata_to_python() -> None:
    class JavaScriptMetadata:
        def to_py(self) -> dict[str, object]:
            return METADATA

    response = MagicMock(status=200)
    response.json = AsyncMock(return_value=JavaScriptMetadata())
    workers_module = ModuleType("workers")
    workers_module.fetch = AsyncMock(return_value=response)  # type: ignore[attr-defined]

    with patch.dict(sys.modules, {"workers": workers_module}):
        result = await matrix_auth._fetch_metadata_with_workers("https://matrix.example")

    assert result == (200, METADATA)


def test_login_discovers_endpoints_and_builds_pkce_request(client: TestClient) -> None:
    with patch.object(matrix_auth, "_discover_metadata", AsyncMock(return_value=METADATA)):
        response = client.get("/auth/matrix/login", follow_redirects=False)

    assert response.status_code == 302
    redirect = urlparse(response.headers["location"])
    query = parse_qs(redirect.query)
    assert (
        f"{redirect.scheme}://{redirect.netloc}{redirect.path}"
        == METADATA["authorization_endpoint"]
    )
    assert query["code_challenge_method"] == ["S256"]
    assert query["response_type"] == ["code"]
    assert query["redirect_uri"] == [matrix_auth.settings.MATRIX_OAUTH_CALLBACK_URL]
    assert "urn:matrix:client:api:*" in query["scope"][0]
    assert "urn:matrix:client:device:" in query["scope"][0]
    assert len(matrix_auth._oauth_states) == 1
    stored = next(iter(matrix_auth._oauth_states.values()))
    assert stored["code_verifier"] not in response.headers["location"]


def test_callback_rejects_missing_or_replayed_state(client: TestClient) -> None:
    response = client.get("/auth/matrix/callback", params={"code": "code-1", "state": "unknown"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid or expired state parameter"


def test_callback_exchanges_code_verifies_identity_and_sets_opaque_cookie(
    client: TestClient,
) -> None:
    state = "state-123"
    matrix_auth._oauth_states[matrix_auth._state_hash(state)] = {
        "code_verifier": "v" * 64,
        "redirect_uri": matrix_auth.settings.MATRIX_OAUTH_CALLBACK_URL,
        "device_id": "DEVICE1234",
        "expires_at": int(time.time()) + 300,
        "created_at": int(time.time()),
    }
    token_response = MagicMock(status_code=200)
    token_response.json.return_value = {
        "access_token": "matrix-access-secret",
        "refresh_token": "matrix-refresh-secret",
        "token_type": "Bearer",
        "expires_in": 3600,
    }
    whoami_response = MagicMock(status_code=200)
    whoami_response.json.return_value = {
        "user_id": "@alice:matrix.example",
        "device_id": "DEVICE1234",
    }
    http_client = AsyncMock()
    http_client.__aenter__.return_value = http_client
    http_client.__aexit__.return_value = None
    http_client.post.return_value = token_response
    http_client.get.return_value = whoami_response

    with (
        patch.object(matrix_auth, "_discover_metadata", AsyncMock(return_value=METADATA)),
        patch("app.api.v1.endpoints.matrix_auth.httpx.AsyncClient", return_value=http_client),
    ):
        response = client.get(
            "/auth/matrix/callback",
            params={"code": "code-1", "state": state},
            follow_redirects=False,
        )

    assert response.status_code == 302
    assert response.headers["location"] == "https://app.example/"
    cookie = response.headers["set-cookie"]
    assert "evidenceeu_session=" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "matrix-access-secret" not in cookie
    assert matrix_auth._state_hash(state) not in matrix_auth._oauth_states
    assert len(matrix_auth._oauth_sessions) == 1
    token_call = http_client.post.await_args
    assert token_call.kwargs["data"]["code_verifier"] == "v" * 64
    assert "Authorization" not in str(token_call.kwargs["data"])


def test_production_cookie_is_secure_and_cross_site(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(matrix_auth.settings, "APP_ENV", "production")
    response = Response()

    matrix_auth._set_session_cookie(response, "opaque-session")

    cookie = response.headers["set-cookie"]
    assert "HttpOnly" in cookie
    assert "Secure" in cookie
    assert "SameSite=none" in cookie


def test_session_returns_only_identity_not_matrix_tokens(client: TestClient) -> None:
    matrix_auth._oauth_sessions["session-1"] = {
        "session_id": "session-1",
        "matrix_user_id": "@alice:matrix.example",
        "device_id": "DEVICE1234",
        "access_token": "secret",
        "refresh_token": "refresh",
        "expires_at": int(time.time()) + 300,
    }

    client.cookies.set(matrix_auth.settings.MATRIX_OAUTH_COOKIE_NAME, "session-1")
    response = client.get("/auth/matrix/session")

    assert response.status_code == 200
    assert response.json() == {
        "authenticated": True,
        "user_id": "@alice:matrix.example",
        "device_id": "DEVICE1234",
    }
    assert "secret" not in response.text


def test_expired_session_without_refresh_token_fails_closed(client: TestClient) -> None:
    matrix_auth._oauth_sessions["expired"] = {
        "session_id": "expired",
        "matrix_user_id": "@alice:matrix.example",
        "device_id": "DEVICE1234",
        "access_token": "secret",
        "refresh_token": None,
        "expires_at": int(time.time()) - 1,
    }

    client.cookies.set(matrix_auth.settings.MATRIX_OAUTH_COOKIE_NAME, "expired")
    response = client.get("/auth/matrix/session")

    assert response.json() == {"authenticated": False, "user_id": None, "device_id": None}
    assert "expired" not in matrix_auth._oauth_sessions


def test_logout_revokes_tokens_deletes_session_and_cookie(client: TestClient) -> None:
    matrix_auth._oauth_sessions["session-1"] = {
        "session_id": "session-1",
        "matrix_user_id": "@alice:matrix.example",
        "device_id": "DEVICE1234",
        "access_token": "access",
        "refresh_token": "refresh",
        "expires_at": int(time.time()) + 300,
    }
    http_client = AsyncMock()
    http_client.__aenter__.return_value = http_client
    http_client.__aexit__.return_value = None

    with (
        patch.object(matrix_auth, "_discover_metadata", AsyncMock(return_value=METADATA)),
        patch("app.api.v1.endpoints.matrix_auth.httpx.AsyncClient", return_value=http_client),
    ):
        client.cookies.set(matrix_auth.settings.MATRIX_OAUTH_COOKIE_NAME, "session-1")
        response = client.post("/auth/matrix/logout")

    assert response.status_code == 200
    assert "session-1" not in matrix_auth._oauth_sessions
    assert http_client.post.await_count == 2
    assert "Max-Age=0" in response.headers["set-cookie"]


@pytest.mark.asyncio
async def test_production_session_storage_requires_d1(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(matrix_auth.settings, "APP_ENV", "production")
    request = Request({"type": "http", "headers": []})

    with pytest.raises(HTTPException) as raised:
        await matrix_auth._store_session(request, "session-1", {})

    assert raised.value.status_code == 503
    assert "Authentication session storage unavailable" in str(raised.value.detail)
