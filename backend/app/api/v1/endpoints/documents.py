"""
Documents Endpoint — Upload and Process Documents (Sprint 2)

Responsibilities:
- Accept document uploads (PDF, DOCX, PNG) via multipart/form-data
- Validate file type — reject unsupported types with HTTP 422
- Pass file bytes to OCRService for text extraction
- Return structured document metadata including per-page OCR results
"""

import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from app.services.ocr_service import OCRService, OCRPage

router = APIRouter()
_ocr = OCRService()

# Supported MIME types for uploaded documents
_ALLOWED_CONTENT_TYPES: frozenset[str] = frozenset(
    {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "image/png",
    }
)

_ALLOWED_LABEL = "PDF, DOCX, or PNG"


class DocumentUploadResponse(BaseModel):
    doc_id: str
    status: str
    ephemeral: bool
    page_count: int
    pages: list[dict[str, object]]   # [{page: int, text: str, confidence: float|None}]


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
    Accept a document upload, run OCR extraction, and return structured page results.

    - Validates content type; rejects anything other than PDF/DOCX/PNG with HTTP 422.
    - Reads the file entirely into memory; no disk writes occur (EPHEMERAL guarantee).
    - Passes bytes to OCRService (Mistral OCR primary, Tesseract fallback).
    - Returns per-page OCR text and confidence scores.
    - target_lang is accepted for downstream translation (wired to TranslationService in Sprint 3).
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

    # EPHEMERAL: read entirely into memory — no temp files, no disk I/O
    file_bytes: bytes = await file.read()

    try:
        pages: list[OCRPage] = await _ocr.process(file_bytes, content_type)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"OCR extraction failed: {exc}",
        ) from exc
    finally:
        # Explicitly release the in-memory buffer regardless of OCR outcome
        del file_bytes

    return DocumentUploadResponse(
        doc_id=str(uuid.uuid4()),
        status="processed",
        ephemeral=True,
        page_count=len(pages),
        pages=[
            {
                "page": p["page"],
                "text": p["text"],
                "confidence": p["confidence"],
            }
            for p in pages
        ],
    )


@router.get("/{document_id}", response_model=DocumentMetadata)
async def get_document(document_id: str) -> DocumentMetadata:
    """Retrieve metadata and processing status for an uploaded document."""
    # TODO: Sprint 3 — fetch from D1
    raise HTTPException(status_code=501, detail="Sprint 3 — document metadata retrieval from D1")


@router.get("/{document_id}/download")
async def download_translated_document(document_id: str, language: str = "en") -> object:
    """Download the layout-preserved translated version of a document."""
    # TODO: Sprint 3 — serve translated PDF from R2 storage
    raise HTTPException(status_code=501, detail="Sprint 3 — translated document download from R2")
