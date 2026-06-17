"""
Unit tests for MatrixClient — fully mocked matrix-nio.

Creates real Python type stubs for all nio classes so that isinstance()
checks inside the client code work correctly without installing matrix-nio.

Coverage:
- MatrixClient.__init__: client is None at start
- _get_client(): lazy initialisation, returns existing client on second call
- close(): closes underlying client, resets to None; no-op when None
- create_secure_room(): success, failure (non-RoomCreateResponse)
- send_document(): success, upload failure, send failure (no event_id)
- get_room_events(): success, binary body redaction, failure
"""

from __future__ import annotations

import sys
import types
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Fake nio module — real Python types so isinstance() works
# ---------------------------------------------------------------------------


class _FakeAsyncClient:
    """Minimal stand-in for nio.AsyncClient."""

    def __init__(self, homeserver: str) -> None:
        self.homeserver = homeserver
        self.access_token: str | None = None
        self.device_id: str | None = None

    async def close(self) -> None:
        pass


class _FakeRoomCreateResponse:
    def __init__(self, room_id: str) -> None:
        self.room_id = room_id


class _FakeUploadResponse:
    def __init__(self, content_uri: str) -> None:
        self.content_uri = content_uri


class _FakeSendResponse:
    def __init__(self, event_id: str) -> None:
        self.event_id = event_id


class _FakeRoomMessagesResponse:
    def __init__(self, chunk: list[Any]) -> None:
        self.chunk = chunk


class _FakeRoomVisibility:
    private = "private"


class _FakeRoomPreset:
    trusted_private_chat = "trusted_private_chat"


def _install_fake_nio() -> None:
    """Install the fake nio module into sys.modules if not already present."""
    if "nio" in sys.modules and not isinstance(sys.modules["nio"], types.ModuleType):
        # real module is installed — skip injection
        return
    if "nio" in sys.modules:
        return

    nio_mod = types.ModuleType("nio")
    nio_mod.AsyncClient = _FakeAsyncClient  # type: ignore[attr-defined]
    nio_mod.RoomCreateResponse = _FakeRoomCreateResponse  # type: ignore[attr-defined]
    nio_mod.UploadResponse = _FakeUploadResponse  # type: ignore[attr-defined]
    nio_mod.RoomSendResponse = _FakeSendResponse  # type: ignore[attr-defined]
    nio_mod.RoomMessagesResponse = _FakeRoomMessagesResponse  # type: ignore[attr-defined]

    nio_api = types.ModuleType("nio.api")
    nio_api.RoomVisibility = _FakeRoomVisibility  # type: ignore[attr-defined]
    nio_api.RoomPreset = _FakeRoomPreset  # type: ignore[attr-defined]

    sys.modules["nio"] = nio_mod
    sys.modules["nio.api"] = nio_api


_install_fake_nio()

from app.integrations.matrix.client import MatrixClient, MatrixClientError  # noqa: E402

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_client_with_mocked_nio() -> tuple[MatrixClient, MagicMock]:
    """Return (MatrixClient, mock_nio_client) pair with _get_client pre-patched."""
    matrix_client = MatrixClient()
    mock_nio = AsyncMock(spec=_FakeAsyncClient)
    mock_nio.access_token = None
    mock_nio.device_id = None
    # Attach as the internal client so _get_client() returns it
    matrix_client._client = mock_nio
    return matrix_client, mock_nio


GDPR_HEADERS = {"X-GDPR-Consent": "test"}


# ---------------------------------------------------------------------------
# __init__ and _get_client
# ---------------------------------------------------------------------------


class TestMatrixClientInit:
    def test_client_is_none_on_init(self) -> None:
        client = MatrixClient()
        assert client._client is None

    @pytest.mark.asyncio
    async def test_get_client_creates_async_client(self) -> None:
        client = MatrixClient()
        with patch("app.core.config.settings") as mock_settings:
            mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.test.org"
            mock_settings.MATRIX_ACCESS_TOKEN = "token"
            mock_settings.MATRIX_DEVICE_ID = "DEVICE"
            c = await client._get_client()

        assert c is not None
        assert client._client is c

    @pytest.mark.asyncio
    async def test_get_client_returns_existing_client(self) -> None:
        """Second call must return the same cached instance."""
        client = MatrixClient()
        with patch("app.core.config.settings") as mock_settings:
            mock_settings.MATRIX_HOMESERVER_URL = "https://matrix.test.org"
            mock_settings.MATRIX_ACCESS_TOKEN = "token"
            mock_settings.MATRIX_DEVICE_ID = "DEVICE"
            c1 = await client._get_client()
            c2 = await client._get_client()

        assert c1 is c2


