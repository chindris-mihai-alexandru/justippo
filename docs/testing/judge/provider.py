"""Shared, opt-in judge configuration. Remote inference uses the AI Gateway."""

from __future__ import annotations

import os
from urllib.parse import urlsplit

import httpx
import pytest

from app.integrations.cloudflare.gateway import get_gateway_auth_headers, get_gateway_url


def _configuration() -> tuple[str, str]:
    api_key = os.environ.get("JUDGE_API_KEY", "").strip()
    local_base = os.environ.get("LOCAL_MODEL_BASE_URL", "").strip()
    if not api_key and not local_base:
        pytest.skip(
            "Judge evaluation is opt-in: set JUDGE_API_KEY or LOCAL_MODEL_BASE_URL.",
            allow_module_level=True,
        )
    if local_base and not api_key:
        parsed = urlsplit(local_base)
        if (
            parsed.scheme != "http"
            or parsed.hostname not in {"localhost", "127.0.0.1", "::1"}
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("LOCAL_MODEL_BASE_URL must be an unauthenticated loopback HTTP URL.")
    elif not os.environ.get("JUDGE_MODEL", "").strip():
        raise ValueError("Set JUDGE_MODEL explicitly before enabling remote judge evaluation.")
    return api_key, local_base


def require_judge() -> None:
    """Skip before optional imports or any provider activity when not configured."""
    _configuration()
    pytest.importorskip("deepeval", reason="Optional judge dependency is not installed.")


def get_judge():
    api_key, local_base = _configuration()
    models = pytest.importorskip("deepeval.models")
    if local_base and not api_key:
        return models.OllamaModel(model="llama3.1:8b", base_url=local_base, temperature=0)

    class GatewayJudge(models.DeepEvalBaseLLM):
        def __init__(self):
            self.model_name = os.environ["JUDGE_MODEL"].strip()
            super().__init__(self.model_name)

        def load_model(self):
            return self

        def get_model_name(self):
            return self.model_name

        def _request(self, prompt, schema):
            if schema is not None:
                import json

                prompt += "\nReturn only JSON matching this schema:\n" + json.dumps(
                    schema.model_json_schema()
                )
            return {
                "model": self.model_name,
                "max_tokens": 4096,
                "temperature": 0,
                "messages": [{"role": "user", "content": prompt}],
            }

        def _result(self, response, schema):
            response.raise_for_status()
            content = response.json()["content"]
            text = "".join(block["text"] for block in content if block.get("type") == "text")
            if not text:
                raise ValueError("Judge returned no text.")
            return schema.model_validate_json(text) if schema is not None else text

        def _headers(self):
            return {
                **get_gateway_auth_headers(),
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
            }

        def generate(self, prompt, schema=None):
            response = httpx.post(
                get_gateway_url("anthropic", "v1/messages"),
                headers=self._headers(),
                json=self._request(prompt, schema),
                timeout=30,
            )
            return self._result(response, schema)

        async def a_generate(self, prompt, schema=None):
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    get_gateway_url("anthropic", "v1/messages"),
                    headers=self._headers(),
                    json=self._request(prompt, schema),
                )
            return self._result(response, schema)

    return GatewayJudge()
