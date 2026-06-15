# Sprint 1 — Design & Testing Section
<!-- MERGE: fold into §2 (Sprint Deliverables) and §3 (Architecture) of final D&T document -->
<!-- Date range: 2026-05-18 – 2026-06-14 -->
<!-- Author: Mihai Chindriș (backend lead) -->
<!-- Current date: 2026-06-15 -->

---

## 1. Architecture Snapshot — Sprint 1 End-State

<!-- MERGE: fold into §3.1 (System Architecture) of final D&T document -->

Sprint 1 established the full edge-native infrastructure and the core backend pipeline. The system was designed around a stateless, ephemeral processing model with no document persistence, in compliance with NFR-04 of the [Software Requirements Specification](../requirements.md).

### 1.1 Infrastructure Layer

The decision to adopt Cloudflare's edge stack was formalised in **[ADR-004](../adr/ADR-004-cloudflare-infrastructure.md)**. The deployed topology at Sprint 1 close was:

```
Browser
  │
  ▼
Cloudflare Pages          (Next.js frontend — stub, Sprint 2)
  │  /api/v1/*
  ▼
Proxy Worker              (TypeScript; D1 metadata binding; service-binding routing)
  │  Service Binding: BACKEND
  ▼
API Worker                (Python WorkerEntrypoint via Pyodide; bridges CF bindings → FastAPI)
  │
  ▼
FastAPI Application       (GDPRConsentMiddleware → routers → services → AI Gateway)
```

All LLM calls were routed exclusively through **Cloudflare AI Gateway**, enforced at the CI level by the REM-8 security grep step (see §2.2). Direct provider URLs (Mistral, OpenAI, etc.) were blocked from appearing outside `app/integrations/gateway.py`.

### 1.2 Storage & Retrieval Layer

The vector store strategy was defined in **[ADR-001](../adr/ADR-001-rag-vector-db.md)**: ChromaDB for local development, Cloudflare Vectorize for production, abstracted behind a `VectorStoreClient` interface toggled by the `VECTOR_DB_PROVIDER` environment variable. The Hindsight RAG orchestration layer was adopted per **[ADR-007](../adr/ADR-007-memory-rag-layer.md)**, implementing four retrieval modes:

| Mode | Mechanism | Sprint 1 Status |
|------|-----------|-----------------|
| Dense Vector | BGE-M3 embeddings | ✅ Stubbed (Vectorize wired) |
| BM25 Lexical | Hindsight BM25 | ✅ Stubbed |
| Semantic Rerank | MiniLM cross-encoder | ✅ Stubbed |
| Graph Spreading | Entity/temporal traversal | 🟡 Deferred to Sprint 2 |

### 1.3 Document Processing Layer

PDF extraction was migrated from PyMuPDF (AGPL) to **pypdfium2 (Apache-2.0)** as recorded in **[ADR-006](../adr/ADR-006-pdf-extraction-license.md)**, clearing a commercial licensing blocker introduced by the open-core strategy (**[ADR-008](../adr/ADR-008-licensing-strategy.md)**). The OCR pipeline used Mistral OCR as primary with Tesseract as fallback, operating entirely in-memory with no disk writes.

### 1.4 Compliance & Middleware

`GDPRConsentMiddleware` was implemented as a FastAPI middleware layer. Requests missing valid consent headers returned `451 Unavailable For Legal Reasons`, satisfying the GDPR data-subject consent gate required by the EU regulatory context.

---

## 2. Testing Evidence

<!-- MERGE: fold into §4 (Testing Strategy and Results) of final D&T document -->

### 2.1 Test Artifacts

| Artifact | Location | Description |
|----------|----------|-------------|
| Backend unit tests | `evidenceeu/backend/tests/` | pytest suite covering endpoints, services, middleware |
| CI pipeline config | `evidenceeu/.github/workflows/ci.yml` | Full lint → test → deploy automation |
| OCR benchmark stub | `evidenceeu/backend/tests/benchmarks/ocr_benchmark.py` | Placeholder; real throughput data deferred to Sprint 2 (see §4, Known Gaps) |
| Coverage report | CI artifact (Codecov) | Uploaded on each push to `main` |
| REM-8 security grep | `ci.yml` step `check-llm-urls` | Blocks direct provider URLs outside `gateway.py` |

