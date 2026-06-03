# See docs/adr/ADR-006 — do not re-introduce pymupdf or fitz imports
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

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from app.core.config import settings

if TYPE_CHECKING:
    from collections.abc import Generator

# pypdfium2 and Pillow are Sprint 2 dependencies not available in Pyodide.
# Import lazily so the worker boots cleanly; ImportError surfaces only when
# OCR is actually invoked (Sprint 2+).
try:
    import pypdfium2 as pdfium
    from PIL import Image
    from pypdfium2 import PdfiumError
    _OCR_DEPS_AVAILABLE = True
except ImportError:  # pragma: no cover
    pdfium = None  # type: ignore[no-redef]
    Image = None  # type: ignore[no-redef]
    PdfiumError = Exception  # type: ignore[no-redef]
    _OCR_DEPS_AVAILABLE = False

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_DEFAULT_RENDER_DPI = 300
"""DPI used when rasterizing PDF pages for OCR (1 PDF point = 1/72 inch)."""

_SUPPORTED_PDF_SUFFIXES: frozenset[str] = frozenset({".pdf"})


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class PDFExtractionError(Exception):
    """Base error for PDF extraction failures."""


class PDFFileNotFoundError(PDFExtractionError):
    """Raised when the PDF file does not exist at the given path."""


class PDFInvalidError(PDFExtractionError):
    """Raised when the file is not a valid PDF or is corrupted."""


class PDFEncryptedError(PDFExtractionError):
    """Raised when the PDF is password-protected and no password was provided."""


class PDFEmptyError(PDFExtractionError):
    """Raised when the PDF contains zero pages."""


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class ExtractedContent:
    document_id: str
    text: str
    language: str
    page_count: int
    layout_metadata: dict[str, object] = field(default_factory=dict)   # tables, columns, headers
    confidence: float = 0.0


# ---------------------------------------------------------------------------
# PDF helpers (pypdfium2, Apache-2.0/BSD-3 — ADR-006)
# ---------------------------------------------------------------------------


def _validate_pdf_path(file_path: Path) -> None:
    """Validate that file_path exists and has a .pdf extension.

    Raises:
        PDFFileNotFoundError: If the file does not exist.
        PDFInvalidError: If the file extension is not .pdf.
    """
    if not file_path.exists():
        raise PDFFileNotFoundError(f"PDF file not found: {file_path}")
    if file_path.suffix.lower() not in _SUPPORTED_PDF_SUFFIXES:
        raise PDFInvalidError(
            f"Expected a .pdf file, got '{file_path.suffix}': {file_path}"
        )


def _open_pdf(file_path: Path) -> pdfium.PdfDocument:
    """Open a PDF with comprehensive error handling.

    Raises:
        PDFFileNotFoundError: File does not exist.
        PDFInvalidError: File is not .pdf or is corrupted/malformed.
        PDFEncryptedError: File is password-protected.
    """
    _validate_pdf_path(file_path)
    try:
        return pdfium.PdfDocument(file_path)
    except PdfiumError as exc:
        msg = str(exc).lower()
        if "password" in msg or "encrypted" in msg:
            raise PDFEncryptedError(
                f"PDF is password-protected and cannot be opened without a password: {file_path}"
            ) from exc
        raise PDFInvalidError(
            f"Failed to open PDF (corrupted or malformed): {file_path} — {exc}"
        ) from exc
    except Exception as exc:
        raise PDFInvalidError(
            f"Unexpected error opening PDF: {file_path} — {exc}"
        ) from exc


def pdf_page_count(file_path: Path) -> int:
    """Return the number of pages in a PDF document.

    Raises:
        PDFFileNotFoundError: If the file does not exist.
        PDFInvalidError: If the file is not a valid PDF.
        PDFEncryptedError: If the file is password-protected.
        PDFEmptyError: If the PDF has zero pages.
    """
    pdf = _open_pdf(file_path)
    try:
        count = len(pdf)
        if count == 0:
            raise PDFEmptyError(f"PDF has zero pages: {file_path}")
        return count
    finally:
        pdf.close()


def pdf_extract_text(file_path: Path) -> str:
    """Extract text from all pages of a PDF, preserving reading order.

    Raises:
        PDFFileNotFoundError: If the file does not exist.
        PDFInvalidError: If the file is not a valid PDF.
        PDFEncryptedError: If the file is password-protected.
        PDFEmptyError: If the PDF has zero pages.
    """
    pdf = _open_pdf(file_path)
    try:
        page_count = len(pdf)
        if page_count == 0:
            raise PDFEmptyError(f"PDF has zero pages: {file_path}")

        pages_text: list[str] = []
        for i in range(page_count):
            page = pdf[i]
            textpage = page.get_textpage()
            pages_text.append(textpage.get_text_bounded())
            textpage.close()
            page.close()
        return "\n\n".join(pages_text)
    finally:
        pdf.close()


def pdf_render_pages(
    file_path: Path, *, dpi: int = _DEFAULT_RENDER_DPI
) -> Generator[Image.Image, None, None]:
    """Yield each page of a PDF as a PIL Image at the given DPI.

    Used to feed rasterized pages into Mistral OCR or Tesseract.

    Raises:
        PDFFileNotFoundError: If the file does not exist.
        PDFInvalidError: If the file is not a valid PDF.
        PDFEncryptedError: If the file is password-protected.
        PDFEmptyError: If the PDF has zero pages.
        ValueError: If dpi is not a positive integer.
    """
    if dpi <= 0:
        raise ValueError(f"dpi must be a positive integer, got {dpi}")

    scale = dpi / 72
    pdf = _open_pdf(file_path)
    try:
        page_count = len(pdf)
        if page_count == 0:
            raise PDFEmptyError(f"PDF has zero pages: {file_path}")

        for i in range(page_count):
            page = pdf[i]
            bitmap = page.render(scale=scale)
            # .to_pil() may share memory with the bitmap buffer (RGBA/RGBX/L);
            # .copy() ensures the image remains valid after page/bitmap are closed.
            pil_image = bitmap.to_pil().copy()
            page.close()
            yield pil_image
    finally:
        pdf.close()


def pdf_metadata(file_path: Path) -> dict[str, str]:
    """Return standard PDF metadata (Title, Author, etc.).

    Raises:
        PDFFileNotFoundError: If the file does not exist.
        PDFInvalidError: If the file is not a valid PDF.
        PDFEncryptedError: If the file is password-protected.
    """
    pdf = _open_pdf(file_path)
    try:
        result: dict[str, str] = pdf.get_metadata_dict(skip_empty=True)
        return result
    finally:
        pdf.close()


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------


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
