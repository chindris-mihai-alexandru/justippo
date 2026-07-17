"""Deploy self-hosted Hindsight RAG on Modal.

Usage:
    modal deploy backend/scripts/modal_hindsight.py

Requires Modal secrets:
    modal secret create hindsight-auth HINDSIGHT_API_TENANT_API_KEY=<token>
    modal secret create hindsight-llm HINDSIGHT_API_LLM_API_KEY=<key>
"""

from __future__ import annotations

import modal

# ── DRY: shared environment variables (non-secret config only) ──────────────
HINDSIGHT_ENV: dict[str, str] = {
    "HINDSIGHT_API_LLM_BASE_URL": "https://api.mistral.ai/v1",
    "HINDSIGHT_API_DB_POOL_MIN_SIZE": "2",
    "HINDSIGHT_API_DB_POOL_MAX_SIZE": "100",
    "HINDSIGHT_API_WORKER_POLL_INTERVAL_MS": "5000",
    "HINDSIGHT_API_EMBEDDING_MODEL": "BAAI/bge-small-en-v1.5",
    "HINDSIGHT_API_EMBEDDING_DIMENSION": "384",
    "HINDSIGHT_API_RERANKER_MODEL": "cross-encoder/ms-marco-MiniLM-L-6-v2",
    "HINDSIGHT_API_LLM_MODEL": "mistral-small-latest",
    "HINDSIGHT_API_LLM_MAX_INPUT_TOKENS": "16000",
    "HINDSIGHT_API_LLM_MAX_OUTPUT_TOKENS": "2048",
    "HINDSIGHT_API_LLM_TEMPERATURE": "0.7",
    "HINDSIGHT_API_LLM_TRACE_ENABLED": "false",
    "HINDSIGHT_API_GRAPH_RETRIEVER": "link_expansion",
    "HINDSIGHT_API_EMBEDDING_PROVIDER": "voyage",
    "HINDSIGHT_API_EMBEDDING_MODEL_TYPE": "encoder",
    "HINDSIGHT_API_ADMIN_ENABLED": "false",
    "HINDSIGHT_API_SKIP_LLM_VERIFICATION": "false",
}

app = modal.App("evidence-eu-hindsight")

# Official Hindsight Docker image + gosu for privilege drop.
# The image runs as root; pg0's initdb refuses root.  We install gosu
# and create a non-root user so the server can start embedded PostgreSQL.
image = (
    modal.Image.from_registry("ghcr.io/vectorize-io/hindsight:latest")
    .apt_install("gosu")
    .run_commands("useradd -m -s /bin/bash hindsight || true")
    .env(HINDSIGHT_ENV)
)


@app.function(
    image=image,
    secrets=[
        modal.Secret.from_name("hindsight-auth"),
        modal.Secret.from_name("hindsight-llm"),
    ],
    cpu=2,
    memory=4096,
    timeout=3600,
    min_containers=0,
    max_containers=1,
    enable_memory_snapshot=True,
    scaledown_window=600,
)
@modal.web_server(port=8600, startup_timeout=300)
def run_hindsight():
    import os
    import subprocess

    # Drop from root to 'hindsight' so pg0's initdb can run.
    # gosu preserves environment variables.
    # Modal secrets inject HINDSIGHT_API_TENANT_API_KEY and
    # HINDSIGHT_API_LLM_API_KEY into os.environ at runtime.
    subprocess.Popen(
        ["gosu", "hindsight", "hindsight-api", "--host", "0.0.0.0", "--port", "8600"],
        env={**os.environ},
    )
