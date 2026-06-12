"""
Glossary Extraction Service

Wraps the BAML-generated ExtractGlossaryTerms function with validation,
error handling, and integration with the Domain Glossary (ADR-005).

This is a PROMPT → TYPED-OUTPUT generation call — BAML's sweet spot.
Do NOT extend this service to cover OCR, translation, or retrieval calls.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from app.integrations.baml_setup import configure as _configure_baml

if TYPE_CHECKING:
    from baml_client.sync_client import BamlSyncClient
    from baml_client.types import GlossaryTerm

    from typing import cast as _cast

logger = logging.getLogger(__name__)

# Lazy import to ensure baml_setup.configure() runs first
_b: BamlSyncClient | None = None


def _get_baml_client() -> BamlSyncClient:
    """Lazy-load the BAML sync client after env vars are configured.

    Thread-safe: uses module-level sentinel with check-then-import pattern.
    In Pyodide (Cloudflare Workers Python), there is no true threading,
    so a simple check-then-set pattern is sufficient.
    """
    global _b
    if _b is None:
        _configure_baml()
        from baml_client.sync_client import b as _baml_client

        _b = _baml_client
    return _b


def extract_terms(text: str, source_lang: str) -> list[GlossaryTerm]:
    """Extract domain-specific legal terminology from a document text chunk.

    Args:
        text: Raw document text (unstructured, any length).
        source_lang: Source language ISO code (en, de, or fr).

    Returns:
        List of GlossaryTerm objects with canonical EN/DE/FR terms + definitions.
        Empty list if no legal terminology found.

    Raises:
        ValueError: If source_lang is not one of en/de/fr.
        RuntimeError: If BAML LLM call fails (network, auth, or parse error).
    """
    # Guard against None inputs
    if text is None:
        text = ""
    if source_lang is None:
        raise ValueError("source_lang must not be None")

    source_lang = source_lang.lower().strip()
    if source_lang not in ("en", "de", "fr"):
        raise ValueError(f"Unsupported language '{source_lang}' — must be en, de, or fr")

    # Truncate to reasonable chunk size for glossary extraction
    # (LLM context windows vary; 8000 chars is safe for most models)
    truncated = text[:8000] if len(text) > 8000 else text

    if not truncated.strip():
        return []

    try:
        b = _get_baml_client()
        terms = b.ExtractGlossaryTerms(truncated, source_lang)
        logger.info(
            "Extracted %d glossary terms from %d-char text (%s)",
            len(terms),
            len(truncated),
            source_lang,
        )
        return list(terms) if terms else []
    except Exception as exc:
        logger.error("Glossary extraction failed: %s", exc)
        raise RuntimeError(f"Glossary extraction failed: {exc}") from exc
