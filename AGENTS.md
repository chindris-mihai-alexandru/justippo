# AGENTS.md

This file provides guidance to agents (i.e., ADAL) when working with code in this repository.

---

## Project Overview

**EvidenceEU** — Multilingual document intelligence platform for cross-border document users in Europe.
**Status:** Sprint 2 active. Backend deployed to Cloudflare Workers. 11 ADRs in `docs/adr/`.
**Team:** Mihai Chindriș (PO/Dev), Karen Mariano (Translation/UX), Ahmed Hassan (Frontend), Akira Dheena (QA/Docs)
**Program:** MSSE Capstone, Quantic School of Business and Technology
**Deadline:** 3 sprints ending ~Jul 12, 2026

---

## What Exists Right Now

### Planning & Docs
| File | Purpose |
|------|---------|
| `use-case.md` | Canonical project spec (v3.0) — source of truth for product decisions |
| `conversations-tracker.md` | Outreach templates + meeting log for advisors and teammates |
| `diagrams/*.json` | tldraw MCP payloads for 4 architecture diagrams (rendered at localhost:3000) |
| `assets/media_assets.json` | Generated image/media asset references |
| `docs/adr/` | 11 Architecture Decision Records (ADR-001 through ADR-011) |
| `docs/requirements.md` | Software Requirements Specification (SRS) — review open in #40 |
| `docs/submission/pre-freeze-checklist.md` | Capstone submission checklist — updated incrementally |

### Backend (Sprint 1 — Live)
| Path | Purpose |
|------|---------|
| `evidenceeu/backend/` | FastAPI app deployed as Cloudflare Python Worker (Pyodide) |
| `evidenceeu/backend/app/api/v1/endpoints/health.py` | `GET /api/v1/health` — liveness + readiness probes |
| `evidenceeu/backend/app/api/v1/endpoints/documents.py` | `POST /api/v1/documents/` — multipart upload (PDF/DOCX/PNG), ephemeral, no disk writes |
| `evidenceeu/backend/app/api/v1/endpoints/search.py` | `GET /api/v1/search/` — SSE streaming search (stub until Hindsight wired in Sprint 2) |
| `evidenceeu/backend/app/services/rag_service.py` | `HindsightRAGService` — 4-way hybrid RAG stub (Sprint 2) |
| `evidenceeu/backend/wrangler.toml` | Cloudflare Worker config for Python backend |

**Live URLs:**
- Backend: https://evidence-eu-api.mc146.workers.dev
- Proxy: https://evidence-eu-worker.mc146.workers.dev

### Proxy Worker (Sprint 1 — Live)
| Path | Purpose |
|------|---------|
| `evidenceeu/worker/index.ts` | TypeScript proxy — routes `/api/v1/*` to backend via Service Binding |
| `evidenceeu/worker/wrangler.toml` | Cloudflare Worker config with D1 + BACKEND service binding |

### CI/CD
| Path | Purpose |
|------|---------|
| `evidenceeu/.github/workflows/ci.yml` | GitHub Actions — lint → test → deploy (backend + proxy) on push to main |

---

## Critical Project Decisions (Don't Re-Litigate)

- **Phase 1 market:** Cross-border migrants, legal professionals, HR departments — NOT healthcare
- **Phase 2 market:** Healthcare / EHDS — architecture supports it, capstone scope excludes it
- **Odoo:** Evaluated and rejected. Do not propose as alternative or fallback.
- **Domain name:** TBD — `evidence.eu` is taken. Top contenders: `docuflow.eu`, `crosslingo.eu`, `paperbridge.eu`

---

## Planned Tech Stack (Sprint 1+)

| Layer | Technology | Notes |
|-------|-----------|-------|
| Frontend | React/Next.js or Flutter | Ahmed's call; Flutter leverages his expertise |
| Backend | Python / FastAPI + SSE | Streaming results to frontend |
| RAG | Vectorize Hindsight | Self-hosted via Docker; 4-way hybrid search |
| OCR | Mistral OCR + Tesseract fallback | Tesseract only if Mistral unavailable |
| Translation | BabelDOC (DocLayout-YOLO) | Layout-preserving; evaluate Doclingo/BelinDoc in Sprint 2 |
| Secure Comms | Matrix protocol | TI-Messenger compatible; gematik-approved for German healthcare |
| Infra | Cloudflare Pages + Workers + AI Gateway + Vectorize + D1 | Apply for Students tier at cloudflare.com/students with @quantic.edu |
| CI/CD | GitHub Actions | Required by capstone rubric |
| Task Board | Trello or GitHub Projects | Required by capstone rubric |

