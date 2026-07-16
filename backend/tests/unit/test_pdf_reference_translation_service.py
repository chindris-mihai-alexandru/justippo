"""Tests for the composed reference-only PDF translation workflow."""

from __future__ import annotations

import base64
from unittest.mock import AsyncMock

import pytest

from app.integrations.azure_document_intelligence import (
    AzureDocumentAnalysis,
    AzureDocumentIntelligenceError,
    AzureDocumentIntelligenceErrorDetail,
)
from app.integrations.babeldoc_adapter import (
    BabelDocError,
    BabelDocResponse,
    BabelDocSidecarError,
)
from app.models.document_explanation import DocumentExplanation, DocumentRequirement
from app.services.classification_service import DocumentClassification
from app.services.pdf_reference_translation_service import (
    PDFReferenceTranslationError,
    translate_pdf_reference,
)


def _pdf() -> bytes:
    return b"%PDF-1.7\nsynthetic fixture\n%%EOF"


def _analysis(page_count: int = 2) -> AzureDocumentAnalysis:
    return AzureDocumentAnalysis(
        model_id="prebuilt-layout",
        api_version="2024-11-30",
        content="You must provide proof of residence.",
        pages=[{"pageNumber": page} for page in range(1, page_count + 1)],
        paragraphs=[{"content": "You must provide proof of residence."}],
        key_value_pairs=[{"key": {"content": "Proof of residence"}}],
    )


def _classification() -> DocumentClassification:
    return DocumentClassification(
        document_type="residence_application",
        language_code="en",
        geographic_relevance=["Germany"],
        confidence=0.9,
    )


def _rendered() -> BabelDocResponse:
    return BabelDocResponse(
        translated_b64=base64.b64encode(b"%PDF-1.7\ntranslated\n%%EOF").decode("ascii"),
        detected_lang="en",
        processing_time_ms=1250,
        layout_preserved=True,
        pages_processed=2,
        warnings=["REFERENCE_COPY_ONLY"],
    )


def _explanation() -> DocumentExplanation:
    return DocumentExplanation(
        document_type="residence_application",
        language="de",
        requirements=[DocumentRequirement(text="Proof of residence", kind="field")],
        legal_context_status="not_found",
        citations=[],
        warnings=["NO_VERIFIED_EU_LAW_SOURCE"],
    )


@pytest.mark.asyncio
async def test_composes_required_providers_and_grounded_explanation() -> None:
    analyze = AsyncMock(return_value=_analysis())
    render = AsyncMock(return_value=_rendered())
    classify = AsyncMock(return_value=_classification())
    explain = AsyncMock(return_value=_explanation())

    result = await translate_pdf_reference(
        _pdf(),
        "en",
        "de",
        2,
        request_id="request-123",
        analyze=analyze,
        render=render,
        classify=classify,
        explain=explain,
    )

    assert result.status == "done"
    assert result.ephemeral is True
    assert result.output_mode == "reference"
    assert result.original_unchanged is True
    assert result.form_filling_supported is False
    assert result.translated_pdf_b64 == _rendered().translated_b64
    assert result.pages_processed == 2
    assert result.warnings == ["REFERENCE_COPY_ONLY", "NO_VERIFIED_EU_LAW_SOURCE"]

    analyze.assert_awaited_once_with(_pdf(), request_id="request-123")
    classify.assert_awaited_once_with(_analysis().content, "application/pdf")
    babel_request = render.await_args.args[0]
    assert base64.b64decode(babel_request.document_b64) == _pdf()
    assert babel_request.source_lang == "en"
    assert babel_request.target_lang == "de"
    assert babel_request.timeout_seconds == 300
    assert explain.await_args.kwargs["language"] == "de"


@pytest.mark.asyncio
async def test_page_limit_stops_before_rendering_or_explanation() -> None:
    render = AsyncMock()
    explain = AsyncMock()

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(
            _pdf(),
            "en",
            "fr",
            2,
            analyze=AsyncMock(return_value=_analysis(page_count=21)),
            render=render,
            classify=AsyncMock(return_value=_classification()),
            explain=explain,
        )

    assert exc_info.value.detail.code == "PAGE_LIMIT_EXCEEDED"
    assert exc_info.value.status_code == 422
    render.assert_not_awaited()
    explain.assert_not_awaited()


