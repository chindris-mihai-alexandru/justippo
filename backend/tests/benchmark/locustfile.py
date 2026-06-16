"""
Performance Test: /api/v1/search/ SSE Endpoint — Locust

Loads query fixtures from shared queries.json (DRY).
Tests SSE streaming latency: time-to-first-byte (TTFB), full-stream duration,
and validates event structure (result/error/done).

Usage:
    make perf-locust                          # default: 10 users, 60s
    locust -f backend/tests/benchmark/locustfile.py --headless \
        -u 50 -r 10 --run-time 120s --host http://localhost:8000

Environment variables:
    PERF_TARGET_HOST  — Override target (default: http://localhost:8000)
    PERF_USERS        — Number of concurrent users (default: 10)
    PERF_DURATION     — Test duration in seconds (default: 60)
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from locust import HttpUser, between, events, task
from locust.runners import MasterRunner

# ── Load shared query fixtures (DRY) ──────────────────────────────────────────

QUERIES_PATH = Path(__file__).parent / "queries.json"


def _load_queries() -> list[dict[str, Any]]:
    """Load query fixtures from shared JSON file."""
    with QUERIES_PATH.open() as f:
        data = json.load(f)
    return data["queries"]


QUERIES = _load_queries()

# ── Metrics collection ─────────────────────────────────────────────────────────

_metrics: dict[str, list[float]] = {
    "ttfb_ms": [],
    "full_stream_ms": [],
    "event_counts": [],
    "error_count": [],
}


@events.test_stop.add_listener
def _on_test_stop(environment: Any, **kwargs: Any) -> None:  # noqa: ARG001
    """Print summary metrics at test end."""
    if isinstance(environment.runner, MasterRunner):
        return  # Only print on workers/standalone

    if _metrics["ttfb_ms"]:
        ttfb = sorted(_metrics["ttfb_ms"])
        full = sorted(_metrics["full_stream_ms"])
        print("\n" + "=" * 60)
        print("SSE PERFORMANCE SUMMARY")
        print("=" * 60)
        print(f"  Samples:       {len(ttfb)}")
        print(f"  TTFB p50:      {_percentile(ttfb, 50):.1f} ms")
        print(f"  TTFB p95:      {_percentile(ttfb, 95):.1f} ms")
        print(f"  TTFB p99:      {_percentile(ttfb, 99):.1f} ms")
        print(f"  Full p50:      {_percentile(full, 50):.1f} ms")
        print(f"  Full p95:      {_percentile(full, 95):.1f} ms")
        print(f"  Full p99:      {_percentile(full, 99):.1f} ms")
        print(f"  Errors:        {len(_metrics['error_count'])}")
        print("=" * 60 + "\n")


def _percentile(data: list[float], pct: int) -> float:
    """Calculate percentile from sorted list."""
    if not data:
        return 0.0
    idx = int(len(data) * pct / 100)
    return data[min(idx, len(data) - 1)]


# ── Locust User ───────────────────────────────────────────────────────────────


class SearchSSEUser(HttpUser):
    """Simulates a user making SSE search queries."""

    wait_time = between(0.5, 2.0)
    host = os.environ.get("PERF_TARGET_HOST", "http://localhost:8000")

    def on_start(self) -> None:
        """Initialize per-instance state (avoids class-variable race condition)."""
        self._query_idx = 0

    @task
    def search_sse(self) -> None:
        """Execute an SSE search and measure TTFB + full stream time."""
        query = QUERIES[self._query_idx % len(QUERIES)]
        self._query_idx += 1

        params = {"q": query["q"], "top_k": query["top_k"]}
        start = time.perf_counter()
        ttfb: float | None = None
        event_count = 0
        has_error = False
        has_done = False

        with self.client.get(
            "/api/v1/search/",
            params=params,
            stream=True,
            catch_response=True,
            name=f"/api/v1/search/ [{query['category']}]",
            headers={"Accept": "text/event-stream", "X-GDPR-Consent": "true"},
        ) as response:
            if response.status_code != 200:
                response.failure(f"HTTP {response.status_code}")
                _metrics["error_count"].append(time.perf_counter() - start)
                return

            # Parse SSE stream
            for line in response.iter_lines():
                if ttfb is None:
                    ttfb = (time.perf_counter() - start) * 1000
                    _metrics["ttfb_ms"].append(ttfb)

                if not line:
                    continue

                decoded = line.decode("utf-8") if isinstance(line, bytes) else line

                if decoded.startswith("event: "):
                    event_type = decoded[7:].strip()
                    if event_type == "error":
                        has_error = True
                    elif event_type == "done":
                        has_done = True
                elif decoded.startswith("data: "):
                    event_count += 1

            elapsed_ms = (time.perf_counter() - start) * 1000
            _metrics["full_stream_ms"].append(elapsed_ms)
            _metrics["event_counts"].append(event_count)

            # Validate stream structure
            if not has_done:
                response.failure("SSE stream missing 'done' sentinel")
            elif has_error:
                response.failure("SSE stream contained error event")
                _metrics["error_count"].append(elapsed_ms)
            else:
                response.success()
