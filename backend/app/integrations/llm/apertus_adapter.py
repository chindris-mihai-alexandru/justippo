# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Apertus 8B Adapter — Sovereign LLM for RAG Answer Generation

Architecture: Apertus (Swiss sovereign LLM, Apache 2.0) is accessed via the
HuggingFace Serverless Inference API, routed through the Cloudflare AI Gateway
(huggingface provider). No direct HF URLs — all requests go through
``app/integrations/cloudflare/gateway.py`` (CI-enforced by REM-8).

HTTP boundary: Uses httpx only (Pyodide-safe). No HuggingFace SDK import —
same isolation principle as the BabelDOC adapter (ADR-012).

No-op contract: If ``HF_API_TOKEN`` is unset or empty, ``generate_answer()``
returns ``None`` and the caller skips answer generation. Same graceful-
degradation pattern as Sentry, Datadog, and D1Client.

Prompt injection safety: Callers MUST pass retrieved chunks through
``build_rag_prompt()`` (Layer 2 defense) before sending to this adapter.
This adapter wraps the prompt in Apertus's chat template and forwards it.

References:
  - Apertus model: https://huggingface.co/swiss-ai/Apertus-8B-Instruct-2509
  - CF AI Gateway HF provider: gateway.ai.cloudflare.com/v1/{acct}/{gw}/huggingface
  - ADR-014 (candidate): Apertus integration strategy
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import AsyncGenerator
from dataclasses import dataclass
from typing import Any

from app.integrations.cloudflare.gateway import get_gateway_auth_headers, get_gateway_url

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data contracts
# ---------------------------------------------------------------------------


@dataclass
class ApertusResponse:
    """Successful response from Apertus answer generation."""

    answer: str
    model: str
    processing_time_ms: float


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

_HF_PROVIDER = "huggingface"


def _get_settings() -> Any:
    """Lazy import settings to avoid circular deps at module load."""
    from app.core.config import settings

    return settings


def is_enabled() -> bool:
    """Return True if Apertus answer generation is configured.

    No-op contract: returns False when HF_API_TOKEN is empty.
    Callers check this before calling ``generate_answer()``.
    """
    token = _get_settings().HF_API_TOKEN.strip()
    return bool(token)


def _build_gateway_url(model: str) -> str:
    """Construct the CF AI Gateway URL for a HuggingFace model.

    Result format:
        https://gateway.ai.cloudflare.com/v1/{account}/{gateway}/huggingface/{model}

    The model path (e.g. ``swiss-ai/Apertus-8B-Instruct-2509``) is appended
    after the ``huggingface`` provider segment.
    """
    return get_gateway_url(provider=_HF_PROVIDER, model=model)


def _build_headers(hf_token: str) -> dict[str, str]:
    """Build request headers: HF auth + CF gateway auth (if configured)."""
    headers: dict[str, str] = {
        "Authorization": f"Bearer {hf_token}",
        "Content-Type": "application/json",
    }
    headers.update(get_gateway_auth_headers())
    return headers


def _apply_chat_template(prompt: str) -> str:
    """Wrap a RAG prompt in Apertus's chat template.

    Apertus-8B-Instruct uses custom role tokens (NOT Qwen-style <|im_start|>).
    The canonical template is defined in the apertus-omni-tokenizer repo:
      https://github.com/swiss-ai/apertus-omni-tokenizer

    Token reference (from chat_template.jinja):
      <|system_start|>...<|system_end|>
      <|developer_start|>...<|developer_end|>
      <|user_start|>...<|user_end|>
      <|assistant_start|>  (generation prompt — no closing token)

    The prompt arriving here already contains the full ``build_rag_prompt()``
    output (SYSTEM instruction + retrieved context + user query), so we wrap
    it as a single user turn. We include the default system + developer
    messages that the template always injects, since the model was trained
    with them present.

    Note: BOS token is omitted — HF Serverless Inference API (TGI) prepends
    it automatically when processing raw ``inputs``.
    """
    # Default system message (matches template's fallback when no system role)
    system_msg = (
        "You are Apertus, a helpful assistant created by the SwissAI initiative.\n"
        "Knowledge cutoff: 2024-04"
    )
    # Developer message — deliberation disabled, no tools
    developer_msg = "Deliberation: disabled\nTool Capabilities: disabled"

    return (
        f"<|system_start|>{system_msg}<|system_end|>"
        f"<|developer_start|>{developer_msg}<|developer_end|>"
        f"<|user_start|>{prompt}<|user_end|>"
        f"<|assistant_start|>"
    )


