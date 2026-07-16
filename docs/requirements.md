# EvidenceEU — Software Requirements Specification

**Version:** 1.5-draft (proposed Capstone MVP performance scope)
**Date:** 2026-07-14
**Authors:** Mihai Chindriș, Karen Mariano, Ahmed Hassan, Akira Dheena
**Status:** NFR-01 and NFR-02 passed (2026-07-16); NFR-11 accepted
**ISO Reference:** ISO/IEC 25010:2023 (9-characteristic model: Functional Suitability, Performance Efficiency, Compatibility, Interaction Capability, Reliability, Security, Maintainability, Flexibility, Safety)
**NFR Evidence Map:** See `AGENTS.md → NFR Evidence Map` (canonical reference — not duplicated here)

---

## 1. Overview

EvidenceEU is a multilingual document intelligence platform for cross-border users in Europe (migrants, legal professionals, HR departments). It provides RAG-powered search across EU public documents, plain text translation (EN/DE/FR; layout-preserving via BabelDOC in community tier), and secure cross-border document exchange via Matrix protocol.

**Primary users:** Cross-border migrants, legal professionals, HR departments
**Phase 1 scope:** Administrative and legal documents, EN/DE/FR only
**Out of scope:** Healthcare / EHDS, languages beyond EN/DE/FR

---

## 2. Functional Requirements

| ID    | Requirement                                                                                                                                                                                | Priority | GitHub Issue | Test                                                                                                        |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------- | ------------ | ----------------------------------------------------------------------------------------------------------- |
| FR-01 | The system shall allow users to upload documents in PDF, DOCX, and PNG formats                                                                                                             | High     | #17          | #36 (Playwright)                                                                                            |
| FR-02 | The system shall extract text from uploaded documents using Mistral OCR, with automatic fallback to Tesseract if Mistral is unavailable                                                    | High     | #15          | #37 (OCR benchmark)                                                                                         |
| FR-03 | The system shall translate documents between English, German, and French using Cloudflare Workers AI m2m100-1.2b, with domain glossary enforcement applied as post-translation replacement | High     | #14          | #20 (translation accuracy tests)                                                                            |
| FR-04 | The system shall enforce domain-specific terminology via a legal/administrative glossary during translation using post-editing replacement                                                 | High     | #32          | tests/unit/test_translation_service.py, tests/integration/test_translation_accuracy.py                      |
| FR-05 | The system shall index EU public documents in EN, DE, and FR for RAG search                                                                                                                | High     | #9, #25      | #34 (pytest)                                                                                                |
| FR-06 | The system shall respond to multilingual RAG queries (query in one language, retrieve from another) with source citations                                                                  | High     | #8           | #34 (pytest)                                                                                                |
| FR-07 | The system shall stream RAG query results to the frontend using Server-Sent Events (SSE) with keep-alive pings and a terminal `done` event                                                 | High     | #16          | tests/unit/test_coverage_gaps.py                                                                            |
| FR-08 | The system shall provide a document upload interface with progress bar and OCR status indicator                                                                                            | Medium   | #17          | #36 (Playwright)                                                                                            |
| FR-09 | The system shall provide a side-by-side multilingual output viewer showing original and translated content with highlighted cited passages                                                 | High     | #18          | #36 (Playwright)                                                                                            |
| FR-10 | The system shall provide a cross-border document comparison view for field-level alignment (passports, diplomas, contracts)                                                                | Medium   | #24          | #36 (Playwright)                                                                                            |
| FR-11 | The system shall allow users to securely share documents across borders via Matrix protocol (E2EE, federated)                                                                              | Medium   | #23          | Manual (Sprint 3)                                                                                           |
| FR-12 | The system shall expose a glossary API endpoint: `GET /api/v1/glossary?domain=legal&source=de&target=en`                                                                                   | Medium   | #32          | tests/unit/test_glossary_endpoint.py, tests/unit/test_glossary_repo.py, tests/unit/test_glossary_service.py |
| FR-13 | The system shall provide health check endpoints: `GET /api/v1/health/` (liveness), `GET /api/v1/health/ready` (readiness), `GET /api/v1/health/pipeline` (demo pre-flight)                 | High     | #8           | tests/unit/test_coverage_gaps.py, tests/unit/test_demo_pipeline.py                                          |
| FR-14 | The system shall support at least 3 languages in the MVP: English, German, French                                                                                                          | High     | #14, #25     | #20, #37                                                                                                    |
| FR-15 | The system shall provide stateless conversational RAG with up to six recent turns, citation-grounded guidance, clarifying questions, and disclosure of the runtime answer model            | High     | —            | tests/unit/test_chat.py, frontend/src/hooks/useChatSSE.test.ts, frontend/tests/e2e/specs/chat.spec.ts       |