---

## Cloudflare Setup Gotcha

The Students program (`cloudflare.com/students`) is officially US `.edu` only, but Quantic is a US-accredited institution. Apply with `@quantic.edu` — it likely qualifies. Worst case: the free tier (Workers, Pages, AI Gateway) is sufficient for the entire capstone.

**Cloudflare AI Gateway** is free on ALL plans with no per-call fee. Use it as the LLM proxy from day one.

---

## Architecture Diagrams

Four tldraw JSON payloads in `diagrams/`. Rendered via tldraw MCP server at `http://127.0.0.1:3000`.

| File | Diagram |
|------|---------|
| `diagram1-main-architecture.json` | Full system overview |
| `diagram2-doc-processing.json` | Upload → OCR → BabelDOC → output pipeline |
| `diagram3-rag-hindsight.json` | Query → embed → hybrid search → LLM → citation |
| `diagram4-cloudflare-edge.json` | Cloudflare Pages → Workers → AI Gateway → Vectorize → D1 |

**tldraw MCP gotcha:** Shapes must be created in the store BEFORE arrows can bind to them. Always send shapes batch first, arrows batch second. Arrow bindings use `startElementId`/`endElementId` referencing shape IDs.

---

## Sprint Plan

| Sprint | Dates | Focus |
|--------|-------|-------|
| Sprint 1 | May 18 – Jun 14 | Cloudflare infra, RAG pipeline, EU public document indexing (1 language) |
| Sprint 2 | Jun 15 – Jun 28 | BabelDOC translation pipeline, web frontend, SSE streaming, end-to-end demo |
| Sprint 3 | Jun 29 – Jul 12 | Matrix protocol, cross-border doc viewer, testing, documentation, final polish |

---

## Capstone Rubric Requirements (Non-Negotiable)

- GitHub repo shared with `quantic-grader`
- Deployed web app (Cloudflare Pages + Workers satisfies this)
- Trello or GitHub Projects task board
- Design and testing document
- GitHub Actions CI/CD
- Minimum 3 sprints
- 15-20 min recorded demo — all 4 members on camera with government-issued ID
- Sprint review recordings at end of each sprint

---

## Advisory Contacts

| Person | Org | Status | What They Can Help With |
|--------|-----|--------|------------------------|
| Chris Latimer | Vectorize (Hindsight founder) | 🟡 Outreach ready (use updated non-clinical framing) | RAG architecture, Hindsight multilingual setup |
| Maria Sukhareva | AI Realist, Nuremberg | 🟡 Outreach ready (use updated non-clinical framing) | Multilingual NLP, German market, BabelDOC feasibility |
| Dr. Robert Steele | Quantic Faculty | 🟡 Schedule via Calendly | Capstone scope, rubric, grading expectations |

**Outreach messages are in `conversations-tracker.md`.** The Chris and Maria messages still use the old clinical framing — update them to cross-border document framing before sending (see Turn 32 prompt in session history).

---

## When Editing use-case.md

- **v3.0 is the canonical version.** Do not revert to clinical framing.
- Section 10 (Odoo) should frame it as "evaluated and rejected," not "viable fallback."
- Do not add healthcare features to the MVP scope — architecture supports it, capstone does not build it.
- Only 3 languages in MVP: English, German, French.

---

## NotebookLM Video

Two prompts exist (Explainer and Cinematic) from session history. Source list of 15+ links compiled. When regenerating: add the instruction "Phase 1 is cross-border document users, NOT healthcare" to the custom instructions field to prevent the video from defaulting to the old clinical framing.

---

## Model Recommendations (for document/diagram tasks)

| Task | Model |
|------|-------|
| Editing use-case.md / conversations-tracker.md | **Kimi K2.6** (best instruction-following on structured markdown) |
| tldraw diagram JSON generation | **Kimi K2.6** |
| Logic review / second pass | **DeepSeek V4 Pro** |
| Fast iteration drafts | **MiniMax M2.7 HighSpeed** |
| This workspace (AdaL) | File ops, planning, prompts, coordination |