# Special tokens that Apertus may echo in generated output. Stripped so the
# frontend never sees raw control tokens. Sourced from chat_template.jinja.
_APERTUS_SPECIAL_TOKENS: tuple[str, ...] = (
    "<|system_start|>",
    "<|system_end|>",
    "<|developer_start|>",
    "<|developer_end|>",
    "<|user_start|>",
    "<|user_end|>",
    "<|assistant_start|>",
    "<|assistant_end|>",
    "<|inner_prefix|>",
    "<|inner_suffix|>",
    "<|tools_prefix|>",
    "<|tools_suffix|>",
    "<|image|>",
    "<|begin_of_text|>",
    "<|end_of_text|>",
)


def _strip_special_tokens(text: str) -> str:
    """Remove Apertus special tokens from generated text.

    With ``return_full_text=False``, TGI omits the input prompt, but the model
    may still emit its own role delimiters (e.g. ``<|assistant_end|>`` at the
    end of its response). Strip all known special tokens and collapse whitespace.
    """
    cleaned = text
    for token in _APERTUS_SPECIAL_TOKENS:
        cleaned = cleaned.replace(token, "")
    return cleaned.strip()


# ---------------------------------------------------------------------------
# Main generation function
# ---------------------------------------------------------------------------


async def generate_answer(prompt: str) -> ApertusResponse | None:
    """Generate a grounded answer via Apertus 8B through the CF AI Gateway.

    No-op contract: returns ``None`` if ``HF_API_TOKEN`` is not set.

    Args:
        prompt: Full RAG prompt from ``build_rag_prompt()`` — must include
            SYSTEM instruction, retrieved context (delimited), and user query.

    Returns:
        ApertusResponse with the generated answer, or ``None`` if disabled.

    Raises:
        RuntimeError: If the gateway request fails or returns a non-200 status.
            Callers should catch this and degrade gracefully (return chunks
            without an answer).
    """
    settings = _get_settings()
    hf_token = settings.HF_API_TOKEN.strip()

    if not hf_token:
        logger.debug("Apertus answer generation skipped — HF_API_TOKEN not set")
        return None

    model = settings.RAG_LLM_MODEL
    max_tokens = settings.RAG_LLM_MAX_TOKENS
    timeout_s = settings.RAG_LLM_TIMEOUT_S

    gateway_url = _build_gateway_url(model)
    headers = _build_headers(hf_token)

    # Apply chat template for instruction-tuned generation
    templated_prompt = _apply_chat_template(prompt)

    payload = {
        "inputs": templated_prompt,
        "parameters": {
            "max_new_tokens": max_tokens,
            "temperature": 0.3,  # Low temp for factual grounded answers
            "top_p": 0.9,  # Nucleus sampling — model card recommends 0.9
            "do_sample": True,
            "return_full_text": False,  # Only return the generated answer
        },
    }

    try:
        import httpx
    except ImportError as exc:
        raise RuntimeError("httpx is required for Apertus adapter") from exc

    try:
        async with httpx.AsyncClient(timeout=timeout_s) as client:
            start = time.perf_counter()
            resp = await client.post(gateway_url, json=payload, headers=headers)
            elapsed_ms = (time.perf_counter() - start) * 1000

        if resp.status_code != 200:
            logger.error(
                "Apertus generation failed — status=%d model=%s body=%s",
                resp.status_code,
                model,
                resp.text[:300],
            )
            raise RuntimeError(
                f"Apertus generation failed (HTTP {resp.status_code}): {resp.text[:200]}"
            )

        try:
            data = resp.json()
        except ValueError as exc:
            # Non-JSON response (e.g., HTML error page from Cloudflare edge)
            logger.error(
                "Apertus returned non-JSON response — status=%d body=%s",
                resp.status_code,
                resp.text[:200],
            )
            raise RuntimeError(
                f"Apertus returned non-JSON response (HTTP {resp.status_code})"
            ) from exc

        # HF Serverless text-generation returns [{"generated_text": "..."}]
        if isinstance(data, list) and data:
            answer_text = data[0].get("generated_text", "").strip()
        elif isinstance(data, dict) and "generated_text" in data:
            answer_text = data["generated_text"].strip()
        else:
            logger.warning("Apertus returned unexpected response shape: %s", str(data)[:200])
            answer_text = ""

        # Strip Apertus special tokens if the model echoes its own delimiters.
        # With return_full_text=False, TGI should omit the prompt, but the model
        # may still generate <|assistant_end|> or <|user_start|> tokens in its
        # output. Clean them so the frontend never sees raw control tokens.
        answer_text = _strip_special_tokens(answer_text)

        if not answer_text:
            logger.warning("Apertus returned empty generated_text — model=%s", model)

        logger.info(
            "Apertus answer generated — model=%s tokens=%d time_ms=%.0f",
            model,
            len(answer_text.split()),
            elapsed_ms,
        )

        return ApertusResponse(
            answer=answer_text,
            model=model,
            processing_time_ms=elapsed_ms,
        )

    except httpx.TimeoutException as exc:
        logger.error("Apertus request timed out after %ds — model=%s", timeout_s, model)
        raise RuntimeError(f"Apertus request timed out after {timeout_s}s") from exc
    except httpx.ConnectError as exc:
        logger.error("Cannot connect to CF AI Gateway for Apertus — url=%s", gateway_url)
        raise RuntimeError(f"Cannot connect to AI Gateway: {exc}") from exc
    except httpx.HTTPError as exc:
        # Catch-all for other httpx errors (ReadError, ProtocolError, etc.)
        logger.error("Apertus HTTP error — model=%s: %s", model, exc)
        raise RuntimeError(f"Apertus HTTP error: {exc}") from exc