@pytest.mark.asyncio
async def test_azure_unavailable_is_content_safe_503() -> None:
    analyze = AsyncMock(
        side_effect=AzureDocumentIntelligenceError(
            AzureDocumentIntelligenceErrorDetail(
                code="SERVICE_UNAVAILABLE",
                message="private endpoint and secret",
                retryable=False,
            )
        )
    )

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(_pdf(), "en", "de", 2, analyze=analyze)

    assert exc_info.value.status_code == 503
    assert exc_info.value.detail.code == "SERVICE_UNAVAILABLE"
    assert "private" not in str(exc_info.value)


@pytest.mark.asyncio
async def test_babeldoc_timeout_maps_to_retryable_processing_timeout() -> None:
    render = AsyncMock(
        side_effect=BabelDocSidecarError(
            BabelDocError(
                error_code="TIMEOUT",
                message="private sidecar output",
                retryable=True,
            )
        )
    )

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(
            _pdf(),
            "en",
            "de",
            2,
            analyze=AsyncMock(return_value=_analysis()),
            render=render,
            classify=AsyncMock(return_value=_classification()),
            explain=AsyncMock(return_value=_explanation()),
        )

    assert exc_info.value.status_code == 504
    assert exc_info.value.detail.code == "PROCESSING_TIMEOUT"
    assert exc_info.value.detail.retryable is True
    assert "private" not in str(exc_info.value)


@pytest.mark.asyncio
async def test_explanation_failure_preserves_reference_and_requirements() -> None:
    result = await translate_pdf_reference(
        _pdf(),
        "en",
        "fr",
        2,
        analyze=AsyncMock(return_value=_analysis()),
        render=AsyncMock(return_value=_rendered()),
        classify=AsyncMock(return_value=_classification()),
        explain=AsyncMock(side_effect=RuntimeError("private document content")),
    )

    assert result.status == "done"
    assert result.document_explanation.legal_context_status == "unavailable"
    assert result.document_explanation.requirements[0].text == "Proof of residence"
    assert result.document_explanation.warnings == ["DOCUMENT_EXPLANATION_UNAVAILABLE"]


@pytest.mark.asyncio
async def test_invalid_translated_artifact_is_rejected() -> None:
    invalid = _rendered()
    invalid.translated_b64 = base64.b64encode(b"not a PDF").decode("ascii")

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(
            _pdf(),
            "en",
            "de",
            2,
            analyze=AsyncMock(return_value=_analysis()),
            render=AsyncMock(return_value=invalid),
            classify=AsyncMock(return_value=_classification()),
            explain=AsyncMock(return_value=_explanation()),
        )

    assert exc_info.value.status_code == 502
    assert exc_info.value.detail.code == "BABELDOC_TRANSLATION_FAILED"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("source", "target", "code"),
    [("es", "de", "UNSUPPORTED_LANGUAGE"), ("en", "en", "INVALID_LANGUAGE_PAIR")],
)
async def test_rejects_invalid_language_pairs(source: str, target: str, code: str) -> None:
    analyze = AsyncMock()

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(_pdf(), source, target, 2, analyze=analyze)

    assert exc_info.value.detail.code == code
    analyze.assert_not_awaited()


@pytest.mark.asyncio
async def test_f0_rejects_more_than_two_pages_before_provider_calls() -> None:
    analyze = AsyncMock()
    render = AsyncMock()

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(_pdf(), "en", "de", 3, analyze=analyze, render=render)

    assert exc_info.value.detail.code == "PAGE_LIMIT_EXCEEDED"
    assert "F0" in exc_info.value.detail.message
    analyze.assert_not_awaited()
    render.assert_not_awaited()


@pytest.mark.asyncio
async def test_f0_rejects_more_than_four_mib_before_provider_calls() -> None:
    analyze = AsyncMock()

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(
            b"%PDF-1.7\n" + b"x" * (4 * 1024 * 1024),
            "en",
            "de",
            2,
            analyze=analyze,
        )

    assert exc_info.value.detail.code == "FILE_TOO_LARGE"
    assert "F0" in exc_info.value.detail.message
    analyze.assert_not_awaited()


@pytest.mark.asyncio
async def test_incomplete_azure_analysis_stops_before_rendering() -> None:
    render = AsyncMock()

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(
            _pdf(),
            "en",
            "de",
            2,
            analyze=AsyncMock(return_value=_analysis(page_count=1)),
            render=render,
        )

    assert exc_info.value.detail.code == "AZURE_ANALYSIS_FAILED"
    render.assert_not_awaited()
