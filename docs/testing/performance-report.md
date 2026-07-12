# Performance Test Report — `/api/v1/search/` SSE Endpoint

**Date:** 2026-06-16 (template)  
**Latest load run:** 2026-07-10 — 50 VUs, 60s, against production (`https://evidence-eu-api.mc146.workers.dev`)  
**Author:** Mihai Chindriș  
**Sprint:** 2  
**Endpoint:** `GET /api/v1/search/?q={query}&top_k={top_k}`  
**Protocol:** Server-Sent Events (SSE)  

> ⚠️ **Read this before citing the numbers below.** The 2026-07-10 run exercised the
> **SSE transport + degraded search path**, not the full RAG pipeline. At run time the
> production `/api/v1/search/` endpoint returned the Sprint-1 fallback stream (a canned
> `result` + `done`), because the deployed Worker cannot reach a Hindsight RAG instance
> (`HINDSIGHT_API_URL` defaults to `localhost:8600`, which does not exist in the Cloudflare
> isolate). Therefore:
> - **NFR-02** (50 concurrent users, <1% errors) **is validated** at the edge/transport layer.
> - **NFR-01** (p95 latency ≤ 5s) is **not** validated for real retrieval — the latency below
>   reflects the near-instant stub, not Hindsight + Apertus. Re-run after RAG is wired in prod.

---

## 1. Test Environment

| Parameter | Value |
|-----------|-------|
| Target | `https://evidence-eu-api.mc146.workers.dev` (production) / `http://localhost:8000` (local) |
| Backend | Cloudflare Python Worker (Pyodide) — FastAPI + StreamingResponse |
| RAG Service | HindsightRAGService — **degraded/stub path at run time** (Hindsight unreachable from prod isolate) |
| Test Tools | Locust (Python) — run via `uv run --with locust`. k6 **not run** (binary not installed) |
| Query Fixtures | `backend/tests/benchmark/queries.json` — 15 queries across 4 categories |
| Concurrency | 50 VUs (virtual users), 5/s ramp, sustained for 60s |
| Network | Cloudflare edge (production `evidence-eu-api.mc146.workers.dev`) |

---

## 2. Test Categories

| Category | Queries | Purpose |
|----------|---------|---------|
| `legal` | 6 | EU directives, GDPR, cross-border worker rights |
| `administrative` | 4 | Residence permits, registration, apostille |
| `multilingual` | 2 | French/German domain queries |
| `edge_case` | 3 | Single char, long input, mixed-script Unicode |

---

## 3. Results Summary

### 3.1 Locust (Python — True Streaming SSE) — 2026-07-10, 50 VUs, 60s, production

Sample size: **1,842 requests**, 0 failures.

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| TTFB p50 | 29.2 ms | < 500 ms | ✅ |
| TTFB p95 | 81.0 ms | < 2000 ms | ✅ |
| TTFB p99 | 6502.7 ms | < 3000 ms | ❌ (cold-start isolate spin-up) |
| Full Stream p50 | 29.3 ms | < 1000 ms | ✅ |
| Full Stream p95 | 82.6 ms | < 5000 ms | ✅ |
| Full Stream p99 | 6502.8 ms | < 8000 ms | ✅ |
| Error Rate | 0.00% | < 5% | ✅ |
| Requests/sec | ~38 rps (steady state) | > 5 rps | ✅ |

**Interpretation:** Zero failures across 1,842 requests at 50 concurrent users satisfies
**NFR-02** at the edge/transport layer. The p50/p95 latencies are low because the endpoint
served the near-instant stub stream (see the warning at the top) — they are **not** a valid
measure of real RAG latency for **NFR-01**. The p99 of ~6.5s is the well-known Pyodide/Worker
cold-start (isolates spinning up under the 50-VU ramp), which is excluded from steady-state
p95 per the NFR definition.

> ⚠️ **A re-run today would report a high failure rate** — after the latest deploy the endpoint
> emits an application-level `error` event (`Client error '403 Forbidden' for
> http://localhost:8600/v1/recall`), which the Locust harness counts as a failure. This is the
> Hindsight-not-wired-in-prod blocker, not a load/concurrency regression.

### 3.2 k6 (Go — High-Throughput)

**Not run** — the `k6` binary is not installed in this environment. This run is redundant with
the Locust run above (same endpoint, same fixtures). Install via `brew install k6` and use the
reproduction command in §7 if a second-tool cross-check is required.

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| `sse_ttfb_ms` p50 | n/a | < 500 ms | ⬜ not run |
| `sse_ttfb_ms` p95 | n/a | < 2000 ms | ⬜ not run |
| `sse_ttfb_ms` p99 | n/a | < 3000 ms | ⬜ not run |
| `sse_full_stream_ms` p50 | n/a | < 1000 ms | ⬜ not run |
| `sse_full_stream_ms` p95 | n/a | < 5000 ms | ⬜ not run |
| `sse_full_stream_ms` p99 | n/a | < 8000 ms | ⬜ not run |
| `sse_success_rate` | n/a | > 95% | ⬜ not run |
| `http_req_failed` | n/a | < 5% | ⬜ not run |