# ---------------------------------------------------------------------------
# close
# ---------------------------------------------------------------------------


class TestMatrixClientClose:
    @pytest.mark.asyncio
    async def test_close_resets_client_to_none(self) -> None:
        client, mock_nio = _make_client_with_mocked_nio()
        await client.close()
        mock_nio.close.assert_called_once()
        assert client._client is None

    @pytest.mark.asyncio
    async def test_close_is_noop_when_client_is_none(self) -> None:
        client = MatrixClient()
        assert client._client is None
        # Must not raise
        await client.close()


# ---------------------------------------------------------------------------
# create_secure_room
# ---------------------------------------------------------------------------


class TestCreateSecureRoom:
    def _patch_nio_room(self) -> dict:
        """Inject fake nio types into sys.modules so local imports inside methods resolve."""
        import sys

        nio_mod = sys.modules.get("nio")
        if nio_mod is not None:
            nio_mod.RoomCreateResponse = _FakeRoomCreateResponse
            nio_api = sys.modules.get("nio.api")
            if nio_api is not None:
                nio_api.RoomVisibility = _FakeRoomVisibility
                nio_api.RoomPreset = _FakeRoomPreset
        return {}

    @pytest.mark.asyncio
    async def test_success_returns_room_id(self) -> None:
        self._patch_nio_room()
        client, mock_nio = _make_client_with_mocked_nio()
        fake_response = _FakeRoomCreateResponse("!abc:matrix.org")
        mock_nio.room_create = AsyncMock(return_value=fake_response)

        with (
            patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio),
            patch("app.core.config.settings") as mock_settings,
        ):
            mock_settings.MATRIX_ROOM_PREFIX = "evidence-eu"
            room_id = await client.create_secure_room(["@alice:matrix.org"])

        assert room_id == "!abc:matrix.org"
        mock_nio.room_create.assert_called_once()

    @pytest.mark.asyncio
    async def test_failure_raises_matrix_client_error(self) -> None:
        self._patch_nio_room()
        client, mock_nio = _make_client_with_mocked_nio()
        # Return something that is NOT a RoomCreateResponse
        mock_nio.room_create = AsyncMock(return_value=MagicMock(spec=[]))

        with (
            patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio),
            patch("app.core.config.settings") as mock_settings,
        ):
            mock_settings.MATRIX_ROOM_PREFIX = "evidence-eu"
            with pytest.raises(MatrixClientError, match="Failed to create room"):
                await client.create_secure_room(["@bob:matrix.org"])

    @pytest.mark.asyncio
    async def test_multi_participant_is_not_direct(self) -> None:
        """is_direct should be False when more than one participant."""
        self._patch_nio_room()
        client, mock_nio = _make_client_with_mocked_nio()
        fake_response = _FakeRoomCreateResponse("!multi:matrix.org")
        mock_nio.room_create = AsyncMock(return_value=fake_response)

        with (
            patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio),
            patch("app.core.config.settings") as mock_settings,
        ):
            mock_settings.MATRIX_ROOM_PREFIX = "evidence-eu"
            await client.create_secure_room(["@alice:matrix.org", "@bob:matrix.org"])

        _, kwargs = mock_nio.room_create.call_args
        assert kwargs.get("is_direct") is False


# ---------------------------------------------------------------------------
# send_document
# ---------------------------------------------------------------------------


