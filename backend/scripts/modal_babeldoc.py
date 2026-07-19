"""Deploy BabelDOC sidecar on Modal (EU region).

Usage:
    modal deploy backend/scripts/modal_babeldoc.py

Requires Modal secrets:
    modal secret create babeldoc-config \
        BABELDOC_OPENAI_BASE_URL=https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1 \
        BABELDOC_OPENAI_API_KEY=<cloudflare-ai-gateway-token> \
        BABELDOC_OPENAI_MODEL=@cf/meta/llama-3.3-70b-instruct-fp8-fast \
        BABELDOC_AUTH_TOKEN=<generate-random-secret>

Architecture (mirrors Hindsight ADR-016 pattern):
    Cloudflare Worker -> babeldoc_adapter.py (httpx) -> Modal web_server -> BabelDOC CLI
    EU data residency: region="eu-west" (Dublin, Ireland)
    DRY: same modal.App + @modal.web_server pattern as modal_hindsight.py
"""

from __future__ import annotations

from pathlib import Path

import modal

app = modal.App("evidence-eu-babeldoc")

# Build image from the sidecar Dockerfile (already tested locally).
# The Dockerfile installs BabelDOC + FastAPI + uvicorn from requirements.txt.
sidecar_path = Path(__file__).resolve().parents[2] / "sidecars" / "babeldoc"

image = modal.Image.from_dockerfile(
    str(sidecar_path / "Dockerfile"),
    context_mount=modal.Mount.from_local_dir(str(sidecar_path), remote_path="/app"),
)

# Persistent volume for BabelDOC's DocLayout-YOLO ONNX model cache (~500MB).
# Without this, every cold start re-downloads the model from the registry,
# inflating cold start from ~30s to potentially minutes. DRY: same
# modal.Volume pattern available for Hindsight if needed in the future.
model_volume = modal.Volume.from_name("babeldoc-model-cache", create_if_missing=True)


@app.function(
    image=image,
    secrets=[modal.Secret.from_name("babeldoc-config")],
    cpu=2,
    memory=6144,  # 6 GiB — above the 4 GiB floor to survive ONNX inference peaks
    timeout=3600,
    region="eu-west",  # Dublin, Ireland — EU/GDPR compliant
    min_containers=0,  # Scale-to-zero ($0 when idle). Set to 1 for demo reliability.
    max_containers=1,
    scaledown_window=600,  # Keep warm 10 min after last request
    volumes={"/app/.cache": model_volume},  # Persist ONNX model downloads
)
@modal.web_server(port=8750, startup_timeout=120)
def run_babeldoc():
    """Start the BabelDOC sidecar FastAPI server."""
    import subprocess

    subprocess.Popen(
        ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8750"],
    )
