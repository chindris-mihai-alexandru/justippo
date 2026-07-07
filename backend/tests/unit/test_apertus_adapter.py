# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Unit tests for Apertus 8B adapter.

Tests verify:
- No-op contract: returns None when HF_API_TOKEN is empty
- is_enabled() reflects token presence correctly
- Gateway URL construction routes through CF AI Gateway (not direct HF URL)
- Chat template wraps prompt with im_start/im_end delimiters
- Successful generation parses HF text-generation response
- Handles list and dict response shapes
- Raises RuntimeError on non-200 status
- Raises RuntimeError on timeout
- Raises RuntimeError on connection error
- Headers include HF bearer token + CF gateway auth (when configured)
- AST check: no direct HuggingFace API URLs outside gateway.py
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.integrations.llm.apertus_adapter import (
    ApertusResponse,
    _apply_chat_template,
    _build_gateway_url,
    _build_headers,
    generate_answer,
    is_enabled,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def mock_settings_with_token():
    """Settings with HF_API_TOKEN set."""
    mock = MagicMock()
    mock.HF_API_TOKEN = "hf_test_token_123"
    mock.RAG_LLM_MODEL = "swiss-ai/Apertus-8B-Instruct-2509"
    mock.RAG_LLM_MAX_TOKENS = 512
    mock.RAG_LLM_TIMEOUT_S = 30
    return mock


@pytest.fixture
def mock_settings_no_token():
    """Settings with HF_API_TOKEN empty (no-op)."""
    mock = MagicMock()
    mock.HF_API_TOKEN = ""
    mock.RAG_LLM_MODEL = "swiss-ai/Apertus-8B-Instruct-2509"
    mock.RAG_LLM_MAX_TOKENS = 512
    mock.RAG_LLM_TIMEOUT_S = 30
    return mock


@pytest.fixture
def sample_prompt() -> str:
    """A RAG prompt from build_rag_prompt()."""
    return (
        "SYSTEM: You are a document analysis assistant.\n\n"
        "[RETRIEVED_CONTEXT_START]\nSample document text.\n[RETRIEVED_CONTEXT_END]\n\n"
        "USER: What is this document about?"
    )


@pytest.fixture
def mock_hf_success_response():
    """Mock HF Serverless text-generation response (list shape)."""
    return [{"generated_text": "This document is about EU residence permits."}]


# ---------------------------------------------------------------------------
# No-op contract tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_generate_answer_noop_when_token_empty(mock_settings_no_token):
    """generate_answer returns None when HF_API_TOKEN is not set."""
    with patch(
        "app.integrations.llm.apertus_adapter._get_settings", return_value=mock_settings_no_token
    ):
        result = await generate_answer("test prompt")
    assert result is None


def test_is_enabled_false_when_token_empty(mock_settings_no_token):
    """is_enabled returns False when HF_API_TOKEN is empty."""
    with patch(
        "app.integrations.llm.apertus_adapter._get_settings", return_value=mock_settings_no_token
    ):
        assert is_enabled() is False


def test_is_enabled_true_when_token_set(mock_settings_with_token):
    """is_enabled returns True when HF_API_TOKEN is set."""
    with patch(
        "app.integrations.llm.apertus_adapter._get_settings", return_value=mock_settings_with_token
    ):
        assert is_enabled() is True


# ---------------------------------------------------------------------------
# URL & header construction tests
# ---------------------------------------------------------------------------


def test_build_gateway_url_routes_through_cf_gateway(mock_settings_with_token):
    """Gateway URL must go through Cloudflare AI Gateway, not direct HF URL."""
    with patch(
        "app.integrations.llm.apertus_adapter._get_settings", return_value=mock_settings_with_token
    ):
        url = _build_gateway_url("swiss-ai/Apertus-8B-Instruct-2509")

    assert "gateway.ai.cloudflare.com" in url
    assert "huggingface" in url
    assert "swiss-ai/Apertus-8B-Instruct-2509" in url
    # Critical: no direct HF API URL
    assert "api-inference.huggingface.co" not in url


def test_build_headers_includes_hf_bearer_token(mock_settings_with_token):
    """Headers must include HF bearer token for auth."""
    headers = _build_headers("hf_test_token_123")
    assert headers["Authorization"] == "Bearer hf_test_token_123"
    assert headers["Content-Type"] == "application/json"


def test_build_headers_includes_cf_gateway_auth_when_configured(mock_settings_with_token):
    """Headers include CF gateway auth header when CF_AIG_AUTHORIZATION is set."""
    with patch(
        "app.integrations.llm.apertus_adapter.get_gateway_auth_headers",
        return_value={"cf-aig-authorization": "Bearer cf_token"},
    ):
        headers = _build_headers("hf_test_token_123")
    assert headers["cf-aig-authorization"] == "Bearer cf_token"


# ---------------------------------------------------------------------------
# Chat template tests
# ---------------------------------------------------------------------------


def test_apply_chat_template_wraps_prompt():
    """Chat template must wrap prompt in Apertus role tokens.

    Apertus uses custom tokens (<|user_start|>, <|assistant_start|>, etc.),
    NOT Qwen-style <|im_start|>. See apertus-omni-tokenizer repo.
    """
    prompt = "What is this document?"
    result = _apply_chat_template(prompt)

    assert "<|user_start|>" in result
    assert "<|user_end|>" in result
    assert "<|assistant_start|>" in result
    assert "<|system_start|>" in result
    assert "<|developer_start|>" in result
    assert prompt in result
    # Assistant generation prompt must come after user turn
    assert result.index("<|assistant_start|>") > result.index("<|user_end|>")
    # Must NOT use Qwen-style tokens
    assert "<|im_start|>" not in result
    assert "<|im_end|>" not in result


# ---------------------------------------------------------------------------
# Successful generation tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_generate_answer_success_list_response(
    mock_settings_with_token, sample_prompt, mock_hf_success_response
):
    """generate_answer parses HF list-format response correctly."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = mock_hf_success_response

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(return_value=mock_resp)

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
    ):
        result = await generate_answer(sample_prompt)

    assert result is not None
    assert isinstance(result, ApertusResponse)
    assert "EU residence permits" in result.answer
    assert result.model == "swiss-ai/Apertus-8B-Instruct-2509"
    assert result.processing_time_ms > 0


@pytest.mark.asyncio
async def test_generate_answer_success_dict_response(mock_settings_with_token, sample_prompt):
    """generate_answer handles dict-format response (alternative HF shape)."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"generated_text": "Dict format answer."}

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(return_value=mock_resp)

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
    ):
        result = await generate_answer(sample_prompt)

    assert result is not None
    assert result.answer == "Dict format answer."


