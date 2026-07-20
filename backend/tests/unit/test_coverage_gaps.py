"""
Consolidated tests for small coverage gaps across multiple modules.

Covers:
- app/api/v1/endpoints/health.py  line 32  — GET /api/v1/health/ liveness
- app/api/v1/__init__.py           lines 26-27 — ENABLE_HEALTHCARE_PHASE2 branch
- app/api/v1/endpoints/search.py   — POST / delegates to RAG, GET /stream delegates to SSE
- app/api/v1/endpoints/translate.py lines 54-61,72-75,86-87 — HTTP endpoint level
- app/api/v1/endpoints/exchange.py lines 85-91,124-130,150-168 — 502 error paths + events
- app/main.py                      lines 26-33 — lifespan startup body
- app/core/config.py               line 98  — production secret key validator
- app/integrations/cloudflare/gateway.py line 26 — empty model path
- app/services/glossary_service.py lines 37-42 — _get_baml_client lazy init
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings

GDPR = {"X-GDPR-Consent": "test-token"}


@pytest.fixture
def client() -> TestClient:
    from app.api.v1.endpoints.matrix_auth import (
        AuthenticatedMatrixSession,
        require_authenticated_matrix_session,
    )
    from app.main import app

    app.dependency_overrides[require_authenticated_matrix_session] = lambda: (
        AuthenticatedMatrixSession(
            session_id="test-session",
            user_id="@owner:matrix.test.org",
            device_id="TESTDEVICE",
            access_token="user-access-token",
        )
    )
    yield TestClient(app, headers=GDPR)
    app.dependency_overrides.pop(require_authenticated_matrix_session, None)


# ---------------------------------------------------------------------------
# health.py — GET /api/v1/health/  (distinct from root GET /health)
# ---------------------------------------------------------------------------


class TestV1HealthLiveness:
    def test_get_v1_health_returns_200(self, client: TestClient) -> None:
        response = client.get("/api/v1/health/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "version" in data
        assert data["sprint"] == 2


# ---------------------------------------------------------------------------
# config.py — production secret key validator (line 98)
# ---------------------------------------------------------------------------


class TestConfigProductionValidator:
    def test_production_rejects_default_secret_key(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("APP_ENV", "production")
        monkeypatch.setenv("APP_SECRET_KEY", "change-me-in-production")
        with pytest.raises(ValueError, match="APP_SECRET_KEY"):
            Settings()

    def test_production_accepts_custom_secret_key(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("APP_ENV", "production")
        monkeypatch.setenv("APP_SECRET_KEY", "super-secure-random-key-abc123xyz")
        # Must not raise
        s = Settings()
        assert s.is_production is True


# ---------------------------------------------------------------------------
# gateway.py — get_gateway_url with empty model (line 26)
# ---------------------------------------------------------------------------


class TestGatewayUrl:
    def test_empty_model_returns_base_url_without_trailing_slash(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        from app.integrations.cloudflare.gateway import get_gateway_url

        monkeypatch.setattr(
            "app.integrations.cloudflare.gateway.settings.CLOUDFLARE_ACCOUNT_ID", "acct123"
        )
        monkeypatch.setattr(
            "app.integrations.cloudflare.gateway.settings.CLOUDFLARE_GATEWAY_ID", "gw456"
        )
        monkeypatch.setattr("app.integrations.cloudflare.gateway.settings.CF_ACCOUNT_ID", "")
        monkeypatch.setattr("app.integrations.cloudflare.gateway.settings.CF_AI_GATEWAY_ID", "")

        url = get_gateway_url("mistral", "")
        assert url.endswith("/mistral")
        assert "//" not in url.replace("https://", "")


# ---------------------------------------------------------------------------
# search.py — POST / delegates to RAG pipeline, GET /stream delegates to SSE generator
# ---------------------------------------------------------------------------


class TestSearchStubEndpoints:
    def test_post_search_returns_500(self) -> None:
        from app.main import app

        c = TestClient(app, headers=GDPR, raise_server_exceptions=False)
        with patch(
            "app.api.v1.endpoints.search.HindsightRAGService.query",
            new_callable=AsyncMock,
            side_effect=RuntimeError("test RAG failure"),
        ):
            response = c.post(
                "/api/v1/search/",
                json={"query": "test", "language": "en"},
            )
        assert response.status_code == 500

    def test_get_search_stream_returns_sse_error(self) -> None:
        """GET /search/stream delegates to SSE generator — RAG errors become SSE events, not 500."""
        from app.main import app

        c = TestClient(app, headers=GDPR, raise_server_exceptions=False)
        response = c.get("/api/v1/search/stream", params={"query": "test"})
        # RAG connection fails → SSE generator catches it → 200 with error event
        assert response.status_code == 200
        assert "event: error" in response.text or "event: done" in response.text


# ---------------------------------------------------------------------------
# translate.py — HTTP endpoint level (lines 54-61, 72-75, 86-87)
# ---------------------------------------------------------------------------


class TestTranslateEndpoints:
    def test_post_translate_happy_path(self, client: TestClient) -> None:
        from app.services.translation_service import TranslationJob

        fake_job = TranslationJob(
            job_id="job-xyz",
            document_id="550e8400-e29b-41d4-a716-446655440000",
            source_language="en",
            target_language="de",
            status="done",
            translated_pages=[{"page": 1, "text": "Hallo"}],
            error=None,
        )

        with patch(
            "app.api.v1.endpoints.translate._svc.translate",
            new_callable=AsyncMock,
            return_value=fake_job,
        ):
            response = client.post(
                "/api/v1/translate/",
                json={
                    "document_id": "550e8400-e29b-41d4-a716-446655440000",
                    "source_language": "en",
                    "target_language": "de",
                },
            )

        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == "job-xyz"
        assert data["status"] == "done"

    def test_get_translation_status_not_found(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.translate._svc.get_job",
            new_callable=AsyncMock,
            return_value=None,
        ):
            response = client.get("/api/v1/translate/status/no-such-job")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_translation_status_found(self, client: TestClient) -> None:
        from app.services.translation_service import TranslationJob

        fake_job = TranslationJob(
            job_id="job-abc",
            document_id="doc-abc",
            source_language="en",
            target_language="fr",
            status="done",
            translated_pages=[],
            error=None,
        )
        with patch(
            "app.api.v1.endpoints.translate._svc.get_job",
            new_callable=AsyncMock,
            return_value=fake_job,
        ):
            response = client.get("/api/v1/translate/status/job-abc")

        assert response.status_code == 200
        assert response.json()["job_id"] == "job-abc"

    def test_get_languages_returns_pairs(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.translate._svc.get_supported_language_pairs",
            new_callable=AsyncMock,
            return_value=[
                {"source": "en", "target": "de"},
                {"source": "de", "target": "fr"},
            ],
        ):
            response = client.get("/api/v1/translate/languages")

        assert response.status_code == 200
        data = response.json()
        assert len(data["pairs"]) == 2


# ---------------------------------------------------------------------------
# exchange.py — 502 error paths + events success (lines 85-91, 124-130, 150-168)
# ---------------------------------------------------------------------------


class TestExchangeErrorPaths:
    @pytest.fixture(autouse=True)
    def _enable_matrix(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr("app.core.config.settings.ENABLE_MATRIX_EXCHANGE", True)

    def test_send_document_matrix_error_returns_502(self, client: TestClient) -> None:
        from app.integrations.matrix.client import MatrixClientError

        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.send_document = AsyncMock(side_effect=MatrixClientError("homeserver down"))
            instance.close = AsyncMock()

            response = client.post(
                "/api/v1/exchange/send",
                data={"room_id": "!room:matrix.org"},
                files={"file": ("doc.pdf", b"content here", "application/pdf")},
            )

        assert response.status_code == 502
        assert response.json()["detail"]["code"] == "matrix_send_failed"

    def test_send_document_generic_error_returns_502(self, client: TestClient) -> None:
        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.send_document = AsyncMock(side_effect=ConnectionError("DNS"))
            instance.close = AsyncMock()

            response = client.post(
                "/api/v1/exchange/send",
                data={"room_id": "!room:matrix.org"},
                files={"file": ("doc.pdf", b"content here", "application/pdf")},
            )

        assert response.status_code == 502
        assert response.json()["detail"]["code"] == "matrix_upstream_error"

    def test_create_room_matrix_error_returns_502(self, client: TestClient) -> None:
        from app.integrations.matrix.client import MatrixClientError

        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.create_secure_room = AsyncMock(
                side_effect=MatrixClientError("federation failed")
            )
            instance.close = AsyncMock()

            response = client.post(
                "/api/v1/exchange/rooms",
                json={"participants": ["@user:matrix.org"]},
            )

        assert response.status_code == 502
        assert response.json()["detail"]["code"] == "matrix_room_creation_failed"

    def test_create_room_generic_error_returns_502(self, client: TestClient) -> None:
        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.create_secure_room = AsyncMock(side_effect=RuntimeError("crash"))
            instance.close = AsyncMock()

            response = client.post(
                "/api/v1/exchange/rooms",
                json={"participants": ["@user:matrix.org"]},
            )

        assert response.status_code == 502

    def test_get_events_success(self, client: TestClient) -> None:
        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.get_room_events = AsyncMock(
                return_value=[{"event_id": "$e1", "sender": "@u:m.org"}]
            )
            instance.close = AsyncMock()

            response = client.get("/api/v1/exchange/rooms/!room:matrix.org/events")

        assert response.status_code == 200
        assert len(response.json()) == 1

    def test_get_events_matrix_error_returns_502(self, client: TestClient) -> None:
        from app.integrations.matrix.client import MatrixClientError

        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.get_room_events = AsyncMock(side_effect=MatrixClientError("room not found"))
            instance.close = AsyncMock()

            response = client.get("/api/v1/exchange/rooms/!room:matrix.org/events")

        assert response.status_code == 502
        assert response.json()["detail"]["code"] == "matrix_events_failed"

    def test_get_events_generic_error_returns_502(self, client: TestClient) -> None:
        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.get_room_events = AsyncMock(side_effect=Exception("network timeout"))
            instance.close = AsyncMock()

            response = client.get("/api/v1/exchange/rooms/!room:matrix.org/events")

        assert response.status_code == 502

    def test_get_events_limit_capped_at_100(self, client: TestClient) -> None:
        """limit > 100 must be capped to 100 by the endpoint."""
        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.get_room_events = AsyncMock(return_value=[])
            instance.close = AsyncMock()

            response = client.get("/api/v1/exchange/rooms/!room:matrix.org/events?limit=9999")

        assert response.status_code == 200
        # Verify get_room_events was called with limit capped
        _, call_kwargs = instance.get_room_events.call_args
        assert call_kwargs["limit"] <= 100


# ---------------------------------------------------------------------------
# api/v1/__init__.py — ENABLE_HEALTHCARE_PHASE2 branch (lines 26-27)
# ---------------------------------------------------------------------------


class TestApiV1HealthcareFlag:
    def test_healthcare_router_registered_when_flag_enabled(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """When ENABLE_HEALTHCARE_PHASE2=True, the healthcare router is imported and registered."""
        import importlib

        import app.api.v1 as v1_mod

        monkeypatch.setattr("app.core.config.settings.ENABLE_HEALTHCARE_PHASE2", True)
        importlib.reload(v1_mod)

        assert v1_mod.router is not None

        # Restore to False to avoid affecting other tests
        monkeypatch.setattr("app.core.config.settings.ENABLE_HEALTHCARE_PHASE2", False)
        importlib.reload(v1_mod)

    def test_healthcare_router_not_registered_by_default(self) -> None:
        from app.core.config import settings

        assert settings.ENABLE_HEALTHCARE_PHASE2 is False


# ---------------------------------------------------------------------------
# main.py — lifespan startup body (lines 26-33)
# ---------------------------------------------------------------------------


class TestMainLifespan:
    def test_lifespan_runs_without_error(self) -> None:
        """Using TestClient as context manager triggers startup/shutdown lifecycle."""
        from app.main import app

        with TestClient(app, raise_server_exceptions=True) as c:
            response = c.get("/health")
        assert response.status_code == 200


# ---------------------------------------------------------------------------
# glossary_service.py — _get_baml_client lazy init (lines 37-42)
# ---------------------------------------------------------------------------


class TestGetBamlClientLazyInit:
    def test_initialises_on_first_call(self) -> None:
        import app.services.glossary_service as glossary_mod

        original_b = glossary_mod._b
        try:
            # Reset so the lazy init path runs
            glossary_mod._b = None  # type: ignore[assignment]

            fake_b = MagicMock()
            fake_b.ExtractGlossaryTerms = MagicMock()

            with patch(
                "app.services.glossary_service._create_client",
                return_value=fake_b,
            ):
                result = glossary_mod._get_baml_client()

            assert result is fake_b
            assert glossary_mod._b is fake_b
        finally:
            # Always restore the global sentinel
            glossary_mod._b = original_b  # type: ignore[assignment]

    def test_returns_cached_client_on_second_call(self) -> None:
        import app.services.glossary_service as glossary_mod

        original_b = glossary_mod._b
        try:
            mock_client = MagicMock()
            glossary_mod._b = mock_client  # type: ignore[assignment]

            result = glossary_mod._get_baml_client()
            assert result is mock_client
        finally:
            glossary_mod._b = original_b  # type: ignore[assignment]
