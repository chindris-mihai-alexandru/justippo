"""Tests for the composed reference-only PDF translation workflow."""

from __future__ import annotations

import base64
from unittest.mock import AsyncMock

import pytest

from app.services.document_explanation_service import DocumentAnalysis
from app.integrations.babeldoc_adapter import (
    BabelDocError,
    BabelDocResponse,
    BabelDocSidecarError,
)
from app.models.document_explanation import DocumentExplanation, DocumentRequirement
from app.services.classification_service import DocumentClassification
from app.services.pdf_reference_translation_service import (
    PDFReferenceTranslationError,
    _contains_source_form_label_leakage,
    translate_pdf_reference,
)


def _pdf() -> bytes:
    return b"%PDF-1.7\nsynthetic fixture\n%%EOF"


def _analysis(
    page_count: int = 2,
    *,
    content: str = "You must provide proof of residence.",
    language: str | None = None,
    word_height: float | None = None,
) -> DocumentAnalysis:
    words = (
        [
            {
                "content": f"word-{index}",
                "polygon": [0.0, 0.0, 1.0, 0.0, 1.0, word_height, 0.0, word_height],
            }
            for index in range(5)
        ]
        if word_height is not None
        else []
    )
    return DocumentAnalysis(
        model_id="prebuilt-layout",
        api_version="2024-11-30",
        content=content,
        pages=[
            {"pageNumber": page, **({"words": words} if words else {})}
            for page in range(1, page_count + 1)
        ],
        paragraphs=[{"content": content}],
        key_value_pairs=[{"key": {"content": "Proof of residence"}}],
        languages=[{"locale": language, "confidence": 0.95}] if language else [],
    )


def _classification() -> DocumentClassification:
    return DocumentClassification(
        document_type="residence_application",
        language_code="en",
        geographic_relevance=["Germany"],
        confidence=0.9,
    )


def _rendered(*, source: str = "en", target: str = "de") -> BabelDocResponse:
    return BabelDocResponse(
        translated_b64=base64.b64encode(b"%PDF-1.7\ntranslated\n%%EOF").decode("ascii"),
        source_lang=source,
        target_lang=target,
        detected_lang=source,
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
        analysis=_analysis(),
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

    classify.assert_awaited_once_with(_analysis().content, "application/pdf")
    babel_request = render.await_args.args[0]
    assert base64.b64decode(babel_request.document_b64) == _pdf()
    assert babel_request.source_lang == "en"
    assert babel_request.target_lang == "de"
    assert babel_request.timeout_seconds == 300
    assert babel_request.options == {"max_pages": 2}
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
            analysis=_analysis(page_count=21),
            render=render,
            classify=AsyncMock(return_value=_classification()),
            explain=explain,
        )

    assert exc_info.value.detail.code == "PAGE_LIMIT_EXCEEDED"
    assert exc_info.value.status_code == 422
    render.assert_not_awaited()
    explain.assert_not_awaited()


@pytest.mark.asyncio
async def test_classification_failure_preserves_reference_only() -> None:
    # classify fails -> fallback classification -> the reference translation
    # (render) is still produced even when explain is unavailable.
    classify = AsyncMock(side_effect=RuntimeError("classification unavailable"))
    explain = AsyncMock(side_effect=RuntimeError("explain failed"))
    result = await translate_pdf_reference(
        _pdf(),
        "en",
        "de",
        2,
        analysis=_analysis(),
        classify=classify,
        explain=explain,
        render=AsyncMock(return_value=_rendered()),
    )
    assert result.status == "done"
    assert result.document_explanation.legal_context_status == "unavailable"
    assert "DOCUMENT_EXPLANATION_UNAVAILABLE" in result.warnings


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
            analysis=_analysis(),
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
        analysis=_analysis(),
        render=AsyncMock(return_value=_rendered(target="fr")),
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
            analysis=_analysis(),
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
    analysis = _analysis(language="en")
    classify = AsyncMock(return_value=_classification())
    render = AsyncMock(return_value=_rendered())
    explain = AsyncMock(return_value=_explanation())

    # unsupported / identical language pair -> rejected before any provider call
    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(_pdf(), source, target, 2, analysis=analysis)
    assert exc_info.value.detail.code == code
    assert "supports English, German, and French" in exc_info.value.detail.message or "must differ" in exc_info.value.detail.message

    # valid pair -> proceeds to classify, render, explain
    result = await translate_pdf_reference(_pdf(), "en", "de", 2, analysis=analysis, render=render, classify=classify, explain=explain)
    assert result.status == "done"
    classify.assert_awaited_once()