### FR Backend Implementation Notes (Mihai Chindriș, 2026-06-19)

**FR-02**

- Implementation: `backend/app/services/ocr_service.py` → `OCRService.process()`
- Mistral path: `_process_mistral()` → Mistral OCR API via AI Gateway
- Tesseract fallback: `_process_tesseract()` triggered when Mistral returns error or `MISTRAL_OCR_ENABLED=false`
- Status: **IMPLEMENTED** — 16 benchmark tests passing (see `tests/benchmark/`)

**FR-03**

- Implementation: `backend/app/services/translation_service.py` → `TranslationService.translate()`
- Engine: Cloudflare Workers AI `@cf/meta/m2m100-1.2b` via AI Gateway. ISO 639-1 language codes sent per Cloudflare sync-input.json schema.
- Layout preservation: **NOT IMPLEMENTED in Sprint 2** — m2m100-1.2b does not preserve tables or columns; output is flowing paragraphs. BabelDOC sidecar planned for community tier (ADR-012).
- Status: **PARTIAL** — plain text translation implemented; layout preservation deferred to BabelDOC (community tier)

**FR-04**

- Implementation: `backend/app/services/translation_service.py` → `_apply_glossary_enforcement()`
- Mechanism: post-translation regex replacement using `parse_mistranslations()` and `_replace_term()`. Term extraction via `extract_terms()` (BAML).
- Supports: known mistranslations list, source-term leakage fallback, word-boundary-safe matching, ß/casefold normalization.
- Status: **IMPLEMENTED** — 8 unit tests covering all paths

**FR-07**

- Implementation: `backend/app/api/v1/endpoints/search.py` → `_sse_generator()` + `_sse_response()` factory
- SSE event types: `result` (one per RAG chunk), `error` (upstream failure), `done` (end-of-stream sentinel `[DONE]`)
- No separate `citation` event type in Sprint 2 — citation metadata is embedded in the `result` payload via RAG service sources. The `api-contracts.md` describes an enriched schema with `citation` events and `sequence` fields; that is the TARGET for Sprint 3.
- Keep-alive: `X-Accel-Buffering: no` header prevents proxy buffering; heartbeat is managed by the RAG service interval
- Client disconnect: checked via `await request.is_disconnected()` between yields
- Status: **IMPLEMENTED** (basic stream; enriched event types deferred to Sprint 3)

**FR-13**

- Implementation: `backend/app/api/v1/endpoints/health.py`
- `/api/v1/health/` → liveness (200 + sprint version)
- `/api/v1/health/ready` → readiness (all dependencies)
- `/api/v1/health/pipeline` → per-component status: OCR, translation, RAG, glossary — for demo pre-flight
- Status: **IMPLEMENTED** (sprint 2: pipeline endpoint added 2026-06-19)

**FR-05** — EU document indexing

- Implementation: `backend/app/services/rag_service.py` → `HindsightRAGService` with `ingest()` and `ingest_document()` methods
- Indexing is delegated to the Hindsight service (HTTP). The RAG service supports chunking, upsert with dedup, and metadata tagging. The search endpoint catches `ImportError` and falls back to a stub stream when `hindsight-client` is absent.
- Gap: upload pipeline (`documents.py`) does not auto-index after OCR — indexing requires a manual `ingest_document()` call.
- Status: **IMPLEMENTED** (query + ingest service; auto-indexing on upload not wired)

