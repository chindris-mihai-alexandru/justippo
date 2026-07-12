# Hindsight (RAG) Production Runbook

Status: **backend code ready, production wiring incomplete.** The RAG pipeline
(`backend/app/services/rag_service.py`) is fully implemented, but the deployed
API Worker points at `http://localhost:8600`, which is unreachable from the
Cloudflare edge. Until the steps below are done, `GET /api/v1/search/` returns
an empty result set (no sources, empty answer) instead of grounded RAG output.

---

## Symptom → Cause → Fix

| Symptom | Cause | Fix |
|---------|-------|-----|
| Live `/api/v1/search/` returns no sources / empty answer | Worker `HINDSIGHT_API_URL` = `http://localhost:8600` (unreachable from edge) | Point it at a publicly reachable Hindsight instance (steps below) |
| `httpx.ConnectError` / timeout in Worker logs on search | No Hindsight instance reachable from Cloudflare | Deploy/host Hindsight, set the URL var |
| Search works locally (Docker) but not in prod | `localhost:8600` resolves to the Docker service locally, nothing in prod | Same fix — prod needs a hosted URL |

---

## How the URL is resolved (call chain)

1. `HindsightRAGService.__init__` reads `settings.HINDSIGHT_API_URL`
   (`backend/app/services/rag_service.py`).
2. `settings.HINDSIGHT_API_URL` default is `http://localhost:8600`
   (`backend/app/core/config.py:50`).
3. In production the value comes from the Worker environment. `worker.py`
   copies `HINDSIGHT_API_URL` from the Worker env into `os.environ`
   (`_ENV_BINDINGS`, `backend/app/worker.py:54`) so pydantic-settings can read it.
4. The Worker env value is currently set by **`backend/wrangler.toml` `[vars]`
   line 14** → `HINDSIGHT_API_URL = "http://localhost:8600"`. This is the value
   that actually ships to production and must change.

Related settings (same resolution path):

- `HINDSIGHT_BANK_ID` — namespace, default `evidence-eu-docs`.
- `HINDSIGHT_ACCESS_KEY` — optional bearer token; if the hosted instance is
  protected, set it as a **Worker secret** (not a plain var).
- `VECTOR_DB_PROVIDER` — `chromadb` (default, Sprint 1 = Hindsight path) vs
  `cloudflare` (routes to a separate Vectorize service, not wired here).

---

## Fix procedure

> ⚠️ `wrangler.toml` is an **ASK-FIRST** file per `AGENTS.md`. Get sign-off
> before editing it. The commands below assume that approval.

### 1. Provision a reachable Hindsight instance

Host Hindsight somewhere the Cloudflare edge can reach over HTTPS. Options:

- A small always-on VM / container service (Fly.io, Render, a VPS) running the
  Hindsight API on a public HTTPS URL.
- Any managed host that exposes the `/v1/recall` and `/v1/memories` endpoints
  the client calls (see `_HindsightHttpClient` in `rag_service.py`).

Confirm it answers:

```bash
curl -sS https://<your-hindsight-host>/v1/recall \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <HINDSIGHT_ACCESS_KEY>" \
  -d '{"bank_id":"evidence-eu-docs","query":"test","budget":"high","include_chunks":true,"max_tokens":128}'
```

Expect HTTP 200 with a JSON body containing a `results` array.

### 2. Point the API Worker at it

Edit `backend/wrangler.toml` `[vars]` (after approval):

```toml
# was: HINDSIGHT_API_URL = "http://localhost:8600"
HINDSIGHT_API_URL = "https://<your-hindsight-host>"
```

If the instance requires auth, add the access key as a **secret** (never a var):

```bash
cd backend && uv run --group workers pywrangler secret put HINDSIGHT_ACCESS_KEY
```

Also add `HINDSIGHT_ACCESS_KEY` to `_ENV_BINDINGS` in `backend/app/worker.py`
if it is not already present (only `HINDSIGHT_API_URL` is bound today).

### 3. Seed the corpus (for the demo)

The master brief (§1.4) requires a guaranteed search result on the live deploy.
Ingest at least one reference document so a query like `GDPR Germany` returns
≥1 result. Ingestion goes through `HindsightRAGService.ingest_document()`
(sanitize → chunk → `aretain`) into bank `evidence-eu-docs`.

### 4. Deploy and verify

```bash
cd backend && uv run --group workers pywrangler deploy

# Verify (include the GDPR consent header — middleware returns 451 without it):
curl -sS "https://evidence-eu-api.mc146.workers.dev/api/v1/search/?q=GDPR%20Germany&gdpr_consent=demo"
```

Expect `event: result` frames with real source excerpts followed by
`event: done`, instead of an empty result set.

---

## Notes

- **No-op / graceful degradation:** if Hindsight is unreachable, the pipeline
  should degrade without 500s. Answer generation (Apertus) is already a no-op
  when `HF_API_TOKEN` is empty — search returns chunks only.
- **Do not** switch `VECTOR_DB_PROVIDER` to `cloudflare` as a shortcut — the
  Vectorize path is intentionally not implemented in `rag_service.py`.
- **GDPR:** raw query text is never logged; only a truncated SHA-256 hash
  (`q_hash`) is emitted for correlation (`rag_service.py` `query()`).
