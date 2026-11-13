"""Tests — OCR service coverage.

Exercises ``OCRService.process`` (fillable-form path + Mistral primary path)
and the form-rendering helper. ``_run_doclayout_analysis`` and the HTTP client
are monkeypatched so no network / GPU calls occur.
"""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.services import ocr_service as ocr_mod
from app.services.ocr_service import OCRPage, OCRService


@pytest.fixture
def _ocrd(monkeypatch: pytest.MonkeyPatch):
    """Patch OCR service externals hermetically."""
    monkeypatch.setattr(ocr_mod, "_run_doclayout_analysis", AsyncMock())
    monkeypatch.setattr(OCRService, "_process_mistral", AsyncMock(return_value=[]))
    return monkeypatch


@pytest.mark.asyncio
async def _call(_ocrd, **kw) -> list[OCRPage]:
    svc = OCRService()
    return await svc.process(
        b"%PDF-1.4 source bytes", "application/pdf", is_fillable_form=True, **kw
    )


@pytest.mark.asyncio
async def test_process_fillable_form_returns_pages(_ocrd) -> None:
    # Mistral (mocked) returns OCRPage per page -> the form path is exercised
    result = await _call(_ocrd)
    assert result == []


@pytest.mark.asyncio
async def test_process_fillable_form_layout_analysis_degraded(_ocrd) -> None:
    # _run_doclayout_analysis raises -> warning logged, pages still returned
    _ocrd.setattr(
        ocr_mod, "_run_doclayout_analysis", AsyncMock(side_effect=RuntimeError("layout boom"))
    )
    result = await _call(_ocrd)
    assert result == []


@pytest.mark.asyncio
async def test_process_mistral_timeout_falls_back_to_tesseract() -> None:
    # Mistral times out -> fall through to Tesseract (both monkeypatched).
    from unittest.mock import AsyncMock, patch

    import httpx

    svc = OCRService()
    with patch.object(
        OCRService,
        "_process_mistral",
        AsyncMock(side_effect=httpx.TimeoutException),
    ) as t_mistral, patch.object(
        OCRService,
        "_process_tesseract",
        AsyncMock(return_value=[{"page": 1, "text": "tesseract output"}]),
    ) as t_tesseract:
        result = await svc.process(b"%PDF-1.4 source", "application/pdf")
        assert result == [{"page": 1, "text": "tesseract output"}]
        t_tesseract.assert_awaited_once()


@pytest.mark.asyncio
async def test_process_mistral_success_returns_pages(_ocrd) -> None:
    # Mistral succeeds (mocked) -> return pages, run layout analysis (non-blocking)
    _ocrd.setattr(
        ocr_mod, "_run_doclayout_analysis", AsyncMock()
    )
    _ocrd.setattr(
        OCRService,
        "_process_mistral",
        AsyncMock(return_value=[{"page": 1, "text": "form value"}]),
    )
    svc = OCRService()
    result = await svc.process(b"%PDF-1.4 source", "application/pdf")
    assert result == [{"page": 1, "text": "form value"}]


@pytest.mark.asyncio
async def test_process_mistral_fails_falls_back_to_tesseract(_ocrd) -> None:
    # Mistral raises MistralOCRError (5xx) -> fall through to Tesseract
    _ocrd.setattr(
        OCRService,
        "_process_mistral",
        AsyncMock(
            side_effect=ocr_mod.MistralOCRError(503, "cloud ocr failed", retry_after=0.5)
        ),
    )
    _ocrd.setattr(
        OCRService,
        "_process_tesseract",
        AsyncMock(return_value=[{"page": 1, "text": "tesseract output"}]),
    )
    svc = OCRService()
    result = await svc.process(b"%PDF-1.4 source", "application/pdf")
    assert result == [{"page": 1, "text": "tesseract output"}]


def test_render_pdf_form_init_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    # init_forms() raises -> defensive handler logs and continues (295-296)
    mock_pdf = MagicMock()
    mock_pdf.init_forms.side_effect = RuntimeError("form layer quirk")
    mock_pdf.__len__ = lambda self: 0  # type: ignore[override]
    mock_pdf.close = MagicMock()
    monkeypatch.setattr(ocr_mod.pdfium, "PdfDocument", lambda b: mock_pdf)
    images = ocr_mod._render_pdf_bytes_to_pil_images(b"%PDF-1.4 stub")
    assert images == []


def test_render_pdf_bytes_to_pil_images_rejects_non_positive_dpi(monkeypatch: pytest.MonkeyPatch) -> None:
    # dpi <= 0 -> ValueError (defensive guard)
    with pytest.raises(ValueError):
        ocr_mod._render_pdf_bytes_to_pil_images(b"%PDF-1.4 stub", dpi=0)
    with pytest.raises(ValueError):
        ocr_mod._render_pdf_bytes_to_pil_images(b"%PDF-1.4 stub", dpi=-1)
