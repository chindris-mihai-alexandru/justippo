# AGENTS.md

Runtime instruction set for AI coding agents. Every line prevents a mistake or tells you how to verify your work.

---

## Project Overview

**EvidenceEU** — Multilingual document intelligence platform for cross-border document users in Europe (NOT healthcare). MSSE Capstone, Quantic School of Business and Technology. Deadline: Jul 12, 2026.

**Team:** Mihai Chindriș (PO/Dev), Ahmed Hassan (Frontend), Karen Mariano (Translation/UX), Akira Dheena (QA/Docs)

---

## Boundaries

### ALWAYS
- Run `make lint` before committing
- Run `make test-backend` or `cd backend && uv run pytest <test> -v` before committing
- Use `uv` for Python deps (not pip)
- Route all LLM calls through `app/integrations/cloudflare/gateway.py`

### ASK FIRST
- Modifying `worker.py` (sys.modules injection — do not remove)
- Changing `wrangler.toml` files
- Adding new Python dependencies
- Modifying GDPR middleware or consent flow

### NEVER
- Direct LLM API URLs outside `app/integrations/cloudflare/gateway.py` (CI enforces via REM-8 grep)
- Disk writes in backend — runs in Pyodide (Cloudflare Python Worker), in-memory only
- Propose Odoo as alternative or fallback (evaluated and rejected)
- Add healthcare features to MVP scope (architecture supports it, capstone does not build it)
- Revert use-case.md to clinical framing (v3.0 is canonical, cross-border only)

---

## Architecture

```
Browser → Cloudflare Pages (Next.js) → Proxy Worker (worker/index.ts) → API Worker (backend/app/worker.py) → FastAPI (backend/app/main.py)
```

- Proxy → API Worker via **Service Binding** (not HTTP) — defined in `worker/wrangler.toml`
- `worker.py` injects `app` into `sys.modules` to fix Wrangler's bundle flattening
- All LLM calls → `app/integrations/cloudflare/gateway.py` → Cloudflare AI Gateway (CI-enforced)
- `GDPRConsentMiddleware` runs on every request; missing consent headers → `451 Unavailable For Legal Reasons`

---

## Key Entry Points

| What | File |
|------|------|
| FastAPI app (local) | `backend/app/main.py` |
| FastAPI app (Cloudflare) | `backend/app/worker.py` |
| Proxy Worker | `worker/index.ts` |
| CI/CD | `.github/workflows/ci.yml` |
| Backend config | `backend/app/core/config.py` |
| Feature flags | `backend/app/core/dependencies.py` |

---

## Gotchas (Symptom → Cause → Fix)

| Symptom | Cause | Fix |
|---------|-------|-----|
| `wrangler deploy` fails with bundling error | `worker.py` sys.modules injection removed | Restore the injection block in `worker.py` |
| CI fails with "direct LLM URL detected" | URL outside `app/integrations/cloudflare/gateway.py` | Move URL to cloudflare/gateway.py, import from there |
| `docker compose config` errors on missing `.env` | `frontend/.env.local` doesn't exist | Create stub: `NEXT_PUBLIC_API_URL=http://localhost:8000` |
| Hindsight crashes with "LLM API key required" | Docker Compose `.env` doesn't inject into containers | Add `env_file: - ./.env` to hindsight service in `docker-compose.yml` |
| pytest fails with import errors | Wrong dep group installed | Backend uses `workers` group for deploy, full groups for local dev |
| Backend 451 on all requests | Missing `X-GDPR-Consent` header | Include consent header in requests (see middleware.py) |

---

## Essential Commands

```bash
make dev                # Full stack via Docker Compose
make lint               # Ruff (backend) + ESLint (frontend)
make format             # Ruff + Prettier
make test-backend       # pytest in container
make test-frontend      # Vitest
make test-e2e           # Playwright
```

### Single backend test
```bash
cd backend && uv run pytest tests/path/to/test_file.py::test_name -v
```

### Deploy (CI auto-deploys on push to main)
```bash
cd backend && npx wrangler deploy
cd worker  && npx wrangler deploy
```

---

## CI/CD Pipeline

1. **Backend**: Ruff → MyPy → REM-8 security grep → pytest + Codecov
2. **Frontend**: ESLint → Prettier → Vitest → production build → Storybook → Chromatic → Playwright
3. **Deploy** (main only): Python Worker → Proxy Worker → CF Pages

**GitHub Secrets**: `CF_API_TOKEN`, `CF_ACCOUNT_ID`, `APP_SECRET_KEY`, `FASTAPI_ORIGIN`

---

## Project Decisions (Don't Re-Litigate)