---

## 4. SSE Event Structure Validation

Observed via a direct `curl -N` smoke test of the production endpoint on 2026-07-10 (stub path):

| Check | Expected | Observed | Status |
|-------|----------|----------|--------|
| Content-Type header | `text/event-stream; charset=utf-8` | `text/event-stream` | ✅ |
| `event: result` events present | ≥ 1 per stream | 1 (stub payload) | ✅ |
| `event: done` sentinel | Exactly 1, always last | 1, last | ✅ |
| No `event: error` in success path | 0 | 0 (stub run) / 1 (post-deploy, RAG unreachable) | ⚠️ see warning |
| Cache-Control: no-cache | Present | not captured this run | ⬜ |
| X-Accel-Buffering: no | Present | not captured this run | ⬜ |

---

## 5. Bottlenecks & Observations

| Area | Finding | Severity | Recommendation |
|------|---------|----------|----------------|
| **RAG not wired in prod** | Deployed Worker calls `http://localhost:8600/v1/recall` → 403; `HINDSIGHT_API_URL` is unset on the production Worker and there is no hosted Hindsight instance | 🔴 **Blocker** | Host a Hindsight instance, seed the corpus, set `HINDSIGHT_API_URL`/`HINDSIGHT_BANK_ID`/`HINDSIGHT_ACCESS_KEY` as Worker secrets, then re-run this suite |
| Pyodide Cold Start | p99 hit ~6.5s during the 50-VU ramp (isolate spin-up) | ⚠️ Medium | Excluded from steady-state p95 per NFR-01; mitigate with warm-up pings / cron keep-warm |
| Measured path | 2026-07-10 numbers reflect the SSE transport + stub, not real retrieval | ⚠️ Medium | Latency is not NFR-01 evidence until RAG is wired; error-rate IS valid NFR-02 evidence |
| SSE Backpressure | `SSE_CHUNK_DELAY_MS=0` (disabled) — no inter-event throttling | ℹ️ Info | Enable if frontend can't keep up |

---

## 6. Recommendations

1. **Re-baseline after Hindsight wiring** — Stub mode is <50ms; real RAG will be 200-2000ms
2. **Add Cloudflare Worker analytics** — Use `wrangler tail` or Analytics Engine for production percentiles
3. **Cold start mitigation** — Schedule a cron trigger or use Cloudflare Cron Workers to keep instance warm
4. **SSE timeout tuning** — Current 15s timeout may need increase for complex multilingual queries
5. **Connection pooling** — Monitor concurrent SSE connections at scale (Cloudflare Workers limit: 6 concurrent per script)

---

## 7. How to Reproduce

```bash
# Local (requires backend running on localhost:8000)
make perf-locust          # Locust: 10 users, 60s
make perf-k6              # k6: ramping 1→10 VUs, 60s

# Production
PERF_TARGET_HOST=https://evidence-eu-api.mc146.workers.dev make perf-locust
K6_TARGET_HOST=https://evidence-eu-api.mc146.workers.dev make perf-k6

# Custom parameters
locust -f backend/tests/benchmark/locustfile.py --headless -u 50 -r 10 --run-time 120s
k6 run backend/tests/benchmark/k6_search.js --vus 50 --duration 120s
```

---

## 8. Conclusion

The 2026-07-10 production load run (50 VUs, 60s, 1,842 requests) establishes **NFR-02 evidence**:
the edge/SSE transport handled 50 concurrent users with a **0.00% error rate** — comfortably
within the <1% target. The p99 cold-start spike (~6.5s) is a known Pyodide isolate behaviour and
is excluded from steady-state p95.

**NFR-01 (p95 ≤ 5s) remains unproven for the real feature.** The measured latencies reflect the
stub SSE path, because RAG is not reachable from the production Worker (`HINDSIGHT_API_URL` →
`localhost:8600`). Closing NFR-01 requires: (1) a hosted Hindsight instance, (2) a seeded corpus,
(3) the Worker secrets set, then a re-run of this suite. Until then, NFR-01 should be cited only
via the OCR benchmark (mean ~250ms) plus this transport-layer baseline — not as end-to-end RAG p95.

---

*Load run recorded 2026-07-10 against production. Next run: after Hindsight is wired in prod.*
