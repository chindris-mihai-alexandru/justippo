"""
Cloudflare AI Gateway Proxy Routing

All LLM calls in this codebase must go through this proxy function to ensure they are
logged, cached, and metered correctly by the Cloudflare AI Gateway. Never make direct
provider-specific endpoint requests.

Routing rule:
- Base: https://gateway.ai.cloudflare.com/v1/{account_id}/{gateway_id}/{provider}
- If a specific model or sub-path is required, append it.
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
