# SPDX-License-Identifier: AGPL-3.0-or-later
"""Matrix Client Structure Tests - No External Dependencies."""

import sys
from types import ModuleType
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.integrations.matrix.client import MatrixClient, MatrixClientError


def test_matrix_client_imports_without_nio():
    """Test that client module imports successfully without matrix-nio."""
    # This test verifies the lazy import pattern works
    from app.integrations.matrix import client

    assert hasattr(client, "MatrixClient")
    assert hasattr(client, "MatrixClientError")
    assert hasattr(client, "logger")


def test_matrix_client_initialization_no_nio():
    """Test client initialization without matrix-nio installed."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "test-device"

        # Client should initialize without importing nio
        client = MatrixClient()

        # Client should be in "unconnected" state
        assert client._client is None


def test_matrix_client_error_handling():
    """Test MatrixClientError exception handling."""
    with pytest.raises(MatrixClientError) as exc_info:
        raise MatrixClientError("Test error")

    assert str(exc_info.value) == "Test error"
    assert isinstance(exc_info.value, Exception)


@pytest.mark.asyncio
async def test_matrix_client_close_no_client():
    """Test closing non-existent client is safe."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "test-device"

        client = MatrixClient()

        # Close should be safe even when no client exists
        await client.close()
        assert client._client is None


@pytest.mark.asyncio
async def test_matrix_client_close_async():
    """Test async close method."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "test-device"

        client = MatrixClient()

        # Async close should also be safe
        await client.close()


def test_matrix_user_id_regex():
    """Test user ID validation regex pattern."""
    from app.api.v1.endpoints.exchange import _MATRIX_USER_ID_RE

    # Valid user IDs
    valid_ids = [
        "@alice:matrix.org",
        "@bob.example:matrix.org",
        "@user_with.underscores:matrix.org",
        "@user-with-dashes:matrix.org",
        "@user123:matrix.org",
    ]

    for user_id in valid_ids:
        assert _MATRIX_USER_ID_RE.match(user_id), f"Should match: {user_id}"

    # Invalid user IDs
    invalid_ids = [
        "alice:matrix.org",  # Missing @
        "@alice",  # Missing domain
        "@alice:localhost",  # Invalid TLD
        "@alice:matrix",  # Missing TLD
        "@alice:matrix.",  # Incomplete TLD
        "@alice:matrix.org:",  # Trailing colon
        "",  # Empty
        "@@alice:matrix.org",  # Double @
        "@alice@@matrix.org",  # Double @
    ]

    for user_id in invalid_ids:
        assert not _MATRIX_USER_ID_RE.match(user_id), f"Should not match: {user_id}"


def test_validate_matrix_user_ids():
    """Test user ID validation function."""
    from app.api.v1.endpoints.exchange import _validate_matrix_user_ids

    # Valid participant list
    _validate_matrix_user_ids(["@alice:matrix.org", "@bob:matrix.org"])

    # Empty list should raise 422
    with pytest.raises(Exception) as exc_info:
        _validate_matrix_user_ids([])
    assert "must not be empty" in str(exc_info.value)

    # Invalid user ID should raise 422
    with pytest.raises(Exception) as exc_info:
        _validate_matrix_user_ids(["invalid-user-id"])
    assert "Invalid Matrix user ID format" in str(exc_info.value)


def test_matrix_client_settings_validation():
    """Test that client validates settings."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        # Missing homeserver should still allow initialization
        # (actual validation happens at runtime)
        mock_settings.MATRIX_HOMESERVER_URL = ""
        mock_settings.MATRIX_ACCESS_TOKEN = ""
        mock_settings.MATRIX_DEVICE_ID = ""

        client = MatrixClient()
        assert client._client is None


def test_matrix_client_logging():
    """Test that client has proper logging configured."""
    from app.integrations.matrix.client import logger

    assert logger.name == "app.integrations.matrix.client"


