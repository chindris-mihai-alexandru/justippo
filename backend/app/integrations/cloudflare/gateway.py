# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Cloudflare AI Gateway Proxy Routing

All LLM calls in this codebase must go through this proxy function to ensure they are
logged, cached, and metered correctly by the Cloudflare AI Gateway. Never make direct
provider-specific endpoint requests.

Routing rule:
- Base: https://gateway.ai.cloudflare.com/v1/{account_id}/{gateway_id}/{provider}
- If a specific model or sub-path is required, append it.

BYOK (Bring Your Own Key):
- Provider API keys are stored in Cloudflare Secrets Store via the dashboard.
- When BYOK is configured, the gateway injects the provider key automatically.
- Local/dev requests need cf-aig-authorization header to authenticate to the gateway.
- Production Workers use Service Bindings — auth is handled automatically.
"""

from app.core.config import settings


def get_gateway_url(provider: str, model: str) -> str:
    """
    Constructs the correct AI Gateway URL for a given provider and model.
    """
    account_id = settings.CLOUDFLARE_ACCOUNT_ID or settings.CF_ACCOUNT_ID
    gateway_id = settings.CLOUDFLARE_GATEWAY_ID or settings.CF_AI_GATEWAY_ID

    base_url = f"https://gateway.ai.cloudflare.com/v1/{account_id}/{gateway_id}/{provider}"
    if model:
        return f"{base_url}/{model}"
    return base_url


def get_gateway_auth_headers() -> dict[str, str]:
    """Return auth headers for Cloudflare AI Gateway requests.

    When BYOK is configured in the dashboard, the gateway injects the provider
    key from Secrets Store. We send cf-aig-authorization to authenticate to the
    gateway itself. In production Workers with Service Bindings, this header is
    handled automatically by the platform — but it doesn't hurt to include it.

    Returns an empty dict when CF_AIG_AUTHORIZATION is not set (e.g., in CI).
    """
    token = settings.CF_AIG_AUTHORIZATION
    if token:
        return {"cf-aig-authorization": f"Bearer {token}"}
    return {}
