from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.endpoints.translate import router
from app.models.document_explanation import DocumentExplanation
from app.services.translation_service import TranslationJob


def _make_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router, prefix="/api/v1/translate")
    return app


def test_translate_document_wires_glossary_repo() -> None:
    app = _make_app()
    job = TranslationJob(
        job_id="job-1",
        document_id="550e8400-e29b-41d4-a716-446655440000",
        source_language="de",
        target_language="en",
        status="done",
        glossary_terms_applied=1,
        translated_pages=[
            {
                "page": 1,
                "text": "residence permit",
                "sections": [
                    {
                        "index": 0,
                        "source_text": "Aufenthaltstitel",
                        "translated_text": "residence permit",
                    }
                ],
            }
        ],
    )
    mock_svc = MagicMock()
    mock_svc.translate = AsyncMock(return_value=job)

    with patch("app.api.v1.endpoints.translate._svc", mock_svc), TestClient(app) as client:
        response = client.post(
            "/api/v1/translate/",
            json={
                "document_id": "550e8400-e29b-41d4-a716-446655440000",
                "source_language": "de",
                "target_language": "en",
                "pages": [{"page": 1, "text": "Aufenthaltstitel"}],
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["translated_pages"][0]["text"] == "residence permit"
    assert payload["glossary_terms_applied"] == 1
    assert payload["translated_pages"][0]["sections"][0] == {
        "index": 0,
        "source_text": "Aufenthaltstitel",
        "translated_text": "residence permit",
        "status": "translated",
        "attempts": 1,
        "error_code": None,
    }
    _, kwargs = mock_svc.translate.await_args
    assert kwargs["document_id"] == "550e8400-e29b-41d4-a716-446655440000"
    assert kwargs["source_language"] == "de"
    assert kwargs["target_language"] == "en"
    assert kwargs["glossary_repo"] is not None


def test_translate_document_refreshes_explanation_in_target_language() -> None:
    app = _make_app()
    job = TranslationJob(
        job_id="job-2",
        document_id="550e8400-e29b-41d4-a716-446655440000",
        source_language="de",
        target_language="fr",
        status="done",
        translated_pages=[],
    )
    explanation = DocumentExplanation(
        document_type="residence_permit",
        language="fr",
        requirements=[],
        legal_context_status="unavailable",
        citations=[],
        warnings=[],
    )
    mock_svc = MagicMock()
    mock_svc.translate = AsyncMock(return_value=job)

    with (
        patch("app.api.v1.endpoints.translate._svc", mock_svc),
        patch(
            "app.api.v1.endpoints.translate.explain_document",
            new_callable=AsyncMock,
            return_value=explanation,
        ) as mock_explain,
        TestClient(app) as client,
    ):
        response = client.post(
            "/api/v1/translate/",
            json={
                "document_id": "550e8400-e29b-41d4-a716-446655440000",
                "source_language": "de",
                "target_language": "fr",
                "pages": [{"page": 1, "text": "Aufenthaltstitel"}],
                "classification": {
                    "document_type": "residence_permit",
                    "language_code": "de",
                },
                "include_document_explanation": True,
            },
        )

    assert response.status_code == 200
    assert response.json()["document_explanation"]["language"] == "fr"
    assert mock_explain.await_args.kwargs["language"] == "fr"
