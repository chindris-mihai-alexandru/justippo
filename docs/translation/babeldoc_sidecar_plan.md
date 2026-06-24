# BabelDOC Sidecar Integration — Sprint 3 Checklist

This document lists the concrete tasks to integrate BabelDOC as an external HTTP sidecar for layout-preserving translation (community edition), aligned with ADR-012 and ADR-008 addendum.

Minimum acceptance criteria
- HTTP `POST /translate` endpoint accepting `BabelDocRequest` JSON
- Returns `200` with `BabelDocResponse` or proper error envelope per ADR-012
- Health endpoint `GET /health` for readiness
- Docker image build + local `docker-compose` service
- CI smoke test that POSTs a small sample PDF and verifies layout elements (tables/headers) are preserved
- AGPL notice and runtime docs in `docs/` and `LICENSES/`

Work items
1. Sidecar bootstrap
   - Base image: `python:3.12-slim` + BabelDOC pinned version
   - Add wrapper HTTP server (FastAPI or Flask) around BabelDOC CLI/function calls
   - Implement `POST /translate` that accepts the ADR-012 JSON contract and runs BabelDOC translation

2. Timeouts & resource limits
   - Default request timeout: 120s (configurable)
   - Max processing timeout: 300s (sidecar internal kill)
   - Add memory/CPU limits in compose/k8s manifests; document recommended GPU instance for heavy workloads

3. Error envelopes & retryability
   - Map internal BabelDOC failures → ADR-012 error codes (`TRANSLATION_FAILED`, `SERVICE_UNAVAILABLE`, etc.)
   - Implement safe retry semantics for 503/504

4. Glossary integration
   - Accept `glossary_csv_b64` in request and pass to BabelDOC translation pipeline so terms are forced
   - Add tests for glossary enforcement across multiple pages

5. Tests & validation
   - Unit tests for request/response shape parsing
   - Integration test: sample EN/DE/FR PDFs exercising tables, headers, and signatures
   - Performance test: measure median/95th for 5/10/50-page docs

6. Deployment + CI
   - `docker-compose.yml` service for local dev
   - CI job to build image and run smoke test (only on main-branch or manual)
   - Document deployment requirements (GPU/CPU/memory)

7. Documentation & legal
   - Add AGPL-3.0 notice and distribution guidance to `LICENSES/`
   - Update `ADR-008` with distribution decision (bundle vs sidecar-only)
   - Add runbook: how to scale sidecar, rotate keys, and troubleshoot

8. Rollout plan
   - Phase 1: local dev + QA (no production traffic)
   - Phase 2: optional community staging instance
   - Phase 3: deprecate m2m100 for layout-preserving routes in community edition; keep m2m100 for capstone/demo

Owner: Karen (translation/QA)
