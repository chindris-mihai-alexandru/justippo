# Hindsight (RAG) Production Runbook

Status: **backend code ready, production wiring incomplete.** The RAG pipeline
(`backend/app/services/rag_service.py`) is fully implemented, but the deployed
API Worker points at `http://localhost:8600`, which is unreachable from the
Cloudflare edge. Until the steps below are done, `GET /api/v1/search/` returns
an empty result set (no sources, empty answer) instead of grounded RAG output.

**Hosting decision:** Hindsight runs on **Hindsight Cloud** (managed SaaS) —
see [ADR-016](../adr/ADR-016-hindsight-hosting-strategy.md). This is pure HTTP
wiring (no `rag_service.py` change) and stays reversible to self-host / BYOC
later. Hindsight **cannot** run inside Cloudflare Workers (Pyodide) — it is a
~9 GB stateful image (torch, embedded Postgres, disk, threading), the same
constraint class as `sentry-sdk`/BabelDOC. It also cannot run durably on
Cloudflare **Containers** in default `pg0` mode, because container disks are
**ephemeral** and the seeded corpus would be wiped on restart.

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

**Chosen path (ADR-016): Hindsight Cloud (managed SaaS).** Sign up at
`ui.hindsight.vectorize.io/signup`, then copy the API base URL and create an
API key (Account → API Keys). No infrastructure to run; scales to zero cost
when idle; free starting credits cover the capstone corpus (see Cost below).

> **Secret hygiene:** the API key is a **secret**. It goes in only via
> `wrangler secret put HINDSIGHT_ACCESS_KEY` (step 2). Never paste it into
> `wrangler.toml`, this runbook, an ADR, or any tracked file. If a key is ever
> exposed in plaintext (chat, screen share, logs), **rotate it** in the
> dashboard before production use.

Alternative hosts (only if EU data residency or high Retain volume later rules
out Cloud — see ADR-016): full image + persistent volume on Fly.io (Frankfurt) /
Render / a VPS, or Cloudflare Containers **with an external EU Postgres**
(never `pg0` — ephemeral disk). Any host must expose the `/v1/recall` and
`/v1/memories` endpoints the client calls (see `_HindsightHttpClient` in
`rag_service.py`).

Confirm it answers:

```bash
curl -sS https://<your-hindsight-host>/v1/recall \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <HINDSIGHT_ACCESS_KEY>" \
  -d '{"bank_id":"evidence-eu-docs","query":"test","budget":"high","include_chunks":true,"max_tokens":128}'
```

Expect HTTP 200 with a JSON body containing a `results` array.

EvidenceEU defaults recall to Hindsight's documented `mid` search depth and a
4096-token response limit. Override `HINDSIGHT_RECALL_BUDGET` (`low`, `mid`, or
`high`) and `HINDSIGHT_RECALL_MAX_TOKENS` only as a measured quality/latency
tradeoff; the public EvidenceEU search contract does not change.

### 2. Point the API Worker at it

Edit `backend/wrangler.toml` `[vars]` (after approval):

```toml
# was: HINDSIGHT_API_URL = "http://localhost:8600"
HINDSIGHT_API_URL = "https://<your-hindsight-host>"
```

The access key is stored as a **secret**, never a var. It is already wired end
to end (ADR-016):

- GitHub repo secret `HINDSIGHT_ACCESS_KEY` — set (2026-07-12).
- CI pushes it on deploy — `.github/workflows/ci.yml` "Push secrets to backend
  Worker" (`wrangler secret put HINDSIGHT_ACCESS_KEY --name evidence-eu-api`).
- Bound into `os.environ` — `_ENV_BINDINGS` in `backend/app/worker.py`.
- Read by settings — `HINDSIGHT_ACCESS_KEY` field in `backend/app/core/config.py`
  (empty = no auth header; consumed in `rag_service.py`).

So on the next push to `main`, the key reaches the live Worker automatically. To
push it out-of-band (requires a valid `CLOUDFLARE_API_TOKEN`):

```bash
cd backend && printf '%s' "$HINDSIGHT_ACCESS_KEY" | \
  uv run --group workers pywrangler secret put HINDSIGHT_ACCESS_KEY
```

> If the key is ever exposed in plaintext, **rotate it** in the Hindsight
> dashboard (Account → API Keys), then update the GitHub secret:
> `gh secret set HINDSIGHT_ACCESS_KEY`.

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

## Cost (Hindsight Cloud)

No perpetual free tier — pay-as-you-go with **free starting credits** (1 credit
= $1); `HTTP 402` when the balance hits $0. Rates effective 2026-07-06:

| Operation | Unit | Rate | Notes |
|-----------|------|------|-------|
| Retain (ingest) | per M input tokens | $10.00 | The cost driver — LLM extraction on ingest |
| Recall (query) | per M output tokens | $0.75 | Per search — negligible |
| Reflect | per call | $0.05 | Not on the core search path |
| Iris (enhanced extract) | per M output tokens | $7.50 | **Opt-in** — use Standard extraction to avoid |
| Storage | per M tokens / mo | $0.25 | First 30 days free; never deleted |

**Capstone usage ≈ $0** — a small synthetic corpus (~500K tokens retained ≈ ~$5,
one-time) plus near-free recalls fits inside the free starting credits. Use
**Standard** (not Iris) extraction. Long-run cost scales with Retain volume; that
is the trigger to revisit self-host / BYOC or negotiate startup credits.

## GDPR

- Vectorize is **US-headquartered** → CLOUD Act / Schrems II exposure for EU
  personal data, despite SOC 2 Type II + encryption at rest/in transit.
- **Capstone:** acceptable — corpus is synthetic public EU regulation text (no
  PII); query text is never logged (only a truncated SHA-256 `q_hash`).
- **Production with real user documents (PII):** requires EU data residency →
  Enterprise **BYOC / on-prem** tier or EU self-host. Same Hindsight API, so it
  is a config swap, not a rewrite (ADR-016). Raise with Chris Latimer alongside
  the startup-program request (ADR-007).

## Notes

- **No-op / graceful degradation:** if Hindsight is unreachable, the pipeline
  should degrade without 500s. Answer generation (Apertus) is already a no-op
  when `HF_API_TOKEN` is empty — search returns chunks only.
- **Do not** switch `VECTOR_DB_PROVIDER` to `cloudflare` as a shortcut — the
  Vectorize path is intentionally not implemented in `rag_service.py`.
- **GDPR:** raw query text is never logged; only a truncated SHA-256 hash
  (`q_hash`) is emitted for correlation (`rag_service.py` `query()`).