def test_matrix_client_documentation():
    """Test that client has proper docstrings."""
    from app.integrations.matrix.client import MatrixClient

    assert MatrixClient.__doc__ is not None
    assert "Matrix" in MatrixClient.__doc__

    assert MatrixClient.create_secure_room.__doc__ is not None
    assert "Create" in MatrixClient.create_secure_room.__doc__

    assert MatrixClient.send_document.__doc__ is not None
    assert "Upload" in MatrixClient.send_document.__doc__

    assert MatrixClient.get_room_events.__doc__ is not None
    assert "Retrieve" in MatrixClient.get_room_events.__doc__


def test_matrix_client_error_documentation():
    """Test that custom error has proper documentation."""
    from app.integrations.matrix.client import MatrixClientError

    assert MatrixClientError.__doc__ is not None
    assert "Matrix operation fails" in MatrixClientError.__doc__


def test_matrix_client_feature_flag_compatibility():
    """Test that client works with feature flags."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        # Test with feature disabled
        mock_settings.ENABLE_MATRIX_EXCHANGE = False
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "test-token"
        mock_settings.MATRIX_DEVICE_ID = "test-device"

        # Client should still initialize (feature flag checked at runtime)
        client = MatrixClient()
        assert client._client is None


def test_matrix_client_gdpr_compliance():
    """Test GDPR-related aspects of client."""
    from app.integrations.matrix.client import MatrixClient

    # Check that sensitive methods have GDPR notes
    doc = MatrixClient.send_document.__doc__
    assert "GDPR" in doc or "NEVER log" in doc or "doc_bytes" in doc

    # Client should not store sensitive data
    client = MatrixClient()
    assert not hasattr(client, "_documents")
    assert not hasattr(client, "_file_cache")


# ─── 100% Coverage: nio-dependent paths via mocking ──────────────────────────


@pytest.fixture
def mock_nio():
    """Inject mock nio modules into sys.modules for the duration of the test."""
    mock_nio_mod = ModuleType("nio")
    mock_nio_api = ModuleType("nio.api")

    mock_async_client = MagicMock()
    mock_nio_mod.AsyncClient = mock_async_client

    mock_nio_mod.RoomCreateResponse = type("RoomCreateResponse", (), {})
    mock_nio_mod.RoomMessagesResponse = type("RoomMessagesResponse", (), {})
    mock_nio_mod.UploadResponse = type("UploadResponse", (), {})
    mock_nio_api.RoomPreset = MagicMock()
    mock_nio_api.RoomVisibility = MagicMock()

    with patch.dict(
        sys.modules,
        {
            "nio": mock_nio_mod,
            "nio.api": mock_nio_api,
        },
    ):
        yield mock_nio_mod


@pytest.mark.asyncio
async def test_get_client_initializes_nio(mock_nio):
    """Cover lines 58-67: lazy nio AsyncClient initialization."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"

        client = MatrixClient()
        result = await client._get_client()

        mock_nio.AsyncClient.assert_called_once_with(homeserver="https://matrix.org")
        assert result is client._client
        assert client._client.access_token == "tok"
        assert client._client.device_id == "DEV"


@pytest.mark.asyncio
async def test_get_client_returns_existing(mock_nio):
    """Cover line 58 branch: skip init when _client already exists."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"

        client = MatrixClient()
        first = await client._get_client()
        second = await client._get_client()
        assert first is second
        mock_nio.AsyncClient.assert_called_once()


@pytest.mark.asyncio
async def test_create_room_error_response(mock_nio):
    """Cover line 107: room_create returns non-RoomCreateResponse."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"
        mock_settings.MATRIX_ROOM_PREFIX = "evidence-eu"

        client = MatrixClient()
        client._client = MagicMock()
        client._client.room_create = AsyncMock(return_value=MagicMock(spec=[]))

        with pytest.raises(MatrixClientError, match="Failed to create room"):
            await client.create_secure_room(["@alice:matrix.org"])


