"""Production configuration checks for the PDF reference documents layer."""

from __future__ import annotations

import os
import re
import tomllib
from pathlib import Path

_REPO_ROOT = Path(os.environ.get("REPO_ROOT", Path(__file__).resolve().parents[3]))


def test_production_wrangler_sets_nudocs_url_var() -> None:
    """Production keeps the Nudocs SaaS base URL out of the repo and into
    the encrypted Worker secret store."""
    config = tomllib.loads((_REPO_ROOT / "backend" / "wrangler.toml").read_text())
    variables = config["vars"]

    assert variables["NUDOCS_URL"] == "https://nudocs.ai"
    assert "NUDOCS_API_KEY" not in variables


def test_nudocs_url_is_a_plain_var_not_a_colliding_secret() -> None:
    """NUDOCS_URL is a non-secret SaaS endpoint: it lives in wrangler [vars].

    Cloudflare rejects a secret whose name collides with a var binding
    (API 10053) on freshly created Workers, so CI must NOT push it as a
    secret. DRY contract: the target worker name comes from
    backend/wrangler.toml (the push helper cds into that directory), never
    a hardcoded --name flag in the workflow.
    """
    workflow = (_REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    config = tomllib.loads((_REPO_ROOT / "backend" / "wrangler.toml").read_text())

    assert config["name"] == "justippo-api"
    assert config["vars"]["NUDOCS_URL"] == "https://nudocs.ai"
    assert "push backend NUDOCS_URL" not in workflow


def test_ci_secret_pushes_never_collide_with_wrangler_vars() -> None:
    """Regression guard for CF API 10053: a secret and a plain var cannot
    share a binding name on a freshly created Worker. Every ``push <dir>
    <NAME>`` in CI must be absent from that directory's wrangler [vars]
    (including env-scoped vars)."""
    workflow = (_REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    pushes = re.findall(r"push (backend|worker) ([A-Z0-9_]+)", workflow)
    assert pushes, "expected secret pushes in ci.yml"

    for directory, name in pushes:
        config = tomllib.loads((_REPO_ROOT / directory / "wrangler.toml").read_text())
        var_names = set(config.get("vars", {}))
        for env in config.get("env", {}).values():
            var_names |= set(env.get("vars", {}))
        assert name not in var_names, (
            f"{name} is pushed as a secret but also defined as a var in "
            f"{directory}/wrangler.toml — Cloudflare API 10053 on fresh workers"
        )


def test_ci_delivers_nudocs_api_key_as_worker_secret() -> None:
    """GitHub Actions delivers the Nudocs API key as an encrypted Worker secret."""
    workflow = (_REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text()
    config = tomllib.loads((_REPO_ROOT / "backend" / "wrangler.toml").read_text())

    assert config["name"] == "justippo-api"
    assert 'push backend NUDOCS_API_KEY "$NUDOCS_API_KEY"' in workflow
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
    assert 'push backend BABELDOC_SIDECAR_URL "$BABELDOC_SIDECAR_URL"' in workflow
    assert 'push backend BABELDOC_AUTH_TOKEN "${BABELDOC_AUTH_TOKEN:-}"' in workflow
    assert "BabelDOC sidecar URL missing" not in workflow
