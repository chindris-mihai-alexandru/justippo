# AGENTS.md

This file provides guidance to agents (i.e., ADAL) when working with code in this repository.

---

## Project Overview

**EvidenceEU** — Multilingual document intelligence platform for cross-border document users in Europe.
**Status:** Sprint 1 active. Backend + proxy deployed to Cloudflare Workers. 8 ADRs in `docs/adr/`. Hard deadline: July 12, 2026.
**Team:** Mihai Chindriș (PO/Dev), Karen Mariano (Translation/UX), Ahmed Hassan (Frontend), Akira Dheena (QA/Docs)
**Program:** MSSE Capstone, Quantic School of Business and Technology

---

## Essential Commands

### Full stack (recommended)
```bash
make dev          # Start backend :8000 + frontend :3000 + chromadb :8500 via Docker Compose
make dev-build    # Rebuild Docker images first, then start
make logs         # Tail all service logs
make clean        # Stop containers + remove volumes
make seed         # Index EU public documents (skeleton until Sprint 1)
```

### Backend only (Python 3.12, inside `backend/`)
```bash
pip install -e ".[dev]"           # Install all deps including dev extras
uvicorn app.main:app --reload     # Run backend directly (no Docker)
pytest                            # Run all tests
pytest tests/test_health.py       # Run single test file
pytest -k "test_search"           # Run tests matching pattern
pytest --cov=app --cov-report=term-missing  # Coverage report
ruff check .                      # Lint
ruff format .                     # Format
mypy app                          # Type check
```

**Gotcha:** Always run backend commands from `backend/` directory. The `app` package is only discoverable from there.

### Frontend only (Node 18+, inside `frontend/`)
```bash
npm install          # Install deps
npm run dev          # Dev server :3000
npm run build        # Production build
npm run test         # Vitest unit tests (passWithNoTests — won't fail on empty suite)
npm run test:watch   # Vitest watch mode
npm run test:e2e     # Playwright E2E tests
npm run lint         # ESLint on src/
npm run format       # Prettier on src/
```

**Gotcha:** `vitest.config.ts` is excluded from `tsconfig.json` — this is intentional to avoid Next.js/Vitest type conflicts. Do not add it back.

### CI (GitHub Actions)
```yaml
# Triggers: push/PR to main
# backend job: ruff lint → mypy → pytest
# frontend job: eslint → prettier check → vitest → next build
```
All checks must pass before merging. CI uses `--passWithNoTests` for Vitest — remove this flag once real tests exist.

---

## Architecture & Data Flow

### Request flow (query path)
```
User (browser)
  → Cloudflare Pages (Next.js CDN)
  → Cloudflare Worker (API routing)
  → FastAPI /api/v1/search (SSE stream)
  → RAG service → Cloudflare AI Gateway → LLM
  → Vectorize Hindsight (hybrid search: vector + BM25 + semantic + keyword)
  → Response streamed back via SSE
```

### Document upload + translation flow
```
User uploads PDF/DOCX/PNG
  → FastAPI /api/v1/documents (multipart)
  → OCR service: Mistral OCR (primary) → Tesseract (fallback if Mistral unavailable)
  → DocLayout-YOLO layout analysis
  → BabelDOC translation pipeline (EN→DE or EN→FR)
  → Glossary injection: legal terms from D1 `glossaries` table override BabelDOC defaults
  → Translated PDF returned, nothing persisted server-side (GDPR ephemeral)
```

### Feature flags (in `app/core/config.py`)
```python
ENABLE_MATRIX_EXCHANGE=false   # Sprint 3 — gates /api/v1/exchange route
ENABLE_HEALTHCARE=false        # Phase 2 — gates FHIR parsing + clinical indexing
```
Routes are registered but return 403 when flags are off. Never hardcode flag values — always read from settings.

---

## Key Files & Entry Points

| File | Purpose |
|------|---------|
| `backend/app/main.py` | FastAPI app bootstrap — middleware, routers, lifespan events |
| `backend/app/core/config.py` | All settings via pydantic-settings (reads from .env) |
| `backend/app/core/middleware.py` | GDPR consent + audit log middleware (applied globally) |
| `backend/app/api/v1/__init__.py` | Router aggregation — all v1 endpoints registered here |
| `backend/app/services/rag_service.py` | RAG query logic stub — Sprint 1 implementation target |
| `backend/app/services/translation_service.py` | BabelDOC translation stub — Sprint 2 target |
| `backend/app/services/ocr_service.py` | Mistral OCR + Tesseract fallback stub — Sprint 2 target |
| `backend/app/integrations/` | One subpackage per external system: cloudflare, matrix, ocr, rag, translation |
| `frontend/src/lib/api.ts` | Typed API client — all frontend→backend calls go through here |
| `frontend/src/types/index.ts` | Shared TypeScript types |
| `frontend/src/app/layout.tsx` | Next.js root layout — update for favicon/metadata |
| `docker-compose.yml` | Local dev: backend + frontend + chromadb (8500) |
| `backend/.env.example` | All env var keys with descriptions — copy to `backend/.env` |
| `scripts/seed_documents.py` | EU public document indexing script |

---

## Environment Setup

```bash
cp .env.example backend/.env
cp frontend/.env.local.example frontend/.env.local
# Minimum required: set APP_SECRET_KEY in backend/.env
```

