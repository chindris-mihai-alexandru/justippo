"""
Modal deployment for self-hosted Hindsight RAG.

Replaces Hindsight Cloud (rate-limited, HTTP 429s) with a self-hosted
instance on Modal — no rate limits, $0/month under the $30 free credit.

Prerequisites:
    1. Create Modal secrets:
       modal secret create hindsight-llm HINDSIGHT_API_LLM_API_KEY=<your-groq-or-openai-key>
       modal secret create hindsight-auth _AUTH_TOKEN=<generate-a-random-token>

    2. Deploy:
       modal deploy backend/scripts/modal_hindsight.py

    3. Update Cloudflare Worker secrets with the Modal URL + auth token.

Usage (local testing):
    modal serve backend/scripts/modal_hindsight.py

Note: pg0 uses ephemeral container storage (no Modal Volume). The bank
must be re-seeded after each cold start. For NFR tests this is fine —
the seed script runs once before the load test.
"""

import os
import subprocess

import modal

HINDSIGHT_IMAGE = "ghcr.io/vectorize-io/hindsight:latest"
HINDSIGHT_PORT = 8888

image = modal.Image.from_registry(HINDSIGHT_IMAGE)

app = modal.App("evidence-eu-hindsight")


@app.function(
    image=image,
    secrets=[
        modal.Secret.from_name("hindsight-llm"),
        modal.Secret.from_name("hindsight-auth"),
    ],
    cpu=2,
    memory=4096,
    min_containers=0,
    scaledown_window=300,
    timeout=3600,
)
@modal.web_server(port=HINDSIGHT_PORT, startup_timeout=300)
def run_hindsight() -> None:
    """Boot the Hindsight API server as a subprocess.

    Full image bundles:
      - Local BGE embedder (~130 MB) for embeddings
      - MiniLM cross-encoder (~90 MB) for reranking
      - Embedded pg0 PostgreSQL (ephemeral container storage)

    Only external dependency: an LLM API key (Groq free tier recommended).

    The container scales to 0 after 5 min of inactivity.
    """
    # Server binding
    os.environ["HINDSIGHT_API_HOST"] = "0.0.0.0"
    os.environ["HINDSIGHT_API_PORT"] = str(HINDSIGHT_PORT)

    # Stable worker identity — prevents orphaned tasks on container restart
    os.environ["HINDSIGHT_API_WORKER_ID"] = "hindsight-prod"

    # LLM: Mistral (EU-based, multilingual, free tier).
    # HINDSIGHT_API_LLM_API_KEY is injected via Modal secret "hindsight-llm".
    os.environ.setdefault("HINDSIGHT_API_LLM_PROVIDER", "openai")
    os.environ.setdefault("HINDSIGHT_API_LLM_MODEL", "mistral-small-latest")
    os.environ.setdefault("HINDSIGHT_API_LLM_BASE_URL", "https://api.mistral.ai/v1")

    # Run DB migrations on startup (embedded pg0)
    os.environ.setdefault("HINDSIGHT_API_RUN_MIGRATIONS_ON_STARTUP", "true")

    # Skip LLM connection check on startup — speeds up cold starts.
    os.environ.setdefault("HINDSIGHT_API_SKIP_LLM_VERIFICATION", "true")

    # Allow up to 300s for model loading (BGE embedder + MiniLM reranker)
    os.environ.setdefault("HINDSIGHT_API_MODEL_INIT_TIMEOUT", "300")

    # _AUTH_TOKEN is injected via Modal secret "hindsight-auth".
    # When set, Hindsight requires Bearer token on all API requests.

    # Start Hindsight API server as the hindsight user (not root).
    # PostgreSQL's initdb refuses to run as root, so we drop privileges
    # via preexec_fn before exec.
    import pwd

    pw = pwd.getpwnam("hindsight")
    os.environ["HOME"] = pw.pw_dir

    # Ensure pg0 data directory exists and is writable by hindsight user
    pg0_dir = os.path.join(pw.pw_dir, ".pg0")
    os.makedirs(pg0_dir, exist_ok=True)
    os.chown(pg0_dir, pw.pw_uid, pw.pw_gid)

    def _drop_privs() -> None:
        os.setgid(pw.pw_gid)
        os.setuid(pw.pw_uid)

    subprocess.Popen(
        ["hindsight-api"],
        env=os.environ,
        preexec_fn=_drop_privs,
    )
