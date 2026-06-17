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

## Design Before Implementation (QRSPI)

Before writing code for any task, follow this process:

1. **Product design** — What does this feature do for the user? Success criteria? Scope boundaries?
2. **Technical design** — Function signatures, API contracts, component props, test seams, module layout. Ask architecture questions before choosing patterns (e.g., "Should this use a new endpoint or extend an existing one?"). Do NOT start implementation until this is confirmed.
3. **Plan** — Step-by-step in what order to build and test.
4. **Implement** — Write code, following the design exactly. If the design proves wrong mid-implementation, stop and revise the design first.

Each PR must include a **"Deviations from plan"** section noting where implementation diverged from spec and why.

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
| D1 migrations not applied | New migration SQL isn't added to CI deploy step | Add `wrangler d1 migrations apply` step to `.github/workflows/ci.yml` |
| `wrangler deploy` breaks on API change | `compatibility_date` is stale (2024-05-02) | Bump cautiously — test locally first, then update all 3 wrangler.toml files |
| CI token verification fails | `CLOUDFLARE_API_TOKEN` expired or is a Global API Key | Regenerate a scoped API token in Cloudflare dashboard; CI verifies via `/user/tokens/verify` |
| `_headers` file changes not reflected | `frontend/public/_headers` edited but frontend not redeployed | `_headers` is read at Pages deploy time; run deploy CI again |
| D1 `migrations apply` creates tracking table on first run | Existing DB has tables from prior `execute --file` | First run is safe — all SQL uses `IF NOT EXISTS`; `d1_migrations` table tracks future migrations |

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
cd backend && uv run --group workers pywrangler deploy
cd worker  && npx wrangler deploy --env production
cd frontend && npx wrangler pages deploy out --project-name evidence-eu-frontend --branch main
```

---

## Project Decisions (Don't Re-Litigate)

- **Phase 1 market:** Cross-border migrants, legal professionals, HR — NOT healthcare
- **Phase 2 market:** Healthcare / EHDS — architecture supports it, capstone excludes it
- **Odoo:** Evaluated and rejected
- **3 languages in MVP:** English, German, French

---

## When Editing use-case.md

- v3.0 is canonical. Do not revert to clinical framing.
- Section 10 Odoo = "evaluated and rejected," not "viable fallback."
- Do not add healthcare features to MVP scope.

---

## Task Status (current sprint)

See `docs/current-sprint.md` — open GitHub issues, ClickUp tasks, and Sprint 2/3 status. Update this doc when task status changes.

---

## Context Shards (per-subdirectory instructions)

| Directory | File | When to read |
|-----------|------|-------------|
| `backend/` | `backend/AGENTS.md` | Writing Python/Pyodide code, adding endpoints, modifying services |
| `frontend/` | `frontend/AGENTS.md` | Writing React/Next.js/Tailwind code, Storybook stories |

---

## Reference Docs (read on demand)

| Doc | When to read |
|-----|-------------|
| `use-case.md` | Product decisions, feature scope |
| `docs/design-and-testing.md` | Testing strategy, architecture details |
| `docs/requirements.md` | SRS spec |
| `docs/adr/` | Architecture decision records (11 total) |
| `docs/current-sprint.md` | Current sprint task status |
| `docs/testing/` | Test cases, benchmark results |
| `diagrams/*.json` | tldraw architecture diagrams |
