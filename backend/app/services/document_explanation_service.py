"""Grounded explanation of PDF requirements and related EU-law context.

Phase 5 consumes normalized Azure structure but remains independent from the
provider orchestration layer. Requirement extraction is deterministic. Legal
retrieval uses only document type, geography, and field labels; it never sends
field values or the full document as the Hindsight search query. Generated
narrative is allowed only when at least one verified official EU source exists.
"""

from __future__ import annotations

import logging
import re
import unicodedata
from collections.abc import Awaitable, Callable
from typing import Any, Literal

from app.integrations.azure_document_intelligence import AzureDocumentAnalysis
from app.integrations.llm.answer_generation import generate_answer
from app.models.document_explanation import (
    DocumentExplanation,
    DocumentRequirement,
    EULawCitation,
)
from app.services.classification_service import DocumentClassification
from app.services.rag_service import (
    HindsightRAGService,
    build_rag_prompt,
    trusted_eu_source_url,
)

logger = logging.getLogger(__name__)


def _coerce_page_number(value: object) -> int:
    """Return a safe page number from untrusted extracted-page metadata."""
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return 0
    return 0


def analysis_from_extracted_pages(
    pages: list[dict[str, object]],
) -> AzureDocumentAnalysis:
    """Build the explanation input from already-extracted, ephemeral pages."""
    paragraphs = [
        {
            "content": str(page.get("text", "")),
            "boundingRegions": [{"pageNumber": _coerce_page_number(page.get("page", 0))}],
        }
        for page in pages
        if str(page.get("text", "")).strip()
    ]
    return AzureDocumentAnalysis(
        model_id="extracted-text",
        api_version="local",
        content="\n\n".join(str(paragraph["content"]) for paragraph in paragraphs),
        pages=[{"pageNumber": _coerce_page_number(page.get("page", 0))} for page in pages],
        paragraphs=paragraphs,
    )


_MAX_REQUIREMENTS = 20
_MAX_REQUIREMENT_CHARS = 240
_MAX_QUERY_CHARS = 600
_MAX_QUERY_TERM_CHARS = 80
_MAX_DOCUMENT_EVIDENCE_CHARS = 6000
_MAX_LEGAL_EXCERPT_CHARS = 1200
_SUPPORTED_LANGUAGES = {"en", "de", "fr"}
_INSTRUCTION_PATTERN = re.compile(
    r"\b(?:must|required|provide|submit|attach|complete|bring|"
    r"muss|müssen|erforderlich|einreichen|vorlegen|beifügen|ausfüllen|"
    r"devez|doit|doivent|requis|fournir|soumettre|joindre|remplir)\b",
    flags=re.IGNORECASE,
)
_LEGAL_QUERY_PREFIX = {
    "en": "EU law requirements rights obligations official source",
    "de": "EU-Recht Anforderungen Rechte Pflichten amtliche Quelle",
    "fr": "droit de l'Union européenne exigences droits obligations source officielle",
}
_SOURCE_REFERENCE_PATTERN = re.compile(r"\[SOURCE\s+(\d+)\]", flags=re.IGNORECASE)


def _bounded_text(value: object, limit: int) -> str:
    if not isinstance(value, str):
        return ""
    normalized = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value)).strip()
    return normalized[:limit]


def _page_number(node: object) -> int | None:
    if not isinstance(node, dict):
        return None
    regions = node.get("boundingRegions")
    if not isinstance(regions, list):
        return None
    for region in regions:
        if not isinstance(region, dict):
            continue
        page = region.get("pageNumber")
        if isinstance(page, int) and page > 0:
            return page
    return None


def _key_content(pair: object) -> tuple[str, int | None]:
    if not isinstance(pair, dict):
        return "", None
    key = pair.get("key")
    if not isinstance(key, dict):
        return "", None
    return _bounded_text(key.get("content"), _MAX_REQUIREMENT_CHARS), _page_number(key)


