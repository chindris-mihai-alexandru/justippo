from locust import HttpUser, between, task


class RAGQueryUser(HttpUser):
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests

    @task(3)  # Weighted task - runs 3x more often
    def search_documents(self):
        # Simulate a legal/administrative query WITH REQUIRED GDPR CONSENT
        payload = {
            "query": "What are the visa requirements for Germany?",
            "language": "en",
            "top_k": 5,
            "gdpr_consent": True  # Required for staging/prod compliance per team guidance
        }
        self.client.post(
            "/api/v1/search",
            json=payload,
            name="Search API",
            headers={"X-Test-Mode": "true"}  # Keep as safeguard; may not be needed anymore
        )

    @task(1)
    def health_check(self):
        self.client.get("/api/v1/health", name="Health Check")


# === LIVE TESTING COMMANDS (once staging is deployed) ===
# For NFR-01 (p95 latency < 3s):
# locust -f locustfile.py --host https://your-staging-url.com --headless -u 10 -t 60s --html reports/nfr01_latency.html

# For NFR-02 (error rate < 1% under load):
# locust -f locustfile.py --host https://your-staging-url.com --headless -u 50 -r 5 --run-time 60s --html reports/nfr02_error_rate.html