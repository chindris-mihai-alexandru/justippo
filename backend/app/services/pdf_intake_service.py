"""Provider-neutral validation and routing for PDF uploads.

This module intentionally performs no PDF parsing. The Cloudflare Python Worker
stays dependency-free and in-memory; provider stages added later will determine
page count, encryption, and renderability.
"""

from __future__ import annotations

from typing import Literal

from app.models.pdf_intake import PDFProcessingProfile

PDF_CONTENT_TYPE = "application/pdf"
PDF_HEADER_SCAN_BYTES = 1024
PDF_MAX_BYTES = 10 * 1024 * 1024
PDFIntakeErrorCode = Literal["FILE_TOO_LARGE", "INVALID_PDF"]


class PDFIntakeError(ValueError):
    """A typed, content-safe PDF intake rejection."""

    def __init__(
        self,
        *,
        code: PDFIntakeErrorCode,
        message: str,
        status_code: int,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.status_code = status_code


def route_pdf_upload(
    file_bytes: bytes,
    content_type: str,
) -> PDFProcessingProfile | None:
    """Validate and route PDF bytes; leave non-PDF upload behavior unchanged."""
    if content_type != PDF_CONTENT_TYPE:
        return None

    if len(file_bytes) > PDF_MAX_BYTES:
        raise PDFIntakeError(
            code="FILE_TOO_LARGE",
            message="PDF exceeds the 10 MiB upload limit",
            status_code=413,
        )

    # ISO 32000 readers conventionally search the opening 1,024 bytes for the
    # header. Accept the historical test-fixture shorthand `%PDF` as well as a
    # complete `%PDF-x.y` header; the document processor performs full parsing.
    if b"%PDF" not in file_bytes[:PDF_HEADER_SCAN_BYTES]:
        raise PDFIntakeError(
            code="INVALID_PDF",
            message="The uploaded file is not a readable PDF",
            status_code=422,
        )

    return PDFProcessingProfile()
