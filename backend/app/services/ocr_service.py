"""
OCR Service — Document Text and Layout Extraction (Sprint 2)

Responsibilities:
- Accept uploaded PDF or image files
- Extract text content preserving reading order and structure
- Detect document language automatically
- Route to Mistral OCR (primary) or Tesseract (fallback) based on config
- Return structured content ready for RAG indexing or translation

Data flow:
  file → detect_type() → [mistral_ocr | tesseract] → structured_content → layout_metadata
"""

from dataclasses import dataclass, field
from pathlib import Path

from app.core.config import settings


@dataclass
class ExtractedContent:
    document_id: str
    text: str
    language: str
    page_count: int
    layout_metadata: dict[str, object] = field(default_factory=dict)   # tables, columns, headers
    confidence: float = 0.0


class OCRService:
    """
    Abstracts over Mistral OCR (cloud) and Tesseract (local fallback).
    Mistral OCR is preferred for layout preservation; Tesseract for offline/GDPR-sensitive.
    """

    def __init__(self) -> None:
        # TODO: Sprint 2 — initialize Mistral client
        # TODO: Sprint 2 — verify Tesseract installation and language packs (deu, fra)
        pass

    async def extract(self, file_path: Path) -> ExtractedContent:
        """
        Extract text and layout metadata from a PDF or image.

        Args:
            file_path: Path to the uploaded document

        Returns:
            ExtractedContent with text, detected language, and layout metadata
        """
        provider = settings.OCR_PROVIDER
        if provider == "mistral":
            return await self._extract_mistral(file_path)
        return await self._extract_tesseract(file_path)

    async def _extract_mistral(self, file_path: Path) -> ExtractedContent:
        """Use Mistral OCR API for high-quality layout-aware extraction."""
        # TODO: Sprint 2 — call Mistral OCR API, parse structured response
        # Import the gateway router helper
        from app.integrations.cloudflare.gateway import get_gateway_url
        
        # Route Mistral OCR endpoint through the Cloudflare AI Gateway
        gateway_ocr_url = get_gateway_url(provider="mistral", model="v1/ocr")
        # Direct calls to "https://api.mistral.ai/v1/ocr" are forbidden.
        # Future implementation should post the document to `gateway_ocr_url`
        # with Authorization: Bearer {settings.MISTRAL_API_KEY}
        
        raise NotImplementedError(f"Sprint 2 — Mistral OCR extraction (routed via {gateway_ocr_url})")

    async def _extract_tesseract(self, file_path: Path) -> ExtractedContent:
        """Use local Tesseract as fallback for offline/GDPR-sensitive deployments."""
        # TODO: Sprint 2 — run pytesseract with deu/fra language packs
        raise NotImplementedError("Sprint 2 — Tesseract OCR extraction")

    async def detect_language(self, text_sample: str) -> str:
        """Detect the primary language of a text sample (returns ISO 639-1 code)."""
        # TODO: Sprint 2 — use langdetect or multilingual embedding model
        raise NotImplementedError("Sprint 2 — language detection")