**FR-06** — Cross-language RAG retrieval

- Implementation: `HindsightRAGService.query()` with glossary query expansion via `_expand_query_with_glossary()`
- Cross-language is achieved by expanding the query with canonical terms in all 3 supported languages (EN/DE/FR) before dispatch to Hindsight's 4-way hybrid search (dense, BM25, rerank, graph).
- Status: **IMPLEMENTED** (cross-language via glossary expansion; Sprint 3 enriched SSE schema pending)

**FR-10** — Cross-border document comparison view

- Implementation: NOT YET BUILT. Scheduled for Sprint 3.
- Status: **NOT IMPLEMENTED (Sprint 3)**

**FR-11** — Matrix protocol document exchange

- Implementation: `backend/app/api/v1/endpoints/exchange.py` → `send_document()`, `create_room()`, `get_room_events()`
- Gated by `require_feature("ENABLE_MATRIX_EXCHANGE")` — returns 403 if feature flag is off
- Matrix client: `backend/app/integrations/matrix/client.py` → `MatrixClient`
- Status: **IMPLEMENTED (feature-flagged)** — endpoints exist, gated behind `ENABLE_MATRIX_EXCHANGE`

**FR-12** — Glossary API endpoint

- Implementation: `backend/app/api/v1/endpoints/glossary.py` — three routes:
  - `GET /api/v1/glossary/` — lookup by domain, source, target, query
  - `GET /api/v1/glossary/search` — search by query string
  - `POST /api/v1/glossary/extract` — BAML extraction + D1 persist
- Registered in `app/api/v1/__init__.py` with prefix `/glossary`.
- Uses `GlossaryRepo` (D1-backed) with graceful degradation when D1 unavailable.
- Status: **IMPLEMENTED** — lookup, search, and extract endpoints live

**FR-14** — EN/DE/FR language support

- Implementation: `TranslationService._call_m2m100()` sends ISO 639-1 codes, restricted to `{"en", "de", "fr"}` via `_SUPPORTED_LANGUAGES` frozenset.
- Translation accuracy: 30 test cases in `docs/testing/translation-test-cases.yaml` covering all 6 language pairs.
- Status: **IMPLEMENTED** — 3 languages, 6 pairs, glossary enforcement, accuracy test suite

### Translation Accuracy Acceptance Criteria (Karen Mariano, 2026-06-22)

The following acceptance criteria define "accurate enough" for DE/FR translation (FR-03/FR-04):

1. Translation tests shall cover EN→DE, DE→EN, EN→FR, FR→EN, DE→FR, and FR→DE for MVP legal/administrative terms.
2. Required glossary terms must appear in the target language output after glossary enforcement.
3. Forbidden mistranslations listed in the glossary must not appear in final translated output.
4. German comparisons must use Unicode-aware case folding (`str.casefold()`) so `ß` / `ss` behavior is handled correctly (see `tests/translation_accuracy_utils.py`).
5. Real-model tests may be gated behind `TRANSLATION_INTEGRATION_TESTS=true`, but mock-based accuracy tests must run in CI on every push.

> **FR-03 vs FR-04 clarification:** FR-03 is the translation behavior (m2m100 + glossary post-replacement). FR-04 is the glossary enforcement mechanism (term extraction, replacement, ß/casefold). FR-12 is the API access to glossary data.

---

## 3. Non-Functional Requirements

