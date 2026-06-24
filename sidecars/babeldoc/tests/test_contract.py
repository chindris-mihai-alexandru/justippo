"""Contract tests for the BabelDOC sidecar stub."""

from __future__ import annotations

import asyncio
import base64
import json
import unittest

from app.main import BabelDocRequest, translate, validate_glossary_csv


def encode(value: bytes | str) -> str:
    """Base64-encode bytes or UTF-8 text for request payloads."""
    if isinstance(value, str):
        value = value.encode("utf-8")
    return base64.b64encode(value).decode("ascii")


def response_payload(response) -> dict:
    """Decode a Starlette JSONResponse body."""
    return json.loads(response.body.decode("utf-8"))


class TranslateContractTests(unittest.TestCase):
    """Verify ADR-012 envelope behavior for the sidecar stub."""

    def test_valid_request_returns_not_implemented_envelope(self) -> None:
        request = BabelDocRequest(
            source_lang="en",
            target_lang="de",
            document_b64=encode(b"%PDF-1.4\n%%EOF\n"),
            glossary_csv_b64=encode(
                "term_en,term_de,term_fr\n"
                "residence permit,Aufenthaltserlaubnis,titre de séjour\n"
            ),
        )

        response = asyncio.run(translate(request))
        payload = response_payload(response)

        self.assertEqual(response.status_code, 501)
        self.assertEqual(payload["error"]["code"], "NOT_IMPLEMENTED")
        self.assertFalse(payload["error"]["retryable"])

    def test_invalid_document_base64_returns_invalid_input(self) -> None:
        request = BabelDocRequest(
            source_lang="en",
            target_lang="de",
            document_b64="not-base64",
        )

        response = asyncio.run(translate(request))
        payload = response_payload(response)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(payload["error"]["code"], "INVALID_INPUT")
        self.assertEqual(payload["error"]["message"], "document_b64 must be valid base64")

>>>>>>> origin/main
    def test_unsupported_language_returns_unsupported_language(self) -> None:
        request = BabelDocRequest(
            source_lang="es",
            target_lang="de",
            document_b64=encode(b"%PDF-1.4\n%%EOF\n"),
        )

        response = asyncio.run(translate(request))
        payload = response_payload(response)

        self.assertEqual(response.status_code, 422)
        self.assertEqual(payload["error"]["code"], "UNSUPPORTED_LANGUAGE")
        self.assertFalse(payload["error"]["retryable"])

>>>>>>> origin/main

class GlossaryContractTests(unittest.TestCase):
    """Verify optional glossary CSV validation."""

    def test_valid_glossary_csv_decodes_rows(self) -> None:
        rows = validate_glossary_csv(
            encode(
                "term_en,term_de,term_fr\n"
                "notarized copy,beglaubigte Kopie,copie certifiée conforme\n"
            )
        )

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["term_en"], "notarized copy")

    def test_missing_glossary_column_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "term_fr"):
            validate_glossary_csv(
                encode("term_en,term_de\nnotarized copy,beglaubigte Kopie\n")
            )

    def test_empty_glossary_rows_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one term row"):
            validate_glossary_csv(encode("term_en,term_de,term_fr\n"))

    def test_partial_glossary_row_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "row 1"):
            validate_glossary_csv(encode("term_en,term_de,term_fr\nnotarized copy,,\n"))


if __name__ == "__main__":
    unittest.main()
