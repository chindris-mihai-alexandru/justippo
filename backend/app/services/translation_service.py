"""
Translation Service — Layout-Preserving Document Translation (Sprint 2)

Responsibilities:
- Accept OCR-extracted text blocks and a target language
- Route to Cloudflare Workers AI m2m100-1.2b (Sprint 2, Pyodide-safe)
- Return per-page translated text with job tracking
- Preserve an in-memory job store (ephemeral; Sprint 3 wires to D1)

Data flow:
  document_id → OCRService.process() → [OCRPage, ...]
    → TranslationService.translate()
    → [CF Workers AI m2m100-1.2b per block]
    → TranslationJob(status="done", pages=[...])

Engine roadmap (see ADR-008 Addendum 2026-06-04):
  Sprint 2 demo  : CF Workers AI @cf/meta/m2m100-1.2b  (free, HTTP, Pyodide-safe)
  Community tier : BabelDOC sidecar (AGPL, layout-preserving, Docker)
  Commercial tier: Doclingo API or Argos Translate (MIT, no ToS restriction)
  EXCLUDED       : DeepL API — ToS §8.1.1(f) prohibits use in translation products
"""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field

import httpx

from app.core.config import settings
from app.integrations.cloudflare.gateway import get_gateway_url

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Supported language pairs for m2m100-1.2b (MVP scope: EN / DE / FR)
# ---------------------------------------------------------------------------
# CF Workers AI m2m100-1.2b API requires full language names in requests
# (e.g. "english", not "en") — per working code examples in the official docs:
# https://developers.cloudflare.com/workers-ai/models/m2m100-1.2b/
# The parameter description says "language code" but all examples use full names.
# We accept ISO 639-1 codes externally and map internally.

_SUPPORTED_LANGUAGES: frozenset[str] = frozenset({"en", "de", "fr"})

_ISO_TO_M2M100_LANG: dict[str, str] = {
    "en": "english",
    "de": "german",
    "fr": "french",
}

_SUPPORTED_PAIRS: list[dict[str, str]] = [
    {"source": src, "target": tgt}
    for src in _SUPPORTED_LANGUAGES
    for tgt in _SUPPORTED_LANGUAGES
    if src != tgt
]

# ---------------------------------------------------------------------------
# In-memory job store (Sprint 2 — replaced by D1 in Sprint 3)
# ---------------------------------------------------------------------------

_jobs: dict[str, TranslationJob] = {}


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class TranslationJob:
    job_id: str
    document_id: str
    source_language: str
    target_language: str
    status: str  # queued | processing | done | failed
    translated_pages: list[dict[str, object]] = field(default_factory=list)
    error: str | None = None
    output_path: str | None = None  # Sprint 3: D1 / R2 object key


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class TranslationError(Exception):
    """Raised when the translation backend returns an unrecoverable error."""


class UnsupportedLanguagePairError(TranslationError):
    """Raised when source→target language pair is not supported."""


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------


