# EvidenceEU — Software Requirements Specification

**Version:** 1.0 (Draft)
**Date:** 2026-05-27
**Authors:** Mihai Chindriș, Karen Mariano, Ahmed Hassan, Akira Dheena
**Status:** Living document — updated throughout sprints

---

## 1. Overview

EvidenceEU is a multilingual document intelligence platform for cross-border users in Europe (migrants, legal professionals, HR departments). It provides RAG-powered search across EU public documents, layout-preserving translation (EN/DE/FR), and secure cross-border document exchange via Matrix protocol.

**Primary users:** Cross-border migrants, legal professionals, HR departments
**Phase 1 scope:** Administrative and legal documents, EN/DE/FR only
**Phase 2 (post-capstone):** Healthcare / EHDS

---

## 2. Functional Requirements

| ID | Requirement | Priority | GitHub Issue | Test |
|----|-------------|----------|-------------|------|
| FR-01 | The system shall allow users to upload documents in PDF, DOCX, and PNG formats | High | #17 | #36 (Playwright) |
| FR-02 | The system shall extract text from uploaded documents using Mistral OCR, with automatic fallback to Tesseract if Mistral is unavailable | High | #15 | #37 (OCR benchmark) |
| FR-03 | The system shall translate documents from English to German and English to French while preserving original layout (tables, columns, signatures) | High | #14 | #20 (QA translation tests) |
| FR-04 | The system shall enforce domain-specific terminology via a legal/administrative glossary during translation | High | #32 | #32 checklist |
| FR-05 | The system shall index EU public documents in EN, DE, and FR for RAG search | High | #9, #25 | #34 (pytest) |
| FR-06 | The system shall respond to multilingual RAG queries (query in one language, retrieve from another) with source citations | High | #8 | #34 (pytest) |
| FR-07 | The system shall stream RAG query results to the frontend using Server-Sent Events (SSE) | High | #16 | #36 (Playwright) |
| FR-08 | The system shall provide a document upload interface with progress bar and OCR status indicator | Medium | #17 | #36 (Playwright) |
| FR-09 | The system shall provide a side-by-side multilingual output viewer showing original and translated content with highlighted cited passages | High | #18 | #36 (Playwright) |
| FR-10 | The system shall provide a cross-border document comparison view for field-level alignment (passports, diplomas, contracts) | Medium | #24 | #36 (Playwright) |
| FR-11 | The system shall allow users to securely share documents across borders via Matrix protocol (E2EE, federated) | Medium | #23 | Manual (Sprint 3) |
| FR-12 | The system shall expose a glossary API endpoint: `GET /api/v1/glossary?domain=legal&source=de&target=en` | Medium | #32 | #34 (pytest) |
| FR-13 | The system shall provide health check endpoint `GET /health` returning service status | High | #8 | #34 (pytest) |
| FR-14 | The system shall support at least 3 languages in the MVP: English, German, French | High | #14, #25 | #20, #37 |

---

## 3. Non-Functional Requirements

| ID | Requirement | Priority | GitHub Issue | Test |
|----|-------------|----------|-------------|------|
| NFR-01 | The system shall respond to RAG queries with a p95 latency of ≤ 5 seconds under normal load (≤ 10 concurrent users) | High | #8, #16 | #38 (performance test) |
| NFR-02 | The system shall handle 50 concurrent users without error rates exceeding 1% | Medium | #28 | #38 (performance test) |
| NFR-03 | All LLM API calls shall be routed through Cloudflare AI Gateway for cost control, caching, and audit logging | High | #6 | Manual verification |
| NFR-04 | No user-uploaded document content shall be persisted server-side after processing is complete (ephemeral processing) | High | #26 | #26 (GDPR review) |
| NFR-05 | The system shall comply with GDPR Article 5 data minimisation principles — no PII stored beyond session | High | #26 | #26 (GDPR review) |
| NFR-06 | The frontend shall meet WCAG 2.1 AA accessibility standards | Medium | #39 | #39 (a11y audit) |
| NFR-07 | The system shall achieve ≥ 70% unit test coverage on all backend services | High | #34 | #34 (pytest) |
| NFR-08 | All code shall pass CI checks (ruff linting, mypy type checking, pytest, Vitest) before merging to main | High | CI pipeline | CI (ci.yml) |
| NFR-09 | The frontend shall be deployed on Cloudflare Pages with a global CDN p95 load time of ≤ 3 seconds | High | #10, #28 | Manual (Sprint 3) |
| NFR-10 | Matrix protocol document exchange shall use end-to-end encryption (E2EE) with TI-Messenger compatible setup | High | #23 | Manual (Sprint 3) |