class TestSendDocument:
    def _patch_nio_upload(self) -> None:
        import sys

        nio_mod = sys.modules.get("nio")
        if nio_mod is not None:
            nio_mod.UploadResponse = _FakeUploadResponse

    @pytest.mark.asyncio
    async def test_success_returns_event_id(self) -> None:
        self._patch_nio_upload()
        client, mock_nio = _make_client_with_mocked_nio()
        fake_upload = _FakeUploadResponse("mxc://matrix.org/abc123")
        fake_send = _FakeSendResponse("$event123")

        mock_nio.upload = AsyncMock(return_value=(fake_upload, None))
        mock_nio.room_send = AsyncMock(return_value=fake_send)

        with patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio):
            event_id = await client.send_document(
                room_id="!room:matrix.org",
                doc_bytes=b"PDF content here",
                filename="contract.pdf",
                mime_type="application/pdf",
            )

        assert event_id == "$event123"
        mock_nio.upload.assert_called_once()
        mock_nio.room_send.assert_called_once()

    @pytest.mark.asyncio
    async def test_upload_failure_raises_error(self) -> None:
        self._patch_nio_upload()
        client, mock_nio = _make_client_with_mocked_nio()
        # Return something that is NOT an UploadResponse
        mock_nio.upload = AsyncMock(return_value=(MagicMock(spec=[]), None))

        with (
            patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio),
            pytest.raises(MatrixClientError, match="Upload failed"),
        ):
            await client.send_document(
                room_id="!room:matrix.org",
                doc_bytes=b"bytes",
                filename="doc.pdf",
                mime_type="application/pdf",
            )

    @pytest.mark.asyncio
    async def test_send_failure_raises_error(self) -> None:
        """When room_send returns a response without event_id, raises MatrixClientError."""
        self._patch_nio_upload()
        client, mock_nio = _make_client_with_mocked_nio()
        fake_upload = _FakeUploadResponse("mxc://matrix.org/xyz")
        # Response has no event_id attribute
        mock_nio.upload = AsyncMock(return_value=(fake_upload, None))
        mock_nio.room_send = AsyncMock(return_value=MagicMock(spec=[]))  # no event_id

        with (
            patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio),
            pytest.raises(MatrixClientError, match="Send failed"),
        ):
            await client.send_document(
                room_id="!room:matrix.org",
                doc_bytes=b"bytes",
                filename="doc.pdf",
                mime_type="application/pdf",
            )


# ---------------------------------------------------------------------------
# get_room_events
# ---------------------------------------------------------------------------


class TestGetRoomEvents:
    def _patch_nio_messages(self) -> None:
        import sys

        nio_mod = sys.modules.get("nio")
        if nio_mod is not None:
            nio_mod.RoomMessagesResponse = _FakeRoomMessagesResponse

    @pytest.mark.asyncio
    async def test_success_returns_event_list(self) -> None:
        self._patch_nio_messages()
        client, mock_nio = _make_client_with_mocked_nio()

        mock_event = MagicMock()
        mock_event.event_id = "$evt1"
        mock_event.sender = "@alice:matrix.org"
        mock_event.server_timestamp = 1717600000000
        mock_event.source = {
            "type": "m.room.message",
            "content": {"msgtype": "m.file", "body": "doc.pdf"},
        }

        fake_response = _FakeRoomMessagesResponse([mock_event])
        mock_nio.room_messages = AsyncMock(return_value=fake_response)

        with patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio):
            events = await client.get_room_events("!room:matrix.org", limit=10)

        assert len(events) == 1
        assert events[0]["event_id"] == "$evt1"
        assert events[0]["content"]["msgtype"] == "m.file"

    @pytest.mark.asyncio
    async def test_binary_body_is_redacted(self) -> None:
        """Bytes in content.body must be replaced with [REDACTED]."""
        self._patch_nio_messages()
        client, mock_nio = _make_client_with_mocked_nio()

        mock_event = MagicMock()
        mock_event.event_id = "$evt2"
        mock_event.sender = "@bob:matrix.org"
        mock_event.server_timestamp = 0
        mock_event.source = {
            "type": "m.room.message",
            "content": {"msgtype": "m.file", "body": b"\x89PDF binary data"},
        }

        fake_response = _FakeRoomMessagesResponse([mock_event])
        mock_nio.room_messages = AsyncMock(return_value=fake_response)

        with patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio):
            events = await client.get_room_events("!room:matrix.org")

        assert "REDACTED" in events[0]["content"]["body"]

    @pytest.mark.asyncio
    async def test_failure_raises_matrix_client_error(self) -> None:
        self._patch_nio_messages()
        client, mock_nio = _make_client_with_mocked_nio()
        # Return something that is NOT a RoomMessagesResponse
        mock_nio.room_messages = AsyncMock(return_value=MagicMock(spec=[]))

        with (
            patch.object(client, "_get_client", new_callable=AsyncMock, return_value=mock_nio),
            pytest.raises(MatrixClientError, match="Failed to get room events"),
        ):
            await client.get_room_events("!room:matrix.org")