async def generate_answer_stream(prompt: str) -> AsyncGenerator[str, None]:
    """Generate a grounded answer via Apertus 8B through the CF AI Gateway, streaming tokens.

    No-op contract: yields nothing if ``HF_API_TOKEN`` is not set.

    Args:
        prompt: Full RAG prompt from ``build_rag_prompt()``.

    Yields:
        Generated text tokens as they arrive.
    """
    settings = _get_settings()
    hf_token = settings.HF_API_TOKEN.strip()

    if not hf_token:
        logger.debug("Apertus streaming generation skipped — HF_API_TOKEN not set")
        return

    model = settings.RAG_LLM_MODEL
    max_tokens = settings.RAG_LLM_MAX_TOKENS
    timeout_s = settings.RAG_LLM_TIMEOUT_S

    gateway_url = _build_gateway_url(model)
    headers = _build_headers(hf_token)

    templated_prompt = _apply_chat_template(prompt)

    payload = {
        "inputs": templated_prompt,
        "parameters": {
            "max_new_tokens": max_tokens,
            "temperature": 0.3,
            "top_p": 0.9,
            "do_sample": True,
            "return_full_text": False,
        },
        "stream": True,
    }

    try:
        import httpx
    except ImportError as exc:
        raise RuntimeError("httpx is required for Apertus adapter") from exc

    try:
        async with (
            httpx.AsyncClient(timeout=timeout_s) as client,
            client.stream("POST", gateway_url, json=payload, headers=headers) as resp,
        ):
            if resp.status_code != 200:
                error_body = await resp.aread()
                logger.error(
                    "Apertus streaming generation failed — status=%d model=%s body=%s",
                    resp.status_code,
                    model,
                    error_body[:300],
                )
                raise RuntimeError(
                    f"Apertus streaming generation failed (HTTP {resp.status_code}): {error_body[:200].decode(errors='ignore')}"
                )

            async for line in resp.aiter_lines():
                line = line.strip()
                if not line:
                    continue
                if line.startswith("data:"):
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        continue
                    try:
                        data = json.loads(data_str)
                        token_text = data.get("token", {}).get("text", "")
                        if not token_text and "generated_text" in data:
                            token_text = data["generated_text"]

                        if token_text:
                            cleaned = _strip_special_tokens(token_text)
                            if cleaned:
                                yield cleaned
                    except json.JSONDecodeError:
                        logger.warning("Failed to decode SSE data line: %s", data_str[:100])

    except httpx.TimeoutException as exc:
        logger.error("Apertus streaming request timed out after %ds — model=%s", timeout_s, model)
        raise RuntimeError(f"Apertus request timed out after {timeout_s}s") from exc
    except httpx.ConnectError as exc:
        logger.error("Cannot connect to CF AI Gateway for Apertus — url=%s", gateway_url)
        raise RuntimeError(f"Cannot connect to AI Gateway: {exc}") from exc
    except httpx.HTTPError as exc:
        logger.error("Apertus HTTP error — model=%s: %s", model, exc)
        raise RuntimeError(f"Apertus HTTP error: {exc}") from exc