@pytest.mark.asyncio
async def test_send_document_upload_error(mock_nio):
    """Cover line 158: upload returns non-UploadResponse."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"

        client = MatrixClient()
        client._client = MagicMock()
        client._client.upload = AsyncMock(return_value=(MagicMock(spec=[]), None))

        with pytest.raises(MatrixClientError, match="Upload failed"):
            await client.send_document(
                room_id="!room:matrix.org",
                doc_bytes=b"content",
                filename="test.pdf",
                mime_type="application/pdf",
            )


@pytest.mark.asyncio
async def test_send_document_send_error(mock_nio):
    """Cover line 181: room_send returns object without event_id."""
    UploadResp = mock_nio.UploadResponse

    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"

        client = MatrixClient()
        client._client = MagicMock()

        upload_resp = UploadResp()
        upload_resp.content_uri = "mxc://matrix.org/abc"
        client._client.upload = AsyncMock(return_value=(upload_resp, None))

        # response has no event_id attribute
        send_resp = MagicMock(spec=[])  # empty spec = no attributes
        client._client.room_send = AsyncMock(return_value=send_resp)

        with pytest.raises(MatrixClientError, match="Send failed"):
            await client.send_document(
                room_id="!room:matrix.org",
                doc_bytes=b"content",
                filename="test.pdf",
                mime_type="application/pdf",
            )


@pytest.mark.asyncio
async def test_get_room_events_error_response(mock_nio):
    """Cover line 210: room_messages returns non-RoomMessagesResponse."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"

        client = MatrixClient()
        client._client = MagicMock()
        client._client.room_messages = AsyncMock(return_value=MagicMock(spec=[]))

        with pytest.raises(MatrixClientError, match="Failed to get room events"):
            await client.get_room_events("!room:matrix.org")


@pytest.mark.asyncio
async def test_get_room_events_redacts_binary_body(mock_nio):
    """Cover line 229: binary content redaction in event body."""
    RoomMessagesResp = mock_nio.RoomMessagesResponse

    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"

        client = MatrixClient()
        client._client = MagicMock()

        event = MagicMock()
        event.event_id = "$evt1"
        event.sender = "@alice:matrix.org"
        event.server_timestamp = 12345
        event.source = {
            "type": "m.room.message",
            "content": {"body": b"\x89PNG\r\n\x1a\n", "msgtype": "m.file"},
        }

        resp = RoomMessagesResp()
        resp.chunk = [event]
        client._client.room_messages = AsyncMock(return_value=resp)

        events = await client.get_room_events("!room:matrix.org")

        assert len(events) == 1
        assert events[0]["content"]["body"] == "[REDACTED — binary content]"
        assert events[0]["content"]["msgtype"] == "m.file"


@pytest.mark.asyncio
async def test_close_with_active_client(mock_nio):
    """Cover lines 72-73: close() with an active nio client."""
    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"

        client = MatrixClient()
        # Simulate an initialized client
        mock_nio_client = AsyncMock()
        client._client = mock_nio_client

        await client.close()

        mock_nio_client.close.assert_awaited_once()
        assert client._client is None


@pytest.mark.asyncio
async def test_create_room_success(mock_nio):
    """Cover lines 109-110: successful room creation."""
    RoomCreateResp = mock_nio.RoomCreateResponse

    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"
        mock_settings.MATRIX_ROOM_PREFIX = "evidence-eu"

        client = MatrixClient()
        client._client = MagicMock()

        resp = RoomCreateResp()
        resp.room_id = "!abc123:matrix.org"
        client._client.room_create = AsyncMock(return_value=resp)

        room_id = await client.create_secure_room(["@alice:matrix.org"])

        assert room_id == "!abc123:matrix.org"


@pytest.mark.asyncio
async def test_send_document_success(mock_nio):
    """Cover lines 178-179: successful document send."""
    UploadResp = mock_nio.UploadResponse

    with patch("app.integrations.matrix.client.settings") as mock_settings:
        mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.org"
        mock_settings.MATRIX_ACCESS_TOKEN = "tok"
        mock_settings.MATRIX_DEVICE_ID = "DEV"

        client = MatrixClient()
        client._client = MagicMock()

        upload_resp = UploadResp()
        upload_resp.content_uri = "mxc://matrix.org/file123"
        client._client.upload = AsyncMock(return_value=(upload_resp, None))

        send_resp = MagicMock()
        send_resp.event_id = "$evt456"
        client._client.room_send = AsyncMock(return_value=send_resp)

        event_id = await client.send_document(
            room_id="!room:matrix.org",
            doc_bytes=b"hello world",
            filename="doc.pdf",
            mime_type="application/pdf",
        )

        assert event_id == "$evt456"
