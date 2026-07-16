# Proposed PDF Reference Translation Contract

**Status:** Phase 8 F0 readiness safeguards implemented; live providers disabled by default

**Authority:** ADR-020. Implemented public endpoints remain documented in
`docs/demo/api-contracts.md` until the composed workflow ships.

## Goals

- Accept native, scanned, mixed, and visibly renderable form PDFs through one product flow.
- Preserve the user's original file unchanged in the browser session.
- Produce a translated reference PDF; do not promise editable or fillable output.
- Extract enough structure to explain requirements and retrieve relevant EU-law sources.
- Keep existing PDF, DOCX, and PNG upload clients backward-compatible.

## Phase 2: existing upload endpoint

`POST /api/v1/documents/` remains the intake endpoint. A valid PDF response gains an additive
`pdf_processing` object:

```json
{
  "doc_id": "3f91bd5c-1e57-4eaf-a6ad-7e995666ab84",
  "status": "processed",
  "ephemeral": true,
  "page_count": 4,
  "pages": [],
  "classification": {},
  "pdf_processing": {
    "route": "pdf_reference_translation",
    "output_mode": "reference",
    "original_unchanged": true,
    "form_filling_supported": false
  }
}
```

The object is `null` for DOCX and PNG. Existing fields retain their meaning. Phase 2 validates a
PDF signature but does not yet call Azure or produce the translated PDF.

## Phase 6: composed endpoint

`POST /api/v1/translate/pdf-reference` accepts `multipart/form-data`:

| Field                 | Type       | Required | Description                                                     |
| --------------------- | ---------- | -------: | --------------------------------------------------------------- |
| `file`                | PDF binary |      yes | Unprotected PDF; active provider tier may narrow product limits |
| `source_language`     | string     |      yes | `en`, `de`, or `fr`                                             |
| `target_language`     | string     |      yes | `en`, `de`, or `fr`; must differ from source                    |
| `expected_page_count` | integer    |      yes | Page count from the preceding upload response, between 1 and 20 |

The successful response contains the translated reference inline because the Worker retains no
artifact:

```json
{
  "request_id": "f76d5dd2-6de2-41e6-94ca-f62b203ed213",
  "status": "done",
  "ephemeral": true,
  "output_mode": "reference",
  "original_unchanged": true,
  "form_filling_supported": false,
  "source_language": "en",
  "target_language": "de",
  "translated_pdf_b64": "JVBERi0xLjc…",
  "translated_pdf_content_type": "application/pdf",
  "detected_source_language": "en",
  "layout_preserved": true,
  "pages_processed": 2,
  "classification": {},
  "document_explanation": {},
  "warnings": []
}
```

Azure structure analysis is required and runs before BabelDOC. BabelDOC rendering and the
evidence-grounded explanation then run together. Rendering failure fails the request; explanation
failure preserves the translated reference and returns deterministic requirements with an
`unavailable` legal-context status.

The endpoint is registered but will return `SERVICE_UNAVAILABLE` while Azure or BabelDOC is
disabled or unconfigured. Live credentials are intentionally outside the Phase 6 implementation.

## Phase 7: browser product flow

The Translate flow keeps the selected PDF in browser memory from upload review through the composed
translation request. It does not store document bytes or base64 in session storage. A browser reload
therefore requires the user to select the original PDF again; the application does not substitute
the legacy extracted-text route for a PDF reference job.

The result view supports:

- a focused translated-reference PDF viewer;
- an original/translated comparison view using browser object URLs;
- open and download actions for the ephemeral translated artifact;
- stated fields and instructions extracted from the uploaded document;
- citation-grounded EU-law context and official source links;
- visible reference-only, unchanged-original, and no-form-filling limitations;
- loading, success, error, and empty states with retry or re-upload actions.

Changing the target language cancels any active request and starts a new composed request with the
same in-memory original. Object URLs are revoked when replaced or when the view unmounts.

## Phase 3: Azure structure adapter

`backend/app/integrations/azure_document_intelligence.py` implements the internal provider seam.
It is disabled by default and has no browser-facing endpoint. It returns normalized content,
pages, paragraphs, tables, key/value pairs, languages, and styles to the future orchestrator.

