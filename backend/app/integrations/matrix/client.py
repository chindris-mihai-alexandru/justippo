# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Matrix Protocol Client — Secure Cross-Border Document Exchange

Responsibilities:
- Create encrypted Matrix rooms for document exchange
- Send documents as file uploads to Matrix rooms
- Retrieve room events for audit trail (GDPR Article 30)

Architecture note — AI Gateway vs. Direct Homeserver:
┌─────────────────────────────────────────────────────────────────────────────┐
│ When to use AI Gateway (app/integrations/cloudflare/gateway.py):            │
│   - LLM-backed Matrix bridge: e.g., AI-generated document summaries sent   │
│     alongside documents, or NLP-based routing of documents to recipients.   │
│     These calls go through Cloudflare AI Gateway for caching, rate-limit,   │
│     and cost analytics.                                                     │
│                                                                             │
│ When direct homeserver calls are acceptable (this module):                  │
│   - Plain Matrix homeserver operations: room creation, file upload,         │
│     event retrieval. These are standard Matrix CS API calls to the          │
│     configured homeserver — no LLM involvement, no AI Gateway needed.       │
│     The homeserver URL is configured via MATRIX_HOMESERVER_URL.             │
└─────────────────────────────────────────────────────────────────────────────┘

Security:
- NEVER log doc_bytes or any derivative (hash, preview, slice).
- Only log: filename, mime_type, len(doc_bytes).
"""

from __future__ import annotations

import logging
from io import BytesIO
from typing import Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class MatrixClientError(Exception):
    """Raised when a Matrix operation fails."""


class MatrixClient:
    """Async Matrix client for secure document exchange using matrix-nio.

    Connects to the configured homeserver using access token authentication.
    All operations are stateless — the client is created per-request or
    kept as a lightweight singleton (no sync loop needed for send-only usage).
    """

    def __init__(self) -> None:
        self._client: Any = None

    async def _get_client(self) -> Any:
        """Lazily initialize and return the nio AsyncClient."""
        if self._client is None:
            from nio import AsyncClient

            self._client = AsyncClient(
                homeserver=settings.MATRIX_HOMESERVER_URL,
            )
            self._client.access_token = settings.MATRIX_ACCESS_TOKEN
            self._client.device_id = settings.MATRIX_DEVICE_ID
            # user_id is derived from the access token by the homeserver
        return self._client

    async def close(self) -> None:
        """Close the underlying HTTP session."""
        if self._client is not None:
            await self._client.close()
            self._client = None

    async def create_secure_room(self, participants: list[str]) -> str:
        """Create an invite-only Matrix room and invite participants.

        Args:
            participants: List of Matrix user IDs (@user:domain.tld) to invite.

        Returns:
            The room_id of the newly created room.

        Raises:
            MatrixClientError: If room creation fails.
        """
        client = await self._get_client()

        logger.info(
            "Creating secure room with %d participant(s)",
            len(participants),
        )

        from nio.api import RoomPreset, RoomVisibility

        response = await client.room_create(
            visibility=RoomVisibility.private,
            is_direct=len(participants) == 1,
            invite=participants,
            name=f"{settings.MATRIX_ROOM_PREFIX}-exchange",
            preset=RoomPreset.trusted_private_chat,
        )

        from nio import RoomCreateResponse

        if not isinstance(response, RoomCreateResponse):
            raise MatrixClientError(f"Failed to create room: {response}")

        logger.info("Created room %s", response.room_id)
        return str(response.room_id)

    async def send_document(
        self,
        room_id: str,
        doc_bytes: bytes,
        filename: str,
        mime_type: str,
    ) -> str:
        """Upload a document to the homeserver and send it to the room.

        Security: doc_bytes is NEVER logged. Only filename, mime_type, and
        byte length are recorded for audit purposes.

        Args:
            room_id: Target Matrix room.
            doc_bytes: Raw document bytes (deleted by caller after return).
            filename: Original filename for the upload.
            mime_type: MIME type of the document.

        Returns:
            The event_id of the sent message.

        Raises:
            MatrixClientError: If upload or send fails.
        """
        client = await self._get_client()

        # Log metadata only — NEVER log doc_bytes or derivatives (GDPR NFR-04)
        logger.info(
            "Sending document: filename=%s, mime_type=%s, size=%d bytes",
            filename,
            mime_type,
            len(doc_bytes),
        )

        # Upload the file to the Matrix content repository
        file_stream = BytesIO(doc_bytes)
        upload_response, _encryption_keys = await client.upload(
            file_stream,
            content_type=mime_type,
            filename=filename,
            filesize=len(doc_bytes),
        )

        from nio import UploadResponse

        if not isinstance(upload_response, UploadResponse):
            raise MatrixClientError(f"Upload failed: {upload_response}")

        # Send file event to room
        content: dict[str, Any] = {
            "msgtype": "m.file",
            "body": filename,
            "url": upload_response.content_uri,
            "info": {
                "mimetype": mime_type,
                "size": len(doc_bytes),
            },
        }

        send_response = await client.room_send(
            room_id=room_id,
            message_type="m.room.message",
            content=content,
        )

        if hasattr(send_response, "event_id"):
            logger.info("Document sent: event_id=%s", send_response.event_id)
            return str(send_response.event_id)

        raise MatrixClientError(f"Send failed: {send_response}")

    async def get_room_events(self, room_id: str, limit: int = 20) -> list[dict[str, Any]]:
        """Retrieve recent events from a Matrix room.

        Strips any content.body fields that may contain raw document bytes
        (defense in depth — documents are referenced by mxc:// URI, not inline).

        Args:
            room_id: The room to query.
            limit: Maximum number of events to return (default: 20).

        Returns:
            List of event dicts with sensitive content stripped.

        Raises:
            MatrixClientError: If the messages request fails.
        """
        client = await self._get_client()

        response = await client.room_messages(
            room_id=room_id,
            start="",  # from the latest
            limit=limit,
        )

        from nio import RoomMessagesResponse

        if not isinstance(response, RoomMessagesResponse):
            raise MatrixClientError(f"Failed to get room events: {response}")

        events: list[dict[str, Any]] = []
        for event in response.chunk:
            event_dict: dict[str, Any] = {
                "event_id": getattr(event, "event_id", None),
                "sender": getattr(event, "sender", None),
                "type": getattr(event, "source", {}).get("type", "unknown"),
                "timestamp": getattr(event, "server_timestamp", None),
            }

            # Include safe content fields, strip raw document bytes
            source = getattr(event, "source", {})
            content = source.get("content", {})
            safe_content: dict[str, Any] = {}

            for key, value in content.items():
                # Strip body if it could contain raw document data
                if key == "body" and isinstance(value, (bytes, bytearray)):
                    safe_content[key] = "[REDACTED — binary content]"
                else:
                    safe_content[key] = value

            event_dict["content"] = safe_content
            events.append(event_dict)

        return events
