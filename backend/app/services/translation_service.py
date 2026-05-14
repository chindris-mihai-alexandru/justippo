"""
Translation Service — Layout-Preserving Document Translation (Sprint 2)

Responsibilities:
- Accept a document (PDF or extracted content) and target language
- Route to BabelDOC (primary) or DeepL (fallback) based on config
- Preserve document layout: tables, columns, headers, signatures
- Return a translated PDF with original formatting intact

Data flow:
  document → ocr_service.extract() → babeldoc.translate() → layout_reconstruct() → translated_pdf
"""

from dataclasses import dataclass
from app.core.config import settings


@dataclass
class TranslationJob:
    job_id: str
    document_id: str
    source_language: str
    target_language: str
    status: str                 # queued | processing | done | failed
    output_path: str | None = None


class TranslationService:
    """
    Wraps BabelDOC (DocLayout-YOLO-based) for layout-preserving translation.
    Falls back to LLM-based translation if BabelDOC unavailable.
    """

    def __init__(self) -> None:
        # TODO: Sprint 2 — initialize BabelDOC pipeline
        # TODO: Sprint 2 — initialize DeepL client as fallback
        pass

    async def translate(
        self,
        document_id: str,
        source_language: str,
        target_language: str,
        preserve_layout: bool = True,
    ) -> TranslationJob:
        """
        Translate a document while preserving its visual layout.

        Args:
            document_id: ID of the document already processed by OCRService
            source_language: ISO 639-1 source language (or "auto")
            target_language: ISO 639-1 target language
            preserve_layout: If True, use BabelDOC; if False, plain text translation

        Returns:
            TranslationJob with status and output path when complete
        """
        # TODO: Sprint 2 — load document from storage
        # TODO: Sprint 2 — run BabelDOC translation pipeline
        # TODO: Sprint 2 — reconstruct PDF with translated content
        # TODO: Sprint 2 — store output and return download URL
        raise NotImplementedError("Sprint 2 — BabelDOC translation pipeline")

    async def get_supported_language_pairs(self) -> list[dict[str, str]]:
        """Return all supported source→target language pairs."""
        # TODO: Sprint 2 — query BabelDOC for supported language pairs
        raise NotImplementedError("Sprint 2 — supported language pairs")
