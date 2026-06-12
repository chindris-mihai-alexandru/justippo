"""
BAML Environment Variable Injection

BAML's named clients read api_key and base_url from environment variables.
Since our gateway URL is computed at runtime (depends on CLOUDFLARE_ACCOUNT_ID +
CLOUDFLARE_GATEWAY_ID), we inject those values into os.environ BEFORE importing
baml_client.

All LLM calls must route through Cloudflare AI Gateway (REM-8).
Never inject direct provider URLs.
"""

from __future__ import annotations

import logging
import os

from app.core.config import settings

logger = logging.getLogger(__name__)

# Default model — free tier on Workers AI, routed through CF AI Gateway compat endpoint.
# The compat endpoint expects `provider/model` format in the request body, so our model
# name must include the `workers-ai/` prefix. Without it, the Gateway doesn't know which
# provider backend to route to.
_DEFAULT_MODEL = "workers-ai/@cf/meta/llama-4-scout-17b-16e-instruct"


def configure() -> None:
    """Inject AI Gateway routing into environment for BAML client initialization.

    Must be called BEFORE any baml_client import. Safe to call multiple times —
    env vars are set only if not already present.

    Uses:
    - CLOUDFLARE_ACCOUNT_ID / CF_ACCOUNT_ID (from config)
    - CLOUDFLARE_GATEWAY_ID / CF_AI_GATEWAY_ID (from config)
    - BAML_GLOSSARY_MODEL (optional override, defaults to Llama-4-Scout free tier)
    """
    # Base URL via Cloudflare AI Gateway (REM-8 compliant)
    # CF AI Gateway's OpenAI-compatible endpoint is at /compat/chat/completions.
    # BAML's openai provider appends /chat/completions automatically, so we
    # give it the gateway base URL (without /chat/completions suffix).
    if "BAML_GLOSSARY_BASE_URL" not in os.environ:
        account_id = settings.CLOUDFLARE_ACCOUNT_ID or settings.CF_ACCOUNT_ID
        gateway_id = settings.CLOUDFLARE_GATEWAY_ID or settings.CF_AI_GATEWAY_ID
        gateway_url = (
            f"https://gateway.ai.cloudflare.com/v1/"
            f"{account_id}/{gateway_id}/compat"
        )
        os.environ["BAML_GLOSSARY_BASE_URL"] = gateway_url
        logger.debug("BAML_GLOSSARY_BASE_URL set to %s", gateway_url)

    # API key — uses Cloudflare API Token (same as Workers auth)
    if "BAML_GLOSSARY_API_KEY" not in os.environ:
        token = settings.CLOUDFLARE_API_TOKEN or ""
        os.environ["BAML_GLOSSARY_API_KEY"] = token
        logger.debug("BAML_GLOSSARY_API_KEY set (length=%d)", len(token))

    # Model override (default: free Llama-4-Scout via CF Workers AI)
    if "BAML_GLOSSARY_MODEL" not in os.environ:
        model = os.environ.get("BAML_GLOSSARY_MODEL", _DEFAULT_MODEL)
        os.environ["BAML_GLOSSARY_MODEL"] = model
        logger.debug("BAML_GLOSSARY_MODEL set to %s", model)