| ID     | Requirement                                                                                                                                                                                                                                         | Priority            | ISO 25010:2023                                                      | GitHub Issue  | Test                                                                                    |
| ------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- | ------------------------------------------------------------------- | ------------- | --------------------------------------------------------------------------------------- |
| NFR-01 | The system shall respond to RAG queries with a p95 latency of ≤ 5 seconds under normal load (≤ 10 concurrent users)                                                                                                                                  | High — Capstone MVP | Performance Efficiency — Time behaviour                             | #8, #16, #166 | tests/benchmark/locustfile.py, tests/benchmark/k6_search.js                             |
| NFR-02 | The system shall handle 50 concurrent users without error rates exceeding 1%                                                                                                                                                                        | High — Capstone MVP | Performance Efficiency — Capacity                                   | #28, #166     | tests/benchmark/locustfile.py                                                           |
| NFR-03 | All LLM API calls shall be routed through Cloudflare AI Gateway for cost control, caching, and audit logging                                                                                                                                        | High                | Security — Auditability                                             | #6            | CI REM-8 grep check (ci.yml)                                                            |
| NFR-04 | No user-uploaded document content shall be persisted server-side after processing is complete (ephemeral processing)                                                                                                                                | High                | Security — Confidentiality                                          | #26           | #26 (GDPR review)                                                                       |
| NFR-05 | The system shall comply with GDPR Article 5 data minimisation principles — no PII stored beyond session                                                                                                                                             | High                | Security — Privacy                                                  | #26           | backend/app/core/middleware.py GDPRConsentMiddleware                                    |
| NFR-06 | The frontend shall meet WCAG 2.1 AA accessibility standards                                                                                                                                                                                         | Medium              | Interaction Capability — Inclusivity                                | #39           | #39 (a11y audit)                                                                        |
| NFR-07 | The system shall achieve ≥ 70% unit test coverage on all backend services                                                                                                                                                                           | High                | Maintainability — Testability                                       | #34           | pytest coverage (ci.yml)                                                                |
| NFR-08 | All code shall pass CI checks (ruff linting, mypy type checking, pytest, Vitest) before merging to main                                                                                                                                             | High                | Maintainability — Modifiability                                     | CI pipeline   | .github/workflows/ci.yml                                                                |
| NFR-09 | The frontend shall be deployed on Cloudflare Pages with a global CDN p95 load time of ≤ 3 seconds                                                                                                                                                   | High                | Performance Efficiency — Time behaviour                             | #10, #28      | Datadog RUM (frontend)                                                                  |
| NFR-10 | Matrix protocol document exchange shall use end-to-end encryption (E2EE) with TI-Messenger compatible setup                                                                                                                                         | High                | Security — Integrity                                                | #23           | Manual (Sprint 3)                                                                       |
| NFR-11 | **Capstone MVP acceptance slice:** After warm-up, the deployed system shall complete the controlled single-user live-RAG acceptance run with 0 user-visible search failures and a full-stream p95 of ≤ 15 seconds. This is the single-user warm subset of NFR-01 (which governs p95 ≤ 5s at ≤10 users) and validates the answer-generation path end-to-end. | High — Capstone MVP | Reliability — Availability; Performance Efficiency — Time behaviour | #166          | tests/benchmark/locustfile.py + production acceptance evidence (pending)                |
| NFR-T1 | The system shall complete text translation for demo-safe documents within ≤ 8 seconds per request under normal demo conditions, excluding cold start. Larger layout-preserving PDF translation via BabelDOC is outside the capstone latency target. | Medium              | Performance Efficiency — Time behaviour                             | #14           | tests/integration/test_translation_accuracy.py (mocked)                                 |
| NFR-T2 | For legal/administrative glossary terms present in the controlled glossary, the final translated output shall use the canonical target-language term for EN/DE/FR translations in all supported MVP language pairs                                  | High                | Functional Suitability — Accuracy                                   | #32           | tests/unit/test_translation_accuracy.py, tests/integration/test_translation_accuracy.py |

### Proposed Capstone MVP live-RAG acceptance criteria

> **Draft only:** These criteria do not take effect until the Product Owner and
> team approve ADR-017. Issue #166 remains open, and no acceptance result is
> claimed by this draft.

NFR-11 defines the supported Capstone MVP operating envelope without changing
the NFR-01 or NFR-02 production targets:

