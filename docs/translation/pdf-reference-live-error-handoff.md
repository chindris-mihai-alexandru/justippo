# PDF Reference Translation Live Error — Teammate Handoff

**Date:** 2026-07-16  
**Status:** Root cause confirmed; production infrastructure incomplete  
**Affected page:** `https://evidence-eu-frontend.pages.dev/translation`

## User-visible symptom

Uploading a PDF for a translated reference copy reaches the result page but ends with:

> Translation not completed — PDF reference translation is temporarily unavailable.

The failing example was `Meldung_20260430.pdf`, German to English.

## Confirmed root cause

The endpoint is a composed pipeline:

1. Azure Document Intelligence analyzes the PDF structure.
2. BabelDOC translates and renders the layout-preserved reference PDF.
3. EvidenceEU produces the document explanation and EU-law context.

Production currently configures only step 1. `backend/wrangler.toml` enables the approved Azure F0
resource, and the repository secret list confirms that `AZURE_DOCUMENT_INTELLIGENCE_KEY` exists.
However, production does not set either:

```text
BABELDOC_ENABLED=true
BABELDOC_SIDECAR_URL=<authenticated deployed sidecar URL>
```

`backend/app/integrations/babeldoc_adapter.py` therefore raises `NotImplementedError` when rendering
starts. `backend/app/services/pdf_reference_translation_service.py` intentionally maps that state to
HTTP 503 `SERVICE_UNAVAILABLE`, which the frontend presents as the message above.

This is not currently evidence of a frontend regression, a broken Azure key, or an unsupported PDF
type. Retrying cannot succeed until the renderer is deployed and connected.

## Evidence checked

- `backend/wrangler.toml` contains the Azure F0 endpoint and enablement variables.
- GitHub Actions secrets include `AZURE_DOCUMENT_INTELLIGENCE_KEY` (value was not read or exposed).
- No GitHub secret or production variable configures BabelDOC.
- `.github/workflows/ci.yml` deploys the Azure key but does not deploy BabelDOC runtime settings.
- `docs/translation/pdf-reference-capstone-readiness.md` explicitly says BabelDOC remains disabled
  until its separately hosted sidecar is approved.
- The local sidecar implementation and contract tests already exist under `sidecars/babeldoc/`.

## Recommended next steps

### 1. Product owner / infrastructure owner

Choose an EU-region container host that can run the BabelDOC image. The host must support a
long-running, memory-heavy Python container and requests lasting up to 300 seconds. A local Docker
container is suitable only for a local demo; it cannot serve the deployed Cloudflare Worker.

Before choosing a paid plan, verify memory, image-size, request-timeout, cold-start, egress, and
monthly-cost limits against the BabelDOC image. Do not enable public document processing merely to
test the UI.

### 2. Infrastructure owner

Deploy `sidecars/babeldoc/Dockerfile` in an approved EU region and provide these server-only values
to the container:

```text
BABELDOC_OPENAI_BASE_URL=<Cloudflare AI Gateway /compat endpoint>
BABELDOC_OPENAI_API_KEY=<gateway token>
BABELDOC_OPENAI_MODEL=<OpenAI-compatible model identifier>
```

Protect `POST /translate` with service-to-service authentication, for example Cloudflare Access or
a private service network. Do not expose an unauthenticated public endpoint.

### 3. Backend / CI owner

After the sidecar health check succeeds:

1. Add `BABELDOC_ENABLED=true` as a non-secret backend Worker variable.
2. Store the authenticated sidecar address or credential as appropriate for the chosen hosting
   boundary. Do not commit credentials.
3. Make CI inject the required backend Worker settings during deployment.
4. Add a production-wiring test analogous to
   `backend/tests/unit/test_pdf_reference_production_wiring.py`.
5. Run `make lint`, `make test-backend`, and `make test-babeldoc-sidecar` before merging.

Changing `backend/wrangler.toml` requires explicit team approval under `AGENTS.md`.

### 4. QA owner

Validate in this order using synthetic, non-personal documents only:

1. `GET <sidecar>/health` returns success.
2. One-page native PDF translates end to end.
3. Two-page visible form PDF translates end to end.
4. A three-page PDF is rejected before Azure because F0 is capped at two pages.
5. A file larger than 4 MiB is rejected before Azure.
6. No filename, PDF content, provider payload, or credential appears in logs.
7. Record cold-start and warm processing time plus observed Azure, hosting, and inference cost.

## Useful commands

```bash
make test-babeldoc-sidecar
docker compose --profile babeldoc up --build babeldoc
curl http://localhost:8700/health
```

See `docs/translation/babeldoc-sidecar-runbook.md` and
`docs/translation/pdf-reference-capstone-readiness.md` for the full operating and approval
checklists.

## Scope boundary

Do not add a silent text-only fallback to this endpoint without a new product decision. Its current
contract promises a translated, layout-preserved PDF reference, so returning plain text as if the
operation succeeded would be misleading. Form filling, editing, signing, and submission remain out
of scope.
