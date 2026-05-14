"""
Translate Endpoint — Layout-Preserving Document Translation (Sprint 2)

Responsibilities:
- Accept a document_id or raw file and target language
- Delegate to TranslationService (BabelDOC pipeline)
- Stream translation progress via SSE
- Return download URL for the translated document
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class TranslationRequest(BaseModel):
    document_id: str
    source_language: str        # ISO 639-1, or "auto" for detection
    target_language: str        # en | de | fr
    preserve_layout: bool = True


class TranslationResponse(BaseModel):
    job_id: str
    status: str                 # queued | processing | done | failed
    download_url: str | None = None


@router.post("/", response_model=TranslationResponse)
async def translate_document(request: TranslationRequest) -> TranslationResponse:
    """
    Enqueue a translation job for the given document.
    Uses BabelDOC (DocLayout-YOLO) to preserve tables, columns, and signatures.
    """
    # TODO: Sprint 2 — wire to TranslationService.translate()
    raise NotImplementedError("Sprint 2 — translation endpoint")


@router.get("/status/{job_id}", response_model=TranslationResponse)
async def get_translation_status(job_id: str) -> TranslationResponse:
    """Poll translation job status."""
    # TODO: Sprint 2 — fetch job status from DB
    raise NotImplementedError("Sprint 2 — translation status polling")
