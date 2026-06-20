"""
evidence_eu_model.py — Custom LM adapter for EvidenceEU RAG endpoint

This module implements a custom model adapter for the
EleutherAI/lm-evaluation-harness framework. It routes evaluation queries
to the EvidenceEU FastAPI SSE search endpoint instead of a local HuggingFace
model or standard OpenAI completions API.

Usage (after installing lm_eval):
    lm_eval --model evidence-eu \
        --model_args base_url=http://localhost:8000/api/v1/search \
        --tasks rag_eval_en,rag_eval_de,rag_eval_fr \
        --batch_size 1

Pyodide-safe: uses only stdlib + requests (already a backend dependency).
No torch, transformers, or threading.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any
from urllib.parse import quote

from lm_eval.api.instance import Instance
from lm_eval.api.model import LM
from lm_eval.api.registry import register_model

try:
    import requests
except ModuleNotFoundError:
    requests = None  # type: ignore[assignment]

eval_logger = logging.getLogger(__name__)

# Timeout per query — mirrors the existing OCR timeout convention.
_DEFAULT_TIMEOUT = 30


@register_model("evidence-eu")
class EvidenceEUModel(LM):
    """Custom LM adapter that queries the EvidenceEU SSE search endpoint.

    The adapter collects streamed SSE events, concatenates all "result" payloads
    text fields, and returns the combined string as the model generation.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:8000/api/v1/search",
        timeout: int = _DEFAULT_TIMEOUT,
        **kwargs: Any,
    ) -> None:
        super().__init__()
        if requests is None:
            raise ModuleNotFoundError(
                "The 'requests' package is required for EvidenceEUModel. "
                "Install it via `pip install requests` or add to pyproject.toml."
            )
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._current_event: str = ""
        self._header: dict[str, str] = {
            "Accept": "text/event-stream",
            "X-GDPR-Consent": "true",  # Required by GDPRConsentMiddleware
        }

    @property
    def eot_token_id(self) -> int | None:
        """Not applicable for an HTTP endpoint without a tokenizer."""
        return None

    def tok_encode(self, string: str, **kwargs: Any) -> list[int]:
        """No-op encode — EvidenceEU endpoint accepts plain text."""
        return [0]  # Dummy token list

    def loglikelihood(self, requests: list[Instance]) -> list[tuple[float, bool]]:
        """
        Log-likelihood is unsupported for the SSE endpoint.
        """
        raise NotImplementedError(
            "loglikelihood is not supported for the EvidenceEU SSE endpoint."
        )

    def loglikelihood_rolling(self, requests: list[Instance]) -> list[float]:
        """
        Rolling log-likelihood is unsupported for the SSE endpoint.
        """
        raise NotImplementedError(
            "loglikelihood_rolling is not supported for the EvidenceEU SSE endpoint."
        )

    def generate_until(self, requests: list[Instance]) -> list[str]:
        """
        Send each request to the EvidenceEU search endpoint and collect
        all SSE result events into a single string.
        """
        results: list[str] = []
        for req in requests:
            context, gen_kwargs = req.args
            answer = self._query_sse(context)
            if not answer.strip():
                eval_logger.warning(
                    "Empty response for query: %.80s...", context
                )
            results.append(answer)
        return results

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _query_sse(self, query: str) -> str:
        """
        Perform a GET to the SSE endpoint, stream all events, and return
        the concatenated text of every ``result`` event.
        """
        if requests is None:
            return ""

        url = f"{self.base_url}/?q={quote(query)}&top_k=5"
        self._current_event = ""

        start = time.time()
        try:
            with requests.get(url, headers=self._header, stream=True, timeout=self.timeout) as resp:
                resp.raise_for_status()
                parts: list[str] = []
                for line in resp.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    text = self._parse_sse_line(line)
                    if text:
                        parts.append(text)
                return " ".join(parts)
        except requests.exceptions.Timeout:
            eval_logger.warning("SSE request timed out after %s s", self.timeout)
            return ""
        except requests.exceptions.RequestException as exc:
            eval_logger.error("SSE request failed: %s", exc)
            return ""
        finally:
            latency = time.time() - start
            if latency > self.timeout * 0.8:
                eval_logger.warning("SSE request took %.2f s (close to timeout)", latency)

    def _parse_sse_line(self, line: str) -> str | None:
        """
        Parse a single SSE line produced by ``sse_frame()``.

        EvidenceEU's SSE format (see ``app/core/sse.py``)::

            event: result\\n
            data: <json>\\n
            \\n

        This method stores the most recent ``event:`` type and only
        extracts text from ``data:`` lines when the event is ``result``.
        Comment lines (``: ping``) and other event types are ignored.
        """
        if line.startswith(":"):
            return None
        if line.startswith("event:"):
            self._current_event = line[len("event:"):].strip()
            return None
        if not line.startswith("data:"):
            return None
        if getattr(self, "_current_event", "") != "result":
            return None
        payload = line[len("data:"):].strip()
        if payload == "[DONE]":
            return None
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            return None
        if isinstance(data, dict):
            return data.get("text", data.get("message", ""))
        return str(data)


# Alias for convenient model_args passing via ``model=evidenceeu``.
register_model("evidenceeu")(EvidenceEUModel)