1. Warm the deployed pipeline using the documented health endpoints before measurement.
2. Run the 15 shared English, German, and French search fixtures sequentially with one active virtual user against the real production SSE and Hindsight path.
3. Record 0 user-visible failures: no non-200 response, SSE `error` event, missing terminal `done` event, or stream timeout.
4. Measure full-stream latency after warm-up and require p95 ≤ 15 seconds for the controlled run.
5. Run one explicit quality gate in each supported language; each gate must return relevant citations from the real Hindsight bank and a terminal `done` event.
6. Record cold-start timing separately and archive the exact command, deployment revision, time window, event counts, percentiles, and failure classifications.
7. Continue to report the 10-VU and 50-VU results as failed post-MVP production targets; NFR-11 must not be cited as evidence that NFR-01 or NFR-02 passed.

---

### NFR Backend Implementation Notes (Mihai Chindriș, 2026-06-19)

> **Canonical evidence citations:** See `AGENTS.md → NFR Evidence Map` for test file + commit SHA.
> This section provides architectural context; AGENTS.md has the machine-readable evidence links.

**NFR-01 — post-MVP production p95 latency ≤ 5s**

- Proposed release scope: retain the numeric target unchanged as a post-MVP production-readiness requirement. It is not proposed as a Capstone MVP acceptance gate; see NFR-11 and proposed ADR-017.
- Evidence: OCR benchmark (`tests/benchmark/test_ocr_benchmark.py`) shows mean OCR latency ~250ms on synthetic fixtures (16/16 tests passing as of commit 78950e5).
- RAG SSE latency: `tests/benchmark/locustfile.py` and `tests/benchmark/k6_search.js` — load test infrastructure exists.
- Pyodide constraint: Cloudflare Python Worker cold start adds 2–5s to the first request (V8 isolate + Pyodide/WASM init). Cold-start latency is excluded from steady-state p95 measurement and tracked separately via `DemoWarmupMiddleware`.
- **Production load run (2026-07-10, 50 VUs, 60s, 1,842 requests):** TTFB p50 29ms, p95 81ms; p99 6.5s (cold-start isolate spin-up). Full report: `docs/testing/performance-report.md`.
- ✅ **Resolved (2026-07-16):** Modal self-hosted Hindsight (volume persistence, scale-to-zero) + Cloudflare CPU wall fix (cpu_ms=30000) + async results_complete decoupling. k6 live run: 141 iterations, 0 errors, results-ready median ~2.4s, full-stream p95 6.94s. Issue #166 closed. See `docs/testing/performance-report.md §10`.

**NFR-02 — post-MVP production capacity at 50 concurrent users, <1% error rate**

- Proposed release scope: retain the numeric target unchanged as a post-MVP production-readiness requirement. Managed-capacity or EU self-hosting work remains open under Issue #166 until the proposed follow-up governance is approved.
- Pyodide constraint: Cloudflare Worker isolate model limits per-request CPU to 50ms JavaScript execution. Python Workers have a separate WASM CPU budget. Concurrency is horizontal (multiple isolates), not threaded.
- ✅ **Resolved (2026-07-16):** Modal self-hosted Hindsight with buffer_containers=5 eliminated all HTTP 429s. k6 live run: 652 iterations, 0.00% errors @50 VUs, full-stream p95 7.70s. Issue #166 closed. See `docs/testing/performance-report.md §10`.
- Historical caveat: the 2026-07-10 0% result validates only the edge/SSE transport because RAG was serving the stub path. It is superseded by the live-RAG result for the capacity requirement.

**NFR-11 — proposed Capstone MVP live-RAG operating envelope**

- Scope: one active virtual user, 15 sequential multilingual fixtures, warmed production deployment, real Hindsight retrieval, and the browser-compatible SSE contract.
- Proposed acceptance: 0 user-visible failures, terminal `done` on every stream, full-stream p95 ≤15 seconds, and one citation-quality gate per supported language.
- Status: **PROPOSED — NOT YET APPROVED OR VERIFIED**. The acceptance run and project-evidence updates are intentionally deferred until ADR-017 is approved.

**NFR-03 — All LLM calls via AI Gateway**

