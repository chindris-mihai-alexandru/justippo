/**
 * Performance Test: /api/v1/search/ SSE Endpoint — k6
 *
 * Loads query fixtures from shared queries.json (DRY).
 * Measures TTFB, full-stream duration, SSE event parsing, and error rates.
 *
 * Usage:
 *   make perf-k6                              # default: 10 VUs, 60s
 *   k6 run backend/tests/benchmark/k6_search.js --vus 50 --duration 120s
 *
 * Environment variables:
 *   K6_TARGET_HOST  — Override target (default: http://localhost:8000)
 */

import http from "k6/http";
import { check, sleep } from "k6";
import { Trend, Counter, Rate } from "k6/metrics";
import { SharedArray } from "k6/data";

// ── Shared query fixtures (DRY) ────────────────────────────────────────────────

const queries = new SharedArray("queries", function () {
  const data = JSON.parse(open("./queries.json"));
  return data.queries;
});

// ── Custom metrics ─────────────────────────────────────────────────────────────

const ttfbTrend = new Trend("sse_ttfb_ms", true);
const fullStreamTrend = new Trend("sse_full_stream_ms", true);
const eventCountTrend = new Trend("sse_event_count");
const sseErrors = new Counter("sse_errors");
const sseSuccessRate = new Rate("sse_success_rate");

// ── Options ────────────────────────────────────────────────────────────────────

const TARGET_HOST = __ENV.K6_TARGET_HOST || "http://localhost:8000";

export const options = {
  scenarios: {
    // Ramp-up: stress test pattern
    stress: {
      executor: "ramping-vus",
      startVUs: 1,
      stages: [
        { duration: "10s", target: 10 },  // Ramp up
        { duration: "40s", target: 10 },  // Sustain
        { duration: "10s", target: 0 },   // Ramp down
      ],
      gracefulRampDown: "5s",
    },
  },
  thresholds: {
    sse_ttfb_ms: ["p(95)<2000"],            // TTFB p95 < 2s
    sse_full_stream_ms: ["p(95)<5000"],     // Full stream p95 < 5s
    sse_success_rate: ["rate>0.95"],         // >95% success
    http_req_failed: ["rate<0.05"],          // <5% HTTP failures
  },
};

// ── Test function ──────────────────────────────────────────────────────────────

export default function () {
  const query = queries[__ITER % queries.length];
  const url = `${TARGET_HOST}/api/v1/search/?q=${encodeURIComponent(query.q)}&top_k=${query.top_k}`;

  const params = {
    headers: {
      Accept: "text/event-stream",
      "X-GDPR-Consent": "true",
    },
    tags: { category: query.category, language: query.language },
    timeout: "30s",
  };

  const startTime = Date.now();
  const res = http.get(url, params);
  const fullDuration = Date.now() - startTime;

  // ── Validate HTTP response ───────────────────────────────────────────────

  const httpOk = check(res, {
    "status is 200": (r) => r.status === 200,
    "content-type is SSE": (r) =>
      r.headers["Content-Type"] &&
      r.headers["Content-Type"].includes("text/event-stream"),
  });

  if (!httpOk) {
    sseErrors.add(1);
    sseSuccessRate.add(false);
    return;
  }

  // ── Parse SSE body ───────────────────────────────────────────────────────

  const body = res.body || "";
  const lines = body.split("\n");
  let eventCount = 0;
  let hasError = false;
  let hasDone = false;
  let ttfbEstimate = null;

  for (const line of lines) {
    if (line.startsWith("event: ")) {
      const eventType = line.substring(7).trim();
      if (eventType === "result") eventCount++;
      if (eventType === "error") hasError = true;
      if (eventType === "done") hasDone = true;

      // First event = approximate TTFB (k6 doesn't support true streaming)
      if (ttfbEstimate === null) {
        ttfbEstimate = res.timings.waiting;
      }
    }
  }

  // ── Record metrics ───────────────────────────────────────────────────────

  if (ttfbEstimate !== null) {
    ttfbTrend.add(ttfbEstimate);
  }
  fullStreamTrend.add(fullDuration);
  eventCountTrend.add(eventCount);

  const streamValid = check(res, {
    "SSE has done sentinel": () => hasDone,
    "SSE no error events": () => !hasError,
    "SSE has at least 1 result": () => eventCount >= 1,
  });

  if (streamValid && !hasError) {
    sseSuccessRate.add(true);
  } else {
    sseErrors.add(1);
    sseSuccessRate.add(false);
  }

  sleep(Math.random() * 1.5 + 0.5); // 0.5–2s think time
}

// ── Summary ────────────────────────────────────────────────────────────────────

export function handleSummary(data) {
  const stdout = textSummary(data, { indent: "  ", enableColors: true });
  return {
    stdout: stdout,
    "backend/tests/benchmark/k6_results.json": JSON.stringify(data, null, 2),
  };
}

// k6 built-in text summary (available in k6 ≥ 0.30)
function textSummary(data, opts) {
  // Fallback: k6 handles this internally when handleSummary is absent
  // This just returns a basic summary if the built-in isn't available
  try {
    // k6 injects this automatically
    return require("https://jslib.k6.io/k6-summary/0.0.1/index.js").textSummary(
      data,
      opts
    );
  } catch (_) {
    return JSON.stringify(data.metrics, null, 2);
  }
}
