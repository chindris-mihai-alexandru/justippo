# EvidenceEU 🇪🇺

<p align="center">
  <img src="docs/diagrams/banner.png" alt="EvidenceEU" width="100%" />
</p>

[![CI](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/workflows/ci.yml/badge.svg)](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/workflows/ci.yml)
[![Deploy](https://img.shields.io/badge/deploy-Cloudflare%20Pages-orange)](https://pages.cloudflare.com)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org)
[![Task Board](https://img.shields.io/badge/board-ClickUp-7B68EE)](https://app.clickup.com/90121672895/v/o/f/901211405830)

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

![EvidenceEU Architecture](docs/diagrams/architecture.png)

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

## Getting Started & Running the Project

### Prerequisites
- **Docker & Docker Compose** (for containerized environment)
- **Node.js v20+ & npm** (for local frontend development)
- **Python 3.12+ & uv** (for local backend development)
- **make** utility

---

### Method A: Running with Docker (Recommended)

This starts the entire stack: Next.js Frontend (`:3000`), FastAPI Backend (`:8000`), ChromaDB (`:8500`), and Hindsight RAG service (`:8600`/`:9999`).

```bash
# 1. Clone the repository
git clone https://github.com/chindris-mihai-alexandru/evidence-eu.git
cd evidence-eu

# 2. Configure environment variables
cp .env.example .env                      # Root .env — Docker Compose interpolation (Hindsight LLM key)
cp .env.example backend/.env              # Backend .env — FastAPI config
cp frontend/.env.local.example frontend/.env.local

# 3. Edit .env and set your Groq API key (required for Hindsight RAG)
#    Get a free key at https://console.groq.com/keys
sed -i 's/^HINDSIGHT_LLM_API_KEY=.*/HINDSIGHT_LLM_API_KEY=your-groq-key-here/' .env

# 4. Install Python deps for the seed script (on host, not in Docker)
pip install langchain-text-splitters hindsight-client

# 5. Spin up the containers (with file-system watch enabled)
make dev

# 6. Seed the initial document corpus (runs RAG ingestion)
make seed
```

Once running:
- **Web App:** [http://localhost:3000](http://localhost:3000)
- **Backend API Docs (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Hindsight Control Panel:** [http://localhost:9999](http://localhost:9999)

---

### Method B: Running Locally (Without Docker)

For faster iteration and IDE debugging, you can run the components directly on your host machine.

#### 1. Backend Setup
Make sure you have [uv](https://github.com/astral-sh/uv) installed:
```bash
cd backend

# Install dependencies in a virtual environment
uv venv
source .venv/bin/activate
uv pip install -e .

# Start the FastAPI server (reloads on changes)
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

#### 2. Frontend Setup
```bash
cd frontend

# Install node dependencies
npm install

# Start Next.js development server
npm run dev
```

---

### Essential Development Commands

All tasks are consolidated in the root `Makefile`:

```bash
# Start full stack development environment
make dev

# Rebuild containers and start
make dev-build

# Seed RAG database with EU public documents (standard English corpus)
make seed

# Seed RAG database with multilingual corpus (EN/DE/FR)
make seed-multilingual

# Lint the codebase
make lint

# Automatically format the codebase
make format

# Run pytest suite inside backend container
make test-backend

# Run Vitest unit tests for the frontend
make test-frontend

# Run Playwright E2E tests
make test-e2e

# Stop all containers and clean build caches/volumes
make clean
```

### Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `HINDSIGHT_LLM_API_KEY variable is not set` | Missing root `.env` file | `cp .env.example .env` then edit in your Groq key |
| `ModuleNotFoundError: No module named 'langchain_text_splitters'` | Python deps not installed on host | `pip install langchain-text-splitters hindsight-client` |
| `Bind for 0.0.0.0:8600 failed: port is already allocated` | Old Hindsight container running | `docker stop $(docker ps -q --filter ancestor=ghcr.io/vectorize-io/hindsight)` then retry |
| `Cannot send a request, as the client has been closed` | HuggingFace model download race condition on first boot | `docker compose down hindsight && docker compose up -d hindsight` (restart usually fixes it) |

---

**Live Deployments (Cloudflare Edge):**
- **API Worker:** [https://evidence-eu-api.mc146.workers.dev](https://evidence-eu-api.mc146.workers.dev)
- **Proxy Worker:** [https://evidence-eu-worker.mc146.workers.dev](https://evidence-eu-worker.mc146.workers.dev)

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
│   │   │   └── endpoints/    # health, search, documents, translate, exchange
│   │   ├── services/         # rag_service, translation_service, ocr_service
│   │   └── integrations/     # cloudflare/, ocr/, translation/, rag/, matrix/
│   └── tests/                # pytest unit + integration tests
├── frontend/                 # Next.js 14 App Router frontend
│   └── src/
│       ├── app/              # Pages: /, /search, /upload, /exchange
│       ├── lib/api.ts        # Typed API client
│       └── types/index.ts    # Shared TypeScript types
├── docs/adr/                 # Architecture Decision Records (ADR-001 to ADR-011)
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
| **Sprint 1** | Jun 1 – Jun 14 | Cloudflare infra, Hindsight RAG pipeline, EU public document corpus (55 docs, EN/DE/FR), SSE streaming search, OCR service (Mistral + Tesseract fallback), GDPRConsentMiddleware, health/upload/search endpoints, CI/CD pipeline |
| **Sprint 2** | Jun 15 – Jun 28 | AuditLogMiddleware (D1), OCR→translate pipeline (m2m100-1.2b), Matrix protocol integration — **remaining:** BabelDOC layout-preserving translation (#14), domain glossary EN/DE/FR (#32), pytest test suite (#34), OCR quality benchmark (#37), frontend–backend connection (#19) |
| **Sprint 3** | Jun 29 – Jul 12 | D1/R2 document storage wiring, cross-border document viewer, performance testing, security review, final documentation, demo |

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
| [ADR-005](docs/adr/ADR-005-glossary-terminology.md) | Domain glossary for legal term consistency (EN/DE/FR) |
| [ADR-006](docs/adr/ADR-006-pdf-extraction-license.md) | PDF extraction library — license-driven choice (PyMuPDF → pypdfium2) |
| [ADR-007](docs/adr/ADR-007-memory-rag-layer.md) | Memory/RAG layer — single-vendor discipline (Hindsight; Letta/Cognee deferred) |
| [ADR-008](docs/adr/ADR-008-licensing-strategy.md) | Licensing strategy — AGPL open core with dual licensing |
| [ADR-009](docs/adr/ADR-009-reducto-vs-inhouse-ocr.md) | Reducto (public corpus only) vs in-house OCR (user uploads) — GDPR boundary |
| [ADR-010](docs/adr/ADR-010-baml-llm-interface.md) | BAML type-safe LLM generation (glossary only) + AdalFlow offline prompt optimization |
| [ADR-011](docs/adr/ADR-011-ui-testing.md) | UI testing strategy — Storybook 8.6 + Chromatic TurboSnap + Vitest boundary (Playwright deferred) |

---

## License

MIT © 2026 EvidenceEU Team — Quantic School of Business and Technology, MSSE Capstone

---

*🌸 Generated with [AdaL](https://github.com/adal-cli/)*
