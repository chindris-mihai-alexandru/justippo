"""HTTP wrapper bootstrap for the BabelDOC sidecar.

This service is intentionally isolated from the Cloudflare Python Worker backend.
It owns the AGPL BabelDOC dependency and exposes only the ADR-012 HTTP contract.
"""

from __future__ import annotations

import base64
import binascii
import csv
import io
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, field_validator
from starlette.responses import JSONResponse

>>>>>>> origin/main
SUPPORTED_LANGUAGES = {"en", "de", "fr"}
ERROR_STATUS = {
    "TRANSLATION_FAILED": 500,
    "TIMEOUT": 504,
    "INVALID_INPUT": 400,
    "SERVICE_UNAVAILABLE": 503,
    "UNSUPPORTED_LANGUAGE": 422,
    "NOT_IMPLEMENTED": 501,
}
RETRYABLE_ERRORS = {"TIMEOUT", "SERVICE_UNAVAILABLE"}
GLOSSARY_REQUIRED_COLUMNS = {"term_en", "term_de", "term_fr"}

app = FastAPI(
    title="EvidenceEU BabelDOC Sidecar",
    version="0.1.0",
    docs_url="/docs",
    redoc_url=None,
)


class BabelDocRequest(BaseModel):
    """Request payload accepted by POST /translate."""

    source_lang: str = Field(min_length=2, max_length=8)
    target_lang: str = Field(min_length=2, max_length=8)
    document_b64: str = Field(min_length=1)
    preserve_layout: bool = True
    timeout_seconds: int = Field(default=120, ge=1, le=300)
    glossary_csv_b64: str | None = None
    options: dict[str, Any] = Field(default_factory=dict)

    @field_validator("source_lang", "target_lang")
    @classmethod
    def normalize_language(cls, value: str) -> str:
        """Normalize ISO language values used by EvidenceEU."""
        return value.strip().lower()


class HealthResponse(BaseModel):
    """Health payload for Docker and local readiness checks."""

    status: str
    service: str
    version: str


def error_response(
    *,
    code: str,
    message: str,
    details: str | None = None,
) -> JSONResponse:
    """Return the ADR-012 error envelope shape."""
    status_code = ERROR_STATUS[code]
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "retryable": code in RETRYABLE_ERRORS,
                "details": details,
            }
        },
    )


def validate_base64_pdf(document_b64: str) -> bytes:
    """Decode the PDF payload and return bytes for Step 2 execution."""
    try:
        document = base64.b64decode(document_b64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("document_b64 must be valid base64") from exc

    if not document:
        raise ValueError("document_b64 decoded to an empty document")
>>>>>>> origin/main

    return document


def validate_glossary_csv(glossary_csv_b64: str | None) -> list[dict[str, str]]:
    """Decode and validate optional glossary CSV bytes.

    The real BabelDOC execution path will write this decoded CSV to a temp file
    and pass it through `--glossary-files`.
    """
    if glossary_csv_b64 is None:
        return []

    try:
        glossary_bytes = base64.b64decode(glossary_csv_b64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("glossary_csv_b64 must be valid base64") from exc

    if not glossary_bytes:
        raise ValueError("glossary_csv_b64 decoded to an empty CSV")

    try:
        glossary_text = glossary_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("glossary_csv_b64 must decode to UTF-8 CSV") from exc

    reader = csv.DictReader(io.StringIO(glossary_text))
    columns = set(reader.fieldnames or [])
    missing_columns = sorted(GLOSSARY_REQUIRED_COLUMNS - columns)
    if missing_columns:
        missing = ", ".join(missing_columns)
        raise ValueError(f"glossary CSV missing required columns: {missing}")

    rows = [
        {key: (value or "").strip() for key, value in row.items()}
        for row in reader
    ]
    rows = [row for row in rows if any(row.values())]
    if not rows:
        raise ValueError("glossary CSV must contain at least one term row")

    for index, row in enumerate(rows, start=1):
        empty_terms = [
            column
            for column in sorted(GLOSSARY_REQUIRED_COLUMNS)
            if not row.get(column)
        ]
        if empty_terms:
            missing = ", ".join(empty_terms)
            raise ValueError(f"glossary CSV row {index} missing required terms: {missing}")

    return rows


def summarize_validation_errors(exc: RequestValidationError) -> str:
    """Summarize validation errors without echoing request input."""
    summaries = []
    for error in exc.errors():
        location = ".".join(str(part) for part in error.get("loc", ()))
        message = error.get("msg", "Invalid value")
        summaries.append(f"{location}: {message}")
    return "; ".join(summaries)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Normalize FastAPI/Pydantic validation errors to the ADR-012 envelope."""
    return error_response(
        code="INVALID_INPUT",
        message="Request payload failed validation",
        details=summarize_validation_errors(exc),
    )


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Return sidecar readiness for Docker health checks."""
    return HealthResponse(
        status="ok",
        service="babeldoc-sidecar",
        version=app.version,
    )


@app.post("/translate")
async def translate(request: BabelDocRequest) -> JSONResponse:
    """Validate the ADR-012 request and reserve the BabelDOC execution boundary.

    Step 1 intentionally stops before calling BabelDOC. Step 2 will replace the
    placeholder response with the real layout-preserving translation flow.
    """
    if request.source_lang not in SUPPORTED_LANGUAGES:
        return error_response(
            code="UNSUPPORTED_LANGUAGE",
            message=f"Unsupported source language: {request.source_lang}",
        )

    if request.target_lang not in SUPPORTED_LANGUAGES:
        return error_response(
            code="UNSUPPORTED_LANGUAGE",
            message=f"Unsupported target language: {request.target_lang}",
        )

    if request.source_lang == request.target_lang:
        return error_response(
            code="INVALID_INPUT",
            message="source_lang and target_lang must differ",
        )

    try:
        validate_base64_pdf(request.document_b64)
    except ValueError as exc:
        return error_response(
            code="INVALID_INPUT",
            message=str(exc),
        )

    try:
        validate_glossary_csv(request.glossary_csv_b64)
    except ValueError as exc:
        return error_response(
            code="INVALID_INPUT",
            message=str(exc),
        )

    return error_response(
        code="NOT_IMPLEMENTED",
        message="BabelDOC sidecar stub — real execution not yet wired",
        details=None,
    )