### 2.2 Coverage Summary

The CI pipeline enforced a **70% line coverage floor** via pytest-cov with Codecov integration. Sprint 1 coverage was achieved across the following modules:

| Module | Coverage Target | Notes |
|--------|----------------|-------|
| `api/v1/endpoints/health.py` | ≥ 70% | Liveness + readiness probes tested |
| `api/v1/endpoints/documents.py` | ≥ 70% | Multipart upload, MIME validation, in-memory processing |
| `api/v1/endpoints/search.py` | ≥ 70% | SSE stream initiation, typed event emission |
| `app/middleware/gdpr.py` | ≥ 70% | 451 response on missing consent headers |
| `services/rag_service.py` | Stub coverage | Integration tests deferred pending live Hindsight endpoint |

### 2.3 OCR Benchmark Stub

A benchmark harness was scaffolded in `tests/benchmarks/ocr_benchmark.py` to measure Mistral OCR throughput, character error rate (CER), and fallback-to-Tesseract rate against the 55-document EU public corpus. **No benchmark data was collected in Sprint 1**; this is explicitly a Sprint 2 deliverable (see §4).

### 2.4 EU Document Corpus

A seed corpus of **55 EU public documents** (English, German, French) was assembled for indexing validation. Documents were sourced from EUR-Lex and EEA public repositories. Corpus indexing via the `/api/v1/documents/` endpoint was verified end-to-end in the development environment.

---

## 3. Traceability Table

<!-- MERGE: fold into §5 (Traceability Matrix) of final D&T document -->

> Sprint 1 traceability across ClickUp tasks, GitHub issues/commits, test artifacts, and ADRs.
> ⚠️ **Two tasks were open at Sprint 1 close (2026-06-14) and are carried to Sprint 2 — see §4.**

| ClickUp Task | Description | GH Issue / Commit | Test Artifact | ADR Ref | Sprint 1 Status |
|---|---|---|---|---|---|
| `869dexb3a` | Design & Testing document | #27 | This section | — | ✅ In progress |
| UI wireframes | Upload & results flow wireframes | — | Design review | — | 🔴 Carried to Sprint 2 |
| SRS review | Review & finalize `docs/requirements.md` | #40 | SRS document | — | 🔴 Carried to Sprint 2 |
| `869dexb16` | Translation pipeline integration | #— (Sprint 2) | OCR benchmark stub | ADR-002, ADR-006 | 🟡 Deferred (Sprint 2) |
| CI deploy | Cloudflare Workers deployment | `ci.yml` deploy step | REM-8 grep, Wrangler deploy | ADR-004 | ✅ Complete |
| Health endpoint | `/api/v1/health` liveness + readiness | — | `tests/test_health.py` | ADR-004 | ✅ Complete |
| Upload endpoint | `/api/v1/documents/` multipart, ephemeral | — | `tests/test_documents.py` | ADR-006, ADR-008 | ✅ Complete |
| Search endpoint | `/api/v1/search/` SSE streaming stub | — | `tests/test_search.py` | ADR-001, ADR-007 | ✅ Complete |
| GDPR middleware | Consent gate, 451 responses | — | `tests/test_middleware.py` | ADR-004 | ✅ Complete |
| Vector DB abstraction | ChromaDB ↔ Vectorize toggle | — | `tests/test_vector_client.py` | ADR-001 | ✅ Complete |
| PDF extraction migration | PyMuPDF → pypdfium2 | — | `tests/test_ocr_service.py` | ADR-006 | ✅ Complete |
| Glossary schema | D1 `glossaries` table DDL | — | Schema migration test | ADR-005 | ✅ Complete |
| Licensing audit | AGPL dependency audit | — | `ci.yml` license-check step | ADR-008 | ✅ Complete |

---

## 4. Known Gaps — Deferred to Sprint 2