def extract_document_requirements(
    analysis: AzureDocumentAnalysis,
) -> list[DocumentRequirement]:
    """Extract field labels and explicit obligation sentences, never values."""
    requirements: list[DocumentRequirement] = []
    seen: set[str] = set()

    def append(
        text: str,
        kind: Literal["field", "instruction"],
        page_number: int | None,
    ) -> None:
        normalized = text.casefold()
        if not text or normalized in seen or len(requirements) >= _MAX_REQUIREMENTS:
            return
        seen.add(normalized)
        requirements.append(
            DocumentRequirement(
                text=text,
                kind=kind,
                page_number=page_number,
            )
        )

    for pair in analysis.key_value_pairs:
        text, page_number = _key_content(pair)
        append(text, "field", page_number)

    for paragraph in analysis.paragraphs:
        if len(requirements) >= _MAX_REQUIREMENTS:
            break
        text = _bounded_text(paragraph.get("content"), _MAX_REQUIREMENT_CHARS)
        if text and _INSTRUCTION_PATTERN.search(text):
            append(text, "instruction", _page_number(paragraph))

    return requirements


def _query_term(value: object) -> str:
    text = _bounded_text(value, _MAX_QUERY_TERM_CHARS).replace("_", " ")
    # Query terms are metadata/labels only. Remove prompt delimiters and control
    # punctuation while preserving Unicode letters, digits, spaces, and hyphens.
    text = re.sub(r"[^\w\s-]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def build_legal_retrieval_query(
    analysis: AzureDocumentAnalysis,
    classification: DocumentClassification,
    language: str,
) -> str:
    """Build a bounded retrieval query without document prose or field values."""
    resolved_language = language if language in _SUPPORTED_LANGUAGES else "en"
    terms: list[str] = [_LEGAL_QUERY_PREFIX[resolved_language]]

    document_type = _query_term(classification.document_type)
    if document_type and document_type != "unknown":
        terms.append(document_type)

    for geography in classification.geographic_relevance[:5]:
        term = _query_term(geography)
        if term:
            terms.append(term)

    for pair in analysis.key_value_pairs[:12]:
        key, _ = _key_content(pair)
        term = _query_term(key)
        if term:
            terms.append(term)

    deduplicated = list(dict.fromkeys(term.casefold() for term in terms))
    return " ".join(deduplicated)[:_MAX_QUERY_CHARS].strip()


def _official_citations(
    results: list[dict[str, Any]],
    language: str,
) -> tuple[list[EULawCitation], list[dict[str, Any]]]:
    citations: list[EULawCitation] = []
    prompt_chunks: list[dict[str, Any]] = []
    seen_urls: set[str] = set()

    for result in results:
        url = trusted_eu_source_url(result.get("source_url"))
        excerpt = _bounded_text(result.get("text"), _MAX_LEGAL_EXCERPT_CHARS)
        if not url or not excerpt or url in seen_urls:
            continue
        seen_urls.add(url)
        title = _bounded_text(
            result.get("source_title") or result.get("document_id") or "Official EU source",
            200,
        )
        source_number = len(citations) + 1
        citations.append(
            EULawCitation(
                source_number=source_number,
                title=title,
                url=url,
                excerpt=excerpt,
                language=_bounded_text(result.get("source_language"), 8) or language,
                document_id=_bounded_text(result.get("document_id"), 100) or None,
            )
        )
        prompt_chunks.append(
            {
                "text": excerpt,
                "source_title": title,
                "document_id": result.get("document_id"),
            }
        )

    return citations, prompt_chunks


def _document_evidence(
    analysis: AzureDocumentAnalysis,
    requirements: list[DocumentRequirement],
) -> str:
    requirement_lines = [f"- {requirement.text}" for requirement in requirements]
    content = analysis.content.strip()[:_MAX_DOCUMENT_EVIDENCE_CHARS]
    parts = []
    if requirement_lines:
        parts.append("Extracted stated requirements:\n" + "\n".join(requirement_lines))
    if content:
        parts.append("Uploaded document text:\n" + content)
    return "\n\n".join(parts)[:_MAX_DOCUMENT_EVIDENCE_CHARS]