---

## Essential Commands

All tasks are consolidated in the root `Makefile`:

```bash
# Development (full stack via Docker Compose)
make dev

# Linting & Formatting
make lint               # Ruff (backend) + ESLint (frontend)
make format             # Ruff + Prettier

# Testing
make test-backend       # pytest inside container
make test-frontend      # Vitest
make test-e2e           # Playwright
```

### Single backend test
```bash
cd evidenceeu/backend
uv run pytest tests/path/to/test_file.py::test_name -v
```

### Deploy (CI auto-deploys on push to main)
```bash
cd evidenceeu/backend && npx wrangler deploy   # Python Worker
cd evidenceeu/worker  && npx wrangler deploy   # Proxy Worker
```

### Critical Gotchas
- **Use `uv`** for Python deps — not pip. CI uses `uv` for fast installs.
- **No disk writes** — backend runs in Pyodide (Cloudflare Python Worker). All uploads processed in-memory only.
- **No direct LLM URLs** — CI has a `grep` check (REM-8) that fails the build if Mistral/OpenAI/etc. URLs appear outside `app/integrations/gateway.py`. All LLM calls must go through Cloudflare AI Gateway.
- **Dep groups** — `pyproject.toml` has optional groups: `rag`, `ocr`, `translation`, `workers`. Cloudflare deploy uses `workers` group. Local dev may need all groups.

---

## Architecture: Request Flow

```
Browser
  │
  ▼
Cloudflare Pages (Next.js frontend)
  │  /api/v1/*
  ▼
Proxy Worker  (evidenceeu/worker/index.ts)       ← TypeScript; D1 binding; routes to backend
  │  Service Binding: BACKEND
  ▼
API Worker    (evidenceeu/backend/app/worker.py)  ← Python WorkerEntrypoint; bridges CF bindings to FastAPI
  │
  ▼
FastAPI app   (evidenceeu/backend/app/main.py)    ← GDPR middleware → routers → services
```

**Key integration points:**
- Proxy → API Worker via **Service Binding** (not HTTP) — defined in `worker/wrangler.toml`
- `worker.py` injects `app` into `sys.modules` to fix Wrangler's bundle flattening (do not remove)
- All LLM calls → `app/integrations/gateway.py` → Cloudflare AI Gateway (CI-enforced)
- `GDPRConsentMiddleware` runs on every request; missing consent headers → `451 Unavailable For Legal Reasons`

---

## Key Entry Points

| Subsystem | Entry Point | Notes |
|-----------|------------|-------|
| Backend (local) | `evidenceeu/backend/app/main.py` | FastAPI app, lifespan events |
| Backend (Cloudflare) | `evidenceeu/backend/app/worker.py` | WorkerEntrypoint + sys.modules injection |
| Proxy Worker | `evidenceeu/worker/index.ts` | Routes `/api/v1/*` to BACKEND binding |
| CI/CD | `evidenceeu/.github/workflows/ci.yml` | lint → test → deploy on push to main |

## Config Files

| File | Purpose |
|------|---------|
| `evidenceeu/backend/wrangler.toml` | Python Worker config |
| `evidenceeu/worker/wrangler.toml` | Proxy config (D1 + BACKEND service binding) |
| `evidenceeu/backend/pyproject.toml` | Python deps, dep groups, hatchling build |

## CI/CD Pipeline

1. **Backend**: Ruff → MyPy → REM-8 security grep → pytest + Codecov
2. **Frontend**: ESLint → Prettier → Vitest → production build
3. **Deploy** (main only): Python Worker → Proxy Worker → set CF Secrets

**Secrets needed in GitHub**: `CF_API_TOKEN`, `CF_ACCOUNT_ID`, `APP_SECRET_KEY`, `FASTAPI_ORIGIN`

---

## Active API Endpoints

| Method | Path | Status |
|--------|------|--------|
| GET | `/api/v1/health` | ✅ Live |
| POST | `/api/v1/documents/` | ✅ Live (multipart PDF/DOCX/PNG, in-memory only) |
| GET | `/api/v1/search/` | 🟡 SSE stub — real results in Sprint 2 (Hindsight RAG) |