@pytest.mark.asyncio
async def test_generate_answer_empty_answer_on_unexpected_shape(
    mock_settings_with_token, sample_prompt
):
    """generate_answer returns empty string for unexpected response shape."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"unexpected_key": "value"}

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(return_value=mock_resp)

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
    ):
        result = await generate_answer(sample_prompt)

    assert result is not None
    assert result.answer == ""


# ---------------------------------------------------------------------------
# Error handling tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_generate_answer_raises_on_non200(mock_settings_with_token, sample_prompt):
    """generate_answer raises RuntimeError on non-200 HTTP status."""
    mock_resp = MagicMock()
    mock_resp.status_code = 503
    mock_resp.text = "Service Unavailable"

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(return_value=mock_resp)

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
        pytest.raises(RuntimeError, match="HTTP 503"),
    ):
        await generate_answer(sample_prompt)


@pytest.mark.asyncio
async def test_generate_answer_raises_on_timeout(mock_settings_with_token, sample_prompt):
    """generate_answer raises RuntimeError on request timeout."""
    import httpx

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(side_effect=httpx.TimeoutException("timed out"))

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
        pytest.raises(RuntimeError, match="timed out"),
    ):
        await generate_answer(sample_prompt)


@pytest.mark.asyncio
async def test_generate_answer_raises_on_connection_error(mock_settings_with_token, sample_prompt):
    """generate_answer raises RuntimeError on connection failure."""
    import httpx

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(side_effect=httpx.ConnectError("connection refused"))

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
        pytest.raises(RuntimeError, match="Cannot connect"),
    ):
        await generate_answer(sample_prompt)


# ---------------------------------------------------------------------------
# AST check: no direct HuggingFace API URLs outside gateway.py
# ---------------------------------------------------------------------------


def test_no_direct_huggingface_urls_in_adapter():
    """Apertus adapter must not contain direct HF API URLs.

    All HF requests must route through the CF AI Gateway via gateway.py.
    This mirrors the REM-8 CI check for other LLM providers.
    """
    adapter_path = (
        Path(__file__).resolve().parents[2] / "app" / "integrations" / "llm" / "apertus_adapter.py"
    )
    source = adapter_path.read_text()

    # The adapter source code must not contain direct HF inference URLs.
    # (Comments/docstrings referencing HF model pages are fine — only the
    # api-inference endpoint is forbidden.)
    assert "api-inference.huggingface.co" not in source, (
        "Direct HuggingFace Inference API URL found in adapter — "
        "must route through CF AI Gateway via gateway.py"
    )


def test_adapter_uses_httpx_not_hf_sdk():
    """Adapter must use httpx (HTTP boundary), not HuggingFace SDK.

    Same isolation principle as BabelDOC adapter (ADR-012) —
    no SDK imports that could pull in incompatible dependencies.
    """
    adapter_path = (
        Path(__file__).resolve().parents[2] / "app" / "integrations" / "llm" / "apertus_adapter.py"
    )
    source = adapter_path.read_text()

    # Forbidden imports — HF SDK would pull in heavy deps incompatible with Pyodide
    forbidden_imports = [
        "from huggingface_hub",
        "import huggingface_hub",
        "from transformers",
        "import transformers",
        "@huggingface/inference",
    ]
    for imp in forbidden_imports:
        assert imp not in source, f"Forbidden import found in adapter: {imp}"


# ---------------------------------------------------------------------------
# Special token stripping tests
# ---------------------------------------------------------------------------


def test_strip_special_tokens_removes_role_delimiters():
    """Generated text with echoed special tokens is cleaned."""
    from app.integrations.llm.apertus_adapter import _strip_special_tokens

    raw = "<|assistant_start|>This is a answer.<|assistant_end|>"
    assert _strip_special_tokens(raw) == "This is a answer."


def test_strip_special_tokens_removes_all_known_tokens():
    """All Apertus special tokens are stripped."""
    from app.integrations.llm.apertus_adapter import _strip_special_tokens

    tokens = [
        "<|system_start|>",
        "<|system_end|>",
        "<|developer_start|>",
        "<|developer_end|>",
        "<|user_start|>",
        "<|user_end|>",
        "<|assistant_start|>",
        "<|assistant_end|>",
        "<|begin_of_text|>",
        "<|end_of_text|>",
    ]
    raw = " ".join(tokens) + " clean text"
    assert _strip_special_tokens(raw) == "clean text"


def test_strip_special_tokens_preserves_normal_text():
    """Normal text without special tokens is unchanged."""
    from app.integrations.llm.apertus_adapter import _strip_special_tokens

    text = "This document explains EU residence permits in German."
    assert _strip_special_tokens(text) == text


# ---------------------------------------------------------------------------
# Additional edge-case tests (final validation round)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_generate_answer_raises_on_non_json_response(mock_settings_with_token, sample_prompt):
    """generate_answer raises RuntimeError when response is not JSON (e.g. HTML error page)."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.text = "<html>Cloudflare error page</html>"
    mock_resp.json.side_effect = ValueError("not JSON")

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(return_value=mock_resp)

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
        pytest.raises(RuntimeError, match="non-JSON"),
    ):
        await generate_answer(sample_prompt)


@pytest.mark.asyncio
async def test_generate_answer_raises_on_generic_http_error(
    mock_settings_with_token, sample_prompt
):
    """generate_answer raises RuntimeError on generic httpx HTTPError (not just timeout/connect)."""
    import httpx

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(side_effect=httpx.ReadError("read error"))

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
        pytest.raises(RuntimeError, match="HTTP error"),
    ):
        await generate_answer(sample_prompt)


@pytest.mark.asyncio
async def test_generate_answer_strips_special_tokens_from_output(
    mock_settings_with_token, sample_prompt
):
    """Generated answer has special tokens stripped before returning."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = [
        {"generated_text": "<|assistant_end|>Answer here.<|user_start|>"}
    ]

    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.post = AsyncMock(return_value=mock_resp)

    with (
        patch(
            "app.integrations.llm.apertus_adapter._get_settings",
            return_value=mock_settings_with_token,
        ),
        patch("app.integrations.llm.apertus_adapter.get_gateway_auth_headers", return_value={}),
        patch("httpx.AsyncClient", return_value=mock_client),
    ):
        result = await generate_answer(sample_prompt)

    assert result is not None
    assert result.answer == "Answer here."
    assert "<|" not in result.answer