@pytest.mark.asyncio
async def test_f0_rejects_page_count_over_limit_before_provider_calls() -> None:
    render = AsyncMock()
    analysis = _analysis(page_count=21)

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(_pdf(), "en", "de", 2, analysis=analysis, render=render)

    assert exc_info.value.detail.code == "PAGE_LIMIT_EXCEEDED"
    assert "20" in exc_info.value.detail.message
    render.assert_not_awaited()


@pytest.mark.asyncio
async def test_f0_rejects_more_than_ten_mib_before_provider_calls() -> None:
    # the upload gate rejects files over the 10 MiB limit before any provider
    # is contacted.
    analysis = _analysis()
    render = AsyncMock()
    classify = AsyncMock()
    explain = AsyncMock()

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(
            b"%PDF-1.7\n" + b"x" * (11 * 1024 * 1024),
            "en",
            "de",
            2,
            analysis=analysis,
            render=render,
            classify=classify,
            explain=explain,
        )

    assert exc_info.value.detail.code == "FILE_TOO_LARGE"
    assert "10 MiB" in exc_info.value.detail.message
    render.assert_not_awaited()
    classify.assert_not_awaited()
    explain.assert_not_awaited()


@pytest.mark.asyncio
async def test_incomplete_analysis_stops_before_rendering() -> None:
    render = AsyncMock()
    # page_count < expected_page_count -> PAGE_STRUCTURE_MISMATCH before any
    # provider is called.
    analysis = _analysis(page_count=1)

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(
            _pdf(),
            "en",
            "de",
            2,
            analysis=analysis,
            render=render,
        )

    assert exc_info.value.detail.code == "PAGE_STRUCTURE_MISMATCH"
    assert exc_info.value.status_code == 502
    render.assert_not_awaited()


@pytest.mark.asyncio
async def test_rejects_rendered_pdf_in_the_wrong_target_language() -> None:
    # classify returns a valid classification, but the rendered PDF is in the
    # wrong language (target_lang="en" instead of "de") -> TRANSLATION_QUALITY_FAILED.
    render = AsyncMock(return_value=_rendered(source="en", target="en"))
    classify = AsyncMock(return_value=_classification())
    explain = AsyncMock(return_value=_explanation())

    with pytest.raises(PDFReferenceTranslationError) as exc_info:
        await translate_pdf_reference(
            _pdf(),
            "en",
            "de",
            2,
            analysis=_analysis(language="en"),
            render=render,
            classify=classify,
            explain=explain,
        )

    assert exc_info.value.detail.code == "TRANSLATION_QUALITY_FAILED"
    assert "language pair" in exc_info.value.detail.message
    classify.assert_awaited_once()


@pytest.mark.asyncio


@pytest.mark.asyncio


def test_source_label_check_ignores_values_dates_and_separators() -> None:
    source = (
        "Vorname | Raphaella Karen | Arbeitgeber | SWISS KRONO Tec GmbH | "
        "Ort | Berlin | Ab / Seit | 01.06.2026 | ---"
    )
    translated = (
        "First name | Raphaella Karen | Employer | SWISS KRONO Tec GmbH | "
        "Place | Berlin | From | 01.06.2026 | ---"
    )

    assert _contains_source_form_label_leakage(source, translated, "de") is False
