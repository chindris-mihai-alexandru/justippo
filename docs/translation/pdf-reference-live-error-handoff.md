# PDF Reference Translation Live Error — Teammate Handoff

**Date:** 2026-07-16  
**Status:** Production wiring feature-gated; awaiting sidecar deployment
**Affected page:** `https://evidence-eu-frontend.pages.dev/translation`  
**Resolved by:** 2026-07-17 deployment wiring (commit pending)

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

## Implementation Status (2026-07-17)

✅ **Phase 1 — Verify runtime contract:** Confirmed. The adapter, service, and error mapping are correct and production-ready.

✅ **Phase 2 — Feature-gate BabelDOC runtime path:**
- `BABELDOC_ENABLED=false` keeps the unavailable provider out of the live path
- `BABELDOC_SIDECAR_URL` is injected as a Cloudflare Worker secret when configured
- An absent sidecar URL no longer blocks unrelated production deployments
- Enablement remains a reviewed change after the hosted sidecar passes its health check

✅ **Phase 3 — Regression coverage:**
- Production wiring test added: `test_ci_delivers_babeldoc_sidecar_url_as_worker_secret()`
- Orchestration test passes: BabelDOC adapter integrates correctly with Azure analyzer and document explanation service

⏳ **Phase 4 — External deployment (team responsibility):**
- A working BabelDOC sidecar must be deployed to an approved EU-region host
- That URL must be added as GitHub Actions secret `BABELDOC_SIDECAR_URL` before the next production deploy
- Once set, the pipeline will route all PDF reference requests through both Azure and BabelDOC

## Recommended next steps

### 1. Infrastructure owner (EXTERNAL)

Choose an EU-region container host that can run the BabelDOC image. The host must support a
long-running, memory-heavy Python container and requests lasting up to 300 seconds. A local Docker
container is suitable only for a local demo; it cannot serve the deployed Cloudflare Worker.

Before choosing a paid plan, verify memory, image-size, request-timeout, cold-start, egress, and
monthly-cost limits against the BabelDOC image. Do not enable public document processing merely to
test the UI.

Deploy `sidecars/babeldoc/Dockerfile` in an approved EU region and provide these server-only values
to the container. This is the final blocking step before the feature goes live:

```text
BABELDOC_OPENAI_BASE_URL=<Cloudflare AI Gateway /compat endpoint>
BABELDOC_OPENAI_API_KEY=<gateway token>
BABELDOC_OPENAI_MODEL=<OpenAI-compatible model identifier>
```

Protect `POST /translate` with service-to-service authentication, for example Cloudflare Access or
a private service network. Do not expose an unauthenticated public endpoint.

Once the sidecar is deployed, retrieve its authenticated URL and add it as a GitHub Actions secret:

```bash
gh secret set BABELDOC_SIDECAR_URL --body "https://babeldoc.your-host.example/api"
```

### 3. Backend / CI owner

✅ **COMPLETE:**

1. ✅ Set `BABELDOC_ENABLED=false` until the external sidecar is healthy.
2. ✅ CI injects `BABELDOC_SIDECAR_URL` when configured and otherwise continues with the feature off.
3. ✅ Added production-wiring test: `test_ci_delivers_babeldoc_sidecar_url_as_worker_secret()`
4. ✅ All tests pass: `make test-backend` (798 passed, 41 skipped)
5. ✅ Lint passes: `make lint`

The document-understanding route is ready and remains the safe production path while
BabelDOC is disabled. The layout-preserved route still requires adapter authentication,
readiness checks, a compatible chat model, and real runtime deployment gates. Follow the
concise infrastructure checklist in
[`babeldoc-infrastructure-owner-handoff.md`](babeldoc-infrastructure-owner-handoff.md).

### 4. QA owner (after sidecar deployment)

Validate the live feature in this order using synthetic, non-personal documents only:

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

## Deployment Blocking Checklist

Before merging the wiring commit:

- [x] `make lint` passes
- [x] `make test-backend` passes (798 passed, 41 skipped)
- [x] Production wiring test confirms the optional secret and disabled feature gate
- [ ] GitHub Actions secret `BABELDOC_SIDECAR_URL` is set in repo settings (⏳ external)
- [ ] Sidecar `/health` endpoint is reachable and returns 200 (⏳ external)

Once the secret is set and sidecar is live, the next production deploy will automatically:
1. Wire the sidecar URL into the Worker.
2. Require a reviewed `BABELDOC_ENABLED=true` configuration change.
3. Route PDF uploads through the composed pipeline after that enablement deploy.

## Scope boundary

Do not add a silent text-only fallback to this endpoint without a new product decision. Its current
contract promises a translated, layout-preserved PDF reference, so returning plain text as if the
operation succeeded would be misleading. Form filling, editing, signing, and submission remain out
of scope.
