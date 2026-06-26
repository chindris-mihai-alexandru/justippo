# EvidenceEU — Final Design & Testing Document

**Version:** 2.1  
**Date:** 2026-06-16  
**Author:** Mihai Chindriș  
**Contributors:** Karen Mariano (Translation/UX/DE Testing), Ahmed Hassan (Frontend), Akira Dheena (QA/Docs)  
**Program:** MSSE Capstone, Quantic School of Business and Technology  
**Repository:** [chindris-mihai-alexandru/evidence-eu](https://github.com/chindris-mihai-alexandru/evidence-eu)  
**Status:** Sprint 3 — Pending final updates (Security review, Sprint 3 sections, demo artifacts)

---

## 1. Executive Summary

EvidenceEU is a multilingual document intelligence platform designed for cross-border document users in Europe — migrants, legal professionals, and HR departments. The system provides RAG-powered search across EU public documents, layout-preserving translation (EN/DE/FR), and secure cross-border document exchange via Matrix protocol.

The platform is deployed as an edge-native stack on Cloudflare Workers (Python backend via Pyodide, TypeScript proxy), with a React/Next.js frontend, Storybook-driven UI testing via Chromatic, and a comprehensive CI/CD pipeline via GitHub Actions. All design decisions are recorded in 11 Architecture Decision Records (ADRs), and all test evidence is maintained in dedicated reports under `docs/testing/`.

**Key metrics at Sprint 2 close:**
- Backend test coverage: **99%** (299 tests, 0 regressions)
- Frontend unit tests: **27/27 passing**
- Storybook a11y + interaction tests: **33/33 passing** (WCAG 2.1 AA)
- Performance baseline: Locust + k6 SSE endpoint suite (15 queries, 4 categories)
- Translation accuracy: 30 parametrized integration tests (8 check functions, real m2m100 suite gated)
- OCR benchmark: 3-way comparison (Mistral/Tesseract/Reducto) validated

---

## 2. Architecture Overview

### 2.1 System Architecture

The system follows a stateless, ephemeral processing model with no document persistence (NFR-04). All user-uploaded content is processed in-memory and discarded after response delivery.

```
Browser
  │
  ▼
Cloudflare Pages          (Next.js 14 frontend — Storybook + Chromatic)
  │  /api/v1/*
  ▼
Proxy Worker              (TypeScript; D1 metadata binding; service-binding routing)
  │  Service Binding: BACKEND
  ▼
API Worker                (Python WorkerEntrypoint via Pyodide; bridges CF bindings → FastAPI)
  │
  ▼
FastAPI Application       (GDPRConsentMiddleware → routers → services → AI Gateway)
  │
  ├──→ Cloudflare AI Gateway  (LLM proxy: cost control, caching, audit)
  ├──→ Vectorize / Hindsight  (4-way hybrid RAG)
  ├──→ D1 (SQLite)            (Glossary, metadata)
  └──→ Mistral OCR / Tesseract (Document extraction)
```

### 2.2 Key Design Principles

| Principle | Implementation | ADR |
|-----------|---------------|-----|
| Edge-native | All compute on Cloudflare Workers (no origin server) | ADR-004 |
| Ephemeral processing | No disk writes, in-memory only | NFR-04 |
| GDPR-first | Consent middleware, 451 responses, no PII storage | NFR-05 |
| DRY testing | YAML-driven parametrized tests, shared fixtures | ADR-011 |
| Open-core licensing | AGPL-3.0 backend/worker, MIT frontend | ADR-008 |
| Type-safe LLM | BAML for structured LLM generation | ADR-010 |

### 2.3 Deployed Endpoints

| Method | Path | Status | SRS Reference |
|--------|------|--------|---------------|
| `GET` | `/api/v1/health` | ✅ Live | NFR-01, NFR-02 |
| `POST` | `/api/v1/documents/` | ✅ Live | FR-01, FR-02, NFR-04 |
| `GET` | `/api/v1/search/` | ✅ Live (SSE streaming) | FR-05, FR-06, FR-07, NFR-01 |
| `POST` | `/api/v1/translate/` | ✅ Live | FR-03, FR-04 |
| `GET` | `/api/v1/exchange/` | ✅ Live | FR-11 |

**Live URLs:**
- Backend: `https://evidence-eu-api.mc146.workers.dev`
- Proxy: `https://evidence-eu-worker.mc146.workers.dev`

---

## 3. ADR Summary Table

All Architecture Decision Records are maintained in `docs/adr/` and follow the Nygard format (Context → Decision → Consequences).

| ADR | Title | Status | Key Decision |
|-----|-------|--------|-------------|
| ADR-001 | RAG Vector Database Strategy | Accepted | ChromaDB (dev) / Cloudflare Vectorize (prod) via `VectorStoreClient` interface |
| ADR-002 | Document Translation — BabelDOC | Accepted (⚠️ license review) | BabelDOC with DocLayout-YOLO for layout-preserving translation |
| ADR-003 | Matrix Protocol | Accepted (Sprint 3) | TI-Messenger compatible E2EE document exchange |
| ADR-004 | Cloudflare Infrastructure | Accepted | Workers + Pages + AI Gateway + D1 + Vectorize |
| ADR-005 | Glossary & Terminology | Accepted | D1-backed glossary with domain/language/term schema |
| ADR-006 | PDF Extraction License | Implemented | PyMuPDF (AGPL) → pypdfium2 (Apache-2.0) |
| ADR-007 | Memory/RAG Layer — Hindsight | Accepted | 4-way hybrid: Dense + BM25 + Rerank + Graph |
| ADR-008 | Licensing Strategy | Accepted | AGPL-3.0 open core with dual licensing (MIT frontend) |
| ADR-009 | Reducto vs In-House OCR | Accepted | Reducto for public corpus only; Mistral+Tesseract for user docs |
| ADR-010 | BAML LLM Interface | Accepted | Type-safe structured generation with compile-time validation |
| ADR-011 | UI Testing Strategy | Accepted | Storybook + Chromatic + Vitest boundary |

---

## 4. Testing Strategy & Results

### 4.1 Testing Philosophy

The project follows a **pyramid testing strategy** with automated enforcement at every level:

| Level | Framework | Scope | Count |
|-------|-----------|-------|-------|
| **E2E** | Playwright | Full page journeys, real API, cross-browser | Sprint 3 |
| **Component** | Storybook 8.6 + Chromatic | Isolated components, a11y enforcement (axe-core), every PR | 33 tests |
| **Integration** | pytest | Translation accuracy, API contract | 21 tests |
| **Unit** | pytest + Vitest | Functions, services, API client | 299 backend + 27 frontend |

### 4.2 Backend Test Suite

| Category | Tests | Coverage | Report |
|----------|-------|----------|--------|
| Unit tests (pytest) | 299 passed, 3 skipped | 99% | `coverage.xml` (CI artifact) |
| Translation accuracy | 21/21 passed | Targeted | [`docs/testing/translation-test-cases.yaml`](testing/translation-test-cases.yaml) |
| OCR benchmark | 10 tests (5 mocked + 3 live Mistral + 2 live Reducto) | N/A | [`docs/testing/ocr-benchmark.md`](testing/ocr-benchmark.md) |
| Performance (Locust + k6) | Baseline established | N/A | [`docs/testing/performance-report.md`](testing/performance-report.md) |

**CI enforcement:**
- Ruff lint (zero warnings)
- REM-8 security grep (blocks direct LLM URLs)
- pytest with 70% coverage floor
- Codecov integration

### 4.3 Frontend Test Suite

| Category | Tests | Tools | Report |
|----------|-------|-------|--------|
| Unit tests (Vitest) | 27/27 passed | Vitest + React Testing Library | CI artifact |
| Storybook a11y + interaction | 33/33 passed | axe-core 4.12 + @storybook/test-runner | [`docs/testing/a11y-report.md`](testing/a11y-report.md) |
| Visual regression | Automated per-push | Chromatic | Chromatic dashboard |
| E2E (Playwright) | Sprint 3 | Playwright | Deferred |

**WCAG 2.1 AA compliance:**
- All 8 story files enforce `a11y: { test: "error" }`
- Zero suppressed violations
- Color contrast ≥ 4.5:1 verified on all text elements
- See full audit: [`docs/testing/a11y-report.md`](testing/a11y-report.md)

### 4.4 Translation Accuracy Tests

YAML-driven parametrized suite with 7 check functions:

| Category | Test Cases | Language Pairs |
|----------|-----------|----------------|
| Legal Terminology | TC-001–TC-006 | EN→DE, EN→FR, DE→EN |
| Administrative | TC-007–TC-009 | EN→DE, FR→EN |
| Table Formatting | TC-010–TC-012 | EN→DE |
| Compound Words | TC-013–TC-015 | DE→EN |
| False Friends | TC-016–TC-017 | DE→EN |
| Multi-page Consistency | TC-018–TC-019 | EN→DE |
| Glossary Enforcement | TC-020 | EN→DE |

**Check functions:** `terminology`, `completeness`, `structural_preservation`, `consistency`, `numeric_preservation`, `no_forbidden_terms`, `glossary_enforcement`

See: [`docs/testing/translation-test-cases.yaml`](testing/translation-test-cases.yaml)

### 4.5 Performance Testing

Dual-tool approach (DRY: shared `queries.json` fixture):

| Tool | Purpose | Metrics |
|------|---------|---------|
| Locust (Python) | True SSE streaming, TTFB measurement | p50/p95/p99 TTFB, full-stream duration |
| k6 (Go) | High-throughput, threshold assertions | `sse_ttfb_ms`, `sse_full_stream_ms`, `sse_success_rate` |

**Thresholds:**
- TTFB p95 < 2000 ms
- Full stream p95 < 5000 ms
- Success rate > 95%
- HTTP failure rate < 5%

See: [`docs/testing/performance-report.md`](testing/performance-report.md)

### 4.6 OCR Benchmark

3-way comparison validated 2026-06-16:

| Provider | Scope | Results | ADR |
|----------|-------|---------|-----|
| Mistral OCR | User uploads (primary) | 10/10, 250ms mean | ADR-009 |
| Tesseract | User uploads (fallback) | Mocked pass | ADR-009 |
| Reducto | Public EUR-Lex corpus only | 4/4 DE/FR, 4.0 credits | ADR-009 |

See: [`docs/testing/ocr-benchmark.md`](testing/ocr-benchmark.md)

### 4.7 Multilingual RAG Recall

Prompt optimization via AdalFlow LLM-AutoDiff methodology. Seed evaluation dataset covers EN/DE/FR cross-lingual retrieval scenarios.

See: [`docs/testing/multilingual-recall.md`](testing/multilingual-recall.md) and [`docs/testing/prompt-optimization.md`](testing/prompt-optimization.md)

---

### 4.8 Security Testing

EvidenceEU implements a three-layer prompt injection defense (input sanitization → context isolation → audit logging) protecting the RAG pipeline against indirect injection via uploaded PDFs. The security suite comprises **33 tests** (28 unit hardening + 5 adversarial scenario tests) covering EN/DE/FR injection patterns, multi-page late injection (PoisonedRAG vector), and mixed-case evasion. Full threat model, defense architecture, EU AI Act Articles 9–17 compliance mapping, and known limitations are documented in [`docs/testing/ai-safety-posture.md`](testing/ai-safety-posture.md).

---

## 5. Security & GDPR

### 5.1 Data Protection

| Control | Implementation | Verification |
|---------|---------------|--------------|
| Consent gate | `GDPRConsentMiddleware` — 451 on missing consent | `tests/unit/test_middleware.py` |
| Ephemeral processing | No disk writes, in-memory only | NFR-04, architectural enforcement |
| No PII storage | Session-scoped, discarded after response | NFR-05 |
| Query anonymization | SHA-256 hash for log correlation only | `search.py` REM-6 |
| E2EE document exchange | Matrix protocol (Sprint 3) | ADR-003 |

### 5.2 Security Controls

| Control | Mechanism | CI Enforcement |
|---------|-----------|----------------|
| LLM URL restriction | REM-8 grep blocks direct provider URLs | `ci.yml` step `check-llm-urls` |
| AI Gateway routing | All LLM calls via Cloudflare AI Gateway | `app/integrations/cloudflare/gateway.py` |
| Secret management | GitHub Secrets → Cloudflare Workers Secrets | `ci.yml` deploy step |
| Dependency audit | AGPL shield (ADR-008), license-check CI step | `ci.yml` |
| Input validation | File type + size validation before processing | `DocumentUploader.tsx` + backend MIME check |

### 5.3 GDPR Article Compliance

| Article | Requirement | Implementation |
|---------|-------------|----------------|
| Art. 5(1)(c) | Data minimisation | Ephemeral processing, no storage |
| Art. 6(1)(a) | Lawful basis (consent) | GDPR middleware consent gate |
| Art. 7 | Conditions for consent | Frontend consent UI + header propagation |
| Art. 17 | Right to erasure | Nothing to erase — no persistence |
| Art. 25 | Data protection by design | Architecture-level enforcement (NFR-04) |
| Art. 32 | Security of processing | E2EE (Matrix), AI Gateway audit logging |

---

## 6. Known Limitations & Risk Register

### 6.1 Current Limitations

| ID | Limitation | Severity | Mitigation | Owner |
|----|-----------|----------|------------|-------|
| L-01 | RAG stub fallback when Hindsight unavailable | Medium | Graceful fallback to stub SSE stream; real results require Hindsight running | Mihai |
| L-02 | `ß` → `SS` case folding not handled by Python `re.IGNORECASE` | Low | Test cases avoid `ß`; documented constraint | Mihai |
| L-03 | Pyodide cold start ~2-3s on Cloudflare | Medium | Monitor TTFB p99; warm-up pings planned | Mihai |
| L-04 | BabelDOC AGPL transitive dependency | Low | ADR-008 accepted; HTTP boundary isolation (ADR-012) confirmed | Resolved |
| L-05 | Concurrent SSE limit (6 per script instance) | Low | Cloudflare Workers architecture limitation | Mihai |
| L-06 | Real m2m100 translation QA is gated, not default CI | Medium | Mock suite runs by default; real model suite runs with `TRANSLATION_INTEGRATION_TESTS=true` to protect Workers AI quota | Karen |
| L-07 | German/French Tesseract language packs not installed in prod | Low | Docker image update in Sprint 3 | Mihai |
| L-08 | Graph spreading RAG mode not activated | Low | Requires larger entity-relationship corpus | Mihai |
| L-09 | ~~Matrix protocol not yet integrated~~ | ~~Medium~~ | ✅ Integrated (Sprint 3, commits 5cee8d5–b03ca06) | Done |
| L-10 | ~~Frontend E2E tests deferred to Sprint 3~~ | ~~Low~~ | ✅ Playwright specs delivered (4 specs + POM + fixtures) | Done |
| L-11 | Glossary lookup API (FR-12) not implemented — no `/api/v1/glossary` route or D1 `glossaries` table | Medium | Glossary *extraction* exists (`extract_terms()`); lookup API + persistence tracked in open Issue #32 | Karen |

### 6.2 Risk Register

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| BabelDOC AGPL propagates to core | Very Low | High | HTTP boundary isolation (ADR-012); AST test + CI enforce |
| Hindsight API unavailable at demo time | Low | High | Graceful stub fallback in production |
| Cloudflare Students tier not approved | Low | Medium | Free tier sufficient for capstone scope |
| German legal OCR quality insufficient | Medium | Medium | 3-way benchmark; Reducto for public corpus |
| Demo video quality (15-20 min, 4 members) | Low | High | Practice runs; screen recording backup |

---

## 7. Traceability Matrix

### 7.1 Requirements → Implementation → Tests

| SRS ID | Requirement | Implementation | Test Artifact | ADR |
|--------|-------------|----------------|---------------|-----|
| FR-01 | Document upload (PDF/DOCX/PNG) | `endpoints/documents.py` | `tests/unit/test_documents.py` | — |
| FR-02 | Mistral OCR + Tesseract fallback | `services/ocr_service.py` | `tests/benchmark/run_ocr_benchmark.py` | ADR-009 |
| FR-03 | Plain-text m2m100 translation; layout preservation deferred to BabelDOC sidecar | `services/translation_service.py` | `tests/integration/test_translation_accuracy.py`, `docs/testing/translation-qa-domain-review.md` | ADR-002 |
| FR-04 | Domain glossary enforcement | `services/glossary_service.py` | Translation TC-020 | ADR-005 |
| FR-05 | Multilingual RAG indexing | `services/rag_service.py` | `docs/testing/multilingual-recall.md` | ADR-001, ADR-007 |
| FR-06 | Cross-lingual retrieval + citations | `endpoints/search.py` | Performance test suite | ADR-001, ADR-007 |
| FR-07 | SSE streaming results | `endpoints/search.py` | `tests/benchmark/locustfile.py`, `k6_search.js` | — |
| FR-08 | Upload UI + progress | `DocumentUploader.tsx` | Storybook stories + Vitest | ADR-011 |
| FR-09 | Side-by-side viewer | `DocumentViewer.tsx` | Storybook stories | ADR-011 |
| FR-10 | Document comparison view | `DocumentComparison.tsx` | Storybook stories | ADR-011 |
| FR-11 | Matrix secure exchange | `ExchangePanel.tsx` (stub) | Storybook stories | ADR-003 |
| FR-12 | Glossary lookup API (`GET /api/v1/glossary`) | 🟡 Not implemented — no endpoint or D1 `glossaries` table yet | — (tracked in open Issue #32) | ADR-005 |
| FR-13 | Health check endpoint | `endpoints/health.py` | `tests/unit/test_health.py` | ADR-004 |
| FR-14 | 3-language MVP (EN/DE/FR) | All services | Translation test cases (30 TCs) | ADR-002 |
| NFR-01 | p95 latency ≤ 5s | SSE endpoint + AI Gateway | `tests/benchmark/k6_search.js` thresholds | ADR-004 |
| NFR-02 | 50 concurrent users | Workers scaling | `tests/benchmark/locustfile.py` | ADR-004 |
| NFR-03 | All LLM via AI Gateway | `integrations/cloudflare/gateway.py` | REM-8 CI grep | ADR-004 |
| NFR-04 | Ephemeral processing | In-memory architecture | Architectural enforcement | ADR-004 |
| NFR-05 | GDPR data minimisation | `GDPRConsentMiddleware` | `tests/unit/test_middleware.py` | — |
| NFR-06 | WCAG 2.1 AA | Design tokens + component fixes | `docs/testing/a11y-report.md` | ADR-011 |

### 7.2 Sprint Deliverables → Tasks

| Sprint | ClickUp ID | Description | GitHub Issue | Status |
|--------|-----------|-------------|-------------|--------|
| 1 | `869dexb16` | Sprint 1 D&T section | #12 | ✅ Merged into this doc |
| 2 | `869dexb2c` | Translation accuracy QA | #20 | ✅ Complete |
| 2 | `869df866w` | Performance test: /query endpoint | #38 | ✅ Complete |
| 2 | `869df8677` | A11y: Chromatic CI + fix | #39 | ✅ Complete |
| 2 | `869dexb3a` | Final Design & Testing document | #27 | ✅ This document |
| 3 | — | Matrix protocol integration | #23 | 🟡 Planned |
| 3 | — | E2E Playwright tests | #36 | 🟡 Planned |

---

## 8. Licensing

The project follows the **open-core licensing strategy** defined in ADR-008 (Accepted, 2026-06-26):

| Component | License | Notes |
|-----------|---------|-------|
| Backend (`backend/`) | AGPL-3.0 | Copyleft prevents SaaS free-riding |
| Frontend (`frontend/`) | MIT | Enables white-label/OEM embedding |
| Proxy Worker (`worker/`) | AGPL-3.0 | Server-side stack |
| Documentation (`docs/`) | CC-BY-4.0 | Allows reuse with attribution |
| pypdfium2 (PDF extraction) | Apache-2.0 | Replaced AGPL PyMuPDF (ADR-006) |
| BabelDOC (translation sidecar) | AGPL-3.0 | Isolated via HTTP boundary (ADR-012); no propagation |
| Cloudflare Workers SDK | Apache-2.0 / MIT | No conflict |
| React / Next.js | MIT | No conflict |
| Storybook + Chromatic | MIT | No conflict |
| Hindsight (RAG) | Commercial API | No source dependency |
| Mistral OCR | Commercial API | BYOK via AI Gateway |
| Reducto | Commercial API | Public corpus only (ADR-009) |

**HTTP Boundary Isolation (ADR-012):** BabelDOC runs as a separate Docker container (sidecar). Communication is exclusively via HTTP POST. The AGPL does not propagate across network API boundaries per FSF guidance. Enforced by AST test + CI license audit.

---

## 9. Future Work

### 9.1 Sprint 3 (Jun 29 – Jul 12, 2026)

| Item | Owner | Dependency |
|------|-------|-----------|
| Matrix protocol integration | Team | ADR-003 |
| E2E Playwright test suite | Ahmed | Frontend stable |
| Cross-border document viewer | Ahmed | FR-10 |
| Final polish + documentation | All | All Sprint 2 complete |
| 15-20 min recorded demo | All | All features demo-ready |

### 9.2 Deferred Items

| Item | Rationale |
|------|-----------|
| Dark mode + high-contrast theme | WCAG 2.1 AAA aspirational — Sprint 3 stretch goal |
| Multilingual entity extraction (NER) | Enables Graph RAG spreading mode; depends on corpus growth |
| Real-time collaboration (CRDT) | Matrix protocol + Yjs for shared editing — architecture ready |
| Mobile app (Flutter) | Cross-platform reach — outside web capstone scope |
| Production Hindsight deployment | Self-hosted Docker; current stub mode sufficient for demo |

---

## References

| Document | Path |
|----------|------|
| Software Requirements Specification | [`docs/requirements.md`](requirements.md) |
| ADR-012 (HTTP Boundary) | [`docs/adr/ADR-012-babeldoc-sidecar-runtime.md`](adr/ADR-012-babeldoc-sidecar-runtime.md) |
| A11y Audit Report | [`docs/testing/a11y-report.md`](testing/a11y-report.md) |
| Performance Report | [`docs/testing/performance-report.md`](testing/performance-report.md) |
| OCR Benchmark | [`docs/testing/ocr-benchmark.md`](testing/ocr-benchmark.md) |
| Translation Test Cases | [`docs/testing/translation-test-cases.yaml`](testing/translation-test-cases.yaml) |
| Multilingual Recall | [`docs/testing/multilingual-recall.md`](testing/multilingual-recall.md) |
| Prompt Optimization | [`docs/testing/prompt-optimization.md`](testing/prompt-optimization.md) |
| ADRs (001–013) | [`docs/adr/`](adr/) |
| CI/CD Pipeline | [`.github/workflows/ci.yml`](https://github.com/chindris-mihai-alexandru/evidence-eu/blob/main/.github/workflows/ci.yml) |

---

*Document version 2.2 — Sprint 3. Last updated 2026-06-26 by Mihai Chindriș.*
