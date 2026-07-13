# Performance Test Report — `/api/v1/search/` SSE Endpoint

**Latest load run:** 2026-07-13

**Target:** `https://evidence-eu-worker.mc146.workers.dev`

**Protocol:** Server-Sent Events (SSE)
**Path:** Cloudflare proxy Worker → API Worker → Hindsight Cloud → Apertus answer generation

> The controlled live-Hindsight runs on 2026-07-13 supersede the 2026-07-10 stub-path
> baseline for NFR-01 and NFR-02. The real path currently misses both thresholds.

## 1. Test design

The Locust scenario uses 15 English, German, and French fixtures across legal, administrative,
multilingual, and edge-case categories. It matches the browser `EventSource` contract: `q`,
`top_k`, `language`, and `gdpr_consent` are query parameters, and only `Accept: text/event-stream`
is sent as a header.

Production was warmed with `GET /api/v1/health/` and `GET /api/v1/health/pipeline` before testing;
both returned healthy. Locust ran with true streaming response handling via `uv run --with locust`.

| Run | Purpose | Ramp | Duration |
|-----|---------|------|----------|
| 10 VUs | NFR-01 normal load | 2 users/s | 60s |
| 50 VUs | NFR-02 capacity | 5 users/s | 60s |

## 2. Live-Hindsight results — 2026-07-13

| Run | Completed | Failures | TTFB p50 / p95 / p99 | Full stream p50 / p95 / p99 | Requirement | Status |
|-----|-----------|----------|------------------------|----------------------------------|-------------|--------|
| 10 VUs | 97 | 0 (0.00%) | 0.922s / 9.753s / 12.453s | 3.528s / 11.486s / 14.880s | NFR-01: p95 ≤5s | ❌ |
| 50 VUs | 573 | 225 (39.27%) | 1.136s / 7.423s / 11.575s | 2.606s / 9.834s / 15.647s | NFR-02: errors <1% | ❌ |

Legal queries were the slowest category. The 10-VU run had no errors, so its latency failure is
not an artifact of failed streams or the 50-user capacity test.

### 2.1 Capacity failure diagnosis

A separate 50-VU diagnostic run captured SSE error payloads. It completed 225 streams with 153
failures; every captured failure reported Hindsight Cloud `429 Too Many Requests` from:

```text
/v1/default/banks/evidence-eu-docs/memories/recall
```

This isolates the NFR-02 failure from Cloudflare routing, GDPR consent, SSE parsing, and Apertus.
The application remediation is bounded, jittered retry for recall 429 responses while honouring
`Retry-After`. A post-deployment rerun must quantify its effect. If sustained traffic still exceeds
the managed-service quota, meeting NFR-02 requires a Hindsight capacity or hosting-plan change;
retries cannot create upstream capacity.

## 3. Historical transport-only baseline — 2026-07-10

The earlier production run completed 1,842 requests at 50 VUs with 0 failures, TTFB p95 81.0ms,
and full-stream p95 82.6ms. At that time the endpoint returned the near-instant Sprint-1 fallback
stream, not Hindsight retrieval or generated answers. It remains useful as Cloudflare/SSE transport
evidence but must not be cited as live-RAG latency or capacity evidence.

## 4. Direct functional verification — 2026-07-13

A single request for `residence permit renewal` returned HTTP 200, three real Hindsight results,
12 streamed `answer_chunk` events, and one terminal `done` event. TTFB was 7.599s and full-stream
time was 8.185s. This verifies functionality but is not percentile evidence.

## 5. Findings and next actions

| Finding | Severity | Next action |
|---------|----------|-------------|
| 10-VU full-stream p95 is 11.486s | High | Profile Hindsight recall separately from answer generation before changing retrieval quality or the NFR |
| 50-VU error rate is 39.27%, caused by Hindsight 429s | High | Deploy bounded retry, rerun, then request provider capacity if the quota still blocks NFR-02 |
| Historical 0% error result used a stub | High | Label it transport-only everywhere |
| Legal queries dominate the slow tail | Medium | Use category percentiles during stage-level profiling |

## 6. Reproduction

```bash
# Normal-load latency
uv run --with locust locust -f tests/benchmark/locustfile.py \
  --headless -u 10 -r 2 --run-time 60s \
  --host https://evidence-eu-worker.mc146.workers.dev --only-summary

# Capacity
uv run --with locust locust -f tests/benchmark/locustfile.py \
  --headless -u 50 -r 5 --run-time 60s \
  --host https://evidence-eu-worker.mc146.workers.dev --only-summary
```

## 7. Conclusion

The production live-RAG path is functional but currently meets neither performance NFR. NFR-01
fails at normal load with 11.486s full-stream p95. NFR-02 fails at capacity with 39.27% errors,
diagnosed as Hindsight Cloud rate limiting. Issue #75 should remain open until the retry change is
deployed and the same scenarios are rerun. Persistent 429s are an explicit provider-capacity
dependency; the latency failure needs stage-level profiling rather than a cold-start exclusion.

## Deviations from plan

- The initial 50-VU run exposed opaque SSE errors, so the benchmark was extended to capture the
  upstream error payload and a short diagnostic rerun was added.
- Datadog evidence remains deferred because the team invitation is still pending.
