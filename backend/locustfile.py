import os

from locust import HttpUser, between, task

# NFR load test for the live RAG search path.
#
# Targets the SSE streaming endpoint (GET /api/v1/search/) — the real
# user-facing contract (Browser EventSource). It streams `result` events as
# soon as Hindsight recall returns (warm ~2s) and follows with `answer_chunk`
# events from the LLM. User-perceived latency = time-to-first-result, which is
# what NFR-11 ("0 user-visible search failures", full-stream p95 ≤ 15s) measures.
#
# The blocking POST /api/v1/search/ endpoint waits for the full LLM answer
# (Apertus ~12s) before returning and is NOT the latency target.


class RAGQueryUser(HttpUser):
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests

    @task(3)  # Weighted task - runs 3x more often
    def search_stream(self):
        # GDPR consent required on all non-health requests (GDPRConsentMiddleware).
        # EventSource cannot set headers, so consent travels as a query param.
        params = {
            "q": "What are the residence requirements for EU citizens?",
            "language": "en",
            "top_k": "5",
            "gdpr_consent": "demo",
        }
        # Optional header to skip LLM answer generation (recall-only path).
        # Set SKIP_ANSWER=1 for the latency-critical / capacity load runs.
        headers = {"Accept": "text/event-stream"}
        if os.environ.get("SKIP_ANSWER") == "1":
            headers["X-Skip-Answer"] = "true"
        with self.client.get(
            "/api/v1/search/",
            params=params,
            name="Search SSE",
            headers=headers,
            stream=True,
            catch_response=True,
        ) as response:
            if response.status_code != 200:
                response.failure(f"status {response.status_code}")
                return
            # Drain the SSE stream until the terminal `done` sentinel. The measured
            # latency is the full-stream time (retrieval + LLM answer generation),
            # which is what NFR-11 (full-stream p95 <= 15s) governs. Locust uses
            # urllib3 under the hood; response.raw is an HTTPResponse we read in
            # bounded chunks until `event: done` appears.
            saw_result = False
            saw_done = False
            buffer = b""
            try:
                while True:
                    chunk = response.raw.read(1024)
                    if not chunk:
                        break
                    buffer += chunk
                    text = buffer.decode("utf-8", errors="replace")
                    if "event: result" in text:
                        saw_result = True
                    if "event: done" in text:
                        saw_done = True
                        break
                    # Keep the buffer bounded to avoid unbounded growth.
                    if len(buffer) > 1_000_000:
                        buffer = buffer[-65536:]
            except Exception as exc:  # noqa: BLE001
                response.failure(f"stream read error: {exc}")
                return
            if not saw_result:
                response.failure("no result event before stream end")
            elif not saw_done:
                response.failure("stream ended without done sentinel")

    @task(1)
    def health_check(self):
        self.client.get("/api/v1/health/", name="Health Check")


# === LIVE TESTING COMMANDS ===
# For NFR-01 (p95 latency ≤ 5s, post-MVP) and NFR-11 (capstone, full-stream ≤ 15s):
#   locust -f locustfile.py --host https://evidence-eu-api.mc146.workers.dev --headless -u 10 -t 60s --html reports/nfr01_latency.html
#
# For NFR-02 (error rate < 1% under 50 users):
#   locust -f locustfile.py --host https://evidence-eu-api.mc146.workers.dev --headless -u 50 -r 5 --run-time 60s --html reports/nfr02_error_rate.html