class TranslationService:
    """
    Translates OCR-extracted text using Cloudflare Workers AI m2m100-1.2b.

    All calls go through the Cloudflare AI Gateway (logging + caching).
    No text is written to disk; the translated pages live in the TranslationJob.

    Sprint 2 limitations:
    - Plain text translation only (no layout reconstruction — BabelDOC sidecar in Sprint 3)
    - In-memory job store (no persistence across Worker restarts)
    - m2m100-1.2b quality is lower than BabelDOC for complex layouts
    """

    def __init__(self) -> None:
        pass

    async def translate(
        self,
        document_id: str,
        source_language: str,
        target_language: str,
        pages: list[dict[str, object]] | None = None,
        preserve_layout: bool = True,  # reserved for Sprint 3 BabelDOC sidecar
    ) -> TranslationJob:
        """
        Translate extracted OCR pages to the target language.

        Args:
            document_id:     Caller-supplied document identifier.
            source_language: ISO 639-1 source language code, or "auto" for detection.
            target_language: ISO 639-1 target language code (en | de | fr).
            pages:           List of OCRPage-like dicts with at least {"page": int, "text": str}.
                             If None, returns a job with status="done" and no pages (stub mode).
            preserve_layout: Reserved for Sprint 3 BabelDOC sidecar; currently ignored.

        Returns:
            TranslationJob with status="done" and translated_pages populated.
        """
        job_id = str(uuid.uuid4())
        job = TranslationJob(
            job_id=job_id,
            document_id=document_id,
            source_language=source_language,
            target_language=target_language,
            status="queued",
        )
        _jobs[job_id] = job

        # Validate language pair
        effective_source = source_language if source_language != "auto" else None
        if effective_source and effective_source not in _SUPPORTED_LANGUAGES:
            job.status = "failed"
            job.error = (
                f"Unsupported source language '{source_language}'. "
                f"Supported: {sorted(_SUPPORTED_LANGUAGES)}"
            )
            return job
        if target_language not in _SUPPORTED_LANGUAGES:
            job.status = "failed"
            job.error = (
                f"Unsupported target language '{target_language}'. "
                f"Supported: {sorted(_SUPPORTED_LANGUAGES)}"
            )
            return job

        if not pages:
            # No content to translate — return done with empty pages
            job.status = "done"
            return job

        job.status = "processing"
        translated: list[dict[str, object]] = []

        try:
            for page in pages:
                page_num = page.get("page", 0)
                text = str(page.get("text", "")).strip()
                if not text:
                    translated.append({"page": page_num, "text": ""})
                    continue

                translated_text = await self._call_m2m100(
                    text=text,
                    source_lang=source_language,
                    target_lang=target_language,
                )
                translated.append({"page": page_num, "text": translated_text})
                logger.info(
                    "Translated page %s of document %s (%s→%s)",
                    page_num,
                    document_id,
                    source_language,
                    target_language,
                )
        except TranslationError as exc:
            job.status = "failed"
            job.error = str(exc)
            return job

        job.translated_pages = translated
        job.status = "done"
        return job

    async def get_job(self, job_id: str) -> TranslationJob | None:
        """Retrieve a translation job by ID from the in-memory store."""
        return _jobs.get(job_id)

    async def get_supported_language_pairs(self) -> list[dict[str, str]]:
        """Return all supported source→target language pairs for the current engine."""
        return _SUPPORTED_PAIRS

    async def translate_text(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
    ) -> str:
        """Thin testable wrapper around the m2m100 backend.

        Translates a single text block without job bookkeeping. This is the
        entry point used by integration tests so they exercise the same HTTP
        path as production while keeping the test surface small.
        """
        return await self._call_m2m100(
            text=text,
            source_lang=source_lang,
            target_lang=target_lang,
        )

    # ------------------------------------------------------------------
    # CF Workers AI m2m100-1.2b call
    # ------------------------------------------------------------------

    async def _call_m2m100(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
        *,
        timeout: int = 30,
    ) -> str:
        """
        Translate a text block via Cloudflare Workers AI m2m100-1.2b.

        Routed through the Cloudflare AI Gateway for logging and caching.
        The model endpoint path is:
          /workers-ai/@cf/meta/m2m100-1.2b

        Request schema (CF Workers AI REST API):
          {"text": str, "source_lang": str, "target_lang": str}

        Response schema:
          {"result": {"translated_text": str}, "success": bool, "errors": [...]}

        Raises:
            TranslationError: on non-2xx response or API-level error.
        """
        # m2m100 requires full language names ("english", not "en").
        # "auto" defaults to English (most common source in EU doc use case).
        iso_source = source_lang if source_lang != "auto" else "en"
        full_source = _ISO_TO_M2M100_LANG.get(iso_source, iso_source)
        full_target = _ISO_TO_M2M100_LANG.get(target_lang, target_lang)

        url = get_gateway_url("workers-ai", "@cf/meta/m2m100-1.2b")
        headers = {
            "Authorization": f"Bearer {settings.CF_WORKERS_AI_API_TOKEN}",
            "Content-Type": "application/json",
        }
        payload = {
            "text": text,
            "source_lang": full_source,
            "target_lang": full_target,
        }

        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(url, json=payload, headers=headers)

        if response.status_code >= 400:
            raise TranslationError(
                f"CF Workers AI m2m100 returned HTTP {response.status_code}: {response.text[:200]}"
            )

        data: dict[str, object] = response.json()
        if not data.get("success", True):
            errors = data.get("errors", [])
            raise TranslationError(f"CF Workers AI m2m100 error: {errors}")

        result = data.get("result", {})
        if not isinstance(result, dict):
            raise TranslationError(f"Unexpected CF Workers AI response shape: {str(data)[:200]}")

        translated = result.get("translated_text", "")
        return str(translated)
