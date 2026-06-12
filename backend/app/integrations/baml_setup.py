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
from app.integrations.cloudflare.gateway import get_gateway_url

logger = logging.getLogger(__name__)

# Default model for glossary extraction — free tier, strong structured output
_DEFAULT_MODEL = "@cf/meta/llama-4-scout-17b-16e-instruct"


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
    if "BAML_GLOSSARY_BASE_URL" not in os.environ:
        gateway_url = get_gateway_url("openai", "")  # base for /chat/completions
        os.environ["BAML_GLOSSARY_BASE_URL"] = gateway_url.rstrip("/")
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
