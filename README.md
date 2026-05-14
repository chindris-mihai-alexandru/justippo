# EvidenceEU

[![CI](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/workflows/ci.yml/badge.svg)](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/workflows/ci.yml)
[![Deploy](https://img.shields.io/badge/deploy-Cloudflare%20Pages-orange)](https://pages.cloudflare.com)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org)

**Multilingual Document Intelligence for Cross-Border Europe**

---

## Problem Statement

Europe has 40 million+ cross-border migrants, workers, and legal professionals who handle foreign-language bureaucratic, legal, and administrative documents every day. Existing tools either translate text without preserving layout (DeepL breaks your tables) or serve narrow verticals in English only (Harvey, Legora). No platform combines multilingual search, layout-preserving translation, and secure cross-border document exchange for the general cross-border document user.

---

## Solution

EvidenceEU delivers three capabilities in one platform:

| Pillar | What It Does |
|--------|-------------|
| **🔍 Search & Intelligence** | RAG-powered search across EU public documents in any EU language — query in German, get answers from French regulations, with source citations |
| **📄 Translation & Formatting** | Upload a PDF bureaucratic or legal document and receive a translated version with tables, columns, signatures, and layout fully preserved (BabelDOC) |
| **🔒 Cross-Border Exchange** | Securely share and receive translated documents across borders via Matrix protocol (E2EE, federated, GDPR-native) |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Cloudflare Edge Layer                         │
│  Pages (Frontend CDN)  │  Workers (API Routing)                 │
│  AI Gateway (LLM Proxy)│  Vectorize (Vector DB)  │  D1 (SQLite) │
├─────────────────────────────────────────────────────────────────┤
│                    Frontend (Next.js 14)                         │
│  /search  │  /upload  │  /exchange (Sprint 3, feature-flagged)  │
├─────────────────────────────────────────────────────────────────┤
│                    API Gateway (FastAPI + SSE)                   │
│  /api/v1/search  │  /api/v1/documents  │  /api/v1/translate     │
│  /api/v1/exchange (ENABLE_MATRIX_EXCHANGE=true, Sprint 3)        │
├──────────────┬───────────────────┬──────────────────────────────┤
│  RAG Engine  │  Translation      │  Document Processing         │
│  + Hindsight │  (BabelDOC)       │  Pipeline                    │
│  Memory      │                   │                              │
│  Semantic    │  Layout-          │  OCR: Mistral → Tesseract    │
│  BM25        │  preserving       │  Layout: DocLayout-YOLO      │
│  Graph       │  PDF→PDF          │  Extraction: pymupdf         │
│  Temporal    │  EN/DE/FR         │  Phase 2: FHIR parsing       │
├──────────────┴───────────────────┴──────────────────────────────┤
│            Matrix Protocol (Sprint 3)                            │
│  E2EE document exchange │ TI-Messenger compatible │ GDPR-native  │
├─────────────────────────────────────────────────────────────────┤
│         Vector Store + Document Store                            │
│  ChromaDB (local dev)  │  Cloudflare Vectorize (production)     │
│  SQLite (local dev)    │  Cloudflare D1 (production)            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | Next.js 14 (App Router, TypeScript) | Web UI — search, upload, exchange |
| Backend | Python 3.12, FastAPI, SSE | API layer, streaming results |
| RAG | LangChain + Vectorize Hindsight | Multilingual hybrid search (4-way) |
| Vector DB | ChromaDB (dev) / Cloudflare Vectorize (prod) | Document embeddings |
| LLM Gateway | Cloudflare AI Gateway | Proxy, caching, cost control |
| OCR | Mistral OCR + Tesseract fallback | PDF and scan text extraction |
| Translation | BabelDOC (DocLayout-YOLO) | Layout-preserving document translation |
| Secure Comms | Matrix protocol | E2EE cross-border document exchange |
| Database | SQLite (dev) / Cloudflare D1 (prod) | Metadata and job tracking |
| Infra | Cloudflare Pages + Workers | Frontend CDN + serverless API routing |
| CI/CD | GitHub Actions | Lint, test, coverage, deploy |
| Containers | Docker + Docker Compose | Local dev environment |
| Testing | pytest + Vitest + Playwright | Unit, integration, e2e |

---

## Quick Start

**Prerequisites:** Docker, Docker Compose, `make`

```bash
# 1. Clone
git clone https://github.com/chindris-mihai-alexandru/evidence-eu.git
cd evidence-eu

# 2. Configure environment
cp .env.example backend/.env
cp frontend/.env.local.example frontend/.env.local
# Edit backend/.env — set APP_SECRET_KEY at minimum

# 3. Start all services (backend :8000, frontend :3000, chromadb :8500)
make dev

# 4. Seed EU public documents (Sprint 1 — runs skeleton for now)
make seed

# 5. Open http://localhost:3000
```

**API docs:** http://localhost:8000/api/docs

---

## Project Structure

```
evidence-eu/
├── backend/                  # FastAPI Python backend
│   ├── app/
│   │   ├── main.py           # FastAPI app entry point + lifespan
│   │   ├── core/
│   │   │   ├── config.py     # Pydantic settings (12-factor, feature flags)
│   │   │   └── middleware.py # GDPR consent + audit log middleware
│   │   ├── api/v1/
│   │   │   └── endpoints/    # search, documents, translate, exchange, health
│   │   ├── services/         # rag_service, translation_service, ocr_service
│   │   └── integrations/     # cloudflare/, ocr/, translation/, rag/, matrix/
│   └── tests/                # pytest unit + integration tests
├── frontend/                 # Next.js 14 App Router frontend
│   └── src/
│       ├── app/              # Pages: /, /search, /upload, /exchange
│       ├── lib/api.ts        # Typed API client
│       └── types/index.ts    # Shared TypeScript types
├── docs/adr/                 # Architecture Decision Records (ADR-001 to ADR-004)
├── scripts/
│   └── seed_documents.py     # EU public document indexing
├── .github/workflows/ci.yml  # GitHub Actions CI
├── docker-compose.yml        # Local dev: backend + frontend + chromadb
├── Makefile                  # dev, test, lint, seed, clean
└── pyproject.toml            # Python dependencies + tool config
```

---

## Sprint Roadmap

| Sprint | Dates | Deliverable |
|--------|-------|-------------|
| **Sprint 1** | May 18 – Jun 14 | Cloudflare infra, RAG pipeline, EU document indexing (EN/DE/FR), basic search endpoint + frontend |
| **Sprint 2** | Jun 15 – Jul 12 | BabelDOC translation pipeline, OCR, document upload/viewer, SSE streaming, full Cloudflare integration |
| **Sprint 3** | Jul 13 – Jul 25 | Matrix protocol exchange, testing, documentation, final demo polish |

---

## Team

| Member | Role | Responsibilities |
|--------|------|-----------------|
| **Mihai Chindriș** | Product Owner / Dev | RAG engine, backend architecture, Cloudflare infra, CI/CD |
| **Karen Mariano** | Dev | Translation pipeline, OCR, formatting preservation, UX, German language testing |
| **Ahmed Hassan** | Dev | Frontend (Next.js), Cloudflare Pages/Workers, API integration, deployment |
| **Akira Dheena** | Scrum Master / Dev | QA, testing framework, documentation, design & testing document |

---

## Phase Roadmap

```
Phase 1 (Capstone — now)
  └── Cross-border migrants, legal professionals, HR departments
      Administrative + legal documents, EN/DE/FR
      No clinical features, no healthcare liability

Phase 2 (Post-capstone)
  └── Healthcare professionals, EHDS compliance
      Activate FHIR parsing + clinical guideline indexing
      Architecture already supports it — configuration change only

Phase 3 (Year 2-3)
  └── Legal vertical (cross-border contract AI)
      African markets (FR ↔ EN ↔ AR ↔ Swahili)
```

---

## Architecture Decision Records

| ADR | Decision |
|-----|---------|
| [ADR-001](docs/adr/ADR-001-rag-vector-db.md) | ChromaDB (dev) + Cloudflare Vectorize (prod) |
| [ADR-002](docs/adr/ADR-002-translation-babeldoc.md) | BabelDOC for layout-preserving translation |
| [ADR-003](docs/adr/ADR-003-matrix-protocol.md) | Matrix protocol for secure cross-border exchange |
| [ADR-004](docs/adr/ADR-004-cloudflare-infrastructure.md) | Cloudflare-native edge infrastructure |

---

## License

MIT © 2026 EvidenceEU Team — Quantic School of Business and Technology, MSSE Capstone

---

*🌸 Generated with [AdaL](https://github.com/adal-cli/)*