- **Phase 1 market:** Cross-border migrants, legal professionals, HR — NOT healthcare
- **Phase 2 market:** Healthcare / EHDS — architecture supports it, capstone excludes it
- **Odoo:** Evaluated and rejected
- **3 languages in MVP:** English, German, French
- **Domain name:** TBD (`evidence.eu` taken)

---

## When Editing use-case.md

- v3.0 is canonical. Do not revert to clinical framing.
- Section 10 Odoo = "evaluated and rejected," not "viable fallback."
- Do not add healthcare features to MVP scope.

---

## GitHub Issues — Open (18)

### Sprint 2 (12 open)

| # | Title | Assignees | Status |
|---|-------|-----------|--------|
| #11 | UI wireframes | Ahmed, Akira, Karen | Open |
| #14 | BabelDOC translation pipeline | Karen | Open |
| #15 | Mistral OCR + Tesseract fallback | Mihai, Akira | Reopened |
| #18 | Multilingual output viewer | Ahmed | Open |
| #20 | Translation accuracy test cases | Akira, Karen | Reopened |
| #21 | End-to-end demo: EN→DE pipeline | Mihai, Ahmed, Karen | Open |
| #32 | Domain glossary management | Karen | Open |
| #37 | 3-way OCR benchmark | Akira | Reopened |
| #40 | Review & finalize SRS | All | Open |
| #42 | AGPL vs Proprietary (ADR-008) | All | Open |
| #45 | BabelDOC sidecar runtime | Mihai, Karen | Open |
| #46 | Licensing follow-up (depends on #42) | Mihai, Karen | Open |

### Sprint 3 (6 open)

| # | Title | Assignees | Status |
|---|-------|-----------|--------|
| #24 | Cross-border document comparison view | Ahmed | Open |
| #26 | Security review & GDPR compliance | Mihai, Karen | Open |
| #27 | Final Design & Testing document | Akira, Karen, Mihai | Open |
| #28 | Production deploy (final) | Mihai, Ahmed | Open |
| #29 | Record 15–20 min demo | All | Open |
| #30 | Final code freeze & submission | Mihai | Open |

---

## ClickUp — Sprint 2 (18 tasks) & Sprint 3 (13 tasks)

**Sprint 2 list:** `901218355210` | **Sprint 3 list:** `901218355212` | **Space:** `90121672895`

### Sprint 3 Status

| Status | Tasks |
|--------|-------|
| ✅ Complete (5) | A11y CI, Perf testing, Favicon, DE+FR seeding, Matrix integration |
| 🔄 In Progress (2) | Design & Testing doc, Security review |
| 📋 To Do (6) | Code freeze, Demo recording, Prod deploy, Cross-border view, Sprint 3 review, AGPL decision |

---

## Config Files

| File | Purpose |
|------|---------|
| `backend/wrangler.toml` | Python Worker config |
| `worker/wrangler.toml` | Proxy config (D1 + BACKEND service binding) |
| `frontend/wrangler.toml` | Pages config |
| `backend/pyproject.toml` | Python deps, dep groups, hatchling build |
| `docker-compose.yml` | Local dev stack (backend + Hindsight + proxy) |
| `.env` (root) | Docker Compose interpolation — canonical Groq key here |
| `backend/.env` | Backend runtime — must match root `.env` |

---

## Capstone Rubric (Non-Negotiable)

- GitHub repo shared with `quantic-grader`
- Deployed web app (Cloudflare Pages + Workers)
- Task board (ClickUp)
- Design and testing document
- GitHub Actions CI/CD
- Minimum 3 sprints
- 15–20 min recorded demo — all 4 on camera with government-issued ID
- Sprint review recordings

---

## Advisory Contacts (for reference only)

| Person | Org | Topic |
|--------|-----|-------|
| Chris Latimer | Vectorize (Hindsight) | RAG architecture |
| Maria Sukhareva | AI Realist, Nuremberg | Multilingual NLP, German market |
| Dr. Robert Steele | Quantic Faculty | Capstone scope, grading |

Outreach templates in `conversations-tracker.md`. Update clinical framing to cross-border before sending.

---

## Reference Docs (read on demand)

| Doc | When to read |
|-----|-------------|
| `use-case.md` | Product decisions, feature scope |
| `docs/design-and-testing.md` | Testing strategy, architecture details |
| `docs/requirements.md` | SRS spec |
| `docs/adr/` | Architecture decision records (11 total) |
| `docs/submission/pre-freeze-checklist.md` | Submission readiness |
| `docs/testing/` | Test cases, benchmark results |
| `diagrams/*.json` | tldraw architecture diagrams |
