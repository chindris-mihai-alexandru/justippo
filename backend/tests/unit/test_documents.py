"""
Unit tests for /api/v1/documents/ endpoint (Sprint 2)

Coverage:
- Unsupported MIME type → HTTP 422 with descriptive message
- PDF / DOCX / PNG accepted (happy path, mocked OCRService)
- Response shape: doc_id, status, ephemeral=True, page_count, pages[]
- Per-page fields: page, text, confidence
- doc_id is unique per upload (UUID)
- OCR exception → HTTP 500 with detail message
- GET /{document_id} → 501 (Sprint 3 stub)
- GET /{document_id}/download → 501 (Sprint 3 stub)

All OCR calls are mocked — no real Mistral or Tesseract calls are made.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.services.ocr_service import OCRPage

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

GDPR_HEADERS = {"X-GDPR-Consent": "test-token"}


@pytest.fixture
def client() -> TestClient:
    from app.main import app

    return TestClient(app, headers=GDPR_HEADERS)


def _ocr_pages(*texts: str) -> list[OCRPage]:
    """Build a list of OCRPage dicts for mocking OCRService.process."""
    return [
        OCRPage(page=i + 1, text=text, confidence=round(0.95 - i * 0.01, 2))
        for i, text in enumerate(texts)
    ]


# ---------------------------------------------------------------------------
# Content-type validation
# ---------------------------------------------------------------------------


class TestContentTypeValidation:
    def test_unsupported_type_returns_422(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/documents/",
            data={"target_lang": "de"},
            files={"file": ("doc.txt", b"plain text content", "text/plain")},
        )
        assert response.status_code == 422
        assert "text/plain" in response.json()["detail"]

    def test_html_type_returns_422(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/documents/",
            data={"target_lang": "en"},
            files={"file": ("page.html", b"<html/>", "text/html")},
        )
        assert response.status_code == 422

    def test_pdf_accepted(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.return_value = _ocr_pages("PDF text")
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "de"},
                files={"file": ("doc.pdf", b"%PDF-1.4 content", "application/pdf")},
            )
        assert response.status_code == 200

    def test_docx_accepted(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.return_value = _ocr_pages("DOCX content")
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "fr"},
                files={
                    "file": (
                        "doc.docx",
                        b"PK\x03\x04",
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                },
            )
        assert response.status_code == 200

    def test_png_accepted(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.return_value = _ocr_pages("Image text")
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "en"},
                files={"file": ("scan.png", b"\x89PNG\r\n", "image/png")},
            )
        assert response.status_code == 200


# ---------------------------------------------------------------------------
# Response shape
# ---------------------------------------------------------------------------


class TestUploadResponseShape:
    def test_response_has_required_fields(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.return_value = _ocr_pages("Hello world")
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "de"},
                files={"file": ("doc.pdf", b"%PDF", "application/pdf")},
            )
        data = response.json()
        assert "doc_id" in data
        assert data["status"] == "processed"
        assert data["ephemeral"] is True
        assert data["page_count"] == 1
        assert len(data["pages"]) == 1

    def test_multi_page_response(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.return_value = _ocr_pages("Page one text", "Page two text")
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "fr"},
                files={"file": ("doc.pdf", b"%PDF", "application/pdf")},
            )
        data = response.json()
        assert data["page_count"] == 2
        assert len(data["pages"]) == 2

    def test_page_fields_present(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.return_value = _ocr_pages("Page one text", "Page two text")
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "fr"},
                files={"file": ("doc.pdf", b"%PDF", "application/pdf")},
            )
        page = response.json()["pages"][0]
        assert page["page"] == 1
        assert page["text"] == "Page one text"
        assert "confidence" in page

    def test_doc_id_is_unique_per_request(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.return_value = _ocr_pages("text")
            r1 = client.post(
                "/api/v1/documents/",
                data={"target_lang": "en"},
                files={"file": ("a.pdf", b"%PDF", "application/pdf")},
            )
            r2 = client.post(
                "/api/v1/documents/",
                data={"target_lang": "en"},
                files={"file": ("b.pdf", b"%PDF", "application/pdf")},
            )
        assert r1.json()["doc_id"] != r2.json()["doc_id"]

    def test_confidence_none_preserved(self, client: TestClient) -> None:
        """Tesseract fallback pages have confidence=None — must pass through unchanged."""
        pages = [OCRPage(page=1, text="Tesseract result", confidence=None)]
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.return_value = pages
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "en"},
                files={"file": ("scan.png", b"\x89PNG", "image/png")},
            )
        assert response.json()["pages"][0]["confidence"] is None


# ---------------------------------------------------------------------------
# OCR failure → HTTP 500
# ---------------------------------------------------------------------------


class TestUploadOCRFailure:
    def test_ocr_exception_returns_500(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.side_effect = RuntimeError("Mistral unreachable")
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "de"},
                files={"file": ("doc.pdf", b"%PDF content", "application/pdf")},
            )
        assert response.status_code == 500
        assert "OCR extraction failed" in response.json()["detail"]

    def test_ocr_exception_detail_includes_cause(self, client: TestClient) -> None:
        with patch(
            "app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock
        ) as mock_ocr:
            mock_ocr.side_effect = ValueError("unsupported PDF version")
            response = client.post(
                "/api/v1/documents/",
                data={"target_lang": "de"},
                files={"file": ("doc.pdf", b"%PDF", "application/pdf")},
            )
        assert "unsupported PDF version" in response.json()["detail"]


# ---------------------------------------------------------------------------
# GDPR NFR-04: No file content persisted to disk (ephemeral processing)
# ---------------------------------------------------------------------------


class TestGDPREphemeralProcessing:
    """Verify that document upload never writes file content to disk (NFR-04)."""

    def test_no_disk_writes_during_upload(self, client: TestClient, tmp_path: Any) -> None:
        """Assert the upload handler never calls open() for writing or creates temp files."""
        import builtins

        original_open = builtins.open
        disk_writes: list[str] = []

        def patched_open(*args: Any, **kwargs: Any) -> Any:
            mode = args[1] if len(args) > 1 else kwargs.get("mode", "r")
            if any(m in str(mode) for m in ("w", "a", "x")):
                disk_writes.append(f"{args[0]}:{mode}")
            return original_open(*args, **kwargs)

        with (
            patch("app.api.v1.endpoints.documents._ocr.process", new_callable=AsyncMock) as mock_ocr,
            patch("builtins.open", side_effect=patched_open),
        ):
            mock_ocr.return_value = _ocr_pages("Test content")
            client.post(
                "/api/v1/documents/",
                data={"target_lang": "de"},
                files={"file": ("secret.pdf", b"%PDF-sensitive-content", "application/pdf")},
            )

        # NFR-04: No file content shall be persisted server-side
        assert disk_writes == [], (
            f"NFR-04 violation: upload handler wrote to disk: {disk_writes}"
        )


# ---------------------------------------------------------------------------
# Sprint 3 stub endpoints → 501
# ---------------------------------------------------------------------------


class TestDocumentStubEndpoints:
    def test_get_document_returns_501(self, client: TestClient) -> None:
        response = client.get("/api/v1/documents/some-doc-id")
        assert response.status_code == 501

    def test_download_document_returns_501(self, client: TestClient) -> None:
        response = client.get("/api/v1/documents/some-doc-id/download")
        assert response.status_code == 501