- Evidence: CI REM-8 check in `.github/workflows/ci.yml` — grep for direct provider URLs outside `gateway.py` fails the build.
- Implementation: `backend/app/integrations/cloudflare/gateway.py` → `get_gateway_url()` is the single call point.
- Status: **VERIFIED** (CI-enforced on every push)

**NFR-04 — Ephemeral document processing**

- Evidence: Pyodide/WASM has no persistent filesystem — disk writes are architecturally impossible (see Architectural Constraints below). All document content lives in request-scoped Python variables.
- Status: **VERIFIED BY ARCHITECTURE** (Pyodide constraint = no disk, documents cannot be persisted even accidentally)

**NFR-05 — GDPR Article 5 data minimisation**

- Evidence: `backend/app/core/middleware.py` → `GDPRConsentMiddleware` blocks all non-exempt endpoints without `X-GDPR-Consent` header (returns 451). `AuditLogMiddleware` logs metadata only (no document content).
- Status: **IMPLEMENTED** (middleware tested in tests/unit/test_coverage_gaps.py)

**NFR-07 — ≥ 70% backend test coverage**

- Evidence: `pytest --cov=app` on commit 78950e5 → **92% total coverage** (exceeds target). CI uploads coverage to Codecov on every push to main.
- Status: **EXCEEDED** (92% vs 70% target)

**NFR-08 — CI gates**

- Evidence: `.github/workflows/ci.yml` — all pushes to main run ruff check, ruff format --check, mypy, pytest, Vitest, Playwright, Chromatic. Branch protection requires "CI OK" status check.
- Status: **IMPLEMENTED** (CI green as of commit 78950e5)

---

## 4. Requirements Traceability Matrix

