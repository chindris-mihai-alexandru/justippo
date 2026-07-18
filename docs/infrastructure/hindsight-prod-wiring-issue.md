# Issue: Wire Hindsight (RAG) in production

**Severity:** 🔴 Blocker (core feature non-functional in prod)
**Area:** Backend / Infrastructure / Deploy
**Owner:** _unassigned_
**Full runbook:** [`hindsight-production-runbook.md`](./hindsight-production-runbook.md)

---

## TL;DR

The RAG code is done, but the deployed API Worker points `HINDSIGHT_API_URL` at
`http://localhost:8600`, which does not exist inside the Cloudflare isolate. As a
result, live `GET /api/v1/search/` cannot retrieve anything — it either returns an
empty result set or emits an application-level `error` event
(`Client error '403 Forbidden' for http://localhost:8600/v1/recall`).

To fix: **host a Hindsight instance → point the Worker at it → seed the corpus → deploy → verify.**

---

## Impact

- Search returns no real results on the live deploy (`evidence-eu-frontend.pages.dev`).
- **NFR-01** (p95 ≤ 5s) cannot be validated end-to-end (only the stub path has been measured).
- The capstone demo search flow has no guaranteed result (violates master brief §1.4).

## Evidence

- Live probe: `GET /api/v1/search/?q=...` streams the Sprint-1 stub, or a `403` from
  `localhost:8600/v1/recall` after the latest deploy.
- Load report note: `docs/testing/performance-report.md` §3.1 / §5 (RAG-not-wired blocker row).
- The value that ships to prod: `backend/wrangler.toml:14` → `HINDSIGHT_API_URL = "http://localhost:8600"`.

## Root cause (call chain)

1. `HindsightRAGService.__init__` reads `settings.HINDSIGHT_API_URL` — `backend/app/services/rag_service.py:646`.
2. Default is `http://localhost:8600` — `backend/app/core/config.py:50`.
3. `worker.py` copies `HINDSIGHT_API_URL` from Worker env into `os.environ` — `backend/app/worker.py:54` (`_ENV_BINDINGS`).
4. The prod Worker env value comes from **`backend/wrangler.toml` `[vars]` line 14**, which is still `localhost:8600`. ← the thing that must change.

Note: `HINDSIGHT_ACCESS_KEY` is now wired end to end (GitHub secret → CI `wrangler secret put` → `_ENV_BINDINGS` in `worker.py` → `config.py` field). The only remaining prod gap is the `HINDSIGHT_API_URL` value in `wrangler.toml` (ASK-FIRST) plus corpus seeding.

---

## Fix checklist

> ⚠️ `backend/wrangler.toml` is an **ASK-FIRST** file per `AGENTS.md` — get sign-off before editing.

- [x] **Hosting decided → self-hosted on Modal** (supersedes the original
      "Hindsight Cloud" choice — see the 2026-07-18 amendment in
      [ADR-016](../adr/ADR-016-hindsight-hosting-strategy.md)). Not CF Workers
      (Pyodide can't host a 9 GB stateful image) and not CF Containers on `pg0`
      (ephemeral disk wipes the corpus). The Modal deployment **embraces**
      pg0 ephemerality: `backend/scripts/modal_hindsight.py` auto-seeds the
      corpus on every cold start, so no persistent volume is needed.
- [x] **Instance provisioned** — `modal deploy backend/scripts/modal_hindsight.py`
      runs `ghcr.io/vectorize-io/hindsight:latest` as a `modal.web_server`. It
      exposes `/v1/recall` and `/v1/memories` (see `_HindsightHttpClient` in
      `rag_service.py`).
- [x] **Worker points at it** — `backend/wrangler.toml` `[vars]`:
      `HINDSIGHT_API_URL = "https://chindris-mihai-alexandru--evidence-eu-hindsight-run-hindsight.modal.run"`
      (no longer `localhost:8600`).
- [x] **Access key wired** — GitHub secret `HINDSIGHT_ACCESS_KEY` set; CI pushes
      it (`.github/workflows/ci.yml`); bound in `_ENV_BINDINGS`
      (`backend/app/worker.py`) + `HINDSIGHT_ACCESS_KEY` field in
      `backend/app/core/config.py`. Reaches the live Worker on next deploy. The
      Modal instance's tenant key is the separate `hindsight-auth` Modal secret.
- [x] **Corpus auto-seeded** — `backend/scripts/seed_hindsight.py` ingests the
      EU-regulation corpus into bank `evidence-eu-docs` on cold start, so the
      demo query returns ≥1 result (master brief §1.4). No manual ingestion.
- [x] **Deploy & verify**:
      ```bash
      # Hindsight (Modal):
      modal deploy backend/scripts/modal_hindsight.py
      # Cloudflare (backend Worker reads HINDSIGHT_API_URL from wrangler.toml):
      cd backend && uv run --group workers pywrangler deploy
      curl -sS "https://evidence-eu-worker.mc146.workers.dev/api/v1/search/?q=GDPR%20Germany&gdpr_consent=demo"
      # expect: event: result frames with real excerpts, then event: done
      ```

## Acceptance criteria

- [x] Live `/api/v1/search/?q=GDPR Germany&gdpr_consent=demo` returns ≥1 real source (no stub, no `403`).
- [x] No `event: error` referencing `localhost:8600` in the SSE stream or Worker logs.
- [ ] `docs/testing/performance-report.md` updated with an end-to-end RAG run; NFR-01 latency recorded.
- [x] `backend/wrangler.toml` no longer contains `localhost:8600`.

## Out of scope / do not

- ❌ Do **not** switch `VECTOR_DB_PROVIDER` to `cloudflare` as a shortcut — the Vectorize
      path is intentionally not implemented in `rag_service.py`.
- ❌ Do **not** change the `config.py` default just to mask the issue — prod is driven by
      `wrangler.toml`/secrets, not the default.