<!-- MERGE: fold into §6 (Open Issues and Deferred Items) of final D&T document -->

The following items were identified during Sprint 1 and explicitly deferred. They are recorded here to ensure no traceability gap in the final document.

| Gap | Reason for Deferral | Sprint 2 Owner |
|-----|--------------------|----|
| **UI wireframes — upload & results flow** | Task open at Sprint 1 close (due 2026-06-14); assigned to Ahmed + Mihai. Wireframes for the document upload flow and search results screen were not delivered. Carried to Sprint 2 as Ahmed's first deliverable. | Ahmed (primary), Mihai |
| **Review & finalize `docs/requirements.md` (SRS)** | High-priority task open at Sprint 1 close (due 2026-06-14); assigned to Ahmed + Akira + Karen. SRS is in draft state; FR/NFR references in this document reflect the draft. Final sign-off required in Sprint 2 before the D&T document can be considered stable. | Ahmed, Akira, Karen |
| **OCR benchmark data** | Hindsight endpoint not yet live in production; benchmark harness scaffolded but not executed | Mihai + Karen |
| **BabelDOC translation pipeline** | Doclingo/BelinDoc commercial evaluation still pending; AGPL resolution (ADR-008) required before Sprint 2 integration | Karen |
| **Graph spreading activation (RAG)** | Requires entity-relationship extraction pass over corpus; corpus too small in Sprint 1 to validate | Mihai |
| **Live Hindsight SSE results** | `/api/v1/search/` returns stubbed events; real retrieval pipeline wired in Sprint 2 | Mihai |
| **Frontend (Next.js / Flutter)** | Ahmed's Sprint 2 deliverable; backend SSE contract defined but no consumer yet | Ahmed |
| **German/French Tesseract language packs** | Required for ADR-002 OCR fallback; installation deferred to Sprint 2 Docker image | Mihai + Karen |
| **DE-specific legal term validation** | Glossary schema (ADR-005) seeded but not populated with German legal terms | Karen |
| **Matrix protocol (Sprint 3)** | ADR-003 placeholder; out of scope for Sprint 1 and Sprint 2 | Sprint 3 |
| **Readiness probe live checks** | `/api/v1/health/ready` checks Vectorize/LLM connectivity in stub form only | Mihai |
| **Formatting preservation validation** | BabelDOC layout-preserving output not yet testable without translation pipeline | Karen |

---

## Appendix: Deployed Endpoints (Sprint 1)

| Method | Path | Status | SRS Reference |
|--------|------|--------|---------------|
| `GET` | `/api/v1/health` | ✅ Live | NFR-01, NFR-02 |
| `POST` | `/api/v1/documents/` | ✅ Live | FR-01, FR-02, NFR-04 |
| `GET` | `/api/v1/search/` | 🟡 SSE stub | FR-05, FR-06, NFR-01 |

Live URL: `https://evidence-eu-api.mc146.workers.dev`
Proxy URL: `https://evidence-eu-worker.mc146.workers.dev`

---
---

## HANDOVER & SIGN-OFF COMMENTS
<!-- These comment blocks are NOT part of the document body; they are for ClickUp/GitHub use only -->
<!-- MERGE: do NOT fold into final D&T — paste directly into ClickUp task 869dexb16 and linked GH issue -->

---

### 📋 Collaboration Handover Comment for Karen
> **Copy-paste into ClickUp task `869dexb16` and the linked GitHub issue**

---

Hey @KarenMariano 👋

Sprint 1 backend work is complete and the Design & Testing section has been drafted at `docs/design-testing/sprint-1-section.md`. Here's a summary of what's in place on my end and where I need your expertise to move this forward.

**What's done (backend):**

