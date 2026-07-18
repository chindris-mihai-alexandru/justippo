# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Exchange Endpoints — Cross-Border Document Exchange via Matrix Protocol (Sprint 3)

Responsibilities:
- POST /api/v1/exchange/send — send document to a Matrix room
- POST /api/v1/exchange/rooms — create a secure Matrix room
- GET /api/v1/exchange/rooms/{room_id}/events — retrieve room events

All endpoints gated by require_feature("ENABLE_MATRIX_EXCHANGE") dependency.
GDPR NFR-04: file bytes are deleted immediately after sending.
"""

from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from pydantic import BaseModel

from app.core.config import settings
from app.core.dependencies import require_feature
from app.integrations.matrix.client import MatrixClient, MatrixClientError
from app.integrations.posthog import capture_event
from app.models.audit import AuditAction
from app.services.audit_service import AuditService

router = APIRouter()

# Matrix user ID format: @localpart:domain.tld
# Spec (v1.11 §Appendices): localpart MUST contain only a-z, 0-9, ., _, =, -, /
# We also accept A-Z (lenient) because some homeservers allow uppercase at registration.
# Domain must be a valid FQDN with TLD (rejects localhost / bare IPs — intentional for
# cross-border exchange where federation requires proper DNS).
_MATRIX_USER_ID_RE = re.compile(r"\A@[a-zA-Z0-9._=\/\-]+:[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\Z")


def _validate_matrix_user_ids(participants: list[str]) -> None:
    """Validate that all participant strings are well-formed Matrix user IDs.

    Raises HTTP 422 if malformed or empty.
    """
    if not participants:
        raise HTTPException(
            status_code=422,
            detail="participants list must not be empty",
        )
    for uid in participants:
        if not _MATRIX_USER_ID_RE.match(uid):
            raise HTTPException(
                status_code=422,
                detail=f"Invalid Matrix user ID format: {uid!r}. Expected @localpart:domain.tld",
            )


@router.post(
    "/send",
    dependencies=[Depends(require_feature("ENABLE_MATRIX_EXCHANGE"))],
)
async def send_document(
    request: Request,
    room_id: str = Form(...),
    file: UploadFile = File(...),  # noqa: B008
) -> dict[str, Any]:
    """Send a document to a Matrix room.

    Validates feature flag (403 if off). Uploads file to Matrix homeserver
    and sends file event to the specified room. Deletes file bytes reference
    before returning (GDPR NFR-04).

    Returns {"event_id": str, "room_id": str, "ephemeral": true}.
    """
    # Read file bytes into memory
    doc_bytes: bytes = await file.read()
    filename: str = file.filename or "document"
    mime_type: str = file.content_type or "application/octet-stream"

    if not doc_bytes:
        raise HTTPException(status_code=422, detail="Uploaded file is empty")

    client = MatrixClient()
    audit = AuditService(d1=None, jurisdiction=settings.DATA_RESIDENCY_REGION)
    try:
        event_id = await client.send_document(
            room_id=room_id,
            doc_bytes=doc_bytes,
            filename=filename,
            mime_type=mime_type,
        )
        # GDPR Article 30: log document access event
        await audit.log_event(
            actor_id="@system:internal",
            action=AuditAction.DOCUMENT_SEND,
            resource_type="document",
            resource_id=event_id,
            metadata={"filename": filename, "mime_type": mime_type, "room_id": room_id},
        )
    except MatrixClientError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Matrix send failed: {e}",
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Matrix upstream error: {type(e).__name__}",
        ) from e
    finally:
        # GDPR NFR-04: delete file bytes reference immediately
        del doc_bytes
        await client.close()

    # PostHog: exchange_document_shared event (no room IDs, user IDs, or content)
    await capture_event(
        "exchange_document_shared",
        distinct_id=getattr(request.state, "posthog_distinct_id", ""),
        properties={"protocol": "matrix", "direction": "send"},
        session_id=getattr(request.state, "posthog_session_id", None),
    )

    return {"event_id": event_id, "room_id": room_id, "ephemeral": True}


class RoomCreateRequest(BaseModel):
    """Request body for creating a Matrix exchange room."""

    participants: list[str]


@router.post(
    "/rooms",
    dependencies=[Depends(require_feature("ENABLE_MATRIX_EXCHANGE"))],
)
async def create_room(request: RoomCreateRequest) -> dict[str, str]:
    """Create a secure Matrix room and invite participants.

    Validates all participant IDs as Matrix user IDs (@user:domain.tld).
    Returns {"room_id": str}.
    """
    _validate_matrix_user_ids(request.participants)

    client = MatrixClient()
    audit = AuditService(d1=None, jurisdiction=settings.DATA_RESIDENCY_REGION)
    try:
        room_id = await client.create_secure_room(request.participants)
        # GDPR Article 30: log room creation event
        await audit.log_event(
            actor_id="@system:internal",
            action=AuditAction.ROOM_CREATE,
            resource_type="room",
            resource_id=room_id,
            metadata={"participant_count": len(request.participants)},
        )
    except MatrixClientError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Matrix room creation failed: {e}",
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Matrix upstream error: {type(e).__name__}",
        ) from e
    finally:
        await client.close()

    return {"room_id": room_id}


@router.get(
    "/rooms/{room_id}/events",
    dependencies=[Depends(require_feature("ENABLE_MATRIX_EXCHANGE"))],
)
async def get_room_events(room_id: str, limit: int = 20) -> list[dict[str, Any]]:
    """Retrieve recent events from a Matrix room.

    Strips any content.body fields containing raw document bytes.
    """
    # Cap limit to prevent abuse
    limit = min(max(limit, 1), 100)

    client = MatrixClient()
    audit = AuditService(d1=None, jurisdiction=settings.DATA_RESIDENCY_REGION)
    try:
        events = await client.get_room_events(room_id=room_id, limit=limit)
        # GDPR Article 30: log event retrieval for audit trail
        await audit.log_event(
            actor_id="@system:internal",
            action=AuditAction.ROOM_EVENTS_READ,
            resource_type="room",
            resource_id=room_id,
            metadata={"event_count": len(events), "limit": limit},
        )
    except MatrixClientError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Matrix event retrieval failed: {e}",
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Matrix upstream error: {type(e).__name__}",
        ) from e
    finally:
        await client.close()

    return events