---

## 4. Requirements Traceability Matrix

| Requirement | User Need | GitHub Issue | Sprint | Verified By |
|-------------|-----------|-------------|--------|-------------|
| FR-01 | User uploads foreign document for translation | #17 | Sprint 2 | Playwright E2E (#36) |
| FR-02 | System extracts text from scanned PDFs | #15 | Sprint 2 | OCR benchmark (#37) |
| FR-03 | User receives layout-preserving translated document | #14 | Sprint 2 | QA translation tests (#20) |
| FR-04 | Legal terms translated consistently across document | #32 | Sprint 2 | pytest (#34) |
| FR-05 | User queries EU regulation in their language | #9, #25 | Sprint 1, 3 | pytest (#34) |
| FR-06 | Cross-language RAG retrieval with citations | #8 | Sprint 1 | pytest (#34) |
| FR-07 | Results stream progressively (no full-page wait) | #16 | Sprint 2 | Playwright E2E (#36) |
| FR-08 | User sees upload progress and OCR status | #17 | Sprint 2 | Playwright E2E (#36) |
| FR-09 | Side-by-side multilingual viewer | #18 | Sprint 2 | Playwright E2E (#36) |
| FR-10 | Cross-border document comparison | #24 | Sprint 3 | Playwright E2E (#36) |
| FR-11 | Secure document sharing via Matrix | #23 | Sprint 3 | Manual |
| FR-12 | Glossary API for term lookup | #32 | Sprint 2 | pytest (#34) |
| FR-13 | Health check endpoint | #8 | Sprint 1 | pytest (#34) |
| FR-14 | EN/DE/FR language support | #14, #25 | Sprint 2, 3 | QA tests (#20, #37) |
| NFR-01 | Query latency ≤ 5s (p95) | #8, #16 | Sprint 3 | Locust/k6 (#38) |
| NFR-02 | 50 concurrent users, <1% errors | #28 | Sprint 3 | Locust/k6 (#38) |
| NFR-03 | All LLM calls via AI Gateway | #6 | Sprint 1 | Manual |
| NFR-04 | Ephemeral document processing (GDPR) | #26 | Sprint 3 | GDPR review (#26) |
| NFR-05 | GDPR Article 5 data minimisation | #26 | Sprint 3 | GDPR review (#26) |
| NFR-06 | WCAG 2.1 AA accessibility | #39 | Sprint 3 | axe-core/Lighthouse (#39) |
| NFR-07 | ≥ 70% backend test coverage | #34 | Sprint 1+ | pytest coverage (#34) |
| NFR-08 | CI gates on all PRs | CI pipeline | Sprint 1 | ci.yml |
| NFR-09 | Cloudflare Pages CDN ≤ 3s load | #10, #28 | Sprint 3 | Manual |
| NFR-10 | Matrix E2EE + TI-Messenger | #23 | Sprint 3 | Manual |

---

## 5. Out of Scope (Phase 1)

- Healthcare records and clinical documents (Phase 2 / EHDS)
- Languages beyond EN, DE, FR (Phase 2)
- FHIR parsing and clinical guideline indexing (Phase 2)
- Languages beyond EN/DE/FR (Phase 3: African markets)

---

## 6. Revision History

| Version | Date | Author | Change |
|---------|------|--------|--------|
| 1.0 | 2026-05-27 | Mihai Chindriș (AdaL) | Initial scaffold from use-case.md, ADRs, GitHub issues |
