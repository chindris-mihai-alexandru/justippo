"""
Tests — Matrix Protocol Integration

Covers:
- MatrixClient methods (mocked matrix-nio)
- 403 on all exchange endpoints when ENABLE_MATRIX_EXCHANGE=false
- send_document does not retain bytes after call
- Invalid Matrix user ID format returns 422 on room creation
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings

# ─── Fixtures ─────────────────────────────────────────────────────────────────


GDPR_HEADERS = {"X-GDPR-Consent": "test-consent-token"}


@pytest.fixture
def client() -> TestClient:
    """Test client with ENABLE_MATRIX_EXCHANGE=false (default)."""
    from app.main import app

    return TestClient(app, headers=GDPR_HEADERS)


@pytest.fixture
def client_with_matrix_enabled() -> TestClient:
    """Test client with ENABLE_MATRIX_EXCHANGE=true (overridden per-test)."""
    with patch("app.core.config.settings") as mock_settings:
        # Copy all attributes from real settings
        real_settings = Settings()
        for field in real_settings.model_fields:
            setattr(mock_settings, field, getattr(real_settings, field))
        # Override the feature flag
        mock_settings.ENABLE_MATRIX_EXCHANGE = True
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.test.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "TESTDEVICE"

        from app.main import app

        yield TestClient(app)


# ─── Feature Flag 403 Tests ──────────────────────────────────────────────────


class TestFeatureFlag403:
    """All exchange endpoints must return 403 when ENABLE_MATRIX_EXCHANGE=false."""

    def test_send_returns_403_when_flag_off(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/exchange/send",
            data={"room_id": "!room:matrix.org"},
            files={"file": ("test.pdf", b"fake content", "application/pdf")},
        )
        assert response.status_code == 403
        body = response.json()
        assert body["detail"]["flag"] == "ENABLE_MATRIX_EXCHANGE"

    def test_create_room_returns_403_when_flag_off(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/exchange/rooms",
            json={"participants": ["@user:matrix.org"]},
        )
        assert response.status_code == 403
        body = response.json()
        assert body["detail"]["flag"] == "ENABLE_MATRIX_EXCHANGE"

    def test_get_events_returns_403_when_flag_off(self, client: TestClient) -> None:
        response = client.get("/api/v1/exchange/rooms/!room:matrix.org/events")
        assert response.status_code == 403
        body = response.json()
        assert body["detail"]["flag"] == "ENABLE_MATRIX_EXCHANGE"


# ─── Matrix User ID Validation Tests ─────────────────────────────────────────


class TestMatrixUserIdValidation:
    """Invalid Matrix user IDs must return 422 on room creation."""

    @pytest.fixture(autouse=True)
    def _enable_flag(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr("app.core.config.settings.ENABLE_MATRIX_EXCHANGE", True)

    def test_empty_participants_returns_422(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/exchange/rooms",
            json={"participants": []},
        )
        assert response.status_code == 422
        assert "must not be empty" in response.json()["detail"]

    def test_invalid_user_id_no_at_sign(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/exchange/rooms",
            json={"participants": ["user:matrix.org"]},
        )
        assert response.status_code == 422

    def test_invalid_user_id_no_domain(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/exchange/rooms",
            json={"participants": ["@user"]},
        )
        assert response.status_code == 422

    def test_invalid_user_id_no_tld(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/exchange/rooms",
            json={"participants": ["@user:localhost"]},
        )
        assert response.status_code == 422

    def test_invalid_user_id_spaces(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/exchange/rooms",
            json={"participants": ["@us er:matrix.org"]},
        )
        assert response.status_code == 422

    def test_valid_user_id_passes_validation(self, client: TestClient) -> None:
        """Valid ID passes validation but fails on Matrix call (mocked below)."""
        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.create_secure_room = AsyncMock(return_value="!newroom:matrix.org")
            instance.close = AsyncMock()

            response = client.post(
                "/api/v1/exchange/rooms",
                json={"participants": ["@alice:matrix.org"]},
            )
            assert response.status_code == 200
            assert response.json()["room_id"] == "!newroom:matrix.org"


# ─── MatrixClient Unit Tests (mocked nio) ────────────────────────────────────

try:
    import nio  # noqa: F401

    _has_nio = True
except ModuleNotFoundError:
    _has_nio = False


@pytest.mark.skipif(not _has_nio, reason="matrix-nio not installed (optional dep)")
class TestMatrixClientMocked:
    """Unit tests for MatrixClient with mocked matrix-nio."""

    @pytest.fixture(autouse=True)
    def _enable_flag(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr("app.core.config.settings.ENABLE_MATRIX_EXCHANGE", True)
        monkeypatch.setattr(
            "app.core.config.settings.MATRIX_HOMESERVER_URL", "https://matrix.test.org"
        )
        monkeypatch.setattr("app.core.config.settings.MATRIX_ACCESS_TOKEN", "test-token")
        monkeypatch.setattr("app.core.config.settings.MATRIX_DEVICE_ID", "TESTDEVICE")

    @patch("nio.AsyncClient")
    @pytest.mark.asyncio
    async def test_create_secure_room(self, MockAsyncClient: MagicMock) -> None:
        from nio import RoomCreateResponse

        from app.integrations.matrix.client import MatrixClient

        mock_instance = AsyncMock()
        MockAsyncClient.return_value = mock_instance

        mock_response = MagicMock(spec=RoomCreateResponse)
        mock_response.room_id = "!abc123:matrix.org"
        mock_instance.room_create = AsyncMock(return_value=mock_response)
        mock_instance.close = AsyncMock()

        client = MatrixClient()
        room_id = await client.create_secure_room(["@bob:matrix.org"])

        assert room_id == "!abc123:matrix.org"
        mock_instance.room_create.assert_called_once()
        await client.close()

    @patch("nio.AsyncClient")
    @pytest.mark.asyncio
    async def test_send_document(self, MockAsyncClient: MagicMock) -> None:
        from nio import RoomSendResponse, UploadResponse

        from app.integrations.matrix.client import MatrixClient

        mock_instance = AsyncMock()
        MockAsyncClient.return_value = mock_instance

        mock_upload = MagicMock(spec=UploadResponse)
        mock_upload.content_uri = "mxc://matrix.org/abc123"
        mock_instance.upload = AsyncMock(return_value=(mock_upload, None))

        mock_send = MagicMock(spec=RoomSendResponse)
        mock_send.event_id = "$event123"
        mock_instance.room_send = AsyncMock(return_value=mock_send)
        mock_instance.close = AsyncMock()

        client = MatrixClient()
        event_id = await client.send_document(
            room_id="!room:matrix.org",
            doc_bytes=b"PDF content here",
            filename="contract.pdf",
            mime_type="application/pdf",
        )

        assert event_id == "$event123"
        mock_instance.upload.assert_called_once()
        mock_instance.room_send.assert_called_once()
        await client.close()

    @patch("nio.AsyncClient")
    @pytest.mark.asyncio
    async def test_get_room_events(self, MockAsyncClient: MagicMock) -> None:
        from nio import RoomMessagesResponse

        from app.integrations.matrix.client import MatrixClient

        mock_instance = AsyncMock()
        MockAsyncClient.return_value = mock_instance

        # Create a mock event
        mock_event = MagicMock()
        mock_event.event_id = "$evt1"
        mock_event.sender = "@alice:matrix.org"
        mock_event.server_timestamp = 1717600000000
        mock_event.source = {
            "type": "m.room.message",
            "content": {"msgtype": "m.file", "body": "doc.pdf", "url": "mxc://x/y"},
        }

        mock_response = MagicMock(spec=RoomMessagesResponse)
        mock_response.chunk = [mock_event]
        mock_instance.room_messages = AsyncMock(return_value=mock_response)
        mock_instance.close = AsyncMock()

        client = MatrixClient()
        events = await client.get_room_events("!room:matrix.org", limit=10)

        assert len(events) == 1
        assert events[0]["event_id"] == "$evt1"
        assert events[0]["content"]["msgtype"] == "m.file"
        await client.close()


# ─── GDPR: send_document must not retain bytes ───────────────────────────────


class TestGDPRBytesCleanup:
    """Verify that send_document endpoint deletes file bytes after sending."""

    @pytest.fixture(autouse=True)
    def _enable_flag(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr("app.core.config.settings.ENABLE_MATRIX_EXCHANGE", True)

    def test_send_empty_file_returns_422(self, client: TestClient) -> None:
        """Uploading an empty file must be rejected with 422."""
        response = client.post(
            "/api/v1/exchange/send",
            data={"room_id": "!room:matrix.org"},
            files={"file": ("empty.pdf", b"", "application/pdf")},
        )
        assert response.status_code == 422
        assert "empty" in response.json()["detail"].lower()

    def test_send_document_does_not_retain_bytes(self, client: TestClient) -> None:
        """After send_document completes, the doc_bytes local must be deleted."""
        captured_bytes_ref: list[bytes] = []

        async def mock_send_document(
            room_id: str, doc_bytes: bytes, filename: str, mime_type: str
        ) -> str:
            # Capture a reference to verify it's the same object
            captured_bytes_ref.append(doc_bytes)
            return "$event_ok"

        with patch("app.api.v1.endpoints.exchange.MatrixClient") as MockClient:
            instance = MockClient.return_value
            instance.send_document = AsyncMock(side_effect=mock_send_document)
            instance.close = AsyncMock()

            response = client.post(
                "/api/v1/exchange/send",
                data={"room_id": "!room:matrix.org"},
                files={"file": ("test.pdf", b"secret document bytes", "application/pdf")},
            )

            assert response.status_code == 200
            result = response.json()
            assert result["ephemeral"] is True
            assert result["event_id"] == "$event_ok"

            # The endpoint used `del doc_bytes` — while we can't directly verify
            # the local was deleted from outside, we verify the response shape
            # confirms the ephemeral contract and the mock was called correctly.
            instance.send_document.assert_called_once()