def _explanation_question(language: str, document_source_number: int) -> str:
    return (
        "Explain this uploaded document in plain language. First state what the document asks "
        f"the user to provide or do, using only Source {document_source_number}, which is the "
        "user's uploaded document and is not legal authority. Then explain only the EU-level law "
        "context supported by the preceding official sources and cite them as [SOURCE N]. "
        "Distinguish EU rules from national procedures. Do not infer a law from the document type, "
        "do not provide legal advice, and state when the evidence is insufficient. "
        f"Respond in {language}."
    )


async def explain_document(
    analysis: AzureDocumentAnalysis,
    classification: DocumentClassification,
    *,
    language: str | None = None,
    rag_service: HindsightRAGService | None = None,
    answer_generator: Callable[[str], Awaitable[Any]] | None = None,
    top_k: int = 5,
) -> DocumentExplanation:
    """Return stated requirements plus citation-grounded EU-law context."""
    resolved_language = language or classification.language_code
    if resolved_language not in _SUPPORTED_LANGUAGES:
        resolved_language = "en"
    requirements = extract_document_requirements(analysis)
    query = build_legal_retrieval_query(analysis, classification, resolved_language)
    rag = rag_service or HindsightRAGService()

    try:
        results = await rag.query(q=query, top_k=top_k, lang=resolved_language)
    except Exception:
        logger.warning("Document legal-context retrieval failed", exc_info=False)
        return DocumentExplanation(
            document_type=classification.document_type,
            language=resolved_language,
            requirements=requirements,
            legal_context_status="unavailable",
            citations=[],
            warnings=["LEGAL_RETRIEVAL_UNAVAILABLE"],
        )

    if not isinstance(results, list):
        results = []

    citations, prompt_chunks = _official_citations(results, resolved_language)
    if not citations:
        return DocumentExplanation(
            document_type=classification.document_type,
            language=resolved_language,
            requirements=requirements,
            legal_context_status="not_found",
            citations=[],
            warnings=["NO_VERIFIED_EU_LAW_SOURCE"],
        )

    document_evidence = _document_evidence(analysis, requirements)
    document_source_number = len(prompt_chunks) + 1
    prompt_chunks.append(
        {
            "text": document_evidence or "No readable document evidence was extracted.",
            "source_title": "Uploaded document (user-provided; not legal authority)",
            "document_id": "uploaded-document",
        }
    )
    prompt = build_rag_prompt(
        _explanation_question(resolved_language, document_source_number),
        prompt_chunks,
        guidance=True,
    )
    generator = answer_generator or generate_answer

    try:
        generated = await generator(prompt)
    except Exception:
        logger.warning("Grounded document explanation generation failed", exc_info=False)
        generated = None

    explanation = getattr(generated, "answer", None) if generated is not None else None
    if not isinstance(explanation, str) or not explanation.strip():
        return DocumentExplanation(
            document_type=classification.document_type,
            language=resolved_language,
            requirements=requirements,
            legal_context_status="sources_only",
            citations=citations,
            warnings=["EXPLANATION_GENERATION_UNAVAILABLE"],
        )

    cited_numbers = {int(match) for match in _SOURCE_REFERENCE_PATTERN.findall(explanation)}
    official_source_numbers = set(range(1, len(citations) + 1))
    if not cited_numbers.intersection(official_source_numbers) or any(
        source_number < 1 or source_number > document_source_number
        for source_number in cited_numbers
    ):
        return DocumentExplanation(
            document_type=classification.document_type,
            language=resolved_language,
            requirements=requirements,
            legal_context_status="sources_only",
            citations=citations,
            warnings=["GENERATED_CITATIONS_UNVERIFIED"],
        )

    return DocumentExplanation(
        document_type=classification.document_type,
        language=resolved_language,
        requirements=requirements,
        explanation=explanation.strip(),
        legal_context_status="grounded",
        citations=citations,
    )
