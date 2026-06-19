"""
Document Classification Service — propella-1-0.6B sidecar integration.

Pipeline position: Upload → OCR → classification → metadata enrichment → RAG.
All processing is in-memory and optional; failures degrade to a deterministic
fallback so document upload never blocks on the classifier.
"""

from __future__ import annotations

import logging
import re
from typing import Any

import httpx
from pydantic import BaseModel, Field

from app.core.config import settings
from app.integrations.cloudflare.gateway import get_gateway_auth_headers, get_gateway_url

logger = logging.getLogger(__name__)

_PROPELLA_TIMEOUT_SECONDS = 5.0
_PROPELLA_MODEL = "ellamind/propella-1-0.6b"

_SYSTEM_PROMPT = """Annotate the document. Any language; assess quality within its linguistic norms. Respond with a JSON object containing propella-1 document annotations. Include content_type, content_quality, content_integrity, regional_relevance, country_relevance, content_safety, pii_presence, and confidence if available."""


class DocumentClassification(BaseModel):
    """EvidenceEU subset of propella-1 annotations used by upload/RAG metadata."""

    document_type: str = "unknown"
    language_code: str = "und"
    quality_score: float = Field(default=0.5, ge=0.0, le=1.0)
    geographic_relevance: list[str] = Field(default_factory=list)
    safety_flags: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


def _settings_bool(name: str, default: bool) -> bool:
    return bool(getattr(settings, name, default))


def _settings_str(name: str, default: str = "") -> str:
    return str(getattr(settings, name, default) or "").strip()


def _detect_language_fallback(text: str) -> str:
    """Tiny dependency-free EN/DE/FR fallback for disabled/unavailable propella."""
    sample = f" {text[:4000].lower()} "
    if re.search(r"\b(der|die|das|und|nicht|eine|einen|aufenthalt|bescheinigung)\b", sample):
        return "de"
    if re.search(r"\b(le|la|les|des|une|pour|avec|séjour|attestation)\b", sample):
        return "fr"
    if re.search(r"\b(the|and|of|to|certificate|permit|application)\b", sample):
        return "en"
    return "und"


def default_classification(text: str = "") -> DocumentClassification:
    """Return a sensible non-null default used for graceful degradation."""
    words = len(re.findall(r"\w+", text, flags=re.UNICODE))
    quality = 0.2 if words < 20 else 0.5
    return DocumentClassification(
        document_type="unknown",
        language_code=_detect_language_fallback(text),
        quality_score=quality,
        geographic_relevance=[],
        safety_flags=[],
        confidence=0.0,
    )


def _quality_to_score(data: dict[str, Any]) -> float:
    quality = str(data.get("content_quality", "")).lower()
    integrity = str(data.get("content_integrity", "")).lower()
    mapping = {"excellent": 1.0, "good": 0.85, "adequate": 0.65, "poor": 0.35, "unacceptable": 0.1}
    score = mapping.get(quality, 0.5)
    if integrity in {"fragment", "severely_degraded"}:
        score = min(score, 0.35 if integrity == "fragment" else 0.15)
    return max(0.0, min(1.0, float(score)))


def _language_from_response(data: dict[str, Any], text: str) -> str:
    for key in ("language_code", "language", "detected_language"):
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip().lower()[:2]
    return _detect_language_fallback(text)


def _map_response(data: dict[str, Any], text: str) -> DocumentClassification:
    content_type = data.get("content_type") or data.get("document_type") or []
    if isinstance(content_type, str):
        document_type = content_type
    elif isinstance(content_type, list) and content_type:
        document_type = str(content_type[0])
    else:
        document_type = "unknown"

    geography: list[str] = []
    for key in ("regional_relevance", "country_relevance", "geographic_relevance"):
        value = data.get(key, [])
        if isinstance(value, str):
            geography.append(value)
        elif isinstance(value, list):
            geography.extend(str(item) for item in value if item)

    safety_flags: list[str] = []
    content_safety = str(data.get("content_safety", "safe"))
    pii_presence = str(data.get("pii_presence", "no_pii"))
    if content_safety and content_safety != "safe":
        safety_flags.append(content_safety)
    if pii_presence == "contains_pii":
        safety_flags.append("contains_pii")

    confidence = data.get("confidence", data.get("annotation_confidence", 0.8))
    return DocumentClassification(
        document_type=document_type,
        language_code=_language_from_response(data, text),
        quality_score=_quality_to_score(data),
        geographic_relevance=sorted(set(geography)),
        safety_flags=sorted(set(safety_flags)),
        confidence=max(0.0, min(1.0, float(confidence or 0.0))),
    )


async def classify_document(text: str, mime_type: str) -> DocumentClassification:
    """Classify OCR text with propella-1, falling back safely on disable/failure."""
    if not _settings_bool("PROPELLA_ENABLED", True):
        return default_classification(text)

    if not text.strip():
        return default_classification(text)

    payload = {
        "model": _PROPELLA_MODEL,
        "messages": [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": f"<start_of_document>\n{text[:12000]}\n<end_of_document>"},
        ],
        "mime_type": mime_type,
        "response_format": {"type": "json_object"},
        "temperature": 0,
    }

    base_url = _settings_str("PROPELLA_BASE_URL")
    if base_url:
        url = f"{base_url.rstrip('/')}/v1/chat/completions"
        headers: dict[str, str] = {}
    else:
        url = get_gateway_url("workers-ai", _PROPELLA_MODEL)
        headers = get_gateway_auth_headers()

    try:
        async with httpx.AsyncClient(timeout=_PROPELLA_TIMEOUT_SECONDS) as client:
            response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        raw = response.json()
        if "choices" in raw:
            content = raw["choices"][0]["message"]["content"]
            data = __import__("json").loads(content) if isinstance(content, str) else content
        else:
            data = raw
        if not isinstance(data, dict):
            raise ValueError("propella response was not a JSON object")
        return _map_response(data, text)
    except Exception as exc:
        logger.warning(
            "propella classification failed; using fallback (%s: %s)", type(exc).__name__, exc
        )
        return default_classification(text)
