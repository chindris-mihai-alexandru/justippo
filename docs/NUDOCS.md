# Nudocs — documents-layer service contract

**Status:** env contract wired (ADR-020) — `NUDOCS_URL` is a plain `wrangler.toml` var and `NUDOCS_API_KEY` is delivered as a Worker secret by CI (see `backend/tests/unit/test_pdf_reference_production_wiring.py`). No Nudocs code shipped with EvidenceEU yet; the HTTP integration lands when the documents team confirms usage (see the note at the end).

## Why

Azure Document Intelligence was purged from EvidenceEU on 2026-11-13 (CI-unblock). The documents layer still needs a document processing / editing surface for the cross-border document workload (dialogue-form parsing, redaction, comparison, citation-grounded extraction). Nudocs is the chosen replacement surface.

## What Nudocs is

Nudocs (Nutrient, previously PSPDFKit-labs "nudocs-cli") — "The document agent for your Mac" — is a **separate SaaS product** (no code shipped with EvidenceEU):

- **Website:** https://nudocs.ai — desktop app + API + CLI + MCP server.
- **CLI:** `@nutrient-sdk/nudocs-cli` (npm) — `upload`, `list`, `link`, `pull`, `delete`, `config`.
- **MCP server:** `@nutrient-sdk/nudocs-mcp-server` (PSPDFKit-labs/nudocs-mcp-server) — document query + editing tools (`list_documents`, `read_document`, `upload_file`, `replace_paragraph_text`, …).
- Packages: https://github.com/PSPDFKit-labs/nudocs-cli, https://github.com/PSPDFKit-labs/nudocs-mcp-server.

## Env contract

| Variable | Required | Default | Notes |
|---|---|---|---|
| `NUDOCS_API_KEY` | **yes** (once wired) | — | Sign in at nudocs.ai → "Integration" to get it. Same key for CLI + MCP server. |
| `NUDOCS_URL` | no | `https://nudocs.ai` | API base URL. |

## CLI surface (to be wired by the documents team)

```bash
npx @nutrient-sdk/nudocs-cli upload report.md          # edit link
npx @nutrient-sdk/nudocs-cli link                      # last uploaded
npx @nutrient-sdk/nudocs-cli pull --format pdf --output out.pdf
npx @nutrient-sdk/nudocs-cli config                    # show config
```

## Before wiring

1. Confirm the documents-layer needs (edit, redact, extract, compare) are served by Nudocs' web/API surface, not by the Cloudflare Worker's Pyodide environment (Nudocs is a remote SaaS call).
2. Confirm whether Nudocs replaces the **OCR fallback chain** in `backend/app/services/ocr_service.py` (Mistral → Tesseract) or only the *document-understanding* stage (ADR-020). Nudocs is not an OCR engine.
3. Get the `NUDOCS_API_KEY` from nudocs.ai when ready (the user said they will pass details later).
