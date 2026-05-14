"""
Documents Endpoint — Upload, Process, and Retrieve Documents (Sprint 2)

Responsibilities:
- Accept document uploads (PDF, scanned images) from the frontend
- Trigger the document processing pipeline (OCR → layout analysis → indexing)
- Return processed document metadata and status
- Serve translated document previews
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

router = APIRouter()


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str                 # queued | processing | ready | failed
    detected_language: str
    page_count: int


class DocumentMetadata(BaseModel):
    document_id: str
    filename: str
    status: str
    detected_language: str
    page_count: int
    created_at: str
    translations: list[dict[str, str]]   # [{language, status, download_url}]


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)) -> DocumentUploadResponse:
    """
    Accept a PDF or image upload, queue it for OCR and indexing.
    Returns a document_id for polling status.
    """
    # TODO: Sprint 2 — validate file type, store to temp, enqueue processing job
    raise NotImplementedError("Sprint 2 — document upload endpoint")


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