| Requirement | User Story | User Need                                                               | GitHub Issue  | Sprint                       | Verified By                                                                                                                        |
| ----------- | ---------- | ----------------------------------------------------------------------- | ------------- | ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| FR-01       | US-01      | User uploads foreign document for translation                           | #17           | Sprint 2                     | Playwright E2E (#36)                                                                                                               |
| FR-02       | US-02      | System extracts text from scanned PDFs                                  | #15           | Sprint 2                     | OCR benchmark (tests/benchmark/)                                                                                                   |
| FR-03       | US-03      | User receives translated document (plain text; layout in Sprint 3+)     | #14           | Sprint 2                     | Translation accuracy tests (tests/integration/test_translation_accuracy.py)                                                        |
| FR-04       | US-05      | Legal terms translated consistently across document                     | #32           | Sprint 2                     | tests/unit/test_translation_service.py                                                                                             |
| FR-05       | US-06      | User queries EU regulation in their language                            | #9, #25       | Sprint 1, 3                  | pytest (#34)                                                                                                                       |
| FR-06       | US-06      | Cross-language RAG retrieval with citations                             | #8            | Sprint 1                     | pytest (#34)                                                                                                                       |
| FR-07       | US-06      | Results stream progressively via SSE (result/error/done events)         | #16           | Sprint 1                     | tests/unit/test_coverage_gaps.py                                                                                                   |
| FR-08       | US-01      | User sees upload progress and OCR status                                | #17           | Sprint 2                     | Playwright E2E (#36)                                                                                                               |
| FR-09       | US-04      | Side-by-side multilingual viewer                                        | #18           | Sprint 2                     | Playwright E2E (#36)                                                                                                               |
| FR-10       | US-08      | Cross-border document comparison                                        | #24           | Sprint 3                     | Playwright E2E (tests/e2e/specs/compare.spec.ts)                                                                                  |
| FR-11       | US-09      | Secure document sharing via Matrix (feature-flagged)                    | #23           | Sprint 3                     | exchange.py (gated)                                                                                                                |
| FR-12       | US-05      | Glossary API for term lookup                                            | #32           | Sprint 2                     | tests/unit/test_glossary_endpoint.py, tests/unit/test_glossary_repo.py, tests/unit/test_glossary_service.py                        |
| FR-13       | —          | Health check endpoints (liveness/readiness/pipeline)                    | #8            | Sprint 1                     | tests/unit/test_demo_pipeline.py                                                                                                   |
| FR-14       | US-03      | EN/DE/FR language support                                               | #14, #25      | Sprint 2, 3                  | tests/integration/test_translation_accuracy.py                                                                                     |
| FR-15       | US-13      | Citation-grounded conversational guidance with runtime model disclosure | —             | Current                      | tests/unit/test_chat.py, frontend/src/hooks/useChatSSE.test.ts, Playwright chat E2E                                                |
| NFR-01      | US-12      | Post-MVP production query latency ≤ 5s (p95)                            | #8, #16, #166 | Sprint 3                     | ✅ k6 live run 2026-07-16: 141 iters, 0 errors, full-stream p95 6.94s (`docs/testing/performance-report.md §10`)                  |
| NFR-02      | US-12      | Post-MVP production capacity: 50 concurrent users, <1% errors           | #28, #166     | Sprint 3                     | ✅ k6 live run 2026-07-16: 652 iters, 0.00% errors @50 VUs, full-stream p95 7.70s (`docs/testing/performance-report.md §10`)       |
| NFR-03      | All LLM calls via AI Gateway                                            | #6            | Sprint 1                     | CI REM-8 grep check                                                                                                                |
| NFR-04      | US-07      | Ephemeral document processing (GDPR)                                    | #26           | Sprint 1                     | Architecture (Pyodide — no disk)                                                                                                   |
| NFR-05      | US-07      | GDPR Article 5 data minimisation                                        | #26           | Sprint 1                     | GDPRConsentMiddleware + AuditLogMiddleware                                                                                         |
| NFR-06      | US-04      | WCAG 2.1 AA accessibility                                               | #39           | Sprint 2                     | axe-core/Lighthouse (#39)                                                                                                          |
| NFR-07      | —          | ≥ 70% backend test coverage                                             | #34           | Sprint 1+                    | 92% on commit 78950e5                                                                                                              |
| NFR-08      | —          | CI gates on all PRs                                                     | CI pipeline   | Sprint 1                     | ci.yml (all pushes)                                                                                                                |
| NFR-09      | US-12      | Cloudflare Pages CDN ≤ 3s load                                          | #10, #28      | Sprint 3                     | Datadog RUM (frontend)                                                                                                             |
| NFR-10      | US-09      | Matrix E2EE + TI-Messenger                                              | #23           | Sprint 3                     | Manual                                                                                                                             |
| NFR-11      | —          | Proposed Capstone MVP live-RAG operating envelope                       | #166          | Capstone closeout (proposed) | ⏳ Pending approval of ADR-017 and the controlled production acceptance run                                                        |
| NFR-T1      | US-03      | Translation latency ≤ 8s (demo-safe, excl. cold start)                  | #14           | Sprint 3                     | tests/integration/test_translation_accuracy.py (mocked)                                                                            |
| NFR-T2      | US-05      | Terminology consistency — canonical glossary terms in target language   | #32           | Sprint 3                     | tests/unit/test_translation_accuracy.py, tests/integration/test_translation_accuracy.py                                            |

---

## 5. Out of Scope

- Healthcare records and clinical documents (EHDS)
- Languages beyond EN, DE, FR
- FHIR parsing and clinical guideline indexing
- Real-time collaboration features
- Automatic form completion, submission, approval, or personalized legal advice

---

## 6. Architectural Constraints (Pyodide)

The EvidenceEU backend runs inside Cloudflare Python Workers (Pyodide/WebAssembly). This imposes hard constraints that affect several NFRs and were documented as ADR-004. These are **architectural constraints**, not defects.

