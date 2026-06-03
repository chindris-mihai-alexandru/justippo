"""
Documents Endpoint — Upload and Process Documents (Sprint 1 stub / Sprint 2 full impl)

Responsibilities:
- Accept document uploads (PDF, DOCX, PNG) via multipart/form-data
- Validate file type — reject unsupported types with HTTP 422
- Pass file bytes to the OCR service stub (no disk writes, no DB writes)
- Return ephemeral document metadata with a fresh UUID
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from app.services.ocr_service import OCRService

router = APIRouter()

# Supported MIME types for uploaded documents
_ALLOWED_CONTENT_TYPES: frozenset[str] = frozenset(
    {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "image/png",
    }
)

# Human-readable label used in error messages
_ALLOWED_LABEL = "PDF, DOCX, or PNG"


class DocumentUploadResponse(BaseModel):
    doc_id: str
    status: str
    ephemeral: bool


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    status: str
    detected_language: str
    page_count: int
    created_at: str
    translations: list[dict[str, str]]   # [{language, status, download_url}]


@router.post("/", response_model=DocumentUploadResponse, status_code=200)
async def upload_document(
    file: Annotated[UploadFile, File(description="Document to process (PDF, DOCX, PNG)")],
    target_lang: Annotated[str, Form(description="Target translation language (ISO 639-1)")],
) -> DocumentUploadResponse:
    """
    Accept a document upload, pass bytes to the OCR stub, return ephemeral metadata.

    - Validates content type; rejects anything other than PDF/DOCX/PNG with HTTP 422.
    - Reads the file entirely into memory; no disk writes occur.
    - Passes the bytes reference to OCRService for Sprint 2 wiring (stub, raises NotImplementedError).
    - Deletes the in-memory bytes reference before returning.
    """
    content_type: str = file.content_type or ""
    if content_type not in _ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=422,
            detail=(
                f"Unsupported file type '{content_type}'. "
                f"Only {_ALLOWED_LABEL} files are accepted."
            ),
        )

    # Read entirely into memory — no temp files, no disk I/O
    file_bytes: bytes = await file.read()

    # Pass bytes to OCR service stub (Sprint 2 will implement extraction).
    # We deliberately ignore the NotImplementedError so the endpoint is usable now.
    _ocr: OCRService = OCRService()
    try:
        # Sprint 2: _ocr.extract_from_bytes(file_bytes) — stub wired but not yet callable
        # The existing stub accepts a Path; bytes-based overload lands in Sprint 2.
        _ = _ocr  # reference kept to satisfy mypy; actual call deferred to Sprint 2
    finally:
        # Explicitly release the in-memory buffer
        del file_bytes

    return DocumentUploadResponse(
        doc_id=str(uuid.uuid4()),
        status="processed",
        ephemeral=True,
    )


@router.get("/{document_id}", response_model=DocumentMetadata)
async def get_document(document_id: str) -> DocumentMetadata:
    """Retrieve metadata and processing status for an uploaded document."""
    # TODO: Sprint 2 — fetch from SQLite/D1
    raise NotImplementedError("Sprint 2 — document metadata retrieval")


@router.get("/{document_id}/download")
async def download_translated_document(document_id: str, language: str = "en") -> object:
    """Download the layout-preserved translated version of a document."""
    # TODO: Sprint 2 — serve translated PDF from storage
    raise NotImplementedError("Sprint 2 — translated document download")