**Dev vs prod storage:**
| Component | Local dev | Production |
|-----------|-----------|-----------|
| Vector DB | ChromaDB at `http://chromadb:8500` | Cloudflare Vectorize |
| Database | SQLite (`evidence_eu.db`) | Cloudflare D1 |
| RAG engine | Hindsight at `http://localhost:8600` | Cloudflare Vectorize |

Switch via `VECTOR_DB_PROVIDER=chromadb` (dev) or `cloudflare` (prod) in `.env`.

---

## Critical Project Decisions (Don't Re-Litigate)

- **Phase 1 market:** Cross-border migrants, legal professionals, HR departments — NOT healthcare
- **Phase 2 market:** Healthcare / EHDS — architecture supports it, capstone scope excludes it
- **Odoo:** Evaluated and rejected. Do not propose as alternative.
- **BabelDOC primary, not DeepL:** Layout-preserving is a core requirement. DeepL breaks tables.
- **All LLM calls via Cloudflare AI Gateway** — never call LLM APIs directly from backend
- **Ephemeral document processing** — no uploaded content persisted after response (GDPR NFR-04)
- **Glossary table in D1/SQLite** — domain terms injected into BabelDOC override model defaults (ADR-005)

---

## Testing Conventions

- **Backend:** pytest in `backend/tests/`. Target ≥70% coverage. Run `pytest --cov=app`.
- **Frontend:** Vitest in `frontend/src/**/*.{test,spec}.{ts,tsx}`. Run from `frontend/`.
- **E2E:** Playwright via `npm run test:e2e`. Tests live in `frontend/` (Playwright config there).
- **OCR benchmark:** Results go in `docs/testing/ocr-benchmark.md` (Akira, Sprint 2).
- **Performance:** Locust or k6 results go in `docs/testing/performance-report.md` (Akira, Sprint 3).
- **a11y:** axe-core/Lighthouse results go in `docs/testing/a11y-report.md` (Akira, Sprint 3).

---

## PR & Commit Conventions

- Branch naming: `feat/`, `fix/`, `chore/`, `docs/` prefixes
- Squash merges preferred (configured in repo settings)
- CI must be green before merge
- If an AI tool assisted with a commit, note it in the commit body: `[AI-assisted: <tool>]` e.g. `[AI-assisted: AdaL]`, `[AI-assisted: Cursor]`, `[AI-assisted: Claude]`. Optional but encouraged for transparency.
- Closing a GitHub issue auto-closes the matching ClickUp task (sync-clickup.yml workflow)
- **Update AGENTS.md at the end of each sprint** — add completed items, update sprint status, note new gotchas discovered during development. Keeps AI context fresh for the next sprint.

---

## Project Management

- **GitHub Issues:** Source of truth for graders (#1–40+). Each issue has dependency `#N` cross-refs.
- **ClickUp board:** https://app.clickup.com/90121672895/v/o/f/901211405830 — team working board
- **Sync:** Closing a GitHub issue → ClickUp task auto-updates via `.github/workflows/sync-clickup.yml`
- **ADRs:** `docs/adr/ADR-001` through `ADR-005` — read before proposing architecture changes
- **Requirements:** `docs/requirements.md` — 14 FR + 10 NFR with traceability matrix

---

## Sprint Timeline

| Sprint | Dates | Focus |
|--------|-------|-------|
| Sprint 1 | Jun 1 – Jun 14 | Cloudflare infra, Hindsight RAG, FastAPI stubs, Next.js scaffold, test suites |
| Sprint 2 | Jun 15 – Jun 28 | BabelDOC, Mistral OCR, SSE streaming, frontend components, E2E tests |
| Sprint 3 | Jun 29 – Jul 12 | Matrix protocol, multilingual index, GDPR, deploy, demo, submission |

**Hard deadline: Jul 12, 2026.** Capstone submission includes: demo video (15-20 min, all 4 members on camera with govt-issued ID), design & testing doc, GitHub repo shared with `quantic-grader`, ClickUp board link.

---

## Sprint 3 Documentation Checklist (for AdaL)

When Sprint 3 begins, the following documentation work is planned and should be executed in order:

1. **Merge requirements traceability into Design & Testing doc**
   - Copy the traceability matrix from `docs/requirements.md` (Section 4) into `docs/design-and-testing.md` as an appendix
   - Update each row's "Verified By" column with actual test results (pass/fail, coverage %, benchmark numbers)
   - Keep `docs/requirements.md` as-is — do not archive or delete it

2. **Create `docs/design-and-testing.md`** (GitHub issue #27)
   - Sections: System Architecture → Tech Stack Decisions (reference ADR-001 to ADR-005) → Test Results → Known Limitations → Future Work (Phase 2 EHDS)
   - Pull OCR benchmark from `docs/testing/ocr-benchmark.md` (Akira, Sprint 2)
   - Pull performance results from `docs/testing/performance-report.md` (Akira, Sprint 3)
   - Pull a11y results from `docs/testing/a11y-report.md` (Akira, Sprint 3)
   - Append traceability matrix from `docs/requirements.md`

3. **Create `docs/testing/` directory** with subdocs populated by Akira during Sprint 2/3:
   - `ocr-benchmark.md` — Mistral vs Tesseract accuracy results
   - `performance-report.md` — Locust/k6 p50/p95/p99 latency results
   - `a11y-report.md` — axe-core/Lighthouse WCAG 2.1 AA audit results