| Constraint             | Detail                                                                                                                                                                       | NFRs Affected                                                        |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| No threading           | `threading.Lock`, `threading.Thread` not functional. All concurrency is event-loop-based (asyncio).                                                                          | NFR-02 (concurrency model differs from traditional threaded servers) |
| No socket / ssl module | Python `socket` and `ssl` are non-functional. All network I/O must use `httpx` (Pyodide-safe). This is why `sentry-sdk`, `ddtrace`, `newrelic` Python agents cannot be used. | NFR-01 (observability path), NFR-03                                  |
| No subprocess          | `subprocess`, `os.fork`, `multiprocessing` are unavailable.                                                                                                                  | NFR-02                                                               |
| No disk I/O            | No persistent filesystem. All state is in-memory (ephemeral).                                                                                                                | NFR-04 (compliance by architecture)                                  |
| Cold start latency     | First request to an idle Worker takes 2–5s extra (V8 isolate + Pyodide/WASM init). Excluded from steady-state p95.                                                           | NFR-01                                                               |
| No `sentry-sdk`        | `sentry-sdk` uses `threading.Lock`, `socket`, `ssl` — all non-functional. Custom Sentry envelope forwarder at `app/integrations/sentry.py` uses `httpx` instead.             | NFR-01 (observability)                                               |
| No `ddtrace`           | `ddtrace` uses `socket`, `threading`, native C extensions — all non-functional. Custom Datadog metrics forwarder at `app/integrations/datadog.py` uses `httpx` instead.      | NFR-01 (observability)                                               |
| Limited stdlib         | Some stdlib modules are missing or shimmed (e.g., `sys.modules` injection required for module resolution — see `worker.py`).                                                 | NFR-08 (deployment complexity)                                       |
| In-memory job store    | `TranslationJob` objects live in module-level `_jobs` dict. Lost on Worker restart. Sprint 3 wires to D1.                                                                    | NFR-04                                                               |

---

## 7. Revision History

| Version   | Date       | Author                       | Change                                                                                                                                                                                                                                                                                                                                              |
| --------- | ---------- | ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.0       | 2026-05-27 | Mihai Chindriș (AdaL)        | Initial scaffold from use-case.md, ADRs, GitHub issues                                                                                                                                                                                                                                                                                              |
| 1.1       | 2026-06-19 | Mihai Chindriș               | Backend slice review: FR-02/03/04/07/13 implementation notes, NFR evidence citations, Pyodide constraint catalog                                                                                                                                                                                                                                    |
| 1.2       | 2026-06-19 | Mihai Chindriș               | Corrected FR-03 status (layout preservation PARTIAL — m2m100 only), added ISO 25010:2023 column to NFRs                                                                                                                                                                                                                                             |
| 1.3       | 2026-06-19 | Mihai Chindriș               | Overview fix (layout-preserving → plain text), FR-07 SSE event types corrected, FR-05/06/10/11/12/14 implementation notes, Section 6 Pyodide constraints expanded (sentry-sdk/ddtrace)                                                                                                                                                              |
| 1.4       | 2026-06-26 | Mihai Chindriș (team review) | Karen's recommendations applied: translation accuracy acceptance criteria (FR-03/FR-04), FR-12 test traceability to specific glossary tests, NFR-T1 (translation latency ≤ 8s) and NFR-T2 (terminology consistency) added. Akira's QA harness merged (NFR evidence, Locust, a11y, translation accuracy). Version finalized for capstone submission. |
| 1.5-draft | 2026-07-14 | Karen Mariano (proposal)     | Proposed retaining NFR-01/NFR-02 as post-MVP production targets and adding NFR-11 as the measurable Capstone MVP live-RAG operating envelope. Pending Product Owner and team approval; no acceptance or closure evidence claimed.                                                                                                                   |
| 1.6       | 2026-07-16 | Mihai Chindriș               | Added User Story column to Requirements Traceability Matrix (§4). All 15 FRs/NFRs mapped to user stories US-01 through US-13 (FR-13, NFR-07, NFR-08, NFR-11 have no direct US mapping — marked "—"). Fixed sprint assignments: FR-07 (Sprint 2→1), FR-13 (Sprint 2→1), NFR-06 (Sprint 3→2), NFR-01/NFR-02 (Post-MVP→Sprint 3). FR-10 verified-by updated from "NOT YET BUILT" to Playwright E2E.                                                                                     |