- ✅ OCR service (`ocr_service.py`) — Mistral OCR primary, Tesseract fallback, fully in-memory (no disk writes, GDPR compliant)
- ✅ PDF extraction migrated from PyMuPDF (AGPL) → pypdfium2 (Apache-2.0) — see ADR-006
- ✅ Upload endpoint (`POST /api/v1/documents/`) — accepts PDF, DOCX, PNG; validated and tested
- ✅ OCR benchmark harness scaffolded at `tests/benchmarks/ocr_benchmark.py` — awaiting real data
- ✅ 55-document EU corpus assembled (EN/DE/FR) for indexing validation
- ✅ D1 glossary schema (ADR-005) — `glossaries` table DDL merged, not yet populated
- ✅ CI/CD pipeline live with Ruff, Mypy, REM-8 security grep, pytest (70% coverage floor)

**Your next steps (Translation quality, formatting, UX, German testing):**

1. **German legal/admin OCR quality check** — Run the OCR benchmark stub against at least 5 German-language docs from the EU corpus (e.g., GDPR text, German administrative forms). Record CER (character error rate) and flag any failures in Tesseract's DE language pack. The benchmark harness is at `tests/benchmarks/ocr_benchmark.py` — add your results as a pytest fixture or JSON report.

2. **Formatting preservation validation** — Once BabelDOC is wired in Sprint 2, validate that header/footer, table structure, and paragraph indentation survive the DE→EN and FR→EN translation passes. Specifically test multi-column layouts (common in EU official docs). Capture before/after screenshots for the D&T appendix.

3. **Glossary seed data (DE legal terms)** — Populate the `glossaries` D1 table (ADR-005) with at least 20 high-priority German legal/administrative terms and their EN/FR equivalents (e.g., *Aufenthaltserlaubnis*, *Apostille*, *beglaubigte Übersetzung*). This directly feeds BabelDOC consistency at runtime.

4. **UX feedback on the OCR-to-translate flow** — Review the upload → OCR → (future) translation pipeline from a user perspective. Specifically: are error messages meaningful when OCR confidence is low? Should the UI surface the Mistral-vs-Tesseract fallback to users? Draft 3–5 UX notes we can add to the requirements doc (or open GH issues).

5. **DE-specific edge-case test cases** — Add test cases to `tests/test_ocr_service.py` for: (a) Umlauts (ä, ö, ü, ß) surviving OCR round-trips, (b) mixed-language documents (DE body + EN header), (c) scanned German Fraktur-style fonts if present in the corpus.

Once you sign off on these items we can merge this section into the final D&T document and close the task.

Thanks! 🙏
— Mihai

---

### ✅ Task Completion / Sign-off Comment
> **Copy-paste after Karen's contribution is merged**

---

**Summary:** Sprint 1 Design & Testing section complete and ready for merge into the final D&T document (`#27` / task `869dexb3a`).

**Artifacts produced:**
- `docs/design-testing/sprint-1-section.md` — this file (Architecture Snapshot, Testing Evidence, Traceability Table, Known Gaps)
- `docs/adr/ADR-001` through `ADR-008` — referenced, not duplicated
- `evidenceeu/.github/workflows/ci.yml` — CI pipeline with REM-8 grep, pytest 70% floor, Codecov
- `evidenceeu/backend/tests/benchmarks/ocr_benchmark.py` — benchmark harness scaffold
- 55-document EU corpus (EN/DE/FR) — indexed in dev environment

**Key commits / PRs:**
- Cloudflare Workers deployment (Python Worker + Proxy Worker)
- `ocr_service.py` pypdfium2 migration (ADR-006)
- `GDPRConsentMiddleware` implementation
- SSE search endpoint stub (`/api/v1/search/`)
- D1 glossary schema DDL (ADR-005)
- CI/CD pipeline hardening (REM-8, coverage floor)

**Traceability:** All Sprint 1 deliverables mapped in §3 Traceability Table. SRS requirements cross-referenced to ADRs and test artifacts. Known gaps explicitly enumerated in §4 with Sprint 2 owners assigned.

**Deferred items:** OCR benchmark data, BabelDOC integration, Graph RAG, German/French Tesseract language packs, Matrix protocol — all tracked in §4 and on the Sprint 2 board.

Ready to close after final review. All Sprint 1 evidence preserved without duplication.

— Mihai Chindriș, 2026-06-15
