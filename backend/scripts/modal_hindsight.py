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

Note: pg0 is persisted on a Modal Volume (evidence-eu-hindsight-pg0), so the
bank survives container restarts — no re-seed needed. Embedded PostgreSQL must
have exclusive ownership of that volume: Modal Volumes do not provide
distributed file locking, so this deployment is intentionally limited to one
container. To stay within Modal's $30/mo free credit we keep min_containers=0
(scale-to-zero). A keep-alive ping within scaledown_window (300s) before demos /
load tests eliminates the cold start.
"""

import os
import subprocess

import modal

HINDSIGHT_IMAGE = "ghcr.io/vectorize-io/hindsight:latest"
HINDSIGHT_PORT = 8888

# Persistent volume for the embedded pg0 PostgreSQL datastore.
# Without this, pg0 lives on ephemeral container storage and the seeded
# evidence-eu-docs bank is wiped on every scale-to-zero / restart, forcing
# a re-seed. Mounting a Volume makes the bank durable across restarts.
VOLUME_NAME = "evidence-eu-hindsight-pg0"
VOLUME_MOUNT = "/data/hindsight"

image = modal.Image.from_registry(HINDSIGHT_IMAGE)

# Persist pg0 on a Volume so the bank survives container restarts.
volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)

app = modal.App("evidence-eu-hindsight")


@app.function(
    image=image,
    secrets=[
        modal.Secret.from_name("hindsight-llm"),
        modal.Secret.from_name("hindsight-auth"),
    ],
    cpu=2,
    memory=4096,
    # Scale to zero when idle (min_containers=0) to stay within Modal's $30/mo
    # free credit — a permanently-warm 2-CPU/4GB container costs ~$57/mo, which
    # would bill ~$27/mo out of pocket. Cold starts (DB migrations + BGE embedder
    # + MiniLM reranker + pg0 boot, ~30s) are eliminated in practice by:
    #   1. The Volume below (bank survives restart — no re-seed needed), and
    #   2. A keep-alive ping within scaledown_window (300s) before demos / load
    #      tests (see AGENTS.md Demo Pipeline warm-up protocol).
    # pg0 is an embedded PostgreSQL instance stored on the mounted Modal Volume.
    # Multiple containers would each start PostgreSQL against the same data
    # directory. Modal Volumes provide neither distributed locking nor coherent
    # concurrent modification of the same files, which corrupts PostgreSQL WAL.
    # Keep one database-owning container and let its FastAPI server handle
    # concurrent HTTP requests within that process.
    min_containers=0,
    max_containers=1,
    buffer_containers=0,
    scaledown_window=300,
    timeout=3600,
    volumes={VOLUME_MOUNT: volume},
)
@modal.web_server(port=HINDSIGHT_PORT, startup_timeout=300)
def run_hindsight() -> None:
    """Boot the Hindsight API server as a subprocess.

    Full image bundles:
      - Local BGE embedder (~130 MB) for embeddings
      - MiniLM cross-encoder (~90 MB) for reranking
      - Embedded pg0 PostgreSQL (persistent via Modal Volume)

    Only external dependency: an LLM API key (Groq free tier recommended).

    At most one container runs so embedded PostgreSQL has exclusive volume
    ownership. The deployment still scales to zero when idle.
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

    # pg0 (embedded PostgreSQL) defaults to $HOME/.pg0 = /home/hindsight/.pg0.
    # Redirect it onto the persistent Volume via symlink so the bank survives
    # container restarts (no re-seed required). The symlink target lives on the
    # mounted Volume; the default config path is preserved (DRY — no pg0 env
    # var to discover or maintain).
    pg0_target = os.path.join(VOLUME_MOUNT, ".pg0")
    os.makedirs(pg0_target, exist_ok=True)
    os.chown(pg0_target, pw.pw_uid, pw.pw_gid)

    pg0_link = os.path.join(pw.pw_dir, ".pg0")
    if os.path.isdir(pg0_link) and not os.path.islink(pg0_link):
        # Pre-existing real dir (e.g. first boot before volume was attached):
        # move its contents onto the volume, then replace with the symlink.
        import shutil

        for entry in os.listdir(pg0_link):
            src = os.path.join(pg0_link, entry)
            dst = os.path.join(pg0_target, entry)
            if not os.path.exists(dst):
                shutil.move(src, dst)
        os.rmdir(pg0_link)
    if not os.path.lexists(pg0_link):
        os.symlink(pg0_target, pg0_link)
    os.chown(pg0_link, pw.pw_uid, pw.pw_gid)

    def _drop_privs() -> None:
        os.setgid(pw.pw_gid)
        os.setuid(pw.pw_uid)

    subprocess.Popen(
        ["hindsight-api"],
        env=os.environ,
        preexec_fn=_drop_privs,
    )
