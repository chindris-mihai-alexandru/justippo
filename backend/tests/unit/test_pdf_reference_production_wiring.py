"""Production configuration checks for the PDF reference documents layer."""

from __future__ import annotations

import os
import re
import tomllib
from pathlib import Path

_REPO_ROOT = Path(os.environ.get("REPO_ROOT", Path(__file__).resolve().parents[3]))


def test_production_wrangler_enables_nudocs_url_secret() -> None:
    """Production keeps the Nudocs SaaS base URL out of the repo and into
    the encrypted Worker secret store."""
    config = tomllib.loads((_REPO_ROOT / "backend" / "wrangler.toml").read_text())
    variables = config["vars"]

    assert variables["NUDOCS_URL"] == "https://nudocs.ai"
    assert "NUDOCS_API_KEY" not in variables


def test_ci_delivers_nudocs_url_as_worker_secret() -> None:
    """GitHub Actions is the source of truth for the encrypted runtime URL.

    DRY contract: the target worker name comes from backend/wrangler.toml
    (the secret push runs inside `cd backend`), never a hardcoded --name
    flag in the workflow — renaming a worker is a one-line config change.
    """
    workflow = (_REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    config = tomllib.loads((_REPO_ROOT / "backend" / "wrangler.toml").read_text())

    assert config["name"] == "justippo-api"
    assert re.search(r"\(cd backend &&[^)]*wrangler secret put NUDOCS_URL\)", workflow)
    assert "NUDOCS_URL: ${{ secrets.NUDOCS_URL }}" in workflow


def test_ci_delivers_nudocs_api_key_as_worker_secret() -> None:
    """GitHub Actions delivers the Nudocs API key as an encrypted Worker secret."""
    workflow = (_REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    config = tomllib.loads((_REPO_ROOT / "backend" / "wrangler.toml").read_text())

    assert config["name"] == "justippo-api"
    assert re.search(r"\(cd backend &&[^)]*wrangler secret put NUDOCS_API_KEY\)", workflow)
    assert "NUDOCS_API_KEY: ${{ secrets.NUDOCS_API_KEY }}" in workflow


def test_ci_delivers_babeldoc_sidecar_url_as_worker_secret() -> None:
    """Deployments inject a configured URL and auth token as Worker secrets.

    BABELDOC_ENABLED is 'true' — the sidecar runs locally via Docker +
    Cloudflare Tunnel, and the GitHub secrets BABELDOC_SIDECAR_URL +
    BABELDOC_AUTH_TOKEN are set. The test verifies the CI workflow wiring
    is in place to inject them (name resolved from backend/wrangler.toml).
    """
    config = tomllib.loads((_REPO_ROOT / "backend" / "wrangler.toml").read_text())
    workflow = (_REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()

    assert config["vars"]["BABELDOC_ENABLED"] == "true"
    assert 'if [ -n "${BABELDOC_SIDECAR_URL:-}" ]; then' in workflow
    assert re.search(r"\(cd backend &&[^)]*wrangler secret put BABELDOC_SIDECAR_URL\)", workflow)
    assert re.search(r"\(cd backend &&[^)]*wrangler secret put BABELDOC_AUTH_TOKEN\)", workflow)
    assert "BabelDOC sidecar URL missing" not in workflow