Required server-side configuration when live activation is approved:

- `AZURE_DOCUMENT_INTELLIGENCE_ENABLED=true`
- `AZURE_DOCUMENT_INTELLIGENCE_TIER=F0`
- `AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=<European resource endpoint>`
- `AZURE_DOCUMENT_INTELLIGENCE_KEY=<server-side secret>`

The key must never use a `NEXT_PUBLIC_` name or appear in frontend configuration. Polling results
are requested for deletion after processing; this is best-effort because cleanup failure must not
conceal a successfully produced analysis.

The configured tier is enforced before Azure is called. F0 accepts no more than two pages or
4 MiB for this workflow. The service also compares the normalized Azure page count with
`expected_page_count`; a partial analysis fails rather than being presented as complete.

## Phase 4: BabelDOC reference renderer

The isolated sidecar's existing `POST /translate` contract now invokes the
pinned BabelDOC CLI and returns its monolingual translated PDF. Input is capped
at 10 MiB, an optional page selection cannot exceed 20 pages, QPS is capped at
16, and request timeout at 300 seconds. The composed orchestrator remains
responsible for rejecting an over-page-limit source before rendering.
Unsupported runtime options return `INVALID_INPUT`.

## Phase 5: document requirements and EU-law context

`backend/app/services/document_explanation_service.py` implements the internal explanation seam.
It accepts normalized Azure analysis plus the existing EvidenceEU classification and returns:

```json
{
  "document_type": "residence_application",
  "language": "en",
  "requirements": [
    { "text": "Proof of residence", "kind": "field", "page_number": 2 }
  ],
  "explanation": "The official source describes … [SOURCE 1].",
  "legal_context_status": "grounded",
  "citations": [
    {
      "source_number": 1,
      "title": "Directive 2004/38/EC",
      "url": "https://eur-lex.europa.eu/…",
      "excerpt": "…",
      "language": "en",
      "document_id": "eurlex-32004L0038-en"
    }
  ],
  "warnings": []
}
```

`legal_context_status` is `grounded`, `sources_only`, `not_found`, or `unavailable`. Only official
HTTPS `europa.eu` sources are returned as legal citations. Field values and full document prose are
excluded from the Hindsight retrieval query. The uploaded document may inform the requirements
summary, but is labeled as user-provided and not legal authority in the guarded RAG prompt.

If no official source exists, or generated citation markers cannot be verified, `explanation` is
`null`. Deterministically extracted requirements remain available. This is an internal contract;
Phase 5 does not add or change a public endpoint.

All request files are temporary inside the sidecar. The Cloudflare AI Gateway
token is stored in a permission-restricted request-local configuration file,
not in command arguments, and is deleted with the workspace.

Planned error codes:

| Code                          | Meaning                                                     |
| ----------------------------- | ----------------------------------------------------------- |
| `INVALID_PDF`                 | Claimed PDF lacks a valid PDF signature or cannot be parsed |
| `FILE_TOO_LARGE`              | Input exceeds the EvidenceEU limit                          |
| `PAGE_LIMIT_EXCEEDED`         | Valid PDF exceeds the EvidenceEU page limit                 |
| `PASSWORD_REQUIRED`           | PDF cannot be read without a password                       |
| `AZURE_ANALYSIS_FAILED`       | Required structure analysis failed                          |
| `BABELDOC_TRANSLATION_FAILED` | Required reference rendering failed                         |
| `PROCESSING_TIMEOUT`          | Composed processing exceeded its deadline                   |
| `SERVICE_UNAVAILABLE`         | A required provider is disabled or unavailable              |
| `UNSUPPORTED_LANGUAGE`        | Source or target is outside English, German, and French     |
| `INVALID_LANGUAGE_PAIR`       | Source and target languages are the same                    |

Errors and telemetry must never include filenames, extracted text, form values, provider payloads,
document bytes, or credentials.

## Explicitly out of scope

- filling or editing a PDF in EvidenceEU;
- retaining editable form controls in the translated copy;
- translating user-entered field values;
- signing or submitting a form;
- claiming that the translated copy is legally authoritative.
